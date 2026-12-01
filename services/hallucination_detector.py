"""
Hallucination Detection Engine
Detects if AI outputs contain information not present in source context
"""

import logging
from typing import Dict, List
import re

logger = logging.getLogger(__name__)


class HallucinationDetector:
    """Detect hallucinated information in AI outputs"""
    
    def __init__(self):
        self.hallucination_keywords = [
            'approximately', 'around', 'about', 'roughly',
            'generally', 'typically', 'usually', 'often',
            'i think', 'i believe', 'in my opinion',
            'it seems', 'probably', 'might be', 'could be'
        ]
    
    def detect_hallucination(
        self, 
        output: str, 
        context: str
    ) -> Dict:
        """
        Detect if output contains hallucinated information
        
        Args:
            output: AI-generated response
            context: Original source context
            
        Returns:
            Dictionary with hallucination detection results
        """
        
        hallucination_score = 0.0
        hallucination_reasons = []
        
        # Check 1: Numerical hallucination
        numbers_check = self._check_numerical_hallucination(output, context)
        if numbers_check['hallucinated']:
            hallucination_score += 0.4
            hallucination_reasons.append(numbers_check['reason'])
        
        # Check 2: Entity hallucination
        entity_check = self._check_entity_hallucination(output, context)
        if entity_check['hallucinated']:
            hallucination_score += 0.3
            hallucination_reasons.append(entity_check['reason'])
        
        # Check 3: Uncertainty language
        uncertainty_check = self._check_uncertainty_language(output)
        if uncertainty_check['uncertain']:
            hallucination_score += 0.2
            hallucination_reasons.append(uncertainty_check['reason'])
        
        # Check 4: Context grounding
        grounding_check = self._check_context_grounding(output, context)
        if not grounding_check['grounded']:
            hallucination_score += 0.1
            hallucination_reasons.append(grounding_check['reason'])
        
        hallucination_detected = hallucination_score > 0.3  # Threshold 30%
        
        return {
            "hallucination_detected": hallucination_detected,
            "hallucination_score": round(hallucination_score, 2),
            "confidence": round(1.0 - hallucination_score, 2),
            "reasons": hallucination_reasons,
            "details": {
                "numerical_check": numbers_check,
                "entity_check": entity_check,
                "uncertainty_check": uncertainty_check,
                "grounding_check": grounding_check
            }
        }
    
    def _check_numerical_hallucination(self, output: str, context: str) -> Dict:
        """Check if numbers in output match context"""
        
        output_numbers = self._extract_numbers(output)
        context_numbers = self._extract_numbers(context)
        
        hallucinated_numbers = []
        for num in output_numbers:
            if num not in context_numbers:
                hallucinated_numbers.append(num)
        
        if hallucinated_numbers:
            return {
                "hallucinated": True,
                "reason": f"Numbers not in context: {', '.join(hallucinated_numbers)}",
                "hallucinated_values": hallucinated_numbers
            }
        
        return {
            "hallucinated": False,
            "reason": "All numbers match context"
        }
    
    def _check_entity_hallucination(self, output: str, context: str) -> Dict:
        """Check if key entities in output exist in context"""
        
        # Extract capitalized words (potential entities)
        output_entities = re.findall(r'\b[A-Z][a-z]+\b', output)
        context_lower = context.lower()
        
        hallucinated_entities = []
        for entity in output_entities:
            if entity.lower() not in context_lower:
                hallucinated_entities.append(entity)
        
        if hallucinated_entities and len(hallucinated_entities) > 2:
            return {
                "hallucinated": True,
                "reason": f"Entities not in context: {', '.join(hallucinated_entities)}",
                "hallucinated_entities": hallucinated_entities
            }
        
        return {
            "hallucinated": False,
            "reason": "Entities match context"
        }
    
    def _check_uncertainty_language(self, output: str) -> Dict:
        """Check for uncertainty/hedging language"""
        
        output_lower = output.lower()
        
        found_keywords = []
        for keyword in self.hallucination_keywords:
            if keyword in output_lower:
                found_keywords.append(keyword)
        
        if found_keywords:
            return {
                "uncertain": True,
                "reason": f"Uncertainty language detected: {', '.join(found_keywords)}",
                "keywords": found_keywords
            }
        
        return {
            "uncertain": False,
            "reason": "No uncertainty language"
        }
    
    def _check_context_grounding(self, output: str, context: str) -> Dict:
        """Check if output is grounded in context"""
        
        # Extract key terms from output
        output_terms = set(self._extract_key_terms(output))
        context_terms = set(self._extract_key_terms(context))
        
        if not output_terms:
            return {
                "grounded": True,
                "reason": "Output too short to check"
            }
        
        # Calculate overlap
        overlap = output_terms.intersection(context_terms)
        grounding_ratio = len(overlap) / len(output_terms) if output_terms else 0
        
        if grounding_ratio < 0.3:  # Less than 30% overlap
            return {
                "grounded": False,
                "reason": f"Low context overlap: {int(grounding_ratio * 100)}%",
                "grounding_ratio": round(grounding_ratio, 2)
            }
        
        return {
            "grounded": True,
            "reason": f"Good context overlap: {int(grounding_ratio * 100)}%",
            "grounding_ratio": round(grounding_ratio, 2)
        }
    
    def _extract_numbers(self, text: str) -> List[str]:
        """Extract all numbers from text"""
        return re.findall(r'\b\d+(?:\.\d+)?\b', text)
    
    def _extract_key_terms(self, text: str) -> List[str]:
        """Extract key terms (nouns, important words)"""
        
        # Remove common stopwords
        stopwords = {'the', 'is', 'are', 'and', 'or', 'a', 'an', 'to', 'for', 
                    'of', 'in', 'on', 'at', 'by', 'with', 'from', 'as', 'be'}
        
        words = re.findall(r'\b[a-z]+\b', text.lower())
        key_terms = [w for w in words if w not in stopwords and len(w) > 3]
        
        return key_terms
    
    def validate_output(
        self, 
        output: str, 
        context: str
    ) -> tuple[bool, float, List[str]]:
        """
        Validate output against context
        
        Returns:
            (is_valid, confidence_score, reasons)
        """
        
        result = self.detect_hallucination(output, context)
        
        is_valid = not result['hallucination_detected']
        confidence = result['confidence']
        reasons = result['reasons'] if result['reasons'] else ["Output validated against context"]
        
        return is_valid, confidence, reasons
