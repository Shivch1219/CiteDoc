.DEFAULT_GOAL := help
PYTHON ?= python

.PHONY: help install lint format test check

help: ## Show available commands
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-10s %s\n", $$1, $$2}'

install: ## Install the package (editable) with dev tools
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -e ".[dev]"

lint: ## Check lint and formatting
	$(PYTHON) -m ruff check .
	$(PYTHON) -m ruff format --check .

format: ## Auto-fix lint issues and format code
	$(PYTHON) -m ruff check --fix .
	$(PYTHON) -m ruff format .

test: ## Run unit tests
	$(PYTHON) -m pytest

check: lint test ## Lint and test (run before committing)
