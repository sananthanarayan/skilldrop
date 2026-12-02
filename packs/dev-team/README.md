# Dev team

Build-and-ship: story splitting, implementation with adversarial review, test plans, pull request descriptions, a ranked technical-debt register, migrations, launch readiness, release notes, and merge gates.

`/plugin install dev-team@skilldrop` · generated from [`main`](https://github.com/sananthanarayan/skilldrop) — do not edit.

## Start here: Find out whether your current branch is safe to merge

Paste this into Claude Code:

```text
Is this branch safe to merge? Run a pre-merge review on the current diff.
```

- **Before you start:** A git repository with changes on a branch
- **Before you start:** The reviewer subagents, for the full panel: `skilldrop install --panel review` (the Claude plugin includes them)
- **How to tell it worked:** pre-merge-review runs the project's lint, typecheck and tests through its gate script, then the reviewer panel, and ends with READY or NOT READY.
- **If nothing happens:** If the gate script cannot find your lint or test commands, tell it what they are. If the panel is skipped, install the reviewer subagents with `skilldrop install --panel review`.

## Loops

- `ship-a-draft`
- `modernize`
- `release`

## Skills

- `accessibility-audit`
- `behaviour-equivalence`
- `codebase-tour`
- `context-graph`
- `council-review`
- `dependency-upgrade-review`
- `devils-advocate`
- `feature-implement-loop`
- `migration-plan`
- `output-hygiene`
- `pre-merge-review`
- `refactor-plan`
- `rollout-plan`
- `tech-debt-register`
- `test-plan-generator`
- `user-story-splitter`

More: https://sananthanarayan.github.io/skilldrop/packs/dev-team/
