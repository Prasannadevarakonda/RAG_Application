"""
🧪 Variance-Based Testing Demo
Test script to demonstrate the new enterprise testing architecture
"""

import json
from integrated_test_generator import IntegratedTestGenerator
from execution.test_executor import TestExecutor

def demo_variance_generation():
    """Demonstrate variance generation"""
    print("=" * 60)
    print("🎯 VARIANCE-BASED TESTING DEMO")
    print("=" * 60)
    
    # Initialize generator
    print("\n[1] Initializing Test Generator...")
    generator = IntegratedTestGenerator(model="phi3")
    
    # Generate a single test case
    print("\n[2] Generating Test Case with Variances...")
    
    # Mock source configuration
    mock_sources = [{
        'type': 'SharePoint',
        'files': ['Testing_Guide.docx']
    }]
    
    # Mock category checklist (must be list of item dicts)
    mock_checklist = {
        'cat01': [
            {
                'item': 'Validate query understanding',
                'validation': 'Check if system understands semantic intent',
                'expected': 'System retrieves relevant information'
            },
            {
                'item': 'Test retrieval accuracy',
                'validation': 'Verify correct documents are retrieved',
                'expected': 'Top results are semantically relevant'
            }
        ]
    }
    
    try:
        result = generator.generate_tests(
            selected_sources=mock_sources,
            selected_test_types=['cat01'],
            category_checklist=mock_checklist,
            count=1
        )
        
        if result['test_cases']:
            test_case = result['test_cases'][0]
            
            print(f"\n✅ Test Case Generated: {test_case.get('test_id', 'UNKNOWN')}")
            print(f"   Scenario: {test_case.get('test_scenario', 'N/A')[:60]}...")
            print(f"   Base Query: {test_case.get('test_data', 'N/A')[:60]}...")
            print(f"   Variance Count: {test_case.get('variance_count', 0)}")
            
            # Display variances
            variances = test_case.get('variances', [])
            if variances:
                print(f"\n[3] Generated Variances:")
                for variance in variances[:3]:  # Show first 3
                    print(f"   {variance['variance_id']}: {variance['query'][:70]}...")
                
                if len(variances) > 3:
                    print(f"   ... and {len(variances) - 3} more")
            
            # Execute test case
            print(f"\n[4] Executing Test with Variances...")
            executor = TestExecutor(model="phi3")
            
            execution_result = executor.execute(test_case)
            
            print(f"\n✅ Execution Complete!")
            print(f"   Overall Status: {execution_result.get('status', 'UNKNOWN').upper()}")
            print(f"   Pass Rate: {execution_result.get('pass_rate', 0):.1f}%")
            print(f"   Passed: {execution_result.get('passed_variances', 0)}/{execution_result.get('variance_count', 0)}")
            print(f"   Execution Time: {execution_result.get('execution_time_seconds', 0):.2f}s")
            
            # Display variance results
            variance_results = execution_result.get('variances', [])
            if variance_results:
                print(f"\n[5] Variance Results:")
                for vr in variance_results[:3]:
                    status_icon = "✅" if vr['status'] == 'passed' else "❌"
                    print(f"   {status_icon} {vr['variance_id']}: {vr['status'].upper()} (Score: {vr.get('similarity_score', 0):.2f})")
                    print(f"      Query: {vr['query'][:70]}...")
                
                if len(variance_results) > 3:
                    print(f"   ... and {len(variance_results) - 3} more")
            
            # Save results to file
            output_file = 'variance_test_demo_results.json'
            with open(output_file, 'w') as f:
                json.dump({
                    'test_case': test_case,
                    'execution_result': execution_result
                }, f, indent=2)
            
            print(f"\n📁 Full results saved to: {output_file}")
            
        else:
            print("\n⚠️ No test cases generated")
            
    except Exception as e:
        print(f"\n❌ Error during demo: {str(e)}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("🎯 DEMO COMPLETE")
    print("=" * 60)

if __name__ == "__main__":
    demo_variance_generation()
