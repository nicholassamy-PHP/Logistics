import React, { useState } from 'react';
import { getStatusColor, formatCurrency } from '../utils/formatters';

const demoDrivers = [
  { id: 1, employee_id: 'DRV-001', first_name: 'Carlos', last_name: 'Mendoza', nationality: 'MX', license_class: 'Federal', hazmat_endorsement: true, daily_rate: 180, per_diem_rate: 50, home_base: 'Monterrey', status: 'available', phone: '+52-81-1234-5678', fast_card: 'FAST-001', total_hours_this_week: 32 },
  { id: 2, employee_id: 'DRV-002', first_name: 'Miguel', last_name: 'Torres', nationality: 'MX', license_class: 'Federal', hazmat_endorsement: false, daily_rate: 160, per_diem_rate: 45, home_base: 'Guadalajara', status: 'on_trip', phone: '+52-33-9876-5432', total_hours_this_week: 48 },
  { id: 3, employee_id: 'DRV-003', first_name: 'James', last_name: 'Wilson', nationality: 'US', license_class: 'CDL-A', hazmat_endorsement: true, daily_rate: 220, per_diem_rate: 65, home_base: 'Laredo, TX', status: 'available', total_hours_this_week: 28 },
  { id: 4, employee_id: 'DRV-004', first_name: 'Roberto', last_name: 'Garcia', nationality: 'MX', license_class: 'Federal', hazmat_endorsement: false, daily_rate: 170, per_diem_rate: 50, home_base: 'Ciudad Juarez', status: 'on_trip', total_hours_this_week: 52 },
  { id: 5, employee_id: 'DRV-005', first_name: 'Jean-Pierre', last_name: 'Lavoie', nationality: 'CA', license_class: 'Class 1', hazmat_endorsement: false, daily_rate: 210, per_diem_rate: 60, home_base: 'Toronto, ON', status: 'resting', total_hours_this_week: 56 },
];

export default function DriversPage() {
  const [showForm, setShowForm] = useState(false);

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <h3 style={{ fontSize: '14px', color: 'var(--text-secondary)' }}>
          {demoDrivers.length} drivers | {demoDrivers.filter(d => d.status === 'available').length} available
        </h3>
        <button className="btn btn-primary" onClick={() => setShowForm(!showForm)}>+ Add Driver</button>
      </div>

      {showForm && (
        <div className="card" style={{ marginBottom: '20px' }}>
          <div className="card-title" style={{ marginBottom: '16px' }}>Register New Driver</div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr 1fr', gap: '12px' }}>
            <div className="form-group"><label>First Name</label><input className="form-input" /></div>
            <div className="form-group"><label>Last Name</label><input className="form-input" /></div>
            <div className="form-group"><label>Nationality</label><select className="form-select"><option>MX</option><option>US</option><option>CA</option></select></div>
            <div className="form-group"><label>License Class</label><input className="form-input" placeholder="CDL-A / Federal" /></div>
            <div className="form-group"><label>License Number</label><input className="form-input" /></div>
            <div className="form-group"><label>Daily Rate (USD)</label><input className="form-input" type="number" /></div>
            <div className="form-group"><label>Per Diem (USD)</label><input className="form-input" type="number" /></div>
            <div className="form-group"><label>Home Base</label><input className="form-input" placeholder="City, State" /></div>
          </div>
          <div style={{ display: 'flex', gap: '8px', marginTop: '12px' }}>
            <button className="btn btn-primary">Save Driver</button>
            <button className="btn btn-secondary" onClick={() => setShowForm(false)}>Cancel</button>
          </div>
        </div>
      )}

      <div className="card">
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Nationality</th>
                <th>License</th>
                <th>Status</th>
                <th>Home Base</th>
                <th>Hours/Week</th>
                <th>Endorsements</th>
                <th>Daily Rate</th>
              </tr>
            </thead>
            <tbody>
              {demoDrivers.map((d) => {
                const hosWarning = d.total_hours_this_week > 55;
                return (
                  <tr key={d.id}>
                    <td style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{d.employee_id}</td>
                    <td>{d.first_name} {d.last_name}</td>
                    <td>{d.nationality}</td>
                    <td>{d.license_class}</td>
                    <td><span className={`badge ${getStatusColor(d.status)}`}>{d.status.replace(/_/g, ' ')}</span></td>
                    <td>{d.home_base}</td>
                    <td style={{ color: hosWarning ? 'var(--accent-red)' : 'var(--text-secondary)', fontWeight: hosWarning ? 600 : 400 }}>
                      {d.total_hours_this_week}h / 60h
                      {hosWarning && <span style={{ fontSize: '10px', color: 'var(--accent-red)', marginLeft: '4px' }}>HOS!</span>}
                    </td>
                    <td>
                      {d.hazmat_endorsement && <span className="badge warning" style={{ marginRight: '4px' }}>HAZMAT</span>}
                      {d.fast_card && <span className="badge info">FAST</span>}
                    </td>
                    <td>{formatCurrency(d.daily_rate)}/day</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* HOS Compliance Card */}
      <div className="card" style={{ marginTop: '20px' }}>
        <div className="card-header">
          <div className="card-title">Hours of Service (HOS) Compliance</div>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '16px' }}>
          <div style={{ padding: '12px', background: 'var(--bg-hover)', borderRadius: 'var(--radius-md)' }}>
            <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginBottom: '4px' }}>FMCSA (US/CA)</div>
            <div style={{ fontSize: '13px' }}>11-hour driving limit</div>
            <div style={{ fontSize: '13px' }}>14-hour on-duty limit</div>
            <div style={{ fontSize: '13px' }}>60/70-hour weekly limit</div>
          </div>
          <div style={{ padding: '12px', background: 'var(--bg-hover)', borderRadius: 'var(--radius-md)' }}>
            <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginBottom: '4px' }}>SCT (Mexico)</div>
            <div style={{ fontSize: '13px' }}>14-hour driving limit</div>
            <div style={{ fontSize: '13px' }}>8-hour rest required</div>
            <div style={{ fontSize: '13px' }}>72-hour weekly limit</div>
          </div>
          <div style={{ padding: '12px', background: 'var(--bg-hover)', borderRadius: 'var(--radius-md)' }}>
            <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginBottom: '4px' }}>Cross-Border</div>
            <div style={{ fontSize: '13px' }}>FAST card tracking</div>
            <div style={{ fontSize: '13px' }}>Visa expiry monitoring</div>
            <div style={{ fontSize: '13px' }}>Medical cert tracking</div>
          </div>
        </div>
      </div>
    </div>
  );
}
