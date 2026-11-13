import axios from 'axios';

const API_URL = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const analyzeEmail = async (emailData) => {
  try {
    const response = await api.post('/analyze', emailData);
    return response.data;
  } catch (error) {
    console.error('Error analyzing email:', error);
    throw error;
  }
};

export const getHistory = async () => {
  try {
    const response = await api.get('/history');
    return response.data;
  } catch (error) {
    console.error('Error fetching history:', error);
    throw error;
  }
};

export const getReport = async (analysisId) => {
  try {
    const response = await api.get(`/analysis/${analysisId}/report`);
    return response.data;
  } catch (error) {
    console.error('Error fetching report:', error);
    throw error;
  }
};

export const getAnalysisDetails = async (analysisId) => {
  try {
    const response = await api.get(`/analysis/${analysisId}`);
    return response.data;
  } catch (error) {
    console.error('Error fetching analysis details:', error);
    throw error;
  }
};

