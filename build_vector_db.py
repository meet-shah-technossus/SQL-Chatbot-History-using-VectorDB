"""
Build Vector Database - Script to initialize and populate the vector store
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.knowledge_chunker import KnowledgeChunker
from src.vector_store import VectorStoreManager
from config import KNOWLEDGE_DIR, VECTOR_DB_DIR, EMBEDDING_MODEL, COLLECTION_NAME


def build_vector_db(reset: bool = False):
    """
    Build the vector database from static knowledge files
    
    Args:
        reset: If True, delete existing collection and rebuild from scratch
    """
    print("=" * 60)
    print("Building Vector Database for Intent Detection")
    print("=" * 60)
    
    # Initialize chunker
    print(f"\n1. Loading knowledge from: {KNOWLEDGE_DIR}")
    chunker = KnowledgeChunker(KNOWLEDGE_DIR)
    
    # Generate chunks
    print("\n2. Chunking knowledge files...")
    chunks = chunker.chunk_all()
    print(f"   Generated {len(chunks)} semantic chunks")
    
    # Show chunk breakdown
    chunk_types = {}
    for chunk in chunks:
        chunk_type = f"{chunk['source']}:{chunk['type']}"
        chunk_types[chunk_type] = chunk_types.get(chunk_type, 0) + 1
    
    print("\n   Chunk breakdown:")
    for chunk_type, count in sorted(chunk_types.items()):
        print(f"   - {chunk_type}: {count}")
    
    # Initialize vector store
    print(f"\n3. Initializing vector store at: {VECTOR_DB_DIR}")
    vector_store = VectorStoreManager(
        db_path=VECTOR_DB_DIR,
        embedding_model_name=EMBEDDING_MODEL,
        collection_name=COLLECTION_NAME
    )
    
    # Reset if requested
    if reset:
        print("\n4. Resetting existing collection...")
        vector_store.reset_collection()
    
    # Add chunks
    print(f"\n5. Adding chunks to vector store...")
    vector_store.add_chunks(chunks)
    
    # Show stats
    print("\n6. Vector store statistics:")
    stats = vector_store.get_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print("\n" + "=" * 60)
    print("✓ Vector database built successfully!")
    print("=" * 60)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Build vector database from knowledge files')
    parser.add_argument('--reset', action='store_true', help='Reset and rebuild the entire collection')
    args = parser.parse_args()
    
    build_vector_db(reset=args.reset)
