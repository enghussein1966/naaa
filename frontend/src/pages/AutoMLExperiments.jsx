import React, { useState, useEffect } from 'react';
import { getExperiments, createExperiment } from '../services/training';
import LoadingSpinner from '../components/LoadingSpinner';

const AutoMLExperiments = () => {
  const [experiments, setExperiments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);

  useEffect(() => {
    loadExperiments();
  }, []);

  const loadExperiments = async () => {
    try {
      const data = await getExperiments();
      setExperiments(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div className="training-page">
      <div className="page-header">
        <h1>تجارب AutoML</h1>
        <button onClick={() => setShowCreate(true)} className="btn-primary">
          + تجربة جديدة
        </button>
      </div>

      <div className="experiments-grid">
        {experiments.map(exp => (
          <div key={exp.id} className="experiment-card">
            <h3>{exp.name}</h3>
            <p><strong>الهدف:</strong> {exp.objective}</p>
            <p><strong>التجارب:</strong> {exp.trials_count}</p>
            <p><strong>أفضل دقة:</strong> {(exp.best_accuracy * 100).toFixed(2)}%</p>
            <p><strong>الحالة:</strong> <span className={`status ${exp.status}`}>{exp.status}</span></p>
          </div>
        ))}
      </div>
    </div>
  );
};

export default AutoMLExperiments;
