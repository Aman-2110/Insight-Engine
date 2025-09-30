import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { Container, Paper, Typography, CircularProgress } from '@mui/material';
import UrlSubmitForm from './components/UrlSubmitForm';
import ChatWindow from './components/ChatWindow';

// --- IMPORTANT: Replace with your deployed API Gateway URL ---
const API_BASE_URL = 'http://localhost:8000';

function App() {
  const [jobId, setJobId] = useState('');
  const [jobStatus, setJobStatus] = useState('');
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  // Polling interval reference
  const intervalRef = useRef(null);

  // Effect to poll for job status
  useEffect(() => {
    const checkStatus = async () => {
      if (jobId && jobStatus !== 'DONE' && jobStatus !== 'FAILED_ANALYSIS') {
        try {
          const response = await axios.get(`${API_BASE_URL}/status/${jobId}`);
          setJobStatus(response.data.status);
          if (response.data.status === 'DONE') {
            clearInterval(intervalRef.current);
            setMessages([{ sender: 'ai', text: 'Document processed! You can now ask questions.' }]);
          }
        } catch (err) {
          setError('Failed to get job status.');
          clearInterval(intervalRef.current);
        }
      }
    };

    if (jobId) {
      intervalRef.current = setInterval(checkStatus, 500); // Poll every 3 seconds
    }

    return () => clearInterval(intervalRef.current); // Cleanup on component unmount
  }, [jobId, jobStatus]);


  const handleUrlSubmit = async (url) => {
    setIsLoading(true);
    setError('');
    setJobId('');
    setJobStatus('');
    setMessages([]);

    try {
      const response = await axios.post(`${API_BASE_URL}/submit-url`, { url });
      setJobId(response.data.job_id);
      setJobStatus('PENDING');
    } catch (err) {
      setError('Failed to submit URL. Please check the URL and try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSendMessage = async (messageText) => {
    const newUserMessage = { sender: 'user', text: messageText };
    setMessages(prev => [...prev, newUserMessage]);
    setIsLoading(true);

    try {
      const response = await axios.post(`${API_BASE_URL}/chat/${jobId}`, {
        question: messageText,
      });
      const aiMessage = { sender: 'ai', text: response.data.answer.content };
      setMessages(prev => [...prev, aiMessage]);
    } catch (err) {
      setError('Failed to get a response from the AI.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="bg-gray-100 min-h-screen flex items-center justify-center p-4">
      <Container maxWidth="md">
        <Paper
          elevation={6}
          className="p-8 rounded-2xl bg-gradient-to-br from-gray-900 via-gray-800 to-black text-white shadow-2xl border border-gray-700"
        >
          <Typography
            variant="h4"
            component="h1"
            className="text-center !mb-6 font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 to-blue-500"
          >
            ⚡ Insight Engine
          </Typography>

          {jobStatus !== 'DONE' ? (
            <div>
              <UrlSubmitForm onSubmit={handleUrlSubmit} isLoading={isLoading} />
              {jobId && (
                <div className="mt-6 text-center">
                  <CircularProgress size={28} thickness={4} className="text-cyan-400" />
                  <Typography variant="body1" className="inline-block ml-3 text-cyan-300">
                    Processing... <span className="font-semibold">{jobStatus}</span>
                  </Typography>
                </div>
              )}
            </div>
          ) : (
            <ChatWindow messages={messages} onSendMessage={handleSendMessage} isLoading={isLoading} />
          )}

          {error && (
            <Typography color="error" className="text-center mt-4 font-semibold text-red-400">
              {error}
            </Typography>
          )}
        </Paper>
      </Container>
    </div>
  );
}

export default App;