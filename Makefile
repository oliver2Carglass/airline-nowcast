.PHONY: install test lint format run

install:
	pip install -e ".[dev]"

test:
	pytest --cov=airline_nowcast

lint:
	ruff check .
	ruff format --check .

format:
	ruff check --fix .
	ruff format .

run:
	uvicorn airline_nowcast.api.main:app --reload

uptdep:
	python -m pip install --upgrade --upgrade-strategy eager -e ".[dev]"
	pytest