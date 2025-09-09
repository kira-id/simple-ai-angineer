# Makefile for podman-container-interactor

# Variables
PYTHON := python3
PIP := pip3

# Default target
.PHONY: help
help:
	@echo "Available targets:"
	@echo "  install      - Install the package in development mode"
	@echo "  install-dev  - Install development dependencies"
	@echo "  test         - Run tests"
	@echo "  demo         - Run the demo script"
	@echo "  examples     - Run examples"
	@echo "  clean        - Clean build artifacts"
	@echo "  format       - Format code with black"
	@echo "  lint         - Lint code with flake8"
	@echo "  all          - Install, format, lint, and test"

.PHONY: install
install:
	$(PIP) install -e .

.PHONY: install-dev
install-dev:
	$(PIP) install -e ".[dev]"

.PHONY: test
test:
	$(PYTHON) run_tests.py

.PHONY: demo
demo:
	$(PYTHON) demo.py

.PHONY: examples
examples:
	$(PYTHON) -m podman_container_interactor.examples

.PHONY: clean
clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete

.PHONY: format
format:
	black src/ tests/ *.py

.PHONY: lint
lint:
	flake8 src/ tests/ *.py

.PHONY: all
all: install format lint test