import React, { useState, useEffect } from 'react';
import { formatCurrency, getStatusColor, formatDate } from '../utils/formatters';
import { servicesAPI } from '../utils/api';

const demoShipments = [
  { id: 1, order_number: 'SHP-2025-001', client: 'AutoParts MX', service: 'Full Truckload', origin: 'Monterrey, NL, MX', destination: 'Dallas, TX, US', status: 'in_transit', total_charge: 4500, total_weight_kg: 18000, border: 'Laredo', pickup_date: '2025-12-18', delivery_date: '2025-12-19', is_hazmat: false, is_oversize: false },
  { id: 2, order_number: 'SHP-2025-002', client: 'ChemTech Industries', service: 'Hazardous Materials', origin: 'Ciudad Juarez, CHIH, MX', destination: 'El Paso, TX, US', status: 'at_customs', total_charge: 6200, total_weight_kg: 12000, border: 'El Paso', pickup_date: '2025-12-17', delivery_date: '2025-12-18', is_hazmat: true, hazmat_class: 'Class 3', is_oversize: false },
  { id: 3, order_number: 'SHP-2025-003', client: 'FreshFoods International', service: 'Refrigerated', origin: 'Guadalajara, JAL, MX', destination: 'San Antonio, TX, US', status: 'pending', total_charge: 5800, total_weight_kg: 15000, border: 'Laredo', pickup_date: '2025-12-20', delivery_date: '2025-12-22', is_hazmat: false, is_oversize: false, temperature_required: true },
  { id: 4, order_number: 'SHP-2025-004', client: 'Maple Leaf Distributing', service: 'Full Truckload', origin: 'Detroit, MI, US', destination: 'Toronto, ON, CA', status: 'in_transit', total_charge: 3200, total_weight_kg: 20000, border: 'Detroit-Windsor', pickup_date: '2025-12-18', delivery_date: '2025-12-18', is_hazmat: false, is_oversize: false },
  { id: 5, order_number: 'SHP-2025-005', client: 'Minera del Norte', service: 'Oversize / Overweight', origin: 'Hermosillo, SON, MX', destination: 'Phoenix, AZ, US', status: 'delivered', total_charge: 12500, total_weight_kg: 35000, border: 'Nogales', pickup_date: '2025-12-15', delivery_date: '2025-12-17', is_hazmat: false, is_oversize: true },
  { id: 6, order_number: 'SHP-2025-006', client: 'TechnoWare Solutions', service: 'Small Package', origin: 'Monterrey, NL, MX', destination: 'Los Angeles, CA, US', status: 'in_transit', total_charge: 850, total_weight_kg: 120, border: 'Otay Mesa', pickup_date: '2025-12-17', delivery_date: '2025-12-20', is_hazmat: false, is_oversize: false },
  { id: 7, order_number: 'SHP-2025-007', client: 'PharmaVida', service: 'Refrigerated', origin: 'Guadalajara, JAL, MX', destination: 'Houston, TX, US', status: 'confirmed', total_charge: 7400, total_weight_kg: 8000, border: 'Laredo', pickup_date: '2025-12-19', delivery_date: '2025-12-21', is_hazmat: false, temperature_required: true },
];

const borderCrossings = [
  { name: 'Laredo / Nuevo Laredo', border: 'MX-US', active: 3, avg_wait: 45 },
  { name: 'El Paso / Ciudad Juarez', border: 'MX-US', active: 1, avg_wait: 62 },
  { name: 'Nogales', border: 'MX-US', active: 0, avg_wait: 38 },
  { name: 'Otay Mesa / Tijuana', border: 'MX-US', active: 1, avg_wait: 55 },
  { name: 'Detroit / Windsor', border: 'US-CA', active: 1, avg_wait: 22 },
  { name: 'Buffalo / Fort Erie', border: 'US-CA', active: 0, avg_wait: 18 },
];

export default function ShipmentsPage() {
  const [shipments, setShipments] = useState(demoShipments);
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    servicesAPI.getShipments().then(data => {
      if (Array.isArray(data) && data.length > 0) setShipments(data);
    }).catch(() => {});
  }, []);

  const filtered = filter === 'all' ? shipments : shipments.filter(s => s.status === filter);

  return (
    <div>
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon blue">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><line x1="16.5" y1="9.4" x2="7.5" y2="4.21"/><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/></svg>
          </div>
          <div className="stat-info"><h3>{shipments.length}</h3><p>Total Orders</p></div>
        </div>
        <div className="stat-card">
          <div className="stat-icon cyan">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="2"/><path d="M16.24 7.76a6 6 0 0 1 0 8.49m-8.48-.01a6 6 0 0 1 0-8.49"/></svg>
          </div>
          <div className="stat-info"><h3>{shipments.filter(s => s.status === 'in_transit').length}</h3><p>In Transit</p></div>
        </div>
        <div className="stat-card">
          <div className="stat-icon yellow">!</div>
          <div className="stat-info"><h3>{shipments.filter(s => s.status === 'at_customs').length}</h3><p>At Customs</p></div>
        </div>
        <div className="stat-card">
          <div className="stat-icon green">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="20 6 9 17 4 12"/></svg>
          </div>
          <div className="stat-info"><h3>{formatCurrency(shipments.reduce((s, sh) => s + (sh.total_charge || 0), 0))}</h3><p>Total Revenue</p></div>
        </div>
      </div>

      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '20px' }}>
        <div style={{ display: 'flex', gap: '8px' }}>
          {['all', 'pending', 'in_transit', 'at_customs', 'delivered'].map(s => (
            <button key={s} className={`btn btn-sm ${filter === s ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setFilter(s)}>
              {s === 'all' ? 'All' : s.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
            </button>
          ))}
        </div>
        <button className="btn btn-primary">+ New Shipment</button>
      </div>

      {/* Shipments Table */}
      <div className="card" style={{ marginBottom: '20px' }}>
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Order #</th>
                <th>Client</th>
                <th>Service</th>
                <th>Route</th>
                <th>Border</th>
                <th>Status</th>
                <th>Weight</th>
                <th>Charge</th>
                <th>Flags</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map(s => (
                <tr key={s.id}>
                  <td style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{s.order_number}</td>
                  <td>{s.client}</td>
                  <td><span className="badge info">{s.service}</span></td>
                  <td>
                    <div style={{ fontSize: '12px' }}>{s.origin}</div>
                    <div style={{ fontSize: '11px', color: 'var(--accent-cyan)' }}>-&gt; {s.destination}</div>
                  </td>
                  <td>{s.border}</td>
                  <td><span className={`badge ${getStatusColor(s.status)}`}>{(s.status || '').replace(/_/g, ' ')}</span></td>
                  <td>{((s.total_weight_kg || 0) / 1000).toFixed(1)}T</td>
                  <td style={{ fontWeight: 600, color: 'var(--accent-green)' }}>{formatCurrency(s.total_charge)}</td>
                  <td>
                    {s.is_hazmat && <span className="badge danger" style={{ marginRight: '4px' }}>HAZMAT {s.hazmat_class}</span>}
                    {s.is_oversize && <span className="badge purple" style={{ marginRight: '4px' }}>OVERSIZE</span>}
                    {s.temperature_required && <span className="badge info">TEMP CTRL</span>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Border Crossings Card */}
      <div className="card">
        <div className="card-header">
          <div className="card-title">Border Crossing Points - MX-US-CA Corridor</div>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '12px' }}>
          {borderCrossings.map(bc => (
            <div key={bc.name} style={{ padding: '14px', background: 'var(--bg-hover)', borderRadius: 'var(--radius-md)', borderLeft: `3px solid ${bc.active > 0 ? 'var(--accent-blue)' : 'var(--border)'}` }}>
              <div style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-primary)' }}>{bc.name}</div>
              <div style={{ fontSize: '11px', color: 'var(--text-muted)', marginTop: '2px' }}>{bc.border}</div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '8px' }}>
                <span style={{ fontSize: '12px' }}>{bc.active} active</span>
                <span style={{ fontSize: '12px', color: bc.avg_wait > 50 ? 'var(--accent-red)' : 'var(--accent-green)' }}>~{bc.avg_wait} min wait</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
