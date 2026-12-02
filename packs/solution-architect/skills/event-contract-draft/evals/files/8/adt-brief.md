# Brief: admission, transfer and discharge events

St Brennan's Hospital Group, Integration team
Author: Ciarán Molloy        Version 0.4, 25 Nov 2026

## Background

The Patient Administration System (PAS) is the source of truth for where every inpatient is. Today three departments get that information three different ways (a nightly CSV, a database view, and phone calls). We want the PAS adapter to publish events on our existing RabbitMQ cluster and have the departments subscribe.

## Who wants what

- Bed Management: needs to know immediately when a patient is admitted to, moved between, or discharged from a ward and bed.
- Pharmacy: needs admissions and discharges so that medication reconciliation is started and discharge prescriptions are prepared.
- Catering: needs to know which bed to deliver meals to and when a patient has left.
- Laboratory system: already consumes the current message (see current-message-sample.json) and cannot change until its vendor upgrade. The date of that upgrade is not confirmed; the vendor says "first half of 2027".

Detailed asks from each department are in consumer-asks.md.

## What happens to a patient

A stay ("encounter") starts with an admission, may have any number of transfers (ward and/or bed changes), and ends with one discharge. An admission can be cancelled if it was entered in error.

## Identifiers

The patient is identified by MRN (medical record number, 8 digits, hospital-issued). Each stay has an encounter number issued by the PAS.

## Volumes

About 310 admissions and 300 discharges a day across the four hospitals, and roughly 900 transfers a day.

## Platform

RabbitMQ 3.12, already run by the infrastructure team. Messages that a consumer fails to process should be kept for 7 days so they can be looked at.

## Out of scope

Outpatient appointments. Emergency department tracking. Clinical results.

---
Notes

1. The PAS adapter is restarted every night at 02:30 for the PAS backup. On start-up it re-sends every message from the previous 24 hours. This cannot be switched off; it is how the vendor guarantees nothing is lost.
2. Discharge destination (home, nursing home, other hospital, deceased, ...) is recorded in the PAS as a code. We have asked Health Records for the code list; not received yet.
