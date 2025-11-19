
import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { authService } from '../services/auth';
import './Login.css';

const Login = () => {
    const navigate = useNavigate();
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setLoading(true);

        try {
            await authService.login(email, password);
            navigate('/dashboard');
        } catch (err) {
            setError(err.response?.data?.message || 'فشل تسجيل الدخول');
        } finally {
            setLoading(false);
        }
    };

    const handleOAuthLogin = (provider) => {
        authService.loginWithOAuth(provider);
    };

    return (
        <div className="login-page">
            <div className="login-container">
                <h1>🏥 Medical AI System</h1>
                <h2>تسجيل الدخول</h2>

                {error && <div className="error-message">{error}</div>}

                <form onSubmit={handleSubmit}>
                    <div className="form-group">
                        <label>البريد الإلكتروني</label>
                        <input
                            type="email"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            required
                        />
                    </div>

                    <div className="form-group">
                        <label>كلمة المرور</label>
                        <input
                            type="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            required
                        />
                    </div>

                    <button type="submit" disabled={loading}>
                        {loading ? 'جاري التسجيل...' : 'تسجيل دخول'}
                    </button>
                </form>

                <div className="oauth-buttons">
                    <button onClick={() => handleOAuthLogin('google')}>
                        تسجيل دخول بـ Gmail
                    </button>
                    <button onClick={() => handleOAuthLogin('yahoo')}>
                        تسجيل دخول بـ Yahoo
                    </button>
                    <button onClick={() => handleOAuthLogin('github')}>
                        تسجيل دخول بـ GitHub
                    </button>
                </div>

                <div className="register-link">
                    <a href="/register">إنشاء حساب جديد</a>
                </div>
            </div>
        </div>
    );
};

export default Login;
