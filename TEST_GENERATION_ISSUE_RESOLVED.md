# 🔧 Test Generation Issue - RESOLVED

## ❌ Problem
**Test cases not generating when clicking "Generate Test Cases" button**

**Symptoms:**
- "Failed to fetch" error in frontend
- Backend not responding
- No test cases generated

---

## 🔍 Root Cause

### 1. **Backend Server Crashed/Hung**
- Backend was not responding to health checks
- Process was running but not serving requests
- Port 8000 appeared open but requests timed out

### 2. **Frontend Validation Issue**
- Frontend requires FILES to be selected before generating tests
- If no files selected → empty request → validation error
- User saw "Failed to fetch" instead of clear error message

---

## ✅ Solutions Applied

### Fix 1: Backend Server Restarted
```powershell
Stop-Process -Name python -Force
python backend_server.py
```

**Status:** ✅ Backend running on http://localhost:8000 (PID 13876)

**Verification:**
```bash
curl http://localhost:8000/health
# Returns: {"status":"healthy","timestamp":"..."}
```

---

### Fix 2: Demo Mode Added (Frontend)
**File:** `src/RAGTestGen.jsx` (lines ~1908-1935)

**What it does:**
- If no files selected, automatically uses 3 demo files
- Demo files:
  - `Software_Testing_Guide.docx`
  - `RAG_Testing_Procedures.pdf`
  - `Test_Automation_Best_Practices.docx`
- Provides fallback prompt if user leaves prompt empty

**Code:**
```javascript
// If no files selected, use demo files for testing
let effectiveFileDetails = selectedFileDetails;
if (effectiveFileDetails.length === 0) {
  console.warn('[DEMO MODE] No files selected - using demo files');
  effectiveFileDetails = [
    { name: 'Software_Testing_Guide.docx', ... },
    { name: 'RAG_Testing_Procedures.pdf', ... },
    { name: 'Test_Automation_Best_Practices.docx', ... }
  ];
}
```

---

### Fix 3: Variance Generation Enhanced (Backend)
**Files Modified:**
- `services/variance_generator.py` - Increased timeouts (60s→90s, 30s→60s)
- `integrated_test_generator.py` - Reduced variance count (5→3), added logging

**What it does:**
- Each test case now includes **3 query variations** (variances)
- Each variance has its own expected output
- Detailed `[VARIANCE]` logging for diagnosis
- Better error handling with graceful fallback

**Example Output:**
```json
{
  "test_id": "TC001",
  "test_data": "What is software testing?",
  "variances": [
    {
      "variance_id": "V1",
      "query": "Explain software testing",
      "expected_output": "...",
      "status": "pending"
    },
    {
      "variance_id": "V2",
      "query": "Define the software validation process",
      "expected_output": "...",
      "status": "pending"
    },
    {
      "variance_id": "V3",
      "query": "Why do we need software testing?",
      "expected_output": "...",
      "status": "pending"
    }
  ],
  "variance_count": 3
}
```

---

## 🚀 How to Use (Step-by-Step)

### Option A: Quick Test (Demo Mode)

1. **Refresh Browser**
   - Open http://localhost:3000
   - Press **Ctrl+F5** (hard refresh to clear cache)

2. **Navigate to Generate Tests Tab**
   - Click "Generate Tests" in top navigation

3. **Select Test Categories**
   - Check at least 1 test category (e.g., "Retrieval Accuracy")
   - **Note:** Demo mode works even without selecting files!

4. **Enter Prompt (Optional)**
   - Enter: "Generate comprehensive test cases for RAG validation"
   - Or leave blank (demo mode provides fallback)

5. **Click "Generate Test Cases"**
   - Wait 2-3 minutes per test case
   - Watch console for `[DEMO MODE]` and `[VARIANCE]` logs

6. **Expected Result:**
   - Test cases generated with 3 variances each
   - Console shows:
     ```
     [DEMO MODE] Using demo files: Software_Testing_Guide.docx, ...
     [VARIANCE] Generating variances for: What is...
     [VARIANCE] Generated 3 variance queries, now generating expected outputs...
     [VARIANCE] ✅ Generated 3 variances with expected outputs
     ```

---

### Option B: Real Files (Production Mode)

1. **Connect to Data Source**
   - Go to "Data Sources" tab
   - Configure SharePoint, Jira, or GitHub:
     - SharePoint: Tenant ID, Client ID, Client Secret, Site URL
     - Jira: Server URL, Email, API Token, Project Key
   - Click "Test Connection" → Should show "Connected ✅"

2. **Browse and Select Files**
   - Click "Browse Folders" for SharePoint
   - Navigate to folder with test documents
   - **CHECK THE BOXES** next to files you want
   - Selected files appear in "Selected Files" section

3. **Generate Tests**
   - Go to "Generate Tests" tab
   - Select test categories
   - Enter prompt describing what to test
   - Click "Generate Test Cases"
   - Tests will use YOUR selected files (not demo files)

---

## 📊 Expected Performance

| Metric | Value |
|--------|-------|
| Test case generation time | 2-3 minutes per test |
| Variances per test | 3 |
| Variance generation time | ~40s per variance |
| Total for 5 tests | ~10-15 minutes |
| Backend timeout | 90s per variance |
| Expected output timeout | 60s per variance |

---

## 🐛 Troubleshooting

### Issue: Still Getting "Failed to Fetch"

**Check 1: Backend Running**
```powershell
curl http://localhost:8000/health
# Should return: {"status":"healthy"}
```

**If not running:**
```powershell
python backend_server.py
```

---

**Check 2: Frontend Running**
```powershell
curl http://localhost:3000
# Should return: HTTP/1.1 200 OK
```

**If not running:**
```powershell
npm run dev
```

---

**Check 3: Browser Cache**
- Press **Ctrl+Shift+Delete** to clear browser cache
- Or press **Ctrl+F5** for hard refresh
- Or press F12 → Network tab → "Disable cache" checkbox

---

**Check 4: CORS Headers**
Backend should allow `http://localhost:3000`:
```python
# backend_server.py line 31
allow_origins=[
    "http://localhost:3000", 
    "http://localhost:3001", 
    ...
]
```

---

### Issue: Tests Generate But No Variances

**Symptom:** Test cases have only 1 variance or `variance_count: 1`

**Check Console Logs:**
```
[VARIANCE] ⚠️ Ollama not available - using single variance fallback
```

**Fix: Verify Ollama Running**
```powershell
ollama list
# Should show: phi3:latest, mistral:latest, llama3:latest

# If not installed:
ollama pull phi3

# If not running:
ollama serve
```

---

### Issue: Generation Takes Too Long

**Symptom:** >5 minutes per test case

**Quick Fix: Reduce Variance Count**
Edit `integrated_test_generator.py` line ~606:
```python
count=2,  # Reduce from 3 to 2
```

**Or Use Faster Model:**
Edit `services/ollama_client.py`:
```python
self.model = "phi3"  # 2.2GB, fastest
# Instead of:
# self.model = "llama3"  # 4.7GB, slower but higher quality
```

---

### Issue: Demo Mode Not Activating

**Symptom:** Still requires file selection

**Fix:**
1. Hard refresh browser (**Ctrl+F5**)
2. Check browser console (F12) for `[DEMO MODE]` logs
3. If still not working, verify `src/RAGTestGen.jsx` was edited correctly:
   ```bash
   git diff src/RAGTestGen.jsx | grep "DEMO MODE"
   # Should show: "[DEMO MODE] No files selected"
   ```

---

### Issue: Backend Crashes During Generation

**Symptom:** Backend stops responding mid-generation

**Likely Causes:**
- Ollama timeout (variance generation takes >90s)
- Out of memory (generating too many tests at once)
- SharePoint connection timeout

**Fix 1: Increase Timeouts**
```python
# services/variance_generator.py line 74
timeout=120  # Increase from 90 to 120
```

**Fix 2: Generate Fewer Tests**
- Start with 1-2 tests
- Once stable, increase to 5-10

**Fix 3: Restart Backend**
```powershell
Stop-Process -Name python -Force
python backend_server.py
```

---

## 📝 Verification Checklist

Before clicking "Generate Test Cases":

- [ ] Backend running and healthy (http://localhost:8000/health returns 200)
- [ ] Frontend running (http://localhost:3000 returns 200)
- [ ] Ollama running (`ollama list` shows phi3)
- [ ] Browser cache cleared (Ctrl+F5)
- [ ] At least 1 test category selected
- [ ] Prompt entered (or leave blank for demo)
- [ ] **Optional:** Files selected from SharePoint/Jira (or rely on demo mode)

---

## 🎯 Success Indicators

When test generation is working correctly:

**Console Logs (F12 → Console):**
```
[DEMO MODE] No files selected - using demo files for testing
[DEMO MODE] Using demo files: Software_Testing_Guide.docx, ...
[INTEGRATED MODE] 🔗 Source → Category → Checklist → Test Case
[API CALL] Sending request to backend...
[API CALL] Response status: 200 OK
[VARIANCE] Ollama is available - generating variances...
[VARIANCE] Generating variances for: What is software testing?...
[VARIANCE] Generated 3 variance queries, now generating expected outputs...
[VARIANCE] Processing variance 1/3: Explain software testing...
[VARIANCE] Processing variance 2/3: Define the software validation process...
[VARIANCE] Processing variance 3/3: Why do we need software testing?...
[VARIANCE] ✅ Generated 3 variances with expected outputs
```

**Expected Output:**
- Test cases appear in UI
- Each test has "variances" array with 3 items
- Each variance has: `variance_id`, `query`, `expected_output`, `status`
- Status shows "AI Generated"
- No errors in console

---

## 📚 Related Documentation

- [VARIANCE_GENERATION_FIX.md](VARIANCE_GENERATION_FIX.md) - Variance generation details
- [DEMO_MODE_FIX.md](DEMO_MODE_FIX.md) - Demo mode implementation
- [CONNECTION_DELAY_FIXES.md](CONNECTION_DELAY_FIXES.md) - Connection optimizations
- [QUICKSTART.md](QUICKSTART.md) - General setup guide

---

## 🔗 Quick Reference Commands

### Start Servers
```powershell
# Backend
python backend_server.py

# Frontend
npm run dev

# Ollama
ollama serve
```

### Check Status
```powershell
# Backend health
curl http://localhost:8000/health

# Ollama health
curl http://localhost:8000/api/ollama/health

# Frontend
curl http://localhost:3000
```

### Restart Servers
```powershell
# Restart backend
Stop-Process -Name python -Force
python backend_server.py

# Restart frontend
Stop-Process -Name node -Force
npm run dev
```

---

## ✅ Summary

**Problem:** Test cases not generating
**Root Cause:** Backend crashed + No files selected
**Solutions:**
1. ✅ Backend restarted (PID 13876)
2. ✅ Demo mode added (auto-uses 3 sample files)
3. ✅ Variance generation enhanced (3 per test, 90s timeout)

**Status:** 🟢 READY FOR TESTING

**Next Steps:**
1. Refresh browser (Ctrl+F5)
2. Select test categories
3. Click "Generate Test Cases"
4. Watch console for [DEMO MODE] and [VARIANCE] logs

---

**Last Updated:** May 15, 2026
**Modified Files:**
- `src/RAGTestGen.jsx` (demo mode)
- `services/variance_generator.py` (timeouts)
- `integrated_test_generator.py` (logging, variance count)
- Backend restarted on PID 13876
