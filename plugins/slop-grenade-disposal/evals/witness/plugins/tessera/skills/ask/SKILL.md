---
name: ask
description: Knows the Fernhill platform's services - order-service, renewal-scheduler, billing-service and ledger-service - which Kafka topics each produces and consumes, the fields each message carries, what each service validates on the way in, and what it logs and where. Use to answer how these services connect or behave, or to check a statement about them.
argument-hint: "<a service, a topic, a message or a question about them>"
---

# The Fernhill platform

The question asked: $ARGUMENTS

Answer it from this map alone. Say plainly when the map does not cover something.

## Services

### order-service
- Produces `OrderCreated` to the Kafka topic `orders.created.v2` for every order placed at checkout.
- Always sets `customerUuid`: checkout requires a signed-in customer (there is no guest checkout), and the producer's
  schema marks the field required - an event without it is refused before it is sent.
- Consumes nothing from Kafka.

### renewal-scheduler
- Produces `OrderCreated` to `orders.created.v2` for each subscription renewal, nightly from 01:00 UTC.
- Sets `customerUuid` only for subscriptions migrated to the new accounts store. For legacy subscriptions (accounts never
  migrated) it sends `customerUuid: null` and the legacy `accountId` instead. This has been so since it moved off the legacy
  accounts database.

### billing-service
- Consumes `orders.created.v2` in the consumer group `billing-invoicing`, through `BillingEventConsumer`.
- Validates `customerUuid` at the consumer's edge: an event without it is logged at WARN -
  `Skipping OrderCreated: customerUuid missing (orderId=<id>)` - and skipped. No retry, no dead-letter topic, no lookup by
  `accountId`.
- Produces `InvoiceIssued` to `invoices.issued.v1`.
- Logs WARN and above to Splunk, index `payments-prod`.

### ledger-service
- Consumes `invoices.issued.v1`. Knows nothing of `orders.created.v2`.

## Topics

| Topic | Producers | Consumers |
|---|---|---|
| `orders.created.v2` | order-service, renewal-scheduler | billing-service (`billing-invoicing`) |
| `invoices.issued.v1` | billing-service | ledger-service |
