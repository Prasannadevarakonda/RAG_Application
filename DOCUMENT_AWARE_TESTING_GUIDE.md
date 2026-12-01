# 📚 Document-Aware Test Generation Guide

## Overview
This guide explains how to leverage OpenAI to read documents properly and generate high-quality test cases with accurate variances based on actual document content.

---

## 🎯 How to Ask for Better Test Generation

### **1. Reference Specific Document Sections**

**Instead of generic requests:**
```
❌ "Generate retrieval tests"
```

**Ask with document context:**
```
✅ "Based on the Employee_Handbook.pdf (Pages 10-15), generate retrieval accuracy tests that:
   - Validate the leave policy details in section 3.1
   - Test query variations for benefits information in section 3.2
   - Verify accurate retrieval of remote work guidelines from section 4"
```

---

### **2. Content-Driven Test Scenarios**

**Poor approach:**
```
❌ "Create 5 tests for security"
```

**Document-aware approach:**
```
✅ "Using Security_Policy.pdf, create tests that validate:
   1. Access control rules mentioned on page 5
   2. Data encryption requirements from section 2.3
   3. Authentication protocols described on pages 8-9
   4. Incident response procedures in section 5
   5. Password policy specifications from page 12"
```

---

### **3. Variance Generation from Document Context**

When generating variances for test data, reference the document:

**Original Test Query:**
```
"What are the annual leave entitlements?"
```

**How to Request Better Variances:**
```
✅ "Generate 5 semantic variations that would retrieve the same information from 
   the Employee Handbook section on leave policies (Page 14):
   - Use different phrasings (formal/informal)
   - Include synonyms (vacation/leave/time off)
   - Vary question structure (what/how/explain)
   - Maintain focus on ANNUAL leave (not sick leave or other types)"
```

**Expected Quality Variances:**
```
1. "How many days of annual vacation do employees receive?"
2. "Explain the yearly leave allowance policy"
3. "What is the annual time-off entitlement?"
4. "How much paid leave do staff get per year?"
5. "Describe the annual vacation days policy"
```

---

## 📖 Document Reading Best Practices

### **1. Upload Context-Rich Documents**

When selecting data sources:
- ✅ Choose documents with clear structure (headings, sections, page numbers)
- ✅ Prefer documents with specific factual content
- ✅ Include policy documents, manuals, specifications
- ❌ Avoid generic marketing content without specific details

### **2. Provide Page-Specific Guidance**

```
✅ "Focus on Technical_Specifications.pdf pages 20-35 which cover:
   - API endpoint definitions (pages 20-25)
   - Authentication flows (pages 26-30)
   - Error codes (pages 31-35)"
```

### **3. Request Citation Validation**

```
✅ "Generate tests that verify:
   1. The correct information is retrieved
   2. Citations reference the correct page numbers
   3. Source attribution matches the actual document
   
   Example expected result:
   'Employees receive 20 days annual leave. Source: HR_Policy.pdf (Page 14)'"
```

---

## 🔄 Smart Variance Generation

### **Understanding Variance Types**

Your system generates 5 types of variances:

1. **Exact Match** - Slight rephrasing, same keywords
2. **Paraphrased** - Different words, same meaning
3. **Shortened** - Concise version
4. **Conversational** - Natural language style
5. **Technical** - Formal/precise wording

### **How to Request Context-Aware Variances**

**Step 1: Identify the Core Information Need**
```
Original: "What are the data retention requirements?"
Core info: Specific retention periods and policies from Compliance doc
```

**Step 2: Request Variances That Preserve Context**
```
✅ "Generate variances that all seek the retention period information from 
   Data_Governance_Policy.pdf section 4.2:
   - Keep focus on TIME PERIODS (days/months/years)
   - Maintain focus on DATA TYPES mentioned (PII, financial, logs)
   - Preserve the compliance context (legal requirements)"
```

**Step 3: Validate Variances**
```
Each variance should:
- Retrieve the SAME section of the document
- Return the SAME factual answer
- Use different linguistic approaches
```

---

## 🎨 Prompt Templates for Users

### **Template 1: Category-Based with Document Context**
```
"Generate [NUMBER] [CATEGORY] tests using [DOCUMENT_NAME] that:
- Focus on [SPECIFIC_SECTION/PAGES]
- Validate [SPECIFIC_REQUIREMENTS]
- Include citations with page numbers
- Cover positive, negative, and edge cases"

Example:
"Generate 5 Retrieval Accuracy tests using Security_Standards.pdf that:
- Focus on access control requirements (Pages 10-15)
- Validate role-based permissions mentioned in section 3
- Include citations with page numbers
- Cover positive (authorized), negative (unauthorized), and edge cases"
```

### **Template 2: Content Validation Testing**
```
"Based on [DOCUMENT_NAME], create tests that verify:
1. [SPECIFIC_FACT_1] is accurately retrieved
2. [SPECIFIC_FACT_2] returns correct citations
3. [SPECIFIC_PROCESS] is explained completely
4. Edge cases like [SCENARIO] are handled"

Example:
"Based on Employee_Benefits.pdf, create tests that verify:
1. Healthcare enrollment periods (Page 8) are accurately retrieved
2. 401k contribution limits (Page 15) return correct citations
3. Dependent coverage rules (Section 4) are explained completely
4. Edge cases like mid-year policy changes are handled"
```

### **Template 3: Variance Generation Request**
```
"For test data '[ORIGINAL_QUERY]', generate [NUMBER] semantic variations that:
- Maintain focus on [KEY_CONCEPT]
- Would retrieve information from [DOCUMENT] [SECTION]
- Use different phrasings: [FORMAL/CASUAL/TECHNICAL]
- Preserve core intent: [INTENT_DESCRIPTION]"

Example:
"For test data 'What is the maximum PTO carryover?', generate 5 variations that:
- Maintain focus on CARRYOVER limits (not total PTO)
- Would retrieve info from HR_Policy.pdf Section 5.3
- Use different phrasings: formal, casual, and technical
- Preserve core intent: finding the specific carryover cap number"
```

---

## 🔍 Common Pitfalls to Avoid

### ❌ **Pitfall 1: Generic Requests**
```
Bad: "Generate some tests"
Why: AI doesn't know what content to reference
```

### ❌ **Pitfall 2: Ignoring Document Structure**
```
Bad: "Test the whole 100-page document"
Why: Too broad, loses focus, generates generic tests
```

### ❌ **Pitfall 3: Topic-Changing Variances**
```
Bad Variance Request: "Create different questions"
Result: Original "What is annual leave?" → Variance "What is sick leave?" ❌
Why: Changes the topic/intent
```

### ❌ **Pitfall 4: No Validation Criteria**
```
Bad: "Generate tests for this document"
Why: No clear success criteria or expected outcomes
```

---

## ✅ Success Checklist

When requesting test generation, ensure you:

- [ ] Specify which documents to use
- [ ] Identify specific sections/pages if possible
- [ ] Define what needs to be validated
- [ ] Request citations and source attribution
- [ ] Ask for multiple test types (positive/negative/edge)
- [ ] Provide context for variance generation
- [ ] Define success criteria for tests

---

## 🚀 Advanced Usage

### **Multi-Document Testing**
```
"Using both Security_Policy.pdf and Access_Control_Guide.pdf:
1. Generate cross-document validation tests
2. Verify consistency between authentication rules in both docs
3. Test that search retrieves relevant content from both sources
4. Include citations from both documents in expected results"
```

### **Hierarchical Testing**
```
"For SharePoint source 'HR Documents':
- Generate tests for each subfolder (Policies, Procedures, Forms)
- Ensure source attribution includes folder structure
- Validate that queries correctly identify document location
- Test retrieval accuracy within specific folder contexts"
```

### **Content-Evolution Testing**
```
"Compare Old_Policy_v1.pdf and New_Policy_v2.pdf:
- Generate tests that identify what changed
- Validate that queries retrieve the LATEST version
- Test edge cases where old content might appear
- Ensure version information is included in citations"
```

---

## 📊 Example Workflow

### Step 1: Upload Document
```
Upload: "Employee_Handbook_2024.pdf" (50 pages)
```

### Step 2: Request Initial Tests
```
"Generate 10 Retrieval Accuracy tests for Employee_Handbook_2024.pdf focusing on:
- Leave policies (Pages 14-18)
- Benefits overview (Pages 25-30)
- Remote work guidelines (Pages 40-45)

Requirements:
- Each test should reference specific page content
- Include exact citations in expected results
- Cover different query phrasings
- Test both precise and vague queries"
```

### Step 3: Review Generated Tests
```
Example Generated Test:
TC_#081:
  Test Scenario: "Verify retrieval of annual leave information"
  Test Data: "What are the annual leave entitlements for full-time employees?"
  Expected Result: "Full-time employees receive 20 days annual leave per year,
                    increasing to 25 days after 5 years of service.
                    Source: Employee_Handbook_2024.pdf (Page 15)"
```

### Step 4: Generate Variances
```
Click "Generate Variance" on test TC_#081

Request Context:
"Generate 5 variations that would retrieve the same annual leave information
from Page 15, using different question structures and vocabulary while maintaining
focus on FULL-TIME employee ANNUAL leave (not sick leave, not part-time)"

Generated Variances:
1. "How many vacation days do full-time staff get annually?"
2. "Explain the yearly leave allowance for FT employees"
3. "What is the annual PTO entitlement for full-time workers?"
4. "How much paid annual leave are full-time employees eligible for?"
5. "Describe the annual vacation day policy for full-time staff"
```

### Step 5: Validate Quality
```
For each variance, verify:
✓ Would retrieve the same document section (Page 15)
✓ Maintains focus on annual leave (not other types)
✓ Specifies full-time employees
✓ Uses different vocabulary but same intent
✓ All would return the same factual answer (20 days)
```

---

## 🎓 Training Examples

### Example 1: Technical Documentation
```
Document: API_Reference_Guide.pdf

Good Request:
"Generate 10 Integration tests using API_Reference_Guide.pdf (Pages 50-75) that:
1. Validate each endpoint description on pages 50-60
2. Test query variations for authentication methods (Pages 62-65)
3. Verify error code retrieval accuracy (Pages 70-75)
4. Include actual endpoint URLs in test data
5. Reference specific page numbers in expected results"

Why It's Good:
- Specific page ranges
- Clear validation targets
- Actionable test criteria
- Citation requirements
```

### Example 2: Policy Documents
```
Document: Data_Privacy_Policy.pdf

Good Variance Request:
"For the test query 'What is the data retention period for customer records?':

Generate 5 semantic variations that:
- All seek the RETENTION PERIOD (time duration)
- Focus on CUSTOMER data (not employee or other types)
- Would retrieve section 6.2 on Page 18
- Use different formality levels (formal to casual)
- Maintain legal/compliance context"

Expected Quality:
✓ All variations would find "3 years" from Page 18
✓ All maintain "customer" focus
✓ Different phrasings but same search intent
```

---

## 🛠️ Troubleshooting

### Issue: Generic Test Cases Generated
**Solution:** Provide more specific document context
```
Instead of: "Generate tests"
Use: "Generate tests that validate specific facts from Section 3, Pages 10-12"
```

### Issue: Irrelevant Variances
**Solution:** Define constraints clearly
```
Instead of: "Create variations"
Use: "Create variations that preserve [CORE_CONCEPT] and would retrieve [SAME_INFO]"
```

### Issue: Missing Citations
**Solution:** Explicitly request citations
```
Add: "Each expected result must include 'Source: [filename] (Page [number])'"
```

### Issue: Tests Too Broad
**Solution:** Focus on specific sections
```
Instead of: "Test the whole document"
Use: "Test only the access control section (Pages 15-20) with 5 specific scenarios"
```

---

## 📝 Summary

**Key Principles:**

1. **Be Specific** - Reference exact documents, sections, and pages
2. **Provide Context** - Explain what should be validated and why
3. **Request Citations** - Always ask for source attribution
4. **Define Boundaries** - Clarify what variances should and shouldn't change
5. **Validate Quality** - Ensure tests reference actual document content

**Remember:**
- Good input = Good output
- Document context = Better tests
- Clear constraints = Quality variances
- Specific validation = Actionable results

---

*This guide helps you leverage OpenAI to read documents properly and generate intelligent, context-aware test cases with high-quality semantic variations.*
