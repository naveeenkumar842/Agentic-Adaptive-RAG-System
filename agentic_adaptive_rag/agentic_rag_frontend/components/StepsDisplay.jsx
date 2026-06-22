// src/components/StepsDisplay.jsx

import React from 'react';
import { ChevronDown, ChevronUp } from 'lucide-react';

const StepsDisplay = ({ steps }) => {
    const [isExpanded, setIsExpanded] = React.useState(false);

    if (!steps || steps.length === 0) return null;

    const stepsToShow = isExpanded ? steps : steps.slice(0, 3);

    return (
        <div className="mt-2 bg-gray-50 rounded-lg p-3 border border-gray-200">
            <div className="flex items-center justify-between">
                <span className="text-xs font-medium text-gray-500">🔍 Reasoning Steps</span>
                {steps.length > 3 && (
                    <button
                        onClick={() => setIsExpanded(!isExpanded)}
                        className="text-xs text-blue-500 hover:text-blue-600 flex items-center gap-1"
                    >
                        {isExpanded ? (
                            <>Show less <ChevronUp className="w-3 h-3" /></>
                        ) : (
                            <>Show all ({steps.length}) <ChevronDown className="w-3 h-3" /></>
                        )}
                    </button>
                )}
            </div>
            <div className="mt-2 space-y-1">
                {stepsToShow.map((step, index) => (
                    <div key={index} className="text-xs text-gray-600 flex items-start gap-2">
                        <span className="text-blue-400 font-mono">{index + 1}.</span>
                        <span>{step}</span>
                    </div>
                ))}
            </div>
        </div>
    );
};

export default StepsDisplay;