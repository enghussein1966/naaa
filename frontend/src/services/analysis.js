
import api from './api';

export const analysisService = {
    // تحليل الأشعة السينية
    async analyzeXRay(imageFile) {
        const formData = new FormData();
        formData.append('image', imageFile);
        const response = await api.post('/api/imaging/xray/analyze', formData, {
            headers: { 'Content-Type': 'multipart/form-data' }
        });
        return response.data;
    },

    // تحليل MRI
    async analyzeMRI(imageFile) {
        const formData = new FormData();
        formData.append('image', imageFile);
        const response = await api.post('/api/imaging/mri/analyze', formData, {
            headers: { 'Content-Type': 'multipart/form-data' }
        });
        return response.data;
    },

    // تحليل CT
    async analyzeCT(imageFile) {
        const formData = new FormData();
        formData.append('image', imageFile);
        const response = await api.post('/api/imaging/ct/analyze', formData, {
            headers: { 'Content-Type': 'multipart/form-data' }
        });
        return response.data;
    },

    // تحليل ECG
    async analyzeECG(signalData) {
        const response = await api.post('/api/biosignals/ecg/analyze', { signal: signalData });
        return response.data;
    },

    // تحليل التحاليل المختبرية
    async analyzeLab(labData) {
        const response = await api.post('/api/lab/analyze', labData);
        return response.data;
    },

    // الحصول على التاريخ
    async getHistory(analysisType) {
        const response = await api.get(`/api/analysis/history/${analysisType}`);
        return response.data;
    }
};

export default analysisService;
