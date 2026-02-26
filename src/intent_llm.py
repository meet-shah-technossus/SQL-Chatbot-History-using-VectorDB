""" 
Intent Classification using Local LLM (Llama 3.2-3B-Instruct) with semantic learning
Fully semantic approach - no hardcoded rules, learns from few-shot examples in vector DB
"""
import ollama
import json
import re
from datetime import datetime
from typing import Dict, Any, Optional


class IntentLLM:
    """Llama 3.2-3B-Instruct model for intent classification with follow-up support"""
    
    def __init__(self, model_name: str, use_ollama: bool = True):
        """
        Initialize Intent LLM using Ollama
        
        Args:
            model_name: Ollama model identifier (e.g., "llama3.2:3b")
            use_ollama: Whether to use Ollama (always True for this version)
        """
        self.model_name = model_name
        self.use_ollama = use_ollama
        
        print(f"Initializing Intent LLM with Ollama: {model_name}")
        print("✓ Using Ollama - model will be loaded on first inference")
    
    def build_prompt(self, user_question: str, semantic_context: str, conversation_history: list = None, request_time = None) -> str:
        """
        Build prompt for intent classification using semantic learning from examples
        
        The semantic_context includes few-shot examples retrieved from vector DB.
        The LLM learns patterns from these examples instead of using hardcoded rules.
        
        Args:
            user_question: The user's question
            semantic_context: Retrieved semantic chunks (tables, joins, examples)
            conversation_history: Previous questions and their validated intents
            request_time: When the request was made (datetime object)
            
        Returns:
            Formatted prompt string
        """
        from datetime import timedelta
        conversation_history = conversation_history or []
        
        # Use provided request time or current time
        now = request_time or datetime.now()
        current_date = now.strftime("%Y-%m-%d")
        current_time = now.strftime("%H:%M:%S")
        current_day = now.strftime("%A")
        
        # Calculate actual dates for common time references
        yesterday = (now - timedelta(days=1)).strftime("%Y-%m-%d")
        seven_days_ago = (now - timedelta(days=7)).strftime("%Y-%m-%d")
        fifteen_days_ago = (now - timedelta(days=15)).strftime("%Y-%m-%d")
        thirty_days_ago = (now - timedelta(days=30)).strftime("%Y-%m-%d")
        
        # Build conversation context - THIS GOES AT TOP OF PROMPT FOR MAXIMUM ATTENTION
        conversation_section = ""
        has_context = False
        if conversation_history:
            last_valid = None
            for prev in reversed(conversation_history):
                if prev.get('is_valid'):
                    last_valid = prev
                    break
            
            if last_valid:
                has_context = True
                conversation_section = f"""
🔴 🔴 🔴 CRITICAL: CONVERSATION CONTEXT EXISTS 🔴 🔴 🔴

Previous Question: "{last_valid['question']}"
Previous Entity: {last_valid.get('target_entity', 'N/A')}
Previous Intent: {last_valid.get('intent_type', 'N/A')}
Previous Filters: {json.dumps(last_valid.get('filters', {}))}

✅ RULE FOR CURRENT QUESTION:
If the current question uses pronouns (they, those, it, them, that, these) OR is vague/incomplete,
it is VALID because it inherits context from the previous question above.

Example: If previous was about "feedback" and current asks "What about the comments",
the current question is VALID and inherits entity "feedback".

🔴 🔴 🔴 DO NOT MARK FOLLOW-UP QUESTIONS AS INVALID 🔴 🔴 🔴
"""
        
        if not has_context:
            conversation_section = f"""
🔴 🔴 🔴 ATTENTION: NO PRIOR CONTEXT 🔴 🔴 🔴

This is the FIRST question in the conversation.

❌ RULE FOR CURRENT QUESTION:
If the question uses pronouns (they, those, it, them, that, these) OR is vague/incomplete,
it MUST be marked as INVALID because there is no context to inherit from.
"""
        
        prompt = f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>

You are an intent classifier for GuideLabs feedback platform.
{conversation_section}

CURRENT DATE/TIME:
- Date: {current_date} ({current_day})
- Time: {current_time}

DATE CALCULATIONS (use these EXACT dates in filters):
- "today" → {{"gte": "{current_date}", "lte": "{current_date}"}}
- "yesterday" → {{"gte": "{yesterday}", "lte": "{yesterday}"}}
- "last 7 days" / "last week" → {{"gte": "{seven_days_ago}", "lte": "{current_date}"}}
- "last 15 days" → {{"gte": "{fifteen_days_ago}", "lte": "{current_date}"}}
- "last 30 days" / "last month" → {{"gte": "{thirty_days_ago}", "lte": "{current_date}"}}

INTENT TYPES:
- "summary": Overview/summary requests
- "aggregation": Counts, totals, statistics (count, how many, tally, quantify, number of)
- "sentiment_analysis": Analyze emotions/sentiment (why, happy, unhappy, satisfied, dissatisfied)
- "list_entities": List specific records (show, list, display, which)
- "invalid": Out of scope (weather, sports, delete, update operations)

IMPORTANT INSTRUCTIONS:
1. Learn patterns from the EXAMPLE QUESTION sections below - they show correct classifications
2. Questions about feedback/users/behaviors/evaluators/brands are VALID
3. Questions about weather, sports, deletion, updates are INVALID
4. Use semantic understanding, not keyword matching
5. Output MUST be valid JSON with ALL required fields

JSON FORMAT REQUIREMENTS:
- Use lowercase for booleans: true or false (NOT True/False)
- Use empty string "" for null/empty target_entity (NOT null)
- Use null only for reason_if_invalid when is_valid is true
- All string values must be in double quotes
- Example: {{"is_valid": false, "target_entity": "", "reason_if_invalid": "Some reason"}}

KNOWLEDGE BASE (includes examples to learn from):
{semantic_context}

<|eot_id|><|start_header_id|>user<|end_header_id|>

Question: {user_question}

Classify this question by learning from the examples above. Output ONLY valid JSON (lowercase booleans, no null for strings) with: is_valid, intent_type, target_entity, filters, reason_if_invalid, confidence_score
<|eot_id|><|start_header_id|>assistant<|end_header_id|>

{{"""
        
        return prompt
    
    def generate(self, prompt: str, max_new_tokens: int = 150, temperature: float = 0.1) -> str:
        """
        Generate completion from prompt using Ollama
        
        Args:
            prompt: Input prompt
            max_new_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            
        Returns:
            Generated text (assistant response only)
        """
        try:
            print(f"\n{'='*60}")
            print(f"************************* PROMPT SENT TO OLLAMA: *************************************")
            print(f"{'='*60}")
            print(prompt)
            print(f"{'='*60}\n")
            
            response = ollama.generate(
                model=self.model_name,
                prompt=prompt,
                options={
                    'temperature': temperature,
                    'num_predict': max_new_tokens,
                }
            )
            
            print(f"\n{'='*60}")
            print(f"RAW OLLAMA RESPONSE (full):")
            print(f"{'='*60}")
            print(response)
            print(f"{'='*60}\n")
            
            # Extract the response text
            response_text = response['response'].strip()
            
            print(f"\n{'='*60}")
            print(f"EXTRACTED RESPONSE TEXT:")
            print(f"{'='*60}")
            print(response_text)
            print(f"{'='*60}\n")
            
            # Extract JSON only (everything from first { to matching })
            if '{' in response_text:
                start = response_text.index('{')
                # Find the matching closing brace
                brace_count = 0
                end = start
                for i in range(start, len(response_text)):
                    if response_text[i] == '{':
                        brace_count += 1
                    elif response_text[i] == '}':
                        brace_count -= 1
                        if brace_count == 0:
                            end = i + 1
                            break
                response_text = response_text[start:end]
            
            return response_text
            
        except Exception as e:
            print(f"Error generating with Ollama: {e}")
            return '{"is_valid": false, "intent_type": "invalid", "reason_if_invalid": "Model generation failed"}'

    
    def parse_json_response(self, response: str) -> Dict[str, Any]:
        """
        Extract and parse JSON from model response
        
        Args:
            response: Raw model output
            
        Returns:
            Parsed JSON dictionary
        """
        # Try to find JSON in the response
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        
        if json_match:
            try:
                result = json.loads(json_match.group())
                
                # Validate logical consistency: if intent_type is "invalid", is_valid must be false
                if result.get('intent_type') == 'invalid':
                    result['is_valid'] = False
                
                # Validate logical consistency: if is_valid is false, intent_type should be "invalid"
                elif result.get('is_valid') is False and result.get('intent_type') != 'invalid':
                    result['intent_type'] = 'invalid'
                
                return result
            except json.JSONDecodeError:
                pass
        
        # Fallback if parsing fails
        return {
            "is_valid": False,
            "intent_type": "invalid",
            "target_entity": "",
            "filters": {},
            "reason_if_invalid": "Failed to parse model output",
            "confidence_score": 0.0
        }
    
    def classify_intent(self, user_question: str, semantic_context: str, conversation_history: list = None, request_time = None) -> Dict[str, Any]:
        """
        Classify user intent using purely semantic approach - no hardcoded rules
        
        The LLM learns from few-shot examples retrieved via semantic search.
        We trust the LLM output completely without any keyword-based overrides.
        
        Args:
            user_question: User's question
            semantic_context: Retrieved semantic knowledge (includes few-shot examples)
            conversation_history: Previous questions and their results
            request_time: When the request was made (datetime object)
            
        Returns:
            Intent classification result
        """
        conversation_history = conversation_history or []
        request_time = request_time or datetime.now()
        
        # Build prompt with semantic context (which includes few-shot examples)
        prompt = self.build_prompt(user_question, semantic_context, conversation_history, request_time)
        
        # Get LLM classification
        response = self.generate(prompt, max_new_tokens=150, temperature=0.1)
        
        print(f"\n{'='*60}")
        print(f"RAW LLM OUTPUT:")
        print(f"{'='*60}")
        print(response)
        print(f"{'='*60}\n")
        
        # Parse JSON response
        result = self.parse_json_response(response)
        
        # ONLY enforce logical consistency (not hardcoded rules)
        # If intent_type is missing but is_valid is true, default to summary
        if result.get('is_valid') and not result.get('intent_type'):
            result['intent_type'] = 'summary'
            print("[INFO] LLM didn't provide intent_type, defaulting to 'summary'")
        
        # Ensure filters exist
        if 'filters' not in result:
            result['filters'] = {}
        
        # Ensure target_entity exists
        if 'target_entity' not in result:
            result['target_entity'] = 'feedback'
        
        # Add metadata
        result['raw_response'] = response
        result['user_question'] = user_question
        
        return result
