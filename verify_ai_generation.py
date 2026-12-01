"""
🔍 VERIFY AI GENERATION IS WORKING
Tests if Ollama is actually being called (not templates)
"""

import requests
import json

# Test integrated endpoint
url = "http://localhost:8000/api/tests/generate-integrated"

payload = {
    "selected_sources": [
        {
            "type": "SharePoint",
            "files": [
                {"name": "Test_Document.docx", "path": "/docs/test.docx"}
            ]
        }
    ],
    "selected_test_types": ["cat01"],  # Retrieval Accuracy
    "category_checklist": {
        "cat01": [
            {
                "item": "Semantic search accuracy",
                "validation": "Verify semantically similar queries retrieve same documents",
                "expected": "Top-k results match expected relevance"
            },
            {
                "item": "Synonym handling",
                "validation": "Verify system handles occupation synonyms correctly",
                "expected": "Synonyms retrieve relevant results"
            }
        ]
    },
    "additional_context": "Test semantic retrieval accuracy for occupation search with synonym handling and embedding relevance"
}

print("🚀 Testing AI-Powered Generation...")
print(f"URL: {url}")
print(f"Payload:")
print(json.dumps(payload, indent=2))
print("\n" + "="*100 + "\n")

try:
    response = requests.post(url, json=payload)
    
    if response.status_code == 200:
        result = response.json()
        
        print("✅ Request successful!")
        print(f"Success: {result.get('success')}")
        print(f"Generated: {result.get('generated')} tests")
        print(f"Generation method: {result.get('metadata', {}).get('generation_method', 'unknown')}")
        print(f"\n{'='*100}\n")
        
        # Show first test case
        if result.get('test_cases'):
            first_test = result['test_cases'][0]
            print("📋 FIRST TEST CASE:")
            print(f"ID: {first_test.get('id')}")
            print(f"Test Scenario: {first_test.get('test_scenario')}")
            print(f"Description: {first_test.get('description')}")
            print(f"Test Type: {first_test.get('test_type')}")
            print(f"Steps:")
            for step in first_test.get('steps', [])[:3]:
                print(f"  - {step}")
            print(f"\n{'='*100}\n")
            
            # Check if AI-generated (look for patterns)
            description = first_test.get('description', '').lower()
            scenario = first_test.get('test_scenario', '').lower()
            
            # Template indicators (BAD)
            template_patterns = [
                'prepare valid',
                'execute search',
                'verify result',
                'verify expected behavior'
            ]
            
            # AI indicators (GOOD)
            ai_patterns = [
                'semantic',
                'embedding',
                'synonym',
                'relevance',
                'ranking',
                'similarity',
                'occupation'
            ]
            
            template_count = sum(1 for p in template_patterns if p in description or p in scenario)
            ai_count = sum(1 for p in ai_patterns if p in description or p in scenario)
            
            print("🔍 ANALYSIS:")
            if ai_count > template_count:
                print("✅ LOOKS LIKE AI GENERATION!")
                print(f"   AI patterns found: {ai_count}")
                print(f"   Template patterns: {template_count}")
            else:
                print("❌ LOOKS LIKE TEMPLATE GENERATION!")
                print(f"   AI patterns found: {ai_count}")
                print(f"   Template patterns: {template_count}")
                print("\n   This means Ollama is NOT being called properly!")
        else:
            print("⚠️ No test cases returned")
    
    else:
        print(f"❌ Request failed: {response.status_code}")
        print(response.text)

except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
