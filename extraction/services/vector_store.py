"""
ChromaDB service for semantic search and vector storage.
"""
import chromadb
from chromadb.config import Settings
from pathlib import Path
from typing import List, Dict, Any, Optional
from sentence_transformers import SentenceTransformer
from loguru import logger

# Try to import Django settings, but don't fail if not available
try:
    from django.conf import settings as django_settings
    DJANGO_AVAILABLE = True
except ImportError:
    DJANGO_AVAILABLE = False
    django_settings = None


class VectorStore:
    """ChromaDB vector store for semantic search."""
    
    def __init__(self, collection_name: str = "document_chunks", persist_directory: Optional[str] = None):
        self.collection_name = collection_name
        if persist_directory is None:
            if DJANGO_AVAILABLE and hasattr(django_settings, 'CHROMADB_PATH'):
                self.persist_directory = django_settings.CHROMADB_PATH
            else:
                self.persist_directory = "./chroma_db"
        else:
            self.persist_directory = persist_directory
        
        # Initialize ChromaDB client
        Path(self.persist_directory).mkdir(parents=True, exist_ok=True)
        
        self.client = chromadb.PersistentClient(
            path=self.persist_directory,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Initialize embedding model
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        
        logger.info(f"Initialized ChromaDB collection: {self.collection_name}")
    
    def chunk_text(self, text: str, chunk_size: int = 500, chunk_overlap: int = 50) -> List[str]:
        """Split text into overlapping chunks for better semantic search."""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), chunk_size - chunk_overlap):
            chunk = ' '.join(words[i:i + chunk_size])
            if chunk.strip():
                chunks.append(chunk)
        
        return chunks
    
    def add_documents(self, documents: List[Dict[str, Any]], document_name: str):
        """Add documents to the vector store with metadata."""
        all_chunks = []
        all_metadatas = []
        all_ids = []
        
        for doc_idx, doc in enumerate(documents):
            text = doc.get('text', '')
            if not text:
                continue
            
            chunks = self.chunk_text(text)
            
            for chunk_idx, chunk in enumerate(chunks):
                chunk_id = f"{document_name}_{doc_idx}_{chunk_idx}"
                all_chunks.append(chunk)
                all_metadatas.append({
                    'document_name': document_name,
                    'document_type': doc.get('document_type', 'unknown'),
                    'chunk_index': chunk_idx,
                    'page_number': doc.get('page_number', 0),
                    'source': doc.get('source', '')
                })
                all_ids.append(chunk_id)
        
        if not all_chunks:
            logger.warning(f"No chunks to add for document: {document_name}")
            return
        
        # Generate embeddings
        embeddings = self.embedding_model.encode(all_chunks).tolist()
        
        # Add to collection
        self.collection.add(
            embeddings=embeddings,
            documents=all_chunks,
            metadatas=all_metadatas,
            ids=all_ids
        )
        
        logger.info(f"Added {len(all_chunks)} chunks from {document_name} to vector store")
    
    def search(self, query: str, n_results: int = 5, filter_metadata: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """Search for similar documents using semantic search."""
        # Generate query embedding
        query_embedding = self.embedding_model.encode([query]).tolist()[0]
        
        # Build where clause if filter provided
        where = filter_metadata if filter_metadata else None
        
        # Search
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where
        )
        
        # Format results
        formatted_results = []
        if results['documents'] and len(results['documents']) > 0:
            for i in range(len(results['documents'][0])):
                formatted_results.append({
                    'document': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'distance': results['distances'][0][i] if 'distances' in results else None,
                    'id': results['ids'][0][i]
                })
        
        return formatted_results
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the collection."""
        count = self.collection.count()
        return {
            'collection_name': self.collection_name,
            'document_count': count
        }
