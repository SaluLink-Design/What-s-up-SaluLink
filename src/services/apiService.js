import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('authToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    return response.data;
  },
  (error) => {
    if (error.response) {
      // Server responded with error status
      const message = error.response.data?.error || 'An error occurred';
      throw new Error(message);
    } else if (error.request) {
      // Request was made but no response received
      throw new Error('Network error - please check your connection');
    } else {
      // Something else happened
      throw new Error(error.message);
    }
  }
);

export const apiService = {
  // Health check
  async healthCheck() {
    return api.get('/health');
  },

  // Analyze clinical note
  async analyzeNote(noteText) {
    return api.post('/analyze-note', { note: noteText });
  },

  // Confirm condition
  async confirmCondition(sessionId, condition, selectedIcdCodes = []) {
    return api.post('/confirm-condition', {
      session_id: sessionId,
      condition,
      selected_icd_codes: selectedIcdCodes
    });
  },

  // Select treatments
  async selectTreatments(sessionId, selectedTreatments) {
    return api.post('/select-treatments', {
      session_id: sessionId,
      selected_treatments: selectedTreatments
    });
  },

  // Upload evidence
  async uploadEvidence(sessionId, treatmentId, file) {
    const formData = new FormData();
    formData.append('session_id', sessionId);
    formData.append('treatment_id', treatmentId);
    formData.append('file', file);

    return api.post('/upload-evidence', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  },

  // Generate PDF
  async generatePDF(sessionId) {
    return api.post('/generate-pdf', { session_id: sessionId });
  },

  // Download PDF
  async downloadPDF(filename) {
    return api.get(`/download-pdf/${filename}`, {
      responseType: 'blob',
    });
  },

  // Get session data
  async getSession(sessionId) {
    return api.get(`/session/${sessionId}`);
  },

  // Get available conditions
  async getConditions() {
    return api.get('/conditions');
  },
};

export default apiService;
