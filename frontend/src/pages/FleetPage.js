import React, { useState, useEffect } from 'react';
import { formatNumber, getStatusColor, getCountryFlag } from '../utils/formatters';
import { fleetAPI } from '../utils/api';

const demoVehicles = [
  { id: 1, unit_number: 'TRK-001', plate_number: 'ABC-123', plate_country: 'MX', vehicle_type: 'dry_van', make: 'Kenworth', model: 'T680', year: 2023, status: 'available', current_location_name: 'Monterrey, NL', ctpat_certified: true, hazmat_certified: false },
  { id: 2, unit_number: 'TRK-002', plate_number: 'XYZ-789', plate_country: 'MX', vehicle_type: 'refrigerated', make: 'Freightliner', model: 'Cascadia', year: 2024, status: 'in_transit', current_location_name: 'Laredo, TX (Border)', ctpat_certified: true, hazmat_certified: false },
  { id: 3, unit_number: 'TRK-003', plate_number: 'DEF-456', plate_country: 'US', vehicle_type: 'flatbed', make: 'Peterbilt', model: '579', year: 2022, status: 'available', current_location_name: 'San Antonio, TX', ctpat_certified: false, oversize_permitted: true },
  { id: 4, unit_number: 'TRK-004', plate_number: 'GHI-012', plate_country: 'MX', vehicle_type: 'hazmat', make: 'Volvo', model: 'VNL860', year: 2024, status: 'in_transit', current_location_name: 'El Paso, TX', ctpat_certified: false, hazmat_certified: true },
  { id: 5, unit_number: 'VAN-001', plate_number: 'JKL-345', plate_country: 'US', vehicle_type: 'small_package_van', make: 'Mercedes', model: 'Sprinter', year: 2025, status: 'available', current_location_name: 'San Diego, CA' },
  { id: 6, unit_number: 'TRK-005', plate_number: 'MNO-678', plate_country: 'MX', vehicle_type: 'dry_van', make: 'Kenworth', model: 'T880', year: 2023, status: 'maintenance', current_location_name: 'Guadalajara, JAL' },
  { id: 7, unit_number: 'TRK-006', plate_number: 'PQR-901', plate_country: 'CA', vehicle_type: 'dry_van', make: 'Freightliner', model: 'Cascadia', year: 2024, status: 'in_transit', current_location_name: 'Detroit, MI' },
  { id: 8, unit_number: 'TRK-007', plate_number: 'STU-234', plate_country: 'MX', vehicle_type: 'tanker', make: 'Volvo', model: 'VNR640', year: 2023, status: 'at_border', current_location_name: 'Nogales, AZ' },
];

export default function FleetPage() {
  const [vehicles, setVehicles] = useState(demoVehicles);
  const [filter, setFilter] = useState('all');
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ unit_number: '', plate_number: '', plate_country: 'MX', vehicle_type: 'dry_van', make: '', model: '', year: '', max_weight_kg: '' });

  useEffect(() => {
    fleetAPI.getVehicles().then(data => {
      if (Array.isArray(data) && data.length > 0) setVehicles(data);
    }).catch(() => {});
  }, []);

  const filtered = filter === 'all' ? vehicles : vehicles.filter(v => v.status === filter);

  const handleSave = async () => {
    try {
      const payload = { ...form };
      if (payload.year) payload.year = parseInt(payload.year);
      if (payload.max_weight_kg) payload.max_weight_kg = parseFloat(payload.max_weight_kg);
      const newVehicle = await fleetAPI.createVehicle(payload);
      setVehicles(prev => [...prev, newVehicle]);
      setShowForm(false);
      setForm({ unit_number: '', plate_number: '', plate_country: 'MX', vehicle_type: 'dry_van', make: '', model: '', year: '', max_weight_kg: '' });
    } catch (err) {
      alert('Error creating vehicle: ' + err.message);
    }
  };

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <div style={{ display: 'flex', gap: '8px' }}>
          {['all', 'available', 'in_transit', 'at_border', 'maintenance'].map(s => (
            <button
              key={s}
              className={`btn btn-sm ${filter === s ? 'btn-primary' : 'btn-secondary'}`}
              onClick={() => setFilter(s)}
            >
              {s === 'all' ? 'All' : s.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
            </button>
          ))}
        </div>
        <button className="btn btn-primary" onClick={() => setShowForm(!showForm)}>+ Add Vehicle</button>
      </div>

      {showForm && (
        <div className="card" style={{ marginBottom: '20px' }}>
          <div className="card-title" style={{ marginBottom: '16px' }}>Register New Vehicle</div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr 1fr', gap: '12px' }}>
            <div className="form-group"><label>Unit Number</label><input className="form-input" placeholder="TRK-XXX" value={form.unit_number} onChange={e => setForm({...form, unit_number: e.target.value})} /></div>
            <div className="form-group"><label>Plate Number</label><input className="form-input" placeholder="ABC-123" value={form.plate_number} onChange={e => setForm({...form, plate_number: e.target.value})} /></div>
            <div className="form-group"><label>Country</label><select className="form-select" value={form.plate_country} onChange={e => setForm({...form, plate_country: e.target.value})}><option>MX</option><option>US</option><option>CA</option></select></div>
            <div className="form-group"><label>Vehicle Type</label><select className="form-select" value={form.vehicle_type} onChange={e => setForm({...form, vehicle_type: e.target.value})}><option>dry_van</option><option>flatbed</option><option>refrigerated</option><option>hazmat</option><option>tanker</option><option>oversize</option><option>small_package_van</option></select></div>
            <div className="form-group"><label>Make</label><input className="form-input" placeholder="Kenworth" value={form.make} onChange={e => setForm({...form, make: e.target.value})} /></div>
            <div className="form-group"><label>Model</label><input className="form-input" placeholder="T680" value={form.model} onChange={e => setForm({...form, model: e.target.value})} /></div>
            <div className="form-group"><label>Year</label><input className="form-input" type="number" placeholder="2024" value={form.year} onChange={e => setForm({...form, year: e.target.value})} /></div>
            <div className="form-group"><label>Max Weight (kg)</label><input className="form-input" type="number" placeholder="20000" value={form.max_weight_kg} onChange={e => setForm({...form, max_weight_kg: e.target.value})} /></div>
          </div>
          <div style={{ display: 'flex', gap: '8px', marginTop: '12px' }}>
            <button className="btn btn-primary" onClick={handleSave}>Save Vehicle</button>
            <button className="btn btn-secondary" onClick={() => setShowForm(false)}>Cancel</button>
          </div>
        </div>
      )}

      <div className="card">
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Unit</th>
                <th>Plate</th>
                <th>Type</th>
                <th>Make / Model</th>
                <th>Status</th>
                <th>Location</th>
                <th>Certs</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((v) => (
                <tr key={v.id}>
                  <td style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{v.unit_number}</td>
                  <td>{getCountryFlag(v.plate_country)} {v.plate_number}</td>
                  <td>{v.vehicle_type.replace(/_/g, ' ')}</td>
                  <td>{v.make} {v.model} ({v.year})</td>
                  <td><span className={`badge ${getStatusColor(v.status)}`}>{v.status.replace(/_/g, ' ')}</span></td>
                  <td>{v.current_location_name || '-'}</td>
                  <td>
                    {v.ctpat_certified && <span className="badge info" style={{ marginRight: '4px' }}>C-TPAT</span>}
                    {v.hazmat_certified && <span className="badge warning" style={{ marginRight: '4px' }}>HAZMAT</span>}
                    {v.oversize_permitted && <span className="badge purple">OVERSIZE</span>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
