# Setup and Usage Guide

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

**Note**: This will install:
- PyTorch (with CUDA support if available)
- Transformers & sentence-transformers
- ChromaDB for vector storage
- bitsandbytes for 4-bit quantization

### 2. Build Vector Database

Convert static knowledge JSON files into vector embeddings:

```bash
python build_vector_db.py
```

To rebuild from scratch:
```bash
python build_vector_db.py --reset
```

This will:
- Load all JSON files from `knowledge/` directory
- Convert them into semantic text chunks
- Generate embeddings using `all-MiniLM-L6-v2`
- Store in ChromaDB at `vector_db/`

### 3. Run Intent Validation

**Test Mode** (run predefined test questions):
```bash
python main.py --mode test
```

**Interactive Mode** (enter your own questions):
```bash
python main.py --mode interactive
```

## 📁 Project Structure

```
SQL_ChatBot_History_Using_Vector_DB/
├── knowledge/                      # Static knowledge JSON files
│   ├── application_context.json   # System domain & entities
│   ├── table_catalog.json         # Table & column semantics
│   ├── join_graph.json            # Relationships & constraints
│   └── intent_rules.json          # Valid/invalid patterns
│
├── src/                           # Source code
│   ├── knowledge_chunker.py      # JSON → text chunks
│   ├── vector_store.py           # ChromaDB wrapper
│   ├── intent_llm.py             # Mistral-7B-Instruct
│   └── intent_validator.py       # Main orchestrator
│
├── vector_db/                    # ChromaDB storage (auto-created)
├── build_vector_db.py           # Build vector database script
├── main.py                      # Main entry point
├── config.py                    # Configuration
└── requirements.txt             # Dependencies
```

## 🔧 Configuration

Edit [config.py](config.py) to customize:

```python
EMBEDDING_MODEL = "all-MiniLM-L6-v2"  # Embedding model
INTENT_LLM_MODEL = "mistralai/Mistral-7B-Instruct-v0.2"  # Mistral 7B
QUANTIZATION_BITS = 4  # 4-bit quantization
TOP_K_RESULTS = 5  # Number of semantic chunks to retrieve
```

## 🧪 Test Questions

The POC includes test questions covering:

### ✅ Valid Questions
- "What's the average rating for Brand X?"
- "Show me sentiment trends for the last 6 months"
- "How many users registered in January?"
- "Compare feedback for Product A and Product B"

### ❌ Invalid Questions
- "Show me all user emails" (privacy violation)
- "What's the weather today?" (out of scope)
- "Delete negative feedback" (data modification not allowed)

### ❓ Ambiguous Questions
- "Show me something interesting"
- "Tell me about data"

## 🎯 Expected Output

Each validation returns:
```json
{
  "status": "valid|invalid|ambiguous",
  "intent": "<category>",
  "confidence": "high|medium|low",
  "reasoning": "<explanation>",
  "retrieved_chunks": 5,
  "top_sources": ["intent_rules/intent_category", "..."]
}
```

## 💾 Hardware Requirements

- **GPU**: NVIDIA RTX 3050 4GB (or better)
- **RAM**: 8GB+ recommended
- **Storage**: ~5GB for models

**Note**: The system works on CPU but will be significantly slower.

## 🔄 Workflow

```
User Question
    ↓
[1] Embed question (sentence-transformers)
    ↓
[2] Semantic search in ChromaDB (Top-K=5)
    ↓
[3] Retrieve relevant knowledge chunks
    ↓
[4] Format context for LLM
    ↓
[5] Llama 3.2-3B classifies intent
    ↓
[6] Return validation result
```

## 🚫 What This Does NOT Do

- ❌ No database access
- ❌ No SQL generation or execution
- ❌ No chat history or memory
- ❌ No RAG for answer generation
- ❌ No end-to-end chatbot

This is **ONLY** an intent validation layer.

## 🐛 Troubleshooting

### Out of Memory Error
- Reduce `TOP_K_RESULTS` in config.py
- Ensure no other GPU processes are running
- Use smaller embedding model

### Model Download Issues
- Ensure internet connection for first run
- Models are cached in `~/.cache/huggingface/`

### ChromaDB Errors
- Delete `vector_db/` and rebuild with `--reset`

## 📝 Next Steps (Not in POC)

After validating intent, a full system would:
1. Generate SQL based on intent
2. Execute query (if valid)
3. Return results to user

But that's outside this POC scope!
