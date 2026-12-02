# AI engineering

Adopt and build AI systems: use-case triage and rollout, plus agent loop design, subagent orchestration, spend budgets, agent security review, eval harnesses, and AI-usage reporting.

`/plugin install ai-engineering@skilldrop` · generated from [`main`](https://github.com/sananthanarayan/skilldrop) — do not edit.

## Start here: Choose which AI use case a team should start with

Paste this into Claude Code:

```text
Where should we start with AI? Our support team has 12 people on Zendesk and no AI tools today. The ideas so far: drafting first replies to tickets, summarising long threads for handover, tagging incoming tickets by topic, and answering refund questions without an agent. Legal is worried about customer data.
```

- **How to tell it worked:** ai-use-case-triage scores each use case on value, feasibility and risk with the weights shown, names one first slice with the observable that would prove or kill it, and lists the rest as not-yet with the condition that would promote each.
- **If nothing happens:** If ai-use-case-triage does not activate, ask for it by name and check that its folder exists in your skills folder (`~/.claude/skills/` by default).

## Loops

- `ship-a-draft`
- `ship-agent`

## Skills

- `agent-budget`
- `agent-config-review`
- `agent-incident-response`
- `agent-threat-model`
- `ai-adoption-rollout`
- `ai-use-case-triage`
- `context-graph`
- `council-review`
- `judge-audit`
- `llm-eval-harness`
- `mcp-pairing`
- `output-hygiene`
- `subagent-design`

More: https://sananthanarayan.github.io/skilldrop/packs/ai-engineering/
