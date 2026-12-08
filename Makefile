.PHONY: sync lint format test check notebook

sync:
	uv sync

lint:
	uv run ruff check .

format:
	uv run ruff check --select I --fix .
	uv run ruff format .

test:
	uv run pytest

check:
	uv run ruff check .
	uv run ruff format --check .
	uv run pytest

notebook:
	uv run jupyter lab