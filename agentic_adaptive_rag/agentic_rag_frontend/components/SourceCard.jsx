// src/components/SourceCard.jsx

import React from 'react';
import { FileText, ExternalLink } from 'lucide-react';

const SourceCard = ({ source, index }) => {
    const scoreColor = source.score > 0.7 ? 'text-green-600' : source.score > 0.4 ? 'text-yellow-600' : 'text-gray-500';

    return (
        <div className="bg-gray-50 rounded-lg p-3 border border-gray-200 hover:border-blue-300 transition-all">
            <div className="flex items-start gap-3">
                <FileText className="w-4 h-4 text-blue-500 mt-0.5 flex-shrink-0" />
                <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                        <span className="font-medium text-sm text-gray-800 truncate">
                            {source.source || `Source ${index + 1}`}
                        </span>
                        <span className={`text-xs font-medium ${scoreColor}`}>
                            {source.score ? `${(source.score * 100).toFixed(0)}%` : ''}
                        </span>
                    </div>
                    <p className="text-xs text-gray-600 mt-1 line-clamp-2">
                        {source.content?.slice(0, 150)}
                        {source.content?.length > 150 ? '...' : ''}
                    </p>
                </div>
            </div>
        </div>
    );
};

export default SourceCard;