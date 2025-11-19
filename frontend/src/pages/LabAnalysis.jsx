import React, { useState } from 'react';
import FileUpload from '../components/FileUpload';
import LoadingSpinner from '../components/LoadingSpinner';
import { analyzeLabTest } from '../services/analysis';

const LabAnalysis = () => {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [testType, setTestType] = useState('cbc');

  const handleFileUpload = async (file) => {
    setLoading(true);
    setError('');
    try {
      const data = await analyzeLabTest(file, testType);
      setResult(data);
    } catch (err) {
      setError(err.message || 'فشل التحليل');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="analysis-page">
      <h1>تحليل التحاليل المختبرية</h1>
      
      <div className="test-type-selector">
        <select value={testType} onChange={(e) => setTestType(e.target.value)}>
          <option value="cbc">تحليل الدم الشامل (CBC)</option>
          <option value="liver">وظائف الكبد</option>
          <option value="kidney">وظائف الكلى</option>
          <option value="lipid">الدهون</option>
        </select>
      </div>

      <FileUpload onFileUpload={handleFileUpload} accept=".pdf,.csv,.txt" />
      
      {loading && <LoadingSpinner />}
      {error && <div className="error">{error}</div>}
      
      {result && (
        <div className="result-card">
          <h2>نتائج التحليل</h2>
          <table className="results-table">
            <thead>
              <tr>
                <th>المؤشر</th>
                <th>القيمة</th>
                <th>المعدل الطبيعي</th>
                <th>الحالة</th>
              </tr>
            </thead>
            <tbody>
              {result.parameters && result.parameters.map((param, idx) => (
                <tr key={idx} className={param.status}>
                  <td>{param.name}</td>
                  <td>{param.value}</td>
                  <td>{param.normal_range}</td>
                  <td>{param.status}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <div className="interpretation">
            <h3>التفسير</h3>
            <p>{result.interpretation}</p>
          </div>
        </div>
      )}
    </div>
  );
};

export default LabAnalysis;
