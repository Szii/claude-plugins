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

```mermaid
flowchart TD
    A((Incoming!)) --> B[Summon the slop judges]
    B --> C[Judge the target]
    C --> D{Is the target<br/>really a slop grenade?}
    D -- No --> X((It is not that bad,<br/>figure it out))
    D -- Yes --> E{How should we<br/>handle the sinner?}
    E -- Easy way --> F[Defuse the target]
    F --> X
    E -- Hard way --> H[Assess what it is about<br/>and the domains of its open points]
    H --> R{Does your reference<br/>settle every domain?}
    R -- No --> Q[Ask which domains are yours,<br/>offer to save the answers]
    Q --> G[Invoke SlopMaster 3000]
    R -- Yes --> G
    subgraph S[SlopMaster 3000]
        direction LR
        S1((The grenade<br/>strikes back)) --> S2[Filter out<br/>the useful info] --> S3[Find the open points outside<br/>your responsibility] --> S4[Slopify them<br/>to oblivion] --> S5((Profit))
    end
    G --> S
    S --> Y((Their slop is<br/>their problem))
```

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

A GitHub pull request, issue or one comment of it (by its `#issuecomment-` link) is read with `gh`; a Jira ticket through a
connected Jira tool, or pasted. `--easy` or `--hard` skips the question of how to handle the sinner.

## The bench

| Judge | Asks |
|---|---|
| The Accountant | How many words does each fact cost the reader? |
| The Bailiff | Who must do what - and could the sender have answered it themselves? |
| The Sommelier | Did the one who sent it read it? |

Two `SLOP` verdicts make it live. All three are told the same thing: AI help is not the crime, unread work handed on is, and
when in doubt the verdict is NOT SLOP. The grenade is for the guilty.

## The easy way

The target defused: a one-line TL;DR, the ask (who, what, by when - "not said" where it doesn't say), the facts, the open
questions, and how many words were cut. Nothing added, nothing guessed.

## The hard way

Everyone is responsible for something, so first it finds out what is yours. It says what the grenade is about and sorts its
open points into **domains** - the areas someone owns: "the checkout service's API", "release testing", "the product
requirements for exports". Domains your responsibilities reference already settles are settled; the rest you tick in a
checkbox dialog, "Which of these domains are yours?", and it offers to save your answers so it won't ask about them again.
(The easy-or-hard choice is the same kind of dialog, with one pick.)

Then SlopMaster 3000 gives you:

- **Filtered out - for your eyes only**: the useful info, which the grenade leaves out.
- **Returned to sender**: every open point in a domain that is not yours.
- **Sadly yours**: the points in your domains. It is honest about these.
- **The grenade**: the reply, ready to copy. Polite to a fault, enormous, empty: every point back as a clarifying question,
  a Stakeholder Alignment Matrix where every owner is the sender, a sync for them to schedule. No insults, no false
  statements, no promises on your behalf.
- **Profit**: the reading time handed back.

### Your responsibilities reference

The reference is there so SlopMaster 3000 doesn't have to ask: `responsibilities.md` in `~/.claude/slop-grenade-disposal/`
(every project) or `.claude/slop-grenade-disposal/` (one project, which wins), with your domains under "Mine" and "Not
mine" - see [the template](skills/incoming/references/responsibilities-template.md). Write it yourself, or let it grow from
your answers: each grenade asks only about domains it hasn't seen yet.

## A word of caution

The grenade is a joke that works because the sender recognises their own kind of text. Throw it at the right person, and
keep the easy way for everyone else.
