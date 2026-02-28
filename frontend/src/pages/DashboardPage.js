import React, { useState, useEffect } from 'react';
import { formatCurrency, formatNumber } from '../utils/formatters';
import { fleetAPI, financialAPI, crmAPI, aiAPI } from '../utils/api';

// Fallback demo data
const demoStats = {
  vehicles: { total: 48, in_transit: 22, available: 18, maintenance: 5, at_border: 3 },
  drivers: { total: 52, on_trip: 24, available: 28 },
  trips: { active: 22, deliveries_today: 7 },
};

const demoFinancial = {
  revenue: { total: 385000, from_trips: 340000, invoices_paid: 290000 },
  expenses: { total: 198000, trip_costs: 145000, monthly_fixed_costs: 25750 },
  profit: { gross: 187000, net_estimate: 161250 },
  receivables: { outstanding: 128000, overdue: 34000 },
};

const demoCRM = {
  totals: { total_pipeline_value: 1070000, weighted_pipeline_value: 464000, total_opportunities: 7 },
};

const demoInsights = [
  { type: 'warning', category: 'fleet', title: 'Maintenance Overdue', message: '2 vehicle(s) have overdue maintenance schedules.' },
  { type: 'alert', category: 'financial', title: 'Overdue Invoices', message: '3 overdue invoice(s) totaling $34,000.' },
  { type: 'info', category: 'crm', title: 'Deals Closing This Week', message: '2 opportunity(ies) worth $320,000 expected to close this week.' },
  { type: 'info', category: 'operations', title: 'Border Crossings', message: '3 shipment(s) currently at border awaiting clearance.' },
];

const demoTrend = [
  { month: '2025-07', revenue: 310000, expenses: 175000, profit: 135000 },
  { month: '2025-08', revenue: 328000, expenses: 182000, profit: 146000 },
  { month: '2025-09', revenue: 345000, expenses: 190000, profit: 155000 },
  { month: '2025-10', revenue: 355000, expenses: 185000, profit: 170000 },
  { month: '2025-11', revenue: 372000, expenses: 195000, profit: 177000 },
  { month: '2025-12', revenue: 385000, expenses: 198000, profit: 187000 },
];

export default function DashboardPage() {
  const [stats, setStats] = useState(demoStats);
  const [financial, setFinancial] = useState(demoFinancial);
  const [crm, setCrm] = useState(demoCRM);
  const [insights, setInsights] = useState(demoInsights);
  const [trend, setTrend] = useState(demoTrend);

  useEffect(() => {
    fleetAPI.dashboardStats().then(setStats).catch(() => {});
    financialAPI.summary('month').then(setFinancial).catch(() => {});
    crmAPI.pipelineDashboard().then(setCrm).catch(() => {});
    aiAPI.insights().then(data => {
      if (data.insights && data.insights.length > 0) setInsights(data.insights);
    }).catch(() => {});
    financialAPI.monthlyTrend(6).then(data => {
      if (Array.isArray(data) && data.length > 0) setTrend(data);
    }).catch(() => {});
  }, []);

  const maxRevenue = Math.max(...trend.map(t => t.revenue));

  return (
    <div>
      {/* KPI Stats */}
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon blue">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M1 3h15v13H1z"/><path d="M16 8h4l3 3v5h-7V8z"/><circle cx="5.5" cy="18.5" r="2.5"/><circle cx="18.5" cy="18.5" r="2.5"/></svg>
          </div>
          <div className="stat-info">
            <h3>{stats.vehicles.total}</h3>
            <p>Total Vehicles</p>
            <div className="stat-change positive">{stats.vehicles.in_transit} in transit</div>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon green">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>
          </div>
          <div className="stat-info">
            <h3>{formatCurrency(financial.revenue.total)}</h3>
            <p>Monthly Revenue</p>
            <div className="stat-change positive">+3.5% vs last month</div>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon purple">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>
          </div>
          <div className="stat-info">
            <h3>{formatCurrency(crm.totals.weighted_pipeline_value)}</h3>
            <p>Weighted Pipeline</p>
            <div className="stat-change positive">{crm.totals.total_opportunities} opportunities</div>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon cyan">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="2"/><path d="M16.24 7.76a6 6 0 0 1 0 8.49m-8.48-.01a6 6 0 0 1 0-8.49"/></svg>
          </div>
          <div className="stat-info">
            <h3>{stats.trips.active}</h3>
            <p>Active Trips</p>
            <div className="stat-change positive">{stats.trips.deliveries_today} delivered today</div>
          </div>
        </div>
      </div>

      <div className="content-grid">
        {/* Revenue Trend */}
        <div className="card">
          <div className="card-header">
            <div>
              <div className="card-title">Revenue Trend (6 Months)</div>
              <div className="card-subtitle">Monthly revenue vs expenses</div>
            </div>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            {trend.map((t) => (
              <div key={t.month} style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                <span style={{ fontSize: '11px', color: 'var(--text-muted)', width: '60px' }}>
                  {t.month.split('-')[1]}/{t.month.split('-')[0].slice(2)}
                </span>
                <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: '2px' }}>
                  <div className="progress-bar" style={{ height: '8px' }}>
                    <div className="progress-fill" style={{ width: `${(t.revenue / maxRevenue) * 100}%`, background: 'var(--accent-blue)' }}></div>
                  </div>
                  <div className="progress-bar" style={{ height: '5px' }}>
                    <div className="progress-fill" style={{ width: `${(t.expenses / maxRevenue) * 100}%`, background: 'var(--accent-orange)' }}></div>
                  </div>
                </div>
                <span style={{ fontSize: '12px', fontWeight: 600, width: '70px', textAlign: 'right', color: 'var(--accent-green)' }}>
                  {formatCurrency(t.profit)}
                </span>
              </div>
            ))}
            <div style={{ display: 'flex', gap: '16px', marginTop: '8px', fontSize: '11px' }}>
              <span><span style={{ color: 'var(--accent-blue)' }}>---</span> Revenue</span>
              <span><span style={{ color: 'var(--accent-orange)' }}>---</span> Expenses</span>
              <span><span style={{ color: 'var(--accent-green)' }}>---</span> Profit</span>
            </div>
          </div>
        </div>

        {/* AI Insights */}
        <div className="card">
          <div className="card-header">
            <div>
              <div className="card-title">AI Insights & Alerts</div>
              <div className="card-subtitle">Automated system monitoring</div>
            </div>
          </div>
          {insights.map((insight, i) => (
            <div key={i} className={`insight-item ${insight.type}`}>
              <div>
                <div className="insight-title">{insight.title}</div>
                <div className="insight-message">{insight.message}</div>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="content-grid three-col">
        {/* Fleet Status */}
        <div className="card">
          <div className="card-header">
            <div className="card-title">Fleet Status</div>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            {[
              { label: 'Available', value: stats.vehicles.available, color: 'var(--accent-green)' },
              { label: 'In Transit', value: stats.vehicles.in_transit, color: 'var(--accent-blue)' },
              { label: 'At Border', value: stats.vehicles.at_border, color: 'var(--accent-yellow)' },
              { label: 'Maintenance', value: stats.vehicles.maintenance, color: 'var(--accent-orange)' },
            ].map((item) => (
              <div key={item.label} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <div style={{ width: '8px', height: '8px', borderRadius: '50%', background: item.color }}></div>
                  <span style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>{item.label}</span>
                </div>
                <span style={{ fontSize: '16px', fontWeight: 700 }}>{item.value}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Financial Quick Look */}
        <div className="card">
          <div className="card-header">
            <div className="card-title">P&L This Month</div>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>Revenue</span>
              <span style={{ fontWeight: 600, color: 'var(--accent-green)' }}>{formatCurrency(financial.revenue.total)}</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>Expenses</span>
              <span style={{ fontWeight: 600, color: 'var(--accent-red)' }}>-{formatCurrency(financial.expenses.total)}</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>Fixed Costs</span>
              <span style={{ fontWeight: 600, color: 'var(--accent-orange)' }}>-{formatCurrency(financial.expenses.monthly_fixed_costs)}</span>
            </div>
            <hr style={{ border: 'none', borderTop: '1px solid var(--border)' }} />
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ fontSize: '13px', fontWeight: 600 }}>Net Profit</span>
              <span style={{ fontSize: '18px', fontWeight: 700, color: 'var(--accent-green)' }}>{formatCurrency(financial.profit.net_estimate)}</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>Outstanding</span>
              <span style={{ fontWeight: 600, color: 'var(--accent-yellow)' }}>{formatCurrency(financial.receivables.outstanding)}</span>
            </div>
          </div>
        </div>

        {/* Corridor Map Placeholder */}
        <div className="card">
          <div className="card-header">
            <div className="card-title">MX-US-CA Corridor</div>
          </div>
          <div className="map-placeholder">
            <div style={{ textAlign: 'center', zIndex: 1 }}>
              <div style={{ fontSize: '32px', marginBottom: '8px' }}>MX - US - CA</div>
              <div style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
                Live fleet tracking map<br />
                {stats.vehicles.in_transit} vehicles in transit
              </div>
              <div style={{ display: 'flex', gap: '12px', justifyContent: 'center', marginTop: '16px' }}>
                {['Laredo', 'El Paso', 'Nogales', 'Detroit'].map(port => (
                  <span key={port} style={{ fontSize: '10px', padding: '3px 8px', background: 'var(--bg-hover)', borderRadius: '10px', color: 'var(--accent-cyan)' }}>
                    {port}
                  </span>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
