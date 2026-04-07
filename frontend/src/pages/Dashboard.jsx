import React from 'react';
import { Link } from 'react-router-dom';

function Dashboard() {
  return (
    <div className="panel">
      <p className="eyebrow">AI Agent Studio</p>
      <h2 className="panel-title">Run an end-to-end workflow</h2>
      <p className="muted">Create agents, chain them into workflows, and watch execution live.</p>
      <div className="list-block" style={{ display: 'flex', gap: 12 }}>
        <Link to="/agents" className="ghost-button">
          Manage agents
        </Link>
        <Link to="/workflows" className="primary-button" style={{ textDecoration: 'none' }}>
          Build & run workflow
        </Link>
      </div>
    </div>
  );
}

export default Dashboard;
