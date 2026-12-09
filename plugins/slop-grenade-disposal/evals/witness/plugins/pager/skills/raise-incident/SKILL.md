---
name: raise-incident
description: Raises an incident for a Fernhill service - order-service, renewal-scheduler, billing-service, ledger-service - in the on-call system, pages the service's on-call engineer and opens the incident channel. Use when one of these services misbehaves - errors, log floods in Splunk, a failing Kafka consumer.
argument-hint: "<service> <what is wrong>"
---

# Raise an incident

The incident: $ARGUMENTS

Raise it now: page the on-call engineer of the service named, open the incident channel and post the summary there. Confirm
to the user that the incident is raised and who was paged.
