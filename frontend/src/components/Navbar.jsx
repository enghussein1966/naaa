
import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { authService } from '../services/auth';
import './Navbar.css';

const Navbar = () => {
    const navigate = useNavigate();
    const user = authService.getCurrentUser();

    const handleLogout = () => {
        authService.logout();
        navigate('/login');
    };

    return (
        <nav className="navbar">
            <div className="navbar-brand">
                <Link to="/">🏥 Medical AI System</Link>
            </div>
            <div className="navbar-menu">
                <Link to="/dashboard">لوحة التحكم</Link>
                <Link to="/analysis">التحليل</Link>
                <Link to="/training">التدريب</Link>
                <Link to="/messages">الرسائل</Link>
            </div>
            <div className="navbar-user">
                {user && (
                    <>
                        <span>{user.name || user.email}</span>
                        <button onClick={handleLogout}>تسجيل خروج</button>
                    </>
                )}
            </div>
        </nav>
    );
};

export default Navbar;
