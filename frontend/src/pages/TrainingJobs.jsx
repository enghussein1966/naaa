import React, { useState, useEffect } from 'react';
import { getTrainingJobs, createTrainingJob, startTrainingJob, stopTrainingJob } from '../services/training';
import LoadingSpinner from '../components/LoadingSpinner';

const TrainingJobs = () => {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showCreate, setShowCreate] = useState(false);
  const [newJob, setNewJob] = useState({
    name: '',
    model_type: 'classification',
    dataset_id: ''
  });

  useEffect(() => {
    loadJobs();
  }, []);

  const loadJobs = async () => {
    try {
      const data = await getTrainingJobs();
      setJobs(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await createTrainingJob(newJob);
      setShowCreate(false);
      loadJobs();
    } catch (err) {
      alert('فشل إنشاء الوظيفة');
    }
  };

  const handleStart = async (jobId) => {
    try {
      await startTrainingJob(jobId);
      loadJobs();
    } catch (err) {
      alert('فشل بدء التدريب');
    }
  };

  const handleStop = async (jobId) => {
    try {
      await stopTrainingJob(jobId);
      loadJobs();
    } catch (err) {
      alert('فشل إيقاف التدريب');
    }
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div className="training-page">
      <div className="page-header">
        <h1>وظائف التدريب</h1>
        <button onClick={() => setShowCreate(true)} className="btn-primary">
          + إنشاء وظيفة جديدة
        </button>
      </div>

      {showCreate && (
        <div className="modal">
          <div className="modal-content">
            <h2>إنشاء وظيفة تدريب</h2>
            <form onSubmit={handleCreate}>
              <input
                type="text"
                placeholder="اسم الوظيفة"
                value={newJob.name}
                onChange={(e) => setNewJob({...newJob, name: e.target.value})}
                required
              />
              <select
                value={newJob.model_type}
                onChange={(e) => setNewJob({...newJob, model_type: e.target.value})}
              >
                <option value="classification">تصنيف</option>
                <option value="segmentation">تجزئة</option>
                <option value="detection">كشف</option>
              </select>
              <input
                type="number"
                placeholder="معرف مجموعة البيانات"
                value={newJob.dataset_id}
                onChange={(e) => setNewJob({...newJob, dataset_id: e.target.value})}
                required
              />
              <div className="modal-actions">
                <button type="submit">إنشاء</button>
                <button type="button" onClick={() => setShowCreate(false)}>إلغاء</button>
              </div>
            </form>
          </div>
        </div>
      )}

      <div className="jobs-grid">
        {jobs.map(job => (
          <div key={job.id} className="job-card">
            <h3>{job.name}</h3>
            <p><strong>النوع:</strong> {job.model_type}</p>
            <p><strong>الحالة:</strong> <span className={`status ${job.status}`}>{job.status}</span></p>
            {job.progress && <p><strong>التقدم:</strong> {job.progress}%</p>}
            <div className="job-actions">
              {job.status === 'pending' && (
                <button onClick={() => handleStart(job.id)}>بدء</button>
              )}
              {job.status === 'running' && (
                <button onClick={() => handleStop(job.id)} className="btn-danger">إيقاف</button>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default TrainingJobs;
