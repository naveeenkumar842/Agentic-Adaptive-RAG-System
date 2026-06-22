// src/components/MessageList.jsx

import React from 'react';
import Message from './Message';
import LoadingAnimation from './LoadingAnimation';
import { Bot } from 'lucide-react';

const MessageList = ({ messages, loading, messagesEndRef }) => {
    if (messages.length === 0) {
        return (
            <div className="flex flex-col items-center justify-center h-full text-gray-400 p-8">
                <Bot className="w-12 h-12 mb-3 text-gray-300" />
                <p className="text-center">Ask me anything about Django, FastAPI, Docker, or any other topic!</p>
            </div>
        );
    }

    return (
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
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
    );
};

export default MessageList;