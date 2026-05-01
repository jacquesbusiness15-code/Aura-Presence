import React from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import './SessionResults.css';

function SessionResults({ user }) {
  const location = useLocation();
  const navigate = useNavigate();
  
  const analysisData = location.state?.analysisData || null;
  
  // Kein State und kein URL Parameter - zurück zum Dashboard
  if (!analysisData) {
    navigate('/dashboard');
    return null;
  }
  
  const { scores, voiceAnalysis, insights, duration, timestamp } = analysisData;
  
  // Berechne Gesamtscore (Durchschnitt aller Scores)
  const calculateOverallScore = () => {
    const allScores = [
      scores.eyeContact || 0,
      scores.facialExpression || 0,
      scores.gestures || 0,
      voiceAnalysis?.overall || 0,
      scores.posture || 0
    ];
    const sum = allScores.reduce((a, b) => a + b, 0);
    return Math.round(sum / allScores.length);
  };
  
  const overallScore = calculateOverallScore();
  
  // Generiere Feedback-Items (Checkmarks basierend auf Scores)
  const generateFeedback = () => {
    const feedback = [];
    
    // Pausen (basierend auf Voice-Analyse)
    if (voiceAnalysis?.pauses) {
      const pauseScore = voiceAnalysis.pauses.score || 0;
      feedback.push({
        label: 'Pause:',
        status: pauseScore >= 70 ? 'success' : 'error'
      });
    }
    
    // Stottern (basierend auf Füllwörtern)
    if (voiceAnalysis?.speech) {
      const fillerWpm = parseFloat(voiceAnalysis.speech.fillerWordsPerMinute) || 0;
      feedback.push({
        label: 'Stottern:',
        status: fillerWpm <= 2 ? 'success' : 'error'
      });
    }
    
    // Hände (basierend auf Gestik)
    feedback.push({
      label: 'Hände:',
      status: (scores.gestures || 0) >= 60 ? 'success' : 'error'
    });
    
    // Mikrofon (basierend auf Voice Overall)
    feedback.push({
      label: 'Mikrofon:',
      status: (voiceAnalysis?.overall || 0) >= 60 ? 'success' : 'error'
    });
    
    return feedback;
  };
  
  const feedbackItems = generateFeedback();
  
  // Generiere Verbesserungsvorschläge basierend auf niedrigsten Scores
  const generateImprovements = () => {
    const improvements = [];
    
    if ((scores.posture || 0) < 70) {
      improvements.push('Still stehen');
      improvements.push('Kopf gerade halten');
    }
    
    if ((scores.eyeContact || 0) < 70) {
      improvements.push('Blick aufs Publikum richten');
    }
    
    if ((scores.gestures || 0) < 70) {
      improvements.push('Weniger Stottern');
    }
    
    // Mindestens 3 Tipps anzeigen
    if (improvements.length === 0) {
      improvements.push('Still stehen');
      improvements.push('Kopf gerade halten');
      improvements.push('Blick aufs Publikum richten');
    }
    
    return improvements;
  };
  
  const improvements = generateImprovements();

  return (
    <div className="session-results-page">
      {/* Account Button - fixiert oben rechts */}
      <div className="results-account-btn" onClick={() => navigate('/account')}>
        {user?.name ? user.name.charAt(0).toUpperCase() : 'J'}
      </div>

      {/* Content */}
      <div className="results-content">
        {/* Header */}
        <h1 className="results-header-title">Präsentation:</h1>
        
        {/* Hauptscore - Großer Kreis */}
        <div className="overall-score-circle">
          <svg viewBox="0 0 200 200" className="circle-svg">
            <circle
              cx="100"
              cy="100"
              r="80"
              fill="none"
              stroke="#E0E0E0"
              strokeWidth="16"
            />
            <circle
              cx="100"
              cy="100"
              r="80"
              fill="none"
              stroke="url(#gradient)"
              strokeWidth="16"
              strokeDasharray={`${(overallScore / 100) * 502.65} 502.65`}
              strokeLinecap="round"
              transform="rotate(-90 100 100)"
            />
            <defs>
              <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" stopColor="#330B91" />
                <stop offset="100%" stopColor="#0E7DB8" />
              </linearGradient>
            </defs>
          </svg>
          <div className="circle-content">
            <div className="score-number">{overallScore}</div>
            <div className="score-label">Punkte</div>
          </div>
        </div>

        {/* Zusammenfassung */}
        <section className="summary-section">
          <h2 className="section-title">Zusammenfassung</h2>
          
          <div className="metrics-grid">
            {/* Mimik */}
            <div className="metric-box">
              <div className="metric-header">
                <svg className="metric-icon" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M9,11.75A1.25,1.25 0 0,0 7.75,13A1.25,1.25 0 0,0 9,14.25A1.25,1.25 0 0,0 10.25,13A1.25,1.25 0 0,0 9,11.75M15,11.75A1.25,1.25 0 0,0 13.75,13A1.25,1.25 0 0,0 15,14.25A1.25,1.25 0 0,0 16.25,13A1.25,1.25 0 0,0 15,11.75M12,2A10,10 0 0,0 2,12A10,10 0 0,0 12,22A10,10 0 0,0 22,12A10,10 0 0,0 12,2M12,20C7.59,20 4,16.41 4,12C4,11.71 4,11.42 4.05,11.14C6.41,10.09 8.28,8.16 9.26,5.77C11.07,8.33 14.05,10 17.42,10C18.2,10 18.95,9.91 19.67,9.74C19.88,10.45 20,11.21 20,12C20,16.41 16.41,20 12,20Z"/>
                </svg>
                <span className="metric-label">Mimik:</span>
              </div>
              <div className="metric-bar-container">
                <div className="metric-bar-bg">
                  <div 
                    className="metric-bar-fill" 
                    style={{ width: `${scores.facialExpression || 0}%` }}
                  />
                </div>
                <span className="metric-value">{scores.facialExpression || 0}%</span>
              </div>
            </div>

            {/* Stimme */}
            <div className="metric-box">
              <div className="metric-header">
                <svg className="metric-icon" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M12,2A3,3 0 0,1 15,5V11A3,3 0 0,1 12,14A3,3 0 0,1 9,11V5A3,3 0 0,1 12,2M19,11C19,14.53 16.39,17.44 13,17.93V21H11V17.93C7.61,17.44 5,14.53 5,11H7A5,5 0 0,0 12,16A5,5 0 0,0 17,11H19Z"/>
                </svg>
                <span className="metric-label">Stimme:</span>
              </div>
              <div className="metric-bar-container">
                <div className="metric-bar-bg">
                  <div 
                    className="metric-bar-fill" 
                    style={{ width: `${voiceAnalysis?.overall || 0}%` }}
                  />
                </div>
                <span className="metric-value">{voiceAnalysis?.overall || 0}%</span>
              </div>
            </div>

            {/* Augenkontakt */}
            <div className="metric-box">
              <div className="metric-header">
                <svg className="metric-icon" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M12,9A3,3 0 0,0 9,12A3,3 0 0,0 12,15A3,3 0 0,0 15,12A3,3 0 0,0 12,9M12,17A5,5 0 0,1 7,12A5,5 0 0,1 12,7A5,5 0 0,1 17,12A5,5 0 0,1 12,17M12,4.5C7,4.5 2.73,7.61 1,12C2.73,16.39 7,19.5 12,19.5C17,19.5 21.27,16.39 23,12C21.27,7.61 17,4.5 12,4.5Z"/>
                </svg>
                <span className="metric-label">Augenkontakt:</span>
              </div>
              <div className="metric-bar-container">
                <div className="metric-bar-bg">
                  <div 
                    className="metric-bar-fill" 
                    style={{ width: `${scores.eyeContact || 0}%` }}
                  />
                </div>
                <span className="metric-value">{scores.eyeContact || 0}%</span>
              </div>
            </div>

            {/* Gestik */}
            <div className="metric-box">
              <div className="metric-header">
                <svg className="metric-icon" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M10.5,15L9,17L7.5,15L6,16.5L7.5,18L6,19.5L7.5,21L9,19L10.5,21L12,19.5L10.5,18L12,16.5L10.5,15M18,16.5L16.5,15L15,17L13.5,15L12,16.5L13.5,18L12,19.5L13.5,21L15,19L16.5,21L18,19.5L16.5,18L18,16.5M8.5,2C5.47,2 3,4.47 3,7.5C3,11 8.5,17 8.5,17C8.5,17 14,11 14,7.5C14,4.47 11.53,2 8.5,2M8.5,5.5A2,2 0 0,1 10.5,7.5A2,2 0 0,1 8.5,9.5A2,2 0 0,1 6.5,7.5A2,2 0 0,1 8.5,5.5M15.5,2C12.47,2 10,4.47 10,7.5C10,11 15.5,17 15.5,17C15.5,17 21,11 21,7.5C21,4.47 18.53,2 15.5,2M15.5,5.5A2,2 0 0,1 17.5,7.5A2,2 0 0,1 15.5,9.5A2,2 0 0,1 13.5,7.5A2,2 0 0,1 15.5,5.5Z"/>
                </svg>
                <span className="metric-label">Gestik:</span>
              </div>
              <div className="metric-bar-container">
                <div className="metric-bar-bg">
                  <div 
                    className="metric-bar-fill" 
                    style={{ width: `${scores.gestures || 0}%` }}
                  />
                </div>
                <span className="metric-value">{scores.gestures || 0}%</span>
              </div>
            </div>
          </div>
        </section>

        {/* Feedback */}
        <section className="feedback-section">
          <h2 className="section-title">Feedback</h2>
          
          <div className="feedback-list">
            {feedbackItems.map((item, index) => (
              <div key={index} className="feedback-item">
                <span className="feedback-label">{item.label}</span>
                <div className={`feedback-icon ${item.status}`}>
                  {item.status === 'success' ? '✓' : '✗'}
                </div>
              </div>
            ))}
          </div>
          
          <div className="feedback-tip">
            <svg className="tip-icon" viewBox="0 0 24 24" fill="currentColor" width="20" height="20">
              <path d="M12,2A7,7 0 0,0 5,9C5,11.38 6.19,13.47 8,14.74V17A1,1 0 0,0 9,18H15A1,1 0 0,0 16,17V14.74C17.81,13.47 19,11.38 19,9A7,7 0 0,0 12,2M9,21A1,1 0 0,0 10,22H14A1,1 0 0,0 15,21V20H9V21Z"/>
            </svg>
            <span className="tip-text">Achte auf eine gut-beleuchtete Umgebung</span>
          </div>
        </section>

        {/* Verbessern */}
        <section className="improve-section">
          <h2 className="section-title">Verbessern</h2>
          
          <ul className="improve-list">
            {improvements.map((tip, index) => (
              <li key={index}>{tip}</li>
            ))}
          </ul>
        </section>

        {/* Action Buttons */}
        <div className="results-actions">
          <button 
            className="action-btn primary"
            onClick={() => navigate('/session-prepare')}
          >
            Wiederholen
          </button>
          <button 
            className="action-btn secondary"
            onClick={() => navigate('/dashboard')}
          >
            Startseite
          </button>
        </div>
      </div>

      {/* MENUBAR */}
      <nav className="menubar-new">
        <div className="menubar-left">
          <div className="menubar-line"></div>
          <div className="menubar-icons">
            <button className="menubar-icon" onClick={() => navigate('/dashboard')}>
              <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                <path d="M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z"/>
              </svg>
            </button>
            <button className="menubar-icon active" onClick={() => navigate('/sessions')}>
              <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                <path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-8 14H7v-4h4v4zm0-6H7V7h4v4zm6 6h-4v-4h4v4zm0-6h-4V7h4v4z"/>
              </svg>
            </button>
          </div>
        </div>
        
        <button className="menubar-center-btn" onClick={() => navigate('/session-prepare')}>
          <svg width="32" height="32" viewBox="0 0 24 24" fill="white">
            <circle cx="12" cy="12" r="8" fill="white"/>
          </svg>
        </button>
        
        <div className="menubar-right">
          <div className="menubar-line"></div>
          <div className="menubar-icons">
            <button className="menubar-icon" onClick={() => navigate('/insights')}>
              <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                <path d="M9 11H7v2h2v-2zm4 0h-2v2h2v-2zm4 0h-2v2h2v-2zm2-7h-1V2h-2v2H8V2H6v2H5c-1.11 0-1.99.9-1.99 2L3 20c0 1.1.89 2 2 2h14c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 16H5V9h14v11z"/>
              </svg>
            </button>
            <button className="menubar-icon" onClick={() => navigate('/courses')}>
              <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                <path d="M5 13.18v4L12 21l7-3.82v-4L12 17l-7-3.82zM12 3L1 9l11 6 9-4.91V17h2V9L12 3z"/>
              </svg>
            </button>
          </div>
        </div>
      </nav>
    </div>
  );
}

export default SessionResults;

