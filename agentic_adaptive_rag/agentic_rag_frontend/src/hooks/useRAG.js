// src/hooks/useRAG.js

import { useEffect } from 'react';
import { useChat } from '../context/ChatContext';
import ragApi from '../api/ragApi';

export const useRAG = () => {
    const {
        messages,
        loading,
        isConnected,
        error,
        messagesEndRef,
        sendMessage,
        clearMessages,
        scrollToBottom,
        setIsConnected,
        setMessages,
    } = useChat();

    // Check health on mount
    useEffect(() => {
        const checkHealth = async () => {
            try {
                await ragApi.health();
                setIsConnected(true);
                if (messages.length === 0) {
                    setMessages([
                        {
                            id: 'welcome',
                            role: 'assistant',
                            content: "👋 Hello! I'm your Agentic RAG assistant. Ask me anything about Django, FastAPI, Docker, or any other topic!",
                            steps: [],
                            sources: [],
                            hallucination_check: true,
                        },
                    ]);
                }
            } catch (error) {
                setIsConnected(false);
                setMessages([
                    {
                        id: 'error',
                        role: 'assistant',
                        content: "⚠️ Cannot connect to the backend. Please make sure the API server is running on http://localhost:8000",
                        steps: [],
                        sources: [],
                        hallucination_check: false,
                    },
                ]);
            }
        };
        checkHealth();
    }, []);

    // Scroll to bottom on new messages
    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    return {
        messages,
        loading,
        isConnected,
        error,
        messagesEndRef,
        sendMessage,
        clearMessages,
    };
};