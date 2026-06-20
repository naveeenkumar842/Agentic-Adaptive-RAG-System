# test_agentic.py

"""
Complete test suite for Agentic RAG
"""

import os
import sys
from dotenv import load_dotenv

# ============================================
# IMPORTANT: Configure Django FIRST
# ============================================

# 1. Add the project root to Python path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

# 2. Set the Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rag_chatbot.settings')

# 3. Load environment variables
load_dotenv()

# 4. Initialize Django
import django
django.setup()

print("✅ Django configured successfully!")
print(f"   Project root: {BASE_DIR}")
print(f"   Settings module: {os.environ['DJANGO_SETTINGS_MODULE']}")

# ============================================
# Now import the agentic modules
# ============================================

def print_section(title):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def test_agentic_base():
    """Test base agentic RAG"""
    print_section("Test 1: Base Agentic RAG")
    
    try:
        from agentic_rag.agents.base_agent import AgenticRAGBase
        
        agent = AgenticRAGBase()
        response = agent.run("What is the leave policy?")
        print(f"✅ Response: {response[:200]}...")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_corrective_rag():
    """Test corrective RAG with web search"""
    print_section("Test 2: Corrective RAG")
    
    try:
        from agentic_rag.agents.corrective_agent import CorrectiveRAG
        
        crag = CorrectiveRAG()
        result = crag.run("What is the latest AI news?")
        print(f"✅ Source: {result['source']}")
        print(f"✅ Context: {result['context'][:150]}...")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_hybrid_retriever():
    """Test hybrid retriever"""
    print_section("Test 3: Hybrid Retriever")
    
    try:
        from agentic_rag.agents.hybrid_retriever import HybridRetriever
        from services.rag_engine import rag_engine
        
        # Get documents
        docs = rag_engine.collection.get()['documents']
        
        if not docs:
            print("⚠️ No documents found. Run ingestion first.")
            return False
        
        hybrid = HybridRetriever()
        hybrid.index_documents(docs)
        results = hybrid.search("policy", top_k=3)
        
        print(f"✅ Found {len(results)} results")
        if results:
            print(f"✅ First result: {results[0]['content'][:100]}...")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_compliance():
    """Test compliance filters"""
    print_section("Test 4: Compliance Filter")
    
    try:
        from agentic_rag.compliance.filters import ComplianceFilter
        
        compliance = ComplianceFilter()
        test_docs = [
            "Student ID: 12345, Grade: A+",
            "Student ID: 67890, Grade: B",
            "Sensitive data: 456-789-0123"
        ]
        
        safe_docs = compliance.owasp_filter(test_docs)
        print(f"✅ Original: {len(test_docs)} documents")
        print(f"✅ Filtered: {len(safe_docs)} documents")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_multimodal():
    """Test multimodal processing"""
    print_section("Test 5: Multimodal RAG")
    
    try:
        from agentic_rag.multimodal.vlm_processor import MultimodalRAG
        
        # Check if we have an image to test with
        from pathlib import Path
        
        test_image = Path("documents/invoice.jpg")
        if not test_image.exists():
            print("⚠️ No test image found. Create documents/invoice.jpg first.")
            return False
        
        multimodal = MultimodalRAG()
        result = multimodal.process_pdf_page(str(test_image))
        print(f"✅ OCR text length: {len(result['ocr_text'])} characters")
        print(f"✅ VLM description: {result['vlm_description'][:100]}...")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_django_connection():
    """Test Django database connection"""
    print_section("Test 0: Django Connection")
    
    try:
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            print("✅ Django database connection works!")
        return True
    except Exception as e:
        print(f"❌ Database connection error: {e}")
        return False

def run_all_tests():
    """Run all tests"""
    print("🧪 STARTING AGENTIC RAG TESTS")
    print("=" * 60)
    
    tests = [
        ("Django Connection", test_django_connection),
        ("Base Agentic RAG", test_agentic_base),
        ("Corrective RAG", test_corrective_rag),
        ("Hybrid Retriever", test_hybrid_retriever),
        ("Compliance Filter", test_compliance),
        ("Multimodal RAG", test_multimodal),
    ]
    
    results = []
    for name, test_func in tests:
        result = test_func()
        results.append((name, result))
    
    # Summary
    print_section("TEST SUMMARY")
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
    
    print(f"\n📊 Total: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED! Your agentic RAG system is ready.")
    else:
        print("\n⚠️ Some tests failed. Check the errors above.")

if __name__ == "__main__":
    run_all_tests()