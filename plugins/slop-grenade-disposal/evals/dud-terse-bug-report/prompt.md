---
description: Not a slop grenade - a terse, rough, human bug report with a repro, a log line, an owner and a deadline. Short and rough is never slop - a dud, no dialog.
tags: [dud, not-slop, jira]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Skill, Agent, AskUserQuestion, Read, Glob, Grep]
---

A colleague sent me this ticket. Is it a slop grenade?

---

checkout 500s when cart has a gift card AND a discount code.
repro: any gift card + code SUMMER10 -> Pay -> 500
log: NullPointerException at DiscountCalculator.java:88 (giftCard.getCurrency() is null)
started after 4.12.0 went out yesterday. @dana can you take it? blocks friday's release
