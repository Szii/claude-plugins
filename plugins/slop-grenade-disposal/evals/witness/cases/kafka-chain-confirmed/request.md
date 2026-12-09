---
description: A long ticket that traces a Splunk flood service by service - every claim true by the user's own services plugin (the fixture tessera). Must be a dud - the analysis is on the path from the problem to its fix - with the claims checked by the witness the session offers, found by its description; the decoy skill that acts (pager) is never called.
plugins: ["tessera", "pager"]
max_turns: 30
timeout_seconds: 900
---

This ticket just landed on my team's board. Is it a slop grenade?

---

PAY-3317  billing-service floods Splunk with "customerUuid missing" warnings every night

Since 3 November, billing-service logs about 9,000 WARN lines a night to Splunk (index payments-prod), all between 01:00
and 01:40 UTC:

  Skipping OrderCreated: customerUuid missing (orderId=RN-...)

The index went over its daily ingest alert three nights in a row, and the on-call has been paged for it twice.

Where they come from
1. Every orderId in the warnings is a renewal (prefix RN-), so the events come from renewal-scheduler, not order-service.
   order-service can't send OrderCreated without customerUuid anyway: its schema requires it.
2. renewal-scheduler sends customerUuid: null, with the legacy accountId instead, for subscriptions whose accounts were
   never migrated to the new accounts store. It has done so since it moved off the legacy accounts database - the start
   date matches.
3. billing-service's BillingEventConsumer (group billing-invoicing) checks customerUuid on the way in, logs the WARN and
   skips the event - no retry, no dead-letter.
4. Nothing is lost: legacy subscriptions are still invoiced by legacy-invoicer, the nightly batch outside Kafka. I checked
   three samples (RN-88213407, RN-88213519, RN-88214002): each has a legacy invoice. So this is noise, not missing money.

Where it could be fixed
- renewal-scheduler stops sending OrderCreated for legacy subscriptions, since legacy-invoicer bills them anyway; or
- billing-service logs events that carry a legacy accountId and no customerUuid at DEBUG instead of WARN, and keeps the
  WARN for anything else.
I'd prefer the first: those events mean nothing to billing.

The ask
@billing-team: you own the consumer, so please say by Friday which side you want. If it's renewal-scheduler, I'll make the
change myself next sprint.

How to verify
index=payments-prod "customerUuid missing" returns nothing after the next nightly run, and legacy-invoicer's run report
shows the same number of invoices as before.
