"""
Test Executor
Executes RAG test cases using Ollama and retrieval systems
"""

from typing import Dict, Any, List, Optional
import time
from datetime import datetime
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.ollama_client import get_ollama_client, OllamaClient
from services.prompt_builder import PromptBuilder


class TestExecutor:
    """
    Executes individual RAG test cases
    Handles retrieval, LLM querying, and result collection
    """
    
    def __init__(self, model: str = "llama3"):
        """
        Initialize test executor
        
        Args:
            model: Ollama model to use for execution
        """
        self.llm = get_ollama_client(model)
        self.prompt_builder = PromptBuilder()
        self.execution_history = []
    
    def execute(self, test_case: Dict[str, Any], 
                retrieval_context: Optional[str] = None) -> Dict[str, Any]:
        """
        Execute a single test case with variance support
        
        ENTERPRISE TESTING: Executes all variances of a test case
        - One test case → Multiple variance queries → Multiple outputs
        - Each variance gets individual execution and evaluation
        
        Args:
            test_case: Test case dictionary with variances array
            retrieval_context: Pre-retrieved context (optional)
            
        Returns:
            Execution result dictionary with variance results
        """
        start_time = time.time()
        
        try:
            # Check if test case has variances (new format)
            variances = test_case.get('variances', [])
            
            if not variances:
                # Fallback: Legacy single-query format
                return self._execute_legacy(test_case, retrieval_context)
            
            # 🎯 VARIANCE EXECUTION - Execute each variance
            variance_results = []
            total_variances = len(variances)
            passed_variances = 0
            
            print(f"[EXEC] Executing {total_variances} variances for {test_case.get('test_id', 'UNKNOWN')}")
            
            for variance in variances:
                variance_result = self._execute_variance(
                    test_case=test_case,
                    variance=variance,
                    retrieval_context=retrieval_context
                )
                
                variance_results.append(variance_result)
                
                if variance_result.get('status') == 'passed':
                    passed_variances += 1
            
            # Calculate aggregate metrics
            execution_time = time.time() - start_time
            pass_rate = (passed_variances / total_variances * 100) if total_variances > 0 else 0
            
            # Determine overall test status
            if pass_rate >= 80:  # 80% threshold for pass
                overall_status = "passed"
            elif pass_rate >= 50:
                overall_status = "partial"
            else:
                overall_status = "failed"
            
            # Build aggregate result
            result = {
                "test_id": test_case.get("test_id", "UNKNOWN"),
                "test_case": test_case.get("test_scenario", test_case.get("description", "Unnamed Test")),
                "status": overall_status,
                "variance_execution": True,
                "variances": variance_results,
                "variance_count": total_variances,
                "passed_variances": passed_variances,
                "failed_variances": total_variances - passed_variances,
                "pass_rate": round(pass_rate, 2),
                "execution_time_seconds": round(execution_time, 2),
                "timestamp": datetime.now().isoformat(),
                "metadata": {
                    "model": self.llm.model,
                    "test_type": test_case.get("test_type", "Unknown"),
                    "category": test_case.get("category", "Unknown"),
                    "execution_mode": "variance_based"
                }
            }
            
            # Store in history
            self.execution_history.append(result)
            
            print(f"[EXEC] ✅ Completed: {passed_variances}/{total_variances} variances passed ({pass_rate:.0f}%)")
            
            return result
        
        except Exception as e:
            return {
                "test_id": test_case.get("test_id", "UNKNOWN"),
                "test_case": test_case.get("description", "Unknown"),
                "status": "error",
                "error": str(e),
                "execution_time_seconds": time.time() - start_time,
                "timestamp": datetime.now().isoformat()
            }
    
    def _execute_variance(self, 
                         test_case: Dict[str, Any],
                         variance: Dict[str, Any],
                         retrieval_context: Optional[str] = None) -> Dict[str, Any]:
        """
        Execute a single variance query
        
        Args:
            test_case: Parent test case
            variance: Variance dictionary with query and expected_output
            retrieval_context: Pre-retrieved context
            
        Returns:
            Variance execution result
        """
        variance_start = time.time()
        
        try:
            query = variance['query']
            
            # If no context provided, simulate retrieval
            if retrieval_context is None:
                retrieval_context = self._simulate_retrieval(test_case)
            
            # Build execution prompt for this variance
            prompt = self.prompt_builder.build_test_execution_prompt(
                test_case=test_case,
                retrieved_context=retrieval_context,
                query=query
            )
            
            # Execute variance query using LLM
            response = self.llm.generate(prompt, temperature=0.3, timeout=60)
            
            # Calculate similarity score (basic semantic match)
            expected = variance.get('expected_output', '')
            similarity_score = self._calculate_similarity(response, expected)
            
            # Determine pass/fail (threshold: 0.7)
            variance_status = "passed" if similarity_score >= 0.7 else "failed"
            
            variance_time = time.time() - variance_start
            
            return {
                "variance_id": variance['variance_id'],
                "query": query,
                "expected_output": expected,
                "actual_output": response,
                "similarity_score": round(similarity_score, 3),
                "status": variance_status,
                "execution_time_seconds": round(variance_time, 2),
                "retrieval_context_length": len(retrieval_context)
            }
            
        except Exception as e:
            return {
                "variance_id": variance['variance_id'],
                "query": variance['query'],
                "status": "error",
                "error": str(e),
                "execution_time_seconds": time.time() - variance_start
            }
    
    def _calculate_similarity(self, actual: str, expected: str) -> float:
        """
        Calculate semantic similarity between actual and expected output
        
        Simple implementation - can be enhanced with embeddings
        
        Args:
            actual: Actual LLM output
            expected: Expected output
            
        Returns:
            Similarity score (0.0 to 1.0)
        """
        # Simple word overlap calculation
        actual_words = set(actual.lower().split())
        expected_words = set(expected.lower().split())
        
        if not expected_words:
            return 0.0
        
        overlap = len(actual_words.intersection(expected_words))
        similarity = overlap / len(expected_words)
        
        return min(similarity, 1.0)
    
    def _execute_legacy(self, test_case: Dict[str, Any], 
                       retrieval_context: Optional[str] = None) -> Dict[str, Any]:
        """
        Legacy execution for old format tests (backward compatibility)
        
        Args:
            test_case: Test case dictionary
            retrieval_context: Pre-retrieved context
            
        Returns:
            Execution result dictionary
        """
        start_time = time.time()
        
        try:
            # Extract query from test case
            query = self._extract_query(test_case)
            
            # If no context provided, simulate retrieval
            if retrieval_context is None:
                retrieval_context = self._simulate_retrieval(test_case)
            
            # Build execution prompt
            prompt = self.prompt_builder.build_test_execution_prompt(
                test_case=test_case,
                retrieved_context=retrieval_context,
                query=query
            )
            
            # Execute query using LLM
            response = self.llm.generate(prompt, temperature=0.3)
            
            # Calculate execution time
            execution_time = time.time() - start_time
            
            # Build result
            result = {
                "test_id": test_case.get("test_id", "UNKNOWN"),
                "test_case": test_case.get("title", test_case.get("name", "Unnamed Test")),
                "status": "executed",
                "query": query,
                "response": response,
                "expected_result": test_case.get("expected_result", ""),
                "execution_time_seconds": round(execution_time, 2),
                "timestamp": datetime.now().isoformat(),
                "retrieval_context_length": len(retrieval_context),
                "metadata": {
                    "model": self.llm.model,
                    "test_type": test_case.get("test_type", "Unknown"),
                    "category": test_case.get("category", "Unknown")
                }
            }
            
            # Store in history
            self.execution_history.append(result)
            
            return result
        
        except Exception as e:
            return {
                "test_id": test_case.get("test_id", "UNKNOWN"),
                "test_case": test_case.get("title", "Unknown"),
                "status": "failed",
                "error": str(e),
                "execution_time_seconds": time.time() - start_time,
                "timestamp": datetime.now().isoformat()
            }
    
    def _execute_legacy(self, test_case: Dict[str, Any], 
                       retrieval_context: Optional[str] = None) -> Dict[str, Any]:
        """
        Legacy execution for old format tests (backward compatibility)
        
        Args:
            test_case: Test case dictionary
            retrieval_context: Pre-retrieved context
            
        Returns:
            Execution result dictionary
        """
        start_time = time.time()
        
        try:
            # Extract query from test case
            query = self._extract_query(test_case)
            
            # If no context provided, simulate retrieval
            if retrieval_context is None:
                retrieval_context = self._simulate_retrieval(test_case)
            
            # Build execution prompt
            prompt = self.prompt_builder.build_test_execution_prompt(
                test_case=test_case,
                retrieved_context=retrieval_context,
                query=query
            )
            
            # Execute query using LLM
            response = self.llm.generate(prompt, temperature=0.3)
            
            # Calculate execution time
            execution_time = time.time() - start_time
            
            # Build result
            result = {
                "test_id": test_case.get("test_id", "UNKNOWN"),
                "test_case": test_case.get("title", test_case.get("name", "Unnamed Test")),
                "status": "executed",
                "query": query,
                "response": response,
                "expected_result": test_case.get("expected_result", ""),
                "execution_time_seconds": round(execution_time, 2),
                "timestamp": datetime.now().isoformat(),
                "retrieval_context_length": len(retrieval_context),
                "metadata": {
                    "model": self.llm.model,
                    "test_type": test_case.get("test_type", "Unknown"),
                    "category": test_case.get("category", "Unknown"),
                    "execution_mode": "legacy"
                }
            }
            
            # Store in history
            self.execution_history.append(result)
            
            return result
        
        except Exception as e:
            return {
                "test_id": test_case.get("test_id", "UNKNOWN"),
                "test_case": test_case.get("title", "Unknown"),
                "status": "failed",
                "error": str(e),
                "execution_time_seconds": time.time() - start_time,
                "timestamp": datetime.now().isoformat()
            }
    
    def execute_batch(self, test_cases: List[Dict[str, Any]], 
                     parallel: bool = False, max_workers: int = 2) -> List[Dict[str, Any]]:
        """
        Execute multiple test cases (CPU-optimized)
        
        Args:
            test_cases: List of test case dictionaries
            parallel: Enable parallel execution (not recommended for CPU-only systems)
            max_workers: Maximum parallel workers (default: 2 for Intel UHD Graphics)
            
        Returns:
            List of execution results
        """
        if parallel:
            from concurrent.futures import ThreadPoolExecutor, as_completed
            
            results = []
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                # Submit all tasks
                future_to_test = {
                    executor.submit(self.execute, test_case): test_case 
                    for test_case in test_cases
                }
                
                # Collect results as they complete
                for future in as_completed(future_to_test):
                    test_case = future_to_test[future]
                    try:
                        result = future.result()
                        results.append(result)
                    except Exception as e:
                        results.append({
                            "test_id": test_case.get("test_id", "UNKNOWN"),
                            "status": "failed",
                            "error": f"Execution exception: {str(e)}"
                        })
            
            return results
        else:
            # Sequential execution
            return [self.execute(test_case) for test_case in test_cases]
    
    def _extract_query(self, test_case: Dict[str, Any]) -> str:
        """
        Extract query from test case
        
        Args:
            test_case: Test case dictionary
            
        Returns:
            Query string
        """
        # Try different possible fields
        if "test_data" in test_case and isinstance(test_case["test_data"], dict):
            query = test_case["test_data"].get("input_query", "")
            if query:
                return query
        
        # Try sample_data
        if "sample_data" in test_case:
            sample_data = test_case["sample_data"]
            if isinstance(sample_data, str):
                return sample_data
            elif isinstance(sample_data, dict):
                return sample_data.get("query", sample_data.get("input", ""))
        
        # Fallback: use test description or title
        return test_case.get("description", test_case.get("title", "Test query"))
    
    def _simulate_retrieval(self, test_case: Dict[str, Any]) -> str:
        """
        Simulate document retrieval (placeholder)
        In production, this would connect to vector DB or search engine
        
        Args:
            test_case: Test case dictionary
            
        Returns:
            Simulated retrieved context
        """
        # In production, implement actual retrieval logic here
        source_file = test_case.get("source_file", "document.txt")
        category = test_case.get("category", "General")
        
        return f"""[Retrieved Context from {source_file}]

This is simulated retrieval context for testing purposes.
Category: {category}

In a production RAG system, this would contain:
1. Relevant document chunks from vector database
2. Metadata about the documents
3. Relevance scores

For now, this serves as a placeholder to test the execution flow.
"""
    
    def get_execution_summary(self) -> Dict[str, Any]:
        """
        Get summary of all executions
        
        Returns:
            Summary statistics
        """
        if not self.execution_history:
            return {
                "total_executed": 0,
                "message": "No tests executed yet"
            }
        
        total = len(self.execution_history)
        successful = len([r for r in self.execution_history if r.get("status") == "executed"])
        failed = len([r for r in self.execution_history if r.get("status") == "failed"])
        
        avg_time = sum(
            r.get("execution_time_seconds", 0) 
            for r in self.execution_history
        ) / total if total > 0 else 0
        
        return {
            "total_executed": total,
            "successful": successful,
            "failed": failed,
            "success_rate": f"{(successful / total * 100):.1f}%" if total > 0 else "0%",
            "average_execution_time_seconds": round(avg_time, 2),
            "model_used": self.llm.model
        }
    
    def clear_history(self):
        """Clear execution history"""
        self.execution_history = []


class RetrievalSimulator:
    """
    Simulates document retrieval for testing
    Replace with actual vector DB integration in production
    """
    
    def __init__(self, documents: List[Dict[str, str]] = None):
        """
        Initialize retrieval simulator
        
        Args:
            documents: List of document dictionaries with 'name' and 'content'
        """
        self.documents = documents or []
    
    def retrieve(self, query: str, top_k: int = 3) -> str:
        """
        Simulate retrieval by keyword matching
        
        Args:
            query: Search query
            top_k: Number of documents to retrieve
            
        Returns:
            Concatenated retrieved context
        """
        # Simple keyword-based retrieval (replace with vector search in production)
        query_lower = query.lower()
        
        scored_docs = []
        for doc in self.documents:
            content = doc.get("content", "")
            score = sum(1 for word in query_lower.split() if word in content.lower())
            if score > 0:
                scored_docs.append((score, doc))
        
        # Sort by score and take top_k
        scored_docs.sort(reverse=True, key=lambda x: x[0])
        top_docs = scored_docs[:top_k]
        
        # Build context
        context_parts = []
        for score, doc in top_docs:
            context_parts.append(f"[Document: {doc.get('name', 'Unknown')}]\n{doc.get('content', '')}\n")
        
        return "\n---\n".join(context_parts) if context_parts else "[No relevant documents found]"
    
    def add_document(self, name: str, content: str):
        """Add a document to the retrieval index"""
        self.documents.append({"name": name, "content": content})


# Singleton instance
_executor_instance: Optional[TestExecutor] = None


def get_test_executor(model: str = "llama3") -> TestExecutor:
    """
    Get singleton test executor instance
    
    Args:
        model: Ollama model to use
        
    Returns:
        TestExecutor instance
    """
    global _executor_instance
    
    if _executor_instance is None:
        _executor_instance = TestExecutor(model=model)
    
    return _executor_instance
