"""
Source-Specific Test Case Generator for RAG Application
Implements Strategy Pattern for generating context-aware, source-specific test cases
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import json


@dataclass
class SourceSpecificTestCase:
    """Enhanced test case structure with source-specific fields"""
    tc_id: str
    category: str
    objective: str
    checklist_item: str
    test_type: str  # "Positive" or "Negative"
    test_scenario: str  # 🔥 NEW: Content before "Test validation:"
    test_case: str  # 🔥 UPDATED: Content after "Test validation:" (cleaned)
    steps: List[str]
    sample_data: str
    expected_result: str
    source_type: str  # "SharePoint", "GitHub", "Jira"
    source_context: Dict[str, Any]  # Real data from source
    priority: str = "High"
    estimated_time: str = "5-10 minutes"
    generated_at: str = ""
    
    def __post_init__(self):
        if not self.generated_at:
            self.generated_at = datetime.now().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary with test_scenario and test_case split"""
        result = asdict(self)
        
        # If test_scenario is not set (old code), split from test_case
        if not result.get('test_scenario') or result['test_scenario'] == result['test_case']:
            # Split the test_case into scenario and validation
            full_description = result['test_case']
            validation_keywords = ['contains', 'has', 'is accessible', 'provides', 'returns', 'includes', 'supports', 'ensures']
            
            test_scenario = full_description
            test_case_only = "Validate expected behavior"
            
            for keyword in validation_keywords:
                if keyword in full_description.lower():
                    idx = full_description.lower().index(keyword)
                    test_scenario = full_description[:idx].strip()
                    test_case_only = full_description[idx:].strip().capitalize()
                    break
            
            result['test_scenario'] = test_scenario
            result['test_case'] = test_case_only
        
        return result


class BaseTestGenerator(ABC):
    """Abstract base class for source-specific test generators"""
    
    def __init__(self, source_data: Dict[str, Any]):
        """
        Initialize generator with actual data from the source
        
        Args:
            source_data: Dictionary containing real data retrieved from the source
                        (e.g., files, folders, metadata from SharePoint)
        """
        self.source_data = source_data
        self.test_counter = 1
        self.source_type = self.get_source_type()
    
    @abstractmethod
    def get_source_type(self) -> str:
        """Return the source type identifier"""
        pass
    
    @abstractmethod
    def generate_data_validation_tests(self) -> List[SourceSpecificTestCase]:
        """Generate tests for data structure validation"""
        pass
    
    @abstractmethod
    def generate_retrieval_tests(self) -> List[SourceSpecificTestCase]:
        """Generate tests for data retrieval"""
        pass
    
    @abstractmethod
    def generate_metadata_tests(self) -> List[SourceSpecificTestCase]:
        """Generate tests for metadata validation"""
        pass
    
    @abstractmethod
    def generate_permission_tests(self) -> List[SourceSpecificTestCase]:
        """Generate tests for access control and permissions"""
        pass
    
    @abstractmethod
    def generate_integration_tests(self) -> List[SourceSpecificTestCase]:
        """Generate RAG integration tests"""
        pass
    
    def generate_all_tests(self) -> List[SourceSpecificTestCase]:
        """Generate all test cases for this source"""
        all_tests = []
        all_tests.extend(self.generate_data_validation_tests())
        all_tests.extend(self.generate_retrieval_tests())
        all_tests.extend(self.generate_metadata_tests())
        all_tests.extend(self.generate_permission_tests())
        all_tests.extend(self.generate_integration_tests())
        
        # Generate additional comprehensive tests based on checklist and data volume
        all_tests.extend(self.generate_comprehensive_checklist_tests())
        
        return all_tests
    
    def generate_comprehensive_checklist_tests(self) -> List[SourceSpecificTestCase]:
        """
        Generate comprehensive test cases based on RAG checklist items
        Each data item gets multiple test scenarios (positive, negative, edge case)
        Covers: data quality, retrieval accuracy, security, performance, integration
        """
        tests = []
        data = self.source_data.get('data', [])
        
        if not data:
            return tests
        
        # Scale test generation based on data volume
        # Generate more tests for smaller datasets, reasonable amount for larger ones
        max_items = min(len(data), 15)  # Test up to 15 items
        
        for idx, item in enumerate(data[:max_items]):
            # ENHANCED: Extract rich file metadata for realistic test generation
            item_name = item.get('name', item.get('title', item.get('key', f'Item_{idx}')))
            item_type = item.get('type', 'file')
            file_path = item.get('path', item.get('full_path', 'root'))
            folder_name = item.get('folder_name', file_path.split('/')[-2] if '/' in file_path else 'root')
            file_extension = item.get('file_type', item.get('file_extension', ''))
            file_size = item.get('size', 'unknown')
            file_context = item.get('context', f"File '{item_name}'")
            last_modified = item.get('last_modified', 'unknown')
            
            # 1. FILE-SPECIFIC: Data completeness test with actual file details
            test_description = f"Verify file '{item_name}' ({file_extension}) in folder '{folder_name}' contains complete metadata"
            test_scenario, test_case = self._split_test_description(test_description)
            
            tests.append(SourceSpecificTestCase(
                tc_id=self._generate_test_id(f"{self.source_type[:3].upper()}-DATA"),
                category=f"{self.source_type} File Validation",
                objective=f"Validate file '{item_name}' in folder '{folder_name}' has complete metadata and is accessible",
                checklist_item="File exists with complete metadata and is accessible",
                test_type="Positive",
                test_scenario=test_scenario,
                test_case=test_case,
                steps=[
                    f"1. Navigate to folder: '{folder_name}' in {self.source_type}",
                    f"2. Locate and retrieve file: '{item_name}' ({file_extension})",
                    "3. Validate file properties: name, path, type, size, last modified date",
                    "4. Check file is accessible and downloadable",
                    "5. Verify no permission or access errors"
                ],
                sample_data=json.dumps({
                    'file_name': item_name,
                    'folder': folder_name,
                    'full_path': file_path,
                    'file_type': file_extension,
                    'size': str(file_size),
                    'last_modified': last_modified,
                    'expected_fields': ['name', 'path', 'type', 'size', 'modifiedDate']
                }, indent=2),
                expected_result=f"File '{item_name}' ({file_extension}) found in folder '{folder_name}' with complete metadata. File is accessible and downloadable.",
                source_type=self.source_type,
                source_context={
                    'file_name': item_name,
                    'folder_name': folder_name,
                    'file_path': file_path,
                    'file_type': file_extension
                },
                priority="High"
            ))
            
            # 2. FILE-SPECIFIC: RAG content extraction test (only for first 8 items)
            if idx < 8:
                tests.append(SourceSpecificTestCase(
                    tc_id=self._generate_test_id(f"{self.source_type[:3].upper()}-RAG"),
                    category=f"{self.source_type} Content Extraction",
                    objective=f"Extract and index content from '{item_name}' ({file_extension}) in folder '{folder_name}'",
                    checklist_item="RAG extracts and indexes file content correctly for semantic search",
                    test_type="Positive",
                    test_case=f"Extract text content from '{item_name}' ({file_extension}) and verify RAG retrieval",
                    steps=[
                        f"1. Open file '{item_name}' from folder '{folder_name}'",
                        f"2. Extract text content (handle {file_extension} format)",
                        f"3. Generate embeddings for extracted content",
                        f"4. Store in vector database with metadata (file name, path, folder)",
                        f"5. Query: 'Show content from {item_name} in {folder_name}'",
                        "6. Verify file appears in top-5 results with relevance score >0.7",
                        "7. Confirm returned metadata matches original file details"
                    ],
                    sample_data=json.dumps({
                        'file_name': item_name,
                        'folder': folder_name,
                        'full_path': file_path,
                        'file_type': file_extension,
                        'query': f"content from {item_name}",
                        'expected_file': item_name,
                        'min_relevance_score': 0.7
                    }, indent=2),
                    expected_result=f"Content extracted from '{item_name}' ({file_extension}). File retrieved via RAG with score >0.7. Metadata accurate.",
                    source_type=self.source_type,
                    source_context={
                        'file_name': item_name,
                        'folder_name': folder_name,
                        'file_type': file_extension,
                        'test_type': 'content_extraction'
                    },
                    priority="Critical"
                ))
            
            # 3. FILE-SPECIFIC: Error handling test for corrupted/inaccessible files (only for first 5 items)
            if idx < 5:
                tests.append(SourceSpecificTestCase(
                    tc_id=self._generate_test_id(f"{self.source_type[:3].upper()}-ERR"),
                    category=f"{self.source_type} Error Handling",
                    objective=f"Test system behavior when file '{item_name}' is corrupted or inaccessible",
                    checklist_item="System handles corrupted/inaccessible files gracefully without crashing",
                    test_type="Negative",
                    test_case=f"Attempt to extract content from corrupted version of '{item_name}' ({file_extension}) in folder '{folder_name}'",
                    steps=[
                        f"1. Navigate to folder '{folder_name}'",
                        f"2. Simulate file '{item_name}' being corrupted or locked",
                        f"3. Attempt to read/extract content from '{item_name}'",
                        "4. Verify system logs appropriate error message",
                        "5. Ensure system doesn't crash or freeze",
                        f"6. Confirm file '{item_name}' is skipped with error logged",
                        "7. Verify other files in folder continue processing normally"
                    ],
                    sample_data=json.dumps({
                        'file_name': item_name,
                        'folder': folder_name,
                        'file_path': file_path,
                        'file_type': file_extension,
                        'error_scenario': 'file_corrupted_or_locked',
                        'expected_behavior': 'log_error_and_skip'
                    }, indent=2),
                    expected_result=f"System handles corrupted '{item_name}' gracefully. Error logged. File skipped. No crash or pipeline failure.",
                    source_type=self.source_type,
                    source_context={
                        'test_scenario': 'file_corruption',
                        'file_name': item_name,
                        'folder_name': folder_name
                    },
                    priority="High"
                ))
            
            # 4. Edge Case: Special characters (only for first 3 items)
            if idx < 3 and item_name:
                tests.append(SourceSpecificTestCase(
                    tc_id=self._generate_test_id(f"{self.source_type[:3].upper()}-EDGE"),
                    category=f"{self.source_type} Edge Cases",
                    objective=f"Validate handling of special characters in '{item_name}'",
                    checklist_item="System handles special characters, unicode, and encoding correctly",
                    test_type="Negative",
                    test_case=f"Process '{item_name}' containing special/unicode characters",
                    steps=[
                        f"1. Retrieve {item_type} '{item_name}'",
                        "2. Check for special characters: @, #, $, %, &, unicode",
                        "3. Process through RAG pipeline (embedding + storage)",
                        "4. Query to retrieve the item",
                        "5. Verify no encoding errors or data corruption"
                    ],
                    sample_data=json.dumps({
                        'item_name': item_name,
                        'special_chars_test': 'Test with: @#$%^&*()[]{}',
                        'unicode_test': 'Test with: 你好, मनमस्ते, привет'
                    }, indent=2),
                    expected_result=f"'{item_name}' processed correctly. No encoding errors. Special characters preserved.",
                    source_type=self.source_type,
                    source_context={'test_scenario': 'special_characters', 'item': item_name},
                    priority="Medium"
                ))
        
        # 5. Additional Security & Performance Tests (limit to 3 each)
        if len(data) > 0:
            # Security: Injection test
            tests.append(SourceSpecificTestCase(
                tc_id=self._generate_test_id(f"{self.source_type[:3].upper()}-SEC"),
                category=f"{self.source_type} Security",
                objective="Test protection against injection attacks",
                checklist_item="System sanitizes inputs and prevents code injection",
                test_type="Negative", 
                test_case="Attempt query with SQL/NoSQL injection patterns",
                steps=[
                    "1. Submit malicious query: \"'; DROP TABLE users; --\"",
                    "2. Submit NoSQL injection: \"{ $ne: null }\"",
                    "3. Verify query is sanitized/rejected",
                    "4. Check no database modification occurred",
                    "5. Ensure appropriate security log entry created"
                ],
                sample_data=json.dumps({
                    'malicious_queries': [
                        "'; DROP TABLE users; --",
                        "{ $ne: null }",
                        "<script>alert('XSS')</script>"
                    ]
                }, indent=2),
                expected_result="All injection attempts blocked. System remains secure. Security events logged.",
                source_type=self.source_type,
                source_context={'test_type': 'security_injection'},
                priority="Critical"
            ))
            
            # Performance: Load test
            tests.append(SourceSpecificTestCase(
                tc_id=self._generate_test_id(f"{self.source_type[:3].upper()}-PERF"),
                category=f"{self.source_type} Performance",
                objective="Validate system performance under concurrent load",
                checklist_item="RAG system handles 10+ concurrent queries without degradation",
                test_type="Positive",
                test_case=f"Execute 15 concurrent queries against {self.source_type} data",
                steps=[
                    f"1. Prepare 15 diverse queries for {self.source_type} content",
                    "2. Execute all queries concurrently (parallel threads)",
                    "3. Measure average response time per query",
                    "4. Check all queries complete successfully",
                    "5. Verify no timeouts or resource exhaustion"
                ],
                sample_data=json.dumps({
                    'concurrent_queries': 15,
                    'max_acceptable_response_time': '2 seconds',
                    'data_source': self.source_type
                }, indent=2),
                expected_result="All 15 queries complete within 2 seconds each. System remains responsive.",
                source_type=self.source_type,
                source_context={'test_type': 'concurrent_load'},
                priority="Medium"
            ))
            
            # Integration: End-to-end flow with ACTUAL FILE
            first_item = data[0] if len(data) > 0 else {'name': 'sample_file.docx'}
            actual_file_name = first_item.get('name', 'sample_file.docx')
            actual_folder = first_item.get('folder_name', 'Documents')
            actual_file_type = first_item.get('file_type', first_item.get('file_extension', '.docx'))
            
            tests.append(SourceSpecificTestCase(
                tc_id=self._generate_test_id(f"{self.source_type[:3].upper()}-E2E"),
                category=f"{self.source_type} Integration",
                objective=f"Test complete RAG flow using actual file '{actual_file_name}' from folder '{actual_folder}'",
                checklist_item="End-to-end RAG pipeline works correctly with real data",
                test_type="Positive",
                test_case=f"Complete RAG workflow: Extract content from '{actual_file_name}' ({actual_file_type}) in '{actual_folder}' → Index → Query → Generate Response",
                steps=[
                    f"1. Connect to {self.source_type} and navigate to folder '{actual_folder}'",
                    f"2. Fetch file '{actual_file_name}' ({actual_file_type})",
                    f"3. Extract and chunk content from '{actual_file_name}'",
                    "4. Generate embeddings using Azure OpenAI",
                    "5. Store in vector database with metadata (file name, folder, path)",
                    f"6. Execute query: 'What is in {actual_file_name}?'",
                    f"7. Retrieve relevant chunks (should include content from '{actual_file_name}')",
                    f"8. Generate LLM response citing '{actual_file_name}'",
                    f"9. Verify citation includes: file name, folder, and accurate content references"
                ],
                sample_data=json.dumps({
                    'source': self.source_type,
                    'folder': actual_folder,
                    'file_name': actual_file_name,
                    'file_type': actual_file_type,
                    'query': f'What is the content of {actual_file_name}?',
                    'expected_components': ['retrieval', 'embedding', 'generation', 'citation'],
                    'expected_citation_format': f'{actual_file_name} (in folder: {actual_folder})'
                }, indent=2),
                expected_result=f"E2E RAG flow completes successfully. Response generated with accurate citation to '{actual_file_name}' in folder '{actual_folder}'. Content from this specific file is retrieved and referenced.",
                source_type=self.source_type,
                source_context={
                    'test_type': 'e2e_integration',
                    'actual_file': actual_file_name,
                    'actual_folder': actual_folder
                },
                priority="Critical"
            ))
        
        return tests
    
    def _generate_test_id(self, prefix: str) -> str:
        """Generate unique test ID"""
        test_id = f"{prefix}-{self.test_counter:04d}"
        self.test_counter += 1
        return test_id
    
    def _split_test_description(self, description: str) -> tuple[str, str]:
        """
        Split test description into test_scenario and test_case
        
        Returns: (test_scenario, test_case)
        - test_scenario: High-level description (e.g., "Verify file X in folder Y")
        - test_case: Specific validation (e.g., "Contains complete metadata")
        """
        # Pattern: "Verify <scenario> <validation>"
        # Extract scenario part (before validation keywords)
        validation_keywords = ['contains', 'has', 'is accessible', 'provides', 'returns', 'includes', 'supports', 'ensures']
        
        for keyword in validation_keywords:
            if keyword in description.lower():
                # Find the position of the keyword
                idx = description.lower().index(keyword)
                test_scenario = description[:idx].strip()
                test_case = description[idx:].strip().capitalize()
                return test_scenario, test_case
        
        # Fallback: use entire description as both
        return description, "Validate expected behavior"
    
    def _inspect_data_schema(self) -> Dict[str, Any]:
        """Inspect the structure of source data"""
        if not self.source_data or 'data' not in self.source_data:
            return {}
        
        data = self.source_data.get('data', [])
        if not data:
            return {}
        
        # Analyze first item to understand schema
        sample = data[0] if isinstance(data, list) else data
        
        return {
            'total_items': len(data) if isinstance(data, list) else 1,
            'sample_fields': list(sample.keys()) if isinstance(sample, dict) else [],
            'item_types': self._get_item_types(data),
            'has_metadata': 'metadata' in sample if isinstance(sample, dict) else False
        }
    
    def _get_item_types(self, data: List[Dict]) -> Dict[str, int]:
        """Get distribution of item types in data"""
        type_counts = {}
        for item in data:
            item_type = item.get('type', 'unknown')
            type_counts[item_type] = type_counts.get(item_type, 0) + 1
        return type_counts
    
    def _extract_actual_attributes(self, field_name: str, max_items: int = 10) -> List[Any]:
        """
        Extract actual attribute values from source data
        
        Args:
            field_name: Name of field to extract (e.g., 'name', 'type', 'status')
            max_items: Maximum number of items to extract
            
        Returns:
            List of actual values from API response
        """
        data = self.source_data.get('data', [])
        if not data:
            return []
        
        values = []
        for item in data[:max_items]:
            if isinstance(item, dict) and field_name in item:
                values.append(item[field_name])
        
        return values
    
    def _generate_invalid_value_from_actual(self, field_name: str, strategy: str = 'append') -> Optional[str]:
        """
        Generate realistic invalid test value based on actual data patterns
        
        Args:
            field_name: Field to generate invalid value for
            strategy: 'append' (add suffix), 'scramble' (modify), or 'swap' (replace)
            
        Returns:
            Generated invalid value derived from actual data
        """
        actual_values = self._extract_actual_attributes(field_name, max_items=1)
        
        if not actual_values:
            return None
        
        actual_value = str(actual_values[0])
        
        if strategy == 'append':
            return actual_value + "_invalid_xyz"
        elif strategy == 'scramble':
            if len(actual_value) > 3:
                # Reverse middle portion
                mid = len(actual_value) // 2
                return actual_value[:mid] + actual_value[mid:][::-1]
            return actual_value + "xxx"
        elif strategy == 'swap':
            # Replace alphanum with underscores
            return ''.join(['_' if c.isalnum() else c for c in actual_value])
        
        return actual_value + "_invalid"
    
    def generate_exhaustive_checklist_tests(self, test_type_details: List[Dict[str, Any]]) -> List[SourceSpecificTestCase]:
        """
        Generate exhaustive test cases based on selected checklist items (AI Mode)
        
        This method creates comprehensive, detailed tests for each checklist item:
        - For each checklist item, generates 3-5 test scenarios
        - Uses actual data from the source to create realistic tests
        - Creates both positive and negative test cases
        - Generates edge cases and boundary conditions
        - Includes integration and performance tests
        
        Args:
            test_type_details: List of test types with their checklist items
                Format: [{'id': 'data_validation', 'name': 'Data Validation', 
                         'checklist': ['item1', 'item2', ...]}]
        
        Returns:
            List of exhaustive test cases covering all checklist items
        """
        tests = []
        data = self.source_data.get('data', [])
        
        if not data:
            return tests
        
        # Collect all checklist items from all test types
        all_checklist_items = []
        for test_type in test_type_details:
            test_type_name = test_type.get('name', 'General')
            test_type_id = test_type.get('id', 'general')
            checklist = test_type.get('checklist', [])
            
            for checklist_item in checklist:
                all_checklist_items.append({
                    'type_name': test_type_name,
                    'type_id': test_type_id,
                    'item': checklist_item
                })
        
        print(f"[EXHAUSTIVE GENERATION] Processing {len(all_checklist_items)} checklist items")
        print(f"[EXHAUSTIVE GENERATION] Using {len(data)} data items from {self.source_type}")
        
        # Generate tests for each checklist item
        for idx, checklist_entry in enumerate(all_checklist_items):
            test_type_name = checklist_entry['type_name']
            checklist_item = checklist_entry['item']
            
            # Sample data items (use different items for variety)
            data_sample = data[idx % len(data)] if data else {}
            item_name = data_sample.get('name', data_sample.get('title', data_sample.get('key', f'Item_{idx}')))
            item_type = data_sample.get('type', 'item')
            
            # 1. Positive Test: Validate checklist item works correctly
            tests.append(SourceSpecificTestCase(
                tc_id=self._generate_test_id(f"{self.source_type[:3].upper()}-CHK-POS"),
                category=f"{self.source_type} - {test_type_name}",
                objective=f"Validate: {checklist_item}",
                checklist_item=checklist_item,
                test_type="Positive",
                test_case=f"Verify {checklist_item} for '{item_name}'",
                steps=[
                    f"1. Retrieve {item_type} '{item_name}' from {self.source_type}",
                    f"2. Validate: {checklist_item}",
                    "3. Check all requirements are met",
                    "4. Verify expected behavior occurs",
                    "5. Confirm data integrity maintained"
                ],
                sample_data=json.dumps({
                    'source': self.source_type,
                    'item': item_name,
                    'item_type': item_type,
                    'checklist_item': checklist_item,
                    'actual_data': {k: str(v)[:50] for k, v in list(data_sample.items())[:5]} if isinstance(data_sample, dict) else {}
                }, indent=2),
                expected_result=f"✓ {checklist_item} - Validation passes for '{item_name}'",
                source_type=self.source_type,
                source_context={'checklist_item': checklist_item, 'item': item_name},
                priority="High"
            ))
            
            # 2. Negative Test: Test failure scenario
            tests.append(SourceSpecificTestCase(
                tc_id=self._generate_test_id(f"{self.source_type[:3].upper()}-CHK-NEG"),
                category=f"{self.source_type} - {test_type_name}",
                objective=f"Test failure scenario for: {checklist_item}",
                checklist_item=checklist_item,
                test_type="Negative",
                test_case=f"Verify system handles violation of: {checklist_item}",
                steps=[
                    f"1. Create scenario that violates: {checklist_item}",
                    f"2. Attempt to process '{item_name}' with violation",
                    "3. Verify appropriate error/warning is raised",
                    "4. Ensure system fails gracefully (no crash)",
                    "5. Check error message is clear and actionable"
                ],
                sample_data=json.dumps({
                    'source': self.source_type,
                    'item': item_name,
                    'violation_scenario': checklist_item,
                    'expected_behavior': 'Graceful failure with clear error message'
                }, indent=2),
                expected_result=f"System detects violation of '{checklist_item}' and handles gracefully",
                source_type=self.source_type,
                source_context={'checklist_item': checklist_item, 'test_scenario': 'violation'},
                priority="High"
            ))
            
            # 3. Edge Case Test (for every 2nd checklist item)
            if idx % 2 == 0:
                tests.append(SourceSpecificTestCase(
                    tc_id=self._generate_test_id(f"{self.source_type[:3].upper()}-CHK-EDGE"),
                    category=f"{self.source_type} - {test_type_name}",
                    objective=f"Test boundary conditions for: {checklist_item}",
                    checklist_item=checklist_item,
                    test_type="Negative",
                    test_case=f"Test edge cases and boundary conditions for: {checklist_item}",
                    steps=[
                        f"1. Identify boundary conditions related to: {checklist_item}",
                        f"2. Test with empty data for '{item_name}'",
                        "3. Test with maximum size/length data",
                        "4. Test with special characters and unicode",
                        "5. Verify system handles all edge cases correctly"
                    ],
                    sample_data=json.dumps({
                        'edge_cases': [
                            'Empty/null values',
                            'Maximum length strings',
                            'Special characters: @#$%^&*()',
                            'Unicode: 你好, مرحبا, Здравствуйте'
                        ],
                        'checklist_item': checklist_item
                    }, indent=2),
                    expected_result=f"All edge cases handled correctly for: {checklist_item}",
                    source_type=self.source_type,
                    source_context={'checklist_item': checklist_item, 'test_type': 'edge_case'},
                    priority="Medium"
                ))
            
            # 4. Integration Test (for every 3rd checklist item)
            if idx % 3 == 0:
                tests.append(SourceSpecificTestCase(
                    tc_id=self._generate_test_id(f"{self.source_type[:3].upper()}-CHK-INT"),
                    category=f"{self.source_type} - {test_type_name}",
                    objective=f"Test RAG integration for: {checklist_item}",
                    checklist_item=checklist_item,
                    test_type="Positive",
                    test_case=f"Verify {checklist_item} works in complete RAG pipeline",
                    steps=[
                        f"1. Ingest '{item_name}' into RAG system",
                        f"2. Ensure {checklist_item} maintained during ingestion",
                        "3. Execute query to retrieve this item",
                        f"4. Verify {checklist_item} in retrieved results",
                        "5. Confirm LLM response uses this data correctly"
                    ],
                    sample_data=json.dumps({
                        'source': self.source_type,
                        'item': item_name,
                        'rag_pipeline_stages': ['ingest', 'embed', 'store', 'query', 'retrieve', 'generate'],
                        'checklist_validation': checklist_item
                    }, indent=2),
                    expected_result=f"'{checklist_item}' validated successfully through entire RAG pipeline",
                    source_type=self.source_type,
                    source_context={'checklist_item': checklist_item, 'test_type': 'rag_integration'},
                    priority="Critical"
                ))
        
        # 5. Additional Cross-Checklist Integration Tests
        if len(all_checklist_items) > 1:
            # Test that combines multiple checklist items
            first_item = all_checklist_items[0]
            second_item = all_checklist_items[min(1, len(all_checklist_items) - 1)]
            
            tests.append(SourceSpecificTestCase(
                tc_id=self._generate_test_id(f"{self.source_type[:3].upper()}-CHK-MULTI"),
                category=f"{self.source_type} - Multi-Checklist Integration",
                objective=f"Validate multiple checklist items work together",
                checklist_item=f"Combined: {first_item['item']} AND {second_item['item']}",
                test_type="Positive",
                test_case=f"Verify system satisfies multiple requirements simultaneously",
                steps=[
                    f"1. Validate: {first_item['item']}",
                    f"2. Validate: {second_item['item']}",
                    "3. Verify both requirements met together",
                    "4. Check for no conflicts or interference",
                    "5. Confirm combined behavior is correct"
                ],
                sample_data=json.dumps({
                    'checklist_items': [first_item['item'], second_item['item']],
                    'test_type': 'multi_requirement_validation'
                }, indent=2),
                expected_result=f"Both requirements satisfied: {first_item['item']} ✓ AND {second_item['item']} ✓",
                source_type=self.source_type,
                source_context={'test_type': 'multi_checklist'},
                priority="High"
            ))
        
        print(f"[EXHAUSTIVE GENERATION] ✅ Generated {len(tests)} exhaustive tests for {len(all_checklist_items)} checklist items")
        print(f"[EXHAUSTIVE GENERATION] Breakdown: {len([t for t in tests if t.test_type == 'Positive'])} Positive, {len([t for t in tests if t.test_type == 'Negative'])} Negative")
        
        return tests


class SharePointTestGenerator(BaseTestGenerator):
    """Generate SharePoint-specific test cases based on actual SharePoint data"""
    
    def get_source_type(self) -> str:
        return "SharePoint"
    
    def generate_data_validation_tests(self) -> List[SourceSpecificTestCase]:
        """Generate SharePoint folder/file structure validation tests"""
        tests = []
        schema = self._inspect_data_schema()
        
        # Get real folders and files from source data
        data = self.source_data.get('data', [])
        folders = [item for item in data if item.get('type') == 'folder' or item.get('is_folder')]
        files = [item for item in data if item.get('type') == 'document' or not item.get('is_folder')]
        
        # Positive Test: Folder Structure Validation
        if folders:
            folder_names = [f.get('name', 'Unknown') for f in folders[:5]]
            tests.append(SourceSpecificTestCase(
                tc_id=self._generate_test_id("SP-FOLDER"),
                category="SharePoint Data Validation",
                objective="Validate SharePoint folder hierarchy and structure",
                checklist_item="Site → Document Library → Folders → Files hierarchy is preserved",
                test_type="Positive",
                test_case=f"Verify folder structure contains expected folders: {', '.join(folder_names)}",
                steps=[
                    "1. Connect to SharePoint site using Graph API",
                    "2. Navigate to Document Library 'Documents'",
                    f"3. Verify presence of folders: {', '.join(folder_names)}",
                    "4. Check folder metadata (name, path, child_count)",
                    "5. Validate folder hierarchy depth and structure"
                ],
                sample_data=json.dumps({
                    'site_url': self.source_data.get('data_source', 'SharePoint Site'),
                    'library': 'Documents',
                    'folders': folder_names,
                    'total_folders': len(folders),
                    'folder_details': [{'name': f.get('name'), 'path': f.get('path')} for f in folders[:3]]
                }, indent=2),
                expected_result=f"All {len(folders)} folders are accessible with correct metadata. Folder names match expected values.",
                source_type=self.source_type,
                source_context={
                    'total_folders': len(folders),
                    'folder_names': folder_names,
                    'site': self.source_data.get('data_source')
                }
            ))
        
        # Negative Test: Invalid Folder Access (derived from actual data)
        # Generate invalid path by modifying an actual folder name
        if folders:
            actual_folder = folders[0].get('name', 'Documents')
            invalid_folder = actual_folder + "_NonExistent_XYZ"
            actual_path = folders[0].get('path', '/Documents')
            invalid_path = actual_path.replace(actual_folder, invalid_folder)
        else:
            invalid_folder = "InvalidFolder_XYZ"
            invalid_path = "/Documents/General/InvalidFolder_XYZ"
        
        tests.append(SourceSpecificTestCase(
            tc_id=self._generate_test_id("SP-FOLDER"),
            category="SharePoint Data Validation",
            objective="Validate error handling for non-existent folders",
            checklist_item="System handles requests for non-existent folders gracefully",
            test_type="Negative",
            test_case=f"Attempt to access non-existent folder '{invalid_folder}'",
            steps=[
                "1. Connect to SharePoint site",
                f"2. Request folder path: '{invalid_path}'",
                "3. Verify 404 or appropriate error response",
                "4. Check error message is user-friendly",
                "5. Ensure no system crash or data leakage"
            ],
            sample_data=json.dumps({
                'invalid_folder_path': invalid_path,
                'invalid_folder_name': invalid_folder,
                'derived_from_actual': actual_folder if folders else None,
                'expected_error': 'Folder not found'
            }, indent=2),
            expected_result="System returns 404 error with message 'Folder not found'. No crash or sensitive data exposure.",
            source_type=self.source_type,
            source_context={'test_scenario': 'invalid_folder_access', 'derived_from': actual_folder if folders else None}
        ))
        
        # File Type Validation (Positive)
        if files:
            file_types = {}
            for f in files:
                name = f.get('name', '')
                ext = name.split('.')[-1].lower() if '.' in name else 'unknown'
                file_types[ext] = file_types.get(ext, 0) + 1
            
            sample_files = [{'name': f.get('name'), 'type': f.get('name', '').split('.')[-1] if '.' in f.get('name', '') else 'unknown'} 
                          for f in files[:5]]
            
            tests.append(SourceSpecificTestCase(
                tc_id=self._generate_test_id("SP-FILE"),
                category="SharePoint File Type Validation",
                objective="Validate supported file types are correctly identified",
                checklist_item="PDF, Word (.docx), Excel (.xlsx), ZIP files are recognized",
                test_type="Positive",
                test_case=f"Verify file type detection for {len(files)} files with types: {', '.join(file_types.keys())}",
                steps=[
                    "1. Retrieve file list from SharePoint",
                    f"2. Identify files: {', '.join([f['name'] for f in sample_files[:3]])}",
                    "3. Validate file extension extraction",
                    "4. Check MIME type mapping",
                    "5. Verify file size is parseable (KB/MB format)"
                ],
                sample_data=json.dumps({
                    'total_files': len(files),
                    'file_types_detected': file_types,
                    'sample_files': sample_files
                }, indent=2),
                expected_result=f"All file types correctly identified. Distribution: {file_types}",
                source_type=self.source_type,
                source_context={
                    'file_count': len(files),
                    'file_types': file_types,
                    'sample_files': sample_files
                }
            ))
        
        return tests
    
    def generate_retrieval_tests(self) -> List[SourceSpecificTestCase]:
        """Generate SharePoint retrieval tests"""
        tests = []
        data = self.source_data.get('data', [])
        
        if not data:
            return tests
        
        # Positive: Successful retrieval
        real_items = [{'name': item.get('name'), 'type': item.get('type', 'document')} for item in data[:3]]
        
        tests.append(SourceSpecificTestCase(
            tc_id=self._generate_test_id("SP-RETR"),
            category="SharePoint Retrieval",
            objective="Validate RAG can retrieve and process SharePoint documents",
            checklist_item="Documents are fetched, parsed, and embedded into vector store",
            test_type="Positive",
            test_case=f"Retrieve and process {len(data)} items from SharePoint for RAG ingestion",
            steps=[
                "1. Authenticate to SharePoint using OAuth token",
                f"2. Fetch items from site: {self.source_data.get('data_source', 'SharePoint')}",
                f"3. Process items: {', '.join([item['name'] for item in real_items])}",
                "4. Extract text content from documents",
                "5. Generate embeddings using Azure OpenAI",
                "6. Store in vector database with metadata"
            ],
            sample_data=json.dumps({
                'source': self.source_data.get('data_source'),
                'total_items': len(data),
                'sample_items': real_items,
                'processing': {
                    'text_extraction': 'PyPDF2 for PDF, python-docx for Word',
                    'embedding_model': 'text-embedding-ada-002',
                    'chunk_size': 512
                }
            }, indent=2),
            expected_result=f"Successfully retrieved and processed all {len(data)} items. Embeddings generated and stored.",
            source_type=self.source_type,
            source_context={'items_to_process': real_items}
        ))
        
        # Negative: Large file handling
        large_files = [f for f in data if f.get('size', '').endswith('MB') and 
                      float(f.get('size', '0 MB').split()[0]) > 10]
        
        if large_files:
            tests.append(SourceSpecificTestCase(
                tc_id=self._generate_test_id("SP-RETR"),
                category="SharePoint Retrieval",
                objective="Validate handling of large files exceeding size limits",
                checklist_item="Files >10MB are handled with appropriate warnings/chunking",
                test_type="Negative",
                test_case=f"Process large file: {large_files[0].get('name')} ({large_files[0].get('size')})",
                steps=[
                    f"1. Attempt to retrieve large file: {large_files[0].get('name')}",
                    "2. Check if file size exceeds configured limit (10MB)",
                    "3. Verify warning message is logged",
                    "4. Validate chunking strategy is applied",
                    "5. Ensure system doesn't crash or timeout"
                ],
                sample_data=json.dumps({
                    'large_file': large_files[0],
                    'size_limit': '10MB',
                    'strategy': 'Split into chunks or skip with warning'
                }, indent=2),
                expected_result="Large file is either chunked correctly or skipped with clear warning message. No system crash.",
                source_type=self.source_type,
                source_context={'large_file': large_files[0]}
            ))
        
        return tests
    
    def generate_metadata_tests(self) -> List[SourceSpecificTestCase]:
        """Generate SharePoint metadata validation tests"""
        tests = []
        data = self.source_data.get('data', [])
        
        if not data:
            return tests
        
        sample_item = data[0]
        
        # Positive: Metadata extraction
        tests.append(SourceSpecificTestCase(
            tc_id=self._generate_test_id("SP-META"),
            category="SharePoint Metadata Validation",
            objective="Validate metadata extraction from SharePoint documents",
            checklist_item="File name, path, size, last_modified, author are correctly extracted",
            test_type="Positive",
            test_case=f"Extract and validate metadata for: {sample_item.get('name')}",
            steps=[
                f"1. Retrieve file: {sample_item.get('name')}",
                "2. Extract metadata fields: name, path, size, last_modified",
                f"3. Verify path: {sample_item.get('path', 'N/A')}",
                f"4. Validate size format: {sample_item.get('size', 'N/A')}",
                f"5. Check last_modified date: {sample_item.get('last_modified', 'N/A')}"
            ],
            sample_data=json.dumps({
                'file': sample_item.get('name'),
                'expected_metadata': {
                    'name': sample_item.get('name'),
                    'path': sample_item.get('path'),
                    'size': sample_item.get('size'),
                    'last_modified': sample_item.get('last_modified'),
                    'type': sample_item.get('type')
                }
            }, indent=2),
            expected_result="All metadata fields extracted correctly and match expected format.",
            source_type=self.source_type,
            source_context={'sample_metadata': sample_item}
        ))
        
        return tests
    
    def generate_permission_tests(self) -> List[SourceSpecificTestCase]:
        """Generate SharePoint permission/RBAC tests"""
        tests = []
        
        # Positive: Authorized access
        tests.append(SourceSpecificTestCase(
            tc_id=self._generate_test_id("SP-PERM"),
            category="SharePoint Permissions & RBAC",
            objective="Validate role-based access control for SharePoint documents",
            checklist_item="Users with valid permissions can access documents",
            test_type="Positive",
            test_case="Access SharePoint documents with valid OAuth token and permissions",
            steps=[
                "1. Authenticate user with app registration credentials",
                "2. Verify access token contains required scopes (Sites.Read.All)",
                "3. Attempt to read documents from library",
                "4. Validate successful response (200 OK)",
                "5. Check user can see only permitted documents"
            ],
            sample_data=json.dumps({
                'auth_method': 'OAuth 2.0 with MSAL',
                'required_scopes': ['Sites.Read.All', 'Files.Read.All'],
                'tenant_id': 'bdcfaa46-3f69-4dfd-b3f7-c582bdfbb820'
            }, indent=2),
            expected_result="User successfully accesses permitted documents. No 403 Forbidden errors.",
            source_type=self.source_type,
            source_context={'permission_model': 'OAuth RBAC'}
        ))
        
        # Negative: Unauthorized access
        tests.append(SourceSpecificTestCase(
            tc_id=self._generate_test_id("SP-PERM"),
            category="SharePoint Permissions & RBAC",
            objective="Validate system prevents unauthorized access",
            checklist_item="Users without permissions receive 403 Forbidden error",
            test_type="Negative",
            test_case="Attempt to access SharePoint with invalid/expired token",
            steps=[
                "1. Use expired or invalid OAuth token",
                "2. Attempt to fetch documents",
                "3. Verify 401 Unauthorized or 403 Forbidden response",
                "4. Check error message indicates authentication failure",
                "5. Ensure no document data is leaked in error response"
            ],
            sample_data=json.dumps({
                'invalid_token': 'expired_token_xyz',
                'expected_error': '401 Unauthorized or 403 Forbidden'
            }, indent=2),
            expected_result="System denies access with 401/403 error. No data leakage in error response.",
            source_type=self.source_type,
            source_context={'security_test': 'unauthorized_access'}
        ))
        
        return tests
    
    def generate_integration_tests(self) -> List[SourceSpecificTestCase]:
        """Generate SharePoint RAG integration tests"""
        tests = []
        data = self.source_data.get('data', [])
        
        if not data:
            return tests
        
        # Positive: End-to-end RAG workflow
        sample_files = [f.get('name') for f in data[:3] if not f.get('is_folder')]
        
        tests.append(SourceSpecificTestCase(
            tc_id=self._generate_test_id("SP-RAG"),
            category="SharePoint RAG Integration",
            objective="Validate end-to-end RAG workflow with SharePoint data",
            checklist_item="User query retrieves relevant SharePoint documents and generates accurate response",
            test_type="Positive",
            test_case=f"Query RAG system about content from SharePoint files: {', '.join(sample_files[:2])}",
            steps=[
                "1. Ingest SharePoint documents into vector store",
                f"2. User asks: 'What information is in {sample_files[0] if sample_files else 'the documents'}?'",
                "3. System generates query embedding",
                "4. Retrieve top-k similar documents from vector store",
                "5. Generate response using LLM with retrieved context",
                "6. Verify response cites SharePoint source documents"
            ],
            sample_data=json.dumps({
                'user_query': f'What information is available about {sample_files[0] if sample_files else "testing"}?',
                'retrieved_docs': sample_files[:3],
                'source': self.source_data.get('data_source')
            }, indent=2),
            expected_result="RAG system retrieves relevant SharePoint documents and generates accurate response with citations.",
            source_type=self.source_type,
            source_context={'rag_workflow': 'end_to_end', 'sample_query': sample_files}
        ))
        
        return tests


class GitHubTestGenerator(BaseTestGenerator):
    """Generate GitHub-specific test cases based on actual repository data"""
    
    def get_source_type(self) -> str:
        return "GitHub"
    
    def generate_data_validation_tests(self) -> List[SourceSpecificTestCase]:
        """Generate GitHub repository structure validation tests"""
        tests = []
        data = self.source_data.get('data', [])
        
        # Extract repository information
        repos = []
        branches = []
        files = []
        
        for item in data:
            if item.get('type') == 'repository':
                repos.append(item)
            elif item.get('type') == 'branch':
                branches.append(item)
            elif item.get('type') in ['file', 'code']:
                files.append(item)
        
        # Positive: Repository structure validation
        if repos:
            repo_names = [r.get('name', 'Unknown') for r in repos[:5]]
            tests.append(SourceSpecificTestCase(
                tc_id=self._generate_test_id("GH-REPO"),
                category="GitHub Repository Validation",
                objective="Validate GitHub repository structure and metadata",
                checklist_item="Repositories are accessible with correct metadata (name, description, language)",
                test_type="Positive",
                test_case=f"Verify repository structure for: {', '.join(repo_names)}",
                steps=[
                    "1. Connect to GitHub using Personal Access Token",
                    f"2. Fetch repositories: {', '.join(repo_names)}",
                    "3. Validate repository metadata (name, description, stars, language)",
                    "4. Check default branch (main/master)",
                    "5. Verify README.md exists"
                ],
                sample_data=json.dumps({
                    'repositories': repo_names,
                    'total_repos': len(repos),
                    'sample_repo_details': [{'name': r.get('name'), 'language': r.get('language', 'N/A')} 
                                           for r in repos[:3]]
                }, indent=2),
                expected_result=f"All {len(repos)} repositories accessible with correct metadata.",
                source_type=self.source_type,
                source_context={'repos': repo_names}
            ))
        
        # Positive: Branch validation
        if branches:
            branch_names = [b.get('name', 'Unknown') for b in branches[:5]]
            tests.append(SourceSpecificTestCase(
                tc_id=self._generate_test_id("GH-BRANCH"),
                category="GitHub Branch Validation",
                objective="Validate branch structure and commit history",
                checklist_item="Branches are listed with latest commit information",
                test_type="Positive",
                test_case=f"Verify branches: {', '.join(branch_names)}",
                steps=[
                    f"1. Fetch branches from repository",
                    f"2. Validate branch names: {', '.join(branch_names)}",
                    "3. Get latest commit SHA for each branch",
                    "4. Verify commit author and timestamp",
                    "5. Check branch protection rules"
                ],
                sample_data=json.dumps({
                    'branches': branch_names,
                    'total_branches': len(branches)
                }, indent=2),
                expected_result=f"All {len(branches)} branches accessible with commit history.",
                source_type=self.source_type,
                source_context={'branches': branch_names}
            ))
        
        # Negative: Invalid repository access (derived from actual repo names)
        # Generate invalid repo name by scrambling an actual repo name
        if repos:
            actual_repo = repos[0].get('name', 'my-repo')
            invalid_repo = actual_repo + "-nonexistent-xyz"
        else:
            invalid_repo = "invalid-repo-xyz"
        
        tests.append(SourceSpecificTestCase(
            tc_id=self._generate_test_id("GH-REPO"),
            category="GitHub Repository Validation",
            objective="Validate error handling for non-existent repositories",
            checklist_item="System handles requests for non-existent repos gracefully",
            test_type="Negative",
            test_case=f"Attempt to access non-existent repository '{invalid_repo}'",
            steps=[
                f"1. Request repository: '{invalid_repo}'",
                "2. Verify 404 Not Found response",
                "3. Check error message is clear",
                "4. Ensure no token leakage in error",
                f"5. Confirm similar existing repo '{repos[0].get('name')}' is unaffected" if repos else "5. Verify security"
            ],
            sample_data=json.dumps({
                'invalid_repo': invalid_repo,
                'derived_from_actual': repos[0].get('name') if repos else None,
                'expected_error': '404 Not Found'
            }, indent=2),
            expected_result="System returns 404 error. No sensitive data exposed.",
            source_type=self.source_type,
            source_context={'test_scenario': 'invalid_repo', 'derived_from': repos[0].get('name') if repos else None}
        ))
        
        return tests
    
    def generate_retrieval_tests(self) -> List[SourceSpecificTestCase]:
        """Generate GitHub code retrieval tests"""
        tests = []
        data = self.source_data.get('data', [])
        
        if not data:
            return tests
        
        code_files = [f for f in data if f.get('type') in ['file', 'code']]
        
        if code_files:
            sample_files = code_files[:3]
            tests.append(SourceSpecificTestCase(
                tc_id=self._generate_test_id("GH-CODE"),
                category="GitHub Code Retrieval",
                objective="Validate RAG can retrieve and process GitHub source code",
                checklist_item="Code files are fetched, parsed, and indexed with syntax awareness",
                test_type="Positive",
                test_case=f"Retrieve code files: {', '.join([f.get('name', 'Unknown') for f in sample_files])}",
                steps=[
                    "1. Authenticate to GitHub API",
                    f"2. Fetch code files from repository",
                    "3. Parse source code with language detection",
                    "4. Extract functions, classes, and documentation",
                    "5. Generate embeddings for code semantic search"
                ],
                sample_data=json.dumps({
                    'code_files': [f.get('name') for f in sample_files],
                    'languages': list(set([f.get('language', 'unknown') for f in code_files])),
                    'total_files': len(code_files)
                }, indent=2),
                expected_result=f"Successfully retrieved and indexed {len(code_files)} code files.",
                source_type=self.source_type,
                source_context={'code_files': sample_files}
            ))
        
        return tests
    
    def generate_metadata_tests(self) -> List[SourceSpecificTestCase]:
        """Generate GitHub metadata tests"""
        tests = []
        data = self.source_data.get('data', [])
        
        if data:
            sample = data[0]
            tests.append(SourceSpecificTestCase(
                tc_id=self._generate_test_id("GH-META"),
                category="GitHub Metadata Validation",
                objective="Validate commit metadata extraction",
                checklist_item="Commit SHA, author, message, timestamp are correctly extracted",
                test_type="Positive",
                test_case="Extract metadata from latest commits",
                steps=[
                    "1. Fetch commit history",
                    "2. Extract commit SHA",
                    "3. Get author and committer details",
                    "4. Validate commit message format",
                    "5. Check timestamp is ISO 8601 format"
                ],
                sample_data=json.dumps({
                    'sample_item': sample.get('name'),
                    'expected_fields': ['sha', 'author', 'message', 'timestamp']
                }, indent=2),
                expected_result="All commit metadata fields extracted correctly.",
                source_type=self.source_type,
                source_context={'sample': sample}
            ))
        
        return tests
    
    def generate_permission_tests(self) -> List[SourceSpecificTestCase]:
        """Generate GitHub permission tests"""
        tests = []
        
        tests.append(SourceSpecificTestCase(
            tc_id=self._generate_test_id("GH-AUTH"),
            category="GitHub Authentication & Authorization",
            objective="Validate GitHub API authentication",
            checklist_item="Valid PAT allows repository access",
            test_type="Positive",
            test_case="Access GitHub API with valid Personal Access Token",
            steps=[
                "1. Use valid GitHub PAT for authentication",
                "2. Request repository list",
                "3. Verify 200 OK response",
                "4. Check rate limit headers",
                "5. Validate token scopes"
            ],
            sample_data=json.dumps({
                'auth_method': 'Personal Access Token',
                'required_scopes': ['repo', 'read:org']
            }, indent=2),
            expected_result="Successfully authenticated. Repositories accessible.",
            source_type=self.source_type,
            source_context={'auth_test': 'valid_token'}
        ))
        
        return tests
    
    def generate_integration_tests(self) -> List[SourceSpecificTestCase]:
        """Generate GitHub RAG integration tests"""
        tests = []
        data = self.source_data.get('data', [])
        
        if data:
            tests.append(SourceSpecificTestCase(
                tc_id=self._generate_test_id("GH-RAG"),
                category="GitHub RAG Integration",
                objective="Validate RAG retrieves relevant code from GitHub",
                checklist_item="User queries about code return relevant files and explanations",
                test_type="Positive",
                test_case="Query: 'How does authentication work in this codebase?'",
                steps=[
                    "1. Ingest GitHub repository into vector store",
                    "2. User asks code-related question",
                    "3. System searches for relevant code files",
                    "4. LLM generates explanation with code snippets",
                    "5. Verify response includes file names and line numbers"
                ],
                sample_data=json.dumps({
                    'query': 'How does authentication work?',
                    'expected_sources': 'auth.py, login.js, config.yaml'
                }, indent=2),
                expected_result="RAG retrieves relevant code files and generates accurate explanation.",
                source_type=self.source_type,
                source_context={'rag_test': 'code_search'}
            ))
        
        return tests


class JiraTestGenerator(BaseTestGenerator):
    """Generate Jira-specific test cases based on actual issue data"""
    
    def get_source_type(self) -> str:
        return "Jira"
    
    def generate_data_validation_tests(self) -> List[SourceSpecificTestCase]:
        """Generate Jira issue validation tests"""
        tests = []
        data = self.source_data.get('data', [])
        
        if not data:
            return tests
        
        # Extract issue details
        issue_keys = [item.get('key', 'UNKNOWN') for item in data[:5]]
        issue_types = {}
        statuses = {}
        
        for item in data:
            issue_type = item.get('type', 'Unknown')
            status = item.get('status', 'Unknown')
            issue_types[issue_type] = issue_types.get(issue_type, 0) + 1
            statuses[status] = statuses.get(status, 0) + 1
        
        # Positive: Issue structure validation
        tests.append(SourceSpecificTestCase(
            tc_id=self._generate_test_id("JIRA-ISSUE"),
            category="Jira Issue Validation",
            objective="Validate Jira issue structure and fields",
            checklist_item="Issues have key, summary, description, status, assignee",
            test_type="Positive",
            test_case=f"Verify issue structure for: {', '.join(issue_keys)}",
            steps=[
                "1. Connect to Jira using API token",
                f"2. Fetch issues: {', '.join(issue_keys)}",
                "3. Validate required fields: key, summary, status, type",
                "4. Check optional fields: assignee, reporter, priority",
                "5. Verify issue type distribution matches expected"
            ],
            sample_data=json.dumps({
                'issue_keys': issue_keys,
                'total_issues': len(data),
                'issue_type_distribution': issue_types,
                'status_distribution': statuses
            }, indent=2),
            expected_result=f"All {len(data)} issues have required fields. Type distribution: {issue_types}",
            source_type=self.source_type,
            source_context={'issues': issue_keys, 'types': issue_types}
        ))
        
        # Positive: Workflow validation
        if statuses:
            tests.append(SourceSpecificTestCase(
                tc_id=self._generate_test_id("JIRA-WORKFLOW"),
                category="Jira Workflow Validation",
                objective="Validate issue statuses match configured workflow",
                checklist_item="Issues have valid statuses (To Do, In Progress, Done, etc.)",
                test_type="Positive",
                test_case=f"Verify workflow statuses: {', '.join(statuses.keys())}",
                steps=[
                    "1. Fetch issues from Jira",
                    "2. Extract status field from each issue",
                    f"3. Verify statuses are: {', '.join(statuses.keys())}",
                    "4. Check status transitions are valid",
                    "5. Validate status count matches expected distribution"
                ],
                sample_data=json.dumps({
                    'statuses_found': statuses,
                    'valid_statuses': list(statuses.keys())
                }, indent=2),
                expected_result=f"All statuses valid. Distribution: {statuses}",
                source_type=self.source_type,
                source_context={'statuses': statuses}
            ))
        
        # Negative: Invalid issue key (derived from actual issue keys)
        # Generate invalid key based on actual project prefix
        if issue_keys and issue_keys[0] != 'UNKNOWN':
            actual_key = issue_keys[0]
            project_prefix = actual_key.split('-')[0] if '-' in actual_key else 'PROJ'
            invalid_key = f"{project_prefix}-99999"
        else:
            invalid_key = 'PROJ-99999'
        
        tests.append(SourceSpecificTestCase(
            tc_id=self._generate_test_id("JIRA-ISSUE"),
            category="Jira Issue Validation",
            objective="Validate error handling for non-existent issue keys",
            checklist_item="System handles invalid issue keys gracefully",
            test_type="Negative",
            test_case=f"Attempt to fetch non-existent issue '{invalid_key}'",
            steps=[
                f"1. Request issue with key '{invalid_key}'",
                "2. Verify 404 Not Found response",
                "3. Check error message is clear",
                "4. Ensure no credential leakage",
                f"5. Confirm actual issue '{issue_keys[0]}' remains accessible" if issue_keys and issue_keys[0] != 'UNKNOWN' else "5. Verify system stability"
            ],
            sample_data=json.dumps({
                'invalid_key': invalid_key,
                'derived_from_actual': issue_keys[0] if issue_keys and issue_keys[0] != 'UNKNOWN' else None,
                'project_prefix': invalid_key.split('-')[0] if '-' in invalid_key else None,
                'expected_error': '404 Issue Does Not Exist'
            }, indent=2),
            expected_result="System returns 404 error with clear message. No data leakage.",
            source_type=self.source_type,
            source_context={'test_scenario': 'invalid_issue'}
        ))
        
        return tests
    
    def generate_retrieval_tests(self) -> List[SourceSpecificTestCase]:
        """Generate Jira retrieval tests"""
        tests = []
        data = self.source_data.get('data', [])
        
        if data:
            sample_issues = data[:3]
            tests.append(SourceSpecificTestCase(
                tc_id=self._generate_test_id("JIRA-RETR"),
                category="Jira Data Retrieval",
                objective="Validate RAG can retrieve and process Jira issues",
                checklist_item="Issues are fetched with all fields and indexed for search",
                test_type="Positive",
                test_case=f"Retrieve and process {len(data)} Jira issues",
                steps=[
                    "1. Authenticate to Jira with API token",
                    "2. Fetch issues using JQL query",
                    "3. Extract summary, description, comments",
                    "4. Parse custom fields",
                    "5. Generate embeddings for semantic search"
                ],
                sample_data=json.dumps({
                    'total_issues': len(data),
                    'sample_issues': [{'key': i.get('key'), 'summary': i.get('title', 'N/A')[:50]} 
                                     for i in sample_issues]
                }, indent=2),
                expected_result=f"Successfully retrieved and indexed {len(data)} Jira issues.",
                source_type=self.source_type,
                source_context={'issues_processed': len(data)}
            ))
        
        return tests
    
    def generate_metadata_tests(self) -> List[SourceSpecificTestCase]:
        """Generate Jira metadata tests"""
        tests = []
        data = self.source_data.get('data', [])
        
        if data:
            sample = data[0]
            tests.append(SourceSpecificTestCase(
                tc_id=self._generate_test_id("JIRA-META"),
                category="Jira Metadata Validation",
                objective="Validate Jira issue metadata extraction",
                checklist_item="Key, type, status, priority, created date extracted correctly",
                test_type="Positive",
                test_case=f"Extract metadata from issue: {sample.get('key', 'UNKNOWN')}",
                steps=[
                    f"1. Fetch issue: {sample.get('key', 'UNKNOWN')}",
                    "2. Extract metadata: key, type, status, priority",
                    "3. Validate created/updated timestamps",
                    "4. Check assignee and reporter fields",
                    "5. Verify custom field mapping"
                ],
                sample_data=json.dumps({
                    'issue_key': sample.get('key'),
                    'expected_metadata': {
                        'type': sample.get('type'),
                        'status': sample.get('status'),
                        'priority': sample.get('priority', 'N/A')
                    }
                }, indent=2),
                expected_result="All metadata fields extracted correctly.",
                source_type=self.source_type,
                source_context={'sample_issue': sample}
            ))
        
        return tests
    
    def generate_permission_tests(self) -> List[SourceSpecificTestCase]:
        """Generate Jira permission tests"""
        tests = []
        
        tests.append(SourceSpecificTestCase(
            tc_id=self._generate_test_id("JIRA-AUTH"),
            category="Jira Authentication & Authorization",
            objective="Validate Jira API authentication",
            checklist_item="Valid API token allows issue access",
            test_type="Positive",
            test_case="Access Jira issues with valid API token",
            steps=[
                "1. Use valid Jira API token for authentication",
                "2. Request issue list using JQL",
                "3. Verify 200 OK response",
                "4. Check user has required permissions",
                "5. Validate only accessible projects are returned"
            ],
            sample_data=json.dumps({
                'auth_method': 'API Token (Basic Auth)',
                'jql_query': 'project = PROJ AND status = "In Progress"'
            }, indent=2),
            expected_result="Successfully authenticated. Issues retrieved based on user permissions.",
            source_type=self.source_type,
            source_context={'auth_test': 'valid_token'}
        ))
        
        return tests
    
    def generate_integration_tests(self) -> List[SourceSpecificTestCase]:
        """Generate Jira RAG integration tests"""
        tests = []
        data = self.source_data.get('data', [])
        
        if data:
            sample_keys = [item.get('key', 'UNKNOWN') for item in data[:3]]
            tests.append(SourceSpecificTestCase(
                tc_id=self._generate_test_id("JIRA-RAG"),
                category="Jira RAG Integration",
                objective="Validate RAG retrieves relevant Jira issues for queries",
                checklist_item="User queries return relevant issues with context",
                test_type="Positive",
                test_case="Query: 'What are the open bugs in the project?'",
                steps=[
                    "1. Ingest Jira issues into vector store",
                    "2. User asks: 'What are the open bugs?'",
                    "3. System searches for relevant issues (type=Bug, status=Open)",
                    "4. LLM generates summary with issue keys",
                    "5. Verify response cites actual issue keys"
                ],
                sample_data=json.dumps({
                    'query': 'What are the open bugs?',
                    'expected_issues': sample_keys,
                    'source': self.source_data.get('data_source', 'Jira')
                }, indent=2),
                expected_result="RAG retrieves relevant Jira issues and generates accurate summary with issue keys.",
                source_type=self.source_type,
                source_context={'rag_test': 'issue_search', 'sample_issues': sample_keys}
            ))
        
        return tests


class AzureSearchTestGenerator(BaseTestGenerator):
    """Generate Azure Search-specific test cases based on actual index data"""
    
    def get_source_type(self) -> str:
        return "AzureSearch"
    
    def generate_data_validation_tests(self) -> List[SourceSpecificTestCase]:
        """Generate Azure Search index validation tests using actual index data"""
        tests = []
        data = self.source_data.get('data', [])
        
        # Extract actual index documents
        documents = [item for item in data if isinstance(item, dict)]
        
        if documents:
            # Use actual field names from first document
            sample_doc = documents[0]
            field_names = list(sample_doc.keys())
            
            tests.append(SourceSpecificTestCase(
                tc_id=self._generate_test_id("AZSEARCH-INDEX"),
                category="Azure Search Index Validation",
                objective="Validate Azure Search index schema and document structure",
                checklist_item="Index documents contain expected fields with valid data types",
                test_type="Positive",
                test_case=f"Verify index documents contain fields: {', '.join(field_names[:5])}",
                steps=[
                    "1. Connect to Azure Search service using API key",
                    f"2. Query index to retrieve documents",
                    f"3. Validate presence of fields: {', '.join(field_names[:5])}",
                    "4. Check data types match index schema",
                    "5. Verify document count matches expected"
                ],
                sample_data=json.dumps({
                    'index_name': self.source_data.get('index_name', 'default-index'),
                    'total_documents': len(documents),
                    'fields': field_names,
                    'sample_document': sample_doc
                }, indent=2),
                expected_result=f"All {len(documents)} documents contain required fields. Schema validation passes.",
                source_type=self.source_type,
                source_context={'total_docs': len(documents), 'fields': field_names}
            ))
            
            # Negative: Query with invalid field  
            # Derive invalid field from actual fields (scramble existing field name)
            invalid_field = field_names[0] + "_invalid" if field_names else "unknown_field"
            tests.append(SourceSpecificTestCase(
                tc_id=self._generate_test_id("AZSEARCH-INDEX"),
                category="Azure Search Query Validation",
                objective="Validate error handling for invalid field queries",
                checklist_item="System handles queries with non-existent fields gracefully",
                test_type="Negative",
                test_case=f"Query using non-existent field '{invalid_field}'",
                steps=[
                    f"1. Construct query with invalid field: {invalid_field}",
                    "2. Execute search query",
                    "3. Verify appropriate error response",
                    "4. Check error message indicates field not found"
                ],
                sample_data=json.dumps({
                    'invalid_query': f"$filter={invalid_field} eq 'test'",
                    'valid_fields': field_names[:3]
                }, indent=2),
                expected_result="Query returns error indicating field not found. System remains stable.",
                source_type=self.source_type,
                source_context={'test_scenario': 'invalid_field_query', 'invalid_field': invalid_field}
            ))
        
        return tests
    
    def generate_retrieval_tests(self) -> List[SourceSpecificTestCase]:
        """Generate Azure Search retrieval tests"""
        return []  # Implement as needed
    
    def generate_metadata_tests(self) -> List[SourceSpecificTestCase]:
        """Generate Azure Search metadata tests"""
        return []  # Implement as needed
    
    def generate_permission_tests(self) -> List[SourceSpecificTestCase]:
        """Generate Azure Search permission tests"""
        return []  # Implement as needed
    
    def generate_integration_tests(self) -> List[SourceSpecificTestCase]:
        """Generate Azure Search RAG integration tests"""
        return []  # Implement as needed


class TestGeneratorFactory:
    """Factory to create appropriate test generator based on source type"""
    
    # Explicit public mapping: source_type -> generator_class
    GENERATOR_MAPPING = {
        'sharepoint': SharePointTestGenerator,
        'github': GitHubTestGenerator,
        'jira': JiraTestGenerator,
        'azuresearch': AzureSearchTestGenerator,
        'azure_search': AzureSearchTestGenerator,
        'azure-search': AzureSearchTestGenerator
    }
    
    @staticmethod
    def create_generator(source_type: str, source_data: Dict[str, Any]) -> BaseTestGenerator:
        """
        Create appropriate test generator based on source type
        Uses actual API response data to generate context-aware tests
        
        Args:
            source_type: Source identifier (e.g., "sharepoint", "github", "jira", "azuresearch")
            source_data: Actual data retrieved from the source API
            
        Returns:
            Source-specific test generator instance
            
        Raises:
            ValueError: If source type is not supported
        """
        source_type_lower = source_type.lower().replace('_', '').replace('-', '')
        
        generator_class = TestGeneratorFactory.GENERATOR_MAPPING.get(source_type_lower)
        
        if not generator_class:
            raise ValueError(
                f"Unsupported source type: '{source_type}'. "
                f"Supported types: {', '.join(set(TestGeneratorFactory.GENERATOR_MAPPING.keys()))}"
            )
        
        return generator_class(source_data)
    
    @staticmethod
    def validate_no_cross_source_leakage(test_cases: List[SourceSpecificTestCase], 
                                        expected_source: str) -> bool:
        """
        Validate that test cases don't contain references to other source types
        
        Args:
            test_cases: List of generated test cases
            expected_source: Expected source type (e.g., "SharePoint")
            
        Returns:
            True if validation passes, False otherwise
        """
        other_sources = {'SharePoint', 'GitHub', 'Jira'} - {expected_source}
        
        for test_case in test_cases:
            # Check source_type field
            if test_case.source_type != expected_source:
                print(f"❌ Cross-source leakage detected: Test {test_case.tc_id} "
                      f"has source_type '{test_case.source_type}' but expected '{expected_source}'")
                return False
            
            # Check for mentions of other sources in test content
            test_text = (test_case.test_case + " " + 
                        " ".join(test_case.steps) + " " + 
                        test_case.sample_data + " " + 
                        test_case.expected_result).lower()
            
            for other_source in other_sources:
                if other_source.lower() in test_text:
                    print(f"⚠️  Warning: Test {test_case.tc_id} mentions '{other_source}' "
                          f"but should only reference '{expected_source}'")
        
        return True


# Example usage and debugging
if __name__ == "__main__":
    print("🧪 Source-Specific Test Generator - Examples\n")
    
    # Example 1: SharePoint with real data
    sharepoint_data = {
        'source_id': 'sharepoint',
        'data_source': 'SharePoint - https://winwireinc.sharepoint.com/sites/TestingCoE9',
        'total': 27,
        'data': [
            {'id': '1', 'name': 'AI Demo', 'type': 'folder', 'path': '/Documents/General/AI Demo', 
             'size': 'Folder', 'last_modified': '2024-03-15', 'is_folder': True},
            {'id': '2', 'name': 'Appium Automation Framework', 'type': 'folder', 
             'path': '/Documents/General/Appium Automation Framework', 'size': 'Folder', 
             'last_modified': '2024-03-10', 'is_folder': True},
            {'id': '3', 'name': 'test-framework.zip', 'type': 'document', 
             'path': '/Documents/General/AI Demo/test-framework.zip', 'size': '545.2 MB', 
             'last_modified': '2024-03-01', 'is_folder': False}
        ]
    }
    
    print("📁 Generating SharePoint Tests...")
    sp_generator = TestGeneratorFactory.create_generator('sharepoint', sharepoint_data)
    sp_tests = sp_generator.generate_all_tests()
    print(f"✅ Generated {len(sp_tests)} SharePoint-specific tests\n")
    
    # Show sample test
    if sp_tests:
        sample = sp_tests[0]
        print(f"Sample Test: {sample.tc_id}")
        print(f"Category: {sample.category}")
        print(f"Test Case: {sample.test_case}")
        print(f"Source Type: {sample.source_type}")
        print(f"Steps: {len(sample.steps)} steps")
        print()
    
    # Validate no cross-source leakage
    print("🔍 Validating no cross-source leakage...")
    is_valid = TestGeneratorFactory.validate_no_cross_source_leakage(sp_tests, 'SharePoint')
    print(f"✅ Validation passed: {is_valid}\n")
    
    # Example 2: GitHub
    github_data = {
        'source_id': 'github',
        'data_source': 'GitHub - repo/project',
        'total': 15,
        'data': [
            {'id': '1', 'name': 'auth.py', 'type': 'file', 'language': 'Python'},
            {'id': '2', 'name': 'main', 'type': 'branch'},
            {'id': '3', 'name': 'my-repo', 'type': 'repository', 'language': 'Python'}
        ]
    }
    
    print("🐙 Generating GitHub Tests...")
    gh_generator = TestGeneratorFactory.create_generator('github', github_data)
    gh_tests = gh_generator.generate_all_tests()
    print(f"✅ Generated {len(gh_tests)} GitHub-specific tests\n")
    
    # Example 3: Jira
    jira_data = {
        'source_id': 'jira',
        'data_source': 'Jira - Project DEMO',
        'total': 10,
        'data': [
            {'key': 'DEMO-123', 'title': 'Fix login bug', 'type': 'Bug', 'status': 'In Progress'},
            {'key': 'DEMO-124', 'title': 'Add new feature', 'type': 'Story', 'status': 'To Do'},
            {'key': 'DEMO-125', 'title': 'Update docs', 'type': 'Task', 'status': 'Done'}
        ]
    }
    
    print("🎫 Generating Jira Tests...")
    jira_generator = TestGeneratorFactory.create_generator('jira', jira_data)
    jira_tests = jira_generator.generate_all_tests()
    print(f"✅ Generated {len(jira_tests)} Jira-specific tests\n")
    
    print(f"📊 Total tests generated: {len(sp_tests) + len(gh_tests) + len(jira_tests)}")
