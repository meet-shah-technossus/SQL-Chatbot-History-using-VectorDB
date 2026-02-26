"""
FastAPI Microservice for Intent Detection
Exposes ML operations via REST API
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import sys
import os
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime
import uuid

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Load environment variables from .env file in project root
# CRITICAL: Must force override system environment variable
load_dotenv(dotenv_path=project_root / ".env", override=True)

# Explicitly force HF_TOKEN from .env to override system environment variable
if os.getenv("HF_TOKEN"):
    print(f"✓ HF_TOKEN loaded from .env: {os.getenv('HF_TOKEN')[:15]}...")

# In-memory session store for conversation history
class SessionStore:
    """Simple in-memory session storage for conversation history"""
    def __init__(self):
        self.sessions = {}
    
    def get_or_create_session(self, session_id: Optional[str] = None) -> str:
        """Get existing session or create new one"""
        if session_id and session_id in self.sessions:
            return session_id
        new_session_id = str(uuid.uuid4())
        self.sessions[new_session_id] = {
            "history": [],
            "created_at": datetime.now()
        }
        return new_session_id
    
    def add_to_history(self, session_id: str, question: str, result: Dict[str, Any]):
        """Add a question and result to session history"""
        if session_id not in self.sessions:
            self.sessions[session_id] = {"history": [], "created_at": datetime.now()}
        
        self.sessions[session_id]["history"].append({
            "question": question,
            "is_valid": result.get("is_valid", False),
            "intent_type": result.get("intent_type", "unknown"),
            "target_entity": result.get("target_entity"),
            "filters": result.get("filters"),
            "timestamp": datetime.now()
        })
    
    def get_history(self, session_id: str) -> List[Dict[str, Any]]:
        """Get conversation history for a session"""
        if session_id not in self.sessions:
            return []
        return self.sessions[session_id]["history"]
    
    def clear_session(self, session_id: str):
        """Clear a session"""
        if session_id in self.sessions:
            del self.sessions[session_id]

# Global session store
session_store = SessionStore()

from src.intent_validator import IntentValidator
from config import (
    VECTOR_DB_DIR,
    EMBEDDING_MODEL,
    INTENT_LLM_MODEL,
    COLLECTION_NAME,
    TOP_K_RESULTS,
    USE_OLLAMA
)

# Initialize FastAPI app
app = FastAPI(
    title="Intent Detection Microservice",
    description="Vector-based semantic intent validation for GuideLabs feedback platform",
    version="1.0.0"
)

# Configure CORS for .NET API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response Models
class IntentValidationRequest(BaseModel):
    question: str
    top_k: Optional[int] = TOP_K_RESULTS
    session_id: Optional[str] = None  # For tracking conversation history
    conversation_history: Optional[List[Dict[str, Any]]] = None  # Explicit conversation history

class IntentValidationResponse(BaseModel):
    is_valid: bool
    intent_type: str
    target_entity: Optional[str] = None
    filters: Optional[Dict[str, Any]] = None
    reason_if_invalid: Optional[str] = None
    confidence_score: Optional[float] = None
    user_question: str
    retrieved_chunks: int
    top_sources: List[str]
    session_id: str  # Return session_id for future requests
    conversation_context: Optional[str] = None  # Summary of how history was used
    request_timestamp: str  # ISO format timestamp when request was received

class HealthCheckResponse(BaseModel):
    status: str
    vector_store_chunks: int
    models_loaded: bool

class BatchValidationRequest(BaseModel):
    questions: List[str]
    top_k: Optional[int] = TOP_K_RESULTS

# Global validator instance (loaded on startup)
validator: Optional[IntentValidator] = None

@app.on_event("startup")
async def startup_event():
    """Initialize the intent validator on startup"""
    global validator
    print("Initializing Intent Validator...")
    try:
        validator = IntentValidator(
            vector_db_path=VECTOR_DB_DIR,
            embedding_model=EMBEDDING_MODEL,
            intent_llm_model=INTENT_LLM_MODEL,
            collection_name=COLLECTION_NAME,
            top_k=TOP_K_RESULTS,
            use_ollama=USE_OLLAMA
        )
        print("✓ Intent Validator ready")
    except Exception as e:
        print(f"✗ Failed to initialize validator: {e}")
        raise

@app.get("/", tags=["System"])
async def root():
    """Root endpoint"""
    return {
        "service": "Intent Detection Microservice",
        "status": "running",
        "endpoints": {
            "health": "/health",
            "validate": "/api/validate",
            "batch_validate": "/api/validate/batch"
        }
    }

@app.get("/health", response_model=HealthCheckResponse, tags=["System"])
async def health_check():
    """Health check endpoint"""
    if validator is None:
        raise HTTPException(status_code=503, detail="Validator not initialized")
    
    stats = validator.vector_store.get_stats()
    
    return HealthCheckResponse(
        status="healthy",
        vector_store_chunks=stats['total_chunks'],
        models_loaded=True
    )

@app.post("/api/validate", response_model=IntentValidationResponse, tags=["Intent Validation"])
async def validate_intent(request: IntentValidationRequest):
    """
    Validate user intent for a single question
    
    Args:
        request: Contains the user question and optional top_k parameter
        
    Returns:
        Intent validation result with classification and reasoning
    """
    if validator is None:
        raise HTTPException(status_code=503, detail="Validator not initialized")
    
    if not request.question or not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    
    try:
        # Capture request timestamp (when user made the request)
        request_time = datetime.now()
        print(f"[REQUEST] Received at: {request_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Get or create session
        session_id = session_store.get_or_create_session(request.session_id)
        print(f"[SESSION] Using session_id: {session_id}")
        print(f"[SESSION] Request session_id was: {request.session_id}")
        
        # Get conversation history - use explicit history if provided, otherwise use session store
        if request.conversation_history is not None:
            conversation_history = request.conversation_history
            print(f"[SESSION] Using EXPLICIT conversation history ({len(conversation_history)} items)")
        else:
            conversation_history = session_store.get_history(session_id)
            print(f"[SESSION] Using SESSION STORE history ({len(conversation_history)} items)")
        
        if conversation_history:
            for i, item in enumerate(conversation_history):
                print(f"[SESSION]   History[{i}]: {item.get('question', 'N/A')} -> Valid={item.get('is_valid', False)}")
        
        # Override top_k if provided
        original_top_k = validator.top_k
        if request.top_k:
            validator.top_k = request.top_k
        
        # Validate with conversation context and request timestamp
        result = validator.validate(
            request.question, 
            conversation_history=conversation_history,
            request_time=request_time
        )
        
        # Add to session history
        session_store.add_to_history(session_id, request.question, result)
        print(f"[SESSION] Added to history. New length: {len(session_store.get_history(session_id))}")
        
        # Restore original top_k
        validator.top_k = original_top_k
        
        return IntentValidationResponse(
            is_valid=result.get('is_valid', False),
            intent_type=result.get('intent_type', 'invalid'),
            target_entity=result.get('target_entity'),
            filters=result.get('filters'),
            reason_if_invalid=result.get('reason_if_invalid'),
            confidence_score=result.get('confidence_score') if result.get('confidence_score') is not None else 0.0,
            user_question=result.get('user_question', request.question),
            retrieved_chunks=result.get('retrieved_chunks', 0),
            request_timestamp=result.get('request_timestamp', request_time.strftime('%Y-%m-%d %H:%M:%S')),
            top_sources=result.get('top_sources', []),
            session_id=session_id,
            conversation_context=result.get('conversation_context')
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Validation failed: {str(e)}")

@app.post("/api/validate/batch", tags=["Intent Validation"])
async def validate_batch(request: BatchValidationRequest):
    """
    Validate multiple questions in batch
    
    Args:
        request: Contains list of questions and optional top_k
        
    Returns:
        List of validation results
    """
    if validator is None:
        raise HTTPException(status_code=503, detail="Validator not initialized")
    
    if not request.questions:
        raise HTTPException(status_code=400, detail="Questions list cannot be empty")
    
    try:
        # Override top_k if provided
        original_top_k = validator.top_k
        if request.top_k:
            validator.top_k = request.top_k
        
        results = validator.validate_batch(request.questions)
        
        # Restore original top_k
        validator.top_k = original_top_k
        
        return {
            "total": len(results),
            "results": [
                IntentValidationResponse(
                    status=r['status'],
                    intent=r['intent'],
                    confidence=r['confidence'],
                    reasoning=r['reasoning'],
                    user_question=r['user_question'],
                    retrieved_chunks=r['retrieved_chunks'],
                    top_sources=r['top_sources']
                )
                for r in results
            ]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch validation failed: {str(e)}")

@app.get("/api/stats", tags=["System"])
async def get_stats():
    """Get vector store statistics"""
    if validator is None:
        raise HTTPException(status_code=503, detail="Validator not initialized")
    
    stats = validator.vector_store.get_stats()
    
    return {
        "collection_name": stats['collection_name'],
        "total_chunks": stats['total_chunks'],
        "embedding_model": EMBEDDING_MODEL,
        "intent_llm_model": INTENT_LLM_MODEL,
        "top_k_default": TOP_K_RESULTS
    }

@app.delete("/api/session/{session_id}", tags=["Session Management"])
async def clear_session(session_id: str):
    """Clear a conversation session"""
    session_store.clear_session(session_id)
    return {"status": "success", "message": f"Session {session_id} cleared"}

@app.get("/api/session/{session_id}/history", tags=["Session Management"])
async def get_session_history(session_id: str):
    """Get conversation history for a session"""
    history = session_store.get_history(session_id)
    return {
        "session_id": session_id,
        "history": history,
        "count": len(history)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
