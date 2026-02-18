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
INTENT_LLM_MODEL = "meta-llama/Llama-3.2-3B-Instruct"  # 3B params instruction-tuned
QUANTIZATION_BITS = 4  # 4-bit quantization

# Vector Search Configuration
TOP_K_RESULTS = 5  # Number of semantic chunks to retrieve
COLLECTION_NAME = "intent_knowledge"

# LLM Generation Configuration
MAX_NEW_TOKENS = 150  # Short outputs for intent classification
TEMPERATURE = 0.1  # Low temperature for consistent classification
