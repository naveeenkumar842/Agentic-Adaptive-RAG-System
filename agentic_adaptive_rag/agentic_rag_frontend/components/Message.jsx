// src/components/Message.jsx

import React from 'react';
import { User, Bot, CheckCircle, AlertCircle } from 'lucide-react';
import SourceCard from './SourceCard';
import StepsDisplay from './StepsDisplay';

const Message = ({ message }) => {
    const isUser = message.role === 'user';

    return (
        <div className={`flex gap-3 ${isUser ? 'flex-row-reverse' : ''}`}>
            <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${isUser ? 'bg-blue-500' : 'bg-green-500'
                }`}>
                {isUser ? (
                    <User className="w-4 h-4 text-white" />
                ) : (
                    <Bot className="w-4 h-4 text-white" />
                )}
            </div>

            <div className={`max-w-[80%] ${isUser ? 'text-right' : ''}`}>
                <div className={`rounded-2xl px-4 py-3 ${isUser
                        ? 'bg-blue-500 text-white'
                        : 'bg-white border border-gray-200 text-gray-800'
                    }`}>
                    <div className="whitespace-pre-wrap text-sm">{message.content}</div>
                </div>

                {/* Reasoning Steps */}
                {!isUser && message.steps && message.steps.length > 0 && (
                    <StepsDisplay steps={message.steps} />
                )}

                {/* Sources */}
                {!isUser && message.sources && message.sources.length > 0 && (
                    <div className="mt-2">
                        <div className="text-xs font-medium text-gray-500 mb-1">
                            📚 Sources ({message.sources.length})
                        </div>
                        <div className="space-y-1">
                            {message.sources.map((source, index) => (
                                <SourceCard key={index} source={source} index={index} />
                            ))}
                        </div>
                    </div>
                )}

                {/* Hallucination Check */}
                {!isUser && message.hallucination_check !== undefined && (
                    <div className="mt-2 flex items-center gap-1 text-xs">
                        {message.hallucination_check ? (
                            <>
                                <CheckCircle className="w-3 h-3 text-green-500" />
                                <span className="text-green-600 font-medium">Verified</span>
                            </>
                        ) : (
                            <>
                                <AlertCircle className="w-3 h-3 text-yellow-500" />
                                <span className="text-yellow-600 font-medium">Needs Review</span>
                            </>
                        )}
                    </div>
                )}
            </div>
        </div>
    );
};

export default Message;