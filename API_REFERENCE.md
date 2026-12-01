# RAG TestGen InfinityX — Dummy API Reference

## Setup

```bash
pip install fastapi uvicorn
uvicorn rag_testgen_api:app --reload --port 8000
```

- **Swagger UI:** http://localhost:8000/docs  
- **Base URL:** http://localhost:8000

---

## All Endpoints

### Health
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | App info & status |
| GET | `/health` | Health check + AI ready flag |

### User
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/user` | Get current user (initials, role, plan) |

### Data Sources (Screen 1)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/sources` | List all sources + configured status |
| POST | `/api/sources/{source_id}/configure` | Configure a source (sharepoint, jira, github…) |
| DELETE | `/api/sources/{source_id}/configure` | Disconnect a source |
| GET | `/api/sources/{source_id}/files` | Browse files in a configured source |

**Configure body:**
```json
{
  "source_type": "jira",
  "base_url": "https://yourorg.atlassian.net",
  "username": "user@email.com",
  "token": "your_api_token",
  "project": "PROJ"
}
```

### Test Type Selection (Screen 2)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/test-types` | Get all 18 test type cards |
| POST | `/api/test-types/select` | Save selected test types |
| GET | `/api/test-types/selected` | Get currently selected types |

**Select body:**
```json
{ "test_types": ["retrieval_accuracy", "llm_response", "security"] }
```

### Generate Tests (Screen 3)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/tests/generate` | AI-generate test cases from description |
| GET | `/api/tests/generated` | Get all AI-generated cases in session |

**Generate body:**
```json
{
  "description": "Test data ingestion with PDF and DOCX files",
  "source_ids": ["sharepoint", "confluence"],
  "test_type_ids": ["data_ingestion", "retrieval_accuracy"]
}
```

### Execute Validation (Screen 4)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/tests/pre-generated` | Get 130 pre-generated tests (filterable) |
| POST | `/api/tests/execute` | Execute a set of test cases |
| GET | `/api/tests/runs/{run_id}` | Poll run progress & status |

**Filter pre-generated:** `?priority=critical&test_type=security&limit=20&offset=0`

**Execute body:**
```json
{
  "test_case_ids": ["pre_001", "pre_002", "ai_abc12345"],
  "mode": "all"
}
```

### Results & Reports
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/results` | Get test results (optional `?run_id=`) |
| GET | `/api/reports/summary` | High-level summary across all runs |
| GET | `/api/reports/metrics` | Core RAG triad metrics (faithfulness, context relevance, answer relevance) |

---

## Source IDs
`sharepoint` · `azure_devops` · `jira` · `confluence` · `github` · `servicenow`

## Test Type IDs
`data_ingestion` · `retrieval_accuracy` · `llm_response` · `citation_source` · `prompt_handling` · `access_control` · `ai_recommendation` · `workflow` · `conversation_memory` · `security` · `performance` · `audit_traceability` · `negative` · `multi_agent` · `monitoring` · `multimodal` · `summarization` · `user_experience`

## Priority Values
`critical` · `high` · `medium` · `low`
