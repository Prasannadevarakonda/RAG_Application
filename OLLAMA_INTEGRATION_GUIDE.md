# Ollama LLM Integration for RAG Test Generator

## 🚀 Overview

Your RAG Test Generator now includes **Ollama LLM integration** for intelligent, AI-powered test case generation and execution. This upgrade transforms your framework from template-based generation to context-aware, LLM-powered test creation.

---

## 📦 What's New

### New Components

```
RAG_Application/
│
├── services/                          # ⭐ NEW: LLM Service Layer
│   ├── ollama_client.py              # Ollama API client
│   ├── prompt_builder.py             # Prompt engineering
│   └── __init__.py
│
├── execution/                         # ⭐ NEW: Test Execution Engine
│   ├── test_executor.py              # Execute tests with LLM
│   └── __init__.py
│
├── evaluation/                        # ⭐ NEW: Test Evaluation
│   ├── evaluator.py                  # Evaluate test results
│   └── __init__.py
│
└── backend_server.py                 # ⭐ UPDATED: New Ollama endpoints
```

### New API Endpoints

| Endpoint | Purpose |
|----------|---------|
| `GET /api/ollama/health` | Check Ollama status |
| `GET /api/ollama/models` | List available models |
| `POST /api/tests/generate-with-llm` | LLM-powered test generation |
| `POST /api/tests/execute` | Execute test cases |
| `POST /api/tests/evaluate` | Evaluate test results |
| `POST /api/tests/execute-and-evaluate` | Complete flow |

---

## 🛠️ Installation

### Step 1: Install Ollama

**Windows/Mac/Linux:**
```bash
# Download from official site
https://ollama.com

# Verify installation
ollama --version
```

### Step 2: Pull Models

```bash
# Recommended for test generation (best balance)
ollama pull llama3

# Alternative models
ollama pull mistral      # Faster execution
ollama pull deepseek-r1  # Better reasoning
ollama pull phi3         # Lightweight
```

### Step 3: Start Ollama Server

```bash
# Start Ollama service
ollama serve

# Verify it's running (should return model list)
curl http://localhost:11434/api/tags
```

### Step 4: Install Python Dependencies

```bash
# For semantic similarity evaluation (optional but recommended)
pip install sentence-transformers scikit-learn
```

---

## 🎯 Quick Start

### 1. Check Ollama Health

```python
import requests

response = requests.get("http://localhost:8000/api/ollama/health")
print(response.json())

# Expected output:
# {
#   "status": "healthy",
#   "current_model": "llama3",
#   "model_available": True,
#   "available_models": ["llama3", "mistral", ...]
# }
```

### 2. Generate Tests with LLM

```python
import requests

payload = {
    "selected_files": [
        {
            "name": "user_guide.docx",
            "content": "This document explains user authentication..."
        }
    ],
    "selected_categories": ["Retrieval Accuracy", "Security"],
    "additional_context": "Generate tests for SharePoint RAG system",
    "model": "llama3",
    "max_tests_per_file": 5
}

response = requests.post(
    "http://localhost:8000/api/tests/generate-with-llm",
    json=payload
)

result = response.json()
print(f"Generated {result['generated']} tests")
print(result['test_cases'])
```

### 3. Execute Tests

```python
import requests

payload = {
    "test_cases": [
        {
            "test_id": "TC-001",
            "title": "Test document retrieval",
            "test_data": {
                "input_query": "How do I reset my password?"
            },
            "expected_result": "System retrieves user guide document"
        }
    ],
    "model": "llama3",
    "parallel": True,
    "max_workers": 5
}

response = requests.post(
    "http://localhost:8000/api/tests/execute",
    json=payload
)

results = response.json()
print(results['summary'])
```

### 4. Evaluate Results

```python
import requests

payload = {
    "execution_results": [
        {
            "test_id": "TC-001",
            "query": "How do I reset my password?",
            "response": "To reset password, click Forgot Password...",
            "expected_result": "System retrieves user guide",
            "metadata": {"test_type": "Positive"}
        }
    ],
    "use_llm": True,
    "model": "llama3"
}

response = requests.post(
    "http://localhost:8000/api/tests/evaluate",
    json=payload
)

evaluation = response.json()
print(f"Pass rate: {evaluation['evaluation']['pass_rate']}")
print(f"Avg score: {evaluation['evaluation']['average_score']}/100")
```

### 5. Complete Flow (Generate → Execute → Evaluate)

```python
import requests

payload = {
    "test_cases": [...],  # Your test cases
    "model": "llama3",
    "parallel": True,
    "use_llm": True
}

response = requests.post(
    "http://localhost:8000/api/tests/execute-and-evaluate",
    json=payload
)

result = response.json()
print("Execution:", result['execution']['summary'])
print("Evaluation:", result['evaluation']['evaluation'])
```

---

## 🏗️ Architecture

### Before (Template-Based)
```
UI → Backend API → Static Templates → JSON Output
```

### After (LLM-Powered)
```
UI
 ↓
Backend API
 ↓
File Content Extraction
 ↓
Prompt Builder (Context-Aware)
 ↓
Ollama LLM (llama3/mistral/deepseek-r1)
 ↓
Structured Test Cases (JSON)
 ↓
Test Executor
 ↓
Evaluator (Semantic Similarity + LLM)
 ↓
Results Dashboard
```

---

## 🎨 Usage Examples

### Example 1: Generate Tests from SharePoint Document

```python
from services.ollama_client import get_ollama_client
from services.prompt_builder import PromptBuilder

# Initialize
client = get_ollama_client("llama3")
builder = PromptBuilder()

# Build prompt
prompt = builder.build_test_generation_prompt(
    file_content="SharePoint document about employee onboarding...",
    category="Retrieval Accuracy",
    file_name="employee_onboarding.docx",
    additional_context="Focus on retrieval precision",
    test_types=["Positive", "Negative"]
)

# Generate
result = client.generate_structured(prompt, temperature=0.7)
tests = result['test_cases']

print(f"Generated {len(tests)} test cases")
for test in tests:
    print(f"- {test['title']}")
```

### Example 2: Execute Test with Custom Context

```python
from execution.test_executor import get_test_executor

# Initialize executor
executor = get_test_executor("llama3")

# Define test case
test_case = {
    "test_id": "TC-CUSTOM-001",
    "title": "Verify password reset retrieval",
    "test_data": {
        "input_query": "How do I reset my password?"
    },
    "expected_result": "Returns password reset instructions",
    "category": "Retrieval Accuracy"
}

# Custom retrieval context
context = """
[Document: IT_User_Guide.docx]
Password Reset Instructions:
1. Go to login page
2. Click 'Forgot Password'
3. Enter your email
4. Check email for reset link
"""

# Execute
result = executor.execute(test_case, retrieval_context=context)

print(f"Status: {result['status']}")
print(f"Response: {result['response']}")
print(f"Time: {result['execution_time_seconds']}s")
```

### Example 3: Batch Execution with Parallel Processing

```python
from execution.test_executor import get_test_executor

executor = get_test_executor("mistral")  # Faster model

test_cases = [
    {"test_id": "TC-001", "test_data": {"input_query": "Query 1"}},
    {"test_id": "TC-002", "test_data": {"input_query": "Query 2"}},
    {"test_id": "TC-003", "test_data": {"input_query": "Query 3"}},
    # ... 100 more tests
]

# Execute in parallel
results = executor.execute_batch(
    test_cases,
    parallel=True,
    max_workers=10  # 10 concurrent executions
)

summary = executor.get_execution_summary()
print(f"Executed {summary['total_executed']} tests")
print(f"Success rate: {summary['success_rate']}")
print(f"Avg time: {summary['average_execution_time_seconds']}s per test")
```

### Example 4: Evaluation with Semantic Similarity

```python
from evaluation.evaluator import get_evaluator

# Initialize with semantic similarity enabled
evaluator = get_evaluator(use_llm=True, model="llama3")

execution_result = {
    "test_id": "TC-001",
    "query": "What is the return policy?",
    "response": "You can return items within 30 days with receipt.",
    "expected_result": "Items can be returned within 30 days.",
    "metadata": {"test_type": "Positive"}
}

# Evaluate
evaluation = evaluator.evaluate(execution_result, use_semantic=True)

print(f"Pass: {evaluation['pass']}")
print(f"Score: {evaluation['score']}/100")
print(f"Semantic similarity: {evaluation['metrics']['semantic_similarity']}")
print(f"Reasoning: {evaluation['reasoning']}")
```

---

## 🔧 Configuration

### Model Selection

Choose the right model for your use case:

```python
from services.ollama_client import ModelRegistry

# Get recommended model for specific task
test_gen_model = ModelRegistry.get_model_for_task("test_generation")  # llama3
fast_model = ModelRegistry.get_model_for_task("fast_execution")       # mistral
reasoning_model = ModelRegistry.get_model_for_task("reasoning")       # deepseek-r1
```

### Model Comparison

| Model | Speed | Quality | RAM | Best For |
|-------|-------|---------|-----|----------|
| **llama3** | Medium | High | 8GB | Test generation (recommended) |
| **mistral** | Fast | Good | 4GB | Fast execution, large batches |
| **deepseek-r1** | Slow | Excellent | 16GB | Complex reasoning, reduced hallucination |
| **phi3** | Very Fast | Moderate | 2GB | Lightweight local testing |

### Temperature Settings

```python
# Conservative (structured output)
client.generate(prompt, temperature=0.3)

# Balanced (recommended)
client.generate(prompt, temperature=0.7)

# Creative (diverse outputs)
client.generate(prompt, temperature=0.9)
```

---

## 📊 Performance Optimization

### 1. Use Parallel Execution

```python
# Sequential (slow)
results = executor.execute_batch(tests, parallel=False)
# Time: ~10s per test = 1000s for 100 tests

# Parallel (fast)
results = executor.execute_batch(tests, parallel=True, max_workers=10)
# Time: ~10s total for 100 tests
```

### 2. Choose Appropriate Models

```python
# For test generation (quality matters)
client = get_ollama_client("llama3")

# For execution (speed matters)
executor = get_test_executor("mistral")
```

### 3. Limit Context Length

```python
from services.prompt_builder import PromptBuilder

# Automatically truncates long content
optimized_content = PromptBuilder.optimize_prompt_length(
    long_document,
    max_length=4000
)
```

### 4. Batch Processing

```python
# Process 100 files in batches of 10
files = [...]  # 100 files
batch_size = 10

for i in range(0, len(files), batch_size):
    batch = files[i:i+batch_size]
    results = process_batch(batch)
```

---

## 🔍 Troubleshooting

### Issue 1: "Cannot connect to Ollama"

**Solution:**
```bash
# Make sure Ollama is running
ollama serve

# Check if it's accessible
curl http://localhost:11434/api/tags
```

### Issue 2: "Model not found"

**Solution:**
```bash
# Pull the model
ollama pull llama3

# Verify it's installed
ollama list
```

### Issue 3: Slow generation

**Causes & Solutions:**

1. **Large context:** Truncate content using `PromptBuilder.optimize_prompt_length()`
2. **Heavy model:** Switch to `mistral` or `phi3`
3. **Sequential processing:** Enable `parallel=True`
4. **Low RAM:** Use smaller model or reduce batch size

### Issue 4: JSON parsing errors

**Solution:**
```python
# Use generate_structured() with retry logic
result = client.generate_structured(
    prompt,
    temperature=0.3,  # Lower temperature for structured output
    max_retries=3     # Retry on parse errors
)

# Check for errors
if "error" in result:
    print(f"Parsing failed: {result['raw_response']}")
```

### Issue 5: Semantic similarity not working

**Solution:**
```bash
# Install required libraries
pip install sentence-transformers scikit-learn

# Verify installation
python -c "from sentence_transformers import SentenceTransformer; print('OK')"
```

---

## 🎓 Best Practices

### 1. Prompt Engineering

**❌ Bad Prompt:**
```python
prompt = "Generate tests"
```

**✅ Good Prompt:**
```python
prompt = builder.build_test_generation_prompt(
    file_content=actual_content,
    category="Retrieval Accuracy",
    file_name="document.docx",
    additional_context="Focus on retrieval precision for technical documents",
    test_types=["Positive", "Negative", "Boundary"]
)
```

### 2. Error Handling

```python
try:
    result = client.generate_structured(prompt)
    if "error" in result:
        # Handle parsing errors gracefully
        fallback_tests = generate_template_based_tests()
except Exception as e:
    # Log error and continue
    logger.error(f"LLM generation failed: {e}")
    fallback_tests = []
```

### 3. Caching

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def generate_tests_cached(file_hash, category):
    """Cache test generation results"""
    return client.generate_structured(prompt)
```

### 4. Model Switching

```python
# Start with fast model for quick iteration
client = get_ollama_client("mistral")

# Switch to quality model for final generation
if production_mode:
    client = get_ollama_client("llama3")
```

---

## 🚦 Testing the Integration

### Test Script

Create `test_ollama_integration.py`:

```python
import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test Ollama health check"""
    response = requests.get(f"{BASE_URL}/api/ollama/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    print("✅ Health check passed")

def test_generation():
    """Test LLM-powered generation"""
    payload = {
        "selected_files": [
            {"name": "test.txt", "content": "Sample document content"}
        ],
        "selected_categories": ["Retrieval Accuracy"],
        "model": "llama3"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/tests/generate-with-llm",
        json=payload
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert len(data["test_cases"]) > 0
    print(f"✅ Generated {data['generated']} tests")

def test_execution():
    """Test execution"""
    payload = {
        "test_cases": [
            {
                "test_id": "TEST-001",
                "test_data": {"input_query": "Test query"}
            }
        ],
        "model": "llama3"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/tests/execute",
        json=payload
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    print(f"✅ Executed {len(data['results'])} tests")

if __name__ == "__main__":
    print("Testing Ollama Integration...\n")
    test_health()
    test_generation()
    test_execution()
    print("\n✅ All tests passed!")
```

Run:
```bash
python test_ollama_integration.py
```

---

## 📈 Next Steps

### Phase 1: Basic Integration (Completed ✅)
- ✅ Ollama client
- ✅ Prompt builder
- ✅ Test executor
- ✅ Evaluator
- ✅ API endpoints

### Phase 2: Advanced Features (Recommended)
- [ ] Vector database integration (ChromaDB/FAISS)
- [ ] Real document retrieval
- [ ] RAGAS metrics
- [ ] Hallucination detection
- [ ] Auto-regression testing

### Phase 3: Production Features
- [ ] Result storage (PostgreSQL)
- [ ] Async execution (Celery)
- [ ] Web dashboard
- [ ] CI/CD integration
- [ ] Performance analytics

---

## 📚 Additional Resources

- **Ollama Documentation:** https://ollama.com/docs
- **Prompt Engineering Guide:** https://www.promptingguide.ai
- **RAG Best Practices:** https://docs.llamaindex.ai/en/stable/examples/evaluation/
- **RAGAS Framework:** https://github.com/explodinggradients/ragas

---

## 🤝 Support

For issues or questions:
1. Check `/api/ollama/health` endpoint
2. Verify Ollama is running: `ollama list`
3. Check logs in terminal where backend is running
4. Test individual components using the examples above

---

**🎉 Congratulations! Your RAG Test Generator is now powered by Ollama LLM!**
