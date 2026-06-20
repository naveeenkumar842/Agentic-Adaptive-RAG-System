# scripts/ingest.py (COMPLETE FIXED VERSION)

from pathlib import Path
from django.conf import settings
from services.rag_engine import rag_engine
import logging

logger = logging.getLogger(__name__)

def read_text_file(file_path):
    """Read a text file with fallback encodings (Windows-friendly)"""
    
    # Try common encodings one by one
    encodings = ['utf-8', 'utf-16', 'cp1252', 'latin-1', 'cp437']
    
    for encoding in encodings:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
        except Exception as e:
            logger.error(f"Error reading {file_path.name} with {encoding}: {e}")
            continue
    
    # Ultimate fallback: read and ignore errors
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except:
        return ""

def chunk_text(text, chunk_size=500, overlap=50):
    """Split text into overlapping chunks"""
    if not text or not text.strip():
        return []
    
    words = text.split()
    chunks = []
    
    for i in range(0, len(words), chunk_size - overlap):
        chunk = ' '.join(words[i:i + chunk_size])
        if chunk:
            chunks.append(chunk)
    
    return chunks

def ingest_documents():
    """Main function to load all documents"""
    
    docs_dir = Path(settings.BASE_DIR) / 'documents'
    
    if not docs_dir.exists():
        logger.warning(f"Documents directory not found: {docs_dir}")
        print("❌ Create a 'documents' folder and add some .txt files")
        return
    
    all_chunks = []
    all_metadatas = []
    
    print(f"📁 Scanning documents in: {docs_dir}")
    
    for file_path in docs_dir.iterdir():
        if file_path.is_file():
            print(f"📄 Processing: {file_path.name}")
            
            # Handle different file types
            if file_path.suffix.lower() == '.txt':
                content = read_text_file(file_path)
            elif file_path.suffix.lower() == '.pdf':
                print(f"   ⚠️ PDF support coming soon. Skipping {file_path.name}")
                continue
            else:
                print(f"   ⚠️ Skipping unsupported file: {file_path.name}")
                continue
            
            if not content or not content.strip():
                print(f"   ⚠️ Empty or unreadable file: {file_path.name}")
                continue
            
            print(f"   📝 Read {len(content)} characters")
            
            # Split into chunks
            chunks = chunk_text(content)
            print(f"   ✂️ Split into {len(chunks)} chunks")
            
            for chunk in chunks:
                all_chunks.append(chunk)
                all_metadatas.append({
                    'source': file_path.name,
                    'type': 'document'
                })
    
    # Add to ChromaDB
    if all_chunks:
        rag_engine.add_documents(all_chunks, metadatas=all_metadatas)
        print(f"✅ SUCCESS: Ingested {len(all_chunks)} chunks from {docs_dir}")
        logger.info(f"✅ Ingested {len(all_chunks)} chunks")
    else:
        print("❌ No documents were ingested. Check your files.")

if __name__ == "__main__":
    import django
    django.setup()
    ingest_documents()