import React, { useState, useEffect, useRef } from 'react';
import { useParams } from 'react-router-dom';
import useWebSocket from '../../hooks/useWebSocket';
import ExecutionTimeline from './ExecutionTimeline';
import AgentThinking from './AgentThinking';
import ToolExecutionCard from './ToolExecutionCard';
import ErrorRecovery from './ErrorRecovery';
import { api } from '../../services/api';
import './ExecutionViewer.css';

function ExecutionDashboard() {
  const { executionId } = useParams();
  const [execution, setExecution] = useState(null);
  const [events, setEvents] = useState([]);
  const [isLive, setIsLive] = useState(true);
  const [finalOutput, setFinalOutput] = useState('');
  const timelineRef = useRef(null);

  // Connect to WebSocket for real-time updates
  const messages = useWebSocket(`/api/executions/${executionId}/stream`);

  useEffect(() => {
    // Process incoming WebSocket messages
    if (messages && messages.length > 0) {
      const latestMessage = messages[messages.length - 1];
      
      // Parse event (defensive: WS can deliver non-JSON frames in some environments)
      let event;
      try {
        event = JSON.parse(latestMessage);
      } catch (e) {
        return;
      }
      
      // Add to events list
      setEvents(prev => [...prev, event]);
      
      // Update execution status based on event
      handleEventUpdate(event);
      
      // Auto-scroll to latest event
      if (isLive && timelineRef.current) {
        timelineRef.current.scrollTop = timelineRef.current.scrollHeight;
      }
    }
  }, [messages]);

  useEffect(() => {
    const fetchExecution = async () => {
      try {
        const data = await api.getExecution(executionId);
        setExecution(data);
        if (data.final_output) setFinalOutput(data.final_output);
      } catch (e) {
        // swallow for now
      }
    };
    fetchExecution();
  }, [executionId]);

  const handleEventUpdate = (event) => {
    switch (event.event_type) {
      case 'agent_started':
        console.log('Agent started:', event.data);
        break;
      case 'agent_thinking':
        console.log('Agent thinking:', event.data.thought);
        break;
      case 'tool_invoked':
        console.log('Tool invoked:', event.data.tool_name);
        break;
      case 'tool_result':
        console.log('Tool result:', event.data.result);
        break;
      case 'error_occurred':
        console.error('Error:', event.data.error);
        break;
      case 'workflow_completed':
        setIsLive(false);
        if (event.data?.final_output) setFinalOutput(event.data.final_output);
        break;
      default:
        break;
    }
  };

  return (
    <div className="execution-dashboard">
      <div className="execution-header">
        <h1>Workflow Execution Dashboard</h1>
        <div className="execution-info">
          <span>Execution ID: {executionId}</span>
          <span className={isLive ? 'live' : 'completed'}>
            {isLive ? '🔴 Live' : '✅ Completed'}
          </span>
        </div>
      </div>

      <div className="execution-container">
        {/* Left: Timeline of Events */}
        <div className="timeline-panel" ref={timelineRef}>
          <ExecutionTimeline events={events} />
        </div>

        {/* Right: Details Panel */}
        <div className="details-panel">
          <div className="tabs">
            <div className="tab active">Agent Status</div>
            <div className="tab">Tools Executed</div>
            <div className="tab">Errors & Recovery</div>
          </div>

          <div className="tab-content">
            {/* Agent Thinking Display */}
            {events
              .filter(e => e.event_type === 'agent_thinking')
              .map((event, idx) => (
                <AgentThinking 
                  key={idx} 
                  agentId={event.agent_id} 
                  thought={event.data.thought}
                />
              ))
            }

            {/* Tool Execution Cards */}
            {events
              .filter(e => ['tool_invoked', 'tool_result'].includes(e.event_type))
              .map((event, idx) => (
                <ToolExecutionCard 
                  key={idx} 
                  event={event}
                />
              ))
            }

            {/* Error Recovery */}
            {events
              .filter(e => e.event_type === 'error_occurred')
              .map((event, idx) => (
                <ErrorRecovery 
                  key={idx} 
                  error={event.data.error}
                />
              ))
            }
          </div>
        </div>
      </div>

      {/* Final Output (when completed) */}
      {!isLive && (
        <div className="final-output-section">
          <h2>Final Output</h2>
          <div className="output-box">{finalOutput || 'Waiting for final aggregation...'}</div>
        </div>
      )}
    </div>
  );
}

export default ExecutionDashboard;
