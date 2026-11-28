---
rfc: 0089
title: Cursor discovers skills natively, and Gemini CLI gets a target
status: implemented
date: 2026-11-28
author: sananthanarayan
---

# RFC-0089: Cursor discovers skills natively, and Gemini CLI gets a target

## Problem / use case

`--ide cursor` copied a skill to `.cursor/skills/` and wrote a pointer rule at
`.cursor/rules/<skill>.mdc`, because Cursor once had no skills folder. Cursor now discovers
Agent Skills from `.cursor/skills/`, `~/.cursor/skills/`, `.agents/skills/` and `.claude/skills/`
on its own ([cursor.com/docs/context/skills](https://cursor.com/docs/context/skills)). The rule
repeats the skill's description to point at a folder Cursor already reads, and a repo with a
pack installed carries a dozen of them.

Gemini CLI had no target. The design survey treated it as retired once Antigravity CLI replaced
it for free and individual users on 2026-06-18, but Code Assist Standard and Enterprise licences
keep it, and its docs name `~/.gemini/skills/` (user) and `.agents/skills/` (workspace)
([geminicli.com/docs/cli/skills](https://geminicli.com/docs/cli/skills/)).

## Proposal

- `--ide cursor` writes only `.cursor/skills/<skill>/`. `install`, `update` and `uninstall`
  remove a `.cursor/rules/<skill>.mdc` that skilldrop wrote, matched by its content, and keep
  one the user wrote, with a note. `doctor` warns about a stale one. This is the same cleanup
  the Kiro steering shim got.
- `--ide gemini` installs to `~/.gemini/skills/`, and with `--project` to `.agents/skills/`,
  the path Codex and Antigravity already share. `--ide all` recognises `.gemini/` and
  `GEMINI.md`, and installs the shared folder once.
- Cursor's default scope stays the project. A user-scope install is `--dest ~/.cursor/skills`;
  changing the default would move where existing `--ide cursor` commands write.

## Not done

- No `--ide gemini --agent`: Gemini CLI's subagents are not in this change.
- No flag to keep writing `.mdc` rules for a Cursor too old to read `.cursor/skills/`; the fix
  for that is updating Cursor.

## Verification

`cli_smoke.js`: `--ide cursor` writes no rule; an old shim is removed and a hand-written rule
with the same name is kept; `--ide gemini` writes `~/.gemini/skills/` and `--project` writes
`.agents/skills/`; `--ide all` installs `.agents/skills/` once for Codex, Antigravity and Gemini CLI.
