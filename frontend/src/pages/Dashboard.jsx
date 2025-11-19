
import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import Navbar from '../components/Navbar';
import api from '../services/api';
import './Dashboard.css';

const Dashboard = () => {
    const [stats, setStats] = useState({
        totalAnalyses: 0,
        trainingJobs: 0,
        models: 0,
        messages: 0
    });

    useEffect(() => {
        // جلب الإحصائيات
        const fetchStats = async () => {
            try {
                const response = await api.get('/api/dashboard/stats');
                setStats(response.data);
            } catch (error) {
                console.error('Error fetching stats:', error);
            }
        };

        fetchStats();
    }, []);

    return (
        <div className="dashboard-page">
            <Navbar />
            <div className="dashboard-container">
                <h1>لوحة التحكم</h1>

                <div className="stats-grid">
                    <div className="stat-card">
                        <h3>التحليلات</h3>
                        <p className="stat-number">{stats.totalAnalyses}</p>
                    </div>
                    <div className="stat-card">
                        <h3>وظائف التدريب</h3>
                        <p className="stat-number">{stats.trainingJobs}</p>
                    </div>
                    <div className="stat-card">
                        <h3>النماذج</h3>
                        <p className="stat-number">{stats.models}</p>
                    </div>
                    <div className="stat-card">
                        <h3>الرسائل</h3>
                        <p className="stat-number">{stats.messages}</p>
                    </div>
                </div>

                <div className="quick-actions">
                    <h2>الإجراءات السريعة</h2>
                    <div className="actions-grid">
                        <Link to="/analysis/xray" className="action-card">
                            <h3>🔬 تحليل أشعة سينية</h3>
                        </Link>
                        <Link to="/analysis/mri" className="action-card">
                            <h3>🧠 تحليل MRI</h3>
                        </Link>
                        <Link to="/analysis/ecg" className="action-card">
                            <h3>💓 تحليل ECG</h3>
                        </Link>
                        <Link to="/training/new" className="action-card">
                            <h3>🤖 بدء تدريب جديد</h3>
                        </Link>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default Dashboard;
