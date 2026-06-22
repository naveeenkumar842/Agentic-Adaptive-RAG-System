import React from 'react';

const sampleQuestions = [
    'What is Django?',
    'What is FastAPI?',
    'What is Docker?',
    'What is the capital of Telangana?',
];

const SampleQuestions = ({ onSelect }) => {
    return (
        <div className="bg-white p-4 border-b border-gray-200">
            <p className="text-xs text-gray-500 mb-2">💡 Try asking:</p>
            <div className="flex flex-wrap gap-2">
                {sampleQuestions.map((q) => (
                    <button
                        key={q}
                        onClick={() => onSelect(q)}
                        className="px-3 py-1 text-xs bg-gray-100 hover:bg-blue-50 text-gray-700 hover:text-blue-600 rounded-full transition-colors border border-gray-200 hover:border-blue-200"
                    >
                        {q}
                    </button>
                ))}
            </div>
        </div>
    );
};

export default SampleQuestions;  // ✅ MUST HAVE THIS