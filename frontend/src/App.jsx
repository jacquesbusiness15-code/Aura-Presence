/**
 * Main App Component - Routing und State Management
 */

import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import ErrorBoundary from './components/ErrorBoundary';
import ConsentManager from './components/ConsentManager';
import { LanguageProvider } from './i18n/LanguageContext';
import { getLocalLanguage } from './services/authService';
import Login from './components/Auth/Login';
import Register from './components/Auth/Register';
import Dashboard from './components/Dashboard';
import AnalysisView from './components/AnalysisView';
import Settings from './pages/Settings';
import Datenschutz from './pages/Datenschutz';
import AGB from './pages/AGB';
import Impressum from './pages/Impressum';
// New Pages
import Onboarding from './pages/Onboarding';
import SessionPrepare from './pages/SessionPrepare';
import LiveSession from './pages/LiveSession';
import AnalysisResult from './pages/AnalysisResult';
import SessionResults from './pages/SessionResults';
import Insights from './pages/Insights';
import Courses from './pages/Courses';
import Account from './pages/Account';
import PrivacyPolicy from './pages/PrivacyPolicy';
import Methodology from './pages/Methodology';
import AdminPanel from './pages/AdminPanel';
import { getCurrentUser } from './services/authService';
import './App.css';

function App() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Prüfe ob User bereits eingeloggt ist
    const checkAuth = async () => {
      try {
        const currentUser = await getCurrentUser();
        
        // WORKAROUND: Merge mit lokal gespeicherter Sprache (bis Backend deployed)
        const localLanguage = localStorage.getItem('userLanguage');
        if (localLanguage) {
          console.log(`🌐 Loading local language: ${localLanguage}`);
          currentUser.language = localLanguage;
        }
        
        setUser(currentUser);
      } catch (error) {
        console.log('Nicht eingeloggt');
      } finally {
        setLoading(false);
      }
    };

    checkAuth();
  }, []);

  const handleLogin = (userData) => {
    setUser(userData);
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    setUser(null);
  };

  const handleUpdateUser = (userData) => {
    setUser(userData);
  };

  if (loading) {
    return (
      <div className="app-loading">
        <div className="spinner"></div>
        <p>Lädt...</p>
      </div>
    );
  }

  return (
    <ErrorBoundary>
      <LanguageProvider initialLanguage={user?.language || getLocalLanguage()}>
        <ConsentManager>
          <Router>
          <div className="app">
            <Toaster />
            <Routes>
            <Route 
              path="/login" 
              element={user ? <Navigate to="/dashboard" /> : <Login onLogin={handleLogin} />} 
            />
            <Route 
              path="/register" 
              element={user ? <Navigate to="/dashboard" /> : <Register onLogin={handleLogin} />} 
            />
            
            {/* Onboarding */}
            <Route 
              path="/onboarding" 
              element={user ? <Onboarding user={user} /> : <Navigate to="/login" />} 
            />
            
            <Route 
              path="/dashboard" 
              element={user ? <Dashboard user={user} onLogout={handleLogout} /> : <Navigate to="/login" />} 
            />
            <Route 
              path="/analyze" 
              element={user ? <AnalysisView user={user} onLogout={handleLogout} /> : <Navigate to="/login" />} 
            />
            <Route 
              path="/settings" 
              element={user ? <Settings user={user} onLogout={handleLogout} /> : <Navigate to="/login" />} 
            />
            
            {/* Session Flow */}
            <Route 
              path="/session-prepare" 
              element={user ? <SessionPrepare user={user} /> : <Navigate to="/login" />} 
            />
            <Route 
              path="/live-session" 
              element={user ? <LiveSession /> : <Navigate to="/login" />} 
            />
            <Route 
              path="/analysis-result" 
              element={user ? <AnalysisResult user={user} /> : <Navigate to="/login" />} 
            />
            <Route 
              path="/session-results" 
              element={user ? <SessionResults user={user} /> : <Navigate to="/login" />} 
            />
            
            {/* Insights */}
            <Route 
              path="/insights" 
              element={user ? <Insights user={user} /> : <Navigate to="/login" />} 
            />
            
            {/* Courses (Kurse) */}
            <Route 
              path="/courses" 
              element={user ? <Courses user={user} /> : <Navigate to="/login" />} 
            />
            
            {/* Account & Settings */}
            <Route 
              path="/account" 
              element={user ? <Account user={user} onLogout={handleLogout} onUpdateUser={handleUpdateUser} /> : <Navigate to="/login" />}
            />
            
            {/* Privacy & Compliance */}
            <Route 
              path="/privacy-policy" 
              element={<PrivacyPolicy />} 
            />
            <Route 
              path="/methodology" 
              element={<Methodology />} 
            />
            <Route 
              path="/datenschutz" 
              element={<Datenschutz />} 
            />
            <Route 
              path="/agb" 
              element={<AGB />} 
            />
            <Route 
              path="/impressum" 
              element={<Impressum />} 
            />
            
            {/* Admin (role-based) */}
            <Route 
              path="/admin" 
              element={user ? <AdminPanel user={user} /> : <Navigate to="/login" />} 
            />
            
            <Route 
              path="/" 
              element={<Navigate to={user ? "/dashboard" : "/login"} />} 
            />
          </Routes>
        </div>
      </Router>
      </ConsentManager>
      </LanguageProvider>
    </ErrorBoundary>
  );
}

export default App;

