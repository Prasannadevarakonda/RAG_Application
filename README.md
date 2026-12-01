# RAG Application - Automated Test Case Generator

## 🎯 Overview

This automated test case generator eliminates the manual effort of writing test cases for your RAG (Retrieval-Augmented Generation) application that integrates with multiple data sources like SharePoint, Azure, and Jira.

### The Problem It Solves

**Before:** Manually visiting each integration (SharePoint, Azure, Jira) and writing test cases for:
- Authentication flows
- Data retrieval operations  
- API endpoints
- Error scenarios
- Performance benchmarks
- Security validations

This could take days or weeks depending on complexity.

**After:** Run one Python script and automatically generate comprehensive test cases covering all scenarios in minutes.

## ✨ Features

- **Automated Test Generation**: Generates 30+ test cases automatically
- **Multi-Source Coverage**: Tests for SharePoint, Azure, Jira, and chatbot API
- **Multiple Test Types**:
  - Functional tests
  - Integration tests
  - Performance tests
  - Security tests
  - Negative test cases
- **Multiple Export Formats**: JSON, Markdown, and Excel
- **Configurable**: Easy to customize via YAML config
- **RAG Pipeline Testing**: End-to-end conversation flow tests

## 📋 Generated Test Categories

1. **SharePoint Integration** (Authentication, Document Retrieval, Error Handling)
2. **Azure Services** (Cognitive Search, Embeddings, Blob Storage)
3. **Jira Integration** (API Token Auth, Issue Retrieval, Custom Queries)
4. **Chatbot API** (Endpoints, Authentication, Error Handling)
5. **RAG Pipeline** (Multi-source queries, Context retrieval, Response generation)
6. **Integration Tests** (Cross-source queries, Fallback scenarios)
7. **Performance Tests** (Response time, Load testing, Concurrent users)
8. **Security Tests** (SQL injection, RBAC, PII masking)

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- pip

### Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

### Configuration

Edit `config.yaml` to match your RAG application setup:

```yaml
application:
  name: "Your RAG Chatbot Name"
  base_url: "http://your-api-url.com"

data_sources:
  sharepoint:
    enabled: true
    endpoint: "/api/v1/sharepoint"
    test_queries:
      - "your custom query 1"
      - "your custom query 2"
  
  azure:
    enabled: true
    # ... configure your Azure services
  
  jira:
    enabled: true
    # ... configure your Jira settings
```

### Generate Test Cases

```bash
python test_case_generator.py
```

### Output Files

The script generates three files:

1. **test_cases.json** - Machine-readable format for automation tools
2. **test_cases.md** - Human-readable documentation
3. **test_cases.xlsx** - Excel spreadsheet for test management

## 📊 Sample Output

```
============================================================
RAG Application - Automated Test Case Generator
============================================================
🚀 Generating test cases...
✅ Generated 35 test cases

📄 Exporting test cases...
✅ Exported to test_cases.json
✅ Exported to test_cases.md
✅ Exported to test_cases.xlsx

📊 Test Case Summary:
   Total Test Cases: 35

   By Category:
     - API Endpoints: 3
     - API Security: 2
     - Authentication: 3
     - Blob Storage: 1
     - Cognitive Search: 1
     - Document Retrieval: 3
     - Embeddings: 1
     - Error Handling: 1
     - Integration: 2
     - Issue Retrieval: 3
     - Performance: 2
     - RAG Pipeline: 3
     - Security: 3

   By Priority:
     - high: 28
     - medium: 7

   By Component:
     - Azure: 3
     - Chatbot API: 5
     - End-to-End: 3
     - Jira: 4
     - Multi-Source: 1
     - SharePoint: 4
     - ...
```

## 🎨 Customization

### Add New Test Queries

In `config.yaml`, add queries to any data source:

```yaml
data_sources:
  sharepoint:
    test_queries:
      - "fetch quarterly reports"
      - "search for compliance documents"
```

### Add Custom Test Scenarios

Edit `test_case_generator.py` and add methods like:

```python
def generate_custom_tests(self):
    self.test_cases.append(TestCase(
        test_id=self._create_test_id("CUSTOM"),
        category="Custom Category",
        component="Your Component",
        test_name="Your test name",
        description="Test description",
        test_type="functional",
        priority="high",
        preconditions=["List of preconditions"],
        test_steps=["Step 1", "Step 2"],
        expected_result="What should happen"
    ))
```

Then call it in `generate_all_test_cases()`.

### Extend to New Data Sources

To add a new data source (e.g., Confluence, Salesforce):

1. Add config section in `config.yaml`:
```yaml
data_sources:
  confluence:
    enabled: true
    endpoint: "/api/v1/confluence"
    test_queries:
      - "search confluence spaces"
```

2. Add generator method:
```python
def generate_confluence_tests(self):
    # Your test generation logic
```

3. Call it in `generate_all_test_cases()`.

## 📝 Test Case Structure

Each generated test case includes:

- **Test ID**: Unique identifier (e.g., SP_0001, AZ_0005)
- **Category**: Logical grouping (Authentication, Performance, etc.)
- **Component**: System component being tested
- **Test Name**: Descriptive title
- **Description**: Detailed explanation
- **Type**: functional | integration | performance | security
- **Priority**: high | medium | low
- **Preconditions**: Setup requirements
- **Test Steps**: Step-by-step instructions
- **Expected Result**: Success criteria
- **Actual Result**: Space for test execution results
- **Status**: Not Executed | Passed | Failed
- **Created Date**: Auto-generated timestamp

## 🔧 Integration with Test Management Tools

### Import to Azure DevOps

The generated Excel file can be imported directly to Azure DevOps Test Plans.

### Import to Jira Xray

Use the JSON format for Jira Xray import:
```bash
# Use the generated test_cases.json with Xray API
```

### Import to TestRail

Convert the Excel file or use TestRail's CSV import with the generated data.

## 💡 Use Cases

1. **New Project Setup**: Generate comprehensive test suite for new RAG applications
2. **Regression Testing**: Ensure all integrations work after updates
3. **Documentation**: Maintain up-to-date test documentation
4. **Knowledge Transfer**: Help new team members understand system behavior
5. **Compliance**: Demonstrate test coverage for audits
6. **CI/CD Integration**: Use generated JSON as input for automated test runners

## 🔄 Continuous Testing

Integrate with your CI/CD pipeline:

```yaml
# .github/workflows/test.yml
name: Generate and Run Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - name: Generate test cases
        run: python test_case_generator.py
      
      - name: Run automated tests
        run: pytest test_runner.py
```

## 📚 Next Steps

1. **Run the generator** to create your first test suite
2. **Review generated tests** in the Markdown file
3. **Customize config.yaml** with your specific queries
4. **Execute tests** manually or integrate with automation framework
5. **Update test results** in the Excel file
6. **Regenerate** as your application evolves

## 🤝 Contributing

To extend this generator for your team:

1. Add data source-specific test generators
2. Create domain-specific test scenarios
3. Add custom export formats
4. Integrate with your test automation framework

## 📄 License

MIT License - Feel free to customize for your organization

## 🆘 Support

For issues or questions:
- Review the generated test cases in Markdown format
- Check `config.yaml` configuration
- Ensure all required dependencies are installed

---

**Time Saved**: What used to take days now takes minutes! 🚀
