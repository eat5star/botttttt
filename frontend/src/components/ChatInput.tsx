import React, { useState, useRef } from 'react';
import { Send, Loader2 } from 'lucide-react';

interface ChatInputProps {
  onSendMessage: (message: string, patientAge?: number) => void;
  isLoading: boolean;
  disabled?: boolean;
}

const ChatInput: React.FC<ChatInputProps> = ({ onSendMessage, isLoading, disabled = false }) => {
  const [message, setMessage] = useState('');
  const [patientAge, setPatientAge] = useState<string>('');
  const [showAgeInput, setShowAgeInput] = useState(false);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!message.trim() || isLoading || disabled) return;
    
    const age = patientAge ? parseInt(patientAge, 10) : undefined;
    onSendMessage(message.trim(), age);
    setMessage('');
    
    // Reset textarea height
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const handleTextareaChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setMessage(e.target.value);
    
    // Auto-resize textarea
    const textarea = e.target;
    textarea.style.height = 'auto';
    textarea.style.height = `${Math.min(textarea.scrollHeight, 120)}px`;
  };

  const handleAgeChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value;
    if (value === '' || (/^\d+$/.test(value) && parseInt(value) <= 150)) {
      setPatientAge(value);
    }
  };

  return (
    <div className="border-t border-gray-200 bg-white p-4">
      {/* Age input toggle */}
      <div className="mb-3">
        <button
          type="button"
          onClick={() => setShowAgeInput(!showAgeInput)}
          className="text-sm text-blue-600 hover:text-blue-800 underline"
        >
          {showAgeInput ? 'Hide' : 'Add'} patient age (optional)
        </button>
      </div>

      {/* Age input */}
      {showAgeInput && (
        <div className="mb-3">
          <label htmlFor="patient-age" className="block text-sm font-medium text-gray-700 mb-1">
            Patient Age
          </label>
          <input
            id="patient-age"
            type="number"
            min="0"
            max="150"
            value={patientAge}
            onChange={handleAgeChange}
            placeholder="Enter age (0-150)"
            className="w-32 px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          />
        </div>
      )}

      {/* Message input form */}
      <form onSubmit={handleSubmit} className="flex gap-3">
        <div className="flex-1">
          <textarea
            ref={textareaRef}
            value={message}
            onChange={handleTextareaChange}
            onKeyPress={handleKeyPress}
            placeholder="Ask a health-related question..."
            disabled={disabled || isLoading}
            className="w-full px-4 py-3 border border-gray-300 rounded-lg shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 resize-none min-h-[48px] max-h-[120px]"
            rows={1}
          />
        </div>
        
        <button
          type="submit"
          disabled={!message.trim() || isLoading || disabled}
          className="flex-shrink-0 px-4 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          {isLoading ? (
            <Loader2 size={20} className="animate-spin" />
          ) : (
            <Send size={20} />
          )}
        </button>
      </form>

      {/* Disclaimer */}
      <div className="mt-3 text-xs text-gray-500 text-center">
        This chatbot provides general health information only and should not replace professional medical advice.
      </div>
    </div>
  );
};

export default ChatInput;