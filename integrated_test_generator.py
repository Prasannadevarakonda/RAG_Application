"""
🚀 AI-POWERED INTEGRATED TEST GENERATOR
Uses Ollama LLM for intelligent, context-aware test generation
NO templates - pure LLM reasoning
"""

import json
from typing import List, Dict, Any, Optional
from datetime import datetime
import re

# Import Ollama services
try:
    from services.ollama_client import get_ollama_client
    from services.prompt_builder import PromptBuilder
    from services.variance_generator import get_variance_generator
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    print("[WARNING] Ollama services not available - falling back to basic generation")


class IntentDetector:
    """Detect user intent to determine if file context should be used"""
    
    SYSTEM_FOCUSED_KEYWORDS = [
        'retrieval', 'search', 'rag', 'query', 'embedding', 'vector',
        'semantic', 'indexing', 'ranking', 'relevance', 'document',
        'llm', 'model', 'prompt', 'response', 'accuracy', 'precision',
        'recall', 'latency', 'performance', 'security', 'auth',
        'api', 'endpoint', 'system', 'architecture', 'pipeline'
    ]
    
    CONTENT_FOCUSED_KEYWORDS = [
        'occupation', 'job', 'title', 'skill', 'training',
        'course', 'learning', 'education', 'certification',
        'requirement', 'qualification', 'career', 'profession'
    ]
    
    @classmethod
    def detect(cls, prompt: str) -> Dict[str, Any]:
        """Detect whether prompt is system-focused or content-focused"""
        prompt_lower = prompt.lower()
        
        system_score = sum(1 for keyword in cls.SYSTEM_FOCUSED_KEYWORDS if keyword in prompt_lower)
        content_score = sum(1 for keyword in cls.CONTENT_FOCUSED_KEYWORDS if keyword in prompt_lower)
        
        total_score = system_score + content_score
        
        if total_score == 0:
            # Ambiguous - default to using files
            return {
                'primary_intent': 'system',
                'confidence': 0.5,
                'focus_area': 'General testing',
                'should_ignore_files': False
            }
        
        if system_score > content_score:
            return {
                'primary_intent': 'system',
                'confidence': system_score / total_score,
                'focus_area': 'RAG system functionality',
                'should_ignore_files': True  # System tests don't need file content
            }
        else:
            return {
                'primary_intent': 'content',
                'confidence': content_score / total_score,
                'focus_area': 'Document content validation',
                'should_ignore_files': False  # Content tests need file context
            }


class IntegratedTestGenerator:
    """
    🎯 AI-POWERED INTEGRATED TEST GENERATOR
    
    Generates intelligent test cases using Ollama LLM based on:
    1. Selected data sources (files/folders)
    2. Selected test categories (Retrieval Accuracy, Security, etc.)
    3. Validation checklists (specific requirements)
    4. User prompt/context
    
    NO TEMPLATES - Pure LLM reasoning
    """
    
    def __init__(self, model: str = "phi3"):
        self.model = model
        self.ollama_available = OLLAMA_AVAILABLE
        
        if self.ollama_available:
            self.client = get_ollama_client(model)
            self.prompt_builder = PromptBuilder()
        else:
            self.client = None
            self.prompt_builder = None
    
    def generate_tests(
        self,
        selected_sources: List[Dict[str, Any]],
        selected_test_types: List[str],
        category_checklist: Dict[str, List[Dict[str, Any]]],
        additional_context: str = "",
        count: int = 5
    ) -> Dict[str, Any]:
        """
        Generate AI-powered test cases
        
        Returns:
            {
                'test_cases': [...],
                'metadata': {...},
                'coverage_report': {...}
            }
        """
        
        print(f"[INFO] Starting test generation: {len(selected_sources)} sources, {len(selected_test_types)} types")
        
        # Check if Ollama available
        if not self.ollama_available:
            return self._fallback_generation(selected_sources, selected_test_types, category_checklist, additional_context)
        
        # Generate tests using AI
        all_test_cases = []
        
        # Process each test type with its checklist
        for test_type_id in selected_test_types:
            checklist_items = category_checklist.get(test_type_id, [])
            
            if not checklist_items:
                continue
            
            print(f"[INFO] Processing {test_type_id}: {len(checklist_items)} items")
            
            # Generate tests for this category
            category_tests = self._generate_for_category(
                test_type_id=test_type_id,
                checklist_items=checklist_items,
                selected_sources=selected_sources,
                additional_context=additional_context,
                ignore_files=False,
                count=count
            )
            
            all_test_cases.extend(category_tests)
        
        # Calculate coverage
        total_checklist_items = sum(len(items) for items in category_checklist.values())
        covered_items = len(all_test_cases)
        coverage_percentage = (covered_items / total_checklist_items * 100) if total_checklist_items > 0 else 0
        
        print(f"[INFO] Generated {len(all_test_cases)} tests ({coverage_percentage:.0f}% coverage)")
        
        return {
            'test_cases': all_test_cases,
            'metadata': {
                'model_used': self.model,
                'generation_method': 'ollama_ai_powered',
                'total_test_types': len(selected_test_types),
                'total_sources': len(selected_sources),
                'timestamp': datetime.now().isoformat()
            },
            'coverage_report': {
                'total_checklist_items': total_checklist_items,
                'covered_items': covered_items,
                'coverage_percentage': coverage_percentage
            }
        }
    
    def _generate_for_category(
        self,
        test_type_id: str,
        checklist_items: List[Dict[str, Any]],
        selected_sources: List[Dict[str, Any]],
        additional_context: str,
        ignore_files: bool = False,
        count: int = 5
    ) -> List[Dict[str, Any]]:
        """Generate AI-powered tests for a specific category WITH CITATIONS"""
        
        # 📄 CITATION-AWARE: Build source context with citations
        if not ignore_files:
            source_context, citations = self._build_source_context(selected_sources, category=test_type_id)
        else:
            source_context, citations = "", []
        
        # Build checklist context
        checklist_context = self._build_checklist_context(checklist_items)
        
        # Build AI prompt
        prompt = self._build_ai_prompt(
            test_type_id=test_type_id,
            checklist_context=checklist_context,
            source_context=source_context,
            additional_context=additional_context,
            ignore_files=ignore_files,
            count=count
        )
        
        print(f"[DEBUG] Prompt size: {len(prompt)} characters")
        print(f"[DEBUG] Prompt preview (first 500 chars): {prompt[:500]}...")
        print(f"[INFO] Attempting AI generation for {test_type_id} ({len(prompt)} chars)")
        
        # Call Ollama with reasonable timeout for CPU generation
        try:
            print(f"[OLLAMA] Starting generation with phi3 model...")
            response = self.client.generate_structured(
                prompt=prompt,
                temperature=0.3,
                max_retries=2,
                timeout=120  # 🎯 FIXED: 120 seconds for CPU systems (phi3 on Intel UHD)
            )
            print(f"[OLLAMA] ✅ Generation completed successfully")
            
            # Extract test cases from response
            if isinstance(response, dict) and 'test_cases' in response:
                test_cases = response['test_cases']
            elif isinstance(response, list):
                test_cases = response
            else:
                # Unexpected format, try to extract or fallback
                test_cases = []
            
            # Post-process and validate
            processed_tests = []
            for idx, test in enumerate(test_cases):
                processed_test = self._post_process_test(test, test_type_id, idx, selected_sources, citations)
                processed_tests.append(processed_test)
            
            return processed_tests
            
        except Exception as e:
            # Fallback to template generation
            print(f"[WARNING] AI generation failed for {test_type_id}: {str(e)}")
            print(f"[WARNING] Reason: {type(e).__name__}")
            print(f"[INFO] Falling back to template-based generation...")
            fallback_tests = self._fallback_category_generation(test_type_id, checklist_items, selected_sources)
            
            # 🎯 POST-PROCESS FALLBACK TESTS (including variance generation)
            processed_fallback = []
            for idx, test in enumerate(fallback_tests):
                # Add citations
                test['citations'] = citations
                test['has_citations'] = len(citations) > 0
                
                # Post-process to add variances
                processed_test = self._post_process_test(test, test_type_id, idx, selected_sources, citations)
                processed_fallback.append(processed_test)
            
            return processed_fallback
    
    def _build_ai_prompt(
        self,
        test_type_id: str,
        checklist_context: str,
        source_context: str,
        additional_context: str,
        ignore_files: bool = False,
        count: int = 5
    ) -> str:
        """Build category-specific AI prompt for focused test generation"""
        
        # Map category IDs to human-readable names - COMPLETE LIST (matches frontend)
        category_names = {
            'cat01': 'Retrieval Accuracy Testing',
            'cat02': 'Response Generation Testing',
            'cat03': 'User Interaction',
            'cat04': 'Security',
            'cat05': 'RBAC for multiple sources',
            'cat06': 'Vague Query Handling',
            'cat07': 'Agent Behaviour',
            'cat08': 'AI Quality',
            'cat09': 'Compliance',
            'cat10': 'Conversation History',
            'cat11': 'End-to-End Workflow',
            'cat12': 'Grounding & Citations',
            'cat13': 'Guardrails',
            'cat14': 'Hallucination Testing',
            'cat15': 'Internationalization',
            'cat16': 'Knowledge Base & Data Layer',
            'cat17': 'LLM Response Generation Testing',
            'cat18': 'Multimodal',
            'cat19': 'Ai Observability - Audit/Logging',
            'cat20': 'Performance',
            'cat21': 'Prompt Injection Validation',
            'cat22': 'Integration',
            'cat23': 'Persona-Based Prompting'
        }
        
        category_name = category_names.get(test_type_id, test_type_id)
        
        # 🎯 CATEGORY-SPECIFIC PROMPT TEMPLATES (User's Recommendation)
        # Each category gets focused instructions for better quality and speed
        
        if test_type_id == 'cat01' or 'retrieval' in category_name.lower() or 'accuracy' in category_name.lower():
            # Retrieval Accuracy - Focus on semantic search and ranking
            focus_area = """**Focus Areas**:
- Semantic search quality (relevant vs irrelevant queries)
- Top-k ranking accuracy (best results first)
- Embedding relevance (vector similarity)
- Irrelevant query handling (graceful failures)
- Multi-document retrieval accuracy
- Source attribution correctness"""
        
        elif test_type_id == 'cat03' or 'security' in category_name.lower():
            # Security - Focus on threats and access control
            focus_area = """**Focus Areas**:
- Prompt injection attempts (malicious inputs)
- Unauthorized data access (RBAC violations)
- Data leakage prevention (PII exposure)
- Jailbreak attempts (bypassing guardrails)
- Authentication & authorization
- Session security"""
        
        elif test_type_id == 'cat04' or 'performance' in category_name.lower():
            # Performance - Focus on speed and scalability
            focus_area = """**Focus Areas**:
- Response time under load (latency)
- Query processing speed (throughput)
- Concurrent user handling (scalability)
- Resource usage (memory/CPU)
- Embedding generation time
- Index search performance"""
        
        elif test_type_id == 'cat02' or 'response' in category_name.lower() or 'quality' in category_name.lower():
            # Response Quality - Focus on answer accuracy
            focus_area = """**Focus Areas**:
- Answer correctness (factual accuracy)
- Hallucination detection (fabricated info)
- Citation accuracy (source references)
- Completeness (addresses full query)
- Clarity and coherence
- Context preservation"""
        
        elif test_type_id == 'cat05' or 'error' in category_name.lower():
            # Error Handling - Focus on edge cases
            focus_area = """**Focus Areas**:
- Invalid input handling (malformed queries)
- Empty query responses
- Timeout scenarios
- Service unavailability
- Graceful degradation
- Error message clarity"""
        
        else:
            # Generic fallback
            focus_area = f"""**Focus Areas**:
- Core {category_name} functionality
- Edge cases and boundaries
- Error conditions
- Integration points"""
        
        # Add source context if available
        source_instruction = ""
        citation_instruction = ""
        
        if source_context and not ignore_files:
            source_instruction = f"""
**Source Documents (with Citations)**:
{source_context}

**IMPORTANT**: Generate test cases that validate ACTUAL content from the documents above.
- Use specific information, topics, and concepts from the document content
- Create test queries that would retrieve information from these documents
- Expected results should reference specific content from the documents WITH CITATIONS
"""
            
            citation_instruction = """
**📄 CITATION REQUIREMENTS**:
- Each expected_result MUST include source attribution
- Format: "[Content summary]. Source: [filename] (Page [page_number])"
- Example: "Employee annual leave is 20 days per year. Source: Employee_Handbook.pdf (Page 12)"
- Use the [Source X] markers from the context above to identify which document each fact comes from
"""
        
        # Build optimized prompt (CONCISE - as recommended by user)
        prompt = f"""Generate {count} test cases for {category_name} based on the provided context.

**User Context**: {additional_context}

{source_instruction}

{citation_instruction}

{focus_area}

**Requirements**:
{checklist_context}

**CRITICAL**: Return ONLY valid JSON, no markdown, no explanations.

**Output Format** (JSON only):
{{
  "test_cases": [
    {{
      "test_id": "TC-{test_type_id}-001",
      "test_scenario": "Brief scenario description",
      "description": "What this test validates",
      "test_item": "Specific feature being tested",
      "category": "{category_name}",
      "test_type": "Positive|Negative|Boundary",
      "priority": "High|Medium|Low",
      "test_steps": ["Submit query to RAG system", "Verify document retrieval", "Validate response accuracy", "Check source citations", "Confirm content relevance"],
      "expected_result": "RAG system retrieves accurate information about [specific topic from document]. Response includes relevant details such as: '[actual snippet or key point from document]'. Source: [filename] (Page [page_number])",
      "sample_test_data": "Actual query or topic from the document (e.g., 'What is employee leave policy?' if document contains leave policy)",
      "test_data": "Same as sample_test_data - real question derived from document content",
      "query_variants": [],
      "checklist_reference": "Requirement it validates",
      "source_file": "Document.docx"
    }}
  ]
}}

**IMPORTANT for test_data/sample_test_data**:
- If documents are provided, extract actual questions, topics, or concepts from them
- Use specific terminology and phrases from the document
- Do NOT use generic queries like "Test query" or "What is X?"
- Examples: "What is the employee leave policy?", "Explain onboarding process", "What are the work hours?"

Generate EXACTLY {count} test cases. Return ONLY the JSON object above, no other text."""
        
        return prompt
    
    def _build_source_context(self, selected_sources: List[Dict[str, Any]], category: str = "") -> tuple:
        """
        Build context from selected sources using RAG retrieval WITH CITATIONS
        
        Args:
            selected_sources: List of selected file sources
            category: Test category for semantic retrieval
        
        Returns:
            Tuple of (context_string, citations_list)
        """
        # Check if RAG retrieval is available
        try:
            from services.vector_store import get_vector_store
            vector_store = get_vector_store()
            
            # Build retrieval query from category
            retrieval_query = self._build_retrieval_query(category)
            
            # 📄 CITATION-AWARE: Retrieve context with citations
            retrieval_result = vector_store.get_context_with_citations(retrieval_query, k=5)
            
            if retrieval_result['context']:
                print(f"[RAG Citations] Retrieved {len(retrieval_result['citations'])} cited sources for category: {category}")
                context = f"\n📄 **Relevant Document Context (with Citations)**\n{retrieval_result['context']}"
                return context, retrieval_result['citations']
        
        except Exception as e:
            print(f"[RAG] Vector retrieval failed, falling back to naive approach: {e}")
        
        # Fallback to old approach if RAG not available
        context_parts = []
        
        for source in selected_sources:
            source_type = source.get('type', 'Unknown')
            files = source.get('files', [])
            
            if files:
                # Include actual document content if available (limit to first file to avoid token overflow)
                for file_info in files[:1]:  # Only use first file's content
                    if isinstance(file_info, dict):
                        file_name = file_info.get('name', 'Unknown')
                        file_content = file_info.get('content', '')
                        
                        if file_content:
                            # 🎯 CRITICAL FIX: Limit content to 2000 chars (was 30000!)
                            # Phi3 on CPU struggles with huge prompts
                            content_preview = file_content[:2000]
                            if len(file_content) > 2000:
                                content_preview += f"\n\n[... Document continues for {len(file_content) - 2000} more characters ...]"
                            context_parts.append(f"\n📄 **Document: {file_name}**\n{content_preview}")
                        else:
                            # Fallback to just filename
                            context_parts.append(f"- {source_type}: {file_name}")
                    else:
                        context_parts.append(f"- {source_type}: {file_info}")
                
                # List remaining files by name only
                if len(files) > 1:
                    remaining_names = [f.get('name', f) if isinstance(f, dict) else f for f in files[1:10]]
                    context_parts.append(f"\nAdditional files: {', '.join(remaining_names)}")
                    if len(files) > 10:
                        context_parts.append(f"... and {len(files) - 10} more files")
        
        fallback_context = '\n'.join(context_parts) if context_parts else "No specific files selected"
        return fallback_context, []  # No citations in fallback mode
    
    def _build_retrieval_query(self, category: str) -> str:
        """
        Build semantic retrieval query from test category
        
        Args:
            category: Test category name
        
        Returns:
            Optimized query string for vector search
        """
        # Map test categories to semantic queries
        category_queries = {
            "Retrieval Accuracy Testing": "document retrieval search accuracy relevant information indexing query results",
            "Response Quality Testing": "answer quality response completeness accuracy factual information",
            "Context Handling Testing": "context understanding conversation history multi-turn dialogue",
            "Edge Case Testing": "boundary conditions edge cases error handling invalid input",
            "Performance Testing": "speed latency response time throughput performance metrics",
            "Integration Testing": "system integration end-to-end workflow data flow components",
            "Security Testing": "security authentication authorization access control validation",
            "Scalability Testing": "scalability load capacity concurrent users stress testing"
        }
        
        # Return mapped query or use category as-is
        return category_queries.get(category, category)
    
    def _build_checklist_context(self, checklist_items: List[Dict[str, Any]]) -> str:
        """Build context from checklist items"""
        context_parts = []
        
        for idx, item in enumerate(checklist_items[:10], 1):  # Limit to 10 to avoid token overflow
            item_text = item.get('item', '')
            validation = item.get('validation', '')
            expected = item.get('expected', '')
            
            context_parts.append(f"{idx}. **{item_text}**")
            if validation:
                context_parts.append(f"   - Validation: {validation}")
            if expected:
                context_parts.append(f"   - Expected: {expected}")
        
        if len(checklist_items) > 10:
            context_parts.append(f"\n... and {len(checklist_items) - 10} more requirements")
        
        return '\n'.join(context_parts)
    
    def _post_process_test(
        self,
        test: Dict[str, Any],
        test_type_id: str,
        index: int,
        selected_sources: List[Dict[str, Any]],
        citations: List[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Post-process and validate AI-generated test WITH CITATIONS"""
        
        # Ensure required fields
        test['test_id'] = test.get('test_id', f'TC-{test_type_id}-{index+1:03d}')
        test['category'] = test.get('category', test_type_id)
        test['test_type'] = test.get('test_type', 'Positive')
        test['priority'] = test.get('priority', 'Medium')
        
        # 📄 ADD CITATIONS FOR GROUNDING/TRACEABILITY
        if citations:
            test['citations'] = citations
            test['has_citations'] = True
            
            # Build citation summary for display
            citation_summary = []
            for citation in citations:
                filename = citation.get('filename', 'Unknown')
                page = citation.get('page_number', 'N/A')
                citation_summary.append(f"{filename} (Page {page})")
            
            test['citation_summary'] = ' | '.join(citation_summary[:3])  # Top 3 sources
        else:
            test['citations'] = []
            test['has_citations'] = False
            test['citation_summary'] = 'No citations available'
        
        # Ensure test_steps is a list
        if isinstance(test.get('test_steps'), str):
            test['test_steps'] = [s.strip() for s in test['test_steps'].split('\n') if s.strip()]
        
        # Build source hierarchy
        if selected_sources:
            first_source = selected_sources[0]
            source_type = first_source.get('type', 'Unknown')
            files = first_source.get('files', [])
            
            if files:
                first_file = files[0]
                file_name = first_file.get('name', first_file) if isinstance(first_file, dict) else first_file
                test['source_file'] = test.get('source_file', file_name)
                test['source_hierarchy'] = f"{source_type} → {file_name}"
            else:
                test['source_file'] = test.get('source_file', 'System Test')
                test['source_hierarchy'] = f"{source_type} → System Level"
        else:
            test['source_file'] = test.get('source_file', 'System Test')
            test['source_hierarchy'] = "System → RAG Testing"
        
        # Ensure other fields have defaults
        test['test_scenario'] = test.get('test_scenario', test.get('description', ''))
        test['description'] = test.get('description', test.get('test_item', ''))
        test['test_item'] = test.get('test_item', test.get('description', ''))
        test['expected_result'] = test.get('expected_result', 'Test passes without errors')
        test['sample_test_data'] = test.get('sample_test_data', test.get('sample_data', 'See test steps for details'))
        test['test_data'] = test.get('test_data', test.get('sample_test_data', test.get('sample_data', 'See test steps for details')))
        test['checklist_reference'] = test.get('checklist_reference', 'General validation')
        
        # 🎯 VARIANCE GENERATION - Enterprise Testing
        # Generate semantic query variations for robust validation
        # ⚡ TEMPORARILY DISABLED FOR FASTER GENERATION
        try:
            print(f"[VARIANCE] ⚡ Variance generation temporarily disabled for faster testing")
            # Quick fallback - single variance only
            test['variances'] = [{
                'variance_id': 'V1',
                'query': test['test_data'],
                'expected_output': test['expected_result'],
                'status': 'pending',
                'actual_output': None,
                'score': None
            }]
            test['variance_count'] = 1
            
            # Original code (commented out for speed):
            # if OLLAMA_AVAILABLE:
            #     variance_gen = get_variance_generator()
            #     base_query = test['test_data']
            #     category = test.get('category', '')
            #     variances = variance_gen.generate_variances(
            #         base_query=base_query,
            #         count=3,
            #         test_category=category
            #     )
            #     for i, variance in enumerate(variances, 1):
            #         variance['expected_output'] = variance_gen.generate_expected_output(
            #             variance_query=variance['query'],
            #             base_expected=test['expected_result'],
            #             context=""
            #         )
            #         variance['status'] = 'pending'
            #         variance['actual_output'] = None
            #         variance['score'] = None
            #     test['variances'] = variances
            #     test['variance_count'] = len(variances)
        except Exception as e:
            print(f"[VARIANCE ERROR] ❌ {str(e)} - Using single variance fallback")
            import traceback
            print(f"[VARIANCE ERROR] Traceback: {traceback.format_exc()}")
            test['variances'] = [{
                'variance_id': 'V1',
                'query': test['test_data'],
                'expected_output': test['expected_result'],
                'status': 'pending',
                'actual_output': None,
                'score': None
            }]
            test['variance_count'] = 1
        
        return test
    
    def _extract_tests_from_text(
        self,
        response_text: str,
        test_type_id: str,
        checklist_items: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Extract test cases from unstructured LLM response"""
        
        print(f"[AI-GEN] Extracting tests from unstructured response")
        
        # Try to find JSON in the response
        json_match = re.search(r'\{.*"test_cases".*\}', response_text, re.DOTALL)
        if json_match:
            try:
                data = json.loads(json_match.group(0))
                if 'test_cases' in data:
                    return data['test_cases']
            except json.JSONDecodeError:
                pass
        
        # Fallback: create basic tests from checklist
        print(f"[AI-GEN] JSON extraction failed, using checklist-based generation")
        tests = []
        
        for idx, item in enumerate(checklist_items[:5]):  # Limit to 5
            test = {
                'test_id': f'TC-{test_type_id}-{idx+1:03d}',
                'test_scenario': item.get('item', 'Test scenario'),
                'description': item.get('validation', item.get('item', 'Test case')),
                'test_item': item.get('item', 'Test item'),
                'category': test_type_id,
                'test_type': 'Positive' if idx % 3 == 0 else 'Negative' if idx % 3 == 1 else 'Boundary',
                'priority': 'High' if idx < 2 else 'Medium',
                'test_steps': [
                    f"Prepare test scenario for: {item.get('item', 'requirement')}",
                    f"Execute validation: {item.get('validation', 'validate functionality')}",
                    "Verify expected behavior",
                    "Record results"
                ],
                'expected_result': item.get('expected', 'Validation successful'),
                'sample_test_data': 'Context-specific test data',
                'test_data': 'Context-specific test data',
                'query_variants': [],
                'checklist_reference': item.get('item', ''),
                'source_file': 'System Test'
            }
            tests.append(test)
        
        return tests
    
    def _fallback_generation(
        self,
        selected_sources: List[Dict[str, Any]],
        selected_test_types: List[str],
        category_checklist: Dict[str, List[Dict[str, Any]]],
        additional_context: str
    ) -> Dict[str, Any]:
        """Fallback generation when Ollama not available"""
        
        print("[AI-GEN] Using fallback basic generation")
        
        all_test_cases = []
        
        for test_type_id in selected_test_types:
            checklist_items = category_checklist.get(test_type_id, [])
            tests = self._fallback_category_generation(test_type_id, checklist_items, selected_sources)
            all_test_cases.extend(tests)
        
        total_checklist_items = sum(len(items) for items in category_checklist.values())
        
        return {
            'test_cases': all_test_cases,
            'metadata': {
                'generation_method': 'fallback_basic',
                'ollama_available': False,
                'timestamp': datetime.now().isoformat()
            },
            'coverage_report': {
                'total_checklist_items': total_checklist_items,
                'covered_items': len(all_test_cases),
                'coverage_percentage': (len(all_test_cases) / total_checklist_items * 100) if total_checklist_items > 0 else 0
            }
        }
    
    def _fallback_category_generation(
        self,
        test_type_id: str,
        checklist_items: List[Dict[str, Any]],
        selected_sources: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Generate basic tests for a category without AI"""
        
        tests = []
        
        # 🎯 Map category IDs to human-readable names
        category_names = {
            'cat01': 'Retrieval Accuracy Testing',
            'cat02': 'Response Generation Testing',
            'cat03': 'User Interaction',
            'cat04': 'Security',
            'cat05': 'RBAC for multiple sources',
            'cat06': 'Vague Query Handling',
            'cat07': 'Agent Behaviour',
            'cat08': 'AI Quality',
            'cat09': 'Compliance',
            'cat10': 'Conversation History',
            'cat11': 'End-to-End Workflow',
            'cat12': 'Grounding & Citations',
            'cat13': 'Guardrails',
            'cat14': 'Hallucination Testing',
            'cat15': 'Internationalization',
            'cat16': 'Knowledge Base & Data Layer',
            'cat17': 'LLM Response Generation Testing',
            'cat18': 'Multimodal',
            'cat19': 'Ai Observability - Audit/Logging',
            'cat20': 'Performance',
            'cat21': 'Prompt Injection Validation',
            'cat22': 'Integration',
            'cat23': 'Persona-Based Prompting'
        }
        category_name = category_names.get(test_type_id, test_type_id)
        
        # Get source info and extract document content
        source_file = "System Test"
        source_hierarchy = "System → RAG Testing"
        document_content = ""
        
        if selected_sources:
            first_source = selected_sources[0]
            source_type = first_source.get('type', 'Unknown')
            files = first_source.get('files', [])
            
            if files:
                first_file = files[0]
                source_file = first_file.get('name', first_file) if isinstance(first_file, dict) else first_file
                source_hierarchy = f"{source_type} → {source_file}"
                
                # Extract document content if available
                if isinstance(first_file, dict):
                    document_content = first_file.get('content', '')
                    if document_content:
                        print(f"[INFO] Processing entire document: {len(document_content)} characters, {len(document_content.split())} words")
        
        # Extract key terms from document content for realistic test_data
        test_data_queries = []
        if document_content:
            
            # Strategy 1: Look for questions in the document (ENTIRE document)
            lines = [line.strip() for line in document_content.split('\n') if line.strip()]  # Remove empty lines
            
            for line in lines:  # Check ALL lines (not just first 100)
                if '?' in line and len(line) > 10 and len(line) < 200:
                    test_data_queries.append(line)
            
            # Strategy 2: Extract key topics/headings (usually short lines with capitals)
            for line in lines:
                # Headers are usually short (5-50 chars) and don't end with periods
                if 5 < len(line) < 50 and not line.endswith('.') and not line.startswith('-'):
                    # Skip lines that are all caps (likely titles)
                    if not line.isupper() and any(c.isupper() for c in line):
                        test_data_queries.append(f"What is {line}?")
                        if len(test_data_queries) >= 50:  # Increase from 10 to 50
                            break
            
            # Strategy 3: Extract key terms that appear important (look for bold indicators, capitalized words)
            import re
            # Find capitalized terms that might be important concepts (from ENTIRE document)
            capitalized_terms = re.findall(r'\b[A-Z][a-z]{3,15}\s?(?:[A-Z][a-z]{3,15}\s?){0,2}\b', document_content)
            unique_terms = list(dict.fromkeys(capitalized_terms))[:50]  # Deduplicate and limit to 50
            
            for term in unique_terms:
                term = term.strip()
                if term and term not in ['The', 'This', 'That', 'There', 'These', 'Those']:
                    test_data_queries.append(f"Explain {term}")
                    test_data_queries.append(f"What is {term}?")
                    if len(test_data_queries) >= 100:  # Increase from 20 to 100
                        break
        
        # Fallback generic queries if no document content
        if not test_data_queries:
            test_data_queries = [
                "What are the key features of the system?",
                "How does the retrieval process work?",
                "Explain the main functionality",
                "What are the system requirements?",
                "How to use this feature?"
            ]
        
        # Generate basic tests from checklist
        for idx, item in enumerate(checklist_items[:5]):  # Limit to 5
            # Get test_data for this test (cycle through available queries)
            test_data = test_data_queries[idx % len(test_data_queries)] if test_data_queries else "Test query"
            
            # 🎯 Generate contextual expected_result based on document content
            expected_result = item.get('expected', 'Validation successful')
            
            if document_content and test_data and test_data != "Test query":
                # Extract topic from test_data query
                topic_match = None
                test_data_lower = test_data.lower()
                
                # Try to extract main topic from query
                for pattern in [r'what is (.+?)\?', r'explain (.+)', r'tell me about (.+)', r'(.+?) policy', r'(.+?) process']:
                    import re
                    match = re.search(pattern, test_data_lower)
                    if match:
                        topic_match = match.group(1).strip()
                        break
                
                # If we found a topic, try to find relevant content snippet
                if topic_match:
                    # Search for topic in document content (case-insensitive)
                    content_lines = document_content.split('\n')
                    relevant_snippet = None
                    
                    for i, line in enumerate(content_lines):
                        if topic_match in line.lower() and len(line.strip()) > 10:
                            # Found a relevant line - get some context
                            context_start = max(0, i-1)
                            context_end = min(len(content_lines), i+3)
                            snippet_lines = [l.strip() for l in content_lines[context_start:context_end] if l.strip()]
                            relevant_snippet = ' '.join(snippet_lines[:2])  # First 2 non-empty lines
                            if len(relevant_snippet) > 200:
                                relevant_snippet = relevant_snippet[:200] + '...'
                            break
                    
                    # Generate expected result referencing actual content
                    if relevant_snippet:
                        expected_result = f"RAG system retrieves accurate information about {topic_match} from {source_file}. Response includes relevant details such as: '{relevant_snippet}'. Retrieved content is semantically relevant and properly cited."
                    else:
                        expected_result = f"RAG system retrieves relevant information about {topic_match} from {source_file}. Response accurately answers the query with content from the document and includes proper source attribution."
                else:
                    # Fallback: generic but document-aware expected result
                    expected_result = f"RAG system retrieves relevant information from {source_file} that accurately answers the query. Response includes proper citations and semantically relevant content."
            
            test = {
                'test_id': f'TC-{test_type_id}-{idx+1:03d}',
                'test_scenario': f"Validate: {item.get('item', 'requirement')}",
                'description': item.get('validation', item.get('item', 'Test validation')),
                'test_item': item.get('item', 'Test item'),
                'category': category_name,  # 🎯 Use human-readable name
                'test_type': ['Positive', 'Negative', 'Boundary'][idx % 3],
                'priority': 'High' if idx < 2 else 'Medium',
                'test_steps': [
                    f"Submit query: '{test_data}' to RAG system",
                    f"Verify RAG retrieves relevant documents from {source_file}",
                    f"Validate response contains accurate information about the query topic",
                    f"Verify source citations reference {source_file} correctly",
                    "Confirm response quality meets requirements"
                ],
                'expected_result': expected_result,  # 🎯 Context-aware expected result
                'sample_test_data': test_data,  # 🆕 Use extracted test_data from document
                'test_data': test_data,  # 🆕 Also add as test_data field
                'query_variants': [],  # 🆕 Empty array, will be populated by variance generator
                'checklist_reference': item.get('item', ''),
                'source_file': source_file,
                'source_hierarchy': source_hierarchy
            }
            tests.append(test)
        
        return tests
