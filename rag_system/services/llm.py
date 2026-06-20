# services/llm.py (COMPLETE FIXED VERSION)

import logging
from django.conf import settings
from openai import OpenAI  # <-- NEW IMPORT
from groq import Groq
import os

logger = logging.getLogger(__name__)

class LLMService:
    """Generates answers using an LLM"""
    
    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        
        # No need to set api_key here anymore; it's auto-loaded from .env
    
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
        """Use Groq's free API (drop-in replacement for OpenAI)"""
        try:
            # Initialize Groq client with your API key from .env
            client = Groq(
                api_key=os.environ.get("GROQ_API_KEY"),
            )

            # The chat completion is very similar to OpenAI's syntax [citation:2][citation:5]
            chat_completion = client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant. Answer the question based ONLY on the provided context."
                    },
                    {
                        "role": "user",
                        "content": prompt  # We're passing our custom prompt built earlier
                    }
                ],
                # A fast, free, and capable model from Meta [citation:3][citation:5][citation:7]
                model="llama-3.3-70b-versatile",
                temperature=temperature,
                max_tokens=300
            )

            # The response format is identical to the new OpenAI v1.0 format [citation:2]
            return chat_completion.choices[0].message.content.strip()

        except Exception as e:
            logger.error(f"Groq API error: {e}")
            return self._fallback_response()
            """Use OpenAI's API (v1.0+ compatible)"""
            try:
                # Create a client instance (auto-reads OPENAI_API_KEY from .env)
                client = OpenAI()
                
                # New v1.0+ syntax
                response = client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are a helpful assistant."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=temperature,
                    max_tokens=300
                )
                
                # New v1.0+ response format
                return response.choices[0].message.content.strip()
                
            except Exception as e:
                logger.error(f"OpenAI error: {e}")
                return self._fallback_response()
    
    def _local_generate(self, prompt, temperature):
        #    """Use a better local model"""
        try:
            from transformers import pipeline

            # Use a much better model
            generator = pipeline(
                'text-generation',
                model='microsoft/DialoGPT-medium',  # Better than distilgpt2
                # Or even better: model='google/flan-t5-small'
                max_new_tokens=100,
                temperature=temperature,
                device=-1  # CPU
            )

            # Generate response
            response = generator(prompt, max_new_tokens=100)
            text = response[0]['generated_text']

            # Extract answer after "Answer:"
            if "Answer:" in text:
                answer = text.split("Answer:")[-1].strip()
                # Remove extra gibberish
                return answer.split("\n")[0].strip()
            return text.strip()

        except Exception as e:
            logger.error(f"Local LLM error: {e}")
            return self._fallback_response()
    
    def _fallback_response(self):
        return "I'm having trouble generating a response. Please try again later."

# Global instance
llm_service = LLMService()