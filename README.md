# 🧠 Intent Detection POC - Full Stack Application

## 🎯 Purpose
AI-powered intent detection system using vector embeddings to validate and classify user questions **before** data access.

## 🏗️ Architecture

```
┌─────────────────┐
│  React Frontend │  TypeScript + Vite (Port 3000)
└────────┬────────┘
         │ HTTP
┌────────▼────────┐
│  .NET Web API   │  ASP.NET Core (Port 5000)
└────────┬────────┘
         │ HTTP
┌────────▼────────┐
│  Python FastAPI │  ML Microservice (Port 8000)
└────────┬────────┘
         │
    ┌────▼─────────────────────┐
    │ ChromaDB + GPT-2 Medium  │
    │ Vector Search + LLM      │
    └──────────────────────────┘
```

## 🛠️ Tech Stack

### Frontend
- **React 18** + TypeScript
- **Vite** for fast development
- Modern gradient UI with glassmorphism

### Backend
- **.NET 10.0** Web API
- Orchestration layer
- HTTP client for Python ML service

### ML Microservice
- **Python 3.12** + FastAPI
- **ChromaDB** for vector storage
- **sentence-transformers** (all-MiniLM-L6-v2) for embeddings
- **Mistral-7B-Instruct-v0.2** for intent classification
- **NVIDIA RTX 3050 4GB** GPU support

## ✅ All Dependencies Installed

✓ Python packages (12 core + dependencies)
✓ .NET packages (restored)
✓ React packages (225 packages)

## 🚀 Quick Start

See **[FULL_SETUP_GUIDE.md](FULL_SETUP_GUIDE.md)** for detailed instructions.

**TL;DR:**
```bash
# 1. Build vector database (first time only)
python build_vector_db.py

# 2. Start Python ML service
cd api && python python_service.py

# 3. Start .NET API (new terminal)
cd backend/IntentDetectionApi && dotnet run

# 4. Start React frontend (new terminal)
cd frontend && npm run dev

# 5. Open browser: http://localhost:3000
```

## 🎯 What This Demonstrates

✅ Multi-tier architecture (React + .NET + Python)
✅ Vector-based semantic validation
✅ Local LLM inference (no API keys needed)
✅ Intent classification (Valid/Invalid/Ambiguous)
✅ RESTful microservices
✅ Modern responsive UI

## 🚫 Out of Scope

❌ No database access or SQL execution
❌ No chat history or conversation memory
❌ No RAG for answer generation
❌ Intent validation layer ONLY
