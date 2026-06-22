// src/context/ChatContext.jsx

import React, { createContext, useContext, useState, useRef } from 'react';
import ragApi from '../api/ragApi';

const ChatContext = createContext();

export const ChatProvider = ({ children }) => {
    const [messages, setMessages] = useState([]);
    const [loading, setLoading] = useState(false);
    const [isConnected, setIsConnected] = useState(false);
    const [error, setError] = useState(null);
    const messagesEndRef = useRef(null);

    const addMessage = (message) => {
        setMessages(prev => [...prev, message]);
    };

    const sendMessage = async (question) => {
        if (!question.trim() || loading) return;

        // Add user message
        const userMessage = {
            id: Date.now().toString(),
            role: 'user',
            content: question.trim(),
        };
        addMessage(userMessage);
        setLoading(true);
        setError(null);

        try {
            const response = await ragApi.ask(question.trim());

            const assistantMessage = {
                id: (Date.now() + 1).toString(),
                role: 'assistant',
                content: response.answer || 'No answer received.',
                steps: response.steps || [],
                sources: response.sources || [],
                hallucination_check: response.hallucination_check,
            };
            addMessage(assistantMessage);
        } catch (error) {
            setError('❌ Could not get a response. Please try again.');
            addMessage({
                id: (Date.now() + 1).toString(),
                role: 'assistant',
                content: '❌ Sorry, I could not process your request. Please try again.',
                steps: [],
                sources: [],
                hallucination_check: false,
            });
        } finally {
            setLoading(false);
        }
    };

    const clearMessages = () => {
        setMessages([]);
    };

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    };

    return (
        <ChatContext.Provider
            value={{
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
            }}
        >
            {children}
        </ChatContext.Provider>
    );
};

export const useChat = () => {
    const context = useContext(ChatContext);
    if (!context) {
        throw new Error('useChat must be used within a ChatProvider');
    }
    return context;
};