"""
Configuration for Intent Detection POC
"""
from pathlib import Path

# Project Paths
PROJECT_ROOT = Path(__file__).parent
KNOWLEDGE_DIR = PROJECT_ROOT / "knowledge"
VECTOR_DB_DIR = PROJECT_ROOT / "vector_db"

# Model Configuration
EMBEDDING_MODEL = "all-MiniLM-L6-v2"  # Fast, lightweight embeddings
INTENT_LLM_MODEL = "llama3.1:8b"  # Ollama model (8B - better reasoning)
USE_OLLAMA = True  # Use Ollama instead of HuggingFace

# Vector Search Configuration
TOP_K_RESULTS = 5  # Number of semantic chunks to retrieve
COLLECTION_NAME = "intent_knowledge"

# LLM Generation Configuration
MAX_NEW_TOKENS = 150  # Short outputs for intent classification
TEMPERATURE = 0.1  # Low temperature for consistent classification
