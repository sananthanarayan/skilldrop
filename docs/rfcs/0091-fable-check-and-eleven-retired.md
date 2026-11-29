---
rfc: 0091
title: A check on a stronger model, one revision, and eleven skills retired
status: implemented
date: 2026-11-28
author: sananthanarayan
---

# RFC-0091: A check on a stronger model, one revision, and eleven skills retired

## Problem / use case

Every skill here was admitted against plain `claude-sonnet-5-5`. A stronger model follows more
of what a skill says without being told, so a skill that is instructions alone should add less
on one. If that holds, the catalogue carries skills that are about to stop helping.

## Fit check

No new mechanism. The benchmark, the two blind judges, the admission bar (both judges prefer
the skill in at least half its pairs) and the retire-after-two-losses rule are unchanged. A
result on another model starts a revision; it is not a loss. Losses are counted on
`claude-sonnet-5-5`, the model every skill was admitted on.

## What was measured

1. **The check.** The 41 skills with no script that the judges preferred to plain
   `claude-sonnet-5-5` on 5 November ran with both arms on `claude-fable-5-2`: 102 held-out
   evals, one trial ([`fable-5.2-instruction-winners.json`](../benchmarks/fable-5.2-instruction-winners.json)).
   The judges preferred the skill in 40% and 38% of pairs. 22 skills fell below the bar. The
   reason was nearly always that the skill's own structure overrode the length and shape the
   request asked for.
2. **One revision.** All 22 got one rule, ahead of everything else in the skill: the request's
   length and shape win. Each then ran on two fresh evals written blind from its description,
   two trials, against plain `claude-sonnet-5-5`. 8 passed and 14 fell below the bar.
3. **Was it the revision?** The 14 revised skills ran on the held-out evals they were admitted
   on. 8 fell below the bar there too, which is their second loss. 6 still passed, so the rule
   had not hurt them; they had lost once, on fresh evals.
4. **A second revision for the 6,** from the judges' reasons: nothing with a placeholder in it,
   no other skill named in the output, only what the notes support, the repo's own record
   format, counts that are counted, and form answers that argue for the candidate. Two more
   fresh blind evals each, two trials. 3 passed and 3 lost a second time.

Share of pairs in which each judge preferred the skill (judge 1, judge 2), from
[`revision-2026-11-28.json`](../benchmarks/revision-2026-11-28.json):

| Skill | Fresh evals | Evals it was admitted on | Second revision | Decision |
|---|---|---|---|---|
| `business-case` | 100%, 75% | — | — | kept |
| `ai-adoption-rollout` | 75%, 75% | — | — | kept |
| `guide-builder` | 75%, 75% | — | — | kept |
| `observability-plan` | 75%, 75% | — | — | kept |
| `slide-outliner` | 75%, 75% | — | — | kept |
| `agents-md-generator` | 50%, 75% | — | — | kept |
| `data-contract` | 50%, 75% | — | — | kept |
| `refactor-plan` | 50%, 50% | — | — | kept |
| `application-form-answers` | 75%, 25% | 100%, 50% | 100%, 75% | kept |
| `incident-comms` | 0%, 25% | 100%, 100% | 75%, 50% | kept |
| `nfr-spec` | 0%, 75% | 50%, 50% | 50%, 75% | kept |
| `release-notes` | 25%, 50% | 50%, 83% | 38%, 50% | retired, after `release` was measured |
| `adr-generator` | 38%, 75% | 100%, 100% | 25%, 0% | retired |
| `pr-description-writer` | 25%, 25% | 50%, 50% | 25%, 25% | retired |
| `audience-profile` | 25%, 25% | 50%, 0% | — | retired |
| `exec-summary` | 50%, 0% | 25%, 50% | — | retired |
| `prfaq` | 25%, 50% | 0%, 50% | — | retired |
| `reverse-architecture` | 75%, 25% | 0%, 0% | — | retired |
| `role-shortlist` | 62%, 25% | 38%, 25% | — | retired |
| `service-blueprint` | 0%, 0% | 0%, 50% | — | retired, after `clarify` was measured |
| `sonar-onboard` | 25%, 25% | 0%, 0% | — | retired |
| `strategy-analysis` | 0%, 0% | 0%, 0% | — | retired |

## The loops that used a retired skill

`service-blueprint` was the third stage of `clarify`. A loop's result is not its skills'
results, so the loop was measured twice on its four held-out evals, two trials each: as
shipped, and with the loop doing the trace itself from steps in LOOP.md.

| `clarify` | With `service-blueprint` | The loop does the trace |
|---|---|---|
| Assertions met by the loop | 81% | 83% |
| Loop preferred to the plain agent (judges 1, 2) | 75%, 88% | 75%, 88% |
| Loop preferred to its skills without it | 50%, 50% | 62%, 50% |

The loop did as well without the skill. `clarify` 0.2.0 keeps its third stage and its gate, and
the stage names no skill. `contracts/loop.schema.json` now allows a stage with an empty skill
list, which means the loop does that stage itself.

`release-notes` was the third stage of `release`, the one loop on the lifecycle. The same
comparison, on its four held-out evals with two trials each:

| `release` | With `release-notes` | The loop writes the notes |
|---|---|---|
| Loop preferred to the plain agent (judges 1, 2) | 62%, 75% | 75%, 75% |
| Loop preferred to its skills without it | 62%, 62% | 62%, 75% |
| Assertions met by the loop | 87% | 78% |

The blind judges preferred the loop at least as often without the skill. It met fewer of its
own assertions, which the loop's author wrote. `release` 0.5.0 keeps its announce stage, with
the skill's core rules as steps in LOOP.md: only what shipped, what breaks first, nothing the
log doesn't say, and what the reader can now do.

## Decision

- **Eleven skills retired** in 1.20.0, each with a record in `catalogue.json`. Five name a skill
  to use instead. `service-blueprint` and `release-notes` point at their loops. Four name none, because
  asking the agent directly is what beat them: `exec-summary`, `sonar-onboard`,
  `adr-generator` and `pr-description-writer`.
- **Eleven skills kept** with their revisions.
- **Three packs start from a different skill:** `decision-log` (stakeholder-comms),
  `business-case` (product-manager) and `nfr-spec` (solution-architect).
- A retired skill whose name is also an ordinary phrase (`release-notes`) carries
  `ordinary_phrase` in its record, so `validate.py` flags only references that mean the skill.
- `run_bench.py --held-out-since <date>` runs only the held-out evals written on or after a
  day, which is how a revision is measured on its fresh evals.

## What it says

- **None of the eleven had a script.** The plain agent caught the same mismatched figures,
  duplicate postings and missing facts, and kept closer to the format asked for.
- **Most were at the bar, not clear of it, when admitted:** two pairs each, half of them won.
  Fresh evals moved them below it.
- **A request's length and shape should win.** The eleven kept skills all carry that rule now,
  and it is the first thing to check in any instruction-only skill.

## Limits

Two evals and two trials per skill per round. The judges are models, and disagreed on which
side won in several rows above; a skill needed both to stay. The check that started this ran
on `claude-fable-5-2` with one trial.
