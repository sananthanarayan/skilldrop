---
title: From signal to signed-off PRD — the product manager workflow
summary: A PM's full discovery-to-requirements session: sharpen the signal into a brief, test the idea with a business case, cascade OKRs, write the PRD, define metrics, critique before sharing.
kind: tutorial
stage: discover
---

# From signal to signed-off PRD — the product manager workflow

Two skills and four requests you make of the agent directly, one direction: from a vague signal to a PRD that has been tested, measured, and critiqued before anyone else reads it.

Install everything up front:

```bash
npx skilldrop-cli install --pack product-manager
```

---

## Structure the signal

**Skill:** none. Ask the agent directly.

A signal is not a requirement. Before writing anything, have the agent interview you to surface: the problem being solved, who it is for, what success looks like, and what is explicitly out of scope. A PRD written before this step is answering a question no one asked clearly.

**Say:** *"Interview me and write a structured brief for this initiative: [describe what you know]"*

**Output:** A structured brief. Every subsequent skill reads from this.

---

## Test whether it's worth building

**Skill:** `business-case`

The business case forces the question the PRD often skips: *is this worth building at all?* `business-case` puts the arithmetic behind every benefit, includes the option nobody argues for (doing nothing), and names the one assumption that would flip the recommendation. If the case can't be made, the PRD is not ready.

**Say:** *"Write a business case for this initiative: [paste brief]"*

**Why the business case comes before the PRD:** A PRD is a specification investment — it takes time to write and creates expectation once shared. A business case is cheaper, and tests the idea before that investment is made. An idea that fails it does not become a PRD; it goes back to the brief.

**Output:** A recommendation with its numbers. Anything the case can't support is a gap in the brief.

---

## Connect to OKRs

**Skill:** none. Ask the agent directly.

Give the agent the initiative and the team's existing OKRs and ask for the cascade: how this initiative contributes to which objective, and what the key result looks like. A PRD without OKR alignment is a feature without a business case.

**Say:** *"Cascade OKRs for this initiative against our current OKRs: [paste brief and current OKRs]"*

**Output:** Objective alignment + a proposed key result. This feeds into the success metrics step.

---

## Write the PRD

**Skill:** none. Ask the agent directly.

The PRD is now grounded: the brief gives it requirements, the business case has tested the idea, and the OKR cascade ties it to the team's goals. Ask the agent to assemble the PRD from these inputs, not to re-derive them.

**Say:** *"Write a PRD for this initiative using this brief, this business case, and these OKRs: [paste all three]"*

**Output:** A complete PRD. Do not share it yet — it goes through metrics and critique first.

---

## Define success metrics

**Skill:** `success-metrics`

A PRD without metrics is a wish. `success-metrics` takes the PRD and the OKR cascade and produces the measurement plan: leading indicators, lagging indicators, guardrail metrics (things that must not regress), and the data source for each.

**Say:** *"Define success metrics for this PRD: [paste PRD and OKR cascade]"*

**Output:** A metrics table. Attach it to the PRD.

---

## Critique before sharing

**Skill:** none. Ask the agent directly.

Ask the agent to review the complete PRD for argument gaps, unsupported claims, internal inconsistencies, and sections that are vague enough to be interpreted differently by different readers. Ask it to flag, not rewrite, with enough specificity that you know exactly what to fix.

**Say:** *"Critique this PRD. Flag, don't rewrite, and rate each finding HIGH, MEDIUM or LOW: [paste complete PRD with metrics]"*

**What the critique checks vs. a human review:**
- The critique runs before the human review, not instead of it. It catches structural issues (missing rationale, contradictory requirements, undefined terms) so the human reviewer can focus on the strategic and domain questions a model cannot assess.
- A human reviewer reading a PRD that has been through the critique spends their time on "is this the right thing to build?" not "what does this section mean?"

**Gate:** Any finding rated HIGH should be resolved before the PRD is shared. MEDIUM findings are your call; flag them if you leave them in.

---

## The full sequence

```
brief → business-case → OKR cascade → PRD → success-metrics → critique
```

The idea is tested before the PRD is written. The PRD is critiqued before it is shared. The sequence saves review cycles — every gate catches something cheap to fix now and expensive to fix after the PRD has set expectations.
