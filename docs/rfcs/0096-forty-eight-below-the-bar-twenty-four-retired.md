---
rfc: 0096
title: Forty-eight skills below the bar; twenty-four kept after a revision, twenty-four retired
status: implemented
date: 2026-12-02
author: sananthanarayan
---

# RFC-0096: Forty-eight skills below the bar; twenty-four kept after a revision, twenty-four retired

## Problem / use case

The catalogue was re-measured on 1 December against plain `claude-sonnet-5-5`, the model
skills are admitted on. On one trial, 52 of 111 skills were below the bar: both blind judges
preferring the skill in at least half its pairs. A second trial on the same evals left 48
below it ([`below-bar-2026-12-01.json`](../benchmarks/below-bar-2026-12-01.json)).

The rule since [RFC-0091](0091-fable-check-and-eleven-retired.md) is that a skill that loses
gets one revision from the judges' reasons and fresh blind requests, and a skill that loses
twice is removed. This RFC applies that rule to all 48.

## What was done

- **One revision each.** Every skill was revised once from the reasons the judges gave for
  preferring the plain agent. The commonest reason by far was form: the skill imposed its
  full template, tags and verdict words on a request that asked for a few bullets, one page
  or a paste-ready message. Most revisions put a rule ahead of the steps that the request's
  length, shape and reader win. The next commonest were facts the skill added that the input
  did not hold, sums and dates in the input that went unchecked, and files left in chat or
  saved outside the working folder.
- **Fresh requests.** A separate writer, shown only each skill's description, wrote two new
  requests per skill with material and assertions of its own choosing. It did not see the
  skills, the earlier evals or the judges' reasons.
- **Two trials, two judges.** Each revised skill ran against the plain agent on its two
  fresh requests, twice, judged blind by `claude-sonnet-5-5` and `claude-opus-5-5`
  ([`revision-2026-12-01.json`](../benchmarks/revision-2026-12-01.json)).

## Results

**Twenty-four passed and stay, with their revisions:** `accessibility-audit`,
`agent-config-review`, `bundle-size-review`, `council-review`, `dashboard-spec`, `design-doc`,
`eval-harness-generator`, `event-contract-draft`, `information-architecture`, `mcp-pairing`,
`md-to-confluence`, `md-to-xlsx`, `migration-plan`, `nfr-spec`, `research-plan`,
`risk-register`, `run-of-show`, `skill-author`, `skill-review`, `soc2-evidence-map`,
`success-metrics`, `threat-model`, `user-journey-map`, `ux-writing`.

Five of them sit exactly on the bar, at two of four pairs with each judge:
`event-contract-draft`, `mcp-pairing`, `research-plan`, `risk-register` and `run-of-show`.
Nine more are at two of four with one judge. They pass the rule as written, and they are
the first to check at the next re-measurement.

**Twenty-four lost a second time and are retired in 1.23.0:** `agent-adoption-stage`,
`agents-md-generator`, `ai-readiness-assessment`, `ai-usage-policy`, `api-contract-draft`,
`architecture-diagrams`, `brief-intake`, `bug-triage`, `cloud-cost-review`,
`delivery-metrics-report`, `design-system-spec`, `doc-critique`, `furniture-layout`,
`launch-readiness`, `okr-cascade`, `postmortem-generator`, `prd-draft`, `runbook-generator`,
`seating-plan`, `slo-spec`, `sonar-review`, `team-status-report`, `tool-use-schema-writer`,
`tracker-brief-sync`. Each has a record in `catalogue.json` with its figures from both
rounds and what to do instead. Installed copies keep working; `skilldrop outdated` names
them.

`furniture-layout` was the only skill in the `interior-designer` pack, so the pack is removed.
The catalogue has 87 skills in 24 packs.

## The loops that used a retired skill

Three of the retired skills were stages of loops. A loop's result is not its skills'
results, so each loop was measured on its four held-out evals, two trials, as shipped and
with the stage done by the loop itself from steps in its LOOP.md.

| Loop | Stage now done by the loop | Preferred to the plain agent, as shipped (judges 1, 2) | With the stage inline | Cost per run |
|---|---|---|---|---|
| `ship-a-draft` 0.4.0 | intake, critique | 100%, 88% | 100%, 100% | $0.12 → $0.09 |
| `measure` 0.3.0 | sign-off check | 62%, 88% | 75%, 100% | $0.19 → $0.29 |
| `comply` 0.2.0 | sign-off check | 62%, 50% | 75%, 100% | $0.53 → $0.40 |
| `modernize` 0.3.0 | cutover check | 100%, 86% | 100%, 100% | $0.23 → $0.32 |
| `release` 0.6.0 | readiness | 50%, 88% | 75%, 100% | $0.19 → $0.18 |

Every loop was preferred to the plain agent at least as often without the retired skill, so
all three skills are retired and the five loops keep their stages. Two things to read with
the table:

- Eight runs per cell is a small sample. "At least as often" is what it supports; "better"
  is not.
- The judges preferred each loop to its own skills run without it less often than before
  (for example `ship-a-draft`: 100% and 62% as shipped, 12% and 25% inline). The skills-only
  arm changed too, because it no longer contains the retired skills, so the two columns are
  not the same comparison. It is recorded in the benchmark file and is worth watching.

## Other changes

- `md-to-confluence` 0.1.3 uses a token the person hands over for that one publish, sets it
  for one command, never writes it to a file, and says to replace it afterwards. An
  instruction that names the page and says to publish counts as the confirmation when the
  read-only check matches; it still stops when a page exists where a new one was expected.
  Its script keeps footnotes and `<details>` blocks.
- Scripts changed, each with tests: `md-to-xlsx` (times as real values, a total row outside
  the filter), `run-of-show` (`--room`), `risk-register` (`--bands`).
- The tutorial `prd-to-honest-tracker` is removed: three of its four steps ran retired skills.

## Cost

About $152 of model calls: $68 for the 48 skills and $85 for the five loops, each measured
twice.

## Not done

- `latest.json` is not re-measured. It records the 1 December run of the 111 skills that
  existed then.
- The bar is unchanged. Whether "at least half" is high enough, given how many skills pass
  at exactly half, is a separate decision.
