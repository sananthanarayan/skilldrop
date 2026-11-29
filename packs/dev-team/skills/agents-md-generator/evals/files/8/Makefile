.PHONY: check lint fmt migrate

check: lint
	uv run pytest -q

lint:
	uv run ruff check .
	uv run mypy ledger

fmt:
	uv run ruff format .

migrate:
	uv run alembic upgrade head
