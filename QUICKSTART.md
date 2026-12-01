# 🚀 Quick Start Guide

## What Problem Does This Solve?

You have a RAG application connected to:
- **SharePoint** (document management)
- **Azure** (cognitive search, OpenAI embeddings, blob storage)
- **Jira** (project management, issues)
- **Chatbot API** (user interface)

**The Problem:** Manually writing test cases for all these integrations, API endpoints, security scenarios, and performance benchmarks takes DAYS or WEEKS.

**The Solution:** This automated test case generator creates 27+ comprehensive test cases in SECONDS.

---

## ⚡ Run This in 3 Steps

### Step 1: Install Dependencies (1 minute)
```bash
pip install -r requirements.txt
```

### Step 2: Run the Generator (5 seconds)
```bash
python test_case_generator.py
```

### Step 3: Review Your Test Cases
You now have:
- ✅ `test_cases.json` - For automation tools
- ✅ `test_cases.md` - Human-readable documentation  
- ✅ `test_cases.xlsx` - Excel spreadsheet for test management

---

## 📝 What You Get

### **27 Automatically Generated Test Cases** covering:

#### 🔐 Authentication (2 tests)
- SharePoint OAuth2 authentication
- Jira API token authentication

#### 📄 Document Retrieval (3 SharePoint tests)
- Fetch documents from project folder
- Search for meeting notes
- Retrieve latest updates

#### ☁️ Azure Integration (3 tests)
- Cognitive Search integration
- Embedding generation (OpenAI)
- Blob Storage document retrieval

#### 🎫 Jira Integration (4 tests)
- API authentication
- Fetch open issues
- Get sprint details
- Retrieve ticket history

#### 💬 Chatbot API (5 tests)
- Chat endpoint success scenario
- Query endpoint tests
- Feedback endpoint tests
- Unauthorized access tests
- Invalid token handling

#### 🔄 RAG Pipeline (3 end-to-end tests)
- Multi-source queries (SharePoint + Jira)
- Document retrieval with summarization
- Jira-specific filtering

#### 🔗 Integration Tests (2 tests)
- Simultaneous queries to all sources
- Graceful degradation when one source fails

#### ⚡ Performance Tests (2 tests)
- Response time measurement (< 3 seconds for 95% of queries)
- Concurrent user load testing (100 users)

#### 🛡️ Security Tests (3 tests)
- SQL injection protection
- Role-based access control (RBAC)
- PII data masking in logs

---

## 🎨 Customize for Your Application

### Add Your Own Test Queries

Edit `config.yaml`:

```yaml
data_sources:
  sharepoint:
    test_queries:
      - "fetch quarterly reports"          # Add your query
      - "search compliance documents"      # Add another
  
  jira:
    test_queries:
      - "get bugs assigned to devops team" # Custom query
```

Then re-run:
```bash
python test_case_generator.py
```

New test cases are automatically generated!

---

## 📊 Output Examples

### JSON Format (for automation)
```json
{
  "test_id": "SP_0001",
  "category": "Authentication",
  "test_name": "Verify SharePoint OAuth2 authentication",
  "priority": "high",
  "test_steps": [
    "Send authentication request to SharePoint",
    "Verify access token is received",
    "Validate token expiry time"
  ]
}
```

### Markdown Format (for documentation)
```markdown
### SP_0001: Verify SharePoint OAuth2 authentication

**Component:** SharePoint
**Type:** functional
**Priority:** high

**Test Steps:**
1. Send authentication request to SharePoint
2. Verify access token is received
3. Validate token expiry time

**Expected Result:** Authentication successful with valid access token
```

### Excel Format (for test management)
| Test ID | Category | Component | Test Name | Priority | Status |
|---------|----------|-----------|-----------|----------|--------|
| SP_0001 | Authentication | SharePoint | Verify OAuth2 | high | Not Executed |

---

## 🔧 Next Steps

### Option 1: Manual Testing
1. Open `test_cases.xlsx` in Excel
2. Execute each test manually
3. Fill in "Actual Result" and "Status" columns
4. Track progress

### Option 2: Automated Testing
1. Use `test_runner.py` as a template
2. Implement API calls for your endpoints
3. Run: `python test_runner.py`
4. Get automated test results

### Option 3: CI/CD Integration
1. Add to your GitHub Actions / Azure DevOps pipeline
2. Run tests on every commit
3. Generate reports automatically

### Option 4: Use with Pytest
1. See `test_pytest_example.py` for examples
2. Run: `pytest test_pytest_example.py -v`
3. Get detailed pytest reports

---

## 💡 Real-World Usage Scenarios

### Scenario 1: New Feature Testing
You added a new integration (e.g., Confluence). Update `config.yaml`:
```yaml
data_sources:
  confluence:
    enabled: true
    test_queries:
      - "search confluence pages"
```
Run generator → Instant test cases for Confluence!

### Scenario 2: Regression Testing
Before deploying updates:
1. Run the generator
2. Execute all tests
3. Verify nothing broke
4. Deploy with confidence

### Scenario 3: Compliance / Audit
Need to show test coverage?
- Share `test_cases.md` with auditors
- Show comprehensive coverage across all components
- Demonstrate security testing

### Scenario 4: Onboarding New Team Members
New developer joins your team:
- Give them `test_cases.md`
- They understand the entire system through test cases
- Learn what each component does and how they integrate

---

## 📈 Time Savings

| Activity | Manual | Automated | Time Saved |
|----------|--------|-----------|------------|
| Write test cases | 2-3 days | 5 seconds | 99.9% |
| Update test cases | 4-6 hours | 5 seconds | 99.9% |
| Document system | 1 day | Instant | 100% |
| Generate reports | 2-3 hours | Instant | 100% |

---

## 🆘 Troubleshooting

### Issue: "Module not found"
**Solution:** Install dependencies
```bash
pip install -r requirements.txt
```

### Issue: "Config file not found"
**Solution:** Ensure `config.yaml` is in the same directory
```bash
ls config.yaml  # Check if file exists
```

### Issue: Want to add custom test scenarios
**Solution:** Edit `test_case_generator.py`
- Find `generate_all_test_cases()` method
- Add your custom generator method
- Re-run the script

---

## 🎯 Summary

✅ **Automated test case generation** - 27 test cases in seconds  
✅ **Multi-format export** - JSON, Markdown, Excel  
✅ **Comprehensive coverage** - All integrations, API, security, performance  
✅ **Easily customizable** - Edit config to add your scenarios  
✅ **CI/CD ready** - Integrate with your pipeline  
✅ **Framework agnostic** - Use with pytest, unittest, or manually  

**Bottom Line:** What took days now takes seconds. Focus on building features, not writing test documentation! 🚀
