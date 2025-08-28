export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  sources?: string[];
}

export interface ChatRequest {
  message: string;
  patient_age?: number;
  session_id?: string;
}

export interface ChatResponse {
  response: string;
  sources: string[];
  session_id: string;
  disclaimer: string;
  is_fallback: boolean;
}

export interface FileUploadResponse {
  filename: string;
  file_id: string;
  message: string;
  pages_processed: number;
}

export interface SessionInfo {
  session_id: string;
  created_at: string;
  last_activity: string;
  message_count: number;
}

export interface ApiError {
  error: string;
  detail?: string;
  code?: string;
}

export interface HealthCheck {
  status: string;
  timestamp: string;
  version: string;
}