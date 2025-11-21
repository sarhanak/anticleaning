import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api/v1';

export const api = {
    scanFile: async (file: File) => {
        const formData = new FormData();
        formData.append('file', file);
        const response = await axios.post(`${API_BASE_URL}/scan-file`, formData, {
            headers: { 'Content-Type': 'multipart/form-data' },
        });
        return response.data;
    },

    scanBankStatement: async (file: File) => {
        const formData = new FormData();
        formData.append('file', file);
        const response = await axios.post(`${API_BASE_URL}/scan-bank-statement`, formData, {
            headers: { 'Content-Type': 'multipart/form-data' },
        });
        return response.data;
    },

    generateTally: async (data: any[]) => {
        const response = await axios.post(`${API_BASE_URL}/generate-tally`, data, {
            responseType: 'blob',
        });
        return response.data;
    }
};
