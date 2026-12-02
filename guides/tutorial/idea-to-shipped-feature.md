---
title: From idea to shipped feature
summary: A product idea moves through all five lifecycle stages — find the problem, design, build, release, run it — with each gate refusing until its conditions are met.
kind: tutorial
stage: release
---

# From idea to shipped feature

A customer request becomes a shipped feature. This walkthrough takes one idea through all five lifecycle stages and shows a real refusal at every gate. The refusals are the point: a gate that always passes is decoration. One stage runs as a loop (`release`). Finding the problem, deciding how to build it, building it and running the service run as skills in order: their loops were retired, because on held-out evals the same skills used without the loop were preferred.

Install the loop and the packs whose skills cover the other stages:

```bash
npx skilldrop-cli install --loop release
npx skilldrop-cli install --pack solution-architect
npx skilldrop-cli install --pack core
npx skilldrop-cli install --pack dev-team
npx skilldrop-cli install --pack product-manager
npx skilldrop-cli install --pack sre-oncall
```

The [operating model](../explanation/operating-model.md) shows the same five stages on one page.

The feature: *"Let users export their data as a CSV."*

---

## The situation

A product manager receives the same request from three enterprise customers in a quarterly review: they need to export their account data for internal reporting. The PM wants to take it through every stage — not because the feature is complex, but because it touches data export, which means security and compliance matter.

---

## Find the problem: the requirement you agree to

### `requirements-interview`

The PM runs `requirements-interview` with the three customer requests as input. The skill surfaces ambiguities: which data, which users, what format, what size limits, what latency expectation?

After a short interview, the structured requirement:

> "Authenticated users can export all data associated with their account as a CSV file. Export must complete within 60 seconds for accounts with fewer than 100,000 rows. Files are available for 24 hours after generation. No PII from other accounts may appear in the file."

### The PRD

The PM asks the agent to draft the PRD from the requirement. The PRD draft includes:

- User story: "As an account owner, I can download my data as CSV so that I can use it in my own reporting tools."
- Acceptance criteria: users can trigger export, receive a download link, and the file contains only their data.
- Out of scope: real-time exports, partial exports by date range.

### Success metrics

The PRD's success metrics: download completion rate (target: >98%), zero data-leakage incidents, p95 export time <45s for accounts under 100k rows.

### You agree the requirement, after one revision

The PM reads the PRD before anyone designs against it, and sends it back once:

```
Acceptance criteria are under-specified. "Contains only their data" is not
testable — the criteria must name the tables/fields in scope and explicitly
state that cross-account rows are rejected at the query layer, not filtered
after retrieval.
```

The PM tightens the criteria: the export query is scoped to `WHERE account_id = :current_user_account_id`, cross-account filtering is enforced at the query layer not application layer, and the field list is enumerated. The requirement is now specific and testable, and the PM agrees it. Design starts.

---

## Decide how to build it: skills in order, then `council-review`'s panel

### The architecture

The engineer asks the agent for the architecture, with a diagram, from the ratified requirement. The agent proposes the export pipeline:

1. User triggers export via API endpoint
2. Job is enqueued in a background job queue (async, not synchronous — avoids 60s HTTP timeout risk)
3. Job queries the database, streams rows to S3 as CSV
4. Pre-signed URL (24h expiry) is sent to the user by email

### The decision record

Ask the agent for an ADR in the repo's format. It records the key decision: async job queue over synchronous HTTP response.

> **ADR-012: Use async export jobs over synchronous response**
> Context: CSV exports can take up to 60s for large accounts. A synchronous HTTP response risks timeout at the load balancer or client.
> Decision: Enqueue a background job. User receives an email with a pre-signed S3 URL when the export is ready.
> Consequences: Users wait for an email rather than a direct download. Export status polling endpoint needed.

### `threat-model`

`threat-model` runs against the architecture and flags a risk:

> **Risk: Pre-signed URL expiry window is 24 hours.**
> A URL forwarded by mistake (e.g., shared in a support ticket) gives access to the user's data for up to 24 hours. Consider a shorter expiry (4h) with a re-generation endpoint, or add download event logging so leaked URLs are detectable.

The ADR is updated: expiry shortened to 4 hours; a download event log is added to the architecture.

### The review panel — PROCEED WITH CONDITIONS

`council-review` runs with devils-advocate, security-reviewer, and code-quality agents:

```
PROCEED WITH CONDITIONS

security-reviewer: The pre-signed URL expiry fix addresses the primary data
  exposure risk. Condition: every export generation and every download must
  be written to an immutable audit log (account_id, timestamp, IP, action).
  This is non-negotiable for enterprise compliance.

devils-advocate: The async model is correct but the email delivery path is
  now a dependency. Condition: document what happens if the email fails —
  users need a way to retrieve their export without re-triggering.
  A "recent exports" page in the UI satisfies this.

code-quality: No objection. The ADR captures the trade-offs clearly.
```

The team adds the audit log to the architecture and a "recent exports" page to the PRD. Back to the panel:

```
PROCEED
Conditions met. Proceed to build.
```

---

## Build it: skills in order, then `pre-merge-review`'s gate script

### `user-story-splitter`

`user-story-splitter` breaks the PRD into four implementation stories:

1. **Job queue**: background worker, job schema, retry logic
2. **S3 upload**: streaming CSV writer, pre-signed URL generation, 4h expiry
3. **Email notification**: trigger on job completion, link in email, fallback to "recent exports" page
4. **Audit log**: immutable log writes on export trigger and download events; read path for compliance team

### `feature-implement-loop`

Each story runs through `feature-implement-loop`, then `pre-merge-review`: implement → test → review.

Stories 1–3 pass `pre-merge-review` on first submission.

Story 4 (audit log) is blocked:

```
pre-merge-review: NOT READY

code-quality: The audit log write has no test coverage for the failure path.
  If the log write fails, the current implementation silently swallows the
  error and the export proceeds. For an immutable compliance log this is
  incorrect — a log write failure must either halt the export or raise a
  high-severity alert. Neither is implemented.
```

The engineer adds a test for the audit log failure path and makes the export fail closed (job is marked failed; user sees an error and is asked to retry). Re-gating:

```
pre-merge-review: READY
Audit log failure path is tested and handled correctly. Proceed to ship.
```

The engineer merges, and the `release` loop takes the change from there.

---

## Ship it: the `release` loop (G3: a readiness check, then G3.1: a human go/no-go)

### `migration-plan`

`migration-plan` stages the rollout behind a feature flag: internal accounts first, then the three enterprise customers who asked, then everyone. The rollback for every phase is the same: turn the flag off. Exports are read-only, so there is no point of no return.

### The readiness check

```
G3 REVISE

Data and privacy: not met. Exports land in S3 with customer data and no
  deletion rule, so every CSV ever generated stays in the bucket. Add a
  lifecycle rule that deletes export objects after 24 hours, matching the
  4h link expiry with margin. Closed by: migration-plan (add the rule to
  phase 0).
Rollback: met. Detection: met (job failure rate alert). Response: met.
```

The team adds the lifecycle rule and re-gates:

```
G3 PROCEED
```

### The release notes

The loop drafts the customer-facing note ("Export your account data as CSV from Settings") and the internal note listing the flag, the bucket rule and the alert.

### The go/no-go call

```
G3.1 RECONSIDER

Ready, but the quarter-end freeze starts tomorrow and the on-call
engineer for exports is out. Ship on Monday.
```

On Monday the release owner records `G3.1 PROCEED`, and the flag opens in three steps over the week.

---

## Run it: from a silent failure to a changed runbook

### Post-ship monitoring

Two weeks after launch, the export logs show adoption: 340 exports in the first two weeks, 99.1% completion rate, p95 latency 38s. The "recent exports" page is used in 12% of sessions, confirming the fallback was worth building.

### Incident

On day 18, a silent failure pattern emerges: export jobs for accounts with files attached (stored as binary BLOBs) fail at the streaming step with no user notification. The 500s are logged but no alert fires because the job failure rate (0.3%) is below the alert threshold.

The on-call engineer triages the issue, with `incident-comms` drafting the customer note: the CSV writer does not handle binary columns — it attempts to encode BLOBs as UTF-8 and silently fails. Affected accounts have files attached. The fix: skip binary columns with a warning in the CSV header.

### The postmortem

The on-call engineer asks the agent for the postmortem from the incident notes, ending in a runbook delta:

```
Postmortem filed. Runbook delta:
- Add BLOB column handling to the export worker's known-failure section
- Add a per-job completion alert (not just aggregate rate) to the
  detection signals — silent per-job failure was the root cause of the
  delay in detection
- Update threat model: binary columns in user data were not enumerated
  as a risk surface
```

The on-call engineer has the agent apply the delta to the runbook, and adds the per-job alert with `observability-plan`. The updated runbook and a new threat model entry (binary column handling) are committed, and the engineer closes the incident.

---

## What the gates prevented

| Gate | What it blocked | What would have happened without it |
|---|---|---|
| The PM's revision of the PRD | Untestable acceptance criteria ("contains only their data") | Query-layer enforcement would have been an assumption, not a requirement — cross-account data leakage possible |
| The review panel's PROCEED WITH CONDITIONS | Missing audit log; no fallback if email fails | No compliance audit trail; users with failed emails would have no way to retrieve their export |
| `pre-merge-review` NOT READY | Audit log failure path silently swallowed | A log write failure during export would have been invisible — compliance gap, no alert |
| G3 REVISE | Exports kept in S3 with no deletion rule | Every customer's data export would have stayed in the bucket indefinitely |
| G3.1 RECONSIDER | Launching into the quarter-end freeze without the on-call engineer | A first-week problem would have landed on someone who did not know the export path |
| The postmortem's runbook delta | Binary column handling not in threat model; per-job alerting missing | Next binary-column incident would have gone undetected for the same reason |

The gates did not slow the feature down. The PM's revision caught a testability gap in the acceptance criteria — that conversation would have happened anyway, just later and more expensively in code review. The panel's conditions added the audit log before build started, not after a compliance audit found it missing. `pre-merge-review`'s gate script caught a silent failure mode in a compliance-critical path. G3 kept customer data from piling up in a bucket, and G3.1 moved the launch by three days, not three weeks. The postmortem's delta closed a gap the threat model did not anticipate.
