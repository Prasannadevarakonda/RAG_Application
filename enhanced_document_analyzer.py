"""
🤖 ENHANCED DOCUMENT ANALYZER
Uses OpenAI to intelligently analyze documents and improve test generation

This module adds:
1. Deep document understanding
2. Content extraction with semantic awareness
3. Smart section identification
4. Context-aware test data suggestions
"""

import os
import json
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import re

try:
    from openai import AzureOpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("[WARNING] OpenAI not available")


@dataclass
class DocumentSection:
    """Represents an intelligently identified document section"""
    section_id: str
    title: str
    page_numbers: List[int]
    content: str
    key_concepts: List[str]
    test_opportunities: List[str]
    metadata: Dict[str, Any]


class EnhancedDocumentAnalyzer:
    """
    Uses OpenAI to deeply understand document content and suggest
    better test scenarios based on actual document structure
    """
    
    def __init__(self, use_azure: bool = True):
        self.use_azure = use_azure
        self.openai_available = OPENAI_AVAILABLE
        
        if self.openai_available and use_azure:
            # Initialize Azure OpenAI
            self.client = AzureOpenAI(
                api_key=os.getenv("AZURE_OPENAI_API_KEY"),
                api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview"),
                azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
            )
            self.deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4")
    
    def analyze_document_structure(
        self,
        file_name: str,
        pages_data: List[Dict[str, Any]],
        analysis_depth: str = "medium"
    ) -> Dict[str, Any]:
        """
        Deeply analyze document structure to identify testable sections
        
        Args:
            file_name: Name of the document
            pages_data: List of pages with content
            analysis_depth: 'quick' (summary only), 'medium' (sections), 'deep' (detailed)
        
        Returns:
            Comprehensive document analysis with test suggestions
        """
        
        if not self.openai_available:
            return self._fallback_analysis(file_name, pages_data)
        
        # Combine document content
        full_content = "\n\n".join([
            f"[Page {p['page_number']}]\n{p['content']}"
            for p in pages_data[:10]  # Limit to first 10 pages for analysis
        ])
        
        # Build analysis prompt based on depth
        if analysis_depth == "deep":
            prompt = self._build_deep_analysis_prompt(file_name, full_content)
        elif analysis_depth == "medium":
            prompt = self._build_medium_analysis_prompt(file_name, full_content)
        else:
            prompt = self._build_quick_analysis_prompt(file_name, full_content)
        
        try:
            # Call OpenAI for intelligent analysis
            response = self.client.chat.completions.create(
                model=self.deployment_name,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a document analysis expert specializing in identifying testable content and validation opportunities."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,  # Lower temperature for more focused analysis
                max_tokens=2000
            )
            
            # Parse response
            analysis_text = response.choices[0].message.content
            analysis = self._parse_analysis_response(analysis_text)
            
            return {
                'success': True,
                'file_name': file_name,
                'analysis': analysis,
                'method': 'openai_enhanced'
            }
            
        except Exception as e:
            print(f"[ERROR] OpenAI analysis failed: {str(e)}")
            return self._fallback_analysis(file_name, pages_data)
    
    def _build_deep_analysis_prompt(self, file_name: str, content: str) -> str:
        """Build prompt for deep document analysis"""
        return f"""Analyze this document in detail: "{file_name}"

Document Content:
{content[:4000]}  # Limit to avoid token limits

Provide a comprehensive analysis in JSON format:

{{
  "document_type": "policy|manual|specification|guide|other",
  "main_topics": ["topic1", "topic2", ...],
  "sections": [
    {{
      "section_title": "Section name",
      "page_range": "1-5",
      "key_facts": ["fact1", "fact2", ...],
      "testable_concepts": ["What can be validated here"],
      "test_categories": ["Retrieval Accuracy", "Response Generation", ...]
    }}
  ],
  "test_opportunities": [
    {{
      "opportunity": "Description of test scenario",
      "pages": "5-7",
      "test_type": "Positive|Negative|Boundary|Security",
      "sample_query": "Example test query",
      "expected_answer_hint": "What the answer should contain"
    }}
  ],
  "key_terminology": ["important terms that should be searchable"],
  "data_patterns": ["numbers", "dates", "policies", "procedures"],
  "complexity_score": 1-10,
  "recommended_test_count": 5-20
}}

Focus on:
1. Identifying factual, verifiable content
2. Spotting sections with clear validation criteria
3. Finding specific numbers, dates, policies that can be tested
4. Noting terminology that should be searchable"""
    
    def _build_medium_analysis_prompt(self, file_name: str, content: str) -> str:
        """Build prompt for medium-depth analysis"""
        return f"""Analyze this document: "{file_name}"

Content:
{content[:3000]}

Return JSON with:
{{
  "main_topics": ["list of 3-5 main topics"],
  "sections": [
    {{
      "title": "Section name",
      "pages": "page range",
      "test_focus": "What to test here"
    }}
  ],
  "test_suggestions": [
    {{
      "category": "Test category name",
      "query_examples": ["example query 1", "example query 2"],
      "pages": "relevant pages"
    }}
  ],
  "key_facts": ["5-10 key facts that should be retrievable"]
}}"""
    
    def _build_quick_analysis_prompt(self, file_name: str, content: str) -> str:
        """Build prompt for quick document summary"""
        return f"""Summarize document "{file_name}" for test generation:

Content sample:
{content[:2000]}

Return JSON:
{{
  "summary": "Brief summary",
  "main_topics": ["3-5 topics"],
  "recommended_tests": 5,
  "key_testable_facts": ["3-5 facts"]
}}"""
    
    def _parse_analysis_response(self, response_text: str) -> Dict[str, Any]:
        """Parse OpenAI response into structured analysis"""
        try:
            # Try to extract JSON from response
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(0))
            else:
                # Fallback: structure the text response
                return {
                    'summary': response_text,
                    'parsed': False
                }
        except json.JSONDecodeError:
            return {
                'summary': response_text,
                'parsed': False
            }
    
    def suggest_test_data_improvements(
        self,
        original_test_data: str,
        document_context: str,
        category: str
    ) -> Dict[str, Any]:
        """
        Use OpenAI to suggest better test data based on document context
        
        Args:
            original_test_data: Current test query/data
            document_context: Relevant document content
            category: Test category (e.g., "Retrieval Accuracy")
        
        Returns:
            Improved test data suggestions with rationale
        """
        
        if not self.openai_available:
            return {'original': original_test_data, 'suggestions': []}
        
        prompt = f"""You are improving test data quality for a RAG testing system.

**Current Test Data:** "{original_test_data}"
**Test Category:** {category}
**Document Context:**
{document_context[:1500]}

Based on the ACTUAL document content above, suggest 3 improved versions of the test data that:
1. Reference specific information from the document
2. Are more precise and testable
3. Would produce verifiable, unambiguous results
4. Include specificity (names, numbers, sections if mentioned)

Return JSON:
{{
  "improvements": [
    {{
      "improved_query": "Better version of the query",
      "rationale": "Why this is better",
      "expected_content": "What specific content this should retrieve",
      "pages": "relevant pages if known"
    }}
  ]
}}"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.deployment_name,
                messages=[
                    {"role": "system", "content": "You are a test data quality expert."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.4,
                max_tokens=1000
            )
            
            result_text = response.choices[0].message.content
            improvements = self._parse_analysis_response(result_text)
            
            return {
                'success': True,
                'original': original_test_data,
                'improvements': improvements.get('improvements', []),
                'method': 'openai_improved'
            }
            
        except Exception as e:
            print(f"[ERROR] Test data improvement failed: {str(e)}")
            return {
                'success': False,
                'original': original_test_data,
                'suggestions': []
            }
    
    def generate_context_aware_variances(
        self,
        original_query: str,
        document_context: str,
        category: str,
        count: int = 5
    ) -> List[str]:
        """
        Generate semantic variances that preserve document context
        
        This ensures variances would retrieve the SAME information
        from the document, not tangential or different topics.
        """
        
        if not self.openai_available:
            return self._fallback_variances(original_query, count)
        
        prompt = f"""Generate {count} semantic variations of this query that would retrieve THE SAME information from a document.

**Original Query:** "{original_query}"
**Category Context:** {category}

**Document Context (what should be retrieved):**
{document_context[:1000]}

CRITICAL RULES:
1. All variations MUST seek the SAME specific information shown in the context above
2. Use different phrasings but preserve the core intent
3. Maintain the same topic - don't drift to related but different topics
4. Include variations with different formality levels (formal, casual, technical)
5. Preserve key concepts from the original query

BAD Example (topic drift):
Original: "What is the annual leave policy?"
Bad Variation: "How do I request sick leave?" ❌ (Different topic)

GOOD Example (same topic, different phrasing):
Original: "What is the annual leave policy?"
Good Variations:
- "How many vacation days are employees entitled to per year?"
- "Explain the yearly leave allowance"
- "What's the annual PTO policy?"
- "Describe the annual vacation day entitlement"

Return ONLY a JSON array:
["variation 1", "variation 2", "variation 3", ...]"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.deployment_name,
                messages=[
                    {"role": "system", "content": "You are a query rewriting expert for RAG systems."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,  # Higher temperature for creativity
                max_tokens=500
            )
            
            result_text = response.choices[0].message.content
            
            # Extract JSON array
            json_match = re.search(r'\[.*\]', result_text, re.DOTALL)
            if json_match:
                variances = json.loads(json_match.group(0))
                return [v.strip() for v in variances if v and len(v.strip()) > 5][:count]
            else:
                return self._fallback_variances(original_query, count)
                
        except Exception as e:
            print(f"[ERROR] Context-aware variance generation failed: {str(e)}")
            return self._fallback_variances(original_query, count)
    
    def _fallback_analysis(
        self,
        file_name: str,
        pages_data: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Simple fallback analysis when OpenAI not available"""
        
        # Basic text analysis
        total_pages = len(pages_data)
        total_chars = sum(len(p['content']) for p in pages_data)
        
        # Extract some basic keywords
        all_text = " ".join([p['content'] for p in pages_data[:5]])
        words = re.findall(r'\b\w{5,}\b', all_text.lower())
        common_words = list(set(words))[:10]
        
        return {
            'success': True,
            'file_name': file_name,
            'analysis': {
                'total_pages': total_pages,
                'estimated_content_size': total_chars,
                'sample_keywords': common_words,
                'recommended_tests': min(10, total_pages),
                'note': 'Basic analysis - OpenAI not available'
            },
            'method': 'fallback_basic'
        }
    
    def _fallback_variances(self, original_query: str, count: int) -> List[str]:
        """Simple template-based variances when OpenAI not available"""
        
        query_lower = original_query.lower()
        variances = []
        
        # Template-based variations
        if query_lower.startswith('what'):
            variances.append(original_query.replace('What', 'Explain'))
            variances.append(original_query.replace('what', 'describe'))
        
        if query_lower.startswith('how'):
            variances.append(original_query.replace('How', 'Explain how'))
            variances.append(original_query.replace('how', 'what is the process for'))
        
        # Add simple paraphrases
        variances.append(f"Please explain: {original_query.lower()}")
        variances.append(f"Can you tell me about {original_query.lower().replace('what is', '').replace('?', '').strip()}?")
        
        # Fill to count if needed
        while len(variances) < count:
            variances.append(f"Variation of: {original_query}")
        
        return variances[:count]


# Singleton instance
_analyzer_instance = None

def get_document_analyzer(use_azure: bool = True) -> EnhancedDocumentAnalyzer:
    """Get or create document analyzer instance"""
    global _analyzer_instance
    if _analyzer_instance is None:
        _analyzer_instance = EnhancedDocumentAnalyzer(use_azure=use_azure)
    return _analyzer_instance


# ============================================
# USAGE EXAMPLES
# ============================================

def example_usage():
    """Example of how to use the enhanced document analyzer"""
    
    analyzer = get_document_analyzer()
    
    # Example 1: Analyze document structure
    pages_data = [
        {'page_number': 1, 'content': 'Employee Handbook Introduction...'},
        {'page_number': 2, 'content': 'Leave Policies: Annual leave is 20 days...'},
        # ... more pages
    ]
    
    analysis = analyzer.analyze_document_structure(
        file_name="Employee_Handbook.pdf",
        pages_data=pages_data,
        analysis_depth="medium"
    )
    
    print("Document Analysis:", json.dumps(analysis, indent=2))
    
    # Example 2: Improve test data
    improvements = analyzer.suggest_test_data_improvements(
        original_test_data="What is leave?",
        document_context="Annual leave policy: Employees receive 20 days per year...",
        category="Retrieval Accuracy"
    )
    
    print("Test Data Improvements:", json.dumps(improvements, indent=2))
    
    # Example 3: Generate context-aware variances
    variances = analyzer.generate_context_aware_variances(
        original_query="What is the annual leave policy?",
        document_context="Employees receive 20 days of annual leave per year, increasing to 25 days after 5 years of service.",
        category="Retrieval Accuracy",
        count=5
    )
    
    print("Context-Aware Variances:", variances)


if __name__ == "__main__":
    example_usage()
