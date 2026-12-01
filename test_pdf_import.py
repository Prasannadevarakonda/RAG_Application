"""Test if PyPDF2 can be imported in the backend"""
try:
    import PyPDF2
    print("✅ SUCCESS: PyPDF2 imported successfully")
    print(f"Version: {PyPDF2.__version__}")
    
    import pdfplumber  
    print("✅ SUCCESS: pdfplumber imported successfully")
    
    print("\n🎉 PDF extraction libraries are working!")
except ImportError as e:
    print(f"❌ ERROR: {e}")
