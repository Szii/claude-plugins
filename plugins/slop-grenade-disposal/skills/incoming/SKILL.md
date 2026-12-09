---
name: incoming
description: The slop grenade disposal unit. A slop grenade is AI output someone sent without reading it - a Jira ticket, a pull request, an issue, a review comment, an email - so the reader does the work its sender skipped. Its claims are checked by whatever in the session knows the systems they name, a bench of slop judges rules on it, and if it is live the user picks the easy way (defuse it into the few lines it should have been) or the hard way (SlopMaster 3000 keeps the useful bits for the user and sends every open point outside the user's responsibility back to the sender, in the sender's own kind of slop). Use when the user says incoming, slop grenade, is this slop, defuse this, deslopify this, throw it back, or pastes a bloated ticket or PR description and groans.
argument-hint: "<PR/issue URL | Jira key or URL | file path | pasted text> [--easy | --hard]"
---

# Incoming!

A slop grenade is AI output its sender never read before lobbing it at someone (the name is Tobi Lütke's: "Internally we
have come to call these things that people are lobbing 'slop grenades' at each other"). It costs its reader more than it cost
its writer: padding, boilerplate, generated filler, asks with no owner, questions the sender could answer in five minutes,
confident claims nobody checked. This skill follows one flow, in order, and stops at the first end it reaches. It never
posts, comments, transitions or sends anything anywhere: it writes text for the user, and the user decides what to do with
it. The pin is theirs to pull.

**Asking.** Every question this skill puts to the user goes through the interactive dialog (`AskUserQuestion`), worded
exactly as written here - never typed into a reply while that tool exists. Only where it does not exist (a headless run,
such as `claude -p` or an eval) type the same question word for word with the same options, numbered, followed by
"(pick one)" - or "(pick as many as apply)" where the dialog would show checkboxes. Either way the flow stops at the question: nothing after it
happens before the answer.

The user invoked it with: $ARGUMENTS

## 1. Find the target

Take the target from the arguments (drop `--easy` / `--hard` first, remember which one was given):

- **A GitHub pull request or issue URL**: `gh pr view <url> --json title,body,author,comments,files` (or `gh issue view
  <url> --json title,body,author,comments`). For a pull request also fetch what it changes - `gh pr diff <url>` and
  `gh pr checks <url>` - as evidence for step 2, never as part of the target's text. A URL ending in `#issuecomment-<id>`
  or `#discussion_r<id>` targets that one comment: fetch it with `gh api` and judge only it. Without `gh`, fetch the pages.
- **A Jira key or URL** (`ABC-123`): read it with a connected Jira/Atlassian tool if one is available - the summary,
  description, assignee and reporter, and the comment the user points at. Without one, ask the user to paste the text.
- **A file path**: read the file.
- **Anything else**: the arguments are the text itself.
- **Nothing**: the text the user pasted with the request; when there is none, ask the user to paste the target.

Keep the target's text verbatim and note who wrote it (the sender) and who it is assigned to, when the source says so.

## 2. Call the witnesses

The bench reads only the text; whether what it says is true is for witnesses. The witnesses are the user's, and this skill
names none: it knows nothing of the user's systems or of what they have installed - only what this session shows it.

1. **The claims.** List what the target states as fact that could be checked: about systems - services, code, messages
   and their fields, who produces, consumes, calls or logs what - and, for a pull request, about its own change (what it
   changes, that tests pass, that nothing breaks). A target that claims nothing checkable (plans, opinions, an
   announcement): skip this step, and say nothing about it.
2. **Find the witnesses.** For a pull request, its diff and checks from step 1 are one; so is the project open in this
   session, when the claims name its code. Beyond them, look at what this session offers - its skills, its agents, its
   tools (ToolSearch finds tools not yet loaded) - by their descriptions: one whose description says it knows the systems
   the claims name (their services, dependencies, architecture, code or catalogue) is a witness. Choose by what a
   description says, never by a name.
3. **Ask, never act.** Ask each witness about the systems the claims name - a service, a topic, a field, a file - with the
   names and claims it needs, never the whole target: a witness may be a connector to a service outside this machine.
   Never call a skill, agent or tool whose job is to change, create, post, page or send anything, however close its
   subject: a witness answers, it never acts.
4. **Mark each claim** ✓ confirmed, ✗ contradicted (what the witness says instead, and which witness) or ? unknown (no
   witness could say). Unknown is neutral, never a mark against the target. A mark carries what the witness said and
   nothing more: never a consequence you draw from it ("so these are never invoiced") - where the witness is silent, the
   claim is unknown.

Claims that needed a witness and found none: the bench judges the form alone, and step 4 says so.

## 3. Summon the slop judges

Spawn the bench in parallel - all of it in one message - each with the full target text verbatim and its source (Jira
ticket, PR description, comment...):

- `judge-accountant` (listed as `slop-grenade-disposal:judge-accountant`): words per fact.
- `judge-bailiff` (`slop-grenade-disposal:judge-bailiff`): who must do what, and could the sender have answered it.
- `judge-sommelier` (`slop-grenade-disposal:judge-sommelier`): did the one who sent it read it.
- `judge-witness` (`slop-grenade-disposal:judge-witness`), only when step 2 marked a claim ✓ or ✗: is what it says true. It
  also gets the marked claims, each with its mark, what the witness said and which witness.

The three get the target alone, never the marks: the form is theirs, the truth is the Witness's.

## 4. Judge the target: is it really a slop grenade?

Wait for every ruling - say nothing to the user and ask nothing before the last one is in, even when two already agree.
Then: two `SLOP` verdicts among the three, or the Witness's `SLOP`, and it is live. The Witness can convict, never acquit:
its `NOT SLOP` is no vote. Say the verdict in one line - whether it is a slop grenade, and when the Witness alone convicted,
that it did - with no analysis of your own, then show the bench in one short block:
each judge's name, verdict, score and their one-line sentence, the Witness last when it sat. When the target's claims
needed a witness and none was found, end the block with exactly this line, naming the systems, and say nothing else about
it: *No witness: nothing in this session knows <the systems>, so its claims went unchecked.* Nothing more of their reports
unless the user asks.

- **A dud** (no conviction): end here with exactly this line, in italics, and add nothing of your own before it - no review
  notes, no advice; figuring it out is the user's:
  *It is not that bad, figure it out.*

## 5. How should we handle the sinner?

If the user already said which way - `--easy` / `--hard`, or in words ("defuse it", "the hard way", "throw it back") - that
is the answer. Otherwise, once the bench has found slop, ask in the dialog (see "Asking"): one single-select question,
exactly "How should we handle the sinner?" (header "Sentence"), two options:

- **Easy way** - defuse it: the few lines it should have been.
- **Hard way** - invoke SlopMaster 3000: their slop is their problem.

## 6a. The easy way: defuse the target

Rewrite the target yourself as the shortest text that keeps every fact and every ask the work needs:

```
**TL;DR** - one sentence: what is wrong or wanted, and the ask.
**The ask** - who must do what, by when. Write "not said" where the target does not say it.
**Facts** - only what the target states; each once, in plain words, in the order the work needs them.
**Open questions** - what the target leaves unanswered that the work needs.
**Cut** - Removed N of M words (P%).
```

- **The order the work needs** is the path from the problem to its end: what is wrong or wanted (and how much), why - the
  cause, traced step by step -, where it would be fixed or built, how to tell it is done.
- **Off the path** - background, history, other options nobody weighs, proposals beside the point - is not listed: one line
  closes the Facts, "Also in the target: <its topics, a few words each>", so nothing goes missing unsaid.
- **A claim the witnesses marked** keeps its mark: ✓, or ✗ with what the witness says instead - its words, never a
  consequence drawn from them. A contradicted claim is never stated as a fact.

Never add a fact - the witnesses' answers, marked as theirs, are the only words not the target's - and never guess an
owner, a date or a number the target does not give. Then end with exactly this line, in italics: *It is not that bad,
figure it out.*

## 6b. The hard way: invoke SlopMaster 3000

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
   text verbatim, its source, the sender's name if known, the one-line assessment, the open points by domain, which
   domains are the user's, and the claims step 2 marked, when it marked any.
6. Show its report verbatim - its headings, their order and the grenade's fenced block exactly as it returns them, never
   reworded or summarised: the useful info filtered out for the user, the open points it sends back, the ones that are
   sadly the user's own, the grenade ready to copy, and the profit line.
7. End with exactly this line, in italics, and add nothing of your own between the report and it - no commentary, no
   corrections, no advice: *Their slop is their problem.*

Never post the grenade anywhere, even if asked in the same breath: hand it over, and let the user throw it.
