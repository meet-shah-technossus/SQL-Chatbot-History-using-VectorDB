""" 
Intent Classification using Local LLM (Llama 3.2-3B-Instruct) with semantic learning
Fully semantic approach - no hardcoded rules, learns from few-shot examples in vector DB
"""
import torch
import json
import re
from datetime import datetime
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from typing import Dict, Any, Optional
import os


class IntentLLM:
    """Llama 3.2-3B-Instruct model for intent classification with follow-up support"""
    
    def __init__(self, model_name: str, quantization_bits: int = 4):
        """
        Initialize Intent LLM
        
        Args:
            model_name: HuggingFace model identifier
            quantization_bits: Quantization level (4 or 8)
        """
        self.model_name = model_name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        # Get HuggingFace token from environment
        hf_token = os.getenv('HF_TOKEN')
        if not hf_token:
            print("Warning: HF_TOKEN not found in environment. Gated models may fail.")
        
        print(f"Initializing Intent LLM: {model_name}")
        print(f"Device: {self.device}")
        
        # Configure 4-bit quantization (always use on GPU to reduce memory)
        if self.device == "cuda":
            quantization_config = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_use_double_quant=True,
                bnb_4bit_quant_type="nf4"
            )
            device_map = "auto"
            max_mem = {0: "3.5GB", "cpu": "8GB"}  # Limit GPU to 3.5GB for RTX 3050
            dtype = torch.float16
            print("Using 4-bit quantization (NF4) on GPU")
        else:
            quantization_config = None
            device_map = None
            max_mem = None
            dtype = torch.float32
            print("⚠️ Running on CPU without quantization (will be very slow)")
            print("   Consider installing CUDA for GPU acceleration")
        
        # Load tokenizer
        print("Loading tokenizer...")
        self.tokenizer = AutoTokenizer.from_pretrained(
            model_name,
            token=hf_token
        )
        
        # Set pad token if not exists
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        
        # Load model with memory optimization
        print("Loading model (this may take a moment)...")
        load_kwargs = {
            "quantization_config": quantization_config,
            "device_map": device_map,
            "torch_dtype": dtype,
            "low_cpu_mem_usage": True,
            "token": hf_token
        }
        
        if max_mem is not None:
            load_kwargs["max_memory"] = max_mem
        
        self.model = AutoModelForCausalLM.from_pretrained(
            model_name,
            **load_kwargs
        )
        
        # Move to device if not using device_map
        if device_map is None and self.device != "cpu":
            self.model = self.model.to(self.device)
        
        self.model.eval()
        print("✓ Model loaded successfully")
    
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
        
        # Build conversation context
        conversation_section = ""
        if conversation_history:
            last_valid = None
            for prev in reversed(conversation_history):
                if prev.get('is_valid'):
                    last_valid = prev
                    break
            
            if last_valid:
                conversation_section = f"\n\nPREVIOUS QUESTION CONTEXT:\n"
                conversation_section += f"Question: {last_valid['question']}\n"
                if last_valid.get('target_entity'):
                    conversation_section += f"Entity: {last_valid['target_entity']}\n"
                if last_valid.get('intent_type'):
                    conversation_section += f"Intent: {last_valid['intent_type']}\n"
                if last_valid.get('filters'):
                    conversation_section += f"Filters: {json.dumps(last_valid['filters'])}\n"
                conversation_section += "\nIf the current question uses pronouns (they, those, it) or is vague, inherit context from above.\n"
        
        prompt = f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>

You are an intent classifier for GuideLabs feedback platform. Learn from the examples provided below.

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
5. For follow-up questions with pronouns, use context from previous question
6. Output MUST be valid JSON with ALL required fields

KNOWLEDGE BASE (includes examples to learn from):
{semantic_context}
{conversation_section}
<|eot_id|><|start_header_id|>user<|end_header_id|>

Question: {user_question}

Classify this question by learning from the examples above. Output valid JSON with: is_valid, intent_type, target_entity, filters, reason_if_invalid, confidence_score
<|eot_id|><|start_header_id|>assistant<|end_header_id|>

{{"""
        
        return prompt
    
    def generate(self, prompt: str, max_new_tokens: int = 150, temperature: float = 0.1) -> str:
        """
        Generate response from the model
        
        Args:
            prompt: Input prompt
            max_new_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            
        Returns:
            Generated text (JSON only)
        """
        inputs = self.tokenizer(
            prompt,
            return_tensors="pt",
            truncation=True,
            max_length=2048
        )
        
        if self.device == "cuda":
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                do_sample=temperature > 0,
                pad_token_id=self.tokenizer.pad_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
                # Stop at common JSON end patterns
                stopping_criteria=None
            )
        
        # Decode the full response
        full_response = self.tokenizer.decode(outputs[0], skip_special_tokens=False)
        
        # Extract just the assistant's response (after the last header)
        if "<|start_header_id|>assistant<|end_header_id|>" in full_response:
            response = full_response.split("<|start_header_id|>assistant<|end_header_id|>")[-1]
            response = response.replace("<|eot_id|>", "").strip()
        else:
            # Fallback for non-chat models
            response = full_response[len(self.tokenizer.decode(inputs['input_ids'][0], skip_special_tokens=False)):].strip()
        
        # Extract JSON only (everything from first { to matching })
        if '{' in response:
            start = response.index('{')
            # Find the matching closing brace
            brace_count = 0
            end = start
            for i in range(start, len(response)):
                if response[i] == '{':
                    brace_count += 1
                elif response[i] == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        end = i + 1
                        break
            response = response[start:end]
        
        return response
    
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
