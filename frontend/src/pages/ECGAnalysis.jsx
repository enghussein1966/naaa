import React, { useState } from 'react';
import FileUpload from '../components/FileUpload';
import LoadingSpinner from '../components/LoadingSpinner';
import { analyzeECG } from '../services/analysis';

const ECGAnalysis = () => {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleFileUpload = async (file) => {
    setLoading(true);
    setError('');
    try {
      const data = await analyzeECG(file);
      setResult(data);
    } catch (err) {
      setError(err.message || 'فشل التحليل');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="analysis-page">
      <h1>تحليل تخطيط القلب (ECG)</h1>
      <FileUpload onFileUpload={handleFileUpload} accept=".csv,.txt,.dat" />
      
      {loading && <LoadingSpinner />}
      {error && <div className="error">{error}</div>}
      
      {result && (
        <div className="result-card">
          <h2>نتائج التحليل</h2>
          <div className="result-details">
            <p><strong>معدل القلب:</strong> {result.heart_rate} نبضة/دقيقة</p>
            <p><strong>الإيقاع:</strong> {result.rhythm}</p>
            <p><strong>الحالة:</strong> {result.condition}</p>
            {result.arrhythmia_detected && (
              <div className="arrhythmia-info alert">
                <h3>⚠️ اضطراب في النظم</h3>
                <p><strong>النوع:</strong> {result.arrhythmia_type}</p>
                <p><strong>الخطورة:</strong> {result.severity}</p>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default ECGAnalysis;
