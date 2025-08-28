import axios, { AxiosResponse } from 'axios';
import { ChatRequest, ChatResponse, FileUploadResponse, HealthCheck, ChatMessage } from '../types';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:12000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    console.error('API Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    console.log(`API Response: ${response.status} ${response.config.url}`);
    return response;
  },
  (error) => {
    console.error('API Response Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

export class ApiService {
  // Health check
  static async healthCheck(): Promise<HealthCheck> {
    const response: AxiosResponse<HealthCheck> = await api.get('/health');
    return response.data;
  }

  // Chat endpoints
  static async sendMessage(request: ChatRequest): Promise<ChatResponse> {
    const response: AxiosResponse<ChatResponse> = await api.post('/api/v1/chat', request);
    return response.data;
  }

  static async getChatHistory(sessionId: string, limit?: number): Promise<ChatMessage[]> {
    const params = limit ? { limit } : {};
    const response: AxiosResponse<ChatMessage[]> = await api.get(
      `/api/v1/chat/history/${sessionId}`,
      { params }
    );
    return response.data;
  }

  static async clearSession(sessionId: string): Promise<{ message: string }> {
    const response: AxiosResponse<{ message: string }> = await api.delete(
      `/api/v1/chat/session/${sessionId}`
    );
    return response.data;
  }

  static async getServiceStats(): Promise<any> {
    const response: AxiosResponse<any> = await api.get('/api/v1/chat/stats');
    return response.data;
  }

  // File upload endpoints
  static async uploadPDF(file: File): Promise<FileUploadResponse> {
    const formData = new FormData();
    formData.append('file', file);

    const response: AxiosResponse<FileUploadResponse> = await api.post(
      '/api/v1/upload/pdf',
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    );
    return response.data;
  }

  static async removeKnowledgeSource(sourceName: string): Promise<{ message: string }> {
    const response: AxiosResponse<{ message: string }> = await api.delete(
      `/api/v1/upload/source/${encodeURIComponent(sourceName)}`
    );
    return response.data;
  }

  static async listKnowledgeSources(): Promise<any> {
    const response: AxiosResponse<any> = await api.get('/api/v1/upload/sources');
    return response.data;
  }
}

export default ApiService;