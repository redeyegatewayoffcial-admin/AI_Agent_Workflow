import React, { useState } from 'react';
import './ToolExecutionCard.css';

function ToolExecutionCard({ event }) {
  const [expanded, setExpanded] = useState(false);

  if (event.event_type === 'tool_invoked') {
    return (
      <div className="tool-execution-card invoking">
        <div className="tool-header" onClick={() => setExpanded(!expanded)}>
          <span className="tool-icon">🔧</span>
          <span className="tool-name">{event.data?.tool_name || 'Tool'}</span>
          <span className="status-badge">RUNNING</span>
        </div>
        {expanded && (
          <div className="tool-details">
            <div className="label">Input Parameters:</div>
            <pre>{JSON.stringify(event.data?.input ?? {}, null, 2)}</pre>
          </div>
        )}
      </div>
    );
  }

  if (event.event_type === 'tool_result') {
    return (
      <div className="tool-execution-card success">
        <div className="tool-header" onClick={() => setExpanded(!expanded)}>
          <span className="tool-icon">✅</span>
          <span className="tool-name">Tool Result</span>
          <span className="status-badge">COMPLETED</span>
        </div>
        {expanded && (
          <div className="tool-details">
            <div className="label">Result:</div>
            <pre>{String(event.data?.result ?? '')}</pre>
          </div>
        )}
      </div>
    );
  }

  return null;
}

export default ToolExecutionCard;
