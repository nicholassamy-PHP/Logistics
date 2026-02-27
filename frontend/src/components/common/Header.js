import React from 'react';

export default function Header({ title }) {
  return (
    <header className="header">
      <h2 className="header-title">{title}</h2>
      <div className="header-actions">
        <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
          MX-US-CA Logistics Platform
        </span>
      </div>
    </header>
  );
}
