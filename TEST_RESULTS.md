# Test Results Documentation

This document contains the test results for the Project Contextualizer Pipeline.

## Test Execution

### Running Tests

```bash
# Activate virtual environment
source venv/bin/activate

# Run all tests
pytest -v

# Run with coverage
pytest --cov=extraction --cov-report=html --cov-report=term
```

## Test Results Summary

### Test Suite Overview

The test suite includes:
- PDF extraction tests (URA Circular, Project Schedule, Construction Costing)
- Database model tests
- Vector store (ChromaDB) tests
- Prefect flow tests
- API endpoint tests

### Test Execution Results

**Date:** [Fill in when you run tests]

**Total Tests:** [Fill in]
**Passed:** [Fill in]
**Failed:** [Fill in]
**Skipped:** [Fill in]

### Detailed Test Results

#### 1. PDF Extraction Tests

**Test: `test_ura_circular_extraction`**
- Status: ✅ PASSED / ❌ FAILED
- Description: Tests extraction of text and regulatory rules from URA Circular PDF
- Notes: [Add any relevant notes]

**Test: `test_project_schedule_extraction`**
- Status: ✅ PASSED / ❌ FAILED
- Description: Tests extraction of tasks from Project Schedule PDF
- Notes: [Add any relevant notes]

**Test: `test_construction_costing_extraction`**
- Status: ✅ PASSED / ❌ FAILED
- Description: Tests extraction of cost items from Construction Costing PDF
- Notes: [Add any relevant notes]

**Test: `test_image_extraction`**
- Status: ✅ PASSED / ❌ FAILED
- Description: Tests image extraction from URA Circular PDF
- Notes: [Add any relevant notes]

#### 2. Database Model Tests

**Test: `test_create_project_task`**
- Status: ✅ PASSED / ❌ FAILED
- Description: Tests creating a project task in PostgreSQL
- Notes: [Add any relevant notes]

**Test: `test_create_regulatory_rule`**
- Status: ✅ PASSED / ❌ FAILED
- Description: Tests creating a regulatory rule in PostgreSQL
- Notes: [Add any relevant notes]

**Test: `test_create_cost_item`**
- Status: ✅ PASSED / ❌ FAILED
- Description: Tests creating a cost item in PostgreSQL
- Notes: [Add any relevant notes]

**Test: `test_create_extracted_image`**
- Status: ✅ PASSED / ❌ FAILED
- Description: Tests creating an extracted image record in PostgreSQL
- Notes: [Add any relevant notes]

#### 3. Vector Store Tests

**Test: `test_vector_store_initialization`**
- Status: ✅ PASSED / ❌ FAILED
- Description: Tests ChromaDB initialization
- Notes: [Add any relevant notes]

**Test: `test_add_and_search_documents`**
- Status: ✅ PASSED / ❌ FAILED
- Description: Tests adding documents to ChromaDB and performing semantic search
- Notes: [Add any relevant notes]

#### 4. Prefect Flow Tests

**Test: `test_extraction_flow_ura_only`**
- Status: ✅ PASSED / ❌ FAILED
- Description: Tests Prefect flow with URA Circular only
- Notes: [Add any relevant notes]

**Test: `test_extraction_flow_with_schedule`**
- Status: ✅ PASSED / ❌ FAILED
- Description: Tests Prefect flow with multiple documents
- Notes: [Add any relevant notes]

#### 5. API Endpoint Tests

**Test: `test_get_tasks_endpoint`**
- Status: ✅ PASSED / ❌ FAILED
- Description: Tests GET /api/extraction/tasks endpoint
- Notes: [Add any relevant notes]

**Test: `test_get_rules_endpoint`**
- Status: ✅ PASSED / ❌ FAILED
- Description: Tests GET /api/extraction/rules endpoint
- Notes: [Add any relevant notes]

**Test: `test_get_cost_items_endpoint`**
- Status: ✅ PASSED / ❌ FAILED
- Description: Tests GET /api/extraction/cost-items endpoint
- Notes: [Add any relevant notes]

**Test: `test_semantic_search_endpoint`**
- Status: ✅ PASSED / ❌ FAILED
- Description: Tests POST /api/extraction/search endpoint
- Notes: [Add any relevant notes]

## Code Coverage

**Overall Coverage:** [Fill in percentage]

**Coverage by Module:**
- `extraction/services/pdf_extractor.py`: [Fill in]%
- `extraction/services/vector_store.py`: [Fill in]%
- `extraction/services/dlt_pipeline.py`: [Fill in]%
- `extraction/flows/extraction_flow.py`: [Fill in]%
- `extraction/models.py`: [Fill in]%
- `extraction/api.py`: [Fill in]%

## Test Output

### Full Test Output

```bash
# Run this command and paste the output here:
pytest -v > test_output.txt 2>&1
cat test_output.txt
```

[Paste test output here]

### Coverage Report

```bash
# Run this command and paste the output here:
pytest --cov=extraction --cov-report=term
```

[Paste coverage report here]

## Notes

- All tests use pytest-django for Django ORM access
- Tests are designed to be idempotent (can run multiple times)
- Some tests may be skipped if sample PDF files are not available
- Database tests use Django's test database (isolated from production)

## Running Tests Locally

To reproduce these results:

1. Set up the environment (see README.md)
2. Ensure PostgreSQL is running
3. Run migrations: `python manage.py migrate`
4. Activate virtual environment: `source venv/bin/activate`
5. Run tests: `pytest -v`
