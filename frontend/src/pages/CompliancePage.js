import React, { useState, useEffect } from 'react';
import { formatDate, getStatusColor } from '../utils/formatters';
import { servicesAPI } from '../utils/api';

const demoCertifications = [
  { entity_type: 'company', entity_name: 'LogiTrack Americas', certification_type: 'C-TPAT', country: 'US', status: 'active', expiry_date: '2026-06-15' },
  { entity_type: 'company', entity_name: 'LogiTrack Americas', certification_type: 'PIP', country: 'CA', status: 'active', expiry_date: '2026-08-20' },
  { entity_type: 'company', entity_name: 'LogiTrack Americas', certification_type: 'FMCSA Operating Authority', country: 'US', status: 'active', expiry_date: '2026-01-15' },
  { entity_type: 'company', entity_name: 'LogiTrack Americas', certification_type: 'SCT Permit', country: 'MX', status: 'active', expiry_date: '2026-03-30' },
  { entity_type: 'vehicle', entity_name: 'TRK-001', certification_type: 'DOT Inspection', country: 'US', status: 'active', expiry_date: '2026-03-15' },
  { entity_type: 'vehicle', entity_name: 'TRK-004', certification_type: 'HAZMAT Placard', country: 'US', status: 'active', expiry_date: '2026-02-28' },
  { entity_type: 'vehicle', entity_name: 'TRK-003', certification_type: 'Oversize Permit', country: 'US', status: 'active', expiry_date: '2026-04-10' },
  { entity_type: 'driver', entity_name: 'Carlos Mendoza', certification_type: 'FAST Card', country: 'US', status: 'active', expiry_date: '2027-01-20' },
  { entity_type: 'driver', entity_name: 'Carlos Mendoza', certification_type: 'HAZMAT Endorsement', country: 'US', status: 'active', expiry_date: '2026-05-15' },
  { entity_type: 'driver', entity_name: 'James Wilson', certification_type: 'TWIC Card', country: 'US', status: 'active', expiry_date: '2026-09-01' },
  { entity_type: 'driver', entity_name: 'Miguel Torres', certification_type: 'Medical Certificate', country: 'MX', status: 'active', expiry_date: '2026-01-10' },
];

const regulatoryFrameworks = [
  {
    title: 'USMCA / T-MEC',
    description: 'United States-Mexico-Canada Agreement trade compliance',
    items: ['Rules of origin certification', 'Certificate of origin management', 'Duty preference tracking', 'Regional value content calculations'],
  },
  {
    title: 'C-TPAT / PIP / OEA',
    description: 'Trusted trader programs across all three countries',
    items: ['C-TPAT (US) - Customs-Trade Partnership Against Terrorism', 'PIP (CA) - Partners in Protection', 'OEA (MX) - Operador Economico Autorizado', 'FAST lane eligibility tracking'],
  },
  {
    title: 'FMCSA / SCT',
    description: 'Motor carrier safety compliance',
    items: ['Hours of Service (HOS) monitoring', 'Driver Qualification File management', 'Vehicle inspection schedules', 'CSA score tracking (US)', 'SCT permit management (MX)'],
  },
  {
    title: 'Hazmat Regulations',
    description: 'Dangerous goods transportation compliance',
    items: ['49 CFR (US) / TDG (CA) / NOM-002-SCT (MX)', 'Placard and marking requirements', 'Emergency response documentation', 'Driver hazmat endorsement tracking'],
  },
];

export default function CompliancePage() {
  const [certifications, setCertifications] = useState(demoCertifications);

  useEffect(() => {
    servicesAPI.getCompliance().then(data => {
      if (Array.isArray(data) && data.length > 0) setCertifications(data);
    }).catch(() => {});
  }, []);

  const expiringSoon = certifications.filter(c => {
    const expiry = new Date(c.expiry_date);
    const daysUntil = (expiry - new Date()) / (1000 * 60 * 60 * 24);
    return daysUntil <= 60 && daysUntil > 0;
  });

  return (
    <div>
      {/* Stats */}
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon green">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
          </div>
          <div className="stat-info"><h3>{certifications.filter(c => c.status === 'active').length}</h3><p>Active Certifications</p></div>
        </div>
        <div className="stat-card">
          <div className="stat-icon yellow">!</div>
          <div className="stat-info"><h3>{expiringSoon.length}</h3><p>Expiring in 60 Days</p></div>
        </div>
        <div className="stat-card">
          <div className="stat-icon blue">3</div>
          <div className="stat-info"><h3>3</h3><p>Countries Covered</p></div>
        </div>
        <div className="stat-card">
          <div className="stat-icon cyan">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="20 6 9 17 4 12"/></svg>
          </div>
          <div className="stat-info"><h3>98%</h3><p>Compliance Rate</p></div>
        </div>
      </div>

      {/* Expiring Soon Alerts */}
      {expiringSoon.length > 0 && (
        <div className="card" style={{ marginBottom: '20px', borderLeft: '3px solid var(--accent-yellow)' }}>
          <div className="card-title" style={{ marginBottom: '12px', color: 'var(--accent-yellow)' }}>Expiring Soon - Action Required</div>
          {expiringSoon.map((c, i) => (
            <div key={i} className="insight-item warning">
              <div>
                <div className="insight-title">{c.certification_type} - {c.entity_name}</div>
                <div className="insight-message">Expires {formatDate(c.expiry_date)} ({c.country})</div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Certifications Table */}
      <div className="card" style={{ marginBottom: '20px' }}>
        <div className="card-header">
          <div className="card-title">All Certifications & Permits</div>
          <button className="btn btn-primary btn-sm">+ Add Certification</button>
        </div>
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Type</th>
                <th>Entity</th>
                <th>Certification</th>
                <th>Country</th>
                <th>Status</th>
                <th>Expiry Date</th>
                <th>Days Left</th>
              </tr>
            </thead>
            <tbody>
              {certifications.map((c, i) => {
                const daysLeft = Math.ceil((new Date(c.expiry_date) - new Date()) / (1000 * 60 * 60 * 24));
                return (
                  <tr key={i}>
                    <td><span className="badge neutral">{c.entity_type}</span></td>
                    <td style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{c.entity_name}</td>
                    <td>{c.certification_type}</td>
                    <td>{c.country}</td>
                    <td><span className={`badge ${getStatusColor(c.status)}`}>{c.status}</span></td>
                    <td>{formatDate(c.expiry_date)}</td>
                    <td style={{ fontWeight: 600, color: daysLeft < 30 ? 'var(--accent-red)' : daysLeft < 90 ? 'var(--accent-yellow)' : 'var(--accent-green)' }}>
                      {daysLeft}d
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Regulatory Frameworks */}
      <div className="card">
        <div className="card-title" style={{ marginBottom: '16px' }}>Regulatory Frameworks - MX-US-CA Corridor</div>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
          {regulatoryFrameworks.map(fw => (
            <div key={fw.title} style={{ padding: '16px', background: 'var(--bg-hover)', borderRadius: 'var(--radius-md)' }}>
              <div style={{ fontSize: '14px', fontWeight: 600, color: 'var(--accent-blue)', marginBottom: '4px' }}>{fw.title}</div>
              <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginBottom: '10px' }}>{fw.description}</div>
              <ul style={{ listStyle: 'none', padding: 0 }}>
                {fw.items.map((item, i) => (
                  <li key={i} style={{ fontSize: '12px', padding: '3px 0', color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <span style={{ color: 'var(--accent-green)' }}>&#10003;</span> {item}
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
