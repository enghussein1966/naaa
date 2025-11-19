import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { register, registerWithOAuth, registerWithPhone } from '../services/auth';
import './Register.css';

const Register = () => {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    password: '',
    confirmPassword: '',
    phone: '',
    country: 'IQ'
  });
  const [method, setMethod] = useState('email'); // email, oauth, phone
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleEmailRegister = async (e) => {
    e.preventDefault();
    if (formData.password !== formData.confirmPassword) {
      setError('كلمات المرور غير متطابقة');
      return;
    }
    setLoading(true);
    setError('');
    try {
      await register(formData.name, formData.email, formData.password);
      navigate('/login');
    } catch (err) {
      setError(err.response?.data?.detail || 'فشل التسجيل');
    } finally {
      setLoading(false);
    }
  };

  const handleOAuthRegister = (provider) => {
    window.location.href = `http://localhost:8000/api/auth/oauth/${provider}`;
  };

  return (
    <div className="register-container">
      <div className="register-card">
        <h2>إنشاء حساب جديد</h2>
        
        <div className="register-methods">
          <button onClick={() => setMethod('email')} className={method === 'email' ? 'active' : ''}>
            البريد الإلكتروني
          </button>
          <button onClick={() => setMethod('oauth')} className={method === 'oauth' ? 'active' : ''}>
            OAuth
          </button>
          <button onClick={() => setMethod('phone')} className={method === 'phone' ? 'active' : ''}>
            رقم الهاتف
          </button>
        </div>

        {method === 'email' && (
          <form onSubmit={handleEmailRegister}>
            <input
              type="text"
              name="name"
              placeholder="الاسم الكامل"
              value={formData.name}
              onChange={handleChange}
              required
            />
            <input
              type="email"
              name="email"
              placeholder="البريد الإلكتروني"
              value={formData.email}
              onChange={handleChange}
              required
            />
            <input
              type="password"
              name="password"
              placeholder="كلمة المرور"
              value={formData.password}
              onChange={handleChange}
              required
            />
            <input
              type="password"
              name="confirmPassword"
              placeholder="تأكيد كلمة المرور"
              value={formData.confirmPassword}
              onChange={handleChange}
              required
            />
            {error && <div className="error">{error}</div>}
            <button type="submit" disabled={loading}>
              {loading ? 'جاري التسجيل...' : 'تسجيل'}
            </button>
          </form>
        )}

        {method === 'oauth' && (
          <div className="oauth-buttons">
            <button onClick={() => handleOAuthRegister('gmail')} className="oauth-btn gmail">
              <i className="fab fa-google"></i> التسجيل بواسطة Gmail
            </button>
            <button onClick={() => handleOAuthRegister('yahoo')} className="oauth-btn yahoo">
              <i className="fab fa-yahoo"></i> التسجيل بواسطة Yahoo
            </button>
            <button onClick={() => handleOAuthRegister('github')} className="oauth-btn github">
              <i className="fab fa-github"></i> التسجيل بواسطة GitHub
            </button>
          </div>
        )}

        {method === 'phone' && (
          <form onSubmit={(e) => { e.preventDefault(); /* TODO: Implement */ }}>
            <select name="country" value={formData.country} onChange={handleChange}>
              <option value="IQ">🇮🇶 العراق (+964)</option>
              <option value="SA">🇸🇦 السعودية (+966)</option>
              <option value="AE">🇦🇪 الإمارات (+971)</option>
              <option value="EG">🇪🇬 مصر (+20)</option>
            </select>
            <input
              type="tel"
              name="phone"
              placeholder="رقم الهاتف"
              value={formData.phone}
              onChange={handleChange}
              required
            />
            <button type="submit" disabled={loading}>
              إرسال رمز التحقق
            </button>
          </form>
        )}

        <div className="register-footer">
          لديك حساب؟ <Link to="/login">تسجيل الدخول</Link>
        </div>
      </div>
    </div>
  );
};

export default Register;
