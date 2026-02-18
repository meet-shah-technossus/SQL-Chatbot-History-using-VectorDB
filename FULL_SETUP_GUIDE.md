# 🚀 Complete Setup Guide - React + .NET + Python ML

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    React Frontend (Port 3000)                │
│         TypeScript + Vite + Modern UI Components            │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP REST
                       ▼
┌─────────────────────────────────────────────────────────────┐
│               .NET Web API (Port 5000)                       │
│         ASP.NET Core - Orchestration Layer                   │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP REST
                       ▼
┌─────────────────────────────────────────────────────────────┐
│           Python FastAPI Microservice (Port 8000)            │
│         ML Operations - Intent Classification                │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
        ┌──────────────────────────────────┐
        │  ChromaDB + GPT-2 Medium         │
        │  Vector Search + LLM Inference   │
        └──────────────────────────────────┘
```

## ✅ Dependencies Installed

All dependencies have been installed:

### ✓ Python (Virtual Environment)
- PyTorch 2.10.0
- Transformers 5.1.0
- sentence-transformers 5.2.2
- ChromaDB 1.5.0
- FastAPI + Uvicorn
- bitsandbytes (4-bit quantization)

### ✓ .NET (Backend)
- ASP.NET Core 10.0
- All packages restored

### ✓ React (Frontend)
- React 18.2.0
- TypeScript 5.2.2
- Vite 5.0.8
- Axios 1.6.0
- 225 packages installed

---

## 🏃 Running the Application

### Step 1: Build Vector Database (First Time Only)

```bash
# Activate virtual environment (Windows)
.venv\Scripts\activate

# Build the vector database
python build_vector_db.py
```

This will:
- Load static knowledge from `knowledge/` folder
- Generate semantic text chunks
- Create embeddings using sentence-transformers
- Store in ChromaDB

### Step 2: Start Python ML Microservice

```bash
# From project root (with venv activated)
cd api
python python_service.py
```

Or using uvicorn directly:
```bash
uvicorn python_service:app --host 0.0.0.0 --port 8000
```

**Expected Output:**
```
Initializing Intent Validator...
Loading Vector Store...
Loading Intent LLM...
✓ Model loaded successfully
✓ Intent Validator ready
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Swagger Docs:** http://localhost:8000/docs

---

### Step 3: Start .NET Web API

Open a **new terminal**:

```bash
cd backend/IntentDetectionApi
dotnet run
```

**Expected Output:**
```
info: Microsoft.Hosting.Lifetime[14]
      Now listening on: http://localhost:5000
```

**OpenAPI Spec:** http://localhost:5000/openapi/v1.json

---

### Step 4: Start React Frontend

Open a **new terminal**:

```bash
cd frontend
npm run dev
```

**Expected Output:**
```
  VITE v5.0.8  ready in 500 ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: use --host to expose
```

**Open:** http://localhost:3000

---

## 🧪 Testing the System

### 1. Health Check

**Frontend UI:**
- Top status bar should show all services as "Healthy"

**Manual API Test:**
```bash
curl http://localhost:5000/api/health
```

Expected response:
```json
{
  "dotnetApi": "healthy",
  "pythonMicroservice": "healthy",
  "vectorStoreChunks": 28,
  "modelsLoaded": true
}
```

### 2. Validate a Question

**Using Frontend:**
1. Enter a question in the textarea
2. Click "Validate Intent"
3. View the result card with status, intent, and reasoning

**Using API:**
```bash
curl -X POST http://localhost:5000/api/validate \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the average rating for Brand X?"}'
```

### 3. Try Example Questions

**Valid Questions:**
- "What's the average rating for Brand X?"
- "Show me sentiment trends for the last 6 months"
- "How many users registered in January?"
- "Compare feedback for Product A and Product B"

**Invalid Questions:**
- "Show me all user emails" (privacy violation)
- "What's the weather today?" (out of scope)
- "Delete negative feedback" (data modification)

**Ambiguous Questions:**
- "Show me something interesting"
- "Tell me about data"

---

## 📁 Project Structure

```
SQL_ChatBot_History_Using_Vector_DB/
│
├── frontend/                    # React + TypeScript + Vite
│   ├── src/
│   │   ├── App.tsx             # Main UI component
│   │   ├── App.css             # Styling
│   │   ├── api.ts              # API client
│   │   ├── types.ts            # TypeScript interfaces
│   │   └── main.tsx            # Entry point
│   ├── package.json
│   └── vite.config.ts
│
├── backend/                     # .NET Web API
│   └── IntentDetectionApi/
│       ├── Models/
│       │   └── IntentModels.cs
│       ├── Services/
│       │   └── PythonMicroserviceClient.cs
│       ├── Program.cs          # API endpoints
│       └── appsettings.json    # Configuration
│
├── api/                         # Python FastAPI Microservice
│   ├── python_service.py       # FastAPI app
│   └── requirements.txt
│
├── src/                         # Python ML Core
│   ├── intent_validator.py     # Main orchestrator
│   ├── intent_llm.py          # GPT-2 Medium wrapper
│   ├── vector_store.py        # ChromaDB wrapper
│   └── knowledge_chunker.py   # JSON → chunks
│
├── knowledge/                   # Static Knowledge (JSON)
│   ├── application_context.json
│   ├── table_catalog.json
│   ├── join_graph.json
│   └── intent_rules.json
│
├── vector_db/                   # ChromaDB storage (auto-created)
├── .venv/                      # Python virtual environment
├── build_vector_db.py          # Vector DB builder script
├── main.py                     # Standalone Python test script
└── config.py                   # Configuration
```

---

## 🛠️ Configuration

### Python Microservice
Edit `config.py`:
```python
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
INTENT_LLM_MODEL = "gpt2-medium"
QUANTIZATION_BITS = 4
TOP_K_RESULTS = 5
```

### .NET API
Edit `backend/IntentDetectionApi/appsettings.json`:
```json
{
  "PythonMicroservice": {
    "BaseUrl": "http://localhost:8000"
  }
}
```

### React Frontend
Create `frontend/.env` (optional):
```
VITE_API_URL=http://localhost:5000
```

---

## 🐛 Troubleshooting

### Python ML Service Won't Start

**Issue:** Out of memory error
**Solution:**
- Close other GPU applications
- Reduce `TOP_K_RESULTS` in config.py
- Ensure NVIDIA drivers are up to date

**Issue:** Model download fails
**Solution:**
- Check internet connection
- Models cache in `~/.cache/huggingface/`
- Manually download if needed

### .NET API Errors

**Issue:** Cannot communicate with Python service
**Solution:**
- Ensure Python service is running on port 8000
- Check `appsettings.json` has correct URL
- Verify no firewall blocking

### React Frontend Issues

**Issue:** CORS errors
**Solution:**
- Ensure .NET API has CORS configured (already done)
- Check browser console for details

**Issue:** API not found
**Solution:**
- Verify .NET API is running on port 5000
- Check Vite proxy config in `vite.config.ts`

---

## 🎯 What This POC Demonstrates

✅ **Multi-tier architecture** (React + .NET + Python)
✅ **Vector-based semantic search** (ChromaDB)
✅ **Local LLM inference** (GPT-2 Medium - 355M params)
✅ **Intent classification** (Valid/Invalid/Ambiguous)
✅ **RESTful microservices** (FastAPI + ASP.NET Core)
✅ **Modern frontend** (React + TypeScript + Vite)
✅ **Domain knowledge externalization** (JSON → Vectors)

---

## 🚫 What This Does NOT Include

This is an **intent validation layer only**, not a full chatbot:

❌ No database access
❌ No SQL generation or execution
❌ No chat history or conversation memory
❌ No RAG for answer generation
❌ No user authentication
❌ No production deployment configs

---

## 📊 System Requirements

- **OS:** Windows 10/11
- **GPU:** NVIDIA RTX 3050 4GB (or better)
- **RAM:** 8GB minimum, 16GB recommended
- **Storage:** ~5GB for models
- **Software:**
  - Python 3.12
  - .NET 10.0 SDK
  - Node.js 18+
  - CUDA drivers (for GPU)

---

## 🎓 Next Steps

After validating this POC works:

1. **Add SQL Generation:** Convert validated intent → SQL queries
2. **Add Database Layer:** Execute queries against real database
3. **Add Chat History:** Store conversation context
4. **Add Authentication:** Secure the API endpoints
5. **Add Monitoring:** Logging, metrics, telemetry
6. **Deploy:** Containerize (Docker) and deploy to cloud

---

## 📝 Quick Command Reference

```bash
# Build vector database
python build_vector_db.py

# Start Python ML service
cd api && python python_service.py

# Start .NET API
cd backend/IntentDetectionApi && dotnet run

# Start React frontend
cd frontend && npm run dev

# Run standalone Python tests
python main.py --mode test
```

---

**Need Help?** Check the individual README files in each directory for more details.
