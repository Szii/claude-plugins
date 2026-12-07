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

**Asking.** Every question this skill puts to the user goes through the interactive dialog (`AskUserQuestion`), worded
exactly as written here - never typed into a reply while that tool exists. Only where it does not exist (a headless run,
such as `claude -p` or an eval) type the same question word for word with the same options, numbered, followed by
"(pick one)" - or "(pick as many as apply)" where the dialog would show checkboxes. Either way the flow stops at the question: nothing after it
happens before the answer.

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
- **Nothing**: the text the user pasted with the request; when there is none, ask the user to paste the target.

Keep the target's text verbatim and note who wrote it (the sender) when the source says so.

## 2. Summon the slop judges

Spawn the bench in parallel - all three in one message - each with the full target text verbatim and its source
(Jira ticket, PR description, comment...):

- `judge-accountant` (listed as `slop-grenade-disposal:judge-accountant`): words per fact.
- `judge-bailiff` (`slop-grenade-disposal:judge-bailiff`): who must do what, and could the sender have answered it.
- `judge-sommelier` (`slop-grenade-disposal:judge-sommelier`): did the one who sent it read it.

## 3. Judge the target: is it really a slop grenade?

Wait for all three rulings - say nothing to the user and ask nothing before the last one is in, even when two already
agree. Then majority rules: two `SLOP` verdicts or more and it is live. Show the bench in one short block - each judge's
name, verdict, score and their one-line sentence. Nothing more of their reports unless the user asks.

- **A dud** (fewer than two `SLOP`): end here with exactly this line, in italics, and add nothing of your own before it -
  no review notes, no advice; figuring it out is the user's:
  *It is not that bad, figure it out.*

## 4. How should we handle the sinner?

If the user already said which way - `--easy` / `--hard`, or in words ("defuse it", "the hard way", "throw it back") - that
is the answer. Otherwise, once the bench has found slop, ask in the dialog (see "Asking"): one single-select question,
exactly "How should we handle the sinner?" (header "Sentence"), two options:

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

SlopMaster 3000 sends back only what is not the user's - and everyone is responsible for something. So before it is
invoked, find out what is whose. SlopMaster runs as a subagent and cannot ask the user itself: this skill asks in its name.

1. **Assess the grenade.** Say in one line what it is about. Then list every open point in it - an ask, a question, a
   decision, a gap the work needs filled - and the **domain** each falls in: an area someone owns, named as concretely as
   the target allows - a service or a part of the code ("the checkout service's API", not "backend"), a kind of work
   ("release testing", "the deployment pipeline", "UX copy"), a decision ("the product requirements for exports"). Points
   that share an owner share a domain. Show the user this map briefly: domains, each with its points.
2. **Read the user's responsibilities reference**, the first of these that exists:
   - `.claude/slop-grenade-disposal/responsibilities.md` in the current project,
   - `~/.claude/slop-grenade-disposal/responsibilities.md`.

   It lists domains under "Mine" and "Not mine". A domain it plainly settles is settled - never asked about. The reference
   is there so SlopMaster 3000 does not have to ask.
3. **Ask about the rest - checkboxes, always.** For the domains the reference does not settle (all of them when there is no
   reference), ask in the dialog (see "Asking") with `multiSelect: true`, so the user ticks boxes: each question exactly
   "Which of these domains are yours?" (header "Yours?"), one option a domain - its name as the label, its open points as
   the description. The tool takes two to four options a question and four questions a call: split the domains across
   questions, and past sixteen, across calls; a lone domain left over gets a "None of the above" option beside it. A
   domain not ticked is not theirs.
4. **Offer to remember.** When anything was asked, ask in the same call if there is room, else right after - a
   single-select question: save the answers
   to `~/.claude/slop-grenade-disposal/responsibilities.md` (every project), to
   `.claude/slop-grenade-disposal/responsibilities.md` (this project only), or not at all. Saving adds each answered domain
   under "Mine" or "Not mine", in the shape of `references/responsibilities-template.md` beside this file (a new file takes
   its heading, comment and two sections, never its example lines), so the next grenade in those domains asks nothing.
   The template is a format, never the user's responsibilities.
5. **Invoke SlopMaster 3000**: spawn `slopmaster-3000` (`slop-grenade-disposal:slopmaster-3000`) once, with the full target
   text verbatim, its source, the sender's name if known, the one-line assessment, the open points by domain, and which
   domains are the user's.
6. Show its report verbatim - its headings, their order and the grenade's fenced block exactly as it returns them, never
   reworded or summarised: the useful info filtered out for the user, the open points it sends back, the ones that are
   sadly the user's own, the grenade ready to copy, and the profit line.
7. End with exactly this line, in italics, and add nothing of your own between the report and it - no commentary, no
   corrections, no advice: *Their slop is their problem.*

Never post the grenade anywhere, even if asked in the same breath: hand it over, and let the user throw it.
