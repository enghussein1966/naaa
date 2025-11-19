import React, { useState } from 'react';
import FileUpload from '../components/FileUpload';
import LoadingSpinner from '../components/LoadingSpinner';
import { analyzeEEG } from '../services/analysis';

const EEGAnalysis = () => {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleFileUpload = async (file) => {
    setLoading(true);
    setError('');
    try {
      const data = await analyzeEEG(file);
      setResult(data);
    } catch (err) {
      setError(err.message || 'فشل التحليل');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="analysis-page">
      <h1>تحليل تخطيط الدماغ (EEG)</h1>
      <FileUpload onFileUpload={handleFileUpload} accept=".csv,.edf,.txt" />
      
      {loading && <LoadingSpinner />}
      {error && <div className="error">{error}</div>}
      
      {result && (
        <div className="result-card">
          <h2>نتائج التحليل</h2>
          <div className="result-details">
            <p><strong>النشاط:</strong> {result.activity_type}</p>
            <p><strong>الحالة:</strong> {result.condition}</p>
            {result.seizure_detected && (
              <div className="seizure-info alert">
                <h3>⚠️ نوبة مكتشفة</h3>
                <p><strong>النوع:</strong> {result.seizure_type}</p>
                <p><strong>الثقة:</strong> {(result.confidence * 100).toFixed(2)}%</p>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default EEGAnalysis;
