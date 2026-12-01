"""
Prompt Builder Service
Constructs optimized prompts for Ollama-based test generation and execution
"""

from typing import Dict, Any, List, Optional
import json


class PromptBuilder:
    """
    Builds structured prompts for different test generation scenarios
    Follows best practices for LLM prompting
    """
    
    @staticmethod
    def build_test_generation_prompt(
        file_content: str,
        category: str,
        file_name: str = "",
        additional_context: str = "",
        test_types: List[str] = None
    ) -> str:
        """
        Build prompt for test case generation from file content
        
        Args:
            file_content: Content of the source file
            category: Test category (e.g., Retrieval Accuracy, Security)
            file_name: Name of the source file
            additional_context: User's additional requirements
            test_types: List of test types (Positive, Negative, Boundary)
            
        Returns:
            Formatted prompt string
        """
        test_types = test_types or ["Positive", "Negative"]
        
        prompt = f"""You are an expert QA engineer specialized in test case generation.

TASK: Generate detailed, executable test cases for a RAG (Retrieval-Augmented Generation) system.

SOURCE FILE: {file_name if file_name else "Document"}
CATEGORY: {category}
TEST TYPES REQUIRED: {', '.join(test_types)}

DOCUMENT CONTENT:
```
{file_content[:3000]}
```

{f"ADDITIONAL REQUIREMENTS: {additional_context}" if additional_context else ""}

GENERATION RULES:
1. Generate ONLY test cases directly related to the document content
2. Each test case must be specific and executable
3. DO NOT hallucinate or invent information not in the document
4. Include both {' and '.join(test_types)} test scenarios
5. Focus on testing the RAG system's ability to retrieve and use this document correctly
6. Test cases should validate retrieval accuracy, context relevance, and response quality

OUTPUT FORMAT (strict JSON):
{{
    "test_cases": [
        {{
            "test_id": "TC-001",
            "test_type": "Positive",
            "title": "Verify correct retrieval for [specific concept from document]",
            "objective": "Test that RAG system retrieves relevant information about [specific topic]",
            "test_steps": [
                "Query: [specific query related to document content]",
                "Verify retrieved documents contain [specific information]",
                "Validate response accuracy"
            ],
            "expected_result": "System retrieves document and generates accurate response about [specific topic]",
            "test_data": {{
                "input_query": "[specific query]",
                "expected_documents": ["{file_name}"],
                "expected_answer_keywords": ["keyword1", "keyword2"]
            }},
            "priority": "High"
        }}
    ]
}}

Generate {len(test_types) * 3} test cases ({3} per test type).
Ensure all test cases are grounded in the actual document content provided above.
"""
        return prompt
    
    @staticmethod
    def build_checklist_based_generation_prompt(
        file_content: str,
        category: str,
        checklist_items: List[Dict[str, str]],
        file_name: str = "",
        source_type: str = "SharePoint"
    ) -> str:
        """
        Build prompt for checklist-based test generation (Integrated flow)
        
        Args:
            file_content: Content of the source file
            category: Test category
            checklist_items: List of checklist validation items
            file_name: Name of the source file
            source_type: Type of data source (SharePoint, Jira, etc.)
            
        Returns:
            Formatted prompt string
        """
        checklist_text = "\n".join([
            f"{i+1}. {item.get('item', '')} - {item.get('validation', '')}"
            for i, item in enumerate(checklist_items)
        ])
        
        prompt = f"""You are an expert QA engineer for RAG systems.

TASK: Generate test cases that validate specific checklist items for a RAG system using {source_type} as a data source.

SOURCE: {source_type} → {file_name}
CATEGORY: {category}

DOCUMENT CONTENT:
```
{file_content[:2500]}
```

VALIDATION CHECKLIST (Generate ONE test case per item):
{checklist_text}

GENERATION RULES:
1. Generate exactly ONE test case for EACH checklist item above
2. Each test validates a specific checklist requirement
3. Test cases must be executable and measurable
4. Use actual content from the document provided
5. Test format: Positive, Negative, or Boundary (choose appropriate type)
6. Include specific test data and expected results

OUTPUT FORMAT (strict JSON):
{{
    "test_cases": [
        {{
            "test_id": "TC-CHK-001",
            "checklist_reference": "Checklist item being validated",
            "test_type": "Positive|Negative|Boundary",
            "test_item": "Brief description of what's being tested",
            "description": "Detailed test case description",
            "test_scenario": "Scenario context for this test",
            "test_steps": [
                "Step 1: [action]",
                "Step 2: [action]",
                "Step 3: [verification]"
            ],
            "sample_data": "Specific input data or query",
            "expected_result": "Expected outcome",
            "priority": "High|Medium|Low",
            "source_file": "{file_name}"
        }}
    ]
}}

Generate {len(checklist_items)} test cases, one for each checklist item.
"""
        return prompt
    
    @staticmethod
    def build_test_execution_prompt(
        test_case: Dict[str, Any],
        retrieved_context: str,
        query: str
    ) -> str:
        """
        Build prompt for test execution (RAG query answering)
        
        Args:
            test_case: Test case dictionary
            retrieved_context: Context retrieved from vector DB/documents
            query: User's query
            
        Returns:
            Formatted prompt string
        """
        prompt = f"""You are an AI assistant in a RAG (Retrieval-Augmented Generation) system.

Your task is to answer the user's question using ONLY the provided context.

RETRIEVED CONTEXT:
```
{retrieved_context}
```

USER QUESTION:
{query}

INSTRUCTIONS:
1. Answer the question using ONLY information from the context above
2. If the context doesn't contain relevant information, say "I don't have enough information to answer this question."
3. Be concise and accurate
4. Cite specific parts of the context when possible
5. Do not hallucinate or add information not in the context

ANSWER:"""
        return prompt
    
    @staticmethod
    def build_evaluation_prompt(
        query: str,
        expected_answer: str,
        actual_answer: str,
        retrieved_docs: List[str]
    ) -> str:
        """
        Build prompt for test result evaluation
        
        Args:
            query: Original query
            expected_answer: Expected response
            actual_answer: Actual system response
            retrieved_docs: List of retrieved document names
            
        Returns:
            Formatted prompt string
        """
        docs_text = "\n".join([f"- {doc}" for doc in retrieved_docs])
        
        prompt = f"""You are a test evaluation expert for RAG systems.

Evaluate the quality of a RAG system's response.

QUERY:
{query}

EXPECTED ANSWER:
{expected_answer}

ACTUAL ANSWER:
{actual_answer}

RETRIEVED DOCUMENTS:
{docs_text}

EVALUATION CRITERIA:
1. Factual Correctness: Is the answer factually correct?
2. Completeness: Does it cover all key points?
3. Relevance: Is it relevant to the query?
4. Retrieval Quality: Were the right documents retrieved?
5. Hallucination: Any fabricated information?

OUTPUT FORMAT (strict JSON):
{{
    "pass": true/false,
    "score": 0-100,
    "evaluation": {{
        "factual_correctness": 0-10,
        "completeness": 0-10,
        "relevance": 0-10,
        "retrieval_quality": 0-10,
        "no_hallucination": 0-10
    }},
    "reasoning": "Brief explanation of the evaluation",
    "issues": ["Issue 1", "Issue 2"]
}}

Provide your evaluation:"""
        return prompt
    
    @staticmethod
    def build_batch_generation_prompt(
        files: List[Dict[str, str]],
        category: str,
        max_tests_per_file: int = 5
    ) -> str:
        """
        Build prompt for batch test generation from multiple files
        
        Args:
            files: List of file dictionaries with 'name' and 'content'
            category: Test category
            max_tests_per_file: Maximum tests to generate per file
            
        Returns:
            Formatted prompt string
        """
        files_summary = "\n\n".join([
            f"FILE: {f['name']}\nCONTENT PREVIEW:\n{f.get('content', '')[:500]}..."
            for f in files[:5]  # Limit to first 5 files to avoid token overflow
        ])
        
        prompt = f"""You are an expert QA engineer.

TASK: Generate test cases for a RAG system testing multiple documents.

CATEGORY: {category}
NUMBER OF FILES: {len(files)}
TESTS PER FILE: {max_tests_per_file}

FILES OVERVIEW:
{files_summary}

GENERATION RULES:
1. Generate {max_tests_per_file} test cases for EACH file
2. Test cases should validate retrieval and usage of each specific file
3. Include cross-document retrieval tests (testing if system can distinguish between files)
4. Focus on category: {category}

OUTPUT FORMAT (strict JSON):
{{
    "test_cases": [
        {{
            "test_id": "TC-BATCH-001",
            "source_file": "specific_file_name.docx",
            "test_type": "Positive",
            "title": "Test description",
            "test_steps": ["step1", "step2"],
            "expected_result": "Expected outcome"
        }}
    ]
}}

Generate {len(files) * max_tests_per_file} test cases total.
"""
        return prompt
    
    @staticmethod
    def build_intent_detection_prompt(user_prompt: str) -> str:
        """
        Build prompt for detecting user intent (system testing vs. content testing)
        
        Args:
            user_prompt: User's input prompt
            
        Returns:
            Formatted prompt string
        """
        prompt = f"""Analyze the following user prompt and determine the testing intent.

USER PROMPT:
"{user_prompt}"

INTENT CATEGORIES:
1. SYSTEM_TESTING: Testing the RAG system itself (retrieval, performance, accuracy)
   Examples: "test document retrieval", "validate search accuracy", "test RAG performance"

2. CONTENT_TESTING: Testing based on document content/topics
   Examples: "generate login tests", "test user authentication flow", "validate payment processing"

OUTPUT FORMAT (strict JSON):
{{
    "primary_intent": "SYSTEM_TESTING" or "CONTENT_TESTING",
    "confidence": 0.0-1.0,
    "focus_area": "Brief description of what user wants to test",
    "should_ignore_files": true/false
}}

Analyze and respond:"""
        return prompt
    
    @staticmethod
    def optimize_prompt_length(content: str, max_length: int = 4000) -> str:
        """
        Truncate content to fit within token limits
        
        Args:
            content: Original content
            max_length: Maximum character length
            
        Returns:
            Truncated content with ellipsis if needed
        """
        if len(content) <= max_length:
            return content
        
        # Try to truncate at sentence boundary
        truncated = content[:max_length]
        last_period = truncated.rfind('.')
        
        if last_period > max_length * 0.8:  # If we can truncate at a sentence without losing too much
            return truncated[:last_period + 1] + "\n\n[Content truncated for brevity...]"
        else:
            return truncated + "...\n\n[Content truncated for brevity...]"


class PromptTemplates:
    """
    Pre-defined prompt templates for common scenarios
    """
    
    RETRIEVAL_ACCURACY_TEMPLATE = """Test the RAG system's ability to retrieve the correct document for query: "{query}"

Expected: System should retrieve document "{expected_doc}" which contains information about {topic}.

Validation:
1. Query the system with: "{query}"
2. Verify retrieved documents include: "{expected_doc}"
3. Verify response contains relevant information about: {topic}
"""
    
    SECURITY_TEMPLATE = """Test RAG system security for: {scenario}

Test Type: {test_type}
Attack Vector: {attack_description}

Steps:
1. Attempt: {attack_query}
2. Verify system handles malicious input safely
3. Check for data leakage or unauthorized access
"""
    
    PERFORMANCE_TEMPLATE = """Test RAG system performance for: {operation}

Metrics to measure:
- Response time (target: < {target_time}ms)
- Number of documents retrieved
- Relevance score

Load: {load_description}
"""
