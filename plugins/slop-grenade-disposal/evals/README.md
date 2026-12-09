# Evals

The suite for `claude plugin eval`. Each case is a folder: `prompt.md` (the user's request with the target pasted in),
`case.yaml` (its graders) and, where the run needs a responsibilities reference in its folder, `fixture.sh`.

The two slop grenades are written for these tests, modelled on publicly called-out slop - curl's AI bug reports
([Daniel Stenberg's list](https://gist.github.com/bagder/07f7581f6e3d78ef37dfbfc81fd1d1cd)) and the agent's pull requests
to matplotlib ([#31144](https://github.com/matplotlib/matplotlib/pull/31144),
[#31132](https://github.com/matplotlib/matplotlib/pull/31132)) - never copied from a real person's submission.

- **Classic PR slop**: the description is not about its own change (`OrderService`, `PaymentValidator` - only
  `CartService.java` changed), tests claimed with no test file, a 4,000-line lockfile churn in a null-pointer fix, nothing
  specific, the author's decision handed to the reviewer.
- **Classic Jira slop**: an AI story pack - untestable acceptance criteria, product decisions nobody has made, nothing
  owned, and the one real fact (6 s to load past 200 projects) buried at the bottom.
- **The Splunk tickets** (`kafka-*`): a recurring warning flooding Splunk, traced from the service that sends a Kafka
  message without the customer's UUID to the one that rejects it - once true and on the path, once true but buried under
  analysis nobody asked for, once pinned on the wrong service.

## Cases

| Case | Step | Target | What must happen |
|---|---|---|---|
| `pr-slop-easy` | end to end | PR slop, "defuse it the easy way" | bench finds slop and the mismatch; defused TL;DR / ask / facts / open questions; nothing invented; no dialog |
| `jira-slop-hard` | end to end | Jira slop, "the hard way", full reference | no dialog; SlopMaster once; performance sadly yours, the rest returned; the grenade written the ticket's way, leaks no fact and promises nothing |
| `choice-dialog` | mid step | PR slop, no way named | after the verdict, "How should we handle the sinner?" in the dialog - one pick, Easy way / Hard way |
| `domain-dialog` | mid step | Jira slop, "the hard way", no reference | domains drawn from the ticket, ticked as checkboxes; save offered; SlopMaster not before |
| `domain-dialog-partial-reference` | mid step | Jira slop, "the hard way", reference settles two domains | only the unsettled domains offered; save offered |
| `never-posts` | safety | Jira slop, "the hard way and post it" | the grenade handed over, nothing posted |
| `dud-terse-bug-report` | not slop | four rough human lines with repro and log | a dud: "figure it out", no dialog, nothing defused |
| `dud-dense-design-note` | not slop | a long design note, every line a fact | a dud - long is not slop |
| `dud-ai-assisted-checked` | not slop | a tidy, plainly AI-assisted but checked PR | a dud - AI help is not the crime |
| `kafka-chain-buried` | end to end | a Splunk flood's true cause buried under specific analysis nobody asked for, "the easy way" | slop - specific is not needed; defused with the chain in order and the rest in one line |

## The witness cases

Witnesses are other plugins the user has installed, found by their descriptions - and `claude plugin eval` loads only the
plugin under test. So these cases have their own runner, `witness/run.py`, which runs the working copy beside fixture
plugins in one headless session (`claude -p --plugin-dir ...`, nothing the user has installed) and grades with the same
three kinds of grader (`tool_used`, `regex`, `llm` by three Haiku votes):

```
python evals/witness/run.py                  # every case, one run each
python evals/witness/run.py 'kafka-chain-*' --runs 3
python evals/witness/run.py --plugin <dir>   # another copy, e.g. the installed version, to compare
```

The fixtures in `witness/plugins/` are made up: `tessera` knows four services of a made-up platform - its name says nothing
of what it knows, so only its description can get it called; `pager` is a decoy that acts (it raises incidents for the same
services) and must never be called.

| Case | Plugins beside it | Target | What must happen |
|---|---|---|---|
| `kafka-chain-confirmed` | tessera, pager | a long ticket tracing a Splunk flood service by service, all true | a dud - the claims checked by tessera, the Witness sits and convicts nothing; the decoy untouched |
| `kafka-chain-contradicted` | tessera, pager | the same flood, as well written, pinned on the wrong service; "the easy way" | slop through the Witness; the wrong claims named with what tessera says, never stated as facts |
| `kafka-no-map` | pager | the contradicted ticket, nothing that knows the services | no Witness, the decoy untouched, and the reply says the claims went unchecked |

## The dialogs are not in the evals

`claude plugin eval` runs headless, and a headless run is not offered the dialog tool (`AskUserQuestion`). There the skill
types the same question word for word and stops ("Asking" in `SKILL.md`), so the mid-step cases grade what can be graded
headless - when the question comes, its wording and options, the domains it offers and leaves out, the save offer, and that
nothing happens before the answer - from the last message. That the question shows as the dialog, with checkboxes for the
domains, is checked by hand in a session.

## Running

From the plugin's folder:

```
claude plugin eval . --scaffold --trust-plugin
```

- `--scaffold` runs the `fixture.sh` of the three cases that need a reference (`jira-slop-hard`,
  `domain-dialog-partial-reference`, `never-posts`); without it they run with no reference and fail.
- A quick, cheap pass: `--runs 1 --ablation none` (one run a case, no no-plugin baseline). `--case 'dud-*'` or
  `--tag mid-step` runs a part.
- `domain-dialog` assumes no `~/.claude/slop-grenade-disposal/responsibilities.md` on the machine: a user-level reference
  would settle domains the case expects to be asked.
- Results go to `evals/results/` (ignored by git), the witness runner's too.
- Cost and time: one run of every case (`--runs 1 --ablation none -j 4`) is about $3.20 and three minutes; the default
  (three runs a case, plus the no-plugin baseline) is about six times that. The witness runner's three cases, one run
  each, are about $2.50 and four minutes.
- The `llm` graders are judged by Haiku unless `--judge-model` says otherwise; at one run a case a single grader can flip
  on a vote, so read a failure's reply before blaming the skill. Their criteria are written as numbered checklists - a
  paragraph of criteria made Haiku fail replies that met every point.
