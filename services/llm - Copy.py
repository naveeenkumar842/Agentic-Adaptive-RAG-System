# services/llm.py

import openai
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

class LLMService:
    """Generates answers using an LLM"""
    
    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        
        if self.provider == 'openai':
            openai.api_key = settings.OPENAI_API_KEY
    
    def generate(self, question, context, temperature=0.7):
        """Generate an answer using the context"""
        
        # Build the prompt
        prompt = f"""You are a helpful assistant. Answer the question based ONLY on the provided context.

Context:
{context}

Question: {question}

Answer:"""
        
        if self.provider == 'openai':
            return self._openai_generate(prompt, temperature)
        else:
            return self._local_generate(prompt, temperature)
    
    def _openai_generate(self, prompt, temperature):
        """Use OpenAI's API"""
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature,
                max_tokens=300
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"OpenAI error: {e}")
            return "Sorry, I'm having trouble generating a response."
    
    def _local_generate(self, prompt, temperature):
        """Fallback using a small local model"""
        try:
            from transformers import pipeline
            generator = pipeline(
                'text-generation',
                model='distilgpt2',
                max_new_tokens=150,
                temperature=temperature,
                device=-1  # CPU
            )
            response = generator(prompt, max_length=300)
            return response[0]['generated_text'].strip()
        except Exception as e:
            logger.error(f"Local LLM error: {e}")
            return "Sorry, I'm having trouble generating a response."

# Global instance
llm_service = LLMService()