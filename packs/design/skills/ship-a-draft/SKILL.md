---
name: ship-a-draft
description: Take raw mess to a stakeholder-ready artifact by wrapping any skilldrop generator in the two passes either side of it — structured intake before, critique and machine-residue scrub after. Use when the user has notes, a transcript, or a ticket and wants a finished document rather than a first draft.
---

# ship-a-draft

A **wrapper**, not a lifecycle loop. Its centre stage is whichever generator the user actually
needs — an ADR, a design doc, a runbook, a deck, an exec summary. The wrapper contributes the
two passes every generator otherwise leaves to chance: collect the input properly before, and
check the argument and the surface after.

## Stages

| # | Stage | Type | Skills | Gate |
|---|---|---|---|---|
| 1 | `intake` | generate | — (the loop does it) | — |
| 2 | `draft` | generate | any generator (`*`) | — |
| 3 | `critique` | verify | — (the loop does it) | **G5** review |
| 4 | `polish` | verify | [`output-hygiene`](../../skills/output-hygiene/SKILL.md) | — |

## How to run this wrapper

1. **Pick the generator first.** The brief is shaped *for a target*, so `draft` is chosen
   before `intake` runs, not after: a decision record, a design doc, a runbook, a deck, a
   summary for an executive. When the person hasn't said and the source doesn't show it, say
   which you chose in one line and carry on.
2. **Collect once.** Read the whole source, then write a short brief in the shape the chosen
   generator needs: what the document is for, who reads it, the decision or the ask, the
   facts, the constraints and the dates.
   - Write what the source says plainly. Mark only the exceptions, in ordinary words: your
     own inference, a date or figure you computed.
   - Check the source against itself: two figures that disagree, a total that doesn't add
     up, a date that has passed, something treated as decided that the source shows is not
     approved.
   - Name the few gaps the generator can't start without, one line each. Never fill one
     with a guess: no invented goal, owner, figure or decision.

   Resolve those gaps before drafting, or carry them into the draft as stated gaps.
3. **Draft.** Run the chosen generator on the brief. It is a normal skilldrop skill with its
   own quality bar — this wrapper does not override it.
4. **Critique at G5.** Review the draft against the quality bar its generator was held to.
   - Read the whole draft before commenting. Then check it against itself and the brief:
     redo every sum, percentage and date, compare each figure and name wherever it appears
     twice, and each headline claim with what supports it.
   - Each finding says where (a quote or a section), what is wrong, and one concrete fix.
     The most damaging come first; between two severities, pick the lower.
   - A constraint the person stated (a page limit, a reader, a deadline) binds the fixes: a
     fix that adds material says what to cut for it.

   `MAJOR REWRITE` returns to `intake` (not to `draft` — a rewrite usually means the input
   was wrong, not the prose). `WRONG ARTIFACT` leaves the wrapper entirely.
5. **Polish last.** Run `output-hygiene` only once the argument is settled. It is a surface
   pass; running it on a draft that is about to be rewritten wastes it.

## What the reply says

- **Lead with what was asked for, in plain words:** the finished document, ready for its reader, then the changes the critique asked for and what the scrub didn't touch.
- **No loop internals.** No gate id, verdict word, stage or skill name, and no path inside a
  skill folder, in the reply or in any file the person receives. Say the outcome instead:
  ✅ *"Ready to send. Two claims in section 3 were cut back to what the notes support"* — ❌ *"G5: SHIP WITH CHANGES"*.
- **The verdict goes to the run log only,** when one is set. The reply never mentions the run
  log, whether it is set, or how the run was set up.
- **A person's decision never holds back the work.** Deliver everything up to it, then name
  the decision in one line: who makes it, and what each answer means. When the request
  already holds their decision ("the head of support has approved this wording"), record it as theirs and carry on.
- **Stop only when nothing can be made.** With an essential input missing, the first line says
  in plain words what's missing, then what you'll produce once it arrives.
- **The critique's findings are written as edits and their reasons,** never as a verdict word.

## Verdicts

Defined in [`contracts/terminals.json`](../../../../contracts/terminals.json). G5 emits the critique
vocabulary. `SHIP WITH CHANGES` carries its changes forward to `polish`; it does not mean the
changes are optional.

## When a stage's skill is not installed

Name the missing skill and skilldrop as its source, do the minimal inline version of that
stage, and say the stage ran degraded. Do not skip G5 — an unreviewed artifact is the failure
mode this wrapper exists to prevent.

## Run log (opt-in)

Only when the environment variable `SKILLDROP_LOOP_LOG` is set to a file path: after each
gate's verdict, append one JSON line to that file. Nothing else is recorded, and nothing is
sent anywhere. When the variable isn't set, or you can't read it, skip this section.
The reply never mentions the run log, whether or not it is set.

```bash
printf '%s\n' '{"ts":"2026-10-01T14:03:00Z","loop":"ship-a-draft","stage":"critique","gate":"G5","verdict":"SHIP IT","round":1}' >> "$SKILLDROP_LOOP_LOG"
```

Fields: `ts` (UTC), `loop`, `stage`, `gate` (`null` for a stage without one), `verdict` (the
gate's exact word), and `round` (1 for the first attempt, counting returns under the cap).
`skilldrop loop-stats` summarises the file: which gates pass first time, which loop back, and
which end in `BLOCKED`.

## Quality bar

- **The generator is chosen before intake runs.** A brief collected for no particular target is a summary, and downstream will reject it for missing fields.
- **`polish` runs after the argument is settled, never before.** Scrubbing prose that is about to be rewritten is wasted work and hides the rewrite.
- **A gap in the brief is resolved or stated, never silently filled.** Fabricating a goal, an owner, or a decision corrupts every downstream artifact.
- **Every run ends by naming what was not touched.** `output-hygiene`'s "Not touched" section is part of the deliverable, not an appendix.

## Anti-patterns to avoid

- ❌ **Running `polish` as the whole review.** Clean prose with a broken argument still fails; that is what G5 is for.
- ❌ **Skipping `intake` because the input "is already structured."** A Slack thread that looks organized still mixes what was said with what was assumed — nobody downstream can tell which is which.
- ❌ **Looping `critique` → `draft` instead of `critique` → `intake`.** Re-drafting from the same incomplete brief reproduces the same gaps with new words.
- ❌ **Treating `WRONG ARTIFACT` as a severe `MAJOR REWRITE`.** It is a redirect: the user wanted a different document, and revising this one cannot get there.
- ❌ **Gate talk in the reply.** "G9: READY, G9.1: BLOCKED" means nothing to the person who asked; say what is ready and who decides the rest.
