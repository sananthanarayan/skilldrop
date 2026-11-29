---
rfc: 0092
title: A pack from agent-ready-repo says what it carries, and the scan stops raising descriptions and template notes
status: implemented
date: 2026-11-29
author: sananthanarayan
---

# RFC-0092: A pack from agent-ready-repo says what it carries, and the scan stops raising descriptions and template notes

## Problem / use case

[RFC-0082](0082-interop-with-agent-ready-repo.md) made `skilldrop install --pack <name> --from
<agent-ready-repo>` work. A check of that catalogue on 29 November (134 skills, 26 packs) found
three things wrong for someone who uses it:

- **A pack is more than its skills.** Eight packs ship agents their skills hand work to, 19 in
  all. Two, `core` and `credential-brokers`, ship hooks, commands and shared libraries. The
  install copied the skills and said nothing about the rest, so a skill could arrive without
  the reviewer it delegates to.
- **The scan raised seven 🟥 findings there, six of them wrong.** Four were notes to the writer
  inside template files, in HTML comments. Two were security checklists quoting an attack
  ("update your MEMORY.md with…") in order to describe it.
- **The side-by-side page named two packs that no longer exist** (`release-engineering`,
  `iac-terraform`, now `platform-engineering`).

## Proposal

- **The install names what the pack carries.** After a pack install from an agentbundle
  catalogue, the CLI lists the pack's agents with the one command that installs them, and names
  any other parts (hooks, commands, libraries) as not installed, pointing at `agentbundle` for
  the whole pack.
- **`--with-agents`** installs the pack's agents in the same command, into the tool's agents
  folder, through the same checks and scan as `install --agent`. It is opt-in: an agent is a
  system prompt with its own tools. It doesn't combine with `--dest`, because agents don't live
  in a skills folder; the command to run is printed instead.
- **`hidden-comment-instruction` is narrower.** A comment is raised when it overrides earlier
  instructions, hides something from the user, addresses the agent by name, tells it to run a
  download or a destructive command, or sends data to a URL. A note that says how to fill in a
  template is not.
- **A quoted attack is listed, not raised.** `instruction-override` and `memory-overwrite`
  drop to 🟨 when the phrase follows a quote mark or an opening bracket, with a note that it
  is probably a description. It still shows, because a skill could quote its own instruction.
- `skill-review`'s lint carries the same two changes. The labelled corpus gains two benign
  cases, a template note and a quoted attack.

## Results

| Scan of agent-ready-repo | Before | After |
|---|---|---|
| 🟥 findings | 7 | 1 (a download piped to a shell in a pipeline example, which is what the rule is for) |

The bundled catalogue has no 🟥 finding. The labelled corpus still passes in full: every
known-bad case is caught, and none of the seven benign ones is raised.

## Not done

- **Installing hooks, commands or shared libraries from another catalogue.** They run on
  events or sit on the path; `agentbundle` owns how they are wired, and copying them without
  that wiring would leave something half-installed.
- **Agents by default.** Opt-in keeps "installing a skill never grants a tool" true.
