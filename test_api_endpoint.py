# Test API Endpoint
# Quick test to verify backend connectivity

import requests
import json

print("🧪 Testing Backend API Endpoint...")
print("=" * 50)

# Test 1: Health Check
print("\n1️⃣ Testing Health Endpoint...")
try:
    response = requests.get("http://localhost:8000/health", timeout=5)
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test 2: Ollama Health
print("\n2️⃣ Testing Ollama Health...")
try:
    response = requests.get("http://localhost:8000/api/ollama/health", timeout=5)
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test 3: Generate Integrated Tests (Small Request)
print("\n3️⃣ Testing Generate Integrated Endpoint...")
try:
    payload = {
        "test_count": 1,
        "categories": ["Basic Queries"],
        "data_sources": ["catalog"],
        "generation_mode": "ai",
        "use_variance": True
    }
    
    print(f"   Request: {json.dumps(payload, indent=2)}")
    
    response = requests.post(
        "http://localhost:8000/api/tests/generate-integrated",
        json=payload,
        headers={"Content-Type": "application/json"},
        timeout=60  # 60 second timeout for generation
    )
    
    print(f"   Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"   ✅ Success!")
        print(f"   Generated tests: {result.get('test_count', 0)}")
        
        # Check for variances
        if 'tests' in result and len(result['tests']) > 0:
            first_test = result['tests'][0]
            if 'variances' in first_test:
                print(f"   ✅ Variances found: {len(first_test['variances'])}")
                print(f"   Variance IDs: {[v['variance_id'] for v in first_test['variances']]}")
            else:
                print(f"   ⚠️  No variances in test case!")
    else:
        print(f"   ❌ Error: {response.status_code}")
        print(f"   Response: {response.text[:500]}")
        
except requests.exceptions.Timeout:
    print(f"   ⏱️  Request timed out (>60s)")
except Exception as e:
    print(f"   ❌ Error: {e}")

print("\n" + "=" * 50)
print("Test complete!")
