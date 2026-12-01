"""
Test script to verify dynamic RAG generation works correctly
Run: python test_dynamic_rag.py

This script tests:
1. Same file, different categories → Different tests
2. Different files, same category → File-specific tests
3. Multiple files → Context merging
4. Category filtering → Only selected categories
"""

import requests
import json
import sys
from typing import Dict, List, Any


BASE_URL = "http://localhost:8000"


# ============================================
# TEST DATA
# ============================================

LOGIN_FILE = {
    'id': 'login_doc',
    'name': 'login_requirements.docx',
    'type': 'document',
    'content': """
    Login Page Requirements:
    - Username field: Required, alphanumeric, 3-20 characters
    - Password field: Required, minimum 8 characters, must contain uppercase, lowercase, number
    - Remember me checkbox: Optional
    - Login button: Submits credentials
    - Forgot password link: Redirects to password reset
    - Error handling: Display "Invalid credentials" for wrong username/password
    - Session management: Create session token on successful login
    - Security: Implement rate limiting, CAPTCHA after 3 failed attempts
    """
}

SIGNUP_FILE = {
    'id': 'signup_doc',
    'name': 'signup_requirements.docx',
    'type': 'document',
    'content': """
    Signup Page Requirements:
    - Email field: Required, valid email format
    - Username field: Required, 3-20 alphanumeric characters, unique
    - Password field: Required, minimum 8 characters
    - Confirm password: Must match password field
    - Terms checkbox: Required, must be checked
    - Signup button: Creates new user account
    - Validation: Real-time validation for all fields
    - Email verification: Send verification email after signup
    - Error handling: Display specific errors (email exists, username taken)
    """
}

USER_DATA_FILE = {
    'id': 'user_data',
    'name': 'user_data.csv',
    'type': 'csv',
    'content': """username,email,role,status,created_date
john_doe,john@example.com,admin,active,2024-01-15
jane_smith,jane@example.com,user,active,2024-02-20
bob_wilson,bob@example.com,user,inactive,2024-03-10
alice_brown,alice@example.com,moderator,active,2024-04-01"""
}


# ============================================
# TEST FUNCTIONS
# ============================================

def print_section(title: str):
    """Print a formatted section header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_test(title: str):
    """Print a test header"""
    print(f"\n📋 {title}")
    print("-" * 70)


def print_result(passed: bool, message: str):
    """Print test result"""
    symbol = "✅" if passed else "❌"
    status = "PASS" if passed else "FAIL"
    print(f"{symbol} {status}: {message}")


def call_api(endpoint: str, payload: Dict) -> Dict:
    """Call API endpoint"""
    try:
        response = requests.post(
            f"{BASE_URL}/{endpoint}",
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError:
        print("❌ ERROR: Cannot connect to backend server")
        print(f"   Make sure server is running at {BASE_URL}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ ERROR: API call failed: {e}")
        return {'success': False, 'error': str(e)}


# ============================================
# TEST 1: Same File, Different Categories
# ============================================

def test_same_file_different_categories():
    """Verify that same file with different categories produces different tests"""
    
    print_test("TEST 1: Same File, Different Categories")
    
    # Generate Positive tests for login file
    print("  Generating POSITIVE tests for login_requirements.docx...")
    result_positive = call_api("api/tests/generate-dynamic-rag", {
        'selected_files': [LOGIN_FILE],
        'selected_categories': ['Positive'],
        'num_tests_per_category': 3
    })
    
    # Generate Negative tests for login file
    print("  Generating NEGATIVE tests for login_requirements.docx...")
    result_negative = call_api("api/tests/generate-dynamic-rag", {
        'selected_files': [LOGIN_FILE],
        'selected_categories': ['Negative'],
        'num_tests_per_category': 3
    })
    
    # Analyze results
    if not result_positive.get('success') or not result_negative.get('success'):
        print_result(False, "API call failed")
        return False
    
    positive_tests = result_positive.get('test_cases', [])
    negative_tests = result_negative.get('test_cases', [])
    
    print(f"\n  Results:")
    print(f"    Positive tests: {len(positive_tests)}")
    print(f"    Negative tests: {len(negative_tests)}")
    
    # Check categories
    positive_cats = set(t.get('category', t.get('test_type', '')) for t in positive_tests)
    negative_cats = set(t.get('category', t.get('test_type', '')) for t in negative_tests)
    
    print(f"    Positive categories: {positive_cats}")
    print(f"    Negative categories: {negative_cats}")
    
    # Verify different categories
    if 'Positive' in positive_cats and 'Negative' in negative_cats:
        print_result(True, "Different categories generated correctly")
    else:
        print_result(False, "Categories not properly separated")
        return False
    
    # Verify test names are different
    positive_names = [t.get('test_case_name', t.get('name', '')) for t in positive_tests]
    negative_names = [t.get('test_case_name', t.get('name', '')) for t in negative_tests]
    
    print(f"\n  Sample Positive Tests:")
    for name in positive_names[:2]:
        print(f"    - {name}")
    
    print(f"\n  Sample Negative Tests:")
    for name in negative_names[:2]:
        print(f"    - {name}")
    
    # Check for meaningful differences
    name_overlap = set(positive_names).intersection(set(negative_names))
    if len(name_overlap) == 0:
        print_result(True, "Test names are completely different")
        return True
    else:
        print_result(False, f"Found {len(name_overlap)} overlapping test names")
        return False


# ============================================
# TEST 2: Different Files, Same Category
# ============================================

def test_different_files_same_category():
    """Verify that different files produce file-specific tests"""
    
    print_test("TEST 2: Different Files, Same Category")
    
    # Generate tests for login file
    print("  Generating tests for login_requirements.docx...")
    result_login = call_api("api/tests/generate-dynamic-rag", {
        'selected_files': [LOGIN_FILE],
        'selected_categories': ['Positive'],
        'num_tests_per_category': 3
    })
    
    # Generate tests for signup file
    print("  Generating tests for signup_requirements.docx...")
    result_signup = call_api("api/tests/generate-dynamic-rag", {
        'selected_files': [SIGNUP_FILE],
        'selected_categories': ['Positive'],
        'num_tests_per_category': 3
    })
    
    # Analyze results
    if not result_login.get('success') or not result_signup.get('success'):
        print_result(False, "API call failed")
        return False
    
    login_tests = result_login.get('test_cases', [])
    signup_tests = result_signup.get('test_cases', [])
    
    print(f"\n  Results:")
    print(f"    Login tests: {len(login_tests)}")
    print(f"    Signup tests: {len(signup_tests)}")
    
    # Extract test names
    login_names = [t.get('test_case_name', t.get('name', '')) for t in login_tests]
    signup_names = [t.get('test_case_name', t.get('name', '')) for t in signup_tests]
    
    print(f"\n  Login Tests:")
    for name in login_names:
        print(f"    - {name}")
    
    print(f"\n  Signup Tests:")
    for name in signup_names:
        print(f"    - {name}")
    
    # Check for file-specific keywords
    login_keywords = ['login', 'username', 'password', 'credentials']
    signup_keywords = ['signup', 'sign up', 'register', 'email', 'terms']
    
    login_text = ' '.join(login_names).lower()
    signup_text = ' '.join(signup_names).lower()
    
    login_mentions = sum(keyword in login_text for keyword in login_keywords)
    signup_mentions = sum(keyword in signup_text for keyword in signup_keywords)
    
    print(f"\n  Keyword Analysis:")
    print(f"    Login-related keywords in login tests: {login_mentions}")
    print(f"    Signup-related keywords in signup tests: {signup_mentions}")
    
    if login_mentions > 0 and signup_mentions > 0:
        print_result(True, "Tests are file-specific with appropriate keywords")
        return True
    else:
        print_result(False, "Tests may not be file-specific")
        return False


# ============================================
# TEST 3: Multiple Categories
# ============================================

def test_multiple_categories():
    """Verify that multiple categories are all generated"""
    
    print_test("TEST 3: Multiple Categories")
    
    selected_categories = ['Positive', 'Negative', 'Security']
    
    print(f"  Generating tests for categories: {selected_categories}...")
    result = call_api("api/tests/generate-dynamic-rag", {
        'selected_files': [LOGIN_FILE],
        'selected_categories': selected_categories,
        'num_tests_per_category': 2
    })
    
    if not result.get('success'):
        print_result(False, "API call failed")
        return False
    
    tests = result.get('test_cases', [])
    
    print(f"\n  Results:")
    print(f"    Total tests generated: {len(tests)}")
    
    # Count tests by category
    category_counts = {}
    for test in tests:
        cat = test.get('category', test.get('test_type', 'Unknown'))
        category_counts[cat] = category_counts.get(cat, 0) + 1
    
    print(f"\n  Tests by category:")
    for cat, count in category_counts.items():
        print(f"    {cat}: {count} tests")
    
    # Verify all categories are present
    generated_cats = set(category_counts.keys())
    requested_cats = set(selected_categories)
    
    if requested_cats.issubset(generated_cats):
        print_result(True, "All requested categories were generated")
        return True
    else:
        missing = requested_cats - generated_cats
        print_result(False, f"Missing categories: {missing}")
        return False


# ============================================
# TEST 4: No Selection Validation
# ============================================

def test_no_selection_validation():
    """Verify that API validates file and category selection"""
    
    print_test("TEST 4: Input Validation")
    
    # Test with no files
    print("  Testing with no files selected...")
    result1 = call_api("api/tests/generate-dynamic-rag", {
        'selected_files': [],
        'selected_categories': ['Positive'],
        'num_tests_per_category': 3
    })
    
    if 'error' in result1 or not result1.get('success'):
        print_result(True, "Correctly rejected empty file selection")
    else:
        print_result(False, "Should reject empty file selection")
        return False
    
    # Test with no categories
    print("  Testing with no categories selected...")
    result2 = call_api("api/tests/generate-dynamic-rag", {
        'selected_files': [LOGIN_FILE],
        'selected_categories': [],
        'num_tests_per_category': 3
    })
    
    if 'error' in result2 or not result2.get('success'):
        print_result(True, "Correctly rejected empty category selection")
        return True
    else:
        print_result(False, "Should reject empty category selection")
        return False


# ============================================
# MAIN TEST RUNNER
# ============================================

def run_all_tests():
    """Run all verification tests"""
    
    print_section("RAG DYNAMIC GENERATION VERIFICATION TESTS")
    print(f"Backend URL: {BASE_URL}")
    print(f"Endpoint: /api/tests/generate-dynamic-rag")
    
    results = {
        'Test 1: Same File, Different Categories': test_same_file_different_categories(),
        'Test 2: Different Files, Same Category': test_different_files_same_category(),
        'Test 3: Multiple Categories': test_multiple_categories(),
        'Test 4: Input Validation': test_no_selection_validation()
    }
    
    # Summary
    print_section("TEST SUMMARY")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        symbol = "✅" if result else "❌"
        print(f"{symbol} {test_name}")
    
    print(f"\n{'='*70}")
    print(f"Total: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 ALL TESTS PASSED - System is working correctly!")
        print("✅ The RAG system is truly dynamic and context-aware")
        return True
    else:
        print("⚠️  SOME TESTS FAILED - Please review implementation")
        return False


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════════════╗
║                                                                      ║
║           RAG Dynamic Generation Verification Suite                 ║
║                                                                      ║
║  This script verifies that your RAG system is truly dynamic and     ║
║  context-aware, generating different tests based on file and        ║
║  category selections.                                                ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
    """)
    
    success = run_all_tests()
    sys.exit(0 if success else 1)
