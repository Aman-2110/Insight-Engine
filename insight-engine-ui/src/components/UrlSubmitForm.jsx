import React, { useState } from 'react';
import { TextField, Button } from '@mui/material';

function UrlSubmitForm({ onSubmit, isLoading }) {
  const [url, setUrl] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (url) {
      onSubmit(url);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="flex flex-col sm:flex-row gap-4">
      <TextField
        label="Enter Article URL"
        variant="outlined"
        fullWidth
        value={url}
        onChange={(e) => setUrl(e.target.value)}
        disabled={isLoading}
        InputProps={{
          className: "text-white rounded-xl border-gray-700",
        }}
      />
      <Button
        type="submit"
        variant="contained"
        disabled={isLoading}
        className="h-14 bg-gradient-to-r from-purple-500 to-pink-500 hover:shadow-xl hover:scale-105 transition-all rounded-xl px-8"
      >
        Analyze
      </Button>
    </form>
  );
}

export default UrlSubmitForm;