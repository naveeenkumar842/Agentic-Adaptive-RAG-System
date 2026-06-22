// src/components/Header.jsx

import React from 'react';
import { Sparkles, RefreshCw } from 'lucide-react';

const Header = ({ isConnected, onRefresh }) => {
    return (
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
                    onClick={onRefresh}
                    className="p-2 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-100 transition-colors"
                >
                    <RefreshCw className="w-4 h-4" />
                </button>
            </div>
        </div>
    );
};

export default Header;