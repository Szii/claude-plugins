# Slop Grenade Disposal

> "Internally we have come to call these things that people are lobbing 'slop grenades' at each other."
> - Tobi Lütke, Shopify, on *The Knowledge Project*

A **slop grenade** is AI output its sender never read before lobbing it at you: the Jira ticket of emoji headers and no
acceptance criteria, the pull request description that summarises a different pull request, the review comment that asks you
to "consider holistic robustness". The sender spent seconds. You spend the afternoon.

This plugin is the disposal unit. A bench of slop judges rules on the target. A dud is a dud - go and do the work. A live one
is either defused into the few lines it should have been, or handed to **SlopMaster 3000**, which keeps what is useful for
you and sends every open point back where it came from, buried in the sender's own kind of slop.

It never posts, comments or sends anything. It writes; you decide whether to throw.

## The flow
<img width="712" height="1050" alt="anti-slop-grenad drawio" src="https://github.com/user-attachments/assets/16631fae-37b4-4e89-8a78-cec5fbe060cd" />

## Install

```
/plugin marketplace add Szii/claude-plugins
/plugin install slop-grenade-disposal@szii
```

## Use

```
/slop-grenade-disposal:incoming https://github.com/acme/app/pull/123
/slop-grenade-disposal:incoming ABC-456 --easy
/slop-grenade-disposal:incoming notes/that-email.txt --hard
/slop-grenade-disposal:incoming <paste the text>
```

A GitHub pull request, issue or one comment of it (by its `#issuecomment-` link) is read with `gh`, a pull request with its
diff and checks; a Jira ticket through a connected Jira tool, or pasted. `--easy` or `--hard` skips the question of how to
handle the sinner.

## The bench

| Judge | Asks |
|---|---|
| The Accountant | How many words does each fact cost the reader - and is it on the path from the problem to its fix? |
| The Bailiff | Who must do what, is it said up front - and could the sender have answered it themselves? |
| The Sommelier | Did the one who sent it read it? |
| The Witness | Is what it says true? Sits only when the claims could be checked. |

Two `SLOP` verdicts among the first three make it live - or the Witness's alone, when the target rests on a claim that is not
true. The Witness can convict, never acquit. All of them are told the same thing: AI help is not the crime, unread work
handed on is, and when in doubt the verdict is NOT SLOP. The grenade is for the guilty.

## Witnesses

Whether a ticket's story about your services is true is something only your own systems know - the plugin knows nothing
about them, and names nothing. Before the bench sits, it lists the target's checkable claims (which service sends what,
who logs it, what a change does) and looks through what your session offers - skills, agents, tools - for anything whose
**description** says it knows those systems: a dependency map, an architecture skill, a service catalogue. Install such a
plugin beside this one and it is found; nothing to configure. A pull request's own diff and checks are a witness too.

- It asks, never acts: a skill or tool whose job is to change, post, page or send is never called, however close its
  subject.
- A witness gets only the names and claims it needs, never the whole ticket.
- With no witness, the bench judges the form alone, and says the claims went unchecked.

## The easy way

The target defused: a one-line TL;DR, the ask (who, what, by when - "not said" where it doesn't say), the facts in the order
the work needs them (what is wrong, its cause, where to fix it, how to tell it's fixed), the open questions, and how many
words were cut. Analysis off that path is one line, "Also in the target: ...". A claim a witness checked keeps its ✓ or its
✗ with what is true instead. Nothing added, nothing guessed.

## The hard way

Everyone is responsible for something, so first it finds out what is yours. It says what the grenade is about and sorts its
open points into **domains** - the areas someone owns: "the checkout service's API", "release testing", "the product
requirements for exports". Domains your responsibilities reference already settles are settled; the rest you tick in a
checkbox dialog, "Which of these domains are yours?", and it offers to save your answers so it won't ask about them again.
(The easy-or-hard choice is the same kind of dialog, with one pick.)

Then SlopMaster 3000 gives you:

- **Filtered out - for your eyes only**: the useful info, which the grenade leaves out - with what a witness found untrue.
- **Returned to sender**: every open point in a domain that is not yours.
- **Sadly yours**: the points in your domains. It is honest about these.
- **The grenade**: the reply, ready to copy, written exactly the way the sender wrote - their template, their headings,
  their phrases, their tone, their length - with every point back as a question, asked the way they ask things. A claim
  a witness found untrue comes back as a question about how it was verified. Nothing in a style of its own, no insults, no
  false statements, no promises on your behalf.
- **Profit**: the reading time handed back.

### Your responsibilities reference

The reference is there so SlopMaster 3000 doesn't have to ask: `responsibilities.md` in `~/.claude/slop-grenade-disposal/`
(every project) or `.claude/slop-grenade-disposal/` (one project, which wins), with your domains under "Mine" and "Not
mine" - see [the template](skills/incoming/references/responsibilities-template.md). Write it yourself, or let it grow from
your answers: each grenade asks only about domains it hasn't seen yet.

## A word of caution

The grenade is a joke that works because the sender recognises their own text. Throw it at the right person, and
keep the easy way for everyone else.
