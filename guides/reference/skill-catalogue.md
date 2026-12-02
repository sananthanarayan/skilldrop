---
title: Every skill, by category
summary: All the skills grouped by what they produce, one line each, plus the anatomy every skill folder shares.
kind: reference
---

# Every skill, by category

The [catalogue site](https://sananthanarayan.github.io/skilldrop/catalogue/) is the searchable version of this page, with a page per pack. This is the long-form list.


## Pipeline glue

| Skill | What it does |
|---|---|
| [`output-hygiene`](../../packs/core/skills/output-hygiene/SKILL.md) | Pre-ship surface pass. Runs a stdlib-only script over agent-written text to find what the machine put there — invisible Unicode, non-breaking spaces, homoglyphs, harness-added provenance trailers, trailing chat closers — reporting each with its codepoint and line, then sweeps the prose for the tells a script cannot see and quotes every one with a rewrite. Separates what is safe to auto-apply from what needs a decision, and holds the provenance class where an academic, employer, or contribution policy requires disclosure. |

## Planning & delivery

Skills for the SDLC steps around the code itself — turning raw requirements into shippable, testable units of work and tracking them to release. (`feature-implement-loop` under Dev workflow is the natural downstream of these.)

| Skill | What it does |
|---|---|
| [`capacity-cost-model`](../../packs/sre-oncall/skills/capacity-cost-model/SKILL.md) | Build a capacity and cost model for a service or feature — sized from a **demand driver and its growth curve**, never from a chosen instance count. Everything expressed as **unit economics** (cost per request / tenant / GB, so it projects and optimizes); peak-vs-average and headroom written as explicit money-vs-incident decisions; cost at **1×/3×/10× with the scaling cliffs named** (tier jumps, cross-AZ egress, single-node→sharded) instead of a linear extrapolation that hides them; the **forgotten line items** checklisted (egress, observability ingestion, backups×retention×copies, non-prod, always-on NAT/LB) because their absence is what makes a model land 40% low; cost-drivers ranked; ranges not false precision; and a unit-cost-at-scale check that flags rising per-unit cost as an architecture problem. |
| [`business-case`](../../packs/product-manager/skills/business-case/SKILL.md) | Business case for a build/buy/defer investment decision, written so a sponsor can approve, challenge, or kill it on its merits. **Option 0 (do nothing) always present and costed**; every benefit is a re-runnable calculation with sourced inputs and a confidence tag (adjective benefits don't survive); all three cost layers per option — build, run (the year-2+ layer where cases go to die), and opportunity with the displaced work named; **ranges instead of false precision** ("327% ROI" from three guesses fails the doc); the **flip-assumption** identified with a de-risking step when confidence is low; a singular committal recommendation that states the runner-up's best argument fairly; and the ask in the first 40 words. |
| [`requirements-interview`](../../packs/product-manager/skills/requirements-interview/SKILL.md) | Per-stakeholder interview kits for feature discovery — sponsor, end users, ops/support, security/legal, finance — built only for stakeholders holding *open* unknowns. ≤7 questions per kit ranked by design impact, each annotated with the decision it informs and how the answer moves the design; problems-and-the-past phrasing only ("the last time", never "would you use…"); a mandatory **kill-question** per script with what a kill-answer looks like; and an assumptions-to-validate ledger where every assumption has a falsification condition (or gets flagged as needing data/prototype instead). Notes flow into the PRD. |
| [`nfr-spec`](../../packs/solution-architect/skills/nfr-spec/SKILL.md) | Sweep a feature through the full non-functional-requirements catalog — performance, throughput, availability/SLO, durability/DR, privacy/retention, accessibility, i18n, observability, operability, compatibility, cost. Every category lands in exactly one of three states: measurable target with a verification method, explicit n/a with a reason, or archetype default tagged `[assumption]` — silence is forbidden, and the output ledger proves the sweep happened. Targets are calibrated by system archetype and the "what happens if it's down for an hour" answer (anti-five-nines-cargo-cult); retention/deletion is first-class per data class; observability is written as 3am questions, not tool names. Feeds `design-doc`, `test-plan-generator`, and `threat-model`. |
| [`success-metrics`](../../packs/product-manager/skills/success-metrics/SKILL.md) | Define how a feature's success will be measured *before* it's built. Exactly one primary metric — an outcome, not an output or vanity count — with baseline, target, and timeframe (no baseline? measuring it becomes milestone 1); leading indicators for steering; guardrails with current values and alert thresholds; a **counter-metric** naming how the primary could be gamed and what catches it; an instrumentation plan where every metric maps to a named event marked exists/must-build (must-build = launch blocker, not fast-follow); and a **pre-committed, action-shaped decision rule** so a missed target triggers an agreed action instead of a "directionally positive" debate. |
| [`user-story-splitter`](../../packs/dev-team/skills/user-story-splitter/SKILL.md) | Split an epic, feature request, or PRD chunk into independently shippable vertical-slice user stories — SPIDR slicing patterns, walking-skeleton-first build order, 3–7 Gherkin acceptance criteria per story (always including an edge case), tagged `[assumption]`s, and an explicit "out of scope / not covered" ledger so nothing silently disappears. Each emitted story is shaped to hand straight to `feature-implement-loop`. |
| [`test-plan-generator`](../../packs/dev-team/skills/test-plan-generator/SKILL.md) | Generate a risk-based test plan for a feature, PR, or release. Risks ranked likelihood × impact before any test case is written (effort tracks priority); each case pushed to the lowest pyramid level that catches the failure (unit > integration > e2e, with e2e placement justified); every acceptance criterion mapped in a coverage table; edge-case taxonomy sweep (boundaries, idempotency, concurrency, dependency failure, timezones, …); observable entry/exit criteria; and a mandatory "Not tested — accepted risks" section. Takes `user-story-splitter` output, a diff/PR, or a prose brief. |
| [`tech-debt-register`](../../packs/dev-team/skills/tech-debt-register/SKILL.md) | A ranked technical-debt register from notes, TODOs and incident write-ups: each item with where it lives, the cost it imposes today with its evidence, the fix size, a decision (pay now, schedule, accept, watch) and the trigger that reopens it, led by the few items worth paying down this quarter. Costs without evidence are marked as such, never estimated. |
| [`refactor-plan`](../../packs/dev-team/skills/refactor-plan/SKILL.md) | Plan paying down one debt item as small behaviour-preserving steps, each its own PR with main releasable after it: characterisation tests before untested code is touched (pinning the bugs callers rely on), a target with a measured baseline and a stop point, a scope fence, a technique per step with its reason, and what clashes with in-flight feature work. The plan can stop after any step with the code better than before. |
| [`migration-plan`](../../packs/dev-team/skills/migration-plan/SKILL.md) | Phased migration/rollout plan (schema change with live backfill, API version, datastore/auth/platform swap) built on the parallel-change pattern: expand → migrate → contract. One change per phase (a failed phase implicates exactly one thing); every phase carries an observable gate with bake time, a tested rollback with an explicit data story, and a blast radius; at most one **named point of no return**; backfill specified idempotent + resumable + rate-limited with 3-depth parity checks; dual-write requires a named reconciler; the contract phase gets a date and an owner so "we'll remove the old path later" actually happens. |
| [`behaviour-equivalence`](../../packs/dev-team/skills/behaviour-equivalence/SKILL.md) | Prove a rewritten or migrated component behaves the same as the old one: inputs and outputs recorded from the old system at a boundary, the old system run twice to find what varies on its own, normalisation rules one field at a time with a reason, and every remaining difference triaged as a defect, an approved change or missing normalisation. A script does the diff; the verdict is EQUIVALENT, EQUIVALENT EXCEPT LISTED CHANGES, NOT EQUIVALENT or NOT PROVEN. |
| [`rollout-plan`](../../packs/dev-team/skills/rollout-plan/SKILL.md) | Progressive exposure of a code change behind a flag or canary: each step's cohort, decision and guardrail metrics with a baseline and a threshold against the control group, how long the step must run to detect the regression worth catching (computed by its script), promote / hold / roll back rules set in advance, and what turning the flag off does not undo. Hands schema and data moves to `migration-plan`. |
| [`backlog-triage`](../../packs/trackers/skills/backlog-triage/SKILL.md) | Triage of a whole Jira, Linear or GitHub backlog export: confirmed duplicate pairs, missing owners and acceptance criteria, stale and oversized items, priority conflicts, a reasoned ordering and an applicable change list. |

## Dev workflow

| Skill | What it does |
|---|---|
| [`dependency-upgrade-review`](../../packs/dev-team/skills/dependency-upgrade-review/SKILL.md) | A merge verdict on a dependency-upgrade PR: release notes read for every skipped version, everything the lockfile changes beyond the title (transitive bumps, new packages, install scripts), each SHA pin checked against its tag or marked unverified, whether CI ran the changed code, the repo's uses of changed APIs, and the rollback. MERGE, MERGE AFTER CHECKS or DO NOT MERGE, from fixed rules. |
| [`codebase-tour`](../../packs/dev-team/skills/codebase-tour/SKILL.md) | A tour of an unfamiliar repo scoped to one change: commands from CI and package scripts marked run or read, the path the change touches cited to file:line, where the README is wrong, the traps (generated files, a second copy of the logic, untested code, env vars), and a first step that can be checked. |
| [`feature-implement-loop`](../../packs/dev-team/skills/feature-implement-loop/SKILL.md) | Implement a feature/story so it ends up *verified*, not just generated. Takes a description + acceptance criteria, writes code and tests, then runs a review panel (delegating to the `devils-advocate`, `security-reviewer`, and `code-quality` subagents in parallel where available, sweeping the lenses inline elsewhere) to find gaps — broken edge cases, baked-in assumptions, acceptance criteria with no asserting test — and re-generates to close them. Loops until the review is clean or a hard 3-round cap is hit, then reports status (`VERIFIED` / `VERIFIED WITH OPEN ITEMS` / `BLOCKED`), an acceptance-criteria coverage table, and a per-round log. The build-cycle counterpart to the artifact pipeline. |
| [`pre-merge-review`](../../packs/dev-team/skills/pre-merge-review/SKILL.md) | Gate an existing change before merge with **one** command that fires the whole review fleet: a deterministic **mechanical gate** (`scripts/gate.py` runs the project's lint + typecheck + tests; its exit code decides — un-bypassable) **and** the three-reviewer panel — `devils-advocate` (correctness), `security-reviewer` (exploitability), `code-quality` (craft) — dispatched in parallel, then a single **READY / NOT READY** verdict (READY only when the gate is green *and* no blocker/major stands). Where `feature-implement-loop` *generates* and loops, this *judges* a diff you already have; design disagreements escalate to `council-review`. |
| [`devils-advocate`](../../packs/dev-team/skills/devils-advocate/SKILL.md) | Adversarial review of a code change before it merges. The merge answer first, then the bugs that would bite, most consequential first, each traced through the code before it is reported and given a fix as code when it is small. Every test or clean run you cite is judged: could it have caught the bug, and if not, why it passed and which test would fail. Sized to the ask ("top 3", "skip the nits"); invents nothing about the codebase. |
| [`council-review`](../../packs/core/skills/council-review/SKILL.md) | The "Claude Council." Convenes five distinct senior-engineer personas — 🏛 Architect, 🔒 Security, 🛠 Operator/SRE, ⚖️ Pragmatist, 👤 User-Advocate (plus optional bench seats: Performance, Cost, Data & Migration, Accessibility, Compliance) — to deliberate a decision, design, or code change. Each seat takes an independent stance (🟢 support / 🟡 conditions / 🔴 oppose / ⚪ abstain) with evidence; the genuine disagreements surface as named **cruxes**; a **Chair** issues a reconciled verdict (PROCEED / WITH CONDITIONS / REVISE / RECONSIDER / SPLIT) that names the tradeoff chosen, records dissent, and states what would change the decision. Where `devils-advocate` is one voice, the council is many that can disagree. Use for architecture decisions, risky changes before merge, RFC scrutiny, "should we adopt X?", or a pre-mortem. |
| [`threat-model`](../../packs/solution-architect/skills/threat-model/SKILL.md) | STRIDE threat model from a design doc, an architecture description or a diagram — *before* the code exists. Establishes assets / entry points / trust boundaries first, runs STRIDE per boundary crossing, and writes every threat as a concrete actor → path → result scenario (severity 🟥/🟧/🟨/⚪ calibrated to *this* system's assets, not CVSS theater). Credits existing mitigations as verified-vs-assumed, attaches a verification step to every recommendation, and forces the two classic blind-spot sweeps: authz (tenant→tenant, authn ≠ authz) and insider/compromised-credential. Design-phase counterpart to `devils-advocate`. |
| [`accessibility-audit`](../../packs/dev-team/skills/accessibility-audit/SKILL.md) | Adversarial WCAG 2.2 AA audit of a UI — component code, page markup, screenshot, or a described flow. The UI counterpart to `devils-advocate`: every finding cites a **specific success criterion** (number + name + level), names the **user group and assistive tech it blocks** (no victim, no finding), is severity-tagged by task-completion impact (🟥 blocker → ⚪ nit), and carries a concrete fix. Computes real contrast ratios (not eyeballing), sweeps the high-yield checks scanners miss (focus order, name/role/value, alt-text *quality*, error recovery, reflow, target size), tags each finding `[auto]` vs `[manual]` so CI-gateable issues are split from the human-only ones, and states the input's coverage limits — a screenshot audit never claims keyboard operability passes. Ships the WCAG catalog and a worked example. |

## Diagrams

| Skill | What it does |
|---|---|
| [`interactive-diagram`](../../packs/solution-architect/skills/interactive-diagram/SKILL.md) | One self-contained interactive HTML diagram (architecture, data flow, workflow, lifecycle, ERD, sequence, class, tree, timeline or waterfall) from a repo, a description, a schema, incident notes or a trace. Every part and connection cites its file and line or the words it came from, inferred ones are drawn dashed as assumptions, and citations are checked against the repository before the page is written. Laid out automatically, with long flows wrapped onto rows; pan, zoom, click-through evidence, paths, walkthroughs, light and dark, SVG / PNG / Mermaid export; no CDN. Python 3 standard library only. |
| [`figma-diagrams`](../../packs/solution-architect/skills/figma-diagrams/SKILL.md) | Read structure from existing Figma/FigJam files and produce FigJam-importable diagram specs (and comments) via the Figma REST API. Useful when your final deliverable lives in Figma. |
| [`user-journey-map`](../../packs/product-manager/skills/user-journey-map/SKILL.md) | Map one persona's end-to-end journey toward one outcome — 3–6 goal-phase stages (never one-per-screen), each with actions / reasoned emotion scores / pains / **outcome-shaped opportunities** (no solutioning — "add SSO" belongs downstream), rendered as a Mermaid `journey` emotion arc. Declares its **evidence level** up front (`[observational]` / `[survey/analytics]` / `[assumption-based]`) so a hypothesis never masquerades as research; marks the steepest dips, the peak, and the *ending* emotion (peak-end rule); and ranks opportunities down to **1–2 named improvement targets** instead of an unranked pain inventory. Hands committed targets to `user-story-splitter` and measurement to `success-metrics`. |
| [`feedback-synthesis`](../../packs/product-manager/skills/feedback-synthesis/SKILL.md) | Ranked themes from tickets, NPS verbatims, reviews and interview notes, each a problem rather than a feature request, counted by distinct people (a script does the counting), with severity apart from frequency, verbatim quotes with source IDs, what people value, where sources disagree, and what the sample cannot tell. |

## Documentation

| Skill | What it does |
|---|---|
| [`design-doc`](../../packs/solution-architect/skills/design-doc/SKILL.md) | Generate a Google-style engineering design doc (problem → goals/non-goals → alternatives → proposal → risks → rollout) from a feature brief. |
| [`observability-plan`](../../packs/sre-oncall/skills/observability-plan/SKILL.md) | Design the telemetry that makes a service detectable-before-users-complain and debuggable-at-3am. SLIs defined from **user journeys** (good/valid events), not resource graphs — latency SLIs as threshold counts at a percentile, never averages; SLOs with an **error budget in human terms and a spend policy** (what freezes when it's gone); **symptom-based, multi-window burn-rate alerting** where a page means a human must act now and every page is runbook-linked (the alert-fatigue fix); the three pillars split by purpose (metrics for SLOs/alerts with bounded cardinality, structured sampled logs for debugging, tail-sampled traces for cross-service attribution); and a **cardinality + cost budget** so observability doesn't become the surprise invoice. Expands `nfr-spec`'s observability row; feeds `incident-comms`. |
| [`guide-builder`](../../packs/stakeholder-comms/skills/guide-builder/SKILL.md) | Turn notes, a spec or a thread into a guide someone can follow (setup, how-to, onboarding walkthrough, or developer reference) at the length its reader needs. Only what the notes say, with inferences marked in place; steps ordered so nothing is used before it is set up; open questions kept in the reply so the guide can be sent as it stands; the reader told who to ask where the notes leave a gap. Distinct from a runbook for on-call and from `design-doc` (proposal for review). |
| [`context-graph`](../../packs/core/skills/context-graph/SKILL.md) | The graph of decisions behind a codebase, from its ADRs and RFCs: what governs a file now, what it replaced, and the rationale quoted from the record. Finds supersessions only one side records, current decisions pointing at deleted code, two current decisions on the same path, and references to records that don't exist; says "no recorded decision" when there is none. |
| [`event-contract-draft`](../../packs/solution-architect/skills/event-contract-draft/SKILL.md) | An event or message contract as AsyncAPI 3.0 plus a decisions page: past-tense event names, an envelope with an event id for deduplication, the partition key and the ordering it does and doesn't give, at-least-once delivery with idempotent consumers, personal data kept to what a named consumer needs, and additive-only versioning with a dated deprecation. Says no to global ordering and exactly-once up front. |
| [`data-contract`](../../packs/solution-architect/skills/data-contract/SKILL.md) | Draft a data contract for a dataset, table, or event stream others depend on. Schema specified with **per-field semantics and units** (the cents-vs-dollars, UTC-vs-local, gross-vs-net firewall), measurable quality SLAs across freshness / completeness / validity / uniqueness / distribution — each with a threshold, a check, and a **breach action** — a schema-evolution policy that names the silent killer (changing a field's *meaning* under a stable name/type is breaking, and no validator catches it), enumerated consumers (so "breaking" is defined and notices have an address), a named owner, and per-field PII classification. Marks aspirational-vs-met SLAs honestly on existing assets. |

## Agent engineering

Designing the agentic systems themselves — the loops, orchestrations, and budgets that turn "prompting an agent" into infrastructure a team can run unattended. (`feature-implement-loop` under Dev workflow is the in-repo worked example of a supervised loop; `llm-eval-harness` below builds the verifier's quality gate.)

| Skill | What it does |
|---|---|
| [`mcp-pairing`](../../packs/ai-engineering/skills/mcp-pairing/SKILL.md) | Which MCP servers a loop or workflow needs, stage by stage: the context each stage needs, a server only the user named or the vendor publishes, the narrowest scopes (read-only by default, never write on a review or gate stage), what it must not do, an export-file fallback, and the stages that need none. |
| [`subagent-design`](../../packs/ai-engineering/skills/subagent-design/SKILL.md) | Decide whether a task needs several agents — starting from **"the default answer is one agent"**, and from skills and tools loaded on demand before any split; fan-out must be earned by context separation, independence, role conflict or permission separation — then one-mission role cards with typed contracts, a topology with its reason, and a verifier that isn't a generator. Or fold an existing multi-agent system back toward one loop, one subagent at a time against an end-to-end eval. |
| [`agent-budget`](../../packs/ai-engineering/skills/agent-budget/SKILL.md) | The spend spec for an agentic workflow: cheapest-adequate **tier per stage** (light/standard/heavy — heavy verification is never downgraded to save money), three numbers per stage (expected, hard cap, on-cap action — "warn and continue" banned), a run-level cap *below* the sum of stage caps, a **degradation ladder where verification is last and never cut**, and **cost-per-outcome** as the governing metric with a comparison line against the manual alternative — so "$900/week" becomes answerable. Estimates tagged `[assumption]` until calibrated on real runs. |
| [`agent-threat-model`](../../packs/ai-engineering/skills/agent-threat-model/SKILL.md) | Security review of an agent's **capability surface** against the lethal trifecta — private data, untrusted content, an exfiltration vector. Inventories data reach *transitively* (the filesystem tool reaches every secret in `.env`), applies a writer-authorization test that classifies almost every content source untrusted, and sweeps egress past the obvious network tool (rendered markdown images, CI logs, error text, DNS). Scores **paths, not tools** — `fetch` is fine alone and lethal beside a secrets file — then names the architectural fix that breaks a leg, with a verification step. Structurally refuses the two answers teams reach for first: a system prompt telling the model to ignore injected instructions is not a control, and an injection classifier is defense in depth, never a broken leg. |
| [`agent-config-review`](../../packs/ai-engineering/skills/agent-config-review/SKILL.md) | Whether a coding agent's setup gives more access than the work needs, read across every scope that applies (Claude Code user, project, local and managed settings; hooks; MCP servers; subagent tools; Codex profiles), with each finding's file and line, what it lets happen, and the exact replacement config. SAFE AS CONFIGURED, TIGHTEN BEFORE USE or DO NOT USE. |
| [`judge-audit`](../../packs/ai-engineering/skills/judge-audit/SKILL.md) | Whether an LLM judge can be trusted for the decision its scores drive: chance-corrected and weighted agreement with expert labels, broken down by the variants being compared so a bias toward one arm shows, each run reported separately, rare-class precision and recall with intervals, position and length bias, checked against the user's own gate. |
| [`agent-incident-response`](../../packs/ai-engineering/skills/agent-incident-response/SKILL.md) | The first hour after an AI agent or its tooling went wrong (a leaked key, a destructive command, a runaway bill, a malicious MCP server, an injected agent): the answer to the question asked, then the first 15 minutes in order, revoking at the provider before anyone touches git, with exact recovery steps and who to tell by when. |

## AI adoption & observability

| Skill | What it does |
|---|---|
| [`ai-use-case-triage`](../../packs/ai-engineering/skills/ai-use-case-triage/SKILL.md) | Rank candidate AI use cases on value × feasibility × risk with the **weights shown** (default 40/35/25). Each candidate is restated as *a workflow and a person*, never a technology; feasibility asks whether the output can be **verified before it matters**, not whether a model can produce it. Produces a recommended first slice with an **observable kill condition** and a time box, plus a mandatory **not-yet list** where every rejection carries the condition that would promote it. A portfolio with no rejections hasn't triaged anything. |
| [`ai-adoption-rollout`](../../packs/ai-engineering/skills/ai-adoption-rollout/SKILL.md) | Plan the **human** rollout (the counterpart to `migration-plan`'s technical one) — cohorts smallest-first with a reason each is next, per-cohort hands-on enablement built from what the pilot actually got stuck on, champions as roles **with protected hours**, and an adoption **gate per wave** (observable + threshold + bake time + rollback). The comms plan must state explicitly **what will not change** about headcount and evaluation; silence there is read as bad news and is the biggest driver of quiet non-adoption. Licences activated is not adoption. |
| [`llm-eval-harness`](../../packs/ai-engineering/skills/llm-eval-harness/SKILL.md) | Design the **dev-loop quality gate** for an LLM-powered feature (prompt, RAG, agent, classifier) — so prompt and model changes ship on numbers, not vibes. A versioned golden set in three deliberate buckets (representative from real logs, adversarial/edge, and regression cases frozen from every past failure); the **cheapest adequate grading method per case** (programmatic → structured assertions → LLM-as-judge only when quality is genuinely subjective, and then validated against human labels with bias controls); a metric matched to the task with **both gates set before the first run** (no-regression + critical-subset-at-100%); a failure taxonomy that points iteration at the biggest bucket; and cost/latency tracked beside quality. Enforces the held-out split and the no-tuning-on-test rule. Provider-neutral. |

## Claude API

Skills for teams building directly on the Anthropic API — prompt caching strategy, token budgeting, eval generation for skills, and tool-use schema authoring.

| Skill | What it does |
|---|---|
| [`prompt-caching-advisor`](../../packs/api-builder/skills/prompt-caching-advisor/SKILL.md) | Analyzes a prompt or conversation structure and identifies the highest-value `cache_control` breakpoints — which blocks to cache, where to place the checkpoint, and estimated hit rate. Warns when a cacheable block is below the minimum threshold (~1,024 tokens for Haiku, ~2,048 for Sonnet/Opus). Produces an annotated messages array and a one-paragraph cache strategy summary. |
| [`token-budget-estimator`](../../packs/api-builder/skills/token-budget-estimator/SKILL.md) | Breaks down token usage for an agentic workflow by component — system prompt, injected context, tool definitions, tool results, context accumulation, and output — surfaces the dominant cost driver, and recommends concrete `max_tokens` controls. Covers extended thinking (`budget_tokens`) when relevant. |
| [`eval-harness-generator`](../../packs/api-builder/skills/eval-harness-generator/SKILL.md) | Takes a SKILL.md and generates 8–12 eval cases (happy path, edge, anti-pattern, refusal) ready to drop into the skill's `evals/cases.json`. Each case has a realistic trigger, checkable `expected_shape` criteria, and `must_not_include` guards from the skill's own quality bar. |

## Skill authoring

| Skill | What it does |
|---|---|
| [`skill-author`](../../packs/skill-engineering/skills/skill-author/SKILL.md) | Writes a portable Agent Skill folder from a described task: routable description, decisive steps, quality bar, boundaries naming siblings, evals, and per-tool install paths. |
| [`skill-review`](../../packs/skill-engineering/skills/skill-review/SKILL.md) | Audits a skill folder for routing, sibling collisions, portability, safety (OWASP AST IDs), structure and evals, with a stdlib lint script and a READY / FIX FIRST / REWRITE verdict. |

## Stakeholder communication

| Skill | What it does |
|---|---|
| [`decision-log`](../../packs/stakeholder-comms/skills/decision-log/SKILL.md) | Extract decisions, action items, owners, and due dates from meeting notes, Slack threads, or transcripts into a structured log with source attribution. |
| [`incident-comms`](../../packs/sre-oncall/skills/incident-comms/SKILL.md) | Draft the messages you send *while an incident is still burning* — audience-segmented into customer status-page posts, internal stakeholder updates that arm the relayer, and three-sentence exec briefs (business impact + the ask). Every message leads with reader-facing impact (not internal symptom), uses the precise status vocabulary (investigating / identified / monitoring / resolved), commits only to the **next-update time** (never a fix ETA or speculative cause you'd have to retract), and stays blameless and screenshot-safe. Acknowledge → update-on-committed-cadence → verified resolve. |

## Design and brand

Capture a brand once, and plan a deck for its audience. `brand-kit` writes the `brand.json` that the Word and PowerPoint converters apply with `--brand`.

| Skill | What it does |
|---|---|
| [`brand-kit`](../../packs/design/skills/brand-kit/SKILL.md) | Capture a brand as a reusable `brand.json`: logo files (and an on-dark version), five colour roles as hex codes, heading and body fonts, voice (words to use and avoid), imagery rules, a PowerPoint template, contact details and legal footer. Every value is traced to its source and tagged `[explicit]` or `[inferred]`; a stdlib checker fails malformed hex codes, text contrast below 4.5:1 and missing files, and flags SVG logos PowerPoint can't use. Writes a one-page `BRAND.md` too. |
| [`slide-outliner`](../../packs/design/skills/slide-outliner/SKILL.md) | Outline an architecture-review or pitch deck — slide titles, key points, and speaker notes — sized to a target time budget. Doesn't generate PPTX. |

## Converters

| Skill | What it does |
|---|---|
| [`file-to-markdown`](../../packs/converters/skills/file-to-markdown/SKILL.md) | Clean Markdown from .docx, .pptx, .xlsx, .html, .csv, .json or PDF, keeping headings, lists, tables, links and speaker notes, with a report of everything dropped. |
| [`md-to-docx`](../../packs/converters/skills/md-to-docx/SKILL.md) | Markdown to a Word .docx with real Heading styles (navigation pane, TOC), live links, lists, tables, code, embedded images, optional brand fonts, and a warning per dropped construct. |
| [`md-to-pptx`](../../packs/converters/skills/md-to-pptx/SKILL.md) | Markdown to a PowerPoint deck with nothing to install: one heading per slide, real tables and embedded images, comments as speaker notes, and a section too long for one slide split onto "continued" slides at full size. The reply names every split, everything dropped, and any speaker note that would go out with the file. |
| [`md-to-confluence`](../../packs/converters/skills/md-to-confluence/SKILL.md) | Markdown to a Confluence page in storage format: real code blocks, tables, tasks and panels, images listed as attachments, and an optional publish that first shows which page it will change and at what version, refuses stale or wrong-space overwrites, and reads credentials only from the environment. |
| [`md-to-xlsx`](../../packs/converters/skills/md-to-xlsx/SKILL.md) | Markdown tables, CSV or JSON to an Excel .xlsx: one sheet per table named from its heading, typed numbers, currency, percentages and dates, frozen filtered header, formulas inert by default. |

## Data & analytics

| Skill | What it does |
|---|---|
| [`dashboard-spec`](../../packs/data-analytics/skills/dashboard-spec/SKILL.md) | A dashboard brief built from a decision: prioritised questions, one chart per question with its type and defined metric, filters, freshness SLA, layout and a cut list. |
| [`sql-review`](../../packs/data-analytics/skills/sql-review/SKILL.md) | A correctness-first SQL review: join fan-out, NULL traps, timezone and date boundaries, integer division, window frames, then performance, each finding with the wrong result and corrected SQL. |

## Experience design

| Skill | What it does |
|---|---|
| [`content-design`](../../packs/experience-design/skills/content-design/SKILL.md) | Content spec for a page from user needs: need statements, prioritised questions, structure, plain-language draft with a stdlib before/after readability check, and a cut list. |
| [`information-architecture`](../../packs/experience-design/skills/information-architecture/SKILL.md) | Sitemap and navigation model from a content inventory: task-based groups, user-word labels with a rationale table, global/local/utility nav, Mermaid diagram, findability risks, and a tree-test or card-sort plan. |
| [`locale-check`](../../packs/experience-design/skills/locale-check/SKILL.md) | Pre-release translation QA. A stdlib script checks every target locale against the source across JSON, ARB, gettext, Android and iOS files: missing keys, dropped placeholders, ICU syntax and select keywords, the plural forms each language needs, markup balance and character budgets; reordered placeholders and named screens are read for meaning. The reply leads with ship or not, then the fixes by locale. |
| [`ux-writing`](../../packs/experience-design/skills/ux-writing/SKILL.md) | Interface string table for a flow: every button, label, error, empty, loading and success string with context, character budget, a variant, and a terminology list. |

## Governance, risk & compliance

| Skill | What it does |
|---|---|
| [`dpia`](../../packs/grc/skills/dpia/SKILL.md) | A GDPR DPIA draft for one processing activity in Article 35(7) order: data inventory, lawful basis per purpose, risks to individuals, measures, residual risk, prior-consultation view, DPO questions. |
| [`risk-register`](../../packs/grc/skills/risk-register/SKILL.md) | A risk register CSV with cause-event-consequence risks, inherent and residual scores on a defined scale, owners, treatments and review triggers, plus a script-checked heat map and top decisions. |
| [`soc2-evidence-map`](../../packs/grc/skills/soc2-evidence-map/SKILL.md) | Controls mapped to the SOC 2 criteria in scope, with the Type I or Type II evidence, source system, owner, frequency and gaps per control, as a table and CSV. |
| [`security-questionnaire-response`](../../packs/grc/skills/security-questionnaire-response/SKILL.md) | Draft answers to a customer security questionnaire from your own policies and reports: Yes, No, Partial or Not applicable with a short response and the document and section behind it. Uncovered questions are marked as needing input, and conflicts, stale evidence and answers that commit to future work are flagged for the security owner. |

## Infrastructure as code

| Skill | What it does |
|---|---|
| [`terraform-module`](../../packs/infra-as-code/skills/terraform-module/SKILL.md) | A reusable Terraform module: versions.tf, typed and validated variables, secure defaults, a merged tags variable, a basic usage example, and a README with inputs and outputs tables. |
| [`terraform-plan-review`](../../packs/infra-as-code/skills/terraform-plan-review/SKILL.md) | A pre-apply review of a terraform plan: every destroy and replace with its cause, stateful and access changes, drift, out-of-scope changes, and a SAFE / CARE / DO NOT APPLY verdict. |

## Frontend

| Skill | Produces |
|---|---|
| [`web-performance-review`](../../packs/frontend/skills/web-performance-review/SKILL.md) | What makes a page slow for real users, from a Lighthouse or PageSpeed Insights report: field p75 decides whether there is a problem and the lab run explains why, the LCP element and its slowest phase, what shifts and why, and fixes ranked by how much each moves the failing vital. |
| [`rendering-strategy`](../../packs/frontend/skills/rendering-strategy/SKILL.md) | How each route of a web app is rendered (static, revalidated, server, client, edge or a mix), decided per route from freshness, personalisation, indexing, cost and interactivity, with each route's cache key, invalidation event and failure mode. |
| [`bundle-size-review`](../../packs/frontend/skills/bundle-size-review/SKILL.md) | What makes a JavaScript bundle heavy and what can safely come out, from webpack, esbuild or Vite stats: exact byte sizes of what each entry loads before first render, the import chain behind each heavy module, duplicates with both install paths, and polyfills checked against the repo's own browser targets. Given before and after stats, what grew, why, and which per-entry budget would have caught it. |

## Research

| Skill | What it does |
|---|---|
| [`hypothesis-comparison`](../../packs/research/skills/hypothesis-comparison/SKILL.md) | Analysis of competing hypotheses: consistency matrix, hypotheses ranked by evidence against them, diagnostic evidence and linchpins, and the next observation that discriminates. |
| [`research-plan`](../../packs/research/skills/research-plan/SKILL.md) | A decision-led research plan: precise question, sub-questions with the finding that would change the decision, method per sub-question, inclusion criteria, search strings, stopping rule. |
| [`source-synthesis`](../../packs/research/skills/source-synthesis/SKILL.md) | What a set of supplied sources supports on your question, in the size you asked for: nothing from outside unless labelled where it appears, echoes counted once, the sources' own sums checked, and a labelled estimate when you need a figure they don't settle. A fully cited literature review, with a citation checker, when that is the ask. |
| [`manuscript-check`](../../packs/research/skills/manuscript-check/SKILL.md) | A paper, thesis chapter or report checked before submission: every citation against the reference list both ways, numbered or author-year, with near misses named (the right author with another year, a misspelt name), duplicate references, Figure, Table and Section references that don't exist or are never made, footnotes and abstract length, then the list read for style consistency. |

## Job applications

| Skill | What it does |
|---|---|
| [`job-fit-analysis`](../../packs/career/skills/job-fit-analysis/SKILL.md) | A posting compared with a resume: a verdict, the screening requirements first, each requirement marked met, partly, not shown or not met with the resume line behind it, and questions about what the resume doesn't show. |
| [`resume-tailor`](../../packs/career/skills/resume-tailor/SKILL.md) | A resume reworked for one posting in its own format (Markdown, Typst, LaTeX, Word) with every employer, title, date and number unchanged, lists of what was cut, what was added from outside the resume and what it cannot claim, and a script that lists figures and names the original doesn't contain. |
| [`cover-letter`](../../packs/career/skills/cover-letter/SKILL.md) | A cover letter under a page from the resume and the posting, with no enthusiasm, company facts or experience the person didn't supply, checked by the same script. |
| [`application-form-answers`](../../packs/career/skills/application-form-answers/SKILL.md) | An answer sheet for a job application form in the form's own order: answers drafted from the resume inside each word limit, the questions that could screen the application out named first, and declarations (right to work, salary, conflicts, monitoring) handed back unanswered with what on the resume bears on them. |

## Building design

| Skill | What it does |
|---|---|
| [`floor-plan-layout`](../../packs/civil-architect/skills/floor-plan-layout/SKILL.md) | A schematic floor plan placed from the programme inside the footprint and drawn as a dimensioned SVG, shown only once a checker passes it: no overlaps, nothing outside the outline, every door on a shared wall, every room reachable from an entrance, every habitable room with a window. |

## Operations

| Skill | What it does |
|---|---|
| [`shift-roster`](../../packs/operations-manager/skills/shift-roster/SKILL.md) | A week or fortnight rota from availability, shift needs and working-time rules, checked by a script for cover by skill, double-booking, hours, rest across midnight and days in a row, and handed back in the person's own sheet with every change listed. |

## Events

| Skill | What it does |
|---|---|
| [`run-of-show`](../../packs/event-planner/skills/run-of-show/SKILL.md) | Timed running order checked by a stdlib script for room overlaps, people in two places or without walking time, changeovers shorter than a room needs and items outside venue hours; drawn as a timeline per room. |

## Startup legal

| Skill | What it does |
|---|---|
| [`contract-check`](../../packs/startup-legal/skills/contract-check/SKILL.md) | An agreement checked before a founder signs or sends it: a script finds blanks left in, references to clauses or exhibits that don't exist, numbering that skips, terms defined twice or never defined, amounts whose words and figures disagree, impossible dates and each renewal notice deadline; then a read from the founder's side for liability, indemnities, IP, payment, renewal and exclusivity, with wording to ask for. |
| [`cap-table`](../../packs/startup-legal/skills/cap-table/SKILL.md) | Who owns what through post- and pre-money SAFEs, convertible notes with interest and a priced round with an option-pool top-up: each conversion price and whether the cap or discount set it, what the top-up costs the founders in money, the table before and after, and other valuations, checked to sum to 100 %. |
| [`vesting-schedule`](../../packs/startup-legal/skills/vesting-schedule/SKILL.md) | Vesting for founder stock, restricted stock, options and RSUs: cliff date and amount, every vesting date in whole shares that sum exactly, what is vested on any date, what a leaver keeps and their last day to exercise, single- and double-trigger acceleration, and the US 83(b) deadline moved past weekends and federal holidays. |
| [`lease-check`](../../packs/startup-legal/skills/lease-check/SKILL.md) | A first office lease turned into its real cost and exits: rent by year through stepped rents and capped index reviews, what signing commits to up to each break and to the end, every break, renewal and notice deadline as a date, and the clauses that hurt a small tenant with wording to ask for. |

## Education

| Skill | What it does |
|---|---|
| [`exam-paper-check`](../../packs/educator/skills/exam-paper-check/SKILL.md) | An exam paper and its mark scheme checked before printing: part marks against question totals and questions against the paper's (an either/or counted once), numbering that skips, parts the scheme misses or marks differently, objectives off their weighting, minutes per mark, then the questions read for wording and fairness. |

## What's in a skill

Every skill folder follows the same layout, so installation is the same anywhere. It lives in its pack, at `packs/<pack>/skills/<skill-name>/` ([RFC-0034](../../docs/rfcs/0034-physical-pack-layout.md)), and is self-contained: copy that one folder and it works.

```
packs/<pack>/skills/<skill-name>/
├── SKILL.md              # The instructions the AI agent reads — entry point
├── manifest.json         # Name, description, version, declared deps, required env vars
├── requirements.txt      # (optional) Python deps if the skill has scripts
├── reference.md          # (optional) Long-form reference material
├── examples/             # (optional) Worked examples the agent can study
├── templates/            # (optional) Starter snippets the agent can copy from
├── evals/                # (optional) Acceptance checks — evals.json (prompt + assertions) + eval_queries.json (trigger phrases)
└── scripts/              # (optional) Executable helpers the agent invokes
```

The `manifest.json` is the canonical machine-readable summary: its `deps` block lists `pip` / `npm` packages, and `env.required` lists env vars that must be set before the skill works. Its `related` block lists the sibling skills this one hands off to, builds on, or names as alternatives — the companions to install if you want the pipelines to work end-to-end. Its `model` block declares the cost-effective model tier for the skill (see below).
