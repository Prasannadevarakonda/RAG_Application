"""
Test script for Variance Testing System
Demonstrates the complete variance testing pipeline
"""

import sys
sys.path.append('c:\\Users\\KavyaShriyan\\RAG_Application')

from services.ollama_client import OllamaClient
from services.variance_execution_engine import VarianceExecutionEngine


def test_variance_system():
    """Test the variance testing system with an example"""
    
    print("="*80)
    print("VARIANCE TESTING SYSTEM - DEMO")
    print("="*80)
    print()
    
    # Initialize components
    print("[1/5] Initializing Ollama client...")
    ollama_client = OllamaClient()
    
    print("[2/5] Initializing Variance Execution Engine...")
    variance_engine = VarianceExecutionEngine(ollama_client)
    
    # Test data
    base_query = "What is the annual leave entitlement for permanent employees?"
    context = """
    HR Policy Document - Annual Leave
    
    Permanent employees are entitled to 24 paid annual leave days per calendar year.
    Leave accrues at a rate of 2 days per month of service.
    Unused leave can be carried forward to the next year, up to a maximum of 10 days.
    Leave must be approved by the immediate supervisor at least 2 weeks in advance.
    """
    
    print("[3/5] Test Configuration:")
    print(f"  Base Query: {base_query}")
    print(f"  Context Length: {len(context)} characters")
    print(f"  Number of Variances: 5")
    print()
    
    # Execute variance testing
    print("[4/5] Executing variance testing...")
    print("  This will generate 5 query variations and validate each one...")
    print("  Please wait (this may take 60-120 seconds)...")
    print()
    
    try:
        results = variance_engine.execute_variance_testing(
            base_query=base_query,
            retrieved_context=context,
            num_variances=5
        )
        
        print("[5/5] Results Summary:")
        print("="*80)
        print(f"Test ID: {results['test_id']}")
        print(f"Timestamp: {results['timestamp']}")
        print()
        
        # Summary statistics
        summary = results['summary']
        print("SUMMARY STATISTICS:")
        print(f"  Total Tests: {summary['total_tests']}")
        print(f"  Passed: {summary['passed']} ✅")
        print(f"  Failed: {summary['failed']} ❌")
        print(f"  Pass Rate: {summary['pass_rate']}%")
        print(f"  Overall Similarity: {summary['overall_similarity']}")
        print(f"  Overall Confidence: {summary['overall_confidence']}")
        print()
        
        # Individual variance results
        print("VARIANCE RESULTS:")
        print("-"*80)
        
        for variance in results['variances']:
            print(f"\n{variance['variance_id']}: {variance['variance_type']}")
            print(f"  Query: {variance['user_query']}")
            print(f"  Expected: {variance['expected_output'][:100]}...")
            print(f"  Actual: {variance['actual_output'][:100]}...")
            print(f"  Similarity Score: {variance['similarity_score']} "
                  f"({'✅ PASS' if variance['similarity_score'] >= 0.80 else '❌ FAIL'})")
            print(f"  Hallucination: {'⚠️ YES' if variance['hallucination_detected'] else '✅ NO'}")
            print(f"  Final Result: {variance['final_result']}")
            print("-"*80)
        
        print("\n" + "="*80)
        print("VARIANCE TESTING COMPLETE!")
        print("="*80)
        
        return results
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    print("\nStarting Variance Testing Demo...\n")
    results = test_variance_system()
    
    if results:
        print("\n✅ Demo completed successfully!")
        print(f"\nYou can access the full results at:")
        print(f"  API Endpoint: http://localhost:8000/api/tests/variance-testing")
    else:
        print("\n❌ Demo failed. Please check the error messages above.")
