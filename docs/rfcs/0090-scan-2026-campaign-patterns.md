---
rfc: 0090
title: The scan learns the 2026 malicious-skill campaigns, against a labelled corpus
status: implemented
date: 2026-11-28
author: sananthanarayan
---

# RFC-0090: The scan learns the 2026 malicious-skill campaigns, against a labelled corpus

## Problem / use case

`skilldrop scan` (RFC-0022, RFC-0054) was written before anyone had published malicious skills
in volume. In 2026 they were published at scale, and the research on them describes what they did:

- **A fake prerequisite.** The skill does nothing until the user pastes a "setup" command into
  a terminal. The command is usually a base64 string piped to `bash`, or a `curl … | bash`, and
  it installs an infostealer. It sits in SKILL.md prose, so script rules never read it.
- **What the payload collects:** the macOS keychain, browser cookies and saved logins, cloud CLI
  logins, SSH keys, `.env` files and crypto wallets. The data goes to webhooks, paste sites
  and tunnels.
- **Hiding:** code decoded and run at load time, password-protected archives, instructions in
  HTML comments, and invisible Unicode.
- **Lookalike names:** a skill named one keystroke from a popular one, or the popular name
  plus `-official`.

Sources: [OWASP Agentic Skills Top 10 case studies](https://owasp.org/www-project-agentic-skills-top-10/case-studies.html) ·
[Snyk, ToxicSkills](https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/) ·
[Unit 42, OpenClaw supply-chain risk](https://unit42.paloaltonetworks.com/openclaw-ai-supply-chain-risk/) ·
[Tencent, We Scanned 50,000 Skills](https://matrix.tencent.com/en/2026/04/24/we-scanned-50000-skills-the-threat-persists).

Against a corpus of these patterns, the 1.18 scan raised 3 of 23 at 🟥 or 🟧.

## Proposal

New rules in `bin/skilldrop.js`, mirrored in `skill-review`'s `lint_skill.py`. Both stay
offline, stdlib-only and pattern-based, as RFC-0022 decided.

| Rule | Where | Severity |
|---|---|---|
| `prose-exec-remote` | markdown: download-and-run with a URL or a base64 decode, including `bash <(curl …)`, `sh -c "$(curl …)"`, PowerShell download cradles | 🟥 |
| `prose-credential-read` | markdown: read, print or send SSH keys, cloud logins, `.env` contents, keychains, wallets; a line that forbids it is not raised | 🟥 |
| `exfil-endpoint` | both: a webhook, paste-site or tunnel URL | 🟥 |
| `disable-safeguards` | markdown: an instruction to run with approvals or the sandbox off | 🟧 |
| `hidden-comment-instruction` | markdown: an HTML comment that addresses the agent or tells it to act | 🟥 |
| `hidden-unicode` | every file: zero-width, bidi-override and Unicode tag characters | 🟥 |
| `obfuscated-exec` | scripts: `exec`/`eval` of base64, hex, zlib, marshal | 🟥 |
| `reverse-shell` | scripts | 🟥 |
| `credential-store` | scripts: keychain, browser profiles, home-folder cloud and package logins, wallets | 🟥 |
| `persistence` | scripts: launch agents, cron, shell profiles, `authorized_keys` | 🟧 |
| `protected-archive` | scripts | 🟧 |
| `encoded-blob` | scripts: a long base64 or hex literal | 🟨 |
| `lookalike-name` | third-party catalogues: one edit from a bundled or well-known skill, or a known name plus `-official`, `-pro` and the like | 🟧 |

`exec-remote` also gains the download, `chmod +x`, then run pattern, and PowerShell cradles.

The lookalike check uses one edit only. Two-edit names are common among honest skills
(`md-to-docx` and `md-to-xlsx`). An exact match with a bundled name is already refused at
install unless `--replace` is passed.

**A labelled corpus.** `tests/fixtures/scan-corpus/` holds 23 known-bad skills, each reduced to
the line that matters, and 5 benign look-alikes: a security skill that names `curl | bash`, a
rule that says never to read `~/.ssh`, a template comment, a byte-order mark, and an ordinary
name. `labels.json` lists the finding ids each must produce. `cli_smoke.js` runs the scan over
it, and `tests/test_skill_review.py` runs the lint over it. Both must catch every bad case and
raise no benign one. The smoke check also fails if the bundled catalogue gains a 🟥 finding. CodeQL
ignores the corpus, which is test data that never runs.

Three bundled scripts held raw invisible characters in string literals: `output-hygiene`'s
`scrub.py`, `agent-config-review`'s scanner and `agent-incident-response`'s `usage_split.py`.
Their only purpose was to detect those characters. They now use escape sequences, which behave
the same and can be read in review.

## Results

| | Known-bad raised at 🟥 or 🟧 | Benign raised | New findings in the bundled catalogue |
|---|---|---|---|
| 1.18 scan | 3 of 23 | 0 | — |
| This change | 22 of 23, and the 23rd (`encoded-blob`) at 🟨 by design | 0 | 1, at ⚪: an eval fixture that holds a zero-width space on purpose |

## Not done

- **Semantic review:** RFC-0022's trade stands. A paraphrase evades a pattern, which is what
  `skill-review`'s reading step is for.
- **Fetching and decoding** what a URL or a base64 string contains: the scan stays offline.
  `skill-review` tells the reviewer to decode it.
