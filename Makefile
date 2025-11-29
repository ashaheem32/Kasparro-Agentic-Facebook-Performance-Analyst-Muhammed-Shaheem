.PHONY: setup install app run test lint clean help list-runs compare

# Variables
PYTHON := python3
PIP := pip3
SRC_DIR := src
TEST_DIR := tests
VENV := .venv

help:
	@echo "Kasparro Agentic FB Analyst - Makefile"
	@echo ""
	@echo "Available commands:"
	@echo "  make setup       - Create virtual environment and install dependencies"
	@echo "  make install     - Install dependencies only"
	@echo "  make app         - Run in interactive mode (recommended)"
	@echo "  make run         - Run the analysis with default query"
	@echo "  make list-runs   - List all past analysis runs"
	@echo "  make compare     - Compare recent runs"
	@echo "  make test        - Run all tests with pytest"
	@echo "  make lint        - Run code quality checks (black, flake8, mypy)"
	@echo "  make clean       - Remove generated files and caches"
	@echo "  make help        - Show this help message"

setup:
	@echo "Creating virtual environment..."
	$(PYTHON) -m venv $(VENV)
	@echo "Virtual environment created at $(VENV)/"
	@echo "Activate it with: source $(VENV)/bin/activate (Linux/Mac) or $(VENV)\\Scripts\\activate (Windows)"
	@echo "Installing dependencies..."
	$(VENV)/bin/pip install --upgrade pip
	$(VENV)/bin/pip install -r requirements.txt
	@echo "Setup complete!"

install:
	@echo "Installing dependencies..."
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt
	@echo "Dependencies installed!"

app:
	@echo "Starting interactive mode..."
	$(PYTHON) app.py

run:
	@echo "Running analysis with query: 'Analyze ROAS drop'"
	$(PYTHON) app.py "Analyze ROAS drop"

list-runs:
	@echo "Listing all past analysis runs..."
	$(PYTHON) app.py --list

compare:
	@echo "Comparing recent runs..."
	$(PYTHON) app.py --compare 5

test:
	@echo "Running tests..."
	$(PYTHON) -m pytest $(TEST_DIR)/ -v --cov=$(SRC_DIR) --cov-report=term-missing

lint:
	@echo "Running code quality checks..."
	@echo "\n=== Black (code formatting) ==="
	$(PYTHON) -m black --check $(SRC_DIR)/ $(TEST_DIR)/
	@echo "\n=== Flake8 (linting) ==="
	$(PYTHON) -m flake8 $(SRC_DIR)/ $(TEST_DIR)/ --max-line-length=120 --extend-ignore=E203,W503
	@echo "\n=== Mypy (type checking) ==="
	$(PYTHON) -m mypy $(SRC_DIR)/ --ignore-missing-imports

format:
	@echo "Formatting code with black..."
	$(PYTHON) -m black $(SRC_DIR)/ $(TEST_DIR)/
	@echo "Code formatted!"

clean:
	@echo "Cleaning up..."
	rm -rf __pycache__ .pytest_cache .mypy_cache .coverage
	rm -rf $(SRC_DIR)/__pycache__ $(SRC_DIR)/*/__pycache__
	rm -rf $(TEST_DIR)/__pycache__
	rm -rf reports/*.json reports/*.md
	rm -rf logs/*.log logs/*.json
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	@echo "Cleanup complete!"

# Custom query execution
run-query:
	@if [ -z "$(QUERY)" ]; then \
		echo "Usage: make run-query QUERY=\"Your analysis query\""; \
		exit 1; \
	fi
	$(PYTHON) $(SRC_DIR)/run.py "$(QUERY)"
