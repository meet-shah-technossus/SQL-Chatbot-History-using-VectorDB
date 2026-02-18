"""
Knowledge Chunker - Converts static JSON knowledge into semantic text chunks
"""
import json
from pathlib import Path
from typing import List, Dict, Any


class KnowledgeChunker:
    """Converts structured JSON knowledge into semantic text chunks for vectorization"""
    
    def __init__(self, knowledge_dir: Path):
        self.knowledge_dir = knowledge_dir
    
    def load_json(self, filename: str) -> Dict[str, Any]:
        """Load a JSON file from knowledge directory"""
        filepath = self.knowledge_dir / filename
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def chunk_application_context(self) -> List[Dict[str, str]]:
        """Convert application context into semantic chunks"""
        data = self.load_json('application_context.json')
        chunks = []
        
        # Application overview chunk
        app = data['application']
        chunks.append({
            'text': f"Application: {app['name']}\n"
                   f"Domain: {app['domain']}\n"
                   f"Description: {app['description']}",
            'source': 'application_context',
            'type': 'application_overview'
        })
        
        # Supported question patterns
        supported_text = "Supported Question Patterns:\n" + "\n".join(
            f"- {pattern}" for pattern in data['supported_question_patterns']
        )
        chunks.append({
            'text': supported_text,
            'source': 'application_context',
            'type': 'supported_patterns'
        })
        
        # Unsupported question patterns
        unsupported_text = "Unsupported Question Patterns:\n" + "\n".join(
            f"- {pattern}" for pattern in data['unsupported_question_patterns']
        )
        chunks.append({
            'text': unsupported_text,
            'source': 'application_context',
            'type': 'unsupported_patterns'
        })
        
        # Core entities
        for entity_name, entity_data in data['core_entities'].items():
            entity_text = f"Entity: {entity_name}\n"
            entity_text += f"Description: {entity_data['description']}\n"
            
            if 'primary_identifier' in entity_data:
                entity_text += f"Primary Identifier: {entity_data['primary_identifier']}\n"
            
            if 'relationships' in entity_data:
                entity_text += f"Relationships: {', '.join(entity_data['relationships'])}\n"
            
            if 'characteristics' in entity_data:
                entity_text += "Characteristics:\n" + "\n".join(
                    f"- {char}" for char in entity_data['characteristics']
                )
            
            chunks.append({
                'text': entity_text,
                'source': 'application_context',
                'type': 'entity_definition',
                'entity_name': entity_name
            })
        
        return chunks
    
    def chunk_table_catalog(self) -> List[Dict[str, str]]:
        """Convert table catalog into semantic chunks"""
        data = self.load_json('tables.json')
        chunks = []
        
        for table in data['tables']:
            # Table overview chunk
            table_text = f"Table: {table['table_name']}\n"
            table_text += f"Type: {table['table_type']}\n"
            
            # Handle both 'description' and 'semantic_role' fields
            if 'description' in table:
                table_text += f"Description: {table['description']}\n"
            if 'semantic_role' in table:
                table_text += f"Semantic Role: {table['semantic_role']}\n"
                
            table_text += f"Primary Key: {table['primary_key']}\n"
            
            if 'default_sort' in table:
                table_text += f"Default Sort: {table['default_sort']['column']} {table['default_sort']['direction']}\n"
            
            if 'query_constraints' in table:
                table_text += "Query Constraints:\n" + "\n".join(
                    f"- {constraint}" for constraint in table['query_constraints']
                )
            
            chunks.append({
                'text': table_text,
                'source': 'tables',
                'type': 'table_overview',
                'table_name': table['table_name']
            })
            
            # Columns chunk
            cols_text = f"Table: {table['table_name']} - Columns\n"
            for col_name, col_data in table['columns'].items():
                status = []
                if col_data.get('queryable', True):
                    status.append('queryable')
                if col_data.get('selectable', True):
                    status.append('selectable')
                else:
                    status.append('NOT selectable')
                
                cols_text += f"- {col_name} ({col_data['data_type']}): {col_data['semantic_meaning']} [{', '.join(status)}]\n"
            
            chunks.append({
                'text': cols_text,
                'source': 'tables',
                'type': 'column_details',
                'table_name': table['table_name']
            })
        
        return chunks
    
    def chunk_join_graph(self) -> List[Dict[str, str]]:
        """Convert join graph into semantic chunks"""
        data = self.load_json('join_graph.json')
        chunks = []
        
        # Description chunk
        if 'description' in data:
            chunks.append({
                'text': f"Join Graph Description: {data['description']}",
                'source': 'join_graph',
                'type': 'overview'
            })
        
        # Join chunks
        for join in data['joins']:
            join_text = f"Join: {join['join_id']}\n"
            join_text += f"Tables: {join['left_table']} → {join['right_table']}\n"
            join_text += f"Type: {join['join_type']}\n"
            join_text += f"Cardinality: {join['cardinality']}\n"
            join_text += f"Enabled: {join['enabled']}\n"
            join_text += f"Condition: {join['on']['left_column']} = {join['on']['right_column']}\n"
            join_text += f"Meaning: {join['semantic_meaning']}"
            
            chunks.append({
                'text': join_text,
                'source': 'join_graph',
                'type': 'join_definition',
                'join_id': join['join_id']
            })
        
        return chunks
    
    def chunk_intent_output_schema(self) -> List[Dict[str, str]]:
        """Convert intent output schema into semantic chunks"""
        data = self.load_json('intent_llm_output_schema.json')
        chunks = []
        
        # Output schema structure
        schema = data['intent_output_schema']
        schema_text = "Intent Classification Output Schema:\n\n"
        
        # is_valid field
        schema_text += f"- is_valid: {schema['is_valid']['type']}\n"
        
        # intent_type field
        schema_text += f"- intent_type: {schema['intent_type']['type']}\n"
        schema_text += f"  Allowed values: {', '.join(schema['intent_type']['allowed_values'])}\n"
        
        # target_entity field
        schema_text += f"- target_entity: {schema['target_entity']['type']}\n"
        
        # filters
        schema_text += "- filters:\n"
        for filter_name, filter_data in schema['filters'].items():
            schema_text += f"  - {filter_name}: {filter_data['type']}\n"
            if 'allowed_values' in filter_data:
                schema_text += f"    Allowed: {', '.join(filter_data['allowed_values'])}\n"
        
        # reason_if_invalid
        schema_text += f"- reason_if_invalid: {schema['reason_if_invalid']['type']}\n"
        
        # confidence_score
        schema_text += f"- confidence_score: {schema['confidence_score']['type']}\n"
        schema_text += f"  Range: {schema['confidence_score']['range']}\n"
        schema_text += f"  Description: {schema['confidence_score']['description']}"
        
        chunks.append({
            'text': schema_text,
            'source': 'intent_output_schema',
            'type': 'schema_definition'
        })
        
        # Strict rules
        rules_text = "Strict Output Rules:\n" + "\n".join(
            f"- {rule}" for rule in data['strict_rules']
        )
        chunks.append({
            'text': rules_text,
            'source': 'intent_output_schema',
            'type': 'strict_rules'
        })
        
        return chunks
    
    def chunk_few_shot_examples(self) -> List[Dict[str, str]]:
        """Convert few-shot examples into semantic chunks for learning patterns"""
        data = self.load_json('few_shot_examples.json')
        chunks = []
        
        for example in data['examples']:
            # Create a rich text representation of each example
            example_text = f"EXAMPLE QUESTION: {example['question']}\n\n"
            example_text += f"CLASSIFICATION:\n"
            
            classification = example['classification']
            example_text += f"  is_valid: {classification['is_valid']}\n"
            example_text += f"  intent_type: {classification['intent_type']}\n"
            example_text += f"  target_entity: {classification['target_entity']}\n"
            example_text += f"  filters: {json.dumps(classification['filters'])}\n"
            
            if classification.get('reason_if_invalid'):
                example_text += f"  reason_if_invalid: {classification['reason_if_invalid']}\n"
            
            example_text += f"  confidence_score: {classification['confidence_score']}\n\n"
            example_text += f"EXPLANATION: {example['explanation']}"
            
            if example.get('requires_context'):
                example_text += f"\n(Note: This is a follow-up question requiring conversation context)"
            
            chunks.append({
                'text': example_text,
                'source': 'few_shot_examples',
                'type': 'example',
                'example_id': example['id'],
                'intent_type': classification['intent_type']
            })
        
        return chunks
    
    def chunk_all(self) -> List[Dict[str, str]]:
        """Generate all semantic chunks from all knowledge sources"""
        chunks = []
        chunks.extend(self.chunk_application_context())
        chunks.extend(self.chunk_table_catalog())
        chunks.extend(self.chunk_join_graph())
        chunks.extend(self.chunk_intent_output_schema())
        chunks.extend(self.chunk_few_shot_examples())
        return chunks
