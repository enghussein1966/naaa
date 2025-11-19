import React, { useState } from 'react';
import FileUpload from '../components/FileUpload';
import LoadingSpinner from '../components/LoadingSpinner';
import { analyzeUltrasound } from '../services/analysis';

const UltrasoundAnalysis = () => {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleFileUpload = async (file) => {
    setLoading(true);
    setError('');
    try {
      const data = await analyzeUltrasound(file);
      setResult(data);
    } catch (err) {
      setError(err.message || 'فشل التحليل');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="analysis-page">
      <h1>تحليل الموجات فوق الصوتية</h1>
      <FileUpload onFileUpload={handleFileUpload} accept="image/*,video/*" />
      
      {loading && <LoadingSpinner />}
      {error && <div className="error">{error}</div>}
      
      {result && (
        <div className="result-card">
          <h2>نتائج التحليل</h2>
          <div className="result-details">
            <p><strong>العضو:</strong> {result.organ}</p>
            <p><strong>الحالة:</strong> {result.condition}</p>
            <p><strong>الثقة:</strong> {(result.confidence * 100).toFixed(2)}%</p>
            <p><strong>التوصيات:</strong> {result.recommendations}</p>
          </div>
        </div>
      )}
    </div>
  );
};

export default UltrasoundAnalysis;
