---
rfc: 0093
title: The rest of the fold-your-subagents guidance, measured, and the model router removed
status: implemented
date: 2026-11-29
author: sananthanarayan
---

# RFC-0093: The rest of the fold-your-subagents guidance, measured, and the model router removed

## Problem / use case

`subagent-design` 0.2.0 took the core of Anthropic's article *Building agents: when to fold
subagents into your main agent loop* (October 2026). A point-by-point check found parts it
left out, and one thing in this repo the article argues against:

- what the end-to-end eval must contain, and what to track before and after a fold;
- per-user permissions and preconditions as checks inside tools, not a reason for another agent;
- who owns what when several teams contribute to one agent;
- reference material behind a lookup, not pasted into prompts;
- the single tool loop itself: one model and one context, limits in the harness, a plan the
  model writes and revises;
- `model-router`, an agent on the light tier that picks a model and runs a skill on a subagent:
  a router in front of a capable model, never measured against running the skill directly.

## What was measured

Every change went to fresh blind requests against plain `claude-sonnet-5-5`, two trials, two
judges. The requests were written by an agent that saw only each skill's description and was
told nothing about which flaws to plant
([`agent-design-2026-11-29.json`](../benchmarks/agent-design-2026-11-29.json)).

| Skill | Round 1 (judges 1, 2, of 4 pairs) | Round 2, one revision from the judges' reasons |
|---|---|---|
| `subagent-design` | 2, 2 | 3, 4 |
| `agent-loop-design` with the single tool loop added | 0, 1 | 1, 1 |
| `agent-loop-design` 0.1.2, as shipped, on the round 1 requests | 1, 1 | — |

**The router** ([`model-router-2026-11-29.json`](../benchmarks/model-router-2026-11-29.json)):
nine skills with no script, three per declared tier, drawn with a fixed seed. Each ran its
first held-out eval twice directly on `claude-sonnet-5-5` and twice through the router.

| | Direct | Through the router |
|---|---|---|
| Preferred, judge 1 | 17 of 18 | 1 of 18 |
| Preferred, judge 2 | 17 of 18 | 1 of 18 |
| Cost of the 18 runs | $1.67 | $2.87 |
| Mean time per run | 37 s | 82 s |

On the light tier the router was cheaper ($0.30 against $0.50) and lost every pair. The judges
cited the routing line it prints, and relayed answers that were longer and less accurate.

## Decision

- **`subagent-design` 0.3.0 ships.** A new `reference.md` holds the folding detail: the eval's
  contents, the order to fold in, where each thing a subagent held goes, and ownership across
  teams. SKILL.md gains the permission distinction, four anti-patterns, and two rules from the
  judges: build the eval from what the team already records, and follow a decision the user
  has stated.
- **`model-router` is removed.** `route.py` and `model-routing.json` stay: they say which tier
  a skill needs, and the user picks the model.
- **The single tool loop is not added to `agent-loop-design`.** The revision lost both rounds.
  The shipped version lost on the same requests, so the skill has lost twice on fresh
  requests. It is a stage of the `ship-agent` loop, so it stays at 0.1.2 until that loop is
  measured with and without it, as `clarify` and `release` were in RFC-0091.

## What it says

- **Two pieces of the article's advice lost when applied as written.** "About ten golden
  tasks" lost to replaying a few hundred of a team's own logged cases; removing a team's
  planner lost to fixing each failure they reported in the design they had. Both are in the
  skill now as the judges' version.
- **The article's own method held:** measure, change one thing at a time, keep what holds up.
  It removed a router from this repo.

## Limits

Two requests and two trials per skill per round. The router sample is nine skills, none with
a script; a skill whose script does the work may route differently.
