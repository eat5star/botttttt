import React, { useEffect, useState } from 'react';
import Chat from './components/Chat';
import ApiService from './services/api';
import { AlertCircle, WifiOff } from 'lucide-react';
import './App.css';

function App() {
  const [isOnline, setIsOnline] = useState(true);
  const [apiStatus, setApiStatus] = useState<'checking' | 'online' | 'offline'>('checking');

  useEffect(() => {
    // Check API health on app start
    checkApiHealth();
    
    // Set up online/offline detection
    const handleOnline = () => setIsOnline(true);
    const handleOffline = () => setIsOnline(false);
    
    window.addEventListener('online', handleOnline);
    window.addEventListener('offline', handleOffline);
    
    // Periodic health check
    const healthCheckInterval = setInterval(checkApiHealth, 30000); // Every 30 seconds
    
    return () => {
      window.removeEventListener('online', handleOnline);
      window.removeEventListener('offline', handleOffline);
      clearInterval(healthCheckInterval);
    };
  }, []);

  const checkApiHealth = async () => {
    try {
      await ApiService.healthCheck();
      setApiStatus('online');
    } catch (error) {
      console.error('API health check failed:', error);
      setApiStatus('offline');
    }
  };

  const getStatusIndicator = () => {
    if (!isOnline) {
      return (
        <div className="flex items-center gap-2 px-3 py-2 bg-red-100 text-red-800 text-sm">
          <WifiOff size={16} />
          <span>No internet connection</span>
        </div>
      );
    }
    
    if (apiStatus === 'offline') {
      return (
        <div className="flex items-center gap-2 px-3 py-2 bg-red-100 text-red-800 text-sm">
          <AlertCircle size={16} />
          <span>API service unavailable</span>
        </div>
      );
    }
    
    if (apiStatus === 'checking') {
      return (
        <div className="flex items-center gap-2 px-3 py-2 bg-yellow-100 text-yellow-800 text-sm">
          <div className="animate-spin rounded-full h-4 w-4 border-2 border-yellow-600 border-t-transparent"></div>
          <span>Connecting...</span>
        </div>
      );
    }
    
    return null;
  };

  return (
    <div className="App h-screen flex flex-col">
      {/* Status indicator */}
      {getStatusIndicator()}
      
      {/* Main chat interface */}
      <div className="flex-1 flex flex-col">
        <Chat />
      </div>
    </div>
  );
}

export default App;