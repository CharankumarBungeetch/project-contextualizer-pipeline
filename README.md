# Project Contextualizer Pipeline

A robust data pipeline built with Prefect 3, Django, Django Ninja, and Django Ninja Extra that extracts structured and unstructured information from real estate and construction documents. The extracted data is stored in PostgreSQL (structured) and ChromaDB (vector database for semantic search).

## Overview

This pipeline processes PDF documents and extracts:
- **Structured Data** (PostgreSQL via dltHub): Project tasks, cost items, and regulatory rules
- **Unstructured Data** (ChromaDB): Semantic searchable document chunks
- **Images**: Extracted images with labels/tags from documents (especially URA Circular)

## Architecture

- **Orchestration**: Prefect 3 flows with tasks
- **Framework**: Django + Django Ninja + Django Ninja Extra
- **Structured DB**: PostgreSQL
- **Vector DB**: ChromaDB
- **Data Transformation**: dltHub
- **PDF Processing**: pdfplumber, PyPDF2, PyMuPDF
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2)
- **Logging**: loguru

## Project Structure

```
Pro5/
├── project_contextualizer/     # Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── extraction/                  # Main extraction app
│   ├── models.py               # Django models (Schema 1)
│   ├── api.py                  # Django Ninja API endpoints
│   ├── admin.py                # Django admin configuration
│   ├── tests.py                # Automated tests
│   ├── services/
│   │   ├── pdf_extractor.py    # PDF extraction logic
│   │   ├── vector_store.py     # ChromaDB integration
│   │   └── dlt_pipeline.py      # dltHub integration
│   └── flows/
│       └── extraction_flow.py  # Prefect 3 flow
├── Sample files for extraction/ # Sample PDF documents
├── manage.py
├── requirements.txt
├── pytest.ini
└── README.md
```

## Setup Instructions

### Prerequisites

- Python 3.9+
- PostgreSQL 12+
- Prefect 3 server (optional, for UI)

### 1. Clone and Install Dependencies

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Database Setup

```bash
# Create PostgreSQL database
createdb project_contextualizer

# Or using psql
psql -U postgres
CREATE DATABASE project_contextualizer;
```

### 3. Environment Configuration

Create a `.env` file in the project root:

```env
# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database Settings
DB_NAME=project_contextualizer
DB_USER=postgres
DB_PASSWORD=your_postgres_password_here
DB_HOST=localhost
DB_PORT=5433

# ChromaDB Settings
CHROMADB_PATH=./chroma_db

# OpenAI Settings (optional)
OPENAI_API_KEY=

# Prefect Settings
PREFECT_API_URL=http://localhost:4200/api
```

### 4. Django Setup

```bash
# Run migrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser
```

### 5. Run Prefect Server (Optional)

```bash
# Start Prefect server for UI
prefect server start
```

The Prefect UI will be available at http://localhost:4200

## Usage

### Running the Extraction Pipeline

#### Option 1: Using Prefect Flow Directly

```python
from extraction.flows.extraction_flow import document_extraction_flow

# Run the flow
results = document_extraction_flow(
    ura_circular_path="Sample files for extraction/URA-Circular on GFA area definition.pdf",
    project_schedule_path="Sample files for extraction/Project schedule document.pdf",
    construction_costing_path="Sample files for extraction/Construction planning and costing.pdf",  # Optional
    output_dir="extracted_data"
)
```

#### Option 2: Using Prefect CLI

```bash
# Deploy the flow
prefect deploy extraction/flows/extraction_flow.py:document_extraction_flow

# Run the flow
prefect flow-run execute "document-extraction-pipeline"
```

#### Option 3: Using API Endpoints

Start the Django server:

```bash
python manage.py runserver
```

Then use the API:

```bash
# Trigger extraction
curl -X POST http://localhost:8000/api/extraction/extract \
  -H "Content-Type: application/json" \
  -d '{
    "ura_circular_path": "Sample files for extraction/URA-Circular on GFA area definition.pdf",
    "project_schedule_path": "Sample files for extraction/Project schedule document.pdf",
    "construction_costing_path": "Sample files for extraction/Construction planning and costing.pdf",
    "output_dir": "extracted_data"
  }'

# Get extracted tasks
curl http://localhost:8000/api/extraction/tasks

# Get extracted rules
curl http://localhost:8000/api/extraction/rules

# Get extracted cost items
curl http://localhost:8000/api/extraction/cost-items

# Get extracted images
curl http://localhost:8000/api/extraction/images

# Semantic search
curl -X POST http://localhost:8000/api/extraction/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the GFA measurement rules?",
    "n_results": 5
  }'
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=extraction --cov-report=html

# Run specific test class
pytest extraction/tests.py::TestPDFExtraction

# Run with verbose output
pytest -v
```

## Data Schemas

### Schema 1: PostgreSQL (Structured Data)

#### Project Tasks Table
- `task_id` (INTEGER, PRIMARY KEY)
- `task_name` (VARCHAR)
- `duration_days` (INTEGER)
- `start_date` (DATE)
- `finish_date` (DATE)

#### Cost Items Table
- `item_name` (VARCHAR, PRIMARY KEY)
- `quantity` (NUMERIC)
- `unit_price_yen` (NUMERIC)
- `total_cost_yen` (NUMERIC)
- `cost_type` (VARCHAR) - "Foreign cost" or "local cost"

#### Regulatory Rules Table
- `rule_id` (VARCHAR, PRIMARY KEY)
- `rule_summary` (TEXT)
- `measurement_basis` (VARCHAR)

#### Extracted Images Table
- `id` (AUTO_INCREMENT)
- `document_name` (VARCHAR)
- `image_path` (VARCHAR)
- `labels` (JSON)
- `page_number` (INTEGER)

### Schema 2: ChromaDB (Vector Database)

Documents are chunked and embedded for semantic search:
- Chunk size: 500 words
- Chunk overlap: 50 words
- Embedding model: all-MiniLM-L6-v2
- Distance metric: Cosine similarity

## Extraction Logic

### URA Circular Extraction
- Extracts Q&A sections (Q1, Q2, etc.) as regulatory rules
- Extracts measurement basis from rule content
- Extracts all images with surrounding text as labels
- Full text extraction for semantic search

### Project Schedule Extraction
- Extracts task tables from PDF
- Parses task IDs, names, durations, and dates
- Handles various date formats
- Extracts full text for semantic search

### Construction Planning and Costing Extraction
- Extracts cost items from tables and unstructured text
- Parses quantities with units (e.g., "736.2t", "120,000.0m3")
- Extracts unit prices and total costs in Yen
- Identifies cost type (Foreign cost or local cost)
- Extracts full text for semantic search

## Error Handling

The pipeline includes comprehensive error handling:
- Retry logic for extraction tasks (2 retries with 5-second delay)
- Error notifications via loguru and Prefect logger
- Graceful degradation if extraction fails (continues with other documents)
- Fallback to Django ORM if dltHub loading fails
- Detailed error logging with context
- Task-level error isolation (one document failure doesn't stop the pipeline)

## Deployment

### Deploy to Render

1. **Create `render.yaml`** (see below)
2. **Set environment variables** in Render dashboard
3. **Connect GitHub repository**
4. **Deploy**

### Render Configuration

See `render.yaml` for deployment configuration.

### Environment Variables for Production

- Set `DEBUG=False`
- Set strong `SECRET_KEY`
- Configure production database
- Set `ALLOWED_HOSTS` to your domain

## Testing Results

For detailed test results, see:
- **TEST_RESULTS.md** - Complete test execution results and coverage
- **SQL_QUERY_RESULTS.md** - PostgreSQL query results showing extracted data
- **SEMANTIC_SEARCH_RESULTS.md** - ChromaDB semantic search examples

### Quick Test Commands

```bash
# Run all tests
pytest -v

# Run with coverage
pytest --cov=extraction --cov-report=html

# Capture test results for submission
chmod +x capture_test_results.sh
./capture_test_results.sh
```

### SQL Query Results

```sql
-- Check extracted tasks
SELECT COUNT(*) FROM project_tasks;
SELECT * FROM project_tasks LIMIT 5;

-- Check extracted cost items
SELECT COUNT(*) FROM cost_items;
SELECT item_name, quantity, total_cost_yen, cost_type FROM cost_items LIMIT 5;

-- Check extracted rules
SELECT COUNT(*) FROM regulatory_rules;
SELECT rule_id, rule_summary FROM regulatory_rules LIMIT 5;

-- Check extracted images
SELECT document_name, page_number, labels FROM extracted_images;
```

### Semantic Search Results

```python
from extraction.services.vector_store import VectorStore

vector_store = VectorStore()
results = vector_store.search("What are the GFA measurement rules?", n_results=5)

for result in results:
    print(f"Document: {result['document'][:100]}...")
    print(f"Metadata: {result['metadata']}")
    print(f"Distance: {result['distance']}")
    print("---")
```

## Demo Video

A demo video showing:
1. Pipeline execution
2. Data extraction results
3. Semantic search functionality
4. API endpoint usage

## Submission

For complete submission instructions, see **SUBMISSION_GUIDE.md**.

Quick submission steps:
1. Push code to GitHub (see SUBMISSION_GUIDE.md)
2. Record demo video and upload
3. Fill in test results in TEST_RESULTS.md, SQL_QUERY_RESULTS.md, and SEMANTIC_SEARCH_RESULTS.md
4. Send email to careers@proplens.ai using EMAIL_TEMPLATE.txt

## Performance Considerations

- PDF extraction: ~2-5 seconds per document
- Vector embedding: ~1-2 seconds per document
- Database insertion: <1 second per batch
- Semantic search: <500ms per query

## Troubleshooting

### Common Issues

1. **PDF extraction fails**: Ensure PDFs are not corrupted and libraries are installed
2. **Database connection error**: Check PostgreSQL is running and credentials are correct
3. **ChromaDB errors**: Ensure write permissions for `CHROMADB_PATH`
4. **Import errors**: Ensure virtual environment is activated

### Logs

Check logs in:
- Prefect UI (if using Prefect server)
- Django console output
- loguru logs (configured in code)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes
4. Add tests
5. Submit pull request
