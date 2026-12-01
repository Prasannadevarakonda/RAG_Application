"""
Test Evaluator
Evaluates RAG test execution results using multiple metrics
"""

from typing import Dict, Any, List, Optional
import re
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.ollama_client import get_ollama_client
from services.prompt_builder import PromptBuilder


class Evaluator:
    """
    Evaluates test execution results using multiple methods:
    1. Semantic similarity
    2. LLM-based evaluation
    3. Keyword matching
    4. Custom metrics
    """
    
    def __init__(self, use_llm: bool = True, model: str = "llama3"):
        """
        Initialize evaluator
        
        Args:
            use_llm: Use LLM for evaluation (recommended)
            model: Model to use for LLM-based evaluation
        """
        self.use_llm = use_llm
        self.llm = get_ollama_client(model) if use_llm else None
        self.prompt_builder = PromptBuilder()
        
        # Try to import sentence-transformers for semantic similarity
        self.semantic_model = None
        try:
            from sentence_transformers import SentenceTransformer
            self.semantic_model = SentenceTransformer('all-MiniLM-L6-v2')
        except ImportError:
            print("[WARNING] sentence-transformers not installed. Semantic similarity disabled.")
            print("Install with: pip install sentence-transformers")
    
    def evaluate(self, execution_result: Dict[str, Any], 
                 use_semantic: bool = True) -> Dict[str, Any]:
        """
        Evaluate a test execution result
        
        Args:
            execution_result: Result from test execution
            use_semantic: Use semantic similarity (requires sentence-transformers)
            
        Returns:
            Evaluation result dictionary
        """
        query = execution_result.get("query", "")
        expected = execution_result.get("expected_result", "")
        actual = execution_result.get("response", "")
        retrieved_docs = execution_result.get("metadata", {}).get("retrieved_docs", [])
        
        # Initialize evaluation result
        evaluation = {
            "test_id": execution_result.get("test_id", "UNKNOWN"),
            "pass": False,
            "score": 0.0,
            "metrics": {},
            "reasoning": "",
            "issues": []
        }
        
        # Method 1: LLM-based evaluation (most comprehensive)
        if self.use_llm and self.llm:
            llm_eval = self._evaluate_with_llm(query, expected, actual, retrieved_docs)
            evaluation.update(llm_eval)
        
        # Method 2: Semantic similarity (if available)
        if use_semantic and self.semantic_model and expected and actual:
            semantic_score = self.semantic_similarity(expected, actual)
            evaluation["metrics"]["semantic_similarity"] = round(semantic_score, 3)
            
            # Update overall score
            if not evaluation["score"]:
                evaluation["score"] = semantic_score * 100
        
        # Method 3: Keyword matching (fallback)
        keyword_score = self._keyword_match_score(expected, actual)
        evaluation["metrics"]["keyword_match"] = round(keyword_score, 3)
        
        # Determine pass/fail
        if not evaluation["pass"]:
            # Fallback logic if LLM evaluation not used
            threshold = 0.7
            final_score = evaluation.get("score", 0) / 100
            evaluation["pass"] = final_score >= threshold
        
        # Add execution metadata
        evaluation["execution_time"] = execution_result.get("execution_time_seconds", 0)
        evaluation["test_type"] = execution_result.get("metadata", {}).get("test_type", "Unknown")
        
        return evaluation
    
    def semantic_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate semantic similarity between two texts
        
        Args:
            text1: First text
            text2: Second text
            
        Returns:
            Similarity score (0-1)
        """
        if not self.semantic_model:
            return 0.0
        
        try:
            from sklearn.metrics.pairwise import cosine_similarity
            
            emb1 = self.semantic_model.encode([text1])
            emb2 = self.semantic_model.encode([text2])
            
            similarity = cosine_similarity(emb1, emb2)[0][0]
            return float(similarity)
        except ImportError:
            print("[WARNING] scikit-learn not installed. Cannot compute cosine similarity.")
            return 0.0
        except Exception as e:
            print(f"[ERROR] Semantic similarity calculation failed: {e}")
            return 0.0
    
    def _evaluate_with_llm(self, query: str, expected: str, actual: str, 
                          retrieved_docs: List[str]) -> Dict[str, Any]:
        """
        Evaluate using LLM
        
        Args:
            query: Original query
            expected: Expected answer
            actual: Actual answer
            retrieved_docs: Retrieved document names
            
        Returns:
            LLM evaluation result
        """
        try:
            prompt = self.prompt_builder.build_evaluation_prompt(
                query=query,
                expected_answer=expected,
                actual_answer=actual,
                retrieved_docs=retrieved_docs
            )
            
            response = self.llm.generate_structured(prompt, temperature=0.2)
            
            # Parse response
            if isinstance(response, dict) and "error" not in response:
                return {
                    "pass": response.get("pass", False),
                    "score": response.get("score", 0),
                    "metrics": response.get("evaluation", {}),
                    "reasoning": response.get("reasoning", ""),
                    "issues": response.get("issues", [])
                }
            else:
                # Fallback if LLM response parsing failed
                return {
                    "pass": False,
                    "score": 0,
                    "reasoning": "LLM evaluation parsing failed",
                    "issues": ["Failed to parse LLM evaluation response"]
                }
        
        except Exception as e:
            return {
                "pass": False,
                "score": 0,
                "reasoning": f"LLM evaluation error: {str(e)}",
                "issues": [str(e)]
            }
    
    def _keyword_match_score(self, expected: str, actual: str) -> float:
        """
        Calculate keyword matching score
        
        Args:
            expected: Expected text
            actual: Actual text
            
        Returns:
            Match score (0-1)
        """
        if not expected or not actual:
            return 0.0
        
        # Extract keywords (simple approach)
        expected_words = set(re.findall(r'\w+', expected.lower()))
        actual_words = set(re.findall(r'\w+', actual.lower()))
        
        # Remove common stopwords
        stopwords = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
        expected_words -= stopwords
        actual_words -= stopwords
        
        if not expected_words:
            return 0.0
        
        # Calculate intersection
        intersection = expected_words & actual_words
        score = len(intersection) / len(expected_words)
        
        return score
    
    def evaluate_batch(self, execution_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Evaluate multiple test results
        
        Args:
            execution_results: List of execution results
            
        Returns:
            Batch evaluation summary
        """
        evaluations = []
        
        for result in execution_results:
            if result.get("status") == "executed":
                eval_result = self.evaluate(result)
                evaluations.append(eval_result)
            else:
                # Mark failed executions
                evaluations.append({
                    "test_id": result.get("test_id", "UNKNOWN"),
                    "pass": False,
                    "score": 0,
                    "reasoning": f"Execution failed: {result.get('error', 'Unknown error')}"
                })
        
        # Calculate summary statistics
        total = len(evaluations)
        passed = len([e for e in evaluations if e.get("pass", False)])
        failed = total - passed
        
        avg_score = sum(e.get("score", 0) for e in evaluations) / total if total > 0 else 0
        
        return {
            "total_tests": total,
            "passed": passed,
            "failed": failed,
            "pass_rate": f"{(passed / total * 100):.1f}%" if total > 0 else "0%",
            "average_score": round(avg_score, 2),
            "evaluations": evaluations
        }
    
    def generate_report(self, evaluation_results: Dict[str, Any]) -> str:
        """
        Generate human-readable evaluation report
        
        Args:
            evaluation_results: Batch evaluation results
            
        Returns:
            Formatted report string
        """
        report_lines = [
            "=" * 80,
            "RAG TEST EVALUATION REPORT",
            "=" * 80,
            "",
            f"Total Tests: {evaluation_results['total_tests']}",
            f"Passed: {evaluation_results['passed']}",
            f"Failed: {evaluation_results['failed']}",
            f"Pass Rate: {evaluation_results['pass_rate']}",
            f"Average Score: {evaluation_results['average_score']}/100",
            "",
            "=" * 80,
            "INDIVIDUAL TEST RESULTS",
            "=" * 80,
            ""
        ]
        
        for eval_result in evaluation_results.get("evaluations", []):
            status = "✅ PASS" if eval_result.get("pass", False) else "❌ FAIL"
            test_id = eval_result.get("test_id", "UNKNOWN")
            score = eval_result.get("score", 0)
            reasoning = eval_result.get("reasoning", "No reasoning provided")
            
            report_lines.extend([
                f"Test ID: {test_id}",
                f"Status: {status}",
                f"Score: {score}/100",
                f"Reasoning: {reasoning}",
                ""
            ])
        
        return "\n".join(report_lines)


class MetricsCalculator:
    """
    Calculates RAG-specific metrics
    """
    
    @staticmethod
    def calculate_retrieval_precision(retrieved_docs: List[str], 
                                     expected_docs: List[str]) -> float:
        """
        Calculate retrieval precision
        
        Args:
            retrieved_docs: List of retrieved document names
            expected_docs: List of expected relevant documents
            
        Returns:
            Precision score (0-1)
        """
        if not retrieved_docs:
            return 0.0
        
        retrieved_set = set(retrieved_docs)
        expected_set = set(expected_docs)
        
        true_positives = len(retrieved_set & expected_set)
        precision = true_positives / len(retrieved_docs)
        
        return precision
    
    @staticmethod
    def calculate_retrieval_recall(retrieved_docs: List[str], 
                                   expected_docs: List[str]) -> float:
        """
        Calculate retrieval recall
        
        Args:
            retrieved_docs: List of retrieved document names
            expected_docs: List of expected relevant documents
            
        Returns:
            Recall score (0-1)
        """
        if not expected_docs:
            return 1.0  # No expected docs means recall is perfect
        
        retrieved_set = set(retrieved_docs)
        expected_set = set(expected_docs)
        
        true_positives = len(retrieved_set & expected_set)
        recall = true_positives / len(expected_docs)
        
        return recall
    
    @staticmethod
    def calculate_f1_score(precision: float, recall: float) -> float:
        """
        Calculate F1 score from precision and recall
        
        Args:
            precision: Precision score
            recall: Recall score
            
        Returns:
            F1 score (0-1)
        """
        if precision + recall == 0:
            return 0.0
        
        f1 = 2 * (precision * recall) / (precision + recall)
        return f1


# Singleton instance
_evaluator_instance: Optional[Evaluator] = None


def get_evaluator(use_llm: bool = True, model: str = "llama3") -> Evaluator:
    """
    Get singleton evaluator instance
    
    Args:
        use_llm: Use LLM for evaluation
        model: Model to use
        
    Returns:
        Evaluator instance
    """
    global _evaluator_instance
    
    if _evaluator_instance is None:
        _evaluator_instance = Evaluator(use_llm=use_llm, model=model)
    
    return _evaluator_instance
