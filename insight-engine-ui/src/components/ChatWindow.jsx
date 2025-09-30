import React, { useState, useEffect, useRef } from 'react';
import { TextField, Button, Paper, Typography } from '@mui/material';

function ChatWindow({ messages, onSendMessage, isLoading }) {
  const [input, setInput] = useState('');
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(scrollToBottom, [messages]);

  const handleSend = () => {
    if (input.trim()) {
      onSendMessage(input);
      setInput('');
    }
  };

  return (
    <div className="flex flex-col h-[60vh]">
      <Paper
        variant="outlined"
        className="flex-grow p-4 overflow-y-auto bg-gray-900/60 backdrop-blur-lg rounded-xl border border-gray-700 shadow-inner"
      >
        {messages.map((msg, index) => (
          <div
            key={index}
            className={`mb-4 flex ${msg.sender === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <Paper
              elevation={4}
              className={`p-3 max-w-lg rounded-2xl shadow-md transition-all ${msg.sender === 'user'
                  ? 'bg-gradient-to-r from-cyan-500 to-blue-500 text-white'
                  : 'bg-gray-800 text-gray-100 border border-gray-700'
                }`}
            >
              <Typography variant="body1" className="leading-relaxed">
                {msg.text}
              </Typography>
            </Paper>
          </div>
        ))}
        <div ref={messagesEndRef} />
      </Paper>

      <div className="p-4 flex gap-3 border-t border-gray-700 border-b-2 border-x-2 rounded-b-xl">
        <TextField
          label="Ask a question..."
          variant="outlined"
          fullWidth
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && handleSend()}
          InputProps={{
            className: "rounded-xl",
          }}
        />
        <Button
          variant="contained"
          onClick={handleSend}
          disabled={isLoading}
          className="bg-gradient-to-r from-cyan-500 to-blue-600 hover:shadow-lg hover:scale-105 transition-all rounded-xl px-6"
        >
          Send
        </Button>
      </div>
    </div>
  );
}

export default ChatWindow;