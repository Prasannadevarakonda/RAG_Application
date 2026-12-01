# 🚀 Ollama Integration - Quick Start

## Install in 5 Minutes

### Step 1: Install Ollama
```bash
# Download and install from:
https://ollama.com

# Verify:
ollama --version
```

### Step 2: Pull a Model
```bash
# Recommended model for test generation:
ollama pull llama3

# Or faster alternative:
ollama pull mistral
```

### Step 3: Start Ollama
```bash
ollama serve
```

### Step 4: Install Python Dependencies
```bash
pip install -r ollama_requirements.txt
```

### Step 5: Test Integration
```bash
# Start backend (in one terminal)
python backend_server.py

# Run tests (in another terminal)
python test_ollama_integration.py
```

---

## Usage Example

### Python API:
```python
from services.ollama_client import get_ollama_client
from services.prompt_builder import PromptBuilder

# Generate test cases
client = get_ollama_client("llama3")
builder = PromptBuilder()

prompt = builder.build_test_generation_prompt(
    file_content="Your document content here...",
    category="Retrieval Accuracy",
    file_name="document.docx"
)

result = client.generate_structured(prompt)
tests = result['test_cases']
```

### REST API:
```bash
# Check health
curl http://localhost:8000/api/ollama/health

# Generate tests
curl -X POST http://localhost:8000/api/tests/generate-with-llm \
  -H "Content-Type: application/json" \
  -d '{
    "selected_files": [{"name": "test.txt", "content": "Sample content"}],
    "selected_categories": ["Retrieval Accuracy"],
    "model": "llama3"
  }'
```

---

## New Endpoints

| Endpoint | Purpose |
|----------|---------|
| `GET /api/ollama/health` | Check Ollama status |
| `GET /api/ollama/models` | List available models |
| `POST /api/tests/generate-with-llm` | LLM-powered generation |
| `POST /api/tests/execute` | Execute test cases |
| `POST /api/tests/evaluate` | Evaluate results |
| `POST /api/tests/execute-and-evaluate` | Complete flow |

---

## Model Selection

| Use Case | Model | Speed | Quality |
|----------|-------|-------|---------|
| **Test Generation** | `llama3` | Medium | ⭐⭐⭐⭐⭐ |
| **Fast Execution** | `mistral` | Fast | ⭐⭐⭐⭐ |
| **Best Reasoning** | `deepseek-r1` | Slow | ⭐⭐⭐⭐⭐ |
| **Lightweight** | `phi3` | Very Fast | ⭐⭐⭐ |

---

## Troubleshooting

**"Cannot connect to Ollama"**
```bash
# Make sure it's running:
ollama serve
```

**"Model not found"**
```bash
# Pull the model:
ollama pull llama3
ollama list  # verify
```

**Slow generation**
```bash
# Use faster model:
ollama pull mistral
```

---

## What's New?

✅ **LLM-Powered Generation** - Intelligent test creation  
✅ **Test Execution Engine** - Run tests with context  
✅ **Smart Evaluation** - Semantic similarity + LLM scoring  
✅ **Parallel Processing** - Fast batch execution  
✅ **Flexible Models** - Choose speed vs quality  

---

## Next Steps

1. ✅ Complete Quick Start above
2. 📖 Read [OLLAMA_INTEGRATION_GUIDE.md](OLLAMA_INTEGRATION_GUIDE.md) for details
3. 🧪 Run [test_ollama_integration.py](test_ollama_integration.py)
4. 🔧 Integrate into your UI/workflow
5. 🚀 Deploy to production

---

**Need Help?** See full documentation: [OLLAMA_INTEGRATION_GUIDE.md](OLLAMA_INTEGRATION_GUIDE.md)
