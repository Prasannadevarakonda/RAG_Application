# Ollama Integration Architecture Diagram

## System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE (UI)                         │
│                     React Frontend (Port 3001)                      │
└────────────────────────────────┬────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      BACKEND API SERVER                             │
│                   FastAPI (Port 8000)                               │
│                                                                     │
│  Existing Endpoints:                                                │
│  ├─ /api/chat                                                       │
│  ├─ /api/sources/{source_id}/configure                            │
│  ├─ /api/tests/generate-integrated                                │
│  │                                                                 │
│  NEW Ollama Endpoints:                                             │
│  ├─ GET  /api/ollama/health         ⭐ NEW                        │
│  ├─ GET  /api/ollama/models         ⭐ NEW                        │
│  ├─ POST /api/tests/generate-with-llm   ⭐ NEW                    │
│  ├─ POST /api/tests/execute             ⭐ NEW                    │
│  ├─ POST /api/tests/evaluate            ⭐ NEW                    │
│  └─ POST /api/tests/execute-and-evaluate  ⭐ NEW                  │
└────────────────────────────────┬────────────────────────────────────┘
                                 │
                 ┌───────────────┼───────────────┐
                 │               │               │
                 ▼               ▼               ▼
      ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
      │   SERVICES   │  │  EXECUTION   │  │  EVALUATION  │
      │   Layer      │  │  Engine      │  │  System      │
      └──────────────┘  └──────────────┘  └──────────────┘
                 │               │               │
                 │               │               │
                 ▼               ▼               ▼
            
╔═══════════════════════════════════════════════════════════════════════╗
║                         SERVICES LAYER                                ║
║                                                                       ║
║  ┌─────────────────────────────────────────────────────────────┐    ║
║  │  ollama_client.py                                           │    ║
║  │  ─────────────────                                          │    ║
║  │  • OllamaClient                                             │    ║
║  │  • Model management (llama3, mistral, deepseek-r1, phi3)   │    ║
║  │  • Health checks                                            │    ║
║  │  • Structured JSON generation                               │    ║
║  │  • Retry logic                                              │    ║
║  │  • Singleton pattern                                        │    ║
║  └─────────────────────────────────────────────────────────────┘    ║
║                                                                       ║
║  ┌─────────────────────────────────────────────────────────────┐    ║
║  │  prompt_builder.py                                          │    ║
║  │  ──────────────────                                         │    ║
║  │  • Test generation prompts                                  │    ║
║  │  • Execution prompts                                        │    ║
║  │  • Evaluation prompts                                       │    ║
║  │  • Checklist-based prompts                                  │    ║
║  │  • Context optimization                                     │    ║
║  │  • Template library                                         │    ║
║  └─────────────────────────────────────────────────────────────┘    ║
╚═══════════════════════════════════════════════════════════════════════╝
                 │
                 ▼
╔═══════════════════════════════════════════════════════════════════════╗
║                       OLLAMA LLM SERVICE                              ║
║                   http://localhost:11434                              ║
║                                                                       ║
║  Available Models:                                                   ║
║  ├─ llama3       (recommended for test generation)                   ║
║  ├─ mistral      (fast execution)                                    ║
║  ├─ deepseek-r1  (best reasoning)                                    ║
║  └─ phi3         (lightweight)                                       ║
╚═══════════════════════════════════════════════════════════════════════╝
                 │
                 ▼
      ┌──────────────────────────────┐
      │   Structured Test Cases      │
      │         (JSON)               │
      └──────────────┬───────────────┘
                     │
                     ▼
╔═══════════════════════════════════════════════════════════════════════╗
║                      EXECUTION ENGINE                                 ║
║                                                                       ║
║  ┌─────────────────────────────────────────────────────────────┐    ║
║  │  test_executor.py                                           │    ║
║  │  ─────────────────                                          │    ║
║  │  • TestExecutor                                             │    ║
║  │  • Execute single test cases                                │    ║
║  │  • Batch execution                                          │    ║
║  │  • Parallel processing (ThreadPoolExecutor)                 │    ║
║  │  • RetrievalSimulator                                       │    ║
║  │  • Execution history tracking                               │    ║
║  └─────────────────────────────────────────────────────────────┘    ║
║                                                                       ║
║  Execution Flow:                                                     ║
║  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐            ║
║  │  Query   │→ │ Context  │→ │   LLM    │→ │ Response │            ║
║  │Extraction│  │Retrieval │  │ Generate │  │ Collect  │            ║
║  └──────────┘  └──────────┘  └──────────┘  └──────────┘            ║
║                                                                       ║
║  Parallel Execution:                                                 ║
║  ┌─────────┐                                                         ║
║  │ Test 1  │───┐                                                     ║
║  ├─────────┤   │                                                     ║
║  │ Test 2  │───┼──→  ThreadPoolExecutor  ──→  Results               ║
║  ├─────────┤   │     (max_workers=10)                               ║
║  │ Test 3  │───┘                                                     ║
║  └─────────┘                                                         ║
╚═══════════════════════════════════════════════════════════════════════╝
                     │
                     ▼
╔═══════════════════════════════════════════════════════════════════════╗
║                     EVALUATION SYSTEM                                 ║
║                                                                       ║
║  ┌─────────────────────────────────────────────────────────────┐    ║
║  │  evaluator.py                                               │    ║
║  │  ─────────────                                              │    ║
║  │  • Evaluator class                                          │    ║
║  │  • LLM-based evaluation                                     │    ║
║  │  • Semantic similarity (sentence-transformers)              │    ║
║  │  • Keyword matching                                         │    ║
║  │  • RAG-specific metrics                                     │    ║
║  │  • Batch evaluation                                         │    ║
║  │  • Report generation                                        │    ║
║  └─────────────────────────────────────────────────────────────┘    ║
║                                                                       ║
║  Evaluation Metrics:                                                 ║
║  ┌────────────────────┐                                              ║
║  │ LLM Evaluation     │  Score: 0-100                                ║
║  │  ├─ Correctness    │  • Factual accuracy                          ║
║  │  ├─ Completeness   │  • Coverage of key points                    ║
║  │  ├─ Relevance      │  • Query relevance                           ║
║  │  ├─ Retrieval      │  • Document quality                          ║
║  │  └─ Hallucination  │  • No fabricated info                        ║
║  └────────────────────┘                                              ║
║                                                                       ║
║  ┌────────────────────┐                                              ║
║  │ Semantic Similarity│  Cosine similarity: 0-1                      ║
║  │  (sentence-trans)  │  • Embedding comparison                      ║
║  └────────────────────┘                                              ║
║                                                                       ║
║  ┌────────────────────┐                                              ║
║  │ Keyword Matching   │  Overlap score: 0-1                          ║
║  │  (fallback)        │  • Token intersection                        ║
║  └────────────────────┘                                              ║
╚═══════════════════════════════════════════════════════════════════════╝
                     │
                     ▼
      ┌──────────────────────────────┐
      │   Evaluation Results         │
      │   • Pass/Fail                │
      │   • Score (0-100)            │
      │   • Detailed metrics         │
      │   • Issues list              │
      └──────────────┬───────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    RESULTS & REPORTING                              │
│                                                                     │
│  • Execution summary                                                │
│  • Evaluation report                                                │
│  • Performance metrics                                              │
│  • JSON/CSV export                                                  │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Data Flow: Complete Test Generation Flow

```
┌─────────────────┐
│  User Request   │
│  "Generate      │
│   tests for     │
│   document X"   │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────────────┐
│  1. File Content Extraction                 │
│     ├─ SharePoint documents                 │
│     ├─ Jira issues                          │
│     ├─ GitHub files                         │
│     └─ Uploaded files                       │
└────────┬────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────┐
│  2. Prompt Builder                          │
│     ├─ Analyze content                      │
│     ├─ Select appropriate template          │
│     ├─ Build context-aware prompt           │
│     └─ Optimize for token limits            │
└────────┬────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────┐
│  3. Ollama LLM Generation                   │
│     Model Selection:                        │
│     ├─ llama3: Quality (default)            │
│     ├─ mistral: Speed                       │
│     ├─ deepseek-r1: Reasoning               │
│     └─ phi3: Lightweight                    │
│                                             │
│     Generate structured JSON:               │
│     {                                       │
│       "test_cases": [                       │
│         {                                   │
│           "test_id": "TC-001",              │
│           "title": "...",                   │
│           "test_steps": [...],              │
│           "expected_result": "..."          │
│         }                                   │
│       ]                                     │
│     }                                       │
└────────┬────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────┐
│  4. Test Execution (Optional)               │
│                                             │
│     Sequential:                             │
│     Test 1 → Test 2 → Test 3 → ...         │
│     Time: N × avg_time                      │
│                                             │
│     Parallel (10 workers):                  │
│     ┌─ Test 1  ┬─ Test 6  ┐                │
│     ├─ Test 2  ├─ Test 7  ┤                │
│     ├─ Test 3  ├─ Test 8  ┤                │
│     ├─ Test 4  ├─ Test 9  ┤                │
│     └─ Test 5  ┴─ Test 10 ┘                │
│     Time: N / workers × avg_time            │
└────────┬────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────┐
│  5. Evaluation                              │
│                                             │
│     For each test result:                   │
│     ├─ LLM evaluation (comprehensive)       │
│     ├─ Semantic similarity (embedding)      │
│     └─ Keyword matching (fallback)          │
│                                             │
│     Aggregate metrics:                      │
│     ├─ Pass rate                            │
│     ├─ Average score                        │
│     ├─ Performance stats                    │
│     └─ Issue summary                        │
└────────┬────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────┐
│  6. Results Dashboard                       │
│     ├─ Test cases (JSON)                    │
│     ├─ Execution results                    │
│     ├─ Evaluation report                    │
│     ├─ Performance metrics                  │
│     └─ Export options                       │
└─────────────────────────────────────────────┘
```

---

## Component Interaction Diagram

```
     ┌───────────────────────────────────────────────┐
     │         FRONTEND (React)                      │
     │  • File selection                             │
     │  • Category selection                         │
     │  • Generate button                            │
     └──────────────┬────────────────────────────────┘
                    │ HTTP POST
                    │ /api/tests/generate-with-llm
                    ▼
     ┌───────────────────────────────────────────────┐
     │         BACKEND (FastAPI)                     │
     │  ┌────────────────────────────────────────┐   │
     │  │  Endpoint Handler                      │   │
     │  │  1. Validate request                   │   │
     │  │  2. Extract parameters                 │   │
     │  │  3. Call services                      │   │
     │  └────────┬───────────────────────────────┘   │
     │           │                                    │
     │           ▼                                    │
     │  ┌────────────────────────────────────────┐   │
     │  │  Service Orchestration                 │   │
     │  │  • Import services                     │   │
     │  │  • Initialize clients                  │   │
     │  │  • Manage workflow                     │   │
     │  └────────┬───────────────────────────────┘   │
     └───────────┼────────────────────────────────────┘
                 │
                 ▼
     ┌───────────────────────────────────────────────┐
     │  SERVICES LAYER                               │
     │  ┌─────────────────┐  ┌─────────────────┐    │
     │  │ OllamaClient    │  │ PromptBuilder   │    │
     │  │ ────────────    │  │ ─────────────   │    │
     │  │ • generate()    │◄─│ • build_test_   │    │
     │  │ • generate_     │  │   generation_   │    │
     │  │   structured()  │  │   prompt()      │    │
     │  │ • check_health()│  │ • build_exec_   │    │
     │  └────────┬────────┘  │   prompt()      │    │
     │           │           └─────────────────┘    │
     └───────────┼────────────────────────────────────┘
                 │ HTTP POST
                 │ http://localhost:11434/api/generate
                 ▼
     ┌───────────────────────────────────────────────┐
     │  OLLAMA SERVICE                               │
     │  • Model: llama3/mistral/deepseek-r1/phi3     │
     │  • Generate structured JSON                   │
     │  • Return test cases                          │
     └──────────────┬────────────────────────────────┘
                    │ JSON Response
                    ▼
     ┌───────────────────────────────────────────────┐
     │  BACKEND (Processing)                         │
     │  • Parse JSON                                 │
     │  • Add metadata                               │
     │  • Transform format                           │
     └──────────────┬────────────────────────────────┘
                    │ JSON Response
                    ▼
     ┌───────────────────────────────────────────────┐
     │  FRONTEND (Display)                           │
     │  • Show test cases                            │
     │  • Enable execution                           │
     │  • Provide export options                     │
     └───────────────────────────────────────────────┘
```

---

## Performance: Parallel Execution

```
Sequential Execution (10 tests, 5s each):
┌─────┐     ┌─────┐     ┌─────┐             ┌─────┐
│ T1  │ --> │ T2  │ --> │ T3  │ --> ... --> │ T10 │
└─────┘     └─────┘     └─────┘             └─────┘
  5s          5s          5s                   5s
  
Total Time: 50 seconds


Parallel Execution (10 tests, 5 workers):
Worker 1: ┌─────┐     ┌─────┐
          │ T1  │ --> │ T6  │
          └─────┘     └─────┘
            5s          5s

Worker 2: ┌─────┐     ┌─────┐
          │ T2  │ --> │ T7  │
          └─────┘     └─────┘
            5s          5s

Worker 3: ┌─────┐     ┌─────┐
          │ T3  │ --> │ T8  │
          └─────┘     └─────┘
            5s          5s

Worker 4: ┌─────┐     ┌─────┐
          │ T4  │ --> │ T9  │
          └─────┘     └─────┘
            5s          5s

Worker 5: ┌─────┐     ┌─────┐
          │ T5  │ --> │ T10 │
          └─────┘     └─────┘
            5s          5s

Total Time: 10 seconds (5x faster!)
```

---

## Model Selection Decision Tree

```
                    Start
                      │
                      ▼
            ┌─────────────────────┐
            │ What's your         │
            │ priority?           │
            └─────────────────────┘
                      │
        ┌─────────────┼─────────────┐
        │             │             │
        ▼             ▼             ▼
   ┌────────┐   ┌────────┐   ┌────────┐
   │ Speed  │   │Quality │   │  RAM   │
   └────┬───┘   └────┬───┘   └────┬───┘
        │            │            │
        ▼            ▼            ▼
   ┌─────────┐ ┌─────────┐ ┌─────────┐
   │mistral  │ │ llama3  │ │  phi3   │
   │         │ │ or      │ │         │
   │15-20/min│ │deepseek │ │30-40/min│
   └─────────┘ │         │ └─────────┘
               │5-10/min │
               └─────────┘

Use Cases:
• mistral: Fast iteration, large batches, prototyping
• llama3: Production, quality tests, final generation
• deepseek-r1: Complex reasoning, reduced hallucination
• phi3: Resource-constrained, lightweight testing
```

---

This architecture provides:
✅ Modular design with clear separation of concerns
✅ Scalable parallel execution
✅ Multiple model support
✅ Comprehensive evaluation
✅ Production-ready error handling
