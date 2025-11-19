import React, { useState, useEffect } from 'react';
import { getModels, deployModel, undeployModel } from '../services/model';
import LoadingSpinner from '../components/LoadingSpinner';

const TrainingModels = () => {
  const [models, setModels] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadModels();
  }, []);

  const loadModels = async () => {
    try {
      const data = await getModels();
      setModels(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleDeploy = async (modelId) => {
    try {
      await deployModel(modelId);
      loadModels();
    } catch (err) {
      alert('فشل نشر النموذج');
    }
  };

  const handleUndeploy = async (modelId) => {
    try {
      await undeployModel(modelId);
      loadModels();
    } catch (err) {
      alert('فشل إلغاء نشر النموذج');
    }
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div className="training-page">
      <h1>النماذج المدربة</h1>
      
      <div className="models-grid">
        {models.map(model => (
          <div key={model.id} className="model-card">
            <h3>{model.name}</h3>
            <p><strong>النوع:</strong> {model.type}</p>
            <p><strong>الدقة:</strong> {(model.accuracy * 100).toFixed(2)}%</p>
            <p><strong>الحالة:</strong> <span className={`status ${model.status}`}>{model.status}</span></p>
            <div className="model-actions">
              {!model.is_deployed ? (
                <button onClick={() => handleDeploy(model.id)} className="btn-primary">
                  نشر
                </button>
              ) : (
                <button onClick={() => handleUndeploy(model.id)} className="btn-danger">
                  إلغاء النشر
                </button>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default TrainingModels;
