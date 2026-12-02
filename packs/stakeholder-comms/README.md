# Stakeholder comms

Non-technical audiences: decision logs and guides people can follow. Decks live in the design pack.

`/plugin install stakeholder-comms@skilldrop` · generated from [`main`](https://github.com/sananthanarayan/skilldrop) — do not edit.

## Start here: Turn a meeting into decisions with owners and dates

Paste this into Claude Code:

```text
Pull the decisions and action items out of these meeting notes, with an owner and a due date for each: <paste the notes>.
```

- **How to tell it worked:** decision-log returns each decision and action item with its owner and due date, and lists what the notes left unassigned.
- **If nothing happens:** If decision-log does not activate, ask for it by name ("use decision-log") and check that its folder exists in your skills folder (`~/.claude/skills/` by default).

## Loops

- `ship-a-draft`

## Skills

- `context-graph`
- `council-review`
- `decision-log`
- `guide-builder`
- `output-hygiene`

More: https://sananthanarayan.github.io/skilldrop/packs/stakeholder-comms/
