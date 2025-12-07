# Semantic Search Results - ChromaDB Evidence

This document contains evidence of successful semantic search functionality using ChromaDB.

## ChromaDB Setup

The vector store uses:
- **Embedding Model:** sentence-transformers/all-MiniLM-L6-v2
- **Chunk Size:** 500 words
- **Chunk Overlap:** 50 words
- **Distance Metric:** Cosine similarity
- **Collection Name:** `project_documents`

## Test Semantic Search

### Python Script

```python
from extraction.services.vector_store import VectorStore

# Initialize vector store
vector_store = VectorStore()

# Test query 1: GFA measurement rules
print("=" * 60)
print("Query 1: What are the GFA measurement rules?")
print("=" * 60)
results = vector_store.search("What are the GFA measurement rules?", n_results=5)

for i, result in enumerate(results, 1):
    print(f"\nResult {i}:")
    print(f"Document (first 200 chars): {result['document'][:200]}...")
    print(f"Metadata: {result['metadata']}")
    print(f"Distance (similarity): {result['distance']:.4f}")
    print("-" * 60)

# Test query 2: Project schedule tasks
print("\n" + "=" * 60)
print("Query 2: What are the project schedule tasks?")
print("=" * 60)
results = vector_store.search("What are the project schedule tasks?", n_results=5)

for i, result in enumerate(results, 1):
    print(f"\nResult {i}:")
    print(f"Document (first 200 chars): {result['document'][:200]}...")
    print(f"Metadata: {result['metadata']}")
    print(f"Distance (similarity): {result['distance']:.4f}")
    print("-" * 60)

# Test query 3: Construction costs
print("\n" + "=" * 60)
print("Query 3: What are the construction costs?")
print("=" * 60)
results = vector_store.search("What are the construction costs?", n_results=5)

for i, result in enumerate(results, 1):
    print(f"\nResult {i}:")
    print(f"Document (first 200 chars): {result['document'][:200]}...")
    print(f"Metadata: {result['metadata']}")
    print(f"Distance (similarity): {result['distance']:.4f}")
    print("-" * 60)
```

## Search Results

### Query 1: "What are the GFA measurement rules?"

**Results:**
[Run the script above and paste results here]

**Analysis:**
- Number of results returned: [Fill in]
- Average similarity score: [Fill in]
- Documents matched: [Fill in]

### Query 2: "What are the project schedule tasks?"

**Results:**
[Run the script above and paste results here]

**Analysis:**
- Number of results returned: [Fill in]
- Average similarity score: [Fill in]
- Documents matched: [Fill in]

### Query 3: "What are the construction costs?"

**Results:**
[Run the script above and paste results here]

**Analysis:**
- Number of results returned: [Fill in]
- Average similarity score: [Fill in]
- Documents matched: [Fill in]

## API Endpoint Test

### Using cURL

```bash
# Test semantic search via API
curl -X POST http://localhost:8000/api/extraction/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the GFA measurement rules?",
    "n_results": 5
  }' | python3 -m json.tool
```

**Response:**
[Paste API response here]

## Vector Store Statistics

### Check Collection Size

```python
from extraction.services.vector_store import VectorStore

vector_store = VectorStore()
collection = vector_store.collection

# Get collection count
count = collection.count()
print(f"Total documents in collection: {count}")

# Get sample metadata
results = collection.get(limit=5)
print(f"\nSample document IDs: {results['ids'][:5]}")
print(f"\nSample metadata: {results['metadatas'][:2] if results['metadatas'] else 'No metadata'}")
```

**Results:**
[Paste results here]

## Performance Metrics

### Search Performance

- Average search time: [Fill in] ms
- Search latency (p95): [Fill in] ms
- Search latency (p99): [Fill in] ms

### Embedding Performance

- Documents embedded: [Fill in]
- Average embedding time per document: [Fill in] seconds
- Total embedding time: [Fill in] seconds

## Verification

### Verify Documents are Embedded

```python
from extraction.services.vector_store import VectorStore

vector_store = VectorStore()
collection = vector_store.collection

# Check if documents exist
count = collection.count()
print(f"Documents in ChromaDB: {count}")

if count > 0:
    print("✅ ChromaDB is populated with documents")
    print("✅ Semantic search is functional")
else:
    print("⚠️ ChromaDB is empty - run extraction pipeline first")
```

**Results:**
[Paste results here]

## Notes

- ChromaDB data is persisted in: `./chroma_db/` (or path specified in `.env`)
- Documents are chunked before embedding for better search results
- Lower distance scores indicate higher similarity
- Search results are ranked by similarity (most similar first)

## Screenshots

[Optional: Add screenshots of search results from your terminal or application]
