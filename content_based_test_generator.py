"""
📄 CONTENT-BASED TEST GENERATOR
Generates tests based on document content/topics (not system testing)
"""

from typing import List, Dict, Any
from datetime import datetime


def generate_content_based_tests(
    files: List[Dict[str, Any]],
    categories: List[str]
) -> Dict[str, Any]:
    """
    Generate tests based on document content
    
    For example:
    - File: "Login_Testing_Guide.docx"
    - Generates: Login test cases, authentication tests
    - NOT: SharePoint file retrieval tests
    """
    
    test_cases = []
    topic_mapping = {}
    
    for idx, file_info in enumerate(files):
        file_name = file_info.get('name', 'Unknown')
        
        # Infer topic from filename
        topic = _infer_topic_from_filename(file_name)
        topic_mapping[file_name] = topic
        
        # Generate tests for this topic
        for cat_idx, category in enumerate(categories[:3]):  # Limit to 3 categories
            test_id = f'TC-CONTENT-{idx+1:02d}-{cat_idx+1:02d}'
            
            test = {
                'test_id': test_id,
                'title': f"{topic} - {category} Validation",
                'objective': f"Validate {topic} functionality for {category}",
                'category': category,
                'test_type': ['Positive', 'Negative', 'Boundary'][cat_idx % 3],
                'priority': 'High' if cat_idx == 0 else 'Medium',
                'preconditions': [
                    f"{topic} system is operational",
                    "Test data is available"
                ],
                'test_steps': [
                    f"Prepare test scenario for {topic}",
                    f"Execute {category} validation",
                    "Verify expected behavior",
                    "Document results"
                ],
                'expected_result': f"{topic} {category} validation successful",
                'test_data': f"Sample data for {topic} testing",
                'source_document': file_name,
                'topic': topic,
                'tags': [topic, category, 'content-based'],
                'generated_at': datetime.now().isoformat()
            }
            
            test_cases.append(test)
    
    # Summary
    test_type_counts = {}
    for test in test_cases:
        test_type = test['test_type']
        test_type_counts[test_type] = test_type_counts.get(test_type, 0) + 1
    
    summary = {
        'total': len(test_cases),
        'by_topic': topic_mapping,
        'by_test_type': test_type_counts,
        'files_processed': len(files)
    }
    
    return {
        'test_cases': test_cases,
        'summary': summary
    }


def _infer_topic_from_filename(filename: str) -> str:
    """Infer topic from filename"""
    
    filename_lower = filename.lower()
    
    # Common patterns
    if 'login' in filename_lower or 'auth' in filename_lower:
        return "Authentication"
    elif 'search' in filename_lower or 'query' in filename_lower:
        return "Search Functionality"
    elif 'occupation' in filename_lower or 'job' in filename_lower:
        return "Occupation Management"
    elif 'training' in filename_lower or 'course' in filename_lower:
        return "Training & Education"
    elif 'report' in filename_lower:
        return "Reporting"
    elif 'api' in filename_lower:
        return "API Integration"
    elif 'security' in filename_lower:
        return "Security"
    elif 'performance' in filename_lower:
        return "Performance"
    else:
        # Extract first meaningful word
        name_without_ext = filename.split('.')[0]
        words = name_without_ext.replace('_', ' ').replace('-', ' ').split()
        return ' '.join(words[:3]) if words else "General Testing"
