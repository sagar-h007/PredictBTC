.PHONY: install start test clean

# Variables
PYTHON = python3
VENV = venv
BIN = $(VENV)/bin

# Default target
all: install start

# Install dependencies
install:
	pip install -r requirements.txt

# Start the Streamlit application
start:
	PYTHONPATH=src streamlit run src/main.py

# Run tests
test:
	PYTHONPATH=src pytest tests/

# Clean temporary files
clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .pytest_cache
