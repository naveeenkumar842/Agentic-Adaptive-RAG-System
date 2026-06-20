# scripts/ingest.py (Enhanced - Handles PDF, Word, Images, Excel)

import os
import io
from pathlib import Path
from django.conf import settings
from services.rag_engine import rag_engine
import logging

logger = logging.getLogger(__name__)

# PDF imports
import PyPDF2
import pdfplumber

# Word imports
from docx import Document

# Image imports
from PIL import Image
import pytesseract

# Excel imports
import openpyxl
import pandas as pd

def read_text_file(file_path):
    """Read plain text files with fallback encodings"""
    encodings = ['utf-8', 'utf-16', 'cp1252', 'latin-1', 'cp437']
    
    for encoding in encodings:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        return f.read()

def read_pdf(file_path):
    """Extract text from PDF files"""
    text = ""
    
    try:
        # Method 1: Using pdfplumber (better for tables)
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() + "\n"
                
                # Extract tables if they exist
                tables = page.extract_tables()
                for table in tables:
                    for row in table:
                        text += " | ".join(str(cell) for cell in row if cell) + "\n"
        
        # If pdfplumber fails, try PyPDF2
        if not text.strip():
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                    
    except Exception as e:
        logger.error(f"PDF read error: {e}")
    
    return text

def read_word(file_path):
    """Extract text from Word documents"""
    try:
        doc = Document(file_path)
        text = ""
        
        # Extract paragraphs
        for para in doc.paragraphs:
            text += para.text + "\n"
        
        # Extract tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    text += cell.text + " | "
                text += "\n"
        
        return text
    except Exception as e:
        logger.error(f"Word read error: {e}")
        return ""

def read_image(file_path):
    """Extract text from images using OCR (Tesseract)"""
    try:
        # Open image
        image = Image.open(file_path)
        
        # Preprocess for better OCR
        # Convert to grayscale
        image = image.convert('L')
        
        # Apply OCR
        text = pytesseract.image_to_string(image)
        return text
    except Exception as e:
        logger.error(f"Image OCR error: {e}")
        return ""

def read_excel(file_path):
    """Extract data from Excel files"""
    try:
        # Read all sheets using pandas
        excel_file = pd.ExcelFile(file_path)
        text = ""
        
        for sheet_name in excel_file.sheet_names:
            df = excel_file.parse(sheet_name)
            text += f"Sheet: {sheet_name}\n"
            text += df.to_string(index=False)
            text += "\n\n"
        
        return text
    except Exception as e:
        logger.error(f"Excel read error: {e}")
        
        # Fallback using openpyxl
        try:
            workbook = openpyxl.load_workbook(file_path, data_only=True)
            text = ""
            
            for sheet in workbook.sheetnames:
                ws = workbook[sheet]
                text += f"Sheet: {sheet}\n"
                for row in ws.iter_rows(values_only=True):
                    text += " | ".join(str(cell) for cell in row if cell is not None) + "\n"
                text += "\n"
            
            return text
        except Exception as e2:
            logger.error(f"Excel fallback error: {e2}")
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
    """Main function to load all documents from the documents folder"""
    
    docs_dir = Path(settings.BASE_DIR) / 'documents'
    
    if not docs_dir.exists():
        logger.warning(f"Documents directory not found: {docs_dir}")
        print("❌ Create a 'documents' folder and add your files")
        return
    
    all_chunks = []
    all_metadatas = []
    
    print(f"📁 Scanning documents in: {docs_dir}")
    
    # File type handlers
    handlers = {
        '.txt': read_text_file,
        '.pdf': read_pdf,
        '.docx': read_word,
        '.doc': read_word,
        '.jpg': read_image,
        '.jpeg': read_image,
        '.png': read_image,
        '.gif': read_image,
        '.bmp': read_image,
        '.tiff': read_image,
        '.xlsx': read_excel,
        '.xls': read_excel,
        '.csv': read_excel,
    }
    
    for file_path in docs_dir.iterdir():
        if file_path.is_file():
            suffix = file_path.suffix.lower()
            print(f"📄 Processing: {file_path.name}")
            
            # Get the appropriate handler
            handler = handlers.get(suffix)
            
            if handler:
                try:
                    content = handler(file_path)
                except Exception as e:
                    print(f"   ❌ Error reading {file_path.name}: {e}")
                    continue
            else:
                print(f"   ⚠️ Unsupported file type: {file_path.name}")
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
                    'type': suffix[1:] if suffix else 'unknown',
                    'size': file_path.stat().st_size
                })
    
    # Add to ChromaDB
    if all_chunks:
        rag_engine.add_documents(all_chunks, metadatas=all_metadatas)
        print(f"✅ SUCCESS: Ingested {len(all_chunks)} chunks from {docs_dir}")
        logger.info(f"✅ Ingested {len(all_chunks)} chunks")
        print(f"   📊 Total files processed: {len(set(m['source'] for m in all_metadatas))}")
    else:
        print("❌ No documents were ingested. Check your files.")

if __name__ == "__main__":
    import django
    django.setup()
    ingest_documents()