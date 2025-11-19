
import api from './api';

export const authService = {
    // تسجيل دخول عادي
    async login(email, password) {
        const response = await api.post('/api/auth/login', { email, password });
        if (response.data.token) {
            localStorage.setItem('token', response.data.token);
            localStorage.setItem('user', JSON.stringify(response.data.user));
        }
        return response.data;
    },

    // تسجيل جديد
    async register(userData) {
        const response = await api.post('/api/auth/register', userData);
        return response.data;
    },

    // تسجيل دخول بـ OAuth
    async loginWithOAuth(provider) {
        const response = await api.get(`/api/auth/oauth/${provider}/authorize`);
        window.location.href = response.data.authorization_url;
    },

    // تسجيل دخول برقم الهاتف
    async sendOTP(phoneNumber, countryCode) {
        const response = await api.post('/api/auth/phone/send-otp', {
            phone_number: phoneNumber,
            country_code: countryCode
        });
        return response.data;
    },

    async verifyOTP(phoneNumber, otp) {
        const response = await api.post('/api/auth/phone/verify-otp', {
            phone_number: phoneNumber,
            otp_code: otp
        });
        if (response.data.token) {
            localStorage.setItem('token', response.data.token);
            localStorage.setItem('user', JSON.stringify(response.data.user));
        }
        return response.data;
    },

    // تسجيل خروج
    logout() {
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        window.location.href = '/login';
    },

    // الحصول على المستخدم الحالي
    getCurrentUser() {
        const userStr = localStorage.getItem('user');
        return userStr ? JSON.parse(userStr) : null;
    },

    // التحقق من تسجيل الدخول
    isAuthenticated() {
        return !!localStorage.getItem('token');
    }
};

export default authService;
