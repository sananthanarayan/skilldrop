---
rfc: 0094
title: agent-loop-design retired; ship-agent writes its own loop spec
status: implemented
date: 2026-11-29
author: sananthanarayan
---

# RFC-0094: agent-loop-design retired; ship-agent writes its own loop spec

## Problem / use case

[RFC-0093](0093-agent-design-skills-and-the-router.md) measured `agent-loop-design` twice on
fresh blind requests against plain `claude-sonnet-5-5`. The shipped 0.1.2 was preferred in 1
of 4 pairs by each judge. A revision that added the single tool loop was preferred in 0 and 1,
and after one further revision from the judges' reasons, in 1 and 1. That is two losses. The
skill was the first stage of the `ship-agent` loop, and a loop's result is not its skills'
results, so the loop was measured before the skill was removed.

## What was measured

`ship-agent` on its four held-out evals, two trials, two judges, twice: as shipped, and with
the loop writing the loop spec itself from six steps in LOOP.md
([`ship-agent-2026-11-29.json`](../benchmarks/ship-agent-2026-11-29.json)).

| `ship-agent` | With `agent-loop-design` | The loop writes the spec |
|---|---|---|
| Loop preferred to the plain agent (judges 1, 2) | 88%, 100% | 88%, 88% |
| Loop preferred to its skills without it | 62%, 62% | 75%, 62% |
| Assertions met by the loop | 75% | 69% |
| Cost per loop run | $0.26 | $0.38 |

## Decision

- **`agent-loop-design` is retired** in 1.22.0. The loop still beats the plain agent in seven
  of eight pairs with each judge without it; judge 2's figure is one pair lower than with it.
- **`ship-agent` 0.2.0** keeps its design stage. The loop writes the spec: the job and a
  done-condition someone can check, what produces and what checks the work, caps on rounds and
  spend, approval before anything irreversible, and where each failure goes. It fixes what the
  owner reported in the design they have before proposing another. `subagent-design` still
  runs when the job fans out.
- **The cost is real and stated:** a loop run costs about 45% more when the loop writes the
  spec, and it meets fewer of its own assertions (69% against 75%).

## Not done

The single tool loop from Anthropic's article is not written into any skill. It lost in both
rounds where it was tried: asked to fix a planner-and-executor agent, the judges preferred the
answer that kept the planner and fixed each failure in the harness.
