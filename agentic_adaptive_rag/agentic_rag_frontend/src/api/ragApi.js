// src/api/ragApi.js

import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const apiClient = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

export const ragApi = {  // ← ✅ named export
    health: async () => {
        const response = await apiClient.get('/rag/health');
        return response.data;
    },
    ask: async (question, userId = 'user_1') => {
        const response = await apiClient.post('/rag/ask', {
            question,
            user_id: userId,
        });
        return response.data;
    },
};