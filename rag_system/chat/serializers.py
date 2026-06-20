# chat/serializers.py

from rest_framework import serializers

class QuestionSerializer(serializers.Serializer):
    """Validates incoming questions"""
    
    # Question must be text, max 2000 characters
    question = serializers.CharField(max_length=2000)
    
    # How many documents to search (default 5, min 1, max 20)
    top_k = serializers.IntegerField(default=5, min_value=1, max_value=20)
    
    # Optional user ID
    user_id = serializers.CharField(required=False, max_length=100)


class AnswerSerializer(serializers.Serializer):
    """Formats the response"""
    
    answer = serializers.CharField()
    sources = serializers.JSONField()
    confidence = serializers.FloatField()
    total_docs = serializers.IntegerField()