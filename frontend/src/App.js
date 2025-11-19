import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import './styles/App.css';

// Components
import Navbar from './components/Navbar';
import Sidebar from './components/Sidebar';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import XRayAnalysis from './pages/XRayAnalysis';
import MRIAnalysis from './pages/MRIAnalysis';
import ECGAnalysis from './pages/ECGAnalysis';
import LabAnalysis from './pages/LabAnalysis';
import GenomicAnalysis from './pages/GenomicAnalysis';
import PatientRecords from './pages/PatientRecords';
import Reports from './pages/Reports';

// Services
import { authService } from './services/auth';

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Check if user is logged in
    const token = authService.getToken();
    if (token) {
      authService.getCurrentUser()
        .then(userData => {
          setUser(userData);
          setIsAuthenticated(true);
        })
        .catch(() => {
          authService.logout();
        })
        .finally(() => {
          setLoading(false);
        });
    } else {
      setLoading(false);
    }
  }, []);

  const handleLogin = (userData, token) => {
    authService.setToken(token);
    setUser(userData);
    setIsAuthenticated(true);
  };

  const handleLogout = () => {
    authService.logout();
    setUser(null);
    setIsAuthenticated(false);
  };

  if (loading) {
    return (
      <div className="loading-screen">
        <div className="spinner"></div>
        <p>جاري التحميل...</p>
      </div>
    );
  }

  return (
    <Router>
      <div className="app">
        {isAuthenticated ? (
          <>
            <Navbar user={user} onLogout={handleLogout} />
            <div className="app-container">
              <Sidebar />
              <main className="main-content">
                <Routes>
                  <Route path="/" element={<Dashboard user={user} />} />
                  <Route path="/xray" element={<XRayAnalysis />} />
                  <Route path="/mri" element={<MRIAnalysis />} />
                  <Route path="/ecg" element={<ECGAnalysis />} />
                  <Route path="/lab" element={<LabAnalysis />} />
                  <Route path="/genomic" element={<GenomicAnalysis />} />
                  <Route path="/patients" element={<PatientRecords />} />
                  <Route path="/reports" element={<Reports />} />
                  <Route path="*" element={<Navigate to="/" />} />
                </Routes>
              </main>
            </div>
          </>
        ) : (
          <Routes>
            <Route path="/login" element={<Login onLogin={handleLogin} />} />
            <Route path="*" element={<Navigate to="/login" />} />
          </Routes>
        )}
      </div>
    </Router>
  );
}

export default App;
