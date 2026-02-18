"""
Vector Store Manager - Handles ChromaDB operations for semantic search
"""
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from pathlib import Path
from typing import List, Dict, Any
from tqdm import tqdm


class VectorStoreManager:
    """Manages vector storage and semantic search using ChromaDB"""
    
    def __init__(self, db_path: Path, embedding_model_name: str, collection_name: str):
        """
        Initialize vector store manager
        
        Args:
            db_path: Path to ChromaDB storage directory
            embedding_model_name: Name of sentence-transformers model
            collection_name: Name of the ChromaDB collection
        """
        self.db_path = db_path
        self.collection_name = collection_name
        
        # Initialize embedding model
        print(f"Loading embedding model: {embedding_model_name}")
        self.embedding_model = SentenceTransformer(embedding_model_name)
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=str(db_path),
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "Intent detection knowledge base"}
        )
    
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a list of texts"""
        embeddings = self.embedding_model.encode(
            texts,
            show_progress_bar=True,
            convert_to_numpy=True
        )
        return embeddings.tolist()
    
    def add_chunks(self, chunks: List[Dict[str, str]]):
        """
        Add semantic chunks to vector store
        
        Args:
            chunks: List of chunk dictionaries with 'text' and metadata
        """
        if not chunks:
            print("No chunks to add")
            return
        
        print(f"Adding {len(chunks)} chunks to vector store...")
        
        # Extract texts and prepare metadata
        texts = [chunk['text'] for chunk in chunks]
        metadatas = [
            {k: v for k, v in chunk.items() if k != 'text'}
            for chunk in chunks
        ]
        ids = [f"chunk_{i}" for i in range(len(chunks))]
        
        # Generate embeddings
        print("Generating embeddings...")
        embeddings = self.embed_texts(texts)
        
        # Add to ChromaDB
        print("Storing in ChromaDB...")
        self.collection.add(
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )
        
        print(f"✓ Successfully added {len(chunks)} chunks to vector store")
    
    def search(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        """
        Semantic search for relevant knowledge chunks
        
        Args:
            query: User question
            top_k: Number of top results to return
            
        Returns:
            Dictionary with documents, metadatas, and distances
        """
        # Embed the query
        query_embedding = self.embed_texts([query])[0]
        
        # Search in ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=['documents', 'metadatas', 'distances']
        )
        
        return results
    
    def search_with_diversity(self, query: str, final_k: int = 10) -> Dict[str, Any]:
        """
        Semantic search with diversity re-ranking for SQL generation
        
        Strategy for SQL generation (schema-first):
        1. Retrieve top-20 semantically similar chunks
        2. Re-rank to ensure schema coverage:
           - Minimum 3 table/column chunks (for SQL structure)
           - Minimum 2 join chunks (for relationships)
           - Minimum 2 entity definitions (for domain mapping)
           - Maximum 2 few-shot examples (for format only)
        3. Return top-10 diverse chunks
        
        Args:
            query: User question
            final_k: Final number of diverse results (default: 10)
            
        Returns:
            Dictionary with re-ranked documents, metadatas, and distances
        """
        # Step 1: Retrieve top-20 candidates
        initial_k = 20
        query_embedding = self.embed_texts([query])[0]
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(initial_k, self.collection.count()),
            include=['documents', 'metadatas', 'distances']
        )
        
        # Step 2: Categorize chunks by type
        categories = {
            'table_schema': [],      # table_overview, column_details
            'joins': [],             # join_definition, join_graph
            'entities': [],          # entity_definition
            'examples': [],          # few_shot_examples
            'app_context': [],       # application_context
            'other': []
        }
        
        for i, meta in enumerate(results['metadatas'][0]):
            chunk_type = meta.get('type', '')
            source = meta.get('source', '')
            
            item = {
                'index': i,
                'document': results['documents'][0][i],
                'metadata': meta,
                'distance': results['distances'][0][i]
            }
            
            # Categorize based on type
            if 'table' in chunk_type or 'column' in chunk_type:
                categories['table_schema'].append(item)
            elif 'join' in chunk_type or 'join' in source:
                categories['joins'].append(item)
            elif 'entity' in chunk_type:
                categories['entities'].append(item)
            elif 'example' in source or 'few_shot' in source:
                categories['examples'].append(item)
            elif 'application' in source:
                categories['app_context'].append(item)
            else:
                categories['other'].append(item)
        
        # Step 3: Select diverse chunks with schema-first priority
        selected = []
        
        # Priority 1: Table/Column chunks (minimum 3 for SQL generation)
        selected.extend(categories['table_schema'][:3])
        
        # Priority 2: Join chunks (minimum 2 for relationships)
        selected.extend(categories['joins'][:2])
        
        # Priority 3: Entity definitions (minimum 2 for domain mapping)
        selected.extend(categories['entities'][:2])
        
        # Priority 4: Application context (1 chunk for rules)
        selected.extend(categories['app_context'][:1])
        
        # Priority 5: Few-shot examples (maximum 2 for format only)
        selected.extend(categories['examples'][:2])
        
        # Step 4: Fill remaining slots with best remaining chunks
        remaining_slots = final_k - len(selected)
        if remaining_slots > 0:
            # Get all chunks not yet selected
            selected_indices = {item['index'] for item in selected}
            remaining = []
            
            for category in categories.values():
                for item in category:
                    if item['index'] not in selected_indices:
                        remaining.append(item)
            
            # Sort by distance (best semantic match) and add top remaining
            remaining.sort(key=lambda x: x['distance'])
            selected.extend(remaining[:remaining_slots])
        
        # Step 5: DO NOT re-sort - maintain schema-first priority order
        # Only trim to final_k if we over-selected
        selected = selected[:final_k]
        
        # Step 6: Reconstruct results in ChromaDB format
        reranked_results = {
            'documents': [[item['document'] for item in selected]],
            'metadatas': [[item['metadata'] for item in selected]],
            'distances': [[item['distance'] for item in selected]]
        }
        
        return reranked_results
    
    def reset_collection(self):
        """Delete and recreate the collection (useful for rebuilding)"""
        try:
            self.client.delete_collection(name=self.collection_name)
            print(f"Deleted collection: {self.collection_name}")
        except Exception as e:
            print(f"Collection does not exist or error deleting: {e}")
        
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"description": "Intent detection knowledge base"}
        )
        print(f"Created new collection: {self.collection_name}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get collection statistics"""
        count = self.collection.count()
        return {
            'collection_name': self.collection_name,
            'total_chunks': count,
            'embedding_model': self.embedding_model
        }
