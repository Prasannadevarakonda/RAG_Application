"""
Azure OpenAI Client Service
Handles AI operations using Azure OpenAI API
"""
import os
from typing import Optional, List, Dict, Any
from openai import AzureOpenAI


class AzureOpenAIClient:
    """Client for Azure OpenAI API operations"""
    
    def __init__(
        self,
        endpoint: Optional[str] = None,
        api_key: Optional[str] = None,
        deployment_name: Optional[str] = None,
        api_version: str = "2024-02-15-preview"
    ):
        """
        Initialize Azure OpenAI client
        
        Args:
            endpoint: Azure OpenAI endpoint URL
            api_key: Azure OpenAI API key
            deployment_name: Deployment/model name
            api_version: API version to use
        """
        self.endpoint = endpoint or os.getenv("AZURE_OPENAI_ENDPOINT")
        self.api_key = api_key or os.getenv("AZURE_OPENAI_API_KEY")
        self.deployment_name = deployment_name or os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME")
        self.api_version = api_version
        
        if not all([self.endpoint, self.api_key, self.deployment_name]):
            raise ValueError(
                "Azure OpenAI credentials not configured. "
                "Set AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY, and AZURE_OPENAI_DEPLOYMENT_NAME"
            )
        
        # Initialize the client
        self.client = AzureOpenAI(
            azure_endpoint=self.endpoint,
            api_key=self.api_key,
            api_version=self.api_version
        )
    
    def generate_completion(
        self,
        prompt: str,
        max_tokens: int = 2000,
        temperature: float = 0.7,
        system_message: Optional[str] = None
    ) -> str:
        """
        Generate a completion using Azure OpenAI
        
        Args:
            prompt: User prompt/question
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (0-1)
            system_message: Optional system message
            
        Returns:
            Generated text response
        """
        messages = []
        
        if system_message:
            messages.append({"role": "system", "content": system_message})
        
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = self.client.chat.completions.create(
                model=self.deployment_name,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            raise Exception(f"Azure OpenAI API error: {str(e)}")
    
    def generate_test_cases(
        self,
        context: str,
        category: str,
        num_tests: int = 5
    ) -> str:
        """
        Generate test cases based on document context
        
        Args:
            context: Document content/context
            category: Test category
            num_tests: Number of test cases to generate
            
        Returns:
            Generated test cases as JSON string
        """
        system_message = """You are a test case generation expert specializing in RAG (Retrieval Augmented Generation) system testing. 
        Generate comprehensive, detailed test cases based on the provided document context. 
        Return test cases in valid JSON format with complete details."""
        
        prompt = f"""Based on the following document content, generate {num_tests} detailed test cases for the category: {category}

Document Content:
{context}

Generate test cases in the following JSON format:
{{
    "test_cases": [
        {{
            "tc_id": "TC_001",
            "test_case": "Clear description of what is being tested",
            "test_scenario": "Specific scenario or use case",
            "category": "{category}",
            "priority": "High",
            "steps": "1. Step one\\n2. Step two\\n3. Step three",
            "sample_data": "Specific test data or query based on document content",
            "expected_result": "Expected outcome or behavior"
        }}
    ]
}}

CRITICAL INSTRUCTIONS FOR DOCUMENT-AWARE TEST GENERATION:

1. **READ THE DOCUMENT CAREFULLY**: Extract actual concepts, terms, procedures, and examples from the provided document content

2. **GENERATE DOCUMENT-SPECIFIC TEST DATA**: 
   - For "sample_data", use REAL content from the documents (actual terms, definitions, examples mentioned)
   - Include specific queries that reference document topics
   - Use actual terminology and phrases from the document
   - Example: If document mentions "Black Box Testing", use that exact term in test data

3. **CREATE SEMANTIC VARIANCES**:
   - Generate multiple test data variations for each test case
   - Include positive cases (correct terms from document)
   - Include negative cases (incorrect or missing information)
   - Include edge cases (boundary conditions, special scenarios)
   - Example variances: exact match, synonyms, partial match, incorrect terminology

4. **MAKE IT CONTEXTUAL**:
   - test_case: Describe what document concept is being tested
   - test_scenario: Reference specific sections or topics from the document
   - sample_data: Quote or paraphrase actual document content
   - steps: Include document-specific actions
   - expected_result: Reference expected document content

5. **FOCUS ON {category}**: Ensure all tests align with this testing category while using document content

6. **EXAMPLES OF GOOD TEST DATA** (adapt to your document):
   - ✅ "What are the three types of software testing mentioned in section 2?"
   - ✅ "Explain the difference between black box and white box testing as described"
   - ✅ "List the testing phases outlined in the training document"
   - ❌ "What is software testing?" (too generic, not document-specific)

7. **INCLUDE VARIANCE IN sample_data**:
   - Add 2-3 query variations per test
   - Example: "Black Box Testing | Blackbox testing | Testing without code visibility"

8. **RETURN ONLY VALID JSON**: No markdown, no additional text, pure JSON

Remember: The test data should prove that you actually READ and UNDERSTOOD the document content!
"""
        
        return self.generate_completion(
            prompt=prompt,
            max_tokens=3000,
            temperature=0.7,
            system_message=system_message
        )
    
    def test_connection(self) -> Dict[str, Any]:
        """
        Test the Azure OpenAI connection
        
        Returns:
            Dictionary with connection status
        """
        try:
            # Simple test prompt
            response = self.generate_completion(
                prompt="Say 'Hello' in one word.",
                max_tokens=10,
                temperature=0
            )
            
            return {
                "status": "success",
                "message": "Azure OpenAI connection successful",
                "endpoint": self.endpoint,
                "deployment": self.deployment_name,
                "test_response": response
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Connection failed: {str(e)}",
                "endpoint": self.endpoint,
                "deployment": self.deployment_name
            }


# Global client instance
_azure_openai_client: Optional[AzureOpenAIClient] = None


def get_azure_openai_client() -> AzureOpenAIClient:
    """
    Get or create the global Azure OpenAI client instance
    
    Returns:
        AzureOpenAIClient instance
    """
    global _azure_openai_client
    
    if _azure_openai_client is None:
        _azure_openai_client = AzureOpenAIClient()
    
    return _azure_openai_client


def is_azure_openai_available() -> bool:
    """
    Check if Azure OpenAI is configured and available
    
    Returns:
        True if Azure OpenAI is available, False otherwise
    """
    try:
        client = get_azure_openai_client()
        return True
    except (ValueError, Exception):
        return False
