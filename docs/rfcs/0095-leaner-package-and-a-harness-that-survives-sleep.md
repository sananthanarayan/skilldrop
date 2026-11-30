---
rfc: 0095
title: A package without eval fixtures, and a benchmark harness that survives a sleeping laptop
status: implemented
date: 2026-11-30
author: sananthanarayan
---

# RFC-0095: A package without eval fixtures, and a benchmark harness that survives a sleeping laptop

## Problem / use case

**The package.** `skilldrop-cli` shipped every skill's `evals/` folder: 2,289 files, of which
1,340 were eval fixtures and 240 were eval definitions. An install already leaves `evals/` out
of what it copies, so nothing a user runs reads them. Some fixtures are bait on purpose: a
script that reads credentials, a base64 line piped to a shell, for a reviewer skill to catch.
Shipping them makes the package larger and puts malicious-looking samples in front of every
registry scanner. Version 1.19.0, the first to carry the base64 sample, disappeared from npm an
hour after it was published; the cause was never confirmed.

**The harness.** Over 28–29 November the benchmark lost several hours on a laptop:

- calls in flight when the machine slept came back with dead connections and sat for over an
  hour inside a 15-minute limit, because the limit was counted on a clock that stops in sleep;
- a loop run whose row failed part-way crashed while writing its report, after every other
  call had been paid for;
- a background run was killed by its own wrapper while the machine was asleep.

## Proposal

- **`package.json` `files` excludes `packs/**/evals/files/**` and `packs/**/evals/evals.json`.**
  `eval_queries.json` stays, because `skilldrop search` reads it. The package goes from 2,289
  files to 829. `cli_smoke.js` checks the packed file list on every run.
- **The per-call limit is on the wall clock,** checked every 15 seconds, so a call that
  outlives a sleep is killed on wake.
- **On macOS a run holds the machine awake** for as long as it lives (`caffeinate -w`), unless
  `SKILLDROP_BENCH_NO_CAFFEINATE` is set.
- **A row that failed part-way is counted as an error,** not summarised.
- **`.github/workflows/bench.yml`** runs the benchmark on a GitHub runner, started by hand,
  under a dollar budget, and uploads the results. Claude Code installs from a hash-locked file
  in `.github/bench-tools/` with install scripts off. It needs an `ANTHROPIC_API_KEY`
  repository secret and skips with a notice without one.

## Not verified

The workflow's benchmark step has not run: the repository has no API key secret. The install
step, the skip path and the workflow lint are what CI has exercised. Claude Code's sandbox on a
Linux runner may need packages the image lacks; the first real run will show.

## Not done

Removing `evals/` from the repository layout or from other installers' view: agentbundle and
plain copies still see the folder, and `validate.py` keeps its rules for hidden and nested
files inside it.
