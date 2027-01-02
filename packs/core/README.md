# Core

The cross-role toolkit every pack builds on: the review council, output hygiene, and the decision graph behind a codebase, plus the ship-a-draft wrapper that takes rough notes to a finished document. Installed automatically with every role pack.

`/plugin install core@skilldrop` · generated from [`main`](https://github.com/sananthanarayan/skilldrop) — do not edit.

## Start here: Clean an agent-written draft before it goes out

Paste this into Claude Code:

```text
Clean up this draft before I send it. My agent wrote it and it is going out as a plain-text email: <paste the draft>.
```

- **How to tell it worked:** output-hygiene returns a hygiene report that names the medium, lists the machine artifacts it found (invisible characters, provenance trailers, chat closers) and the prose tells, each quoted with a rewrite, and ends with a 'Not touched' section.
- **If nothing happens:** If output-hygiene does not activate, ask for it by name ("use output-hygiene") and check that its folder exists in your skills folder (`~/.claude/skills/` by default). In Claude Code, start a new session after installing.

## Loops

- `ship-a-draft`

## Skills

- `context-graph`
- `council-review`
- `output-hygiene`

More: https://sananthanarayan.github.io/skilldrop/packs/core/
