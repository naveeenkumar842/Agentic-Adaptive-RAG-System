import logo from './logo.svg';
import './App.css';

// src/App.js
import React, { useState, useRef, useEffect } from 'react';
import { Send, Loader2, Sparkles, FileText, Database, Image, Table } from 'lucide-react';

function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [sources, setSources] = useState([]);
  const chatEndRef = useRef(null);

  const scrollToBottom = () => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const getSourceIcon = (source) => {
    const type = source.type || source.source?.split('.').pop();
    if (type === 'pdf') return <FileText className="w-3 h-3 text-red-500" />;
    if (type === 'jpg' || type === 'png') return <Image className="w-3 h-3 text-purple-500" />;
    if (type === 'xlsx' || type === 'csv') return <Table className="w-3 h-3 text-green-500" />;
    if (type === 'customers' || type === 'products') return <Database className="w-3 h-3 text-blue-500" />;
    return <FileText className="w-3 h-3 text-gray-500" />;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!input.trim() || loading) return;

    const userMessage = { role: 'user', content: input };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);
    setSources([]);

    try {
      const response = await fetch('http://127.0.0.1:8000/api/chat/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: input, top_k: 5 })
      });

      const data = await response.json();
      
      setMessages(prev => [...prev, { 
        role: 'assistant', 
        content: data.answer || 'I could not find an answer.',
        confidence: data.confidence,
        total_docs: data.total_docs
      }]);
      
      if (data.sources) {
        setSources(data.sources);
      }
    } catch (error) {
      setMessages(prev => [...prev, { 
        role: 'assistant', 
        content: '❌ Error connecting to the server. Please make sure the Django server is running.'
      }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50 flex items-center justify-center p-4">
      <div className="w-full max-w-4xl bg-white rounded-2xl shadow-2xl overflow-hidden flex flex-col h-[90vh] max-h-[800px]">
        
        {/* Header */}
        <div className="bg-gradient-to-r from-blue-600 to-indigo-600 p-4 flex items-center gap-3">
          <Sparkles className="w-6 h-6 text-white" />
          <h1 className="text-white font-bold text-xl">AI RAG Assistant</h1>
          <div className="ml-auto flex items-center gap-2">
            <span className="text-blue-200 text-xs">Hybrid Search</span>
            <span className="px-2 py-1 bg-white/20 rounded-full text-white text-xs">
              {sources.length > 0 ? `${sources.length} sources` : 'Ready'}
            </span>
          </div>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-gray-50">
          {messages.length === 0 && (
            <div className="text-center text-gray-400 mt-12">
              <Sparkles className="w-12 h-12 mx-auto mb-3 text-gray-300" />
              <p className="text-lg font-medium">Ask me anything!</p>
              <p className="text-sm">I search documents, databases, and images</p>
            </div>
          )}
          
          {messages.map((msg, idx) => (
            <div
              key={idx}
              className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-[80%] p-3 rounded-2xl ${
                  msg.role === 'user'
                    ? 'bg-blue-600 text-white'
                    : 'bg-white border border-gray-200 text-gray-800'
                }`}
              >
                <div className="whitespace-pre-wrap">{msg.content}</div>
                
                {msg.role === 'assistant' && msg.confidence && (
                  <div className="mt-2 flex items-center gap-4 text-xs text-gray-400">
                    <span>Confidence: {(msg.confidence * 100).toFixed(1)}%</span>
                    {msg.total_docs && <span>📄 {msg.total_docs} sources</span>}
                  </div>
                )}
              </div>
            </div>
          ))}
          
          {loading && (
            <div className="flex justify-start">
              <div className="bg-white border border-gray-200 p-3 rounded-2xl flex items-center gap-2">
                <Loader2 className="w-5 h-5 animate-spin text-blue-600" />
                <span className="text-gray-500 text-sm">Thinking...</span>
              </div>
            </div>
          )}
          
          <div ref={chatEndRef} />
        </div>

        {/* Sources Bar */}
        {sources.length > 0 && (
          <div className="px-4 py-2 bg-gray-50 border-t border-gray-200 flex flex-wrap gap-2">
            <span className="text-xs text-gray-500 font-medium flex items-center gap-1">
              📚 Sources:
            </span>
            {sources.slice(0, 5).map((src, idx) => (
              <span key={idx} className="text-xs bg-white px-2 py-1 rounded-full border border-gray-200 flex items-center gap-1">
                {getSourceIcon(src)}
                {src.source || src.table || 'unknown'}
              </span>
            ))}
            {sources.length > 5 && (
              <span className="text-xs text-gray-400">+{sources.length - 5} more</span>
            )}
          </div>
        )}

        {/* Input */}
        <form onSubmit={handleSubmit} className="p-4 bg-white border-t border-gray-200">
          <div className="flex gap-2">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask about documents, customers, sales, policies..."
              className="flex-1 p-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              disabled={loading}
            />
            <button
              type="submit"
              disabled={loading || !input.trim()}
              className="px-6 py-3 bg-blue-600 text-white rounded-xl hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all flex items-center gap-2 font-medium"
            >
              {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Send className="w-5 h-5" />}
              Send
            </button>
          </div>
          <div className="mt-2 text-xs text-gray-400 flex gap-4">
            <span>💡 Try: "Show me customers from Hyderabad"</span>
            <span>📄 "What is the invoice amount?"</span>
            <span>📊 "What are the total sales?"</span>
          </div>
        </form>
      </div>
    </div>
  );
}

export default App;
