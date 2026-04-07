import React from 'react';
import { NavLink } from 'react-router-dom';

const linkStyle = ({ isActive }) => ({
  display: 'block',
  padding: '10px 12px',
  borderRadius: 10,
  textDecoration: 'none',
  color: isActive ? '#e5e7eb' : '#9ca3af',
  background: isActive ? 'rgba(99,102,241,0.12)' : 'transparent',
  border: isActive ? '1px solid #6366f1' : '1px solid transparent',
  transition: 'all 0.2s ease'
});

function Sidebar() {
  return (
    <aside
      style={{
        width: 220,
        borderRight: '1px solid #1f2937',
        padding: 12,
        background: 'rgba(11,15,26,0.85)',
        color: '#e5e7eb'
      }}
    >
      <nav style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
        <NavLink to="/" style={linkStyle} end>
          Dashboard
        </NavLink>
        <NavLink to="/agents" style={linkStyle}>
          Agents
        </NavLink>
        <NavLink to="/workflows" style={linkStyle}>
          Workflows
        </NavLink>
      </nav>
    </aside>
  );
}

export default Sidebar;
