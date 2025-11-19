import React, { useState, useEffect } from 'react';
import { getDatasets, uploadDataset } from '../services/dataset';
import FileUpload from '../components/FileUpload';
import LoadingSpinner from '../components/LoadingSpinner';

const TrainingDatasets = () => {
  const [datasets, setDatasets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    loadDatasets();
  }, []);

  const loadDatasets = async () => {
    try {
      const data = await getDatasets();
      setDatasets(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleUpload = async (file) => {
    setUploading(true);
    try {
      await uploadDataset(file);
      loadDatasets();
    } catch (err) {
      alert('فشل رفع مجموعة البيانات');
    } finally {
      setUploading(false);
    }
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div className="training-page">
      <h1>مجموعات البيانات</h1>
      
      <div className="upload-section">
        <h2>رفع مجموعة بيانات جديدة</h2>
        <FileUpload onFileUpload={handleUpload} accept=".zip,.tar.gz" />
        {uploading && <LoadingSpinner />}
      </div>

      <div className="datasets-grid">
        {datasets.map(dataset => (
          <div key={dataset.id} className="dataset-card">
            <h3>{dataset.name}</h3>
            <p><strong>النوع:</strong> {dataset.type}</p>
            <p><strong>الحجم:</strong> {dataset.size} عينة</p>
            <p><strong>التاريخ:</strong> {new Date(dataset.created_at).toLocaleDateString('ar')}</p>
          </div>
        ))}
      </div>
    </div>
  );
};

export default TrainingDatasets;
