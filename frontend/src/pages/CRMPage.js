import React, { useState, useEffect } from 'react';
import { formatCurrency, getStatusColor } from '../utils/formatters';
import { crmAPI } from '../utils/api';

const demoClients = [
  { id: 1, company_name: 'AutoParts MX', industry: 'Automotive', country: 'MX', city: 'Monterrey', client_type: 'active', client_tier: 'enterprise', primary_service: 'FTL', annual_revenue: 450000, monthly_volume: 35, upsell_potential: 'high', lead_source: 'referral' },
  { id: 2, company_name: 'FreshFoods International', industry: 'Food & Bev', country: 'US', city: 'San Antonio', client_type: 'active', client_tier: 'premium', primary_service: 'Reefer', annual_revenue: 280000, monthly_volume: 20, upsell_potential: 'medium', lead_source: 'trade_show' },
  { id: 3, company_name: 'ChemTech Industries', industry: 'Manufacturing', country: 'MX', city: 'Ciudad Juarez', client_type: 'active', client_tier: 'enterprise', primary_service: 'Hazmat', annual_revenue: 600000, monthly_volume: 45, upsell_potential: 'high', lead_source: 'cold_call' },
  { id: 4, company_name: 'Maple Leaf Distributing', industry: 'Retail', country: 'CA', city: 'Toronto', client_type: 'prospect', client_tier: 'premium', primary_service: 'FTL', annual_revenue: 0, monthly_volume: 0, upsell_potential: 'high', lead_source: 'website' },
  { id: 5, company_name: 'TechnoWare Solutions', industry: 'Manufacturing', country: 'US', city: 'Los Angeles', client_type: 'prospect', client_tier: 'standard', primary_service: 'Small Pkg', annual_revenue: 0, monthly_volume: 0, upsell_potential: 'medium', lead_source: 'website' },
  { id: 6, company_name: 'Minera del Norte', industry: 'Mining', country: 'MX', city: 'Hermosillo', client_type: 'active', client_tier: 'enterprise', primary_service: 'FTL', annual_revenue: 520000, monthly_volume: 30, upsell_potential: 'medium', lead_source: 'partner' },
  { id: 7, company_name: 'Prairie Farms Canada', industry: 'Agriculture', country: 'CA', city: 'Calgary', client_type: 'prospect', client_tier: 'standard', primary_service: 'FTL', annual_revenue: 0, monthly_volume: 0, upsell_potential: 'low', lead_source: 'trade_show' },
  { id: 8, company_name: 'PharmaVida', industry: 'Pharma', country: 'MX', city: 'Guadalajara', client_type: 'active', client_tier: 'premium', primary_service: 'Reefer', annual_revenue: 380000, monthly_volume: 15, upsell_potential: 'high', lead_source: 'referral' },
];

const tierColors = { enterprise: 'purple', premium: 'info', standard: 'neutral', small: 'neutral' };
const upsellColors = { high: 'success', medium: 'warning', low: 'neutral' };

export default function CRMPage() {
  const [clients, setClients] = useState(demoClients);
  const [filter, setFilter] = useState('all');
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ company_name: '', industry: 'manufacturing', country: 'MX', city: '', client_tier: 'enterprise', primary_service: 'inland', lead_source: 'referral', payment_terms: 'Net 30' });

  useEffect(() => {
    crmAPI.getClients().then(data => {
      if (Array.isArray(data) && data.length > 0) setClients(data);
    }).catch(() => {});
  }, []);

  const filtered = filter === 'all' ? clients : clients.filter(c => c.client_type === filter);
  const totalAnnualRev = clients.reduce((s, c) => s + (c.annual_revenue || 0), 0);

  const handleSave = async () => {
    try {
      const newClient = await crmAPI.createClient(form);
      setClients(prev => [...prev, newClient]);
      setShowForm(false);
      setForm({ company_name: '', industry: 'manufacturing', country: 'MX', city: '', client_tier: 'enterprise', primary_service: 'inland', lead_source: 'referral', payment_terms: 'Net 30' });
    } catch (err) {
      alert('Error creating client: ' + err.message);
    }
  };

  return (
    <div>
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon blue">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/></svg>
          </div>
          <div className="stat-info"><h3>{clients.length}</h3><p>Total Clients</p></div>
        </div>
        <div className="stat-card">
          <div className="stat-icon green">$</div>
          <div className="stat-info"><h3>{formatCurrency(totalAnnualRev)}</h3><p>Annual Revenue (Active)</p></div>
        </div>
        <div className="stat-card">
          <div className="stat-icon purple">
            <span style={{ fontSize: '14px' }}>+</span>
          </div>
          <div className="stat-info"><h3>{clients.filter(c => c.client_type === 'prospect').length}</h3><p>Active Prospects</p></div>
        </div>
        <div className="stat-card">
          <div className="stat-icon orange">
            <span style={{ fontSize: '14px' }}>^</span>
          </div>
          <div className="stat-info"><h3>{clients.filter(c => c.upsell_potential === 'high').length}</h3><p>High Upsell Potential</p></div>
        </div>
      </div>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <div style={{ display: 'flex', gap: '8px' }}>
          {['all', 'active', 'prospect', 'inactive'].map(s => (
            <button key={s} className={`btn btn-sm ${filter === s ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setFilter(s)}>
              {s.charAt(0).toUpperCase() + s.slice(1)} ({s === 'all' ? clients.length : clients.filter(c => c.client_type === s).length})
            </button>
          ))}
        </div>
        <button className="btn btn-primary" onClick={() => setShowForm(!showForm)}>+ Add Client</button>
      </div>

      {showForm && (
        <div className="card" style={{ marginBottom: '20px' }}>
          <div className="card-title" style={{ marginBottom: '16px' }}>Add New Client</div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr 1fr', gap: '12px' }}>
            <div className="form-group"><label>Company Name</label><input className="form-input" value={form.company_name} onChange={e => setForm({...form, company_name: e.target.value})} /></div>
            <div className="form-group"><label>Industry</label><select className="form-select" value={form.industry} onChange={e => setForm({...form, industry: e.target.value})}><option>manufacturing</option><option>automotive</option><option>agriculture</option><option>pharma</option><option>retail</option><option>mining</option><option>food_bev</option><option>oil_gas</option></select></div>
            <div className="form-group"><label>Country</label><select className="form-select" value={form.country} onChange={e => setForm({...form, country: e.target.value})}><option>MX</option><option>US</option><option>CA</option></select></div>
            <div className="form-group"><label>City</label><input className="form-input" value={form.city} onChange={e => setForm({...form, city: e.target.value})} /></div>
            <div className="form-group"><label>Tier</label><select className="form-select" value={form.client_tier} onChange={e => setForm({...form, client_tier: e.target.value})}><option>enterprise</option><option>premium</option><option>standard</option><option>small</option></select></div>
            <div className="form-group"><label>Primary Service</label><select className="form-select" value={form.primary_service} onChange={e => setForm({...form, primary_service: e.target.value})}><option value="inland">FTL</option><option value="small_package">Small Package</option><option value="specialized_hazmat">Hazmat</option><option value="specialized_oversize">Oversize</option></select></div>
            <div className="form-group"><label>Lead Source</label><select className="form-select" value={form.lead_source} onChange={e => setForm({...form, lead_source: e.target.value})}><option>referral</option><option>website</option><option>cold_call</option><option>trade_show</option><option>partner</option></select></div>
            <div className="form-group"><label>Payment Terms</label><select className="form-select" value={form.payment_terms} onChange={e => setForm({...form, payment_terms: e.target.value})}><option>Net 30</option><option>Net 15</option><option>Net 60</option><option>COD</option></select></div>
          </div>
          <div style={{ display: 'flex', gap: '8px', marginTop: '12px' }}>
            <button className="btn btn-primary" onClick={handleSave}>Save Client</button>
            <button className="btn btn-secondary" onClick={() => setShowForm(false)}>Cancel</button>
          </div>
        </div>
      )}

      <div className="card">
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Company</th>
                <th>Industry</th>
                <th>Location</th>
                <th>Type</th>
                <th>Tier</th>
                <th>Primary Service</th>
                <th>Annual Revenue</th>
                <th>Monthly Vol.</th>
                <th>Upsell</th>
                <th>Source</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map(c => (
                <tr key={c.id}>
                  <td style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{c.company_name}</td>
                  <td>{c.industry}</td>
                  <td>{c.city}, {c.country}</td>
                  <td><span className={`badge ${getStatusColor(c.client_type)}`}>{c.client_type}</span></td>
                  <td><span className={`badge ${tierColors[c.client_tier] || 'neutral'}`}>{c.client_tier}</span></td>
                  <td>{c.primary_service}</td>
                  <td style={{ fontWeight: 600, color: (c.annual_revenue || 0) > 0 ? 'var(--accent-green)' : 'var(--text-muted)' }}>{(c.annual_revenue || 0) > 0 ? formatCurrency(c.annual_revenue) : '-'}</td>
                  <td>{(c.monthly_volume || 0) > 0 ? `${c.monthly_volume} loads` : '-'}</td>
                  <td><span className={`badge ${upsellColors[c.upsell_potential] || 'neutral'}`}>{c.upsell_potential || '-'}</span></td>
                  <td style={{ fontSize: '11px', color: 'var(--text-muted)' }}>{c.lead_source}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
