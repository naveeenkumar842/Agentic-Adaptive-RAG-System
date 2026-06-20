# scripts/ingest.py

from pathlib import Path
from django.conf import settings
from services.rag_engine import rag_engine
import logging

logger = logging.getLogger(__name__)

def read_text_file(file_path):
    """Read a plain text file"""
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()

def chunk_text(text, chunk_size=500, overlap=50):
    """Split text into overlapping chunks"""
    words = text.split()
    chunks = []
    
    # Slide a window over the words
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
        print("Create a 'documents' folder and add some .txt files")
        return
    
    all_chunks = []
    all_metadatas = []
    
    # Loop through all files in the documents folder
    for file_path in docs_dir.iterdir():
        if file_path.is_file():
            logger.info(f"Processing: {file_path.name}")
            
            # Only process .txt files for now
            if file_path.suffix.lower() == '.txt':
                content = read_text_file(file_path)
            else:
                logger.warning(f"Skipping unsupported file: {file_path.name}")
                continue
            
            if not content.strip():
                continue
            
            # Split into chunks
            chunks = chunk_text(content)
            
            for chunk in chunks:
                all_chunks.append(chunk)
                all_metadatas.append({
                    'source': file_path.name,
                    'type': 'document'
                })
    
    # Add to ChromaDB
    if all_chunks:
        rag_engine.add_documents(all_chunks, metadatas=all_metadatas)
        logger.info(f"✅ Ingested {len(all_chunks)} chunks")
        print(f"✅ Ingested {len(all_chunks)} chunks")
    else:
        print("No documents found to ingest")

# For running directly
if __name__ == "__main__":
    import django
    django.setup()
    ingest_documents()