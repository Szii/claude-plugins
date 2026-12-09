---
description: A ticket about a recurring warning flooding Splunk whose true cause is buried under specific analysis no ask needs - cluster sizes, a licence history, a log-shipper trial, guidelines, observability practice - with one unowned ask at the end. Must be slop (specific is not the same as needed), defused the easy way with the chain brought out in order and the rest in one line.
tags: [end-to-end, easy, slop, kafka]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Skill, Agent, AskUserQuestion, Read, Glob, Grep]
---

This ticket was assigned to me. Is it a slop grenade? If it is, defuse it the easy way.

---

PAY-3290  Splunk ingest on payments-prod

Context
The payments platform runs on the kf-prod-2 Kafka cluster (Kafka 3.6.1, three brokers in eu-west-1a/b/c). The main order
topic, orders.created.v2, has 24 partitions, replication factor 3 and a 7-day retention; the billing-invoicing consumer
group's lag sits at 1.8 s at p99 over the last 30 days. Logs are shipped by the Splunk Universal Forwarder (9.1.2) on every
node, about 210 MB of RAM per forwarder.

Licence history
Our Splunk licence covers 500 GB a day across the company. In March 2025 ledger-service's debug logging pushed the company
412 GB over the licence in one week (post-mortem PM-2025-07), and the post-mortem recommended a log-level review for every
service, which was never done. The licence renewal in 2026 kept the same 500 GB.

Log shipping options
Fluent Bit used 38 MB of RAM per node in the platform team's trial and can drop or sample lines before they leave the node;
the trial on two staging nodes in September cut staging ingest by 23%. Vector was also considered, but it has no approved
Helm chart yet. The Universal Forwarder's licence is bundled with Splunk's.

Log-level guidelines (proposal)
1. ERROR: a request or event failed and someone must act.
2. WARN: something unexpected that the service handled; must be rare.
3. INFO: one line per business event at most.
4. DEBUG: off in production unless switched on for an incident.
5. Every WARN and ERROR carries an id (orderId, invoiceId) so it can be traced.

Observability practice
Mature teams treat logs as a cost centre: structured JSON logging, sampling at the edge, SLO-based alerting instead of
log-based alerting, and a quarterly review of the top log producers per index.

Observations
Since 3 November, billing-service logs about 9,000 WARN lines a night, between 01:00 and 01:40 UTC: "Skipping OrderCreated:
customerUuid missing (orderId=RN-...)". The orderIds are all renewals, so they come from renewal-scheduler, which sends
customerUuid: null with the legacy accountId for subscriptions never migrated to the new accounts store (it has since it
moved off the legacy accounts database). billing-service's BillingEventConsumer checks customerUuid on the way in, logs the
WARN and skips the event, with no retry. Nothing is lost: legacy-invoicer, the nightly batch outside Kafka, still invoices
those subscriptions. payments-prod went over its daily ingest alert three nights in a row.

Next steps
Someone should look into the billing-service warning.
