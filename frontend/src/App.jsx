import React, { useEffect, useState } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import AgentBuilder from './components/AgentBuilder/AgentForm';
import WorkflowEditor from './components/WorkflowEditor/WorkflowCanvas';
import ExecutionDashboard from './components/ExecutionDashboard/ExecutionViewer';
import MainLayout from './components/Layout/MainLayout';
import Dashboard from './pages/Dashboard';
import { api } from './services/api';
import './styles/global.css';

function App() {
  const [agents, setAgents] = useState([]);
  const [workflows, setWorkflows] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => {
    // Load initial data from API
    fetchAgents();
    fetchWorkflows();
  }, []);

  const fetchAgents = async () => {
    try {
      setError(null);
      const data = await api.listAgents();
      setAgents(data.agents);
    } catch (err) {
      setError(err.message || String(err));
    }
  };

  const fetchWorkflows = async () => {
    try {
      setError(null);
      const data = await api.listWorkflows();
      setWorkflows(data.workflows);
    } catch (err) {
      setError(err.message || String(err));
    }
  };

  return (
    <BrowserRouter>
      <MainLayout>
        {error && <div className="banner-error">{error}</div>}
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/agents" element={<AgentBuilder agents={agents} onAgentCreated={fetchAgents} />} />
          <Route path="/workflows" element={<WorkflowEditor workflows={workflows} agents={agents} />} />
          <Route path="/executions/:executionId" element={<ExecutionDashboard />} />
        </Routes>
      </MainLayout>
    </BrowserRouter>
  );
}

export default App;
