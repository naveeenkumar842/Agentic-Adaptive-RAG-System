// src/components/LoadingAnimation.jsx

import React from 'react';
import { Loader2 } from 'lucide-react';

const LoadingAnimation = ({ message = 'Thinking...' }) => {
    return (
        <div className="flex items-center gap-3 text-gray-600">
            <Loader2 className="w-5 h-5 animate-spin text-blue-500" />
            <span className="text-sm font-medium">{message}</span>
        </div>
    );
};

export default LoadingAnimation;