---
name: release
description: Take merged code to live users through a planned, reversible rollout — plan the phases and the rollback, judge readiness on evidence, draft the release notes, then a human makes the go/no-go call. Use when the user has merged a change and asks how to roll it out, whether they are ready to launch, or for a go/no-go decision.
---

# release

This loop covers the step between building, which ends when a human merges, and running the service,
which assumes the service is already live. A merge can be undone with a revert. A launch that
has touched users or data often cannot be undone, so this loop gets its own gates instead of
being folded into either neighbour.

## Stages

| # | Stage | Type | Skills | Gate |
|---|---|---|---|---|
| 1 | `plan` | generate | [`migration-plan`](../../skills/migration-plan/SKILL.md), [`rollout-plan`](../../skills/rollout-plan/SKILL.md) | — |
| 2 | `ready` | verify | — (the loop does it) | **G3** review |
| 3 | `announce` | generate | — (the loop does it) | — |
| 4 | `go` | gate | [`council-review`](../../../core/skills/council-review/SKILL.md) | **G3.1** human |

## How to run this loop

1. **Plan the rollout and the way back.** A change to data, a schema or a platform →
   `migration-plan`: the phases, a tested rollback for each, and at most one named point of
   no return. A code change released behind a flag or a canary → `rollout-plan`: the exposure
   steps, the metric and threshold that decide each one, how long each must run to detect a
   regression, and what turning the flag off doesn't undo. A change that does both gets both.
   The plan can be short, but it has to exist.
2. **Judge readiness at G3.** First list three to five ways this change could hurt users or
   data once it is live, read from the diff, the design or the plan. Then check each point
   below against that list, with evidence (a link, a command's output, a file) that covers
   the path the failure touches:
   - rollback: a tested way back, with what happens to data stated;
   - detection: an alert for each failure, firing before users complain;
   - response: instructions for whoever that alert pages;
   - targets: latency, availability and scale measured by a load test or a canary, not asserted;
   - data and privacy: a named sign-off for new personal data, retention or processors;
   - comms: notes drafted and support briefed;
   - exposure: a staged first step, or the reason all at once is safe.

   A point with no evidence is not met, however confident anyone sounds. Lead with what
   would hurt people most, and keep a problem the evidence shows apart from a check nobody
   has sent evidence for. Use only the owners, dates and figures the input gives. `REVISE`
   returns to `plan` and names the gap to close. A missing rollback is `BLOCKED` on its own.
3. **Announce only once it is ready.** Draft the notes for each audience you name, from the
   git range or the list of changes, in the channel and length asked for:
   - only what shipped: a change reverted later in the range stays out, and a later commit
     that narrows an earlier claim wins;
   - anything that breaks or needs action goes first, with the step the reader takes;
   - nothing the log doesn't say: no added symptom, cause, number, date or version;
   - what the reader can now do, not what the code does, and no internal work.

   Writing them before G3 risks announcing a launch that then does not happen.
4. **A human decides at G3.1.** The release owner decides whether to ship *now*, given
   timing, freeze windows and on-call coverage. When that decision is contested, use
   `council-review`. `RECONSIDER` means it is ready but this is the wrong time, and the work
   waits instead of going back to `plan`.

After `PROCEED`, the change is live and the work moves to running it. The detection and
response gaps G3 left open are the first things to pick up there.

## What the reply says

- **Lead with what was asked for, in plain words:** the rollout plan, whether the change is ready to ship and what's missing if not, then the go/no-go question.
- **No loop internals.** No gate id, verdict word, stage or skill name, and no path inside a
  skill folder, in the reply or in any file the person receives. Say the outcome instead:
  ✅ *"Ready for 5% on Tuesday once the rollback has been rehearsed once. Whether Tuesday is the right day is the release owner's call"* — ❌ *"G3: PROCEED WITH CONDITIONS, G3.1: awaiting the release owner"*.
- **The verdict goes to the run log only,** when one is set. The reply never mentions the run
  log, whether it is set, or how the run was set up.
- **A person's decision never holds back the work.** Deliver everything up to it, then name
  the decision in one line: who makes it, and what each answer means. When the request
  already holds their decision ("product approved the Tuesday launch"), record it as theirs and carry on.
- **Stop only when nothing can be made.** With an essential input missing, the first line says
  in plain words what's missing, then what you'll produce once it arrives.

## Verdicts

Defined in [`contracts/terminals.json`](../../../../contracts/terminals.json). G3 emits `PROCEED`,
`PROCEED WITH CONDITIONS`, `REVISE` or `BLOCKED`. G3.1 adds `RECONSIDER`. `PROCEED WITH
CONDITIONS` at G3 is allowed only when the open rows are comms or exposure. A detection or
response gap is always `REVISE`.

## Non-interactive runs

Never invent evidence such as rehearsal logs, load-test numbers, dashboards or sign-offs.
When the change being released cannot be identified, emit `BLOCKED: need <the PR, tag, or
feature name>`. G3.1 is a human gate. A headless run delivers the plan, the readiness findings and the
notes, and ends with the go/no-go question for the release owner, in plain words.

## When a stage's skill is not installed

Name the missing skill and skilldrop as its source, do the minimal inline version of that
stage, and record the stage as degraded. For `ready`, the minimal version is the seven checks
written as a list, each marked met, not met or n/a with a reason. Skipping it is never the
minimal version.

## Run log (opt-in)

Only when the environment variable `SKILLDROP_LOOP_LOG` is set to a file path: after each
gate's verdict, append one JSON line to that file. Nothing else is recorded, and nothing is
sent anywhere. When the variable isn't set, or you can't read it, skip this section.
The reply never mentions the run log, whether or not it is set.

```bash
printf '%s\n' '{"ts":"2026-10-01T14:03:00Z","loop":"release","stage":"ready","gate":"G3","verdict":"PROCEED","round":1}' >> "$SKILLDROP_LOOP_LOG"
```

Fields: `ts` (UTC), `loop`, `stage`, `gate` (`null` for a stage without one), `verdict` (the
gate's exact word), and `round` (1 for the first attempt, counting returns under the cap).
`skilldrop loop-stats` summarises the file: which gates pass first time, which loop back, and
which end in `BLOCKED`.

## Quality bar

- **Rollback exists before readiness is judged.** A plan with no way back is the one thing that cannot be fixed after launch.
- **Readiness rests on evidence.** Every check links to something; "we're good" is `not met`.
- **Can and should are separate gates.** G3 says whether it can ship; G3.1 says whether it should ship now.
- **Detection gaps leave this loop as hand-offs.** Running the service starts with them, rather than discovering them during the first incident.

## Anti-patterns to avoid

- ❌ **Jumping from merge to "instrument a running service".** That skips this loop entirely, which is the gap it exists to close.
- ❌ **Announcing before G3.** Customers hear about a launch that is then pulled.
- ❌ **Treating flag-off as a rollback without a data story.** If dual-write or a backfill has run, turning the flag off does not undo the data.
- ❌ **Letting G3.1 overrule a G3 `BLOCKED`.** A human can delay a ready launch; they cannot make an unready one ready by deciding to go.
- ❌ **Gate talk in the reply.** "G9: READY, G9.1: BLOCKED" means nothing to the person who asked; say what is ready and who decides the rest.
