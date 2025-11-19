import React, { useState } from 'react';
import FileUpload from '../components/FileUpload';
import LoadingSpinner from '../components/LoadingSpinner';
import { analyzeMRI } from '../services/analysis';

const MRIAnalysis = () => {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleFileUpload = async (file) => {
    setLoading(true);
    setError('');
    try {
      const data = await analyzeMRI(file);
      setResult(data);
    } catch (err) {
      setError(err.message || 'فشل التحليل');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="analysis-page">
      <h1>تحليل الرنين المغناطيسي (MRI)</h1>
      <FileUpload onFileSelect={handleFileUpload} accept="image/*,.dcm" />
      
      {loading && <LoadingSpinner />}
      {error && <div className="error">{error}</div>}
      
      {result && (
        <div className="result-card">
          <h2>نتائج التحليل</h2>
          <div className="result-details">
            <p><strong>التشخيص:</strong> {result.diagnosis}</p>
            <p><strong>الثقة:</strong> {(result.confidence * 100).toFixed(2)}%</p>
            <p><strong>التوصيات:</strong> {result.recommendations}</p>
          </div>
          {result.tumor_detected && (
            <div className="tumor-info">
              <h3>معلومات الورم</h3>
              <p><strong>الحجم:</strong> {result.tumor_volume} cm³</p>
              <p><strong>الموقع:</strong> {result.tumor_location}</p>
              <p><strong>الخطورة:</strong> {result.severity}</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default MRIAnalysis;
