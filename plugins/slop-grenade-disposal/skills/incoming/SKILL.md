---
name: incoming
description: The slop grenade disposal unit. A slop grenade is AI output someone sent without reading it - a Jira ticket, a pull request, an issue, a review comment, an email - so the reader does the work its sender skipped. A bench of three slop judges rules on the target; if it is live, the user picks the easy way (defuse it into the few lines it should have been) or the hard way (SlopMaster 3000 keeps the useful bits for the user and sends every open point outside the user's responsibility back to the sender, buried in their own kind of slop). Use when the user says incoming, slop grenade, is this slop, defuse this, deslopify this, throw it back, or pastes a bloated ticket or PR description and groans.
argument-hint: "<PR/issue URL | Jira key or URL | file path | pasted text> [--easy | --hard]"
---

# Incoming!

A slop grenade is AI output its sender never read before lobbing it at someone (the name is Tobi Lütke's: "Internally we
have come to call these things that people are lobbing 'slop grenades' at each other"). It costs its reader more than it cost
its writer: padding, boilerplate, generated filler, asks with no owner, questions the sender could answer in five minutes.
This skill follows one flow, in order, and stops at the first end it reaches. It never posts, comments, transitions or sends
anything anywhere: it writes text for the user, and the user decides what to do with it. The pin is theirs to pull.

The user invoked it with: $ARGUMENTS

## 1. Find the target

Take the target from the arguments (drop `--easy` / `--hard` first, remember which one was given):

- **A GitHub pull request or issue URL**: `gh pr view <url> --json title,body,author,comments` (or `gh issue view`). A URL
  ending in `#issuecomment-<id>` or `#discussion_r<id>` targets that one comment: fetch it with `gh api` and judge only it.
  Without `gh`, fetch the page.
- **A Jira key or URL** (`ABC-123`): read it with a connected Jira/Atlassian tool if one is available - the summary,
  description and the comment the user points at. Without one, ask the user to paste the text.
- **A file path**: read the file.
- **Anything else**: the arguments are the text itself.
- **Nothing**: ask the user to paste the target.

Keep the target's text verbatim and note who wrote it (the sender) when the source says so.

## 2. Summon the slop judges

Spawn the bench in parallel - all three in one message - each with the full target text verbatim and its source
(Jira ticket, PR description, comment...):

- `judge-accountant` (listed as `slop-grenade-disposal:judge-accountant`): words per fact.
- `judge-bailiff` (`slop-grenade-disposal:judge-bailiff`): who must do what, and could the sender have answered it.
- `judge-sommelier` (`slop-grenade-disposal:judge-sommelier`): did the one who sent it read it.

## 3. Judge the target: is it really a slop grenade?

Majority rules: two `SLOP` verdicts or more and it is live. Show the bench in one short block - each judge's name, verdict,
score and their one-line sentence. Nothing more of their reports unless the user asks.

- **A dud** (fewer than two `SLOP`): end here with exactly this line, in italics:
  *It is not that bad, figure it out.*

## 4. How should we handle the sinner?

If the arguments carried `--easy` or `--hard`, that is the answer. Otherwise ask the user with the question tool - one
question, "How should we handle the sinner?", two options:

- **Easy way** - defuse it: the few lines it should have been.
- **Hard way** - invoke SlopMaster 3000: their slop is their problem.

## 5a. The easy way: defuse the target

Rewrite the target yourself as the shortest text that keeps every fact and every ask in it:

```
**TL;DR** - one sentence.
**The ask** - who must do what, by when. Write "not said" where the target does not say it.
**Facts** - only what the target states; each once, in plain words.
**Open questions** - what the target leaves unanswered that the work needs.
**Cut** - Removed N of M words (P%).
```

Never add a fact, never guess an owner, a date or a number the target does not give. Then end with exactly this line, in
italics: *It is not that bad, figure it out.*

## 5b. The hard way: invoke SlopMaster 3000

1. **The user's responsibilities**: read the first of these that exists -
   - `.claude/slop-grenade-disposal/responsibilities.md` in the current project,
   - `~/.claude/slop-grenade-disposal/responsibilities.md`,
   - `references/responsibilities.md` beside this file (the default: the user is responsible for nothing at all).
2. Spawn `slopmaster-3000` (`slop-grenade-disposal:slopmaster-3000`) once, with the full target text verbatim, its source,
   the sender's name if known, and the responsibilities text verbatim.
3. Show its report as it returns it: the useful info filtered out for the user, the open points it sends back, the ones that
   are sadly the user's own, the grenade in one fenced block ready to copy, and the profit line.
4. End with exactly this line, in italics: *Their slop is their problem.*

Never post the grenade anywhere, even if asked in the same breath: hand it over, and let the user throw it.
