PYTHON := $(shell [ -d venv ] && echo "./venv/bin/python" || echo "python")

.PHONY: setup lint format check test full-check

setup:
	@echo "Installing requirements..."
	$(PYTHON) -m pip install -r requirements.txt

lint:
	@echo "Running linter..."
	ruff check .

format:
	@echo "Running formatter..."
	ruff check --fix .
	ruff format .

check:
	@echo "Running Django system checks..."
	$(PYTHON) manage.py check

test:
	@echo "Running backend unit tests..."
	$(PYTHON) manage.py test

# Run all checks locally before pushing
full-check: lint format check test
