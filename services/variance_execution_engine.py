"""
Variance Execution Engine
Executes all query variances and validates results
"""

import logging
from typing import List, Dict
from datetime import datetime

from services.ollama_client import OllamaClient
from services.advanced_variance_generator import AdvancedVarianceGenerator
from services.similarity_scorer import SimilarityScorer
from services.hallucination_detector import HallucinationDetector

logger = logging.getLogger(__name__)


class VarianceExecutionEngine:
    """Execute and validate query variances"""
    
    def __init__(self, ollama_client: OllamaClient):
        self.ollama_client = ollama_client
        self.variance_generator = AdvancedVarianceGenerator(ollama_client)
        self.similarity_scorer = SimilarityScorer()
        self.hallucination_detector = HallucinationDetector()
    
    def execute_variance_testing(
        self,
        base_query: str,
        retrieved_context: str,
        num_variances: int = 5
    ) -> Dict:
        """
        Execute complete variance testing pipeline
        
        Steps:
        1. Generate 5 query variances
        2. Execute each variance
        3. Compare actual vs expected outputs
        4. Calculate similarity scores
        5. Detect hallucinations
        6. Generate PASS/FAIL results
        
        Args:
            base_query: Original user question
            retrieved_context: RAG-retrieved context
            num_variances: Number of variances to test (default: 5)
            
        Returns:
            Complete variance testing report
        """
        
        logger.info(f"Starting variance testing for query: {base_query}")
        
        # Step 1: Generate variances
        variances = self.variance_generator.generate_query_variances(
            base_query=base_query,
            retrieved_context=retrieved_context,
            num_variances=num_variances
        )
        
        # Step 2: Execute each variance
        results = []
        pass_count = 0
        fail_count = 0
        
        for variance in variances:
            result = self._execute_single_variance(variance, retrieved_context)
            results.append(result)
            
            if result['final_result'] == 'PASS':
                pass_count += 1
            else:
                fail_count += 1
        
        # Calculate overall statistics
        overall_similarity = sum(r['similarity_score'] for r in results) / len(results)
        overall_confidence = sum(r['hallucination_confidence'] for r in results) / len(results)
        
        return {
            "test_id": f"VAR_TEST_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "base_query": base_query,
            "num_variances": num_variances,
            "timestamp": datetime.now().isoformat(),
            "variances": results,
            "summary": {
                "total_tests": len(results),
                "passed": pass_count,
                "failed": fail_count,
                "pass_rate": round(pass_count / len(results) * 100, 1),
                "overall_similarity": round(overall_similarity, 2),
                "overall_confidence": round(overall_confidence, 2)
            }
        }
    
    def _execute_single_variance(self, variance: Dict, context: str) -> Dict:
        """Execute a single variance and validate"""
        
        variance_id = variance['variance_id']
        variance_type = variance['variance_type']
        user_query = variance['user_query']
        expected_output = variance['expected_output']
        
        logger.info(f"Executing {variance_id}: {variance_type}")
        
        # Generate actual output
        actual_output = self._generate_actual_output(user_query, context)
        
        # Calculate similarity
        similarity_score, is_pass, similarity_metrics = self.similarity_scorer.compare_outputs(
            actual_output=actual_output,
            expected_output=expected_output
        )
        
        # Detect hallucination
        hallucination_result = self.hallucination_detector.detect_hallucination(
            output=actual_output,
            context=context
        )
        
        # Determine final result
        final_result = self._determine_final_result(
            similarity_is_pass=is_pass,
            hallucination_detected=hallucination_result['hallucination_detected'],
            similarity_score=similarity_score
        )
        
        return {
            "variance_id": variance_id,
            "variance_type": variance_type,
            "user_query": user_query,
            "retrieved_context": variance['retrieved_context'][:500] + "...",  # Truncate for response
            "expected_output": expected_output,
            "actual_output": actual_output,
            "similarity_score": similarity_score,
            "similarity_metrics": similarity_metrics,
            "hallucination_detected": hallucination_result['hallucination_detected'],
            "hallucination_score": hallucination_result['hallucination_score'],
            "hallucination_confidence": hallucination_result['confidence'],
            "hallucination_reasons": hallucination_result['reasons'],
            "final_result": final_result
        }
    
    def _generate_actual_output(self, query: str, context: str) -> str:
        """Generate actual AI output for a query"""
        
        prompt = f"""Based on the following context, answer the question concisely and accurately.
Use ONLY information from the provided context. Do not add any external knowledge.

Context:
{context}

Question: {query}

Answer:"""
        
        actual_output = self.ollama_client.generate(
            prompt=prompt,
            max_tokens=200,
            temperature=0.5
        )
        
        return actual_output.strip()
    
    def _determine_final_result(
        self, 
        similarity_is_pass: bool,
        hallucination_detected: bool,
        similarity_score: float
    ) -> str:
        """Determine final PASS/FAIL result"""
        
        # PASS conditions:
        # 1. Similarity score passes threshold
        # 2. No hallucination detected
        # 3. Similarity score above 0.70 (even if threshold is lower)
        
        if similarity_is_pass and not hallucination_detected:
            return "PASS"
        elif similarity_score >= 0.70 and not hallucination_detected:
            return "PASS"
        elif hallucination_detected:
            return "FAIL - Hallucination Detected"
        else:
            return "FAIL - Low Similarity"
    
    def execute_from_document(
        self,
        document_content: str,
        category: str,
        num_variances: int = 5
    ) -> Dict:
        """
        Execute variance testing starting from document content
        
        Args:
            document_content: Source document text
            category: Test category (e.g., "annual leave", "password validation")
            num_variances: Number of variances to test
            
        Returns:
            Complete variance testing report
        """
        
        # Generate base query from document
        base_query = self.variance_generator.generate_base_query_from_document(
            document_content=document_content,
            category=category
        )
        
        # Use document content as context
        retrieved_context = document_content[:2000]  # Limit context size
        
        # Execute variance testing
        return self.execute_variance_testing(
            base_query=base_query,
            retrieved_context=retrieved_context,
            num_variances=num_variances
        )
