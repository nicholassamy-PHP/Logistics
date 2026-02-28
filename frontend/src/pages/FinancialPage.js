import React, { useState, useEffect } from 'react';
import { formatCurrency, getStatusColor } from '../utils/formatters';
import { financialAPI } from '../utils/api';

const demoInvoices = [
  { id: 1, invoice_number: 'INV-2025-001', client: 'AutoParts MX', total: 12500, status: 'paid', issue_date: '2025-12-01', due_date: '2025-12-31', currency: 'USD' },
  { id: 2, invoice_number: 'INV-2025-002', client: 'FreshFoods International', total: 8200, status: 'sent', issue_date: '2025-12-05', due_date: '2026-01-04', currency: 'USD' },
  { id: 3, invoice_number: 'INV-2025-003', client: 'ChemTech Industries', total: 18900, status: 'overdue', issue_date: '2025-11-15', due_date: '2025-12-15', currency: 'USD' },
  { id: 4, invoice_number: 'INV-2025-004', client: 'Minera del Norte', total: 22300, status: 'paid', issue_date: '2025-12-10', due_date: '2026-01-09', currency: 'USD' },
  { id: 5, invoice_number: 'INV-2025-005', client: 'PharmaVida', total: 15100, status: 'sent', issue_date: '2025-12-15', due_date: '2026-01-14', currency: 'USD' },
];

const demoExpenses = [
  { id: 1, category: 'fuel', description: 'Diesel - Laredo corridor', amount: 4200, date: '2025-12-18', vendor: 'Pemex', trip: 'TRP-001' },
  { id: 2, category: 'tolls', description: 'Highway tolls MX Route 85', amount: 850, date: '2025-12-18', vendor: 'CAPUFE', trip: 'TRP-001' },
  { id: 3, category: 'food', description: 'Driver meal allowance', amount: 120, date: '2025-12-17', vendor: '-', trip: 'TRP-001' },
  { id: 4, category: 'customs', description: 'Customs brokerage fee', amount: 350, date: '2025-12-16', vendor: 'Border Customs Inc', trip: 'TRP-002' },
  { id: 5, category: 'maintenance', description: 'Brake pad replacement TRK-005', amount: 1800, date: '2025-12-15', vendor: 'FleetService MX', trip: '-' },
  { id: 6, category: 'insurance', description: 'Cargo insurance - Hazmat', amount: 2200, date: '2025-12-14', vendor: 'Seguros Atlas', trip: 'TRP-002' },
];

const demoFixedCosts = [
  { name: 'Office Lease - Monterrey HQ', category: 'rent', amount: 4500, frequency: 'monthly' },
  { name: 'Office Lease - Laredo Ops', category: 'rent', amount: 3200, frequency: 'monthly' },
  { name: 'Fleet Insurance Premium', category: 'insurance', amount: 12000, frequency: 'monthly' },
  { name: 'TMS Software License', category: 'software', amount: 1800, frequency: 'monthly' },
  { name: 'GPS Tracking Subscription', category: 'software', amount: 950, frequency: 'monthly' },
  { name: 'Customs Broker Retainer', category: 'permits', amount: 2500, frequency: 'monthly' },
];

export default function FinancialPage() {
  const [activeTab, setActiveTab] = useState('overview');
  const [showExpenseForm, setShowExpenseForm] = useState(false);
  const [invoices, setInvoices] = useState(demoInvoices);
  const [expenses, setExpenses] = useState(demoExpenses);
  const [fixedCosts, setFixedCosts] = useState(demoFixedCosts);
  const [expenseForm, setExpenseForm] = useState({ category: 'fuel', amount: '', currency: 'USD', vendor: '', description: '' });

  useEffect(() => {
    financialAPI.getInvoices().then(data => {
      if (Array.isArray(data) && data.length > 0) setInvoices(data);
    }).catch(() => {});
    financialAPI.getExpenses().then(data => {
      if (Array.isArray(data) && data.length > 0) setExpenses(data);
    }).catch(() => {});
    financialAPI.getFixedCosts().then(data => {
      if (Array.isArray(data) && data.length > 0) setFixedCosts(data);
    }).catch(() => {});
  }, []);

  const totalFixedMonthly = fixedCosts.reduce((sum, c) => sum + c.amount, 0);

  const handleSaveExpense = async () => {
    try {
      const payload = { ...expenseForm };
      if (payload.amount) payload.amount = parseFloat(payload.amount);
      const newExpense = await financialAPI.createExpense(payload);
      setExpenses(prev => [...prev, newExpense]);
      setShowExpenseForm(false);
      setExpenseForm({ category: 'fuel', amount: '', currency: 'USD', vendor: '', description: '' });
    } catch (err) {
      alert('Error creating expense: ' + err.message);
    }
  };

  return (
    <div>
      {/* Tabs */}
      <div style={{ display: 'flex', gap: '4px', marginBottom: '20px', borderBottom: '1px solid var(--border)', paddingBottom: '12px' }}>
        {['overview', 'invoices', 'expenses', 'fixed_costs'].map(tab => (
          <button
            key={tab}
            className={`btn btn-sm ${activeTab === tab ? 'btn-primary' : 'btn-secondary'}`}
            onClick={() => setActiveTab(tab)}
          >
            {tab.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
          </button>
        ))}
      </div>

      {activeTab === 'overview' && (
        <>
          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-icon green">$</div>
              <div className="stat-info"><h3>{formatCurrency(385000)}</h3><p>Monthly Revenue</p></div>
            </div>
            <div className="stat-card">
              <div className="stat-icon red">$</div>
              <div className="stat-info"><h3>{formatCurrency(198000)}</h3><p>Monthly Expenses</p></div>
            </div>
            <div className="stat-card">
              <div className="stat-icon orange">$</div>
              <div className="stat-info"><h3>{formatCurrency(totalFixedMonthly)}</h3><p>Fixed Costs/Month</p></div>
            </div>
            <div className="stat-card">
              <div className="stat-icon cyan">$</div>
              <div className="stat-info"><h3>{formatCurrency(385000 - 198000 - totalFixedMonthly)}</h3><p>Net Profit</p></div>
            </div>
          </div>

          <div className="content-grid">
            <div className="card">
              <div className="card-title" style={{ marginBottom: '12px' }}>Expense Breakdown</div>
              {[
                { label: 'Fuel', amount: 82000, pct: 41, color: 'var(--accent-blue)' },
                { label: 'Driver Pay', amount: 45000, pct: 23, color: 'var(--accent-purple)' },
                { label: 'Tolls', amount: 22000, pct: 11, color: 'var(--accent-cyan)' },
                { label: 'Maintenance', amount: 18000, pct: 9, color: 'var(--accent-orange)' },
                { label: 'Customs/Border', amount: 15000, pct: 8, color: 'var(--accent-yellow)' },
                { label: 'Insurance', amount: 10000, pct: 5, color: 'var(--accent-green)' },
                { label: 'Other', amount: 6000, pct: 3, color: 'var(--text-muted)' },
              ].map(item => (
                <div key={item.label} style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '8px' }}>
                  <span style={{ fontSize: '12px', width: '90px', color: 'var(--text-secondary)' }}>{item.label}</span>
                  <div className="progress-bar" style={{ flex: 1 }}>
                    <div className="progress-fill" style={{ width: `${item.pct}%`, background: item.color }}></div>
                  </div>
                  <span style={{ fontSize: '12px', fontWeight: 600, width: '70px', textAlign: 'right' }}>{formatCurrency(item.amount)}</span>
                </div>
              ))}
            </div>

            <div className="card">
              <div className="card-title" style={{ marginBottom: '12px' }}>Revenue by Service</div>
              {[
                { label: 'Full Truckload (FTL)', amount: 195000, pct: 51 },
                { label: 'Hazmat Transport', amount: 72000, pct: 19 },
                { label: 'Refrigerated', amount: 55000, pct: 14 },
                { label: 'Small Package', amount: 28000, pct: 7 },
                { label: 'Oversize', amount: 22000, pct: 6 },
                { label: 'Other Services', amount: 13000, pct: 3 },
              ].map(item => (
                <div key={item.label} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
                  <span style={{ fontSize: '13px' }}>{item.label}</span>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <span style={{ fontSize: '11px', color: 'var(--text-muted)' }}>{item.pct}%</span>
                    <span style={{ fontSize: '13px', fontWeight: 600, color: 'var(--accent-green)' }}>{formatCurrency(item.amount)}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </>
      )}

      {activeTab === 'invoices' && (
        <div className="card">
          <div className="card-header">
            <div className="card-title">Invoices</div>
            <button className="btn btn-primary btn-sm">+ New Invoice</button>
          </div>
          <div className="table-container">
            <table>
              <thead>
                <tr><th>Invoice #</th><th>Client</th><th>Amount</th><th>Status</th><th>Issued</th><th>Due</th></tr>
              </thead>
              <tbody>
                {invoices.map(inv => (
                  <tr key={inv.id}>
                    <td style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{inv.invoice_number}</td>
                    <td>{inv.client}</td>
                    <td style={{ fontWeight: 600 }}>{formatCurrency(inv.total)}</td>
                    <td><span className={`badge ${getStatusColor(inv.status)}`}>{inv.status}</span></td>
                    <td>{inv.issue_date}</td>
                    <td>{inv.due_date}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {activeTab === 'expenses' && (
        <div className="card">
          <div className="card-header">
            <div className="card-title">Expenses</div>
            <button className="btn btn-primary btn-sm" onClick={() => setShowExpenseForm(!showExpenseForm)}>+ Log Expense</button>
          </div>
          {showExpenseForm && (
            <div style={{ marginBottom: '16px', padding: '16px', background: 'var(--bg-hover)', borderRadius: 'var(--radius-md)' }}>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr 1fr', gap: '12px' }}>
                <div className="form-group"><label>Category</label><select className="form-select" value={expenseForm.category} onChange={e => setExpenseForm({...expenseForm, category: e.target.value})}><option>fuel</option><option>tolls</option><option>food</option><option>lodging</option><option>maintenance</option><option>customs</option><option>insurance</option><option>other</option></select></div>
                <div className="form-group"><label>Amount (USD)</label><input className="form-input" type="number" value={expenseForm.amount} onChange={e => setExpenseForm({...expenseForm, amount: e.target.value})} /></div>
                <div className="form-group"><label>Currency</label><select className="form-select" value={expenseForm.currency} onChange={e => setExpenseForm({...expenseForm, currency: e.target.value})}><option>USD</option><option>MXN</option><option>CAD</option></select></div>
                <div className="form-group"><label>Vendor</label><input className="form-input" value={expenseForm.vendor} onChange={e => setExpenseForm({...expenseForm, vendor: e.target.value})} /></div>
              </div>
              <button className="btn btn-primary btn-sm" style={{ marginTop: '8px' }} onClick={handleSaveExpense}>Save</button>
            </div>
          )}
          <div className="table-container">
            <table>
              <thead>
                <tr><th>Category</th><th>Description</th><th>Amount</th><th>Date</th><th>Vendor</th><th>Trip</th></tr>
              </thead>
              <tbody>
                {expenses.map(exp => (
                  <tr key={exp.id}>
                    <td><span className="badge info">{exp.category}</span></td>
                    <td>{exp.description}</td>
                    <td style={{ fontWeight: 600, color: 'var(--accent-orange)' }}>{formatCurrency(exp.amount)}</td>
                    <td>{exp.date}</td>
                    <td>{exp.vendor}</td>
                    <td>{exp.trip}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {activeTab === 'fixed_costs' && (
        <div className="card">
          <div className="card-header">
            <div className="card-title">Fixed Costs</div>
            <button className="btn btn-primary btn-sm">+ Add Fixed Cost</button>
          </div>
          <div className="table-container">
            <table>
              <thead>
                <tr><th>Name</th><th>Category</th><th>Amount</th><th>Frequency</th></tr>
              </thead>
              <tbody>
                {fixedCosts.map((fc, i) => (
                  <tr key={i}>
                    <td style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{fc.name}</td>
                    <td><span className="badge neutral">{fc.category}</span></td>
                    <td style={{ fontWeight: 600 }}>{formatCurrency(fc.amount)}</td>
                    <td>{fc.frequency}</td>
                  </tr>
                ))}
                <tr style={{ background: 'var(--bg-hover)' }}>
                  <td colSpan="2" style={{ fontWeight: 700, color: 'var(--text-primary)' }}>Total Monthly Fixed Costs</td>
                  <td style={{ fontWeight: 700, color: 'var(--accent-orange)', fontSize: '16px' }}>{formatCurrency(totalFixedMonthly)}</td>
                  <td></td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
