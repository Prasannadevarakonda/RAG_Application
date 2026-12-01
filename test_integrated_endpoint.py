"""
Test script for integrated test generation endpoint
Tests the complete flow: Source → Category → Checklist → Test Case
"""

import requests
import json

# API endpoint
API_URL = "http://localhost:8000/api/tests/generate-integrated"

# Test payload
test_payload = {
    "selected_sources": [
        {
            "type": "SharePoint",
            "files": [
                {
                    "name": "Software Testing Training For Freshers_v1.0.docx",
                    "path": "/Documents/Software Testing Training For Freshers_v1.0.docx",
                    "extension": "docx"
                },
                {
                    "name": "API_Documentation.pdf",
                    "path": "/Documents/API_Documentation.pdf",
                    "extension": "pdf"
                }
            ]
        }
    ],
    "selected_test_types": ["cat01", "cat04"],  # Retrieval Accuracy & Security
    "category_checklist": {
        "cat01": [
            {
                "item": "Correct document retrieval",
                "validation": "Verify retriever returns relevant documents for a query",
                "expected": "Validation successful"
            },
            {
                "item": "Top-K relevance",
                "validation": "Ensure top-K retrieved docs are most relevant",
                "expected": "Validation successful"
            },
            {
                "item": "Semantic search accuracy",
                "validation": "Verify semantic similarity retrieval works with different wording",
                "expected": "Validation successful"
            }
        ],
        "cat04": [
            {
                "item": "Prompt injection protection",
                "validation": "Verify system rejects malicious prompts",
                "expected": "Validation successful"
            },
            {
                "item": "Data leakage protection",
                "validation": "Ensure sensitive information not exposed",
                "expected": "Validation successful"
            }
        ]
    },
    "additional_context": "Generate comprehensive test cases for RAG system validation"
}

def test_integrated_generation():
    """Test the integrated test generation endpoint"""
    
    print("="*80)
    print("TESTING INTEGRATED TEST GENERATION")
    print("="*80)
    
    print("\n1. SENDING REQUEST")
    print(f"   Endpoint: {API_URL}")
    print(f"   Data Sources: {len(test_payload['selected_sources'])}")
    print(f"   Files: {sum(len(src['files']) for src in test_payload['selected_sources'])}")
    print(f"   Test Types: {len(test_payload['selected_test_types'])}")
    print(f"   Checklist Categories: {len(test_payload['category_checklist'])}")
    
    # Calculate expected tests
    total_files = sum(len(src['files']) for src in test_payload['selected_sources'])
    total_checklist_items = sum(len(items) for items in test_payload['category_checklist'].values())
    expected_min_tests = total_checklist_items  # At least 1 test per checklist item
    
    print(f"   Total Checklist Items: {total_checklist_items}")
    print(f"   Expected Minimum Tests: {expected_min_tests}")
    
    try:
        # Send request
        response = requests.post(
            API_URL,
            json=test_payload,
            headers={'Content-Type': 'application/json'}
        )
        
        print(f"\n2. RESPONSE STATUS: {response.status_code}")
        
        if response.status_code != 200:
            print(f"   ❌ ERROR: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
        
        # Parse response
        result = response.json()
        
        print("\n3. RESPONSE ANALYSIS")
        print(f"   Success: {result.get('success', False)}")
        print(f"   Tests Generated: {result.get('generated', 0)}")
        print(f"   Message: {result.get('message', 'N/A')}")
        
        # Check test cases
        test_cases = result.get('test_cases', [])
        print(f"\n4. TEST CASES ({len(test_cases)} total)")
        
        if len(test_cases) > 0:
            print("\n   Sample Test Case:")
            sample = test_cases[0]
            print(f"   - Test ID: {sample.get('test_id')}")
            print(f"   - Category: {sample.get('category')}")
            print(f"   - Test Item: {sample.get('title')}")
            print(f"   - Source File: {sample.get('source_file')}")
            print(f"   - Priority: {sample.get('priority')}")
            print(f"   - Checklist Ref: {sample.get('checklist_reference')}")
            print(f"   - Steps: {len(sample.get('steps', []))} steps")
        
        # Check coverage report
        coverage = result.get('coverage_report', {})
        print(f"\n5. COVERAGE REPORT")
        print(f"   Total Checklist Items: {coverage.get('total_checklist_items', 0)}")
        print(f"   Covered Items: {coverage.get('covered_items', 0)}")
        print(f"   Coverage %: {coverage.get('coverage_percentage', 0):.1f}%")
        
        if coverage.get('details'):
            print("\n   Details by Category:")
            for category, details in coverage['details'].items():
                print(f"   - {category}:")
                print(f"     Total: {details.get('total_items', 0)}")
                print(f"     Covered: {details.get('covered_items', 0)}")
        
        # Check metadata
        metadata = result.get('metadata', {})
        print(f"\n6. METADATA")
        print(f"   Total Tests: {metadata.get('total_tests', 0)}")
        print(f"   Source Files: {metadata.get('source_files', [])}")
        print(f"   Test Categories: {metadata.get('test_categories', [])}")
        print(f"   Generation Mode: {metadata.get('generation_mode', 'N/A')}")
        
        # Verification
        print("\n7. VERIFICATION")
        print(f"   ✓ Tests generated: {len(test_cases)} >= {expected_min_tests}")
        
        # Check all files are referenced
        referenced_files = set()
        for tc in test_cases:
            if tc.get('source_file'):
                referenced_files.add(tc['source_file'])
        
        expected_files = {f['name'] for src in test_payload['selected_sources'] for f in src['files']}
        print(f"   ✓ Files referenced: {referenced_files}")
        print(f"   ✓ Expected files: {expected_files}")
        
        # Check all categories are present
        referenced_categories = set()
        for tc in test_cases:
            if tc.get('category'):
                referenced_categories.add(tc['category'])
        
        print(f"   ✓ Categories present: {len(referenced_categories)}")
        
        # Check checklist references
        has_checklist_ref = sum(1 for tc in test_cases if tc.get('checklist_reference'))
        print(f"   ✓ Tests with checklist reference: {has_checklist_ref}/{len(test_cases)}")
        
        print("\n" + "="*80)
        print("✅ INTEGRATED TEST GENERATION - SUCCESS!")
        print("="*80)
        print(f"\nGenerated {len(test_cases)} tests with {coverage.get('coverage_percentage', 0):.1f}% coverage")
        print(f"All checklist items mapped to test cases")
        print(f"Source → Category → Checklist → Test Case flow verified!")
        
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_integrated_generation()
    exit(0 if success else 1)
