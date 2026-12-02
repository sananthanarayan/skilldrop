---
title: What the benchmark showed
summary: Five days of measuring skills against the agent without them - a large gain on the skills' own checks, no blind preference at first, a gain that did not survive new evals, and what the skills that do win have in common.
kind: explanation
---

# What the benchmark showed

Between 1 and 5 October 2026 every skill in this catalogue was run against the same agent
without it. This page is the account of what that showed, including the parts that do not
flatter the skills. The method is in [RFC-0040](../../docs/rfcs/0040-skill-benchmark.md) and
the commands are in [Benchmark skills against the agent without them](../how-to/benchmark-skills.md).

## The short version

- Skills meet far more of their own checks than plain Claude Code does. That number is
  real, and it mostly measures whether the output follows the skill's format.
- A blind judge, shown both results and no checklist, at first had no preference.
- Revising skills against the judge's reasons raised the preference on the evals they were
  revised against. On new evals for 12 of those skills, the judges preferred the plain
  agent in about 7 pairs out of 10.
- The skills that win on evals they have never seen share one trait: they add a rule the
  plain agent does not follow on its own, and do not add a format.
- Across the catalogue in late October, on the 176 held-out evals that no revision or
  admission was based on, the judges had no preference between the skill and the plain
  agent (49% and 48%). On the newer models it did worse: with the standard tier on Sonnet 5.5,
  the judges preferred the plain agent in about two pairs of three on those evals.

## Two measures that disagreed

Each eval runs twice as a full agent session in an empty sandbox, once with the skill and
once without. Two things are measured. A judge marks each output against the eval's
assertions without knowing which arm wrote it. A second judgement shows the request and both
outputs in shuffled order, with no assertions and no skill text, and asks which serves the
request better.

The first run, 122 evals on the standard tier, gave:

| Measure | With the skill | Without | |
|---|---|---|---|
| Assertions met | 68% | 24% | +45 points (95% interval 39 to 50) |
| Preferred blind | 52% | | interval 43% to 61%: no preference |

The skill's author wrote the assertions, so the first row partly says "the skill does what
the skill says". The second row says a reader with no checklist could not tell which result
was better.

## Why the judge was not persuaded

The judge gives a reason with every verdict. Across the losses four recurred:

1. **Stopping instead of delivering.** Skills replied `BLOCKED` and asked for input where
   the plain agent stated an assumption and did the work.
2. **Machinery in the output.** `[missing]` rows, "non-interactive run", the skill's own
   section names, references to sibling skills.
3. **A fixed structure on a small request.** A full template in answer to a short question.
4. **Invented specifics** used to fill the template.

## What moved it and what did not

| Step | What changed | Blind preference |
|---|---|---|
| Two anti-pattern bullets added to 29 skills | Told skills not to over-block or show machinery | 31% → 35% on those skills (+4, interval −5 to +13): nothing |
| A second judge added (`claude-opus-5-5`) | Checked the first judge was not the problem | The two agreed on 74% of decided pairs and gave the same catalogue-wide number |
| Three new skills written to the lessons, three evals each | Admission on a measured result ([RFC-0041](../../docs/rfcs/0041-three-measured-skills.md)) | 56% and 61%, then 83% and 89% after one revision |
| Four rules placed above the steps in 31 skills | Answer first; use only what was given; deliver from what you have; write for someone who never heard of the skill | 17% and 20% → 35% and 37% on those skills |
| Whole catalogue after that, 131 evals | | 61% and 63%, both intervals above even |

Two cautions came out of the same runs. The winner of a single pair flipped between two
identical trials in 15 of 52 evals, so a per-eval result means little and nothing is compared
on fewer than two trials. And the 31 skills were picked because they had lost: an eval a
skill lost scores about 17% when rerun unchanged, and scored 28% after the edit, so the real
gain was nearer 11 points than 17.

## The held-out test

A skill revised after reading the judge's reasons on one eval may have learned that eval. To
find out, 12 of the 31 revised skills each got two new evals, written without touching the
skill: one with rich input and planted traps (two sources that disagree, a number that does
not add up, a request the data cannot support), one with thin, messy input. Each ran twice,
with both judges. The skills were not edited afterwards.

| 12 revised skills | Evals | Pairs won, first judge | Second judge | Assertions met, skill | Without |
|---|---|---|---|---|---|
| The eval each was revised against | 12 | 11 of 24 (46%) | 9 of 24 (42%) | 59% | 24% |
| New evals | 24 | 14 of 48 (29%, interval 17 to 42) | 14 of 48 (29%, 17 to 44) | 84% | 71% |

On evals they had not seen, both judges preferred plain Claude Code in about 7 pairs of 10.
The two judges agreed on 40 of 48 pairs. The gap in assertions also shrank, from 36 points
to 13: on checks written by someone other than the skill's author, the plain agent meets
most of them. The skill arm wrote two thirds more (7,800 output tokens a run against
4,700) and cost half as much again ($0.16 against $0.10).

The reasons were the third and second from the list above, still. A "nothing fancy" write-up
for a five-person team came back as a template with empty rows. Customer release notes
carried the commit range. A casual "what tables do I need" got access-pattern tables. Longer
outputs also had more room for an error, and the judges found some.

Read this result with its limits. The 12 come from the 31 weakest skills, so it says nothing
about the other 68. Each skill has four held-out pairs, so only the total carries weight. The
new evals were written by an agent told to plant traps, which favours care over structure.

## What the winners have in common

The same week, a pack for job applications was built and measured the same way
([RFC-0042](../../docs/rfcs/0042-career-pack.md)). Its three skills were revised against
their own 13 evals, so they got the same test: six new evals about two new people, run once,
no edits after. The judges preferred the skills in 10 and 11 of 12 pairs.

| | Held-out pairs won, first judge | Second judge |
|---|---|---|
| 12 revised skills from the catalogue | 14 of 48 | 14 of 48 |
| 3 job-application skills | 10 of 12 | 11 of 12 |

Twelve pairs is a small sample, and one author wrote both the skills and their evals. With
that said, the difference in kind is plain. The job-application skills, like the three from
RFC-0041, are each built on one rule the plain agent does not keep by itself: nothing goes in
the document that the person did not supply; no evidence, no answer. Their format is whatever
the user's own document already was. The skills that lost are mostly a structure: sections,
tables and tags that a capable model can produce unprompted when the request calls for them,
and that get in the way when it does not.

[The fabrication comparison](resume-fabrication-comparison.md) shows what such a rule buys
in one case.

## A second revision, measured before and after

The obvious response to the held-out test was to fix what the judges named. The same 12
skills were given five more rules above their steps: fit the size the user asked for; keep
notes and open questions out of the deliverable; save a document as one file and nothing
else; give a worked estimate when asked for a figure the input does not settle; check
everything computed or written to be run. Each also got a line of its own from its judges'
reasons.

This time the test was set up first. Each skill got two more evals, written by an agent that
read only the skill's one-line description. They were run against the skills as released,
and only the totals were read. Then the revision was applied and the same evals run again.

| 12 skills | Before | After the revision |
|---|---|---|
| Evals 1 to 3, which the revision was written against | 25 and 23 of 72 pairs | 40 and 34 of 72 |
| Evals 4 and 5, never seen | 21 and 15 of 48 (44% and 31%) | 24 and 17 of 48 (51% and 36%) |

Each cell gives the first judge, then the second. On the evals it was written against, the
revision moved the skills from losing two pairs in three to about even. On the evals it had
never seen it moved three pairs with one judge and two with the other, which is inside the
noise; the intervals before and after overlap almost entirely.

The rules did change behaviour. The skills' replies became about 40% shorter and matched the
plain agent's for length. It did not help, because length was only one complaint. Across the
53 verdicts that still went against the skills on the fresh evals, the judges' reasons were
spread over unsupported detail, errors and contradictions, and over-built files, with no one
fault in the lead. A skill run also cost more after the revision, $0.16 against $0.14, and
the plain agent costs $0.10.

The revision was not released. The 24 new evals were kept.

This is the first finding again, under a cleaner design: for these skills, edits made from a
judge's reasons improve the evals the reasons came from and little else.

## Where the catalogue stands

The published run is from 23 October 2026: all 520 evals of the 117 skills on the standard
tier, one trial, two judges. Skills meet 73% of their checks and the plain agent 53%. The two
judges prefer the skill's result in 62% (interval 58 to 67) and 61% (57 to 65) of pairs.

That headline now splits by who wrote the eval, which is the number this page has been
asking for since the held-out test:

| Evals | Count | Assertions met, skill | Without | Preferred blind, judge 1 | Judge 2 |
|---|---|---|---|---|---|
| Written by the skill's author | 212 | 72% | 35% | 69% (62 to 75) | 68% (62 to 74) |
| Written without seeing the skill | 308 | 74% | 66% | 58% (52 to 63) | 56% (50 to 61) |

On the authors' evals the skills win clearly, and part of that is fitted: many of those evals
were revised against. The gap on the checks shrinks from 37 points to 8 on the held-out
evals, as it did in the first held-out test: on checks written by someone other than the
author, the plain agent meets most of them.

"Written without seeing the skill" is not the same as "never decided on", though. The writer
of a held-out eval never read the skill, but the skill's author may have read the judges'
reasons on that eval afterwards and revised the skill, and a new skill is admitted only if it
wins on its held-out evals. Git history separates the 308 into three groups:

| Held-out evals | Count | Assertions met, skill | Without | Preferred blind, judge 1 | Judge 2 |
|---|---|---|---|---|---|
| Skill's instructions changed after the eval was added | 78 (23 skills) | 75% | 63% | 64% (54 to 74) | 64% (54 to 74) |
| Added since 18 October for skills admitted on them | 54 (18 skills) | 63% | 47% | 78% (67 to 89) | 72% (61 to 83) |
| Written by 18 October, skill unchanged since | 176 (88 skills) | 77% | 72% | 49% (42 to 57) | 48% (40 to 55) |

The first two groups are fitted or selected: a revision was written after reading their
verdicts, or a skill that lost on them was not admitted. Only the third was not the basis of
any decision, and on it the judges have no preference between the skill and the plain agent.
That is the same result the first held-out test found for 12 skills, now across 88 of them.
The 58% and 56% above are real, but they are not a measure of a skill on a request it was not
shaped around; the last row is.

A skill counts as changed if anything other than its evals, scripts, tests or manifest
changed in a commit after the eval's; script fixes are left out because they don't come from
reading verdicts. The rule cannot see a draft revised before its evals were committed, which
is how admission works, so the middle row is counted separately.

Per skill the picture is mixed, as it was. On their held-out pairs, 49 skills sit above
even, 36 below, and 32 at even. Each skill has two to four held-out pairs from one trial, so a
single skill's row is an anecdote and the totals are the result.

## What follows from it

- **Held-out evals for every skill**, written by someone other than the skill's author, and
  the published number split into evals a skill was revised against and evals it was not.
- **Size the output to the request.** The losing skills need a rule that a short ask gets a
  short answer in the user's own format, before any template applies.
- **Ask of each skill what rule it adds.** A skill with no rule the plain agent breaks is a
  candidate for cutting, not for another round of edits. Two rounds of edits to the same 12
  skills have now failed to carry over, so the next step for them is that question.
- **Do not tune on the judge alone.** Deliberate refusals stay, such as declining to rank
  teams from delivery metrics, even where a judge prefers the answer that complies.

## What was done about it

[RFC-0046](../../docs/rfcs/0046-keep-rebuild-or-retire.md) asked that question of all 12
skills, using their four held-out evals. One skill already wins, and keeps its rule: a tool
definition says only what the source enforces. Seven have a rule the plain agent broke in
two or three of their four evals, buried under a template that cost them most of their
losses. They are being rebuilt with the rule first, and each one ships only if both judges
prefer it in at least half the pairs on two new evals. Four added only a format and were
retired in 0.16.13. The evals page lists them, with the reason for each.

## The three tiers

Until 18 October 2026 the benchmark had run only on the standard tier. That day the 224
held-out evals ran once each on the light tier (`claude-haiku-5-5`) and the heavy tier
(`claude-opus-5-5`), with the same two judges; the summary is in
[`docs/benchmarks/tiers.json`](../../docs/benchmarks/tiers.json). The standard tier
(`claude-sonnet-5`) ran on the same 224 evals five days later, as part of the full catalogue
run in [Where the catalogue stands](#where-the-catalogue-stands). Its row below is those 224
evals taken out of that run.

| Tier | Assertions met, skill | Without | Preferred blind, judge 1 | Judge 2 | $ per run, skill |
|---|---|---|---|---|---|
| light `claude-haiku-5-5` | 83% | 80% | 41% (35 to 48) | 48% (41 to 54) | $0.007 |
| standard `claude-sonnet-5` | 78% | 72% | 51% (45 to 58) | 50% (44 to 57) | $0.13 |
| heavy `claude-opus-5-5` | 85% | 83% | 31% (25 to 37) | 31% (25 to 37) | $0.19 |

- **On evals they were not written against, the skills do not beat the plain agent on any
  tier.** The lift on the checks is 3 to 6 points. On standard the judges are at even; on
  light the plain agent wins slightly more pairs, and on heavy both judges preferred plain
  Opus 5.5 in about 7 pairs of 10.
- **The standard tier scores below the light one, with the skill and without it.** Haiku 5.5
  meets 83% of the checks with the skill and Sonnet 5 78%; without the skill, 80% against 72%.
  Light came out more than 5 points ahead of standard for 53 of 97 skills and behind it for
  19. A gap that shows up in the plain agent too belongs to the model, not the skill: the
  routing table maps light and heavy to the 5.5 generation and standard to the one before it,
  at the same list price as its successor.
- **For most skills a cheaper model is enough, on the checks.** Taking the cheapest tier
  within 5 points of the best, light is enough for 56 of 97 skills, standard for 15 and heavy
  for 26. Of the 13 skills assigned heavy, light is enough for eight
  (`accessibility-audit`, `devils-advocate`, `dpia`, `skill-review`,
  `sql-review`, `terraform-plan-review` and two since retired), standard for two
  (`agent-threat-model`, `council-review`), and three need heavy (`business-case`,
  `hypothesis-comparison`, `threat-model`). Heavy led standard by 15 points or more on 25
  skills, among them `pre-merge-review`, `subagent-design` and two since retired,
  which is the weak standard model showing again.
- **No tier was changed.** Each row is two evals and one trial, and the standard tier ran on
  a different day and a slightly different catalogue: 29 of the 97 skills changed in between,
  almost all in their scripts and manifests. `SKILL.md` changed only in `file-to-markdown`
  and one skill since retired, and five others had an example or template edited. Left out, the standard row barely moves (52%
  and 51% on the 152 evals of unchanged skills). The routing rule that a heavy skill is never
  routed below heavy is what the eight light rows question. Before any per-skill tier moved,
  the model behind the standard tier had to be settled; see the next section.

Claude Code had no price for Haiku 5.5 when this ran, so its runs are priced from the
runner's own table at $0.10 and $0.50 per million tokens. Light runs wrote more: 7,015 output
tokens with the skill and 4,099 without. Evals 4 and 5 of one career skill, since retired, ran on the
version before 0.16.21.

### Standard on Sonnet 5.5

On 25 October the routing table's standard tier moved to `claude-sonnet-5-5`, the same
generation as light and heavy, at the same list price as Sonnet 5. All 308 held-out evals
then ran on it with the same two judges: one trial each, and a second trial on the first 118
before a plan usage limit stopped the run. The summary is in
[`docs/benchmarks/standard-sonnet-5-5.json`](../../docs/benchmarks/standard-sonnet-5-5.json).
On the same 224 evals as the table above:

| Tier | Assertions met, skill | Without | Preferred blind, judge 1 | Judge 2 | $ per run, skill |
|---|---|---|---|---|---|
| standard `claude-sonnet-5-5` | 85% | 83% | 36% (30 to 41) | 39% (33 to 45) | $0.07 |

- **The gap on the checks is gone.** With the skill, Sonnet 5.5 meets 85% of the checks,
  level with Opus 5.5 and above Haiku 5.5; without it, 83%, against Sonnet 5's 72%. It also
  costs less per run than Sonnet 5 did, $0.07 against $0.13 with the skill, because it
  writes less: 3,273 output tokens a run against 5,442.
- **Blind, the plain agent is now preferred on standard as well.** Both intervals on the
  224 sit below even. Across all 308 held-out evals the skill wins 40% (36 to 45) and 43%
  (38 to 48) of pairs. By the groups in [Where the catalogue stands](#where-the-catalogue-stands):

  | Held-out evals, on Sonnet 5.5 | Count | Preferred blind, judge 1 | Judge 2 |
  |---|---|---|---|
  | Skill's instructions changed after the eval was added | 78 | 50% (39 to 61) | 49% (38 to 60) |
  | Added since 18 October for skills admitted on them | 54 | 54% (42 to 66) | 61% (50 to 72) |
  | Written by 18 October, skill unchanged since | 176 | 32% (26 to 39) | 35% (28 to 41) |

  On the evals nothing was decided on, the judges preferred plain Sonnet 5.5 in about two
  pairs of three. Even the fitted and selected groups only reach about even.
- **The stronger the plain agent, the less the skill is preferred.** Across the four models
  on these 224 evals, ordered by how many checks the plain agent meets: Sonnet 5 (72%), skill
  preferred in 51% and 50%; Haiku 5.5 (80%), 41% and 48%; Sonnet 5.5 (83%), 36% and 39%; Opus
  5.5 (83%), 31% and 31%. Four points are not a law, but the direction fits the judges'
  reasons in the earlier held-out tests, where most losses came from structure a capable
  model did not need. This run's reasons have not been read, so its clean evals stay unseen
  for the next decision.
- **With Sonnet 5.5 as standard, the routing check moves.** Taking the cheapest tier within
  5 points of the best, light is enough for 54 of 97 skills, standard for 25 and heavy for
  18. Of the 13 skills assigned heavy, light is enough for six, standard for five, and only
  `hypothesis-comparison` and `threat-model` need heavy.
- **No per-skill tier was changed.** The winner of a pair was the same in both trials for 80
  of the 118 evals that had two, so one trial is still weak evidence for a single skill. Light
  and heavy have one trial each, run a week earlier on the 0.16.21 catalogue. Their second
  trials come next.

### The scripts without the instructions

A skill that loses blind could be losing to its instructions while its scripts still help, or
adding nothing at all. On 27 October the 44 skills that ship scripts ran a third arm on their
132 held-out evals. It got the scripts and the data they read, and no SKILL.md, reference or
examples: only a generated list of the scripts ([RFC-0067](../../docs/rfcs/0067-scripts-without-instructions.md)).
The run used two trials on `claude-sonnet-5-5`, with the same two judges, and cost $213.05 at
list price. The summary is in
[`docs/benchmarks/tools-arm-sonnet-5-5.json`](../../docs/benchmarks/tools-arm-sonnet-5-5.json).

| | Skill | Scripts only | Plain agent |
|---|---|---|---|
| Assertions met | 80% | 76% | 71% |
| $ per run | $0.113 | $0.095 | $0.084 |

| Blind pair | Judge 1 | Judge 2 |
|---|---|---|
| Skill preferred to the plain agent | 45% (38 to 51) | 46% (39 to 53) |
| Scripts only preferred to the plain agent | 44% (38 to 51) | 40% (34 to 46) |
| Skill preferred to scripts only | 52% (45 to 58) | 52% (45 to 59) |

- **On the checks, each layer adds a little.** The scripts add about 5 points to the plain
  agent, and the instructions about 4 more.
- **Blind, the plain agent is not beaten by either.** The skill against the plain agent spans
  even for both judges. The second judge preferred the plain agent to the scripts alone, with
  an interval below even.
- **Overall, the instructions and the scripts alone come out even.** That's 52% for both
  judges. Overall, the instructions don't buy a preference, at about 19% more per run.
- **One trial is not enough for a single skill.** The winner of a pair was the same in both
  trials for 251 of 396 pairs (63%). Four skills went from one clear reading to a different one
  between trials: `backlog-triage`, `codebase-tour`, `hypothesis-comparison` and
  `risk-register`.

**Per skill, over both trials.** A reading needs both judges to agree, and most skills have two
evals:

| Reading | Skills |
|---|---|
| The plain agent is preferred, in **each** trial (5) | `file-to-markdown`, and four skills since retired ([RFC-0068](../../docs/rfcs/0068-five-skills-that-lost-to-the-plain-agent.md)) |
| The plain agent is preferred, over both trials together (3 more) | `judge-audit`, and two skills since retired ([RFC-0072](../../docs/rfcs/0072-the-last-three-and-figma-diagrams.md)) |
| Instructions help (5) | `agent-incident-response`, `codebase-tour`, `context-graph`, `dependency-upgrade-review`, `resume-tailor` |
| The scripts carry it (2) | `feedback-synthesis`, `web-performance-review` |
| Mixed (29) | the rest |

- **The first five were the list for keep, rebuild or retire.** They lost to the plain agent
  in each trial, with both judges, which was the bar set before the run. The decision on each is in
  [RFC-0068](../../docs/rfcs/0068-five-skills-that-lost-to-the-plain-agent.md):
  - **Checked against the outputs first:** four of the five make a file, and a blind judge
    reading a reply could have been rewarding the plain agent's prose over a converted file.
    It wasn't: in every case the plain agent's file was as good or better.
  - **Three added no rule the plain agent breaks,** and were retired.
  - **Two were rebuilt and measured again on fresh evals.** `file-to-markdown` now beats the
    plain agent and was kept. The other still lost with its script working, and was retired.
- **The instructions earn their cost on five skills.** Each beat both the plain agent and its
  own scripts: four on two to four evals, and `context-graph` on 14. So the right question is
  which skills need their instructions, not whether skills do.
- **The list was fixed before the reasons were read,** as the plan required. The reasons
  were then read only for those five, to decide on them.
- **The next three were decided on a third trial** ([RFC-0072](../../docs/rfcs/0072-the-last-three-and-figma-diagrams.md)),
  with every output read. Two added no rule the plain agent breaks and were retired.
  `judge-audit` adds one (report each run on its own and name the items that flipped), and is
  being rebuilt around it. `figma-diagrams`, re-run with its package installed, won 3 and 3.5
  of 4 pairs, and was kept.
- **That trial found two faults in the benchmark itself.** Claude Code holds a compound
  command such as `python3 x.py; echo $?` for approval even inside the sandbox, and a headless
  run has nobody to approve it. `judge-audit`'s own script was held in 7 of its 16 runs. And a
  skill whose package needs a newer Python than the runner's couldn't install it.
  `run_bench.py --allow-bash` lets every command run inside the sandbox. It is off by default,
  so this trial stays comparable with the ones before; the next full run turns it on and starts
  a new baseline.

### A second trial on light and heavy

On 4 November the 216 held-out evals of the first tier trial ran again on light and heavy,
with the same two judges: [`tier-light-trial-2.json`](../../docs/benchmarks/tier-light-trial-2.json)
and [`tier-heavy-trial-2.json`](../../docs/benchmarks/tier-heavy-trial-2.json).

| Tier | Assertions met, skill | Without | Preferred blind, judge 1 | Judge 2 | Trial 1, judges 1 and 2 |
|---|---|---|---|---|---|
| light `claude-haiku-5-5` | 84% | 81% | 47% (41 to 54) | 46% (40 to 53) | 41%, 48% |
| heavy `claude-opus-5-5` | 86% | 83% | 35% (29 to 41) | 34% (28 to 41) | 31%, 31% |

- **The second trial repeats the first.** On heavy, both judges again preferred plain Opus 5.5
  in about two pairs of three. On light the skills are close to even.
- **31 skills changed tier** ([RFC-0073](../../docs/rfcs/0073-tiers-from-two-trials.md)). A
  tier moves only when both trials agree:
  - **28 moved from standard down to light,** where light met within 5 points of the best
    tier's checks in both trials.
  - **Two moved up to heavy,** `md-to-docx` and `user-journey-map`, where heavy was more than 5
    points ahead in both.
  - **`decision-log` moved from light up to standard.**
  - **Four more measured heavier but stay on standard for now:** `prompt-caching-advisor`,
    `subagent-design` and two since retired. A heavy skill must ship an example that
    shows its judgment, and these don't yet.
  - **Four heavy skills where light did as well stay heavy:** `accessibility-audit`,
    `skill-review` and two since retired. The routing rule is that heavy is
    never routed down.

## The loops, measured for the first time

A loop orders skills and puts a gate between them. The question a benchmark has to answer is
whether the order and the gates add anything the skills don't. On 4 November the four loops
added in 1.3.0 ran on their held-out evals in three arms: the loop, its stage skills installed
without it, and the plain agent. That was two trials with the same two judges, as shipped in
1.3.0 ([`loops-1.3.0.json`](../../docs/benchmarks/loops-1.3.0.json)).

| | Loop | Its skills, no loop | Plain agent |
|---|---|---|---|
| Assertions met | 88% | 50% | 32% |
| $ per run | $0.32 | $0.25 | $0.09 |

| Blind pair | Judge 1 | Judge 2 |
|---|---|---|
| Loop preferred to the plain agent | 75% (50 to 94) | 69% (38 to 94) |
| Loop preferred to its skills without it | 50% (19 to 81) | 62% (25 to 88) |
| Its skills preferred to the plain agent | 81% (56 to 100) | 81% (56 to 100) |

- **The loops beat the plain agent, and so do their skills.** Unlike the skills one at a time,
  a sequence of them is preferred to plain Claude Code by both judges.
- **Whether the order and gates add to the skills isn't settled.** The loop against its own
  skills spans even for both judges, on eight evals.
- **Per loop, one clear win and one clear loss.** `ship-agent` won every pair against both its
  skills and the plain agent. One loop lost every pair to its own skills, and was retired (below).
  `provision` and `clarify` are mixed.
- **A loop run costs about four times a plain one,** and one and a half times the skills alone.

### The other 11 loops

On 5 November the 11 loops from before 1.3.0 ran the same way, on two held-out evals each
([`loops-1.4.0.json`](../../docs/benchmarks/loops-1.4.0.json)).

| | Loop | Its skills, no loop | Plain agent |
|---|---|---|---|
| Assertions met | 82% | 65% | 55% |
| $ per run | $0.26 | $0.18 | $0.09 |

| Blind pair | Judge 1 | Judge 2 |
|---|---|---|
| Loop preferred to the plain agent | 52% (36 to 68) | 48% (32 to 64) |
| Loop preferred to its skills without it | 41% (25 to 59) | 35% (22 to 51) |
| Its skills preferred to the plain agent | 59% (43 to 73) | 50% (34 to 66) |

- **The older loops don't beat the plain agent, and their own skills come out slightly
  ahead of them.** The checks favour the loop by 17 points over its skills; the judges don't.
- **`release` and `modernize` are clearly ahead** of both their skills and the plain agent,
  with `ship-agent` from 1.3.0. Those three are the loops worth starting with.
- **Four loops lost to their own skills with both judges, and were retired**
  ([RFC-0074](../../docs/rfcs/0074-loops-measured-four-retired.md)), with the one from 1.3.0.
  Each had a gate that stopped, narrowed or overrode the user: a fit check that wrote nothing
  after the candidate had decided, a ratification gate that wouldn't record a written approval.
  Two of them were the lifecycle's first and last stages, which now use their skills in order.
  `measure` lost the same way, but its order helped, so it is being rebuilt instead.
- **Every loop shares one habit the judges marked down.** The closing gate line and verdict
  words in the reply (`G4: BLOCKED`) and talk of the run log were cited in more than 30 of the
  reasons the five losing loops lost on. The next step changes that in every remaining loop and
  measures them again on fresh evals.

## A new baseline, with scripts free to run

Every earlier run held a compound command such as `python3 x.py; echo $?` for an approval a
headless run can't give. On 5 November all 300 held-out evals ran again on standard
(`claude-sonnet-5-5`) with `--allow-bash`, one trial and two judges, for $87.04. It was the published
run until 1 December and is kept as
[`full-sonnet-5-5-2026-11-05.json`](../../docs/benchmarks/full-sonnet-5-5-2026-11-05.json). The 23 October run it replaced is kept as
[`full-sonnet-5-2026-10-23.json`](../../docs/benchmarks/full-sonnet-5-2026-10-23.json).

| | Assertions met, skill | Without | Preferred blind, judge 1 | Judge 2 |
|---|---|---|---|---|
| All 111 skills, 300 evals | 84% | 76% | 44% (39 to 50) | 42% (37 to 48) |

| Per skill, compared with the run before | Preferred, before | Now | Checks met, before | Now |
|---|---|---|---|---|
| 38 skills that ship a script | 47% | 52% | 83% | 86% |
| 73 skills that are instructions alone | 32% | 33% | 83% | 84% |

- **Letting scripts run moved the scripted skills and nothing else.** They went from slightly
  behind the plain agent to slightly ahead; the rest didn't move.
- **The split is the result.** A skill that ships a script that does real work is roughly
  even with Sonnet 5.5 or better. A skill that is instructions alone loses about two pairs in
  three, because the model already follows most of what the instructions say. Which
  instruction-only skills add a rule the model breaks is the question every skill now faces.

### Loops after plain-words replies

[RFC-0083](../../docs/rfcs/0083-loop-replies-in-plain-words.md) gave every loop a rule that its
reply says the outcome in plain words, with no gate ids, verdict words or run-log talk. It also
made sure a person's decision never holds back work that can be delivered. All 11 loops then ran
on two fresh held-out evals each ([`loops-1.14.0.json`](../../docs/benchmarks/loops-1.14.0.json)).

| | Loop | Its skills, no loop | Plain agent |
|---|---|---|---|
| Assertions met | 85% | 77% | 74% |

| Blind pair | Judge 1 | Judge 2 |
|---|---|---|
| Loop preferred to the plain agent | 65% (50 to 80) | 70% (55 to 84) |
| Loop preferred to its skills without it | 52% (36 to 68) | 59% (43 to 75) |

- **Gate talk went from 38 of 44 loop replies to none,** and the loops moved from behind their
  own skills to even with them.
- **`ship-agent`, `clarify` and `provision` are clearly ahead of their skills.**
- **`build` and `design` still lost to theirs,** on what they did rather than how they said it.

### build and design, rebuilt

[RFC-0084](../../docs/rfcs/0084-build-and-design-rebuilt.md) rebuilt both from the judges'
reasons:
- **`build`** reports a failed check on a colleague's change without applying the fix, and
  makes "safe to merge" wait on data-loss cases.
- **`design`** records a decision as the decider made it, and names only files it wrote.

Both ran on two fresh held-out evals each ([`loops-1.15.0.json`](../../docs/benchmarks/loops-1.15.0.json)).

| Loop preferred to… (judges 1, 2) | Its skills, no loop | Plain agent |
|---|---|---|
| `build` | 62%, 88% | 50%, 25% |
| `design` | 75%, 50% | 25%, 25% |

- **Each rule fixed what it was written for.** `build` left the author's code alone and showed
  the run that proved the defect. `design`'s fresh design won every pair against its skills.
- **Each also had a side effect, and that is where both lost to the plain agent.** `build`
  restated what it hadn't done, such as "nothing was merged or pushed" in a folder with no git.
  `design` read "risks go in the reply" as "risks stay out of the ADR", and both judges
  preferred an ADR that listed them as open. A rule about what not to do is easy to over-apply.

### build retired, design kept

[RFC-0085](../../docs/rfcs/0085-build-retired-design-kept.md) fixed both side effects and
measured again on two fresh held-out evals each
([`loops-1.16.0.json`](../../docs/benchmarks/loops-1.16.0.json)).

| Loop preferred to… (judges 1, 2) | Its skills, no loop | Plain agent |
|---|---|---|
| `build` 0.5.0 | 25%, 25% | 12%, 50% |
| `design` 0.5.0 | 25%, 50% | 75%, 50% |

- **`build` was retired.** Given a colleague's sound pull request, it said "Not yet" over a
  problem the change didn't have, where its skills alone said yes. Across four measurements it
  was even with its skills, then behind, ahead and behind again. Each fix traded one failure
  for the next, and its skills in order beat the plain agent in every pair.
- **`design` was kept.** It now records a decision with its risks marked open, and amends only
  the part of an older record that changed. It went from 25% and 25% against the plain agent to
  75% and 50%. It still lost to its skills where the house rules allowed one decision per ADR
  and it wrote several into one.

### design retired

[RFC-0086](../../docs/rfcs/0086-design-retired.md) gave `design` a one-decision-per-record rule
and measured it on two fresh held-out evals
([`loops-1.17.0.json`](../../docs/benchmarks/loops-1.17.0.json)). Both judges preferred its
skills, used without it, in 75% of pairs.
- **The live-tracking design:** the skills wrote five ADRs, one per decision. The loop wrote one
  bundled ADR, because the new rule let it list the other decisions in the design doc as still
  to record.
- **The hand-off design:** it was split. The loop caught a second conflicting rule, and missed
  one of the two clauses its design broke.

It was retired on that result. With `build` and `design` gone, `release` is the one loop on the
lifecycle. The lesson of both retirements is the same: when a loop's skills already hand off to
each other, each rule added to the loop fixes the last failure and causes the next.


## The same skills on a stronger model

A stronger model should need less of what a skill tells it. To test that, the 41 skills with
no script that the judges preferred to plain `claude-sonnet-5-5` on 5 November ran again on
28 November on `claude-fable-5-2`. Both arms used that model, on the same 102 held-out evals,
with one trial and the same two judges, for $78.76
([`fable-5.2-instruction-winners.json`](../../docs/benchmarks/fable-5.2-instruction-winners.json)).

| 41 instruction-only skills, 102 evals | Assertions met, skill | Without | Preferred blind, judge 1 | Judge 2 |
|---|---|---|---|---|
| On `claude-fable-5-2` | 89% | 84% | 40% (31 to 49) | 38% (29 to 47) |

- **19 still met the bar** of both judges preferring them in at least half their pairs. Ahead with
  both judges: `test-plan-generator`, `design-doc` and `devils-advocate`.
- **22 fell below it,** and nine of them lost every pair with both judges.
- **The reason was nearly always the same.** The request asked for "a few bullets", "one page"
  or "three or four sentences". The plain model gave that. The skill gave its own structure:
  extra sections, a template with placeholders, a longer paper. The judges preferred the
  answer shaped like the request.

None of these skills was retired on this result alone. All 22 got one revision, a rule that
the request's length and shape win, and were measured again on `claude-sonnet-5-5`, the model
they were admitted on, with fresh blind requests
([`revision-2026-11-28.json`](../../docs/benchmarks/revision-2026-11-28.json),
[RFC-0091](../../docs/rfcs/0091-fable-check-and-eleven-retired.md)):

- **Eleven were kept.** Eight passed on the fresh requests straight away. Three more passed
  after a second revision that took placeholders and other skills' names out of their output.
- **Eleven were retired.** Each fell below the bar twice on `claude-sonnet-5-5`. None had a
  script, and the plain agent caught the same errors in the material.
- **Two loops outlived a skill.** `clarify` and `release` each had a retired skill as a
  stage, so each was measured with and without it on the same requests, two trials. Doing the
  work itself, `clarify` met 83% of its checks against 81%, and the judges preferred it to the
  plain agent as often. `release` writing its own notes was preferred to the plain agent in
  75% and 75% of pairs against 62% and 75%, and met 78% of its own checks against 87%.

The sample is small throughout: two requests and two trials per skill per round. What it shows
is a direction. On a stronger model, a skill's fixed structure costs more than it adds unless
it checks something the model misses.

### Agent-design guidance, checked the same way

On 29 November the two agent-design skills were checked against Anthropic's guidance on
folding subagents into one agent loop, and each change was measured on fresh blind requests
([RFC-0093](../../docs/rfcs/0093-agent-design-skills-and-the-router.md),
[RFC-0094](../../docs/rfcs/0094-agent-loop-design-retired.md)).

- **`subagent-design` kept the additions:** preferred in 3 and 4 of 4 pairs after one revision.
- **A loop-design skill was retired.** It was preferred in 1 of 4 pairs by each judge, before
  and after a revision. The `ship-agent` loop, measured with and without it, still beat the
  plain agent in seven of eight pairs writing the loop spec itself.
- **A model router was removed.** An agent that picked a model tier and ran each skill on a
  subagent lost to running the skill directly in 17 of 18 pairs with each judge, and cost more.
- **Two pieces of the guidance lost when applied as written:** a ten-task golden set lost to
  replaying a team's own logged cases, and removing a team's planner lost to fixing each
  failure in the design they had.

## The catalogue on 1 December

After 28 skills had been retired and 23 admitted or revised, the page was stale: it still
listed retired skills and left out the ones admitted since. On 1 December every held-out eval
ran again on `claude-sonnet-5-5` with scripts free to run, one trial and two judges, for
$116.69. That run is now the published one:
[`latest.json`](../../docs/benchmarks/latest.json), which the evals page renders.

| | Assertions met, skill | Without | Preferred blind, judge 1 | Judge 2 |
|---|---|---|---|---|
| All 111 skills, 350 evals | 84% | 78% | 48% (43 to 54) | 44% (38 to 49) |

| Per skill | Skills | Preferred, judge 1 | Checks met |
|---|---|---|---|
| Skills that ship a script | 50 | 54% | 84% |
| Skills that are instructions alone | 61 | 36% | 84% |

- **One trial is not enough to judge one skill.** 59 skills met the bar (both judges prefer the
  skill in at least half its pairs) and 52 did not. Against the 5 November run, 20 of those 52
  had passed then or been admitted since on two trials, and nine that were below then passed
  now. Most skills have two pairs per judge in a one-trial run.
- **A second trial settled it for most.** The 52 ran again on the same evals for $50.46
  ([`below-bar-2026-12-01.json`](../../docs/benchmarks/below-bar-2026-12-01.json)). Four met
  the bar over two trials; 48 stayed below it, and 15 of those lost every pair with both
  judges.
- **Nothing was retired on this run.** These are the evals each skill already had, not fresh
  ones, and the rule is one revision and a measurement on new blind requests before a skill
  goes.

### One revision each, then fresh requests: 24 kept, 24 retired

The 48 then went through the rule ([RFC-0096](../../docs/rfcs/0096-forty-eight-below-the-bar-twenty-four-retired.md),
[`revision-2026-12-01.json`](../../docs/benchmarks/revision-2026-12-01.json)). Each was revised
once from the reasons the judges gave. A separate writer, shown only each skill's description,
wrote two new requests per skill. Each revised skill then ran against the plain agent on
those requests, two trials, two judges, for about $68.

- **Twenty-four met the bar and stay.** Five of them are exactly on it, at two of four pairs
  with each judge.
- **Twenty-four fell below it again and were retired in 1.23.0.** Eight of those were preferred
  in no pair or one pair of eight across both judges.
- **What the judges had objected to was mostly form, not content.** The skill gave its full
  template, tags and verdict words to someone who had asked for a few bullets, one page or a
  message to paste. The usual revision was a rule ahead of the steps that the request's
  length, shape and reader win. It was enough for half of them.
- **Three of the retired skills were loop stages:** the brief intake and the document
  critique in `ship-a-draft`, `measure` and `comply`, and the readiness check in `release` and
  `modernize`.
  Each loop was measured as shipped and with the stage done by the loop itself, on the same
  held-out evals, two trials, for about $85. All five were preferred to the plain agent at
  least as often without the skill (for example `release`: 50% and 88% as shipped, 75% and
  100% inline), so the loops kept their stages and the skills went.

## The catalogue on 2 December

With 24 skills retired and 24 revised, the published run was re-made on the 87 that remain:
every held-out eval, `claude-sonnet-5-5`, scripts free to run, one trial, two judges, for
$55.85. Results for a skill that had not changed since 1 December came from the cache, so
they are the same runs. [`latest.json`](../../docs/benchmarks/latest.json) is now this run;
the 1 December run of 111 skills is in the repository's history.

| | Assertions met, skill | Without | Preferred blind, judge 1 | Judge 2 |
|---|---|---|---|---|
| 1 December, 111 skills, 350 evals | 84% | 78% | 48% (43 to 54) | 44% (38 to 49) |
| 2 December, 87 skills, 328 evals | 87% | 78% | 74% (69 to 78) | 79% (75 to 84) |

Where the jump comes from, by skill (judge 1's average preference):

- **The 24 retired skills are gone.** On 1 December they averaged 13%.
- **The 24 revised skills went from 16% to 74%.** Read this with care: their evals now
  include the two fresh requests per skill that decided whether they were kept, so these are
  partly the same results that selected them. Their next re-measurement on new requests is
  the fair test.
- **28 skills changed in small ways** (references to retired skills removed, a version bump)
  and were re-run: 64% then, 73% now. With about four evals each, that is within noise.
- **35 skills did not change** and kept their results: 70%.

Skills that ship a script and skills that are instructions alone now score alike (74% and 70%
with judge 1, 87% and 88% of checks met). On 1 December the instruction-only skills lost about
two pairs in three; the ones that lost were the ones revised or retired.
