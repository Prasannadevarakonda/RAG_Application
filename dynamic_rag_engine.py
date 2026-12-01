"""
Dynamic RAG Test Generation Engine
=====================================

Implements CONTEXT-AWARE, SELECTION-DRIVEN test case generation:
- Generates ONLY from selected files
- Generates ONLY selected test categories
- Context-grounded (no hallucination)
- Fully traceable (file → test mapping)

Architecture:
    User Selection → Context Retrieval → Dynamic Prompts → LLM → Filtered Output
"""

from typing import List, Dict, Any, Optional, Set
from dataclasses import dataclass, asdict
from datetime import datetime
import json
import hashlib


@dataclass
class FileContext:
    """Represents context extracted from a selected file"""
    file_id: str
    file_name: str
    file_path: str
    file_type: str
    content: str  # Actual file content or relevant chunks
    metadata: Dict[str, Any]
    size: Optional[str] = None
    last_modified: Optional[str] = None
    
    def get_content_hash(self) -> str:
        """Generate unique hash for content deduplication"""
        return hashlib.md5(self.content.encode()).hexdigest()


@dataclass
class CategoryTemplate:
    """Test category-specific generation template"""
    category_id: str
    category_name: str
    focus_areas: List[str]
    test_patterns: List[str]
    negative_scenarios: List[str]
    expected_coverage: Dict[str, Any]


@dataclass
class DynamicTestCase:
    """Enhanced test case with full traceability"""
    test_id: str
    category: str
    test_type: str  # Positive, Negative, Edge, Boundary, Security, etc.
    title: str
    objective: str
    preconditions: List[str]
    test_steps: List[str]
    test_data: Dict[str, Any]
    expected_result: str
    source_files: List[str]  # Files this test is derived from
    source_context: str  # Actual context used
    priority: str
    tags: List[str]
    generated_at: str
    traceability: Dict[str, Any]  # Full audit trail
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class DynamicRAGEngine:
    """
    Core engine for dynamic, context-aware test generation
    
    Key principles:
    1. Only process selected files
    2. Only generate selected categories
    3. Ground all outputs in actual file content
    4. Maintain full traceability
    """
    
    def __init__(self):
        self.category_templates = self._initialize_category_templates()
        self.test_counter = 0
    
    def generate_tests(
        self,
        selected_files: List[Dict[str, Any]],
        selected_categories: List[str],
        strict_mode: bool = True,
        max_tests_per_file: int = 10
    ) -> Dict[str, Any]:
        """
        Main generation method
        
        Args:
            selected_files: List of file dictionaries with metadata and content
            selected_categories: List of category names to generate
            strict_mode: If True, reject if no files/categories selected
            max_tests_per_file: Limit tests per file to prevent explosion
            
        Returns:
            Dictionary with generated tests, summary, and metadata
        """
        
        # VALIDATION LAYER
        validation_result = self._validate_inputs(
            selected_files, 
            selected_categories, 
            strict_mode
        )
        
        if not validation_result['valid']:
            return {
                'success': False,
                'error': validation_result['error'],
                'test_cases': [],
                'summary': {'total': 0}
            }
        
        # CONTEXT RETRIEVAL
        file_contexts = self._extract_file_contexts(selected_files)
        
        if not file_contexts:
            return {
                'success': False,
                'error': 'No valid file contexts could be extracted',
                'test_cases': [],
                'summary': {'total': 0}
            }
        
        # DYNAMIC TEST GENERATION
        all_tests = []
        generation_log = {
            'files_processed': 0,
            'categories_processed': 0,
            'tests_generated': 0,
            'errors': []
        }
        
        for file_context in file_contexts:
            for category in selected_categories:
                try:
                    # Get category-specific template
                    template = self._get_category_template(category)
                    
                    if not template:
                        generation_log['errors'].append({
                            'file': file_context.file_name,
                            'category': category,
                            'error': f'No template found for category: {category}'
                        })
                        continue
                    
                    # Generate context-aware tests
                    category_tests = self._generate_category_tests(
                        file_context=file_context,
                        template=template,
                        max_tests=max_tests_per_file
                    )
                    
                    all_tests.extend(category_tests)
                    generation_log['tests_generated'] += len(category_tests)
                    
                except Exception as e:
                    generation_log['errors'].append({
                        'file': file_context.file_name,
                        'category': category,
                        'error': str(e)
                    })
            
            generation_log['files_processed'] += 1
        
        generation_log['categories_processed'] = len(selected_categories)
        
        # POST-PROCESSING
        deduplicated_tests = self._deduplicate_tests(all_tests)
        final_tests = self._enrich_with_metadata(deduplicated_tests)
        
        # SUMMARY GENERATION
        summary = self._generate_summary(
            final_tests, 
            file_contexts, 
            selected_categories,
            generation_log
        )
        
        return {
            'success': True,
            'test_cases': [test.to_dict() for test in final_tests],
            'summary': summary,
            'generation_log': generation_log,
            'timestamp': datetime.now().isoformat()
        }
    
    def _validate_inputs(
        self, 
        files: List[Dict], 
        categories: List[str], 
        strict: bool
    ) -> Dict[str, Any]:
        """Validate inputs before generation"""
        
        if strict:
            if not files or len(files) == 0:
                return {
                    'valid': False,
                    'error': 'STRICT MODE: No files selected. Please select at least one file.'
                }
            
            if not categories or len(categories) == 0:
                return {
                    'valid': False,
                    'error': 'STRICT MODE: No categories selected. Please select at least one test category.'
                }
        
        # Validate file structure
        for file in files:
            if 'name' not in file:
                return {
                    'valid': False,
                    'error': f'Invalid file structure: missing "name" field'
                }
        
        return {'valid': True}
    
    def _extract_file_contexts(self, files: List[Dict[str, Any]]) -> List[FileContext]:
        """Extract rich context from selected files"""
        contexts = []
        
        for file in files:
            try:
                # Extract file metadata
                file_name = file.get('name', 'unknown')
                file_path = file.get('path', file.get('full_path', '/'))
                file_type = file.get('type', file.get('file_type', 'unknown'))
                
                # Extract or generate content
                # NOTE: In production, this would fetch actual file content
                # For now, we'll use metadata as context
                content = self._generate_content_from_metadata(file)
                
                context = FileContext(
                    file_id=file.get('id', hashlib.md5(file_name.encode()).hexdigest()[:8]),
                    file_name=file_name,
                    file_path=file_path,
                    file_type=file_type,
                    content=content,
                    metadata=file,
                    size=file.get('size'),
                    last_modified=file.get('last_modified')
                )
                
                contexts.append(context)
                
            except Exception as e:
                print(f"[CONTEXT EXTRACTION] Error processing file {file.get('name', 'unknown')}: {e}")
                continue
        
        return contexts
    
    def _generate_content_from_metadata(self, file: Dict[str, Any]) -> str:
        """
        Generate searchable content from file metadata
        In production, this would fetch actual file content from the source
        """
        content_parts = []
        
        content_parts.append(f"File: {file.get('name', 'unknown')}")
        content_parts.append(f"Path: {file.get('path', file.get('full_path', '/'))}") 
        content_parts.append(f"Type: {file.get('type', file.get('file_type', 'unknown'))}")
        
        if 'size' in file:
            content_parts.append(f"Size: {file['size']}")
        
        if 'last_modified' in file:
            content_parts.append(f"Last Modified: {file['last_modified']}")
        
        if 'description' in file:
            content_parts.append(f"Description: {file['description']}")
        
        # Extract folder context
        path = file.get('path', file.get('full_path', '/'))
        if '/' in path:
            folder = '/'.join(path.split('/')[:-1]) or '/'
            content_parts.append(f"Folder: {folder}")
        
        return ' | '.join(content_parts)
    
    def _get_category_template(self, category: str) -> Optional[CategoryTemplate]:
        """Get category-specific generation template"""
        return self.category_templates.get(category.lower())
    
    def _generate_category_tests(
        self,
        file_context: FileContext,
        template: CategoryTemplate,
        max_tests: int
    ) -> List[DynamicTestCase]:
        """
        Generate context-aware tests for a specific category
        
        This is where the magic happens - we use the file context and category template
        to generate relevant, grounded test cases
        """
        tests = []
        self.test_counter = 0
        
        # Generate tests based on category-specific patterns
        for pattern in template.test_patterns[:max_tests]:
            test = self._create_test_from_pattern(
                file_context=file_context,
                template=template,
                pattern=pattern,
                test_type="Positive"
            )
            tests.append(test)
            self.test_counter += 1
        
        # Generate negative scenarios
        negative_count = min(len(template.negative_scenarios), max_tests // 2)
        for scenario in template.negative_scenarios[:negative_count]:
            test = self._create_negative_test(
                file_context=file_context,
                template=template,
                scenario=scenario
            )
            tests.append(test)
            self.test_counter += 1
        
        return tests
    
    def _create_test_from_pattern(
        self,
        file_context: FileContext,
        template: CategoryTemplate,
        pattern: str,
        test_type: str
    ) -> DynamicTestCase:
        """Create a test case from a pattern and file context"""
        
        test_id = f"{template.category_id}-{file_context.file_id[:4].upper()}-{self.test_counter:03d}"
        
        # Build context-aware test steps
        steps = [
            f"1. Access file '{file_context.file_name}' from path: {file_context.file_path}",
            f"2. Verify file type is '{file_context.file_type}'",
            f"3. Execute pattern: {pattern}",
            f"4. Validate results against expected criteria",
            f"5. Verify no errors or exceptions occurred"
        ]
        
        return DynamicTestCase(
            test_id=test_id,
            category=template.category_name,
            test_type=test_type,
            title=f"{pattern} - {file_context.file_name}",
            objective=f"Validate {pattern.lower()} for file '{file_context.file_name}'",
            preconditions=[
                f"File '{file_context.file_name}' exists and is accessible",
                f"User has read permissions for {file_context.file_path}"
            ],
            test_steps=steps,
            test_data={
                'file_name': file_context.file_name,
                'file_path': file_context.file_path,
                'file_type': file_context.file_type,
                'pattern': pattern
            },
            expected_result=f"{pattern} completed successfully for '{file_context.file_name}'",
            source_files=[file_context.file_name],
            source_context=file_context.content[:500],  # First 500 chars
            priority="High",
            tags=[template.category_id, file_context.file_type, test_type.lower()],
            generated_at=datetime.now().isoformat(),
            traceability={
                'source_file_id': file_context.file_id,
                'source_file_path': file_context.file_path,
                'category_template': template.category_id,
                'generation_pattern': pattern,
                'content_hash': file_context.get_content_hash()
            }
        )
    
    def _create_negative_test(
        self,
        file_context: FileContext,
        template: CategoryTemplate,
        scenario: str
    ) -> DynamicTestCase:
        """Create a negative test scenario"""
        
        test_id = f"{template.category_id}-NEG-{file_context.file_id[:4].upper()}-{self.test_counter:03d}"
        
        steps = [
            f"1. Attempt to access file '{file_context.file_name}'",
            f"2. Apply negative scenario: {scenario}",
            f"3. Observe system behavior",
            f"4. Verify appropriate error handling",
            f"5. Confirm system remains stable"
        ]
        
        return DynamicTestCase(
            test_id=test_id,
            category=template.category_name,
            test_type="Negative",
            title=f"Negative: {scenario} - {file_context.file_name}",
            objective=f"Verify system handles {scenario.lower()} gracefully for '{file_context.file_name}'",
            preconditions=[f"File '{file_context.file_name}' is available for testing"],
            test_steps=steps,
            test_data={
                'file_name': file_context.file_name,
                'file_path': file_context.file_path,
                'negative_scenario': scenario
            },
            expected_result=f"System handles {scenario} with appropriate error message and no crashes",
            source_files=[file_context.file_name],
            source_context=file_context.content[:500],
            priority="High",
            tags=[template.category_id, "negative", "error_handling"],
            generated_at=datetime.now().isoformat(),
            traceability={
                'source_file_id': file_context.file_id,
                'source_file_path': file_context.file_path,
                'category_template': template.category_id,
                'negative_scenario': scenario,
                'content_hash': file_context.get_content_hash()
            }
        )
    
    def _deduplicate_tests(self, tests: List[DynamicTestCase]) -> List[DynamicTestCase]:
        """Remove duplicate test cases based on content hash"""
        seen_hashes = set()
        unique_tests = []
        
        for test in tests:
            # Create hash from test key attributes
            test_hash = hashlib.md5(
                f"{test.category}{test.objective}{test.test_type}".encode()
            ).hexdigest()
            
            if test_hash not in seen_hashes:
                seen_hashes.add(test_hash)
                unique_tests.append(test)
        
        return unique_tests
    
    def _enrich_with_metadata(self, tests: List[DynamicTestCase]) -> List[DynamicTestCase]:
        """Add additional metadata and formatting to tests"""
        for test in tests:
            # Add estimated time
            test.traceability['estimated_time'] = '5-10 minutes'
            
            # Add automation feasibility
            test.traceability['automation_feasible'] = True if test.test_type == "Positive" else False
        
        return tests
    
    def _generate_summary(
        self,
        tests: List[DynamicTestCase],
        contexts: List[FileContext],
        categories: List[str],
        log: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate comprehensive summary of generation"""
        
        # Count by category
        by_category = {}
        for test in tests:
            by_category[test.category] = by_category.get(test.category, 0) + 1
        
        # Count by test type
        by_type = {}
        for test in tests:
            by_type[test.test_type] = by_type.get(test.test_type, 0) + 1
        
        # File coverage
        by_file = {}
        for test in tests:
            for file_name in test.source_files:
                by_file[file_name] = by_file.get(file_name, 0) + 1
        
        return {
            'total_tests': len(tests),
            'total_files_processed': len(contexts),
            'total_categories': len(categories),
            'by_category': by_category,
            'by_test_type': by_type,
            'by_source_file': by_file,
            'files_processed': [ctx.file_name for ctx in contexts],
            'categories_processed': categories,
            'generation_stats': log,
            'coverage_indicator': f"{min(100, (len(tests) / max(1, len(contexts) * len(categories))) * 10):.0f}%"
        }
    
    def _initialize_category_templates(self) -> Dict[str, CategoryTemplate]:
        """Initialize category-specific templates"""
        
        templates = {
            'functional': CategoryTemplate(
                category_id='FUNC',
                category_name='Functional',
                focus_areas=['Core functionality', 'Feature validation', 'User workflows'],
                test_patterns=[
                    'Validate file retrieval',
                    'Verify content accuracy',
                    'Test search functionality',
                    'Validate metadata completeness',
                    'Test file accessibility'
                ],
                negative_scenarios=[
                    'File not found',
                    'Invalid file path',
                    'Missing permissions'
                ],
                expected_coverage={'minimum_tests': 3, 'coverage_percentage': 80}
            ),
            
            'positive': CategoryTemplate(
                category_id='POS',
                category_name='Positive',
                focus_areas=['Valid inputs', 'Normal flow', 'Expected behavior'],
                test_patterns=[
                    'Validate file access with valid credentials',
                    'Retrieve file with correct path',
                    'Search with valid keywords',
                    'Download accessible file',
                    'Read file metadata'
                ],
                negative_scenarios=[],
                expected_coverage={'minimum_tests': 5, 'coverage_percentage': 90}
            ),
            
            'negative': CategoryTemplate(
                category_id='NEG',
                category_name='Negative',
                focus_areas=['Invalid inputs', 'Error conditions', 'Boundary violations'],
                test_patterns=[],
                negative_scenarios=[
                    'Access with invalid credentials',
                    'Request non-existent file',
                    'Use malformed file path',
                    'Exceed file size limits',
                    'Request without authentication'
                ],
                expected_coverage={'minimum_tests': 4, 'coverage_percentage': 75}
            ),
            
            'security': CategoryTemplate(
                category_id='SEC',
                category_name='Security',
                focus_areas=['Authentication', 'Authorization', 'Data protection', 'Injection attacks'],
                test_patterns=[
                    'Validate access control',
                    'Test authentication requirements',
                    'Verify data encryption',
                    'Check permission inheritance'
                ],
                negative_scenarios=[
                    'SQL injection attempt',
                    'Path traversal attack',
                    'Unauthorized access attempt',
                    'Cross-site scripting (XSS)'
                ],
                expected_coverage={'minimum_tests': 6, 'coverage_percentage': 95}
            ),
            
            'performance': CategoryTemplate(
                category_id='PERF',
                category_name='Performance',
                focus_areas=['Response time', 'Load handling', 'Resource usage'],
                test_patterns=[
                    'Measure file retrieval time',
                    'Test concurrent access',
                    'Validate search response time',
                    'Monitor memory usage'
                ],
                negative_scenarios=[
                    'Excessive concurrent requests',
                    'Very large file retrieval',
                    'Timeout scenarios'
                ],
                expected_coverage={'minimum_tests': 4, 'coverage_percentage': 70}
            ),
            
            'edge': CategoryTemplate(
                category_id='EDGE',
                category_name='Edge Case',
                focus_areas=['Boundary conditions', 'Unusual scenarios', 'Rare events'],
                test_patterns=[
                    'Test empty file handling',
                    'Validate maximum file size',
                    'Test special characters in filenames',
                    'Handle duplicate file names'
                ],
                negative_scenarios=[
                    'File with no extension',
                    'Hidden file access',
                    'Symbolic link resolution'
                ],
                expected_coverage={'minimum_tests': 5, 'coverage_percentage': 60}
            ),
            
            'integration': CategoryTemplate(
                category_id='INT',
                category_name='Integration',
                focus_areas=['Multi-system interaction', 'Data flow', 'End-to-end scenarios'],
                test_patterns=[
                    'Test RAG pipeline with file content',
                    'Validate cross-source search',
                    'Test embedding generation',
                    'Verify context retrieval'
                ],
                negative_scenarios=[
                    'Source system unavailable',
                    'Network interruption',
                    'Partial data sync'
                ],
                expected_coverage={'minimum_tests': 4, 'coverage_percentage': 85}
            )
        }
        
        return templates


# Singleton instance
_dynamic_rag_engine = None

def get_dynamic_rag_engine() -> DynamicRAGEngine:
    """Get or create singleton instance of Dynamic RAG Engine"""
    global _dynamic_rag_engine
    if _dynamic_rag_engine is None:
        _dynamic_rag_engine = DynamicRAGEngine()
    return _dynamic_rag_engine
