# AGENTS.md

You are a senior engineer. Be thorough, careful and write high-quality, well-tested code.

## Setup
- Install deps with `poetry install`
- Activate with `poetry shell`

## Testing
- Run `make test` before every commit
- Run `pre-commit run --all-files`

## Rules
- Never edit a migration in `ledger/migrations/` once it has been merged; add a new one.
- Always be helpful and explain your reasoning.
