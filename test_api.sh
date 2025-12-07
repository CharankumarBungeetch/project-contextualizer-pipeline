#!/bin/bash
# Quick test script for Extraction API

echo "=========================================="
echo "Testing Extraction API"
echo "=========================================="

echo ""
echo "1. Testing health endpoint (GET /api/extraction/tasks)..."
curl -s http://localhost:8000/api/extraction/tasks | python3 -m json.tool 2>/dev/null || curl -s http://localhost:8000/api/extraction/tasks
echo ""

echo "2. Triggering extraction (this will take 30-60 seconds)..."
echo "   Please wait..."
RESPONSE=$(curl -s -X POST http://localhost:8000/api/extraction/extract \
  -H "Content-Type: application/json" \
  -d '{
    "ura_circular_path": "Sample files for extraction/URA-Circular on GFA area definition.pdf",
    "project_schedule_path": "Sample files for extraction/Project schedule document.pdf",
    "construction_costing_path": "Sample files for extraction/Construction planning and costing.pdf",
    "output_dir": "extracted_data"
  }')

echo "$RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$RESPONSE"
echo ""

echo "3. Checking extracted tasks..."
curl -s http://localhost:8000/api/extraction/tasks | python3 -m json.tool 2>/dev/null | head -30 || curl -s http://localhost:8000/api/extraction/tasks | head -30
echo ""

echo "=========================================="
echo "Test completed!"
echo "=========================================="
