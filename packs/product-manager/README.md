# Product manager

Direction to requirements: business cases, interviews, journey maps, feedback synthesis and success measurement.

`/plugin install product-manager@skilldrop` · generated from [`main`](https://github.com/sananthanarayan/skilldrop) — do not edit.

## Start here: Decide whether a product idea is worth building

Paste this into Claude Code:

```text
Write a business case for letting customers pause their subscription for up to three months instead of cancelling: we lose about 400 subscribers a month at $18 each, and a survey says a third would pause instead.
```

- **How to tell it worked:** business-case returns a recommendation with the arithmetic behind every benefit, a do-nothing option, and the one assumption that would flip it.
- **If nothing happens:** If business-case does not activate, ask for it by name ("use business-case") and check that its folder exists in your skills folder (`~/.claude/skills/` by default).

## Loops

- `ship-a-draft`

## Skills

- `business-case`
- `context-graph`
- `council-review`
- `feedback-synthesis`
- `output-hygiene`
- `requirements-interview`
- `success-metrics`
- `user-journey-map`

More: https://sananthanarayan.github.io/skilldrop/packs/product-manager/
