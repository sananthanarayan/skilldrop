# SRE / on-call

Operate the service: observability design, incident communications, and capacity/cost models.

`/plugin install sre-oncall@skilldrop` · generated from [`main`](https://github.com/sananthanarayan/skilldrop) — do not edit.

## Start here: Decide what to measure on a service, and what should page the on-call

Paste this into Claude Code:

```text
Design an observability plan for our payments-api service: its critical journeys are card checkout and refunds, it depends on Postgres and Stripe, and the payments on-call gets about 40 pages a week, most of them CPU alerts nobody acts on.
```

- **How to tell it worked:** observability-plan returns SLIs measured from the user's side, SLOs with an error budget in minutes and a policy for when it is spent, burn-rate alerts split into page and ticket, and a metrics, logs and traces split with a cardinality and cost budget.
- **If nothing happens:** If observability-plan does not activate, ask for it by name ("use observability-plan") and check that its folder exists in your skills folder (`~/.claude/skills/` by default).

## Loops

- `ship-a-draft`

## Skills

- `capacity-cost-model`
- `context-graph`
- `council-review`
- `incident-comms`
- `observability-plan`
- `output-hygiene`

More: https://sananthanarayan.github.io/skilldrop/packs/sre-oncall/
