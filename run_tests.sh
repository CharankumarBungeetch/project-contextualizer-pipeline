#!/bin/bash
# Script to run tests

echo "Running tests..."
pytest -v --tb=short

echo "Running tests with coverage..."
pytest --cov=extraction --cov-report=term-missing --cov-report=html

echo "Tests completed. Coverage report available in htmlcov/index.html"
