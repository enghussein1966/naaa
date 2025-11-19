import React, { useState } from 'react';
import FileUpload from '../components/FileUpload';
import LoadingSpinner from '../components/LoadingSpinner';
import { analyzeCT } from '../services/analysis';

const CTAnalysis = () => {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleFileUpload = async (file) => {
    setLoading(true);
    setError('');
    try {
      const data = await analyzeCT(file);
      setResult(data);
    } catch (err) {
      setError(err.message || 'فشل التحليل');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="analysis-page">
      <h1>تحليل الأشعة المقطعية (CT)</h1>
      <FileUpload onFileUpload={handleFileUpload} accept="image/*,.dcm" />
      
      {loading && <LoadingSpinner />}
      {error && <div className="error">{error}</div>}
      
      {result && (
        <div className="result-card">
          <h2>نتائج التحليل</h2>
          <div className="result-details">
            <p><strong>الحالة:</strong> {result.condition}</p>
            <p><strong>الثقة:</strong> {(result.confidence * 100).toFixed(2)}%</p>
            {result.nodules_detected && (
              <div className="nodules-info">
                <h3>العقيدات المكتشفة</h3>
                <p><strong>العدد:</strong> {result.nodule_count}</p>
                <p><strong>أكبر حجم:</strong> {result.max_nodule_size} mm</p>
                <p><strong>خطر الخبث:</strong> {result.malignancy_risk}</p>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default CTAnalysis;
