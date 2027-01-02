---
rfc: 0097
title: The evals API key lives in its own environment, and every scheduled run has a cap
status: implemented
date: 2027-01-02
author: sananthanarayan
---

# RFC-0097: The evals API key lives in its own environment, and every scheduled run has a cap

## Problem / use case

The scheduled evals (RFC-0055) wait for an `ANTHROPIC_API_KEY` repository secret. Adding one
does more than turn them on:

- Any workflow on any branch of the repository can read a repository secret.
- It also starts the pull request review (RFC-0061) on every push to a pull request, and lets
  the benchmark (RFC-0095) be started.
- The weekly run has no dollar cap, and the monthly one may spend $20.

The evals would also have scored some replies wrongly. `claude-sonnet-5-5` thinks by default,
and thinking counts toward the reply limit, so a judge that ran out of its 2,000 tokens was
recorded as failing every assertion.

## Fit check

A workflow and a maintainer script change. Nothing in the npm package changes, and the golden
rules hold.

## Proposal

- **The key is a secret of the `evals` environment**, which only `main` may use. The evals job
  names that environment. The pull request review and the benchmark can't see the key, so they
  stay off until someone chooses to give them one.
- **Every run has a cap:** $2 for the weekly run (`EVALS_WEEKLY_BUDGET`) and $8 for the monthly
  one (`EVALS_MONTHLY_BUDGET`). Calls already in flight still finish.
- **The weekly router is `claude-haiku-5-5` at low effort.** Its list price is a tenth of
  `claude-haiku-4-5`'s. No scheduled run had happened yet, so no trend is broken.
- **A reply that was cut off, or a judge that skipped an assertion, is an error**, not a failed
  check. The limits are higher too: 1,024 tokens for the router, 16,000 for the skill and 8,000
  for the judge.

## Alternatives considered

- **A repository secret.** Simpler to add, with the three problems above.
- **No stored key, through workload identity federation.** Safer still, because nothing
  long-lived is stored. It needs setup in the Claude Console and a token exchange in
  `anthropic_api.py`. Worth doing if the key is ever used more widely.
- **The Batch API.** Half the price, but the dollar cap is checked between calls, and a batch
  is committed all at once.

## Decision

Accepted and implemented. The evals start once the owner adds the key:
`gh secret set ANTHROPIC_API_KEY --env evals`. A monthly spend limit on the key's own workspace
in the Claude Console is the backstop if the key ever leaks.
