"""
Ollama Integration Test Script
Demonstrates the new LLM-powered capabilities
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def print_section(title):
    """Print formatted section header"""
    print(f"\n{'='*80}")
    print(f"  {title}")
    print(f"{'='*80}\n")

def test_ollama_health():
    """Test 1: Check if Ollama is running and healthy"""
    print_section("TEST 1: Ollama Health Check")
    
    try:
        response = requests.get(f"{BASE_URL}/api/ollama/health", timeout=5)
        data = response.json()
        
        print(f"Status: {data.get('status', 'unknown')}")
        print(f"Current Model: {data.get('current_model', 'N/A')}")
        print(f"Model Available: {data.get('model_available', False)}")
        print(f"Message: {data.get('message', 'N/A')}")
        
        if data.get('available_models'):
            print(f"\nAvailable Models ({len(data['available_models'])}):")
            for model in data['available_models'][:5]:
                print(f"  - {model}")
        
        if data['status'] == 'healthy' and data['model_available']:
            print("\n✅ Ollama is ready!")
            return True
        else:
            print(f"\n⚠️ Ollama issue: {data.get('message', 'Unknown')}")
            return False
    
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to backend server")
        print("   Make sure backend is running: python backend_server.py")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_list_models():
    """Test 2: List available models and recommendations"""
    print_section("TEST 2: List Available Models")
    
    try:
        response = requests.get(f"{BASE_URL}/api/ollama/models")
        data = response.json()
        
        print("Available Models:")
        for model in data.get('available_models', []):
            print(f"  - {model}")
        
        print("\nRecommended Models:")
        for task, info in data.get('recommended_models', {}).items():
            print(f"  {task}:")
            print(f"    Recommended: {info['recommended']}")
            print(f"    Description: {info['description']}")
        
        print(f"\nCurrent Model: {data.get('current_model', 'N/A')}")
        print("✅ Models listed successfully")
        return True
    
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_llm_generation():
    """Test 3: Generate test cases using LLM"""
    print_section("TEST 3: LLM-Powered Test Generation")
    
    sample_content = """
    Software Testing Best Practices
    
    1. Test Early and Often
    - Start testing during development
    - Implement continuous testing
    - Use automated test suites
    
    2. Types of Testing
    - Unit Testing: Test individual components
    - Integration Testing: Test component interactions
    - System Testing: Test complete system
    - User Acceptance Testing: Validate user requirements
    
    3. Test Documentation
    - Maintain clear test cases
    - Document expected results
    - Track defects systematically
    """
    
    payload = {
        "selected_files": [
            {
                "name": "testing_best_practices.txt",
                "content": sample_content
            }
        ],
        "selected_categories": ["Retrieval Accuracy", "Security"],
        "additional_context": "Generate comprehensive test cases for a RAG system that retrieves testing documentation",
        "model": "llama3",
        "max_tests_per_file": 3
    }
    
    print("Generating tests... (this may take 30-60 seconds)")
    start_time = time.time()
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/tests/generate-with-llm",
            json=payload,
            timeout=120
        )
        
        if response.status_code != 200:
            print(f"❌ Generation failed: {response.status_code}")
            print(response.text)
            return False, []
        
        data = response.json()
        elapsed = time.time() - start_time
        
        if not data.get('success', False):
            print(f"❌ Generation failed: {data.get('message', 'Unknown error')}")
            return False, []
        
        test_cases = data.get('test_cases', [])
        
        print(f"✅ Generated {len(test_cases)} test cases in {elapsed:.1f}s")
        print(f"\nSummary:")
        print(f"  Model Used: {data['summary']['model_used']}")
        print(f"  Files Processed: {data['summary']['files_processed']}")
        print(f"  Categories: {data['summary']['categories_processed']}")
        
        print(f"\nSample Test Cases:")
        for i, test in enumerate(test_cases[:2], 1):
            print(f"\n  Test {i}:")
            print(f"    ID: {test.get('test_id', 'N/A')}")
            print(f"    Type: {test.get('test_type', 'N/A')}")
            print(f"    Title: {test.get('title', 'N/A')}")
            print(f"    Category: {test.get('category', 'N/A')}")
        
        if len(test_cases) > 2:
            print(f"\n  ... and {len(test_cases) - 2} more tests")
        
        return True, test_cases
    
    except requests.exceptions.Timeout:
        print("❌ Request timed out")
        print("   Try using a faster model like 'mistral'")
        return False, []
    except Exception as e:
        print(f"❌ Error: {e}")
        return False, []

def test_execution(test_cases):
    """Test 4: Execute test cases"""
    print_section("TEST 4: Test Execution")
    
    if not test_cases:
        print("⚠️ No test cases to execute (skipping)")
        return False, []
    
    # Use first 2 test cases for demo
    tests_to_execute = test_cases[:2]
    
    payload = {
        "test_cases": tests_to_execute,
        "model": "llama3",
        "parallel": False  # Sequential for demo
    }
    
    print(f"Executing {len(tests_to_execute)} test cases...")
    start_time = time.time()
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/tests/execute",
            json=payload,
            timeout=120
        )
        
        data = response.json()
        elapsed = time.time() - start_time
        
        if not data.get('success', False):
            print(f"❌ Execution failed: {data.get('error', 'Unknown')}")
            return False, []
        
        results = data.get('results', [])
        summary = data.get('summary', {})
        
        print(f"✅ Executed {len(results)} tests in {elapsed:.1f}s")
        print(f"\nSummary:")
        print(f"  Total: {summary['total_executed']}")
        print(f"  Successful: {summary['successful']}")
        print(f"  Failed: {summary['failed']}")
        print(f"  Success Rate: {summary['success_rate']}")
        print(f"  Avg Time: {summary['average_execution_time_seconds']}s")
        
        print(f"\nExecution Results:")
        for i, result in enumerate(results, 1):
            print(f"\n  Result {i}:")
            print(f"    Test ID: {result.get('test_id', 'N/A')}")
            print(f"    Status: {result.get('status', 'N/A')}")
            print(f"    Query: {result.get('query', 'N/A')[:60]}...")
            print(f"    Response Length: {len(result.get('response', ''))} chars")
            print(f"    Execution Time: {result.get('execution_time_seconds', 0)}s")
        
        return True, results
    
    except Exception as e:
        print(f"❌ Error: {e}")
        return False, []

def test_evaluation(execution_results):
    """Test 5: Evaluate test results"""
    print_section("TEST 5: Test Evaluation")
    
    if not execution_results:
        print("⚠️ No execution results to evaluate (skipping)")
        return False
    
    payload = {
        "execution_results": execution_results,
        "use_llm": True,
        "model": "llama3"
    }
    
    print(f"Evaluating {len(execution_results)} test results...")
    start_time = time.time()
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/tests/evaluate",
            json=payload,
            timeout=120
        )
        
        data = response.json()
        elapsed = time.time() - start_time
        
        if not data.get('success', False):
            print(f"❌ Evaluation failed")
            return False
        
        evaluation = data.get('evaluation', {})
        
        print(f"✅ Evaluated {evaluation['total_tests']} tests in {elapsed:.1f}s")
        print(f"\nEvaluation Summary:")
        print(f"  Total Tests: {evaluation['total_tests']}")
        print(f"  Passed: {evaluation['passed']}")
        print(f"  Failed: {evaluation['failed']}")
        print(f"  Pass Rate: {evaluation['pass_rate']}")
        print(f"  Average Score: {evaluation['average_score']}/100")
        
        print(f"\nIndividual Evaluations:")
        for i, eval_result in enumerate(evaluation.get('evaluations', [])[:2], 1):
            status = "✅ PASS" if eval_result.get('pass', False) else "❌ FAIL"
            print(f"\n  Test {i}: {status}")
            print(f"    Test ID: {eval_result.get('test_id', 'N/A')}")
            print(f"    Score: {eval_result.get('score', 0)}/100")
            print(f"    Reasoning: {eval_result.get('reasoning', 'N/A')[:100]}...")
        
        return True
    
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_complete_flow():
    """Test 6: Complete flow (Generate → Execute → Evaluate)"""
    print_section("TEST 6: Complete Test Flow")
    
    sample_test_cases = [
        {
            "test_id": "FLOW-001",
            "title": "Test document retrieval accuracy",
            "test_data": {
                "input_query": "What are the best practices for unit testing?"
            },
            "expected_result": "System retrieves testing best practices document and mentions unit testing guidelines",
            "category": "Retrieval Accuracy"
        }
    ]
    
    payload = {
        "test_cases": sample_test_cases,
        "model": "llama3",
        "parallel": False,
        "use_llm": True
    }
    
    print("Running complete flow...")
    start_time = time.time()
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/tests/execute-and-evaluate",
            json=payload,
            timeout=180
        )
        
        data = response.json()
        elapsed = time.time() - start_time
        
        if not data.get('success', False):
            print(f"❌ Complete flow failed")
            return False
        
        print(f"✅ Complete flow finished in {elapsed:.1f}s")
        
        # Execution summary
        exec_summary = data['execution']['summary']
        print(f"\nExecution Summary:")
        print(f"  Total: {exec_summary['total_executed']}")
        print(f"  Success Rate: {exec_summary['success_rate']}")
        
        # Evaluation summary
        eval_summary = data['evaluation']['evaluation']
        print(f"\nEvaluation Summary:")
        print(f"  Pass Rate: {eval_summary['pass_rate']}")
        print(f"  Average Score: {eval_summary['average_score']}/100")
        
        return True
    
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Run all tests"""
    print("\n" + "="*80)
    print("  OLLAMA INTEGRATION TEST SUITE")
    print("="*80)
    print("\nThis script tests the new LLM-powered capabilities.")
    print("Make sure:")
    print("  1. Backend server is running (python backend_server.py)")
    print("  2. Ollama is installed and running (ollama serve)")
    print("  3. Model is pulled (ollama pull llama3)")
    
    input("\nPress Enter to start tests...")
    
    results = {
        "total": 6,
        "passed": 0,
        "failed": 0
    }
    
    # Test 1: Health check
    if test_ollama_health():
        results["passed"] += 1
    else:
        results["failed"] += 1
        print("\n⚠️ Ollama not ready. Stopping tests.")
        print("   Please install and start Ollama: https://ollama.com")
        return
    
    # Test 2: List models
    if test_list_models():
        results["passed"] += 1
    else:
        results["failed"] += 1
    
    # Test 3: Generation
    success, test_cases = test_llm_generation()
    if success:
        results["passed"] += 1
    else:
        results["failed"] += 1
        test_cases = []
    
    # Test 4: Execution
    success, execution_results = test_execution(test_cases)
    if success:
        results["passed"] += 1
    else:
        results["failed"] += 1
        execution_results = []
    
    # Test 5: Evaluation
    if test_evaluation(execution_results):
        results["passed"] += 1
    else:
        results["failed"] += 1
    
    # Test 6: Complete flow
    if test_complete_flow():
        results["passed"] += 1
    else:
        results["failed"] += 1
    
    # Final summary
    print_section("FINAL SUMMARY")
    print(f"Total Tests: {results['total']}")
    print(f"Passed: {results['passed']} ✅")
    print(f"Failed: {results['failed']} ❌")
    print(f"Success Rate: {(results['passed'] / results['total'] * 100):.0f}%")
    
    if results['passed'] == results['total']:
        print("\n🎉 ALL TESTS PASSED!")
        print("Your Ollama integration is working perfectly!")
    elif results['passed'] > 0:
        print(f"\n⚠️ {results['failed']} test(s) failed")
        print("Check the output above for details.")
    else:
        print("\n❌ All tests failed")
        print("Please check:")
        print("  1. Ollama installation")
        print("  2. Backend server status")
        print("  3. Model availability (ollama list)")
    
    print("\n" + "="*80)

if __name__ == "__main__":
    main()
