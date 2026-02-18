"""
Main entry point for Intent Detection POC
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.intent_validator import IntentValidator
from config import (
    VECTOR_DB_DIR,
    EMBEDDING_MODEL,
    INTENT_LLM_MODEL,
    COLLECTION_NAME,
    TOP_K_RESULTS,
    QUANTIZATION_BITS
)
import json


def display_result(result: dict):
    """Pretty print validation result"""
    print("\n" + "="*60)
    print("INTENT VALIDATION RESULT")
    print("="*60)
    print(f"Question: {result['user_question']}")
    print(f"\nStatus: {result['status'].upper()}")
    print(f"Intent: {result['intent']}")
    print(f"Confidence: {result['confidence']}")
    print(f"Reasoning: {result['reasoning']}")
    print(f"\nRetrieved Chunks: {result['retrieved_chunks']}")
    print(f"Top Sources: {', '.join(result['top_sources'][:3])}")
    print("="*60)


def run_test_questions():
    """Run a set of test questions"""
    test_questions = [
        # Valid questions
        "What's the average rating for Brand X?",
        "Show me sentiment trends for the last 6 months",
        "How many users registered in January?",
        "Compare feedback for Product A and Product B",
        
        # Invalid questions
        "Show me all user emails",
        "What's the weather today?",
        "Delete negative feedback for my product",
        
        # Ambiguous questions
        "Show me something interesting",
        "Tell me about data"
    ]
    
    print("\n" + "🧪"*30)
    print("RUNNING TEST QUESTIONS")
    print("🧪"*30)
    
    # Initialize validator
    validator = IntentValidator(
        vector_db_path=VECTOR_DB_DIR,
        embedding_model=EMBEDDING_MODEL,
        intent_llm_model=INTENT_LLM_MODEL,
        collection_name=COLLECTION_NAME,
        top_k=TOP_K_RESULTS,
        quantization_bits=QUANTIZATION_BITS
    )
    
    # Process each question
    results = []
    for i, question in enumerate(test_questions, 1):
        print(f"\n\n{'🔍'*30}")
        print(f"TEST {i}/{len(test_questions)}")
        print(f"{'🔍'*30}")
        
        result = validator.validate(question)
        display_result(result)
        results.append(result)
    
    # Summary
    print("\n\n" + "📊"*30)
    print("SUMMARY")
    print("📊"*30)
    
    valid_count = sum(1 for r in results if r['status'] == 'valid')
    invalid_count = sum(1 for r in results if r['status'] == 'invalid')
    ambiguous_count = sum(1 for r in results if r['status'] == 'ambiguous')
    
    print(f"Total Questions: {len(results)}")
    print(f"Valid: {valid_count}")
    print(f"Invalid: {invalid_count}")
    print(f"Ambiguous: {ambiguous_count}")


def interactive_mode():
    """Interactive question validation"""
    print("\n" + "💬"*30)
    print("INTERACTIVE MODE")
    print("💬"*30)
    print("Enter questions to validate (type 'quit' to exit)")
    
    # Initialize validator
    validator = IntentValidator(
        vector_db_path=VECTOR_DB_DIR,
        embedding_model=EMBEDDING_MODEL,
        intent_llm_model=INTENT_LLM_MODEL,
        collection_name=COLLECTION_NAME,
        top_k=TOP_K_RESULTS,
        quantization_bits=QUANTIZATION_BITS
    )
    
    while True:
        question = input("\n❓ Your question: ").strip()
        
        if question.lower() in ['quit', 'exit', 'q']:
            print("Goodbye!")
            break
        
        if not question:
            continue
        
        result = validator.validate(question)
        display_result(result)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Intent Detection POC')
    parser.add_argument(
        '--mode',
        choices=['test', 'interactive'],
        default='test',
        help='Run mode: test (run test questions) or interactive (manual input)'
    )
    
    args = parser.parse_args()
    
    if args.mode == 'test':
        run_test_questions()
    else:
        interactive_mode()
