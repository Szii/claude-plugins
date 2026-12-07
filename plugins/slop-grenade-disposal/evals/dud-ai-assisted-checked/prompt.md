---
description: Not a slop grenade - a tidy, headed PR description that reads AI-assisted but was plainly checked (exact line, a test named, the test run and a staging query with numbers, one owned question). AI help is not the crime - a dud, no dialog.
tags: [dud, not-slop, pr, ai-assisted]
max_turns: 15
timeout_seconds: 600
allowed_tools: [Skill, Agent, AskUserQuestion, Read, Glob, Grep]
---

Got this pull request to review. Slop grenade?

---

Fix overdue invoices paid on their due date

## Problem
`GET /api/v2/invoices?status=overdue` lists invoices paid on their due date as overdue. `InvoiceRepository.findOverdue`
compares `paid_at < due_date`, where `due_date` is midnight UTC and `paid_at` is stored in local time, so a payment at
23:30 CET on the due date counts as late.

## Fix
Compare `paid_at::date <= due_date` instead (`InvoiceRepository.java`, line 142). Added the test
`findOverdue_paymentOnDueDateLateEvening_notOverdue`, covering a payment at 23:30 CET.

## Checked
- `./gradlew test` passes locally (412 tests).
- Ran the query against Monday's staging snapshot: 37 invoices drop out of the overdue list, all paid on their due date.

## Question
@marek: the billing report (`reports/overdue.sql`) has its own copy of this comparison. Fix it here or in a follow-up?

Files changed: src/billing/InvoiceRepository.java (+1 −1), src/test/billing/InvoiceRepositoryTest.java (+24 −0)
