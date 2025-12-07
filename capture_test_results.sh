#!/bin/bash

# Script to capture test results for submission
# This will run tests and save results to files

echo "=========================================="
echo "Capturing Test Results for Submission"
echo "=========================================="
echo ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

# Run tests with verbose output
echo "Running tests..."
pytest -v > test_output.txt 2>&1
TEST_EXIT_CODE=$?

echo ""
echo "Test execution complete. Exit code: $TEST_EXIT_CODE"
echo "Results saved to: test_output.txt"
echo ""

# Run tests with coverage
echo "Running tests with coverage..."
pytest --cov=extraction --cov-report=html --cov-report=term > coverage_output.txt 2>&1

echo "Coverage report saved to: coverage_output.txt"
echo "HTML coverage report: htmlcov/index.html"
echo ""

# Count test results
PASSED=$(grep -c "PASSED" test_output.txt || echo "0")
FAILED=$(grep -c "FAILED" test_output.txt || echo "0")
SKIPPED=$(grep -c "SKIPPED" test_output.txt || echo "0")

echo "=========================================="
echo "Test Summary:"
echo "  Passed:  $PASSED"
echo "  Failed:  $FAILED"
echo "  Skipped: $SKIPPED"
echo "=========================================="
echo ""

# Check if database is accessible
echo "Checking database connection..."
python3 -c "
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project_contextualizer.settings')
django.setup()
from django.db import connection
try:
    with connection.cursor() as cursor:
        cursor.execute('SELECT 1')
    print('✅ Database connection successful')
except Exception as e:
    print(f'❌ Database connection failed: {e}')
" 2>&1

echo ""
echo "=========================================="
echo "Next Steps:"
echo "1. Review test_output.txt for detailed results"
echo "2. Review coverage_output.txt for coverage info"
echo "3. Update TEST_RESULTS.md with actual results"
echo "4. Run SQL queries and update SQL_QUERY_RESULTS.md"
echo "5. Test semantic search and update SEMANTIC_SEARCH_RESULTS.md"
echo "=========================================="
