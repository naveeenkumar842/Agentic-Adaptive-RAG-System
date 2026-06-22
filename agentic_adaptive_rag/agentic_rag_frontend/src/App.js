// src/App.js

import React from 'react';
import ChatInterface from './components/ChatInterface';  // ✅ Correct import
import './App.css';

function App() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-blue-50">
      <ChatInterface />
    </div>
  );
}

export default App;  // ← ✅ Make sure this is here