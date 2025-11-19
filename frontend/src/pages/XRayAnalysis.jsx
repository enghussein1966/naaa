
import React, { useState } from 'react';
import Navbar from '../components/Navbar';
import FileUpload from '../components/FileUpload';
import LoadingSpinner from '../components/LoadingSpinner';
import { analysisService } from '../services/analysis';
import './XRayAnalysis.css';

const XRayAnalysis = () => {
    const [file, setFile] = useState(null);
    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const handleAnalyze = async () => {
        if (!file) {
            setError('الرجاء اختيار ملف');
            return;
        }

        setLoading(true);
        setError('');

        try {
            const response = await analysisService.analyzeXRay(file);
            setResult(response);
        } catch (err) {
            setError(err.response?.data?.message || 'فشل التحليل');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="xray-analysis-page">
            <Navbar />
            <div className="analysis-container">
                <h1>🔬 تحليل الأشعة السينية</h1>

                <FileUpload
                    onFileSelect={setFile}
                    accept="image/*"
                    label="اختر صورة أشعة سينية"
                />

                {error && <div className="error-message">{error}</div>}

                <button
                    onClick={handleAnalyze}
                    disabled={!file || loading}
                    className="analyze-button"
                >
                    {loading ? 'جاري التحليل...' : 'تحليل'}
                </button>

                {loading && <LoadingSpinner message="جاري تحليل الصورة..." />}

                {result && (
                    <div className="result-container">
                        <h2>نتيجة التحليل</h2>
                        <div className="result-card">
                            <p><strong>التشخيص:</strong> {result.diagnosis}</p>
                            <p><strong>الدقة:</strong> {(result.confidence * 100).toFixed(2)}%</p>
                            <p><strong>التوصيات:</strong> {result.recommendations}</p>
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
};

export default XRayAnalysis;
