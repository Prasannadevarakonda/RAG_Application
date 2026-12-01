"""
Similarity Scoring Engine
Calculates semantic similarity between actual and expected outputs
Uses multiple scoring methods for robust validation
"""

import logging
from typing import Dict, Tuple
import re

logger = logging.getLogger(__name__)


class SimilarityScorer:
    """Calculate similarity scores between actual and expected outputs"""
    
    def __init__(self):
        self.similarity_threshold = 0.80  # 80% similarity for PASS
    
    def calculate_similarity(
        self, 
        actual_output: str, 
        expected_output: str
    ) -> Dict:
        """
        Calculate comprehensive similarity score
        
        Args:
            actual_output: AI-generated response
            expected_output: Expected response
            
        Returns:
            Dictionary with similarity metrics
        """
        
        # Normalize texts
        actual_norm = self._normalize_text(actual_output)
        expected_norm = self._normalize_text(expected_output)
        
        # Calculate multiple similarity metrics
        token_similarity = self._token_similarity(actual_norm, expected_norm)
        semantic_similarity = self._semantic_similarity(actual_output, expected_output)
        numerical_similarity = self._numerical_similarity(actual_output, expected_output)
        
        # Weighted average
        overall_similarity = (
            token_similarity * 0.4 + 
            semantic_similarity * 0.4 + 
            numerical_similarity * 0.2
        )
        
        return {
            "overall_similarity": round(overall_similarity, 2),
            "token_similarity": round(token_similarity, 2),
            "semantic_similarity": round(semantic_similarity, 2),
            "numerical_similarity": round(numerical_similarity, 2),
            "pass_threshold": self.similarity_threshold,
            "is_pass": overall_similarity >= self.similarity_threshold
        }
    
    def _normalize_text(self, text: str) -> str:
        """Normalize text for comparison"""
        # Convert to lowercase
        text = text.lower()
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove punctuation at the end
        text = text.strip(' .,!?;:')
        return text
    
    def _token_similarity(self, text1: str, text2: str) -> float:
        """Calculate token-based similarity (Jaccard similarity)"""
        
        if not text1 or not text2:
            return 0.0
        
        # Tokenize
        tokens1 = set(text1.split())
        tokens2 = set(text2.split())
        
        # Jaccard similarity
        intersection = tokens1.intersection(tokens2)
        union = tokens1.union(tokens2)
        
        if not union:
            return 0.0
        
        similarity = len(intersection) / len(union)
        return min(similarity, 1.0)
    
    def _semantic_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate semantic similarity
        This is a simplified version - in production, use sentence transformers
        """
        
        # Extract key entities and numbers
        entities1 = self._extract_key_entities(text1)
        entities2 = self._extract_key_entities(text2)
        
        if not entities1 or not entities2:
            return self._token_similarity(text1.lower(), text2.lower())
        
        # Compare key entities
        matching = sum(1 for e in entities1 if e in entities2)
        total = max(len(entities1), len(entities2))
        
        return matching / total if total > 0 else 0.0
    
    def _numerical_similarity(self, text1: str, text2: str) -> float:
        """Check if numerical values match"""
        
        # Extract numbers
        numbers1 = re.findall(r'\d+\.?\d*', text1)
        numbers2 = re.findall(r'\d+\.?\d*', text2)
        
        if not numbers1 and not numbers2:
            return 1.0  # No numbers to compare
        
        if not numbers1 or not numbers2:
            return 0.5  # One has numbers, other doesn't
        
        # Check if key numbers match
        numbers1 = set(numbers1)
        numbers2 = set(numbers2)
        
        if numbers1 == numbers2:
            return 1.0
        
        # Partial match
        intersection = numbers1.intersection(numbers2)
        union = numbers1.union(numbers2)
        
        return len(intersection) / len(union) if union else 0.5
    
    def _extract_key_entities(self, text: str) -> set:
        """Extract key entities from text"""
        
        # Simple entity extraction - in production use NER
        # Extract:
        # - Numbers with units (24 days, 15 characters, etc.)
        # - Key nouns (employees, leave, password, etc.)
        
        entities = set()
        
        # Extract number+word patterns
        patterns = re.findall(r'\d+\s*[a-zA-Z]+', text.lower())
        entities.update(patterns)
        
        # Extract common key words
        keywords = ['employee', 'permanent', 'annual', 'leave', 'day', 
                   'year', 'paid', 'full-time', 'staff', 'password',
                   'character', 'minimum', 'maximum', 'required']
        
        words = text.lower().split()
        for keyword in keywords:
            if keyword in words:
                entities.add(keyword)
        
        return entities
    
    def compare_outputs(
        self, 
        actual_output: str, 
        expected_output: str
    ) -> Tuple[float, bool, Dict]:
        """
        Compare actual vs expected output
        
        Returns:
            (similarity_score, is_pass, detailed_metrics)
        """
        
        metrics = self.calculate_similarity(actual_output, expected_output)
        similarity_score = metrics['overall_similarity']
        is_pass = metrics['is_pass']
        
        return similarity_score, is_pass, metrics
