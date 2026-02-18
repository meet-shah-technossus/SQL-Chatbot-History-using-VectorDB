"""
Intent Validator - Main orchestrator for semantic intent validation
"""
from pathlib import Path
from typing import Dict, Any
from src.vector_store import VectorStoreManager
from src.intent_llm import IntentLLM


class IntentValidator:
    """Orchestrates the complete intent validation pipeline"""
    
    def __init__(
        self,
        vector_db_path: Path,
        embedding_model: str,
        intent_llm_model: str,
        collection_name: str,
        top_k: int = 5,
        quantization_bits: int = 4
    ):
        """
        Initialize Intent Validator
        
        Args:
            vector_db_path: Path to ChromaDB storage
            embedding_model: Sentence-transformers model name
            intent_llm_model: HuggingFace LLM model name
            collection_name: ChromaDB collection name
            top_k: Number of semantic chunks to retrieve
            quantization_bits: LLM quantization level
        """
        print("Initializing Intent Validator...")
        
        # Initialize vector store
        print("\n1. Loading Vector Store...")
        self.vector_store = VectorStoreManager(
            db_path=vector_db_path,
            embedding_model_name=embedding_model,
            collection_name=collection_name
        )
        
        stats = self.vector_store.get_stats()
        print(f"   Vector store ready with {stats['total_chunks']} chunks")
        
        # Initialize Intent LLM
        print("\n2. Loading Intent LLM...")
        self.intent_llm = IntentLLM(
            model_name=intent_llm_model,
            quantization_bits=quantization_bits
        )
        
        self.top_k = top_k
        print(f"\n✓ Intent Validator initialized (Top-K: {top_k})")
    
    def format_semantic_context(self, search_results: Dict[str, Any]) -> str:
        """
        Format vector search results into readable context for LLM
        
        Args:
            search_results: ChromaDB search results
            
        Returns:
            Formatted context string
        """
        documents = search_results['documents'][0]
        metadatas = search_results['metadatas'][0]
        distances = search_results['distances'][0]
        
        context_parts = []
        for i, (doc, meta, dist) in enumerate(zip(documents, metadatas, distances), 1):
            source = meta.get('source', 'unknown')
            doc_type = meta.get('type', 'unknown')
            
            context_parts.append(
                f"[{i}] Source: {source} | Type: {doc_type}\n{doc}\n"
            )
        
        return "\n".join(context_parts)
    
    def validate(self, user_question: str, conversation_history: list = None, request_time = None) -> Dict[str, Any]:
        """
        Validate user intent for a question
        
        Args:
            user_question: User's natural language question
            conversation_history: Previous questions and results in this conversation
            request_time: When the request was made (datetime object)
            
        Returns:
            Validation result with status, intent, and reasoning
        """
        from datetime import datetime
        conversation_history = conversation_history or []
        request_time = request_time or datetime.now()
        
        print(f"\n{'='*60}")
        print(f"VALIDATING: {user_question}")
        if conversation_history:
            print(f"CONVERSATION CONTEXT: {len(conversation_history)} previous question(s)")
        print(f"{'='*60}")
        
        # Step 1: Build enriched question with conversation context
        enriched_question = user_question
        conversation_context_summary = None
        
        if conversation_history:
            # Add previous context to the search query for better semantic retrieval
            recent_context = conversation_history[-3:]  # Last 3 questions for context
            context_parts = []
            for i, prev in enumerate(recent_context):
                context_parts.append(f"Previous Q{i+1}: {prev['question']}")
                if prev.get('target_entity'):
                    context_parts.append(f"  - About: {prev['target_entity']}")
                if prev.get('filters'):
                    context_parts.append(f"  - Filters: {prev['filters']}")
            
            conversation_context_summary = "\n".join(context_parts)
            print(f"\nConversation Context:\n{conversation_context_summary}\n")
            
            # Enrich search query with context
            enriched_question = f"{user_question} [Previous context: {conversation_history[-1]['question']}]"
        
        # Step 2: Semantic search with diversity re-ranking (schema-first for SQL generation)
        print(f"\n1. Performing semantic search with diversity re-ranking...")
        search_results = self.vector_store.search_with_diversity(enriched_question, final_k=10)
        
        print(f"   Retrieved {len(search_results['documents'][0])} diverse chunks (schema-focused)")
        
        # Show what was retrieved
        print("\n   Top matches:")
        for i, (meta, dist) in enumerate(zip(
            search_results['metadatas'][0],
            search_results['distances'][0]
        ), 1):
            print(f"   [{i}] {meta.get('source')}/{meta.get('type')} (distance: {dist:.3f})")
        
        # Step 2: Format context
        print("\n2. Formatting semantic context...")
        semantic_context = self.format_semantic_context(search_results)
        
        # Step 3: LLM classification (with conversation history and request time)
        print("\n3. Running Intent LLM classification...")
        result = self.intent_llm.classify_intent(
            user_question, 
            semantic_context,
            conversation_history=conversation_history,
            request_time=request_time
        )
        
        # Add search metadata and request timestamp
        result['user_question'] = user_question
        result['retrieved_chunks'] = len(search_results['documents'][0])
        result['top_sources'] = [
            f"{m['source']}/{m['type']}" for m in search_results['metadatas'][0]
        ]
        result['conversation_context'] = conversation_context_summary
        result['request_timestamp'] = request_time.strftime('%Y-%m-%d %H:%M:%S')
        
        print(f"\n{'='*60}")
        print(f"REQUEST TIMESTAMP: {result['request_timestamp']}")
        print(f"{'='*60}")
        status = "VALID" if result.get('is_valid', False) else "INVALID"
        intent = result.get('intent_type', 'unknown')
        print(f"RESULT: {status} | Intent: {intent}")
        print(f"{'='*60}")
        
        return result
    
    def validate_batch(self, questions: list[str]) -> list[Dict[str, Any]]:
        """
        Validate multiple questions
        
        Args:
            questions: List of user questions
            
        Returns:
            List of validation results
        """
        results = []
        for question in questions:
            result = self.validate(question)
            results.append(result)
        return results
