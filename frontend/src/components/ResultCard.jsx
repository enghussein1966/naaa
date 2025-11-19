import React from 'react';
import './ResultCard.css';

const ResultCard = ({ title, data, type = 'info' }) => {
  return (
    <div className={`result-card ${type}`}>
      <h3>{title}</h3>
      <div className="result-content">
        {Object.entries(data).map(([key, value]) => (
          <div key={key} className="result-item">
            <span className="result-label">{key}:</span>
            <span className="result-value">{value}</span>
          </div>
        ))}
      </div>
    </div>
  );
};

export default ResultCard;
