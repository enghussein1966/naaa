import React from 'react';
import './LoadingSpinner.css';

const LoadingSpinner = ({ text = 'جاري التحميل...' }) => {
  return (
    <div className="loading-spinner-container">
      <div className="spinner"></div>
      <p>{text}</p>
    </div>
  );
};

export default LoadingSpinner;
