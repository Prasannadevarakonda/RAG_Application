# 📖 Quick Summary: How Users Should Ask for Better Test Generation

## 🎯 The Key Principle
**Ask questions that reference SPECIFIC document content, not generic testing concepts.**

---

## ✅ DO's and ❌ DON'Ts

### Generating Tests

#### ❌ DON'T: Generic Requests
```
"Generate retrieval tests"
"Create some security tests"
"Make 10 test cases"
```

#### ✅ DO: Document-Specific Requests
```
"Based on Employee_Handbook.pdf pages 10-15, generate retrieval tests 
that validate the leave policy information in section 3.1"

"Using Security_Policy.pdf page 5-8, create tests that verify 
the access control requirements for confidential data"

"From API_Documentation.pdf, generate 10 tests for the authentication 
endpoints listed on pages 20-25, including error scenarios"
```

### Generating Variances

#### ❌ DON'T: Generic Variance Requests
```
Just clicking "Generate Variance" without context
Accepting variances that change the topic
```

#### ✅ DO: Context-Aware Variance Requests
```
Original Test: "What is the annual leave policy?"

Good Variance Request Context:
"Generate variances that all seek the leave entitlement information 
from Page 14 - specifically the 20 days per year for full-time employees. 
Keep the focus on ANNUAL leave, not sick leave or other types."

Quality Variances Result:
✓ "How many vacation days do full-time employees receive annually?"
✓ "What is the yearly leave allowance for FT staff?"
✓ "Explain the annual PTO policy for full-time workers"
✓ "How much paid leave are full-time employees entitled to?"
✓ "Describe the annual vacation day entitlement"

All ask about the SAME information (20 days annual leave)
```

---

## 🗣️ Phrase Templates

### Template 1: Page-Specific Request
```
"Generate [NUMBER] [CATEGORY] tests using [DOCUMENT_NAME] 
pages [PAGE_RANGE] that validate [SPECIFIC_CONTENT]"

Example:
"Generate 5 Retrieval Accuracy tests using Compliance_Guide.pdf 
pages 15-20 that validate GDPR requirements for data processing"
```

### Template 2: Section-Specific Request
```
"Based on [SECTION_NAME] in [DOCUMENT], create tests that verify:
1. [SPECIFIC_REQUIREMENT_1]
2. [SPECIFIC_REQUIREMENT_2]
3. [SPECIFIC_REQUIREMENT_3]"

Example:
"Based on 'Authentication Methods' section in Security_Manual.pdf, 
create tests that verify:
1. OAuth 2.0 flow is correctly described
2. API key requirements are complete
3. Token expiration rules are accurate"
```

### Template 3: Fact-Based Request
```
"Create tests that validate these facts from [DOCUMENT] [PAGES]:
- [FACT_1]
- [FACT_2]
- [FACT_3]"

Example:
"Create tests that validate these facts from HR_Policy.pdf pages 10-12:
- Annual leave is 20 days per year
- Remote work allowed 2 days/week
- Healthcare enrollment in Q1 only"
```

---

## 🎨 Real User Scenarios

### Scenario 1: HR Policy Testing

**User uploads:** `Employee_Handbook_2024.pdf` (50 pages)

**Poor Request:**
```
"Create tests for this document"
```
**Result:** Generic, unhelpful tests

**Good Request:**
```
"Using Employee_Handbook_2024.pdf, generate:
- 5 Retrieval Accuracy tests for leave policies (pages 14-18)
- 3 Response Quality tests for benefits information (pages 25-30)
- 2 Security tests for confidential employee data handling (page 40)

Each test should reference specific page content and include citations."
```
**Result:** Specific, actionable tests with clear validation criteria

---

### Scenario 2: API Documentation Testing

**User uploads:** `REST_API_Guide.pdf` (75 pages)

**Poor Request:**
```
"Make integration tests"
```
**Result:** Generic API tests, not specific to the document

**Good Request:**
```
"From REST_API_Guide.pdf:
1. Generate tests for each endpoint in the 'User Management' 
   section (pages 20-30)
2. Focus on authentication requirements (page 25)
3. Validate error codes 401, 403, 404 documented on page 28
4. Test rate limiting rules from section 4.5 (page 32)

Include actual endpoint URLs and expected responses from the document."
```
**Result:** Document-grounded API tests with real examples

---

### Scenario 3: Compliance Document Testing

**User uploads:** `GDPR_Compliance_Standards.pdf` (100 pages)

**Poor Request:**
```
"Generate compliance tests"
```
**Result:** Generic compliance concepts, not specific requirements

**Good Request:**
```
"Using GDPR_Compliance_Standards.pdf:

Section 1: Data Subject Rights (Pages 10-20)
- Test retrieval of right to erasure procedures
- Validate data portability requirements
- Verify consent management processes

Section 2: Data Protection (Pages 30-45)
- Test encryption requirements for PII
- Validate retention period policies
- Check breach notification procedures

Each test should cite specific article numbers and page references."
```
**Result:** Specific GDPR tests with article citations

---

## 🔄 Variance Generation Best Practices

### Understanding Good vs Bad Variances

**Original Query:** "What is the data retention period?"

#### ❌ BAD Variances (Topic Drift)
```
1. "What is data encryption?" ❌ (Different topic)
2. "How do I delete data?" ❌ (Different action)
3. "What are backup procedures?" ❌ (Related but different)
4. "Explain data governance" ❌ (Too broad)
5. "What is GDPR?" ❌ (Different focus)
```
**Problem:** These seek different information, won't retrieve the retention period

#### ✅ GOOD Variances (Same Topic, Different Phrasing)
```
1. "How long should we keep customer data?" ✓
2. "What's the required retention duration for records?" ✓
3. "Explain the data storage time limits" ✓
4. "How many years must we retain user information?" ✓
5. "What are the data retention requirements?" ✓
```
**Success:** All would retrieve the same retention period information

---

## 💡 Tips for Success

### 1. Be Specific with Pages
```
✅ "Generate tests for pages 10-15"
❌ "Generate tests for the whole document"
```

### 2. Reference Actual Content
```
✅ "Validate the 20-day leave policy mentioned on page 14"
❌ "Validate leave policies"
```

### 3. Define Expected Outcomes
```
✅ "Test should verify the answer includes '20 days' and 
    cites Employee_Handbook.pdf (Page 14)"
❌ "Test should check leave information"
```

### 4. Constrain Variances
```
✅ "Generate variances that all seek the ANNUAL leave entitlement, 
    not sick leave or other types"
❌ "Generate variations"
```

### 5. Use Document Structure
```
✅ "Based on Section 3.2 'Remote Work Guidelines' on pages 40-45..."
❌ "Based on the document..."
```

---

## 🎯 Quality Checklist

When requesting tests, ensure you specify:

- [ ] Which document(s) to use
- [ ] Specific pages or sections
- [ ] What content to validate
- [ ] Expected citations format
- [ ] Number and type of tests needed

When reviewing variances, verify they:

- [ ] Seek the SAME information
- [ ] Use different vocabulary
- [ ] Maintain the same intent
- [ ] Would retrieve the same document section
- [ ] Don't drift to related but different topics

---

## 📞 Getting Help

If tests are too generic:
- **Add more document context** to your request
- **Specify pages and sections** explicitly
- **Reference actual content** from the document

If variances drift off-topic:
- **Define what should stay constant** (e.g., "keep focus on ANNUAL leave")
- **Specify the expected answer** (e.g., "should all retrieve the 20-day policy")
- **Provide document context** showing what info to seek

---

## 🚀 Quick Start

1. **Upload your document** through the Data Sources tab
2. **Click "🤖 Analyze with AI"** to understand document structure
3. **Review the analysis** - see main topics and testable sections
4. **Generate tests** using specific section references:
   ```
   "Based on [analysis results], generate tests for [specific section]"
   ```
5. **For each test, click "Generate Variance"** to create semantic variations
6. **Click "💡 Improve"** on any vague test data to get AI suggestions

---

## 📚 Reference Documents

For detailed guidance, see:
- `DOCUMENT_AWARE_TESTING_GUIDE.md` - Complete user guide
- `OPENAI_INTEGRATION_ENHANCEMENT.md` - Technical implementation
- `enhanced_document_analyzer.py` - Core AI analysis code

---

**Remember:** The better you describe what you want from the document, the better tests you'll get! 🎯
