import React, { useState, useEffect } from 'react';
import './AgentThinking.css';

function AgentThinking({ agentId, thought }) {
  const [displayText, setDisplayText] = useState('');
  const [isTyping, setIsTyping] = useState(true);
  const safeThought = typeof thought === 'string' ? thought : '';

  useEffect(() => {
    // Streaming text effect
    if (isTyping && displayText.length < safeThought.length) {
      const timer = setTimeout(() => {
        setDisplayText(safeThought.substring(0, displayText.length + 1));
      }, 20);
      return () => clearTimeout(timer);
    } else {
      setIsTyping(false);
    }
  }, [displayText, safeThought, isTyping]);

  return (
    <div className="agent-thinking">
      <div className="thinking-header">
        <span className="agent-badge">{agentId}</span>
        <span className="thinking-label">Thinking...</span>
      </div>
      <div className="thinking-content">
        {displayText}
        {isTyping && <span className="cursor">|</span>}
      </div>
    </div>
  );
}

export default AgentThinking;
