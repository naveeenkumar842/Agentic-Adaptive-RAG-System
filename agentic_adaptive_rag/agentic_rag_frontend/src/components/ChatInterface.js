// src/components/ChatInterface.js

import React, { useState, useEffect, useRef } from 'react';
import { ragApi } from '../api/ragApi';        // ← named export
import Header from './Header';                  // ← default export
import MessageList from './MessageList';        // ← default export
import MessageInput from './MessageInput';      // ← default export
import SampleQuestions from './SampleQuestions'; // ← default export

const ChatInterface = () => {
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [isConnected, setIsConnected] = useState(false);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    const checkHealth = async () => {
      try {
        await ragApi.health();
        setIsConnected(true);
        setMessages([
          {
            id: 'welcome',
            role: 'assistant',
            content: "👋 Hello! I'm your Agentic RAG assistant. Ask me anything!",
            steps: [],
            sources: [],
            hallucination_check: true,
          },
        ]);
      } catch (error) {
        setIsConnected(false);
        setMessages([
          {
            id: 'error',
            role: 'assistant',
            content: "⚠️ Cannot connect to backend. Make sure the API server is running on http://localhost:8000",
            steps: [],
            sources: [],
            hallucination_check: false,
          },
        ]);
      }
    };
    checkHealth();
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const sendMessage = async (question) => {
    if (!question.trim() || loading) return;

    const userMessage = {
      id: Date.now().toString(),
      role: 'user',
      content: question.trim(),
    };
    setMessages(prev => [...prev, userMessage]);
    setLoading(true);

    try {
      const response = await ragApi.ask(question.trim());
      setMessages(prev => [...prev, {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: response.answer || 'No answer received.',
        steps: response.steps || [],
        sources: response.sources || [],
        hallucination_check: response.hallucination_check,
      }]);
    } catch (error) {
      setMessages(prev => [...prev, {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: '❌ Sorry, I could not process your request. Please try again.',
        steps: [],
        sources: [],
        hallucination_check: false,
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleSampleSelect = (question) => {
    sendMessage(question);
  };

  const clearMessages = () => {
    setMessages([
      {
        id: 'welcome',
        role: 'assistant',
        content: "👋 Hello! I'm your Agentic RAG assistant. Ask me anything!",
        steps: [],
        sources: [],
        hallucination_check: true,
      },
    ]);
  };

  return (
    <div className="flex flex-col h-screen max-w-4xl mx-auto p-4">
      <div className="flex-1 flex flex-col bg-white rounded-2xl shadow-xl overflow-hidden">
        <Header isConnected={isConnected} onRefresh={clearMessages} />
        {messages.length <= 2 && <SampleQuestions onSelect={handleSampleSelect} />}
        <MessageList messages={messages} loading={loading} messagesEndRef={messagesEndRef} />
        <MessageInput onSend={sendMessage} loading={loading} disabled={!isConnected} />
      </div>
    </div>
  );
};

export default ChatInterface;  // ← ✅ Make sure this is here