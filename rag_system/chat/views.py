from django.shortcuts import render

# Create your views here.
# chat/views.py

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.cache import cache

from rag_chatbot import settings
from .serializers import QuestionSerializer
from services.rag_engine import rag_engine
from services.llm import llm_service
from .models import ChatHistory
import logging

logger = logging.getLogger(__name__)

class ChatAPIView(APIView):
    """Main API endpoint for the chatbot"""
    
    def post(self, request):
        # 1. Validate the incoming data
        serializer = QuestionSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                {'error': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 2. Extract validated data
        question = serializer.validated_data['question']
        top_k = serializer.validated_data.get('top_k', 5)
        user_id = serializer.validated_data.get('user_id', 'anonymous')
        
        # 3. Check cache (30 minutes)
        cache_key = f"q_{hash(question)}_{top_k}"
        cached_response = cache.get(cache_key)
        if cached_response:
            return Response(cached_response)
        
        try:
            # 4. Search for similar documents
            results = rag_engine.search(question, top_k=top_k)
            
            if not results:
                return Response({
                    'answer': "I don't have enough information to answer this.",
                    'sources': [],
                    'confidence': 0
                })
            
            # 5. Build context from search results
            context = "\n\n".join([r['content'] for r in results])
            sources = [r['metadata'] for r in results]
            
            # 6. Generate answer
            answer = llm_service.generate(question, context)
            
            # 7. Save to history
            ChatHistory.objects.create(
                user_id=user_id,
                question=question,
                answer=answer,
                sources=sources
            )
            
            # 8. Prepare response
            response_data = {
                'answer': answer,
                'sources': sources,
                'confidence': results[0]['score'] if results else 0,
                'total_docs': len(results)
            }
            
            # 9. Cache response
            cache.set(cache_key, response_data, timeout=1800)  # 30 mins
            
            return Response(response_data)
            
        except Exception as e:
            logger.error(f"Chat error: {e}")
            return Response(
                {'error': 'Internal server error'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class HealthAPIView(APIView):
    """Health check endpoint"""
    
    def get(self, request):
        return Response({
            'status': 'healthy',
            'documents': rag_engine.count(),
            'model': settings.EMBEDDING_MODEL,
            'llm_provider': settings.LLM_PROVIDER
        })