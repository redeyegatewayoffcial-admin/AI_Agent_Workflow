import React from 'react';
import './ErrorRecovery.css';

function ErrorRecovery({ error }) {
  return (
    <div className="error-recovery">
      <div className="error-header">
        <span className="error-icon">❌</span>
        <span className="error-label">Error Occurred</span>
      </div>
      <div className="error-message">{error}</div>
      <div className="recovery-status">
        <span className="recovery-icon">🔄</span>
        <span>Agent is attempting recovery...</span>
      </div>
    </div>
  );
}

export default ErrorRecovery;
