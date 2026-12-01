# 📄 Source Citation & Grounding Implementation

## 🎯 Overview

Your RAG framework now includes **enterprise-grade source citation and grounding** - one of the most critical features for production RAG systems.

### What is Citation/Grounding?

**Citation** (also called **Grounding** or **Source Attribution**) means that when the AI generates test cases or answers questions, it explicitly shows:

- ✅ **Which document** the information came from
- ✅ **Which page** in the document
- ✅ **Which section** (if available)
- ✅ **Exact source path** for traceability

---

## 🚀 Why This Matters

| Use Case | Benefit |
|----------|---------|
| **Trust** | Users can verify AI outputs against source documents |
| **Auditability** | Trace every answer back to its source |
| **RAG Validation** | Verify retrieval accuracy (did it pull from correct document?) |
| **Hallucination Testing** | Check if AI fabricated info vs. citing real sources |
| **Compliance** | Evidence trail for regulated industries |
| **Explainability** | Understand why AI generated specific test cases |

---

## 📊 Implementation Architecture

### Before (No Citations)
```text
User uploads Employee_Handbook.pdf
    ↓
AI generates test: "What is the leave policy?"
    ↓
Expected: "20 days annual leave"
    ⚠️ NO SOURCE INFO - Cannot verify correctness
```

### After (With Citations)
```text
User uploads Employee_Handbook.pdf
    ↓
Extract with page tracking → [Page 1, Page 2, Page 3...]
    ↓
Chunk with metadata → [{text: "...", page: 12}, {text: "...", page: 13}]
    ↓
Store in ChromaDB with citations
    ↓
Retrieve relevant chunks → Returns text + metadata
    ↓
AI generates test: "What is the leave policy?"
    ↓
Expected: "20 days annual leave. Source: Employee_Handbook.pdf (Page 12)"
    ✅ FULLY TRACEABLE - Can verify against source
```

---

## 🔧 Implementation Details

### 1️⃣ Document Extraction with Page Tracking

**File:** [backend_server.py](backend_server.py) (lines 1973-2045)

#### PDF Extraction (PyPDF2)
```python
# Extract each page separately with page numbers
pages_data = []
for page_num, page in enumerate(reader.pages, start=1):
    page_text = page.extract_text()
    if page_text:
        pages_data.append({
            'page_number': page_num,
            'content': page_text
        })

file_info['pages'] = pages_data  # Store structured page data
```

**Output Example:**
```json
{
  "pages": [
    {"page_number": 1, "content": "Company Overview..."},
    {"page_number": 2, "content": "Mission Statement..."},
    {"page_number": 12, "content": "Leave Policy: Employees receive 20 days..."}
  ]
}
```

#### DOCX Extraction (with section tracking)
```python
# Approximate page breaks (~3000 chars per page)
sections_data = []
current_section = []
char_count = 0
page_num = 1

for para in doc.paragraphs:
    text = para.text
    current_section.append(text)
    char_count += len(text)
    
    # Page break approximation
    if char_count >= 3000:
        sections_data.append({
            'page_number': page_num,
            'content': '\n'.join(current_section)
        })
        page_num += 1
        current_section = []
        char_count = 0
```

---

### 2️⃣ Citation-Aware Chunking & Storage

**File:** [backend_server.py](backend_server.py) (lines 2048-2091)

#### Process Each Page with Metadata
```python
# Index with page-level granularity
for page_data in pages_data:
    page_num = page_data['page_number']
    page_content = page_data['content']
    
    # Chunk each page separately
    page_chunks = vector_store.chunk_document(
        text=page_content,
        metadata={
            'filename': file_name,
            'source_type': source.get('type', 'Unknown'),
            'file_path': file_info.get('path', ''),
            'page_number': page_num  # 📄 CITATION KEY
        }
    )
    all_chunks.extend(page_chunks)
```

**ChromaDB Storage:**
```text
Chunk 1: "Company policies include..." 
  → metadata: {filename: "Handbook.pdf", page_number: 1}

Chunk 2: "Leave policy details..." 
  → metadata: {filename: "Handbook.pdf", page_number: 12}

Chunk 3: "Benefits overview..." 
  → metadata: {filename: "Handbook.pdf", page_number: 15}
```

---

### 3️⃣ Citation-Aware Retrieval

**File:** [services/vector_store.py](services/vector_store.py) (lines 160-230)

#### Retrieve Context with Citations
```python
def get_context_with_citations(self, query: str, k: int = 5) -> Dict[str, Any]:
    """
    Get context with detailed citation metadata for grounding
    
    Returns:
        {
            'context': "Formatted context string with source markers",
            'citations': [
                {
                    'source_id': 1,
                    'filename': 'Employee_Handbook.pdf',
                    'page_number': 12,
                    'source_type': 'SharePoint',
                    'file_path': '/Documents/HR/Handbook.pdf',
                    'similarity_score': 0.89
                }
            ]
        }
    """
```

**Context Format:**
```text
[Source 1: Employee_Handbook.pdf - Page 12]
Employees are entitled to 20 days of annual leave per year. Leave can be 
carried forward to the next year with manager approval.

[Source 2: Employee_Handbook.pdf - Page 13]
Sick leave is separate from annual leave. Employees receive 10 days of 
sick leave annually.
```

---

### 4️⃣ Citation-Aware Prompts

**File:** [integrated_test_generator.py](integrated_test_generator.py) (lines 350-395)

#### Prompt Includes Citation Instructions
```python
citation_instruction = """
**📄 CITATION REQUIREMENTS**:
- Each expected_result MUST include source attribution
- Format: "[Content summary]. Source: [filename] (Page [page_number])"
- Example: "Employee annual leave is 20 days per year. Source: Employee_Handbook.pdf (Page 12)"
- Use the [Source X] markers from the context above to identify which document each fact comes from
"""
```

**AI Prompt Structure:**
```text
Generate test cases for Retrieval Accuracy Testing

**Source Documents (with Citations)**:
[Source 1: Employee_Handbook.pdf - Page 12]
Leave policy content...

[Source 2: Employee_Handbook.pdf - Page 15]
Benefits content...

**📄 CITATION REQUIREMENTS**:
- Include source attribution in expected_result
- Format: "Content. Source: filename (Page X)"

**Output Format:**
{
  "expected_result": "RAG retrieves leave policy. Source: Employee_Handbook.pdf (Page 12)"
}
```

---

### 5️⃣ Citation Data in Response

**File:** [backend_server.py](backend_server.py) (lines 2200-2210)

#### Test Case Response Format
```json
{
  "test_id": "TC-cat01-001",
  "test_data": "What is the employee leave policy?",
  "expected_result": "Employee annual leave is 20 days per year. Source: Employee_Handbook.pdf (Page 12)",
  "citations": [
    {
      "source_id": 1,
      "filename": "Employee_Handbook.pdf",
      "page_number": 12,
      "source_type": "SharePoint",
      "file_path": "/Documents/HR/Handbook.pdf",
      "similarity_score": 0.89
    }
  ],
  "has_citations": true,
  "citation_summary": "Employee_Handbook.pdf (Page 12) | HR_Policies.pdf (Page 5)"
}
```

---

## 🎯 Usage Examples

### Example 1: Upload & Index with Citations

**User Action:**
```text
Upload: Employee_Handbook.pdf (50 pages)
```

**Backend Logs:**
```text
[RAG Citations] Starting citation-aware document indexing pipeline...
[VectorStore] Chunking document: 245,380 characters
[VectorStore] Created 307 chunks
[RAG Citations] Indexed Employee_Handbook.pdf: 307 chunks across 50 pages
[RAG Citations] Document indexing complete with source attribution
```

---

### Example 2: Generate Tests with Citations

**User Action:**
```text
Category: Retrieval Accuracy Testing
Prompt: "Generate tests for leave policy validation"
```

**AI Generation:**
```json
{
  "test_cases": [
    {
      "test_id": "TC-cat01-001",
      "test_data": "What is the annual leave entitlement for employees?",
      "expected_result": "Employees receive 20 days of annual leave per year, which can be carried forward with manager approval. Source: Employee_Handbook.pdf (Page 12)",
      "citations": [
        {
          "filename": "Employee_Handbook.pdf",
          "page_number": 12,
          "similarity_score": 0.92
        }
      ],
      "citation_summary": "Employee_Handbook.pdf (Page 12)"
    }
  ]
}
```

---

### Example 3: Validation with Citations

**Test Execution:**
```text
Query: "What is the leave policy?"
Expected: "20 days annual leave. Source: Employee_Handbook.pdf (Page 12)"
Actual: "20 days annual leave. Source: Employee_Handbook.pdf (Page 12)"

✅ Content Match: PASS
✅ Source Match: PASS
✅ Page Match: PASS
✅ Grounded Response: PASS
```

**vs. Hallucination Detection:**
```text
Query: "What is the bonus policy?"
Expected: "Annual bonus 10%. Source: HR_Policies.pdf (Page 8)"
Actual: "Annual bonus 15%. Source: Not found"

⚠️ Content Mismatch: FAIL
⚠️ Source Missing: FAIL
⚠️ Potential Hallucination: TRUE
```

---

## 🔍 Citation Fields Reference

### In ChromaDB Metadata
```python
{
    'filename': str,          # Document name
    'page_number': int,       # Page number (1-indexed)
    'source_type': str,       # SharePoint, GitHub, Local
    'file_path': str,         # Full path to file
    'document_id': str,       # Unique document ID
    'chunk_index': int        # Chunk position in document
}
```

### In Test Case Response
```python
{
    'citations': [            # List of source citations
        {
            'source_id': int,
            'filename': str,
            'page_number': int|str,
            'source_type': str,
            'file_path': str,
            'similarity_score': float
        }
    ],
    'has_citations': bool,    # True if citations available
    'citation_summary': str   # Human-readable summary
}
```

---

## 📊 Benefits Matrix

| Feature | Without Citations | With Citations |
|---------|------------------|----------------|
| **Trust** | Low - "Black box" | High - "Show your sources" |
| **Verification** | Manual document search | Click to exact page |
| **Hallucination Detection** | Hard to detect | Easy - check source |
| **Auditability** | No trace | Full trace |
| **Compliance** | Risky | Evidence-backed |
| **Debugging** | Guess which doc | Know exact source |
| **Quality Metrics** | Answer correctness only | Answer + source correctness |

---

## 🎯 Validation Capabilities

### What You Can Now Validate

1. **Retrieval Accuracy**
   - Did RAG retrieve from correct document?
   - Did it find the right page?
   - Was the similarity score reasonable?

2. **Grounding Quality**
   - Is the answer grounded in source docs?
   - Or did the AI hallucinate?
   - Can we verify the claim?

3. **Source Traceability**
   - Which document influenced the test?
   - What page contains the information?
   - Can user navigate to verify?

4. **Citation Correctness**
   - Does cited page actually contain the info?
   - Is the page number accurate?
   - Is the document name correct?

---

## 🚀 Future Enhancements (Optional)

### 1. UI Citation Display
Add citation badges to test cases:
```
Test Data: What is the leave policy?
Expected: 20 days annual leave

📄 Sources:
  • Employee_Handbook.pdf (Page 12) [View]
  • HR_Policies.pdf (Page 5) [View]
```

### 2. Click-to-Source
Make citations clickable:
```javascript
<span class="citation" 
      data-file="Employee_Handbook.pdf" 
      data-page="12"
      onClick={openDocument}>
  📄 Page 12
</span>
```

### 3. Citation Confidence Scores
```json
{
  "citations": [
    {
      "filename": "Handbook.pdf",
      "page": 12,
      "confidence": 0.92,  // Similarity score
      "reliability": "high"  // Based on threshold
    }
  ]
}
```

### 4. Multi-Source Synthesis
```text
Expected: "Leave policy combines annual leave (20 days) and sick leave (10 days)"

Sources:
  • Employee_Handbook.pdf (Page 12) - Annual leave details
  • HR_Policies.pdf (Page 8) - Sick leave policy
```

### 5. Citation Validation Metrics
```python
{
  "citation_accuracy": 0.95,     // % of citations pointing to correct page
  "grounding_score": 0.88,       // % of content found in cited sources
  "hallucination_rate": 0.02,    // % of content not in any source
  "source_diversity": 3.2        // Avg number of sources per test
}
```

---

## 🎓 Technical Insights

### Why Page-Level Chunking?

**Option 1: Document-Level (Bad)**
```text
Chunk: "Entire document"
Metadata: {filename: "Handbook.pdf"}
Problem: No granularity - "Somewhere in the document"
```

**Option 2: Arbitrary Chunking (Medium)**
```text
Chunk: "First 800 characters"
Metadata: {filename: "Handbook.pdf", chunk_index: 1}
Problem: "In chunk 1" - not useful for humans
```

**Option 3: Page-Level Chunking (Best)** ✅
```text
Chunk: "Content from page 12"
Metadata: {filename: "Handbook.pdf", page_number: 12}
Benefit: "Page 12" - user can verify immediately
```

### Why Store Metadata in Vector DB?

**ChromaDB stores embeddings + metadata together:**
```text
Vector: [0.23, 0.45, 0.12, ...] (384-dim embedding)
    ↓
Metadata: {filename: "Handbook.pdf", page: 12}
```

**On retrieval:**
```text
Query: "leave policy"
    ↓
Similarity search returns:
    Vector: [0.23, 0.45, 0.12, ...] + Metadata
    ↓
Context: "Leave text..." + Citation: "Handbook.pdf (Page 12)"
```

---

## ✅ Implementation Checklist

- [x] **Document Extraction**
  - [x] PDF page tracking (PyPDF2)
  - [x] DOCX section tracking (python-docx)
  - [x] Structured page data storage

- [x] **Vector Store**
  - [x] Metadata-aware chunking
  - [x] Page number preservation
  - [x] Citation retrieval method

- [x] **Retrieval Engine**
  - [x] Context with citations
  - [x] Citation summary generation
  - [x] Similarity scores included

- [x] **Prompt Engineering**
  - [x] Citation instructions in prompts
  - [x] Source markers in context
  - [x] Citation format examples

- [x] **Response Format**
  - [x] Citations field in test cases
  - [x] has_citations flag
  - [x] citation_summary field

- [x] **Backend Integration**
  - [x] Page-aware indexing
  - [x] Citation propagation
  - [x] Response enrichment

---

## 📝 Files Modified

| File | Changes | Lines |
|------|---------|-------|
| [backend_server.py](backend_server.py) | Page-aware extraction, citation-aware indexing | 1973-2091, 2200-2210 |
| [services/vector_store.py](services/vector_store.py) | Citation retrieval methods | 160-230 |
| [integrated_test_generator.py](integrated_test_generator.py) | Citation-aware context building, prompt updates | 180-230, 350-395, 502-540 |

---

## 🎉 Summary

Your RAG framework now includes **enterprise-grade source citation and grounding**:

✅ **Page-level tracking** during document extraction  
✅ **Metadata storage** in ChromaDB with page numbers  
✅ **Citation-aware retrieval** that returns source attribution  
✅ **Citation instructions** in AI prompts  
✅ **Citation data** in test case responses  
✅ **Traceability** from test case → source document → exact page  

**This makes your framework production-ready for:**
- Enterprise AI applications
- Regulated industries (finance, healthcare, legal)
- Auditability and compliance requirements
- Hallucination detection and validation
- Quality assurance and testing

**Backend Status:** ✅ Running on http://localhost:8000 (PID: 11140)  
**Citation Pipeline:** ✅ Active and operational  
**Grounding Support:** ✅ Fully implemented  

Upload a document and generate tests - you'll see citation data in the response! 📄🚀
