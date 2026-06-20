# agentic_rag/multimodal/vlm_processor.py

"""
Multimodal RAG: Process images with Vision Language Models [citation:4][citation:8]
Uses Google Gemini Vision or Qwen2.5 VL
"""

import os
import base64
from PIL import Image
import google.generativeai as genai

class MultimodalRAG:
    """
    Process PDFs with images, tables, and diagrams [citation:4]
    Extracts: Text (OCR) + Image descriptions (VLM)
    """
    
    def __init__(self):
        # Use Gemini Vision [citation:4]
        genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
        self.vision_model = genai.GenerativeModel('gemini-pro-vision')
        self.text_model = genai.GenerativeModel('gemini-pro')
    
    def describe_image(self, image_path: str) -> str:
        """
        Generate description of an image using VLM [citation:4]
        """
        img = Image.open(image_path)
        
        prompt = "Describe this image in detail. Identify text, tables, charts, and relationships."
        
        response = self.vision_model.generate_content([prompt, img])
        return response.text
    
    def process_pdf_page(self, image_path: str) -> Dict[str, Any]:
        """
        Process a PDF page: OCR text + VLM description [citation:4]
        """
        # OCR using pytesseract
        import pytesseract
        img = Image.open(image_path)
        ocr_text = pytesseract.image_to_string(img)
        
        # VLM description
        vlm_description = self.describe_image(image_path)
        
        return {
            'ocr_text': ocr_text,
            'vlm_description': vlm_description,
            'combined': f"OCR: {ocr_text}\nVLM: {vlm_description}"
        }

# Usage
multimodal = MultimodalRAG()
result = multimodal.process_pdf_page("documents/invoice.jpg")
print(result['combined'])