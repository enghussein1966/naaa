
import api from './api';

export const trainingService = {
    // إنشاء وظيفة تدريب
    async createTrainingJob(jobData) {
        const response = await api.post('/api/training/jobs', jobData);
        return response.data;
    },

    // الحصول على جميع الوظائف
    async getTrainingJobs() {
        const response = await api.get('/api/training/jobs');
        return response.data;
    },

    // الحصول على وظيفة محددة
    async getTrainingJob(jobId) {
        const response = await api.get(`/api/training/jobs/${jobId}`);
        return response.data;
    },

    // بدء التدريب
    async startTraining(jobId) {
        const response = await api.post(`/api/training/jobs/${jobId}/start`);
        return response.data;
    },

    // إيقاف التدريب
    async stopTraining(jobId) {
        const response = await api.post(`/api/training/jobs/${jobId}/stop`);
        return response.data;
    },

    // رفع مجموعة بيانات
    async uploadDataset(file, metadata) {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('metadata', JSON.stringify(metadata));
        const response = await api.post('/api/training/datasets/upload', formData, {
            headers: { 'Content-Type': 'multipart/form-data' }
        });
        return response.data;
    },

    // الحصول على النماذج
    async getModels() {
        const response = await api.get('/api/training/models');
        return response.data;
    },

    // نشر نموذج
    async deployModel(modelId) {
        const response = await api.post(`/api/training/models/${modelId}/deploy`);
        return response.data;
    }
};

export default trainingService;
