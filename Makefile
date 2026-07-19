.PHONY: install test lint format check offline run

install:
	python3 -m pip install -e ".[dev]"

test:
	python3 -m pytest

lint:
	python3 -m ruff check .

format:
	python3 -m ruff format .

check: lint test

offline:
	python3 -m react_planning_agent.cli offline

run:
	python3 -m react_planning_agent.cli run "$(TASK)"
