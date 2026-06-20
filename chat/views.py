# chat/views.py (UPDATED)

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.cache import cache

from rag_chatbot import settings
from .serializers import QuestionSerializer
from services.rag_engine import rag_engine
from services.db_search import db_search
from services.llm import llm_service
from .models import ChatHistory
import logging

logger = logging.getLogger(__name__)

class ChatAPIView(APIView):
    """Main API endpoint - searches both documents AND database"""
    
    def post(self, request):
        serializer = QuestionSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                {'error': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        question = serializer.validated_data['question']
        top_k = serializer.validated_data.get('top_k', 5)
        user_id = serializer.validated_data.get('user_id', 'anonymous')
        
        # Check cache
        cache_key = f"q_{hash(question)}_{top_k}"
        cached_response = cache.get(cache_key)
        if cached_response:
            return Response(cached_response)
        
        try:
            # 1. Search documents
            doc_results = rag_engine.search(question, top_k=3)
            
            # 2. Search database
            db_context, db_sources = db_search.get_database_context(question, top_k=3)
            
            # 3. Build combined context
            context_parts = []
            sources = []
            
            # Add document context
            if doc_results:
                doc_context = "\n\n".join([r['content'] for r in doc_results])
                context_parts.append(f"From Documents:\n{doc_context}")
                sources.extend([r['metadata'] for r in doc_results])
            
            # Add database context
            if db_context:
                context_parts.append(f"From Database:\n{db_context}")
                sources.extend(db_sources)
            
            if not context_parts:
                return Response({
                    'answer': "I don't have enough information to answer this question.",
                    'sources': [],
                    'confidence': 0
                })
            
            # 4. Generate answer
            full_context = "\n\n---\n\n".join(context_parts)
            answer = llm_service.generate(question, full_context)
            
            # 5. Save to history
            ChatHistory.objects.create(
                user_id=user_id,
                question=question,
                answer=answer,
                sources=sources
            )
            
            # 6. Prepare response
            response_data = {
                'answer': answer,
                'sources': sources,
                'confidence': doc_results[0]['score'] if doc_results else 0.5,
                'total_docs': len(doc_results) + len(db_sources)
            }
            
            cache.set(cache_key, response_data, timeout=1800)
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
    


# chat/views.py (ADD THIS)

from rest_framework.decorators import api_view
from rest_framework.response import Response
from services.db_search import db_search

@api_view(['POST'])
def database_search(request):
    """Search only the database (for testing)"""
    
    question = request.data.get('question', '')
    top_k = request.data.get('top_k', 5)
    
    results = db_search.hybrid_search(question, top_k=top_k)
    
    return Response({
        'question': question,
        'results': results,
        'total': len(results)
    })