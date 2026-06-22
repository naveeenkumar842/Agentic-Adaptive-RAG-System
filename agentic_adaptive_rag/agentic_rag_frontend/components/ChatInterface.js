// src/components/ChatInterface.jsx

import React, { useState, useRef, useEffect } from 'react';
import { Send, Sparkles, RefreshCw } from 'lucide-react';
import ragApi from '../api/ragApi';
import Message from './Message';
import LoadingAnimation from './LoadingAnimation';

const ChatInterface = () => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [isConnected, setIsConnected] = useState(false);
  const messagesEndRef = useRef(null);

  // Check API health on mount
  useEffect(() => {
    const checkHealth = async () => {
      try {
        await ragApi.health();
        setIsConnected(true);
        // Add welcome message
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

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const userMessage = {
      id: Date.now().toString(),
      role: 'user',
      content: input.trim(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await ragApi.ask(input.trim());

      const assistantMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: response.answer || 'No answer received.',
        steps: response.steps || [],
        sources: response.sources || [],
        hallucination_check: response.hallucination_check,
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      setMessages(prev => [
        ...prev,
        {
          id: (Date.now() + 1).toString(),
          role: 'assistant',
          content: '❌ Error: Could not get a response. Please try again.',
          steps: [],
          sources: [],
          hallucination_check: false,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  // Sample questions to try
  const sampleQuestions = [
    'What is Django?',
    'What is FastAPI?',
    'What is Docker?',
    'What is the capital of India?',
  ];

  const handleSampleClick = (question) => {
    setInput(question);
  };

  return (
    <div className="flex flex-col h-screen max-w-4xl mx-auto p-4">
      {/* Header */}
      <div className="bg-white rounded-t-2xl shadow-sm p-4 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Sparkles className="w-6 h-6 text-blue-500" />
            <div>
              <h1 className="text-xl font-bold text-gray-800">Agentic RAG</h1>
              <p className="text-xs text-gray-500">
                {isConnected ? '🟢 Connected' : '🔴 Disconnected'}
              </p>
            </div>
          </div>
          <button
            onClick={() => window.location.reload()}
            className="p-2 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-100 transition-colors"
          >
            <RefreshCw className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto bg-gray-50 p-4 space-y-4">
        {messages.map((message) => (
          <Message key={message.id} message={message} />
        ))}
        {loading && (
          <div className="flex gap-3">
            <div className="w-8 h-8 rounded-full bg-green-500 flex items-center justify-center flex-shrink-0">
              <Bot className="w-4 h-4 text-white" />
            </div>
            <LoadingAnimation message="Thinking..." />
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Sample Questions */}
      {messages.length <= 2 && (
        <div className="bg-white p-4 border-b border-gray-200">
          <p className="text-xs text-gray-500 mb-2">Try asking:</p>
          <div className="flex flex-wrap gap-2">
            {sampleQuestions.map((q) => (
              <button
                key={q}
                onClick={() => handleSampleClick(q)}
                className="px-3 py-1 text-xs bg-gray-100 hover:bg-blue-50 text-gray-700 hover:text-blue-600 rounded-full transition-colors border border-gray-200 hover:border-blue-200"
              >
                {q}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Input */}
      <div className="bg-white rounded-b-2xl shadow-sm p-4 border-t border-gray-200">
        <div className="flex gap-2">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyPress}
            placeholder="Ask me anything..."
            className="flex-1 resize-none rounded-xl border border-gray-300 px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            rows={1}
            style={{ maxHeight: '120px' }}
            disabled={!isConnected || loading}
          />
          <button
            onClick={handleSend}
            disabled={!input.trim() || loading || !isConnected}
            className="px-4 py-2 bg-blue-500 text-white rounded-xl hover:bg-blue-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center gap-2 font-medium"
          >
            <Send className="w-4 h-4" />
            Send
          </button>
        </div>
      </div>
    </div>
  );
};

export default ChatInterface;