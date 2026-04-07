import React from 'react';
import './ExecutionTimeline.css';

function ExecutionTimeline({ events }) {
  const getEventIcon = (eventType) => {
    const icons = {
      'agent_started': '🤖',
      'agent_thinking': '💭',
      'tool_invoked': '🔧',
      'tool_result': '✅',
      'agent_completed': '✔️',
      'error_occurred': '❌',
      'workflow_completed': '🏁'
    };
    return icons[eventType] || '📍';
  };

  return (
    <div className="execution-timeline">
      <h3>Execution Timeline</h3>
      <div className="timeline-events">
        {events.map((event, idx) => (
          <div key={idx} className={`timeline-event event-${event.event_type}`}>
            <div className="event-icon">{getEventIcon(event.event_type)}</div>
            <div className="event-content">
              <div className="event-type">{event.event_type.replace(/_/g, ' ').toUpperCase()}</div>
              <div className="event-time">{new Date(event.timestamp).toLocaleTimeString()}</div>
              <div className="event-agent">Agent: {event.agent_id || 'System'}</div>
              {event.data && (
                <div className="event-data">
                  {JSON.stringify(event.data).substring(0, 100)}...
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default ExecutionTimeline;
