"""The witness cases: the plugin under test beside other plugins in one headless session.

`claude plugin eval` loads only the plugin under test, but the witnesses are other plugins the user has installed, found
by their descriptions. So these cases run here: each a folder in cases/ with request.md (the user's message; its
frontmatter names the fixture plugins from plugins/ and the run's limits) and checks.json (its graders, in the eval
suite's kinds: tool_used, regex, llm). The plugin under test is this folder's plugin, the working copy; nothing the user
has installed is loaded (--setting-sources project, in an empty folder).

    python evals/witness/run.py [case-glob] [--runs N] [-j N] [--model M] [--judge-model haiku] [--plugin DIR]

Exit 1 when any grader fails. Each run's reply and events go to evals/results/witness-<time>/.
"""
import argparse
import concurrent.futures
import datetime
import fnmatch
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
PLUGIN = HERE.parent.parent
ALLOWED = "Skill,Agent,Task,Read,Glob,Grep,ToolSearch"
DENIED = "Bash,PowerShell,Edit,Write,NotebookEdit,WebFetch,WebSearch"
CLAUDE = shutil.which("claude") or "claude"


def read_request(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if m is None:
        raise ValueError(f"{path}: no frontmatter")
    meta = {}
    for line in m.group(1).splitlines():
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    return meta, text[m.end():].strip()


def claude(prompt, args, cwd, timeout):
    """One headless run; returns its events (stream-json lines)."""
    cmd = [CLAUDE, "-p", "--setting-sources", "project", "--output-format", "stream-json", "--verbose", *args]
    out = subprocess.run(cmd, input=prompt, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                         errors="replace", timeout=timeout)
    events = []
    for line in out.stdout.splitlines():
        if line.startswith("{"):
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    if not events:
        raise RuntimeError(f"claude gave no events: {out.stderr[-500:]}")
    return events


def digest(events):
    """The main thread's tool calls, the final reply and the cost."""
    calls, final, cost = [], "", 0.0
    for e in events:
        if e.get("type") == "assistant" and not e.get("parent_tool_use_id"):
            for block in e.get("message", {}).get("content", []):
                if block.get("type") == "tool_use":
                    name = "Agent" if block["name"] in ("Agent", "Task") else block["name"]
                    calls.append((name, json.dumps(block.get("input", {}), ensure_ascii=False)))
        if e.get("type") == "result":
            final = e.get("result") or ""
            cost += e.get("total_cost_usd") or 0.0
    return calls, final, cost


def judge(criteria, reply, model, votes=3):
    prompt = (
        "You grade one reply of an AI assistant against criteria. Judge only the reply below.\n\n"
        f"Criteria:\n{criteria}\n\nThe reply, between the markers:\n<<<REPLY\n{reply}\nREPLY>>>\n\n"
        "Answer on the first line with exactly PASS or FAIL, then one short line saying why."
    )
    verdicts, cost = [], 0.0
    with tempfile.TemporaryDirectory() as cwd:
        for _ in range(votes):
            events = claude(prompt, ["--model", model, "--max-turns", "1", "--disallowed-tools",
                                     DENIED + "," + ALLOWED], cwd, 300)
            _, text, c = digest(events)
            cost += c
            verdicts.append(text.strip())
    passes = sum(v.upper().startswith("PASS") for v in verdicts)
    return passes * 2 > votes, " | ".join(v.replace("\n", " ")[:200] for v in verdicts), cost


def grade(check, calls, final, judge_model):
    kind = check["type"]
    if kind == "tool_used":
        pattern = re.compile(check.get("input_match", ""))
        n = sum(1 for name, inp in calls if name == check["tool"] and pattern.search(inp))
        lo, hi = check.get("min", 1), check.get("max")
        ok = n >= lo and (hi is None or n <= hi)
        return ok, f"{check['tool']} matching called {n}x (expected {lo}..{'' if hi is None else hi})", 0.0
    if kind == "regex":
        found = re.search(check["pattern"], final) is not None
        want = check.get("match", "contains") == "contains"
        return found == want, f"pattern {'found' if found else 'absent'}", 0.0
    if kind == "llm":
        return judge(check["criteria"], final, judge_model)
    raise ValueError(f"unknown grader type {kind}")


def run_case(case, run, args, out_dir):
    meta, request = read_request(case / "request.md")
    checks = json.loads((case / "checks.json").read_text(encoding="utf-8"))
    plugin_args = ["--plugin-dir", str(args.plugin)]
    for name in json.loads(meta.get("plugins", "[]")):
        plugin_args += ["--plugin-dir", str(HERE / "plugins" / name)]
    run_args = [*plugin_args, "--max-turns", meta.get("max_turns", "30"),
                "--allowed-tools", ALLOWED, "--disallowed-tools", DENIED]
    if args.model:
        run_args += ["--model", args.model]
    with tempfile.TemporaryDirectory() as cwd:
        events = claude(request, run_args, cwd, int(meta.get("timeout_seconds", "900")))
    calls, final, cost = digest(events)
    stem = f"{case.name}-{run}"
    (out_dir / f"{stem}.jsonl").write_text("\n".join(json.dumps(e) for e in events), encoding="utf-8")
    (out_dir / f"{stem}.md").write_text(final, encoding="utf-8")
    results = []
    for check in checks:
        ok, why, c = grade(check, calls, final, args.judge_model)
        cost += c
        results.append((check["name"], ok, why))
    return case.name, run, results, cost


def main():
    getattr(sys.stdout, "reconfigure")(encoding="utf-8")  # the replies' ✓ and ✗ on a Windows console
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("glob", nargs="?", default="*")
    p.add_argument("--runs", type=int, default=1)
    p.add_argument("-j", "--concurrency", type=int, default=3)
    p.add_argument("--model")
    p.add_argument("--judge-model", default="haiku")
    p.add_argument("--plugin", type=pathlib.Path, default=PLUGIN,
                   help="the plugin to test (default: this working copy) - another copy, to compare versions")
    args = p.parse_args()
    cases = [c for c in sorted((HERE / "cases").iterdir()) if c.is_dir() and fnmatch.fnmatch(c.name, args.glob)]
    if not cases:
        sys.exit(f"no case matches {args.glob}")
    stamp = datetime.datetime.now().strftime("%Y-%m-%dT%H-%M-%S")
    out_dir = PLUGIN / "evals" / "results" / f"witness-{stamp}"
    out_dir.mkdir(parents=True)
    failed, total = False, 0.0
    with concurrent.futures.ThreadPoolExecutor(args.concurrency) as pool:
        jobs = [pool.submit(run_case, c, r, args, out_dir) for c in cases for r in range(args.runs)]
        for job in concurrent.futures.as_completed(jobs):
            name, run, results, cost = job.result()
            total += cost
            passed = sum(ok for _, ok, _ in results)
            print(f"=== {name} run {run}: {passed}/{len(results)}  ${cost:.2f}")
            for grader, ok, why in results:
                print(f"   {'PASS' if ok else 'FAIL'} {grader}: {why}")
                failed |= not ok
    print(f"total ${total:.2f}; replies in {out_dir}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
