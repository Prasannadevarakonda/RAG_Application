"""
Advanced Query Variance Generator
Generates 5 types of query variances for comprehensive testing:
1. Exact Match - Original query
2. Paraphrased Query - Semantic equivalent
3. Short Query - Condensed version
4. Ambiguous Query - Less specific
5. Conversational Query - Natural language style
"""

import logging
from typing import List, Dict
from services.ollama_client import OllamaClient

logger = logging.getLogger(__name__)


class AdvancedVarianceGenerator:
    """Generate structured query variances with expected outputs"""
    
    def __init__(self, ollama_client: OllamaClient):
        self.ollama_client = ollama_client
    
    def generate_query_variances(
        self, 
        base_query: str, 
        retrieved_context: str,
        num_variances: int = 5
    ) -> List[Dict]:
        """
        Generate 5 variance types for a base query
        
        Args:
            base_query: Original user question
            retrieved_context: RAG-retrieved context from documents
            num_variances: Number of variances to generate (default: 5)
            
        Returns:
            List of variance dictionaries with query, context, and expected output
        """
        
        variances = []
        
        # Variance 1: Exact Match
        exact_match = self._generate_exact_match(base_query, retrieved_context)
        variances.append(exact_match)
        
        # Variance 2: Paraphrased Query
        paraphrased = self._generate_paraphrased(base_query, retrieved_context)
        variances.append(paraphrased)
        
        # Variance 3: Short Query
        short_query = self._generate_short_query(base_query, retrieved_context)
        variances.append(short_query)
        
        # Variance 4: Ambiguous Query
        ambiguous = self._generate_ambiguous(base_query, retrieved_context)
        variances.append(ambiguous)
        
        # Variance 5: Conversational Query
        conversational = self._generate_conversational(base_query, retrieved_context)
        variances.append(conversational)
        
        return variances[:num_variances]
    
    def _generate_exact_match(self, base_query: str, context: str) -> Dict:
        """Variance 1: Exact Match - Use original query"""
        
        expected_output = self._generate_expected_output(base_query, context)
        
        return {
            "variance_id": "VAR001",
            "variance_type": "Exact Match",
            "user_query": base_query,
            "retrieved_context": context,
            "expected_output": expected_output
        }
    
    def _generate_paraphrased(self, base_query: str, context: str) -> Dict:
        """Variance 2: Paraphrased Query - Semantic equivalent"""
        
        prompt = f"""Rephrase this question while keeping the same meaning:

Original Question: {base_query}

Generate a paraphrased version that asks for the same information but uses different words.
Use synonyms and alternative phrasing.

Paraphrased Question:"""
        
        paraphrased_query = self.ollama_client.generate(
            prompt=prompt,
            max_tokens=100,
            temperature=0.7
        )
        
        expected_output = self._generate_expected_output(paraphrased_query, context)
        
        return {
            "variance_id": "VAR002",
            "variance_type": "Paraphrased Query",
            "user_query": paraphrased_query.strip(),
            "retrieved_context": context,
            "expected_output": expected_output
        }
    
    def _generate_short_query(self, base_query: str, context: str) -> Dict:
        """Variance 3: Short Query - Condensed version"""
        
        prompt = f"""Create a very short, condensed version of this question:

Original Question: {base_query}

Generate a brief 3-5 word query that captures the key information need.

Short Query:"""
        
        short_query = self.ollama_client.generate(
            prompt=prompt,
            max_tokens=50,
            temperature=0.5
        )
        
        expected_output = self._generate_expected_output(short_query, context)
        
        return {
            "variance_id": "VAR003",
            "variance_type": "Short Query",
            "user_query": short_query.strip(),
            "retrieved_context": context,
            "expected_output": expected_output
        }
    
    def _generate_ambiguous(self, base_query: str, context: str) -> Dict:
        """Variance 4: Ambiguous Query - Less specific"""
        
        prompt = f"""Make this question more vague and ambiguous:

Original Question: {base_query}

Generate a less specific version that could have multiple interpretations.
Remove specific terms and make it more general.

Ambiguous Query:"""
        
        ambiguous_query = self.ollama_client.generate(
            prompt=prompt,
            max_tokens=100,
            temperature=0.8
        )
        
        expected_output = self._generate_expected_output(ambiguous_query, context)
        
        return {
            "variance_id": "VAR004",
            "variance_type": "Ambiguous Query",
            "user_query": ambiguous_query.strip(),
            "retrieved_context": context,
            "expected_output": expected_output
        }
    
    def _generate_conversational(self, base_query: str, context: str) -> Dict:
        """Variance 5: Conversational Query - Natural language style"""
        
        prompt = f"""Rewrite this question in a casual, conversational tone:

Original Question: {base_query}

Generate a natural, friendly version as if speaking to a colleague.
Use phrases like "Can you tell me", "I'd like to know", etc.

Conversational Query:"""
        
        conversational_query = self.ollama_client.generate(
            prompt=prompt,
            max_tokens=100,
            temperature=0.7
        )
        
        expected_output = self._generate_expected_output(conversational_query, context)
        
        return {
            "variance_id": "VAR005",
            "variance_type": "Conversational Query",
            "user_query": conversational_query.strip(),
            "retrieved_context": context,
            "expected_output": expected_output
        }
    
    def _generate_expected_output(self, query: str, context: str) -> str:
        """Generate expected output based on query and context"""
        
        prompt = f"""Based on the following context, answer the question concisely and accurately.
Use ONLY information from the provided context. Do not add any external knowledge.

Context:
{context}

Question: {query}

Answer (be specific and concise):"""
        
        expected_output = self.ollama_client.generate(
            prompt=prompt,
            max_tokens=200,
            temperature=0.3  # Low temperature for consistent expected outputs
        )
        
        return expected_output.strip()
    
    def generate_base_query_from_document(self, document_content: str, category: str) -> str:
        """Generate a base query from document content for a specific category"""
        
        prompt = f"""Based on this document content, generate ONE clear question about {category}:

Document Content:
{document_content[:2000]}

Generate a specific question that can be answered from this document.
The question should be clear, focused, and related to {category}.

Question:"""
        
        base_query = self.ollama_client.generate(
            prompt=prompt,
            max_tokens=100,
            temperature=0.6
        )
        
        return base_query.strip()
