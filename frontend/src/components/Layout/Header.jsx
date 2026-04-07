import React from 'react';
import { Link } from 'react-router-dom';

function Header() {
  return (
    <header
      style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        padding: '12px 16px',
        borderBottom: '1px solid #1f2937',
        background: 'rgba(17,24,39,0.85)',
        backdropFilter: 'blur(12px)',
        color: '#e5e7eb'
      }}
    >
      <Link to="/" style={{ textDecoration: 'none', color: '#e5e7eb' }}>
        <strong>AI Agent Studio</strong>
      </Link>
      <span style={{ color: '#9ca3af', fontSize: 12 }}>API proxied to :8000</span>
    </header>
  );
}

export default Header;
