# Testing Steps for Extraction API

## Step 1: Activate Virtual Environment and Start Django Server

```bash
cd /Users/chirukhush/Desktop/Pro5
source venv/bin/activate
python manage.py runserver
```

**Expected output:**
- Server should start on `http://127.0.0.1:8000/`
- You should see "Starting development server at http://127.0.0.1:8000/"
- **Keep this terminal window open** - the server must keep running

---

## Step 2: Open a NEW Terminal Window

Open a **second terminal window** (keep the Django server running in the first one)

---

## Step 3: Test the API Endpoints

### 3.1: Test Basic API Health (Get Tasks)
```bash
curl http://localhost:8000/api/extraction/tasks
```

**Expected:** Should return `[]` (empty array) or a list of tasks if data exists

---

### 3.2: Trigger Document Extraction
```bash
curl -X POST http://localhost:8000/api/extraction/extract \
  -H "Content-Type: application/json" \
  -d '{
    "ura_circular_path": "Sample files for extraction/URA-Circular on GFA area definition.pdf",
    "project_schedule_path": "Sample files for extraction/Project schedule document.pdf",
    "construction_costing_path": "Sample files for extraction/Construction planning and costing.pdf",
    "output_dir": "extracted_data"
  }'
```

**Expected:** 
- This will take 30-60 seconds to complete
- You should see a JSON response with `"success": true` or `"success": false` with details
- The extraction processes all three PDF files

---

### 3.3: Check Extracted Data

After extraction completes, check the results:

**Get extracted tasks:**
```bash
curl http://localhost:8000/api/extraction/tasks
```

**Get extracted regulatory rules:**
```bash
curl http://localhost:8000/api/extraction/rules
```

**Get extracted cost items:**
```bash
curl http://localhost:8000/api/extraction/cost-items
```

**Get extracted images:**
```bash
curl http://localhost:8000/api/extraction/images
```

---

## Step 4: Test Semantic Search (Optional)

```bash
curl -X POST http://localhost:8000/api/extraction/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the GFA measurement rules?",
    "n_results": 5
  }'
```

---

## Troubleshooting

### If server won't start:
1. Check if port 8000 is already in use: `lsof -i:8000`
2. Kill any existing process: `pkill -f "manage.py runserver"`
3. Check database connection: Ensure PostgreSQL is running on port 5433

### If extraction fails:
1. Check that PDF files exist in `Sample files for extraction/` directory
2. Check server logs in the first terminal window for error messages
3. Verify database is accessible: `psql -U postgres -h localhost -p 5433 -d project_contextualizer`

### If you see "Failed to reach API at http://localhost:4200/api/":
- This is normal - Prefect is configured to use ephemeral mode (no separate server needed)
- The extraction should still work

---

## Quick Test Script

Save this as `test_api.sh` and run it:

```bash
#!/bin/bash
echo "Testing Extraction API..."

echo "1. Testing health endpoint..."
curl -s http://localhost:8000/api/extraction/tasks | head -3

echo -e "\n2. Triggering extraction (this will take 30-60 seconds)..."
curl -X POST http://localhost:8000/api/extraction/extract \
  -H "Content-Type: application/json" \
  -d '{
    "ura_circular_path": "Sample files for extraction/URA-Circular on GFA area definition.pdf",
    "project_schedule_path": "Sample files for extraction/Project schedule document.pdf",
    "construction_costing_path": "Sample files for extraction/Construction planning and costing.pdf",
    "output_dir": "extracted_data"
  }' | python3 -m json.tool

echo -e "\n3. Checking extracted tasks..."
curl -s http://localhost:8000/api/extraction/tasks | python3 -m json.tool | head -20
```

Make it executable: `chmod +x test_api.sh`
Run it: `./test_api.sh`
