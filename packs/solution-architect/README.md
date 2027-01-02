# Solution architect

Design-phase artifacts: diagrams, decision records, design docs, contracts, schemas, threat models, and the reviews that gate them.

`/plugin install solution-architect@skilldrop` · generated from [`main`](https://github.com/sananthanarayan/skilldrop) — do not edit.

## Start here: Set the quality targets for a feature before it is designed

Paste this into Claude Code:

```text
Set the non-functional requirements for a password-reset email flow: about 2,000 resets a day, peaks after a marketing send, users in the EU and US.
```

- **How to tell it worked:** nfr-spec returns each non-functional category with a measurable target and how to verify it, an explicit not-applicable list, and tagged defaults where it had to assume.
- **If nothing happens:** If nfr-spec does not activate, ask for it by name ("use nfr-spec") and check that its folder exists in your skills folder (`~/.claude/skills/` by default).

## Loops

- `ship-a-draft`

## Skills

- `context-graph`
- `council-review`
- `data-contract`
- `design-doc`
- `event-contract-draft`
- `figma-diagrams`
- `interactive-diagram`
- `nfr-spec`
- `output-hygiene`
- `threat-model`

More: https://sananthanarayan.github.io/skilldrop/packs/solution-architect/
