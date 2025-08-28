import React, { useState, useEffect, useRef } from 'react';
import { ChatMessage as ChatMessageType } from '../types';
import ChatMessage from './ChatMessage';
import ChatInput from './ChatInput';
import ApiService from '../services/api';
import { AlertCircle, Trash2, Upload as UploadIcon } from 'lucide-react';
import FileUpload from './FileUpload';

const Chat: React.FC = () => {
  const [messages, setMessages] = useState<ChatMessageType[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [showUpload, setShowUpload] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Load session from localStorage on component mount
  useEffect(() => {
    const savedSessionId = localStorage.getItem('healthcare_chat_session_id');
    if (savedSessionId) {
      setSessionId(savedSessionId);
      loadChatHistory(savedSessionId);
    }
  }, []);

  const loadChatHistory = async (sessionId: string) => {
    try {
      const history = await ApiService.getChatHistory(sessionId, 50);
      setMessages(history);
    } catch (error) {
      console.error('Failed to load chat history:', error);
      // If session is invalid, clear it
      localStorage.removeItem('healthcare_chat_session_id');
      setSessionId(null);
    }
  };

  const handleSendMessage = async (message: string, patientAge?: number) => {
    setError(null);
    setIsLoading(true);

    // Add user message to UI immediately
    const userMessage: ChatMessageType = {
      role: 'user',
      content: message,
      timestamp: new Date().toISOString(),
    };
    setMessages(prev => [...prev, userMessage]);

    try {
      const response = await ApiService.sendMessage({
        message,
        patient_age: patientAge,
        session_id: sessionId || undefined,
      });

      // Update session ID if it's new
      if (!sessionId) {
        setSessionId(response.session_id);
        localStorage.setItem('healthcare_chat_session_id', response.session_id);
      }

      // Add assistant response
      const assistantMessage: ChatMessageType = {
        role: 'assistant',
        content: response.response,
        timestamp: new Date().toISOString(),
        sources: response.sources.length > 0 ? response.sources : undefined,
      };
      setMessages(prev => [...prev, assistantMessage]);

    } catch (error: any) {
      setError(error.response?.data?.detail || error.message || 'Failed to send message');
      
      // Add error message to chat
      const errorMessage: ChatMessageType = {
        role: 'assistant',
        content: 'I apologize, but I encountered an error processing your request. Please try again.',
        timestamp: new Date().toISOString(),
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleClearChat = async () => {
    if (!sessionId) {
      setMessages([]);
      return;
    }

    try {
      await ApiService.clearSession(sessionId);
      setMessages([]);
      setSessionId(null);
      localStorage.removeItem('healthcare_chat_session_id');
      setError(null);
    } catch (error: any) {
      setError('Failed to clear chat session');
    }
  };

  const handleUploadSuccess = (response: any) => {
    setError(null);
    setShowUpload(false);
    
    // Add a system message about the upload
    const systemMessage: ChatMessageType = {
      role: 'assistant',
      content: `✅ Successfully uploaded and processed "${response.filename}". I can now answer questions based on this document. ${response.pages_processed} pages were processed and added to my knowledge base.`,
      timestamp: new Date().toISOString(),
    };
    setMessages(prev => [...prev, systemMessage]);
  };

  const handleUploadError = (errorMessage: string) => {
    setError(`Upload failed: ${errorMessage}`);
  };

  return (
    <div className="flex flex-col h-screen bg-gray-100">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 px-4 py-3">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-xl font-semibold text-gray-900">Healthcare Chatbot</h1>
            <p className="text-sm text-gray-600">AI-powered medical information assistant</p>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setShowUpload(!showUpload)}
              className="p-2 text-gray-600 hover:text-gray-900 hover:bg-gray-100 rounded-md transition-colors"
              title="Upload PDF"
            >
              <UploadIcon size={20} />
            </button>
            <button
              onClick={handleClearChat}
              className="p-2 text-gray-600 hover:text-gray-900 hover:bg-gray-100 rounded-md transition-colors"
              title="Clear chat"
            >
              <Trash2 size={20} />
            </button>
          </div>
        </div>
      </div>

      {/* Upload section */}
      {showUpload && (
        <div className="bg-white border-b border-gray-200 p-4">
          <div className="mb-3">
            <h3 className="text-sm font-medium text-gray-900 mb-1">Upload Medical Document</h3>
            <p className="text-xs text-gray-600">
              Upload a PDF document to expand the chatbot's knowledge base
            </p>
          </div>
          <FileUpload onUploadSuccess={handleUploadSuccess} onUploadError={handleUploadError} />
        </div>
      )}

      {/* Error banner */}
      {error && (
        <div className="bg-red-50 border-b border-red-200 px-4 py-3">
          <div className="flex items-center gap-2">
            <AlertCircle size={16} className="text-red-500 flex-shrink-0" />
            <p className="text-sm text-red-700">{error}</p>
            <button
              onClick={() => setError(null)}
              className="ml-auto text-red-500 hover:text-red-700"
            >
              ×
            </button>
          </div>
        </div>
      )}

      {/* Messages */}
      <div className="flex-1 overflow-y-auto">
        {messages.length === 0 ? (
          <div className="flex items-center justify-center h-full">
            <div className="text-center max-w-md mx-auto px-4">
              <div className="text-gray-400 mb-4">
                <svg className="w-16 h-16 mx-auto" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M18 10c0 3.866-3.582 7-8 7a8.841 8.841 0 01-4.083-.98L2 17l1.338-3.123C2.493 12.767 2 11.434 2 10c0-3.866 3.582-7 8-7s8 3.134 8 7zM7 9H5v2h2V9zm8 0h-2v2h2V9zM9 9h2v2H9V9z" clipRule="evenodd" />
                </svg>
              </div>
              <h3 className="text-lg font-medium text-gray-900 mb-2">Welcome to Healthcare Chatbot</h3>
              <p className="text-gray-600 mb-4">
                Ask me any health-related questions. I can provide general medical information and guidance.
              </p>
              <div className="text-sm text-gray-500 space-y-1">
                <p>• Upload PDF documents to expand my knowledge</p>
                <p>• Include patient age for more personalized responses</p>
                <p>• Always consult healthcare professionals for serious concerns</p>
              </div>
            </div>
          </div>
        ) : (
          <div className="space-y-0">
            {messages.map((message, index) => (
              <ChatMessage key={index} message={message} />
            ))}
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      {/* Input */}
      <ChatInput
        onSendMessage={handleSendMessage}
        isLoading={isLoading}
      />
    </div>
  );
};

export default Chat;