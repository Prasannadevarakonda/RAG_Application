"""
Test Azure OpenAI Integration
Tests the Azure OpenAI connection and test generation
"""
import requests
import json

# Backend URL
BACKEND_URL = "http://localhost:5000"

def test_azure_openai_health():
    """Test Azure OpenAI health endpoint"""
    print("\n" + "="*60)
    print("🔍 Testing Azure OpenAI Health")
    print("="*60)
    
    try:
        response = requests.get(f"{BACKEND_URL}/api/azure-openai/health")
        result = response.json()
        
        print(f"Status: {result.get('status')}")
        print(f"Available: {result.get('available')}")
        print(f"Configured: {result.get('configured')}")
        print(f"Message: {result.get('message')}")
        
        if result.get('available'):
            print(f"✅ Endpoint: {result.get('endpoint')}")
            print(f"✅ Deployment: {result.get('deployment')}")
            print(f"✅ Test Response: {result.get('test_response')}")
        
        return result.get('available', False)
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def test_azure_search_test_generation():
    """Test generating tests from Azure Search using Azure OpenAI"""
    print("\n" + "="*60)
    print("🚀 Testing Azure Search + Azure OpenAI Test Generation")
    print("="*60)
    
    # First, check if Azure Search is configured
    try:
        response = requests.get(f"{BACKEND_URL}/api/azure-search/connections")
        connections = response.json().get('connections', [])
        
        if not connections:
            print("⚠️ No Azure Search connections configured")
            print("Please configure Azure Search first using the UI")
            return
        
        print(f"✅ Found {len(connections)} Azure Search connection(s)")
        
        # Use the first connection
        connection_name = connections[0]['name']
        print(f"Using connection: {connection_name}")
        
        # Test data
        test_request = {
            "connection_name": connection_name,
            "query": "*",  # Get all documents
            "selected_categories": ["cat01", "cat03"],  # Retrieval Accuracy, Answer Quality
            "additional_context": "Generate comprehensive test cases for RAG validation",
            "max_tests_per_category": 3,
            "top_documents": 5
        }
        
        print(f"\nSending request:")
        print(f"  - Query: {test_request['query']}")
        print(f"  - Categories: {test_request['selected_categories']}")
        print(f"  - Max tests per category: {test_request['max_tests_per_category']}")
        
        # Generate tests
        response = requests.post(
            f"{BACKEND_URL}/api/azure-search/generate-tests",
            json=test_request
        )
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"\n✅ Success!")
            print(f"Generated: {result.get('generated')} test cases")
            print(f"Documents used: {result['summary'].get('documents_used')}")
            print(f"Categories processed: {result['summary'].get('categories_processed')}")
            
            # Show sample tests
            test_cases = result.get('test_cases', [])
            if test_cases:
                print(f"\n📋 Sample Test Cases:")
                for i, test in enumerate(test_cases[:3], 1):
                    print(f"\n  Test {i}:")
                    print(f"    Category: {test.get('category')}")
                    print(f"    Query: {test.get('query', test.get('test_id'))}")
                    if 'expected_answer' in test:
                        print(f"    Expected: {test['expected_answer'][:100]}...")
            
            print(f"\n{'='*60}")
            print(f"✅ Test Generation Successful!")
            print(f"{'='*60}")
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"Response: {response.text}")
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("\n🔧 Azure OpenAI Integration Test")
    print("="*60)
    
    # Step 1: Test health
    is_healthy = test_azure_openai_health()
    
    if is_healthy:
        # Step 2: Test generation
        test_azure_search_test_generation()
    else:
        print("\n⚠️ Azure OpenAI is not available. Skipping test generation.")
        print("Please check your configuration in .env file")
