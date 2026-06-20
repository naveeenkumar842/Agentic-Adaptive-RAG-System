# agentic_rag/multimodal/vlm_processor.py

"""
Multimodal RAG: Process images with Vision Language Models
Simplified version with fallback
"""

import os
from typing import Dict, Any
from PIL import Image

# Try to import Gemini, fallback to OCR only
try:
    import google.generativeai as genai
    HAS_GEMINI = True
except ImportError:
    HAS_GEMINI = False
    print("⚠️ google-generativeai not installed. Using OCR-only mode.")

class MultimodalRAG:
    """Process images: OCR + optional VLM description"""
    
    def __init__(self):
        if HAS_GEMINI:
            try:
                genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
                self.vision_model = genai.GenerativeModel('gemini-pro-vision')
            except:
                self.vision_model = None
        else:
            self.vision_model = None
        
        # Try to import pytesseract
        try:
            import pytesseract
            self.tesseract = pytesseract
        except ImportError:
            self.tesseract = None
    
    def describe_image(self, image_path: str) -> str:
        """Generate description of an image using VLM"""
        if not self.vision_model:
            return "VLM not available. Set GOOGLE_API_KEY to enable."
        
        try:
            img = Image.open(image_path)
            prompt = "Describe this image in detail. Identify text, tables, charts, and relationships."
            response = self.vision_model.generate_content([prompt, img])
            return response.text
        except Exception as e:
            return f"VLM error: {e}"
    
    def extract_ocr(self, image_path: str) -> str:
        """Extract text using OCR"""
        if not self.tesseract:
            return "OCR not available. Install pytesseract."
        
        try:
            img = Image.open(image_path)
            # Convert to grayscale for better OCR
            img = img.convert('L')
            text = self.tesseract.image_to_string(img)
            return text
        except Exception as e:
            return f"OCR error: {e}"
    
    def process_pdf_page(self, image_path: str) -> Dict[str, Any]:
        """Process an image: OCR text + VLM description"""
        ocr_text = self.extract_ocr(image_path)
        vlm_description = self.describe_image(image_path)
        
        return {
            'ocr_text': ocr_text,
            'vlm_description': vlm_description,
            'combined': f"OCR: {ocr_text}\nVLM: {vlm_description}"
        }

# For testing
if __name__ == "__main__":
    multimodal = MultimodalRAG()
    print("MultimodalRAG ready.")
    print(f"  - Gemini available: {multimodal.vision_model is not None}")
    print(f"  - Tesseract available: {multimodal.tesseract is not None}")