import React, { useState, useEffect } from 'react';
import { formatCurrency } from '../utils/formatters';
import { crmAPI } from '../utils/api';

const demoPipeline = {
  acquisition: [
    { stage: 'Lead', count: 1, value: 45000, weighted: 4500, opportunities: [
      { title: 'TechnoWare - Small package cross-border', value: 45000, probability: 10, client: 'TechnoWare Solutions', service: 'small_package' },
    ]},
    { stage: 'Qualified', count: 2, value: 445000, weighted: 116000, opportunities: [
      { title: 'Maple Leaf - New FTL contract MX-CA', value: 350000, probability: 25, client: 'Maple Leaf Distributing', service: 'FTL' },
      { title: 'PharmaVida - Temperature-controlled lanes', value: 95000, probability: 30, client: 'PharmaVida', service: 'Reefer' },
    ]},
    { stage: 'Proposal Sent', count: 2, value: 260000, weighted: 130000, opportunities: [
      { title: 'FreshFoods - Reefer lanes MX to US', value: 85000, probability: 50, client: 'FreshFoods International', service: 'FTL' },
      { title: 'Minera del Norte - Intermodal pilot', value: 175000, probability: 50, client: 'Minera del Norte', service: 'Intermodal' },
    ]},
    { stage: 'Negotiation', count: 2, value: 320000, weighted: 214000, opportunities: [
      { title: 'AutoParts MX - Oversize transport expansion', value: 120000, probability: 70, client: 'AutoParts MX', service: 'Oversize' },
      { title: 'ChemTech - Hazmat corridor expansion', value: 200000, probability: 65, client: 'ChemTech Industries', service: 'Hazmat' },
    ]},
  ],
  expansion: [
    { stage: 'Onboarded', count: 4, value: 0, weighted: 0, description: '4 active clients fully onboarded' },
    { stage: 'Cross-Sell', count: 2, value: 295000, weighted: 118000, description: 'Intermodal + Oversize expansion' },
    { stage: 'Upsell', count: 3, value: 380000, weighted: 201000, description: 'Volume and lane expansion' },
    { stage: 'Advocate', count: 1, value: 0, weighted: 0, description: '1 client actively referring' },
  ],
};

const demoQuarterly = [
  { quarter: 'Q1-2026', opportunities: 3, total_pipeline: 365000, weighted_value: 148500, committed: 0, best_case: 85000 },
  { quarter: 'Q2-2026', opportunities: 4, total_pipeline: 705000, weighted_value: 316000, committed: 320000, best_case: 580000 },
  { quarter: 'Q3-2026', opportunities: 0, total_pipeline: 0, weighted_value: 0, committed: 0, best_case: 0 },
  { quarter: 'Q4-2026', opportunities: 0, total_pipeline: 0, weighted_value: 0, committed: 0, best_case: 0 },
];

export default function PipelinePage() {
  const [view, setView] = useState('pipeline');
  const [pipeline, setPipeline] = useState(demoPipeline);
  const [quarterly, setQuarterly] = useState(demoQuarterly);

  useEffect(() => {
    crmAPI.getOpportunities().then(data => {
      if (Array.isArray(data) && data.length > 0) {
        // Pipeline data will come from API when available
      }
    }).catch(() => {});
  }, []);

  const totalPipeline = pipeline.acquisition.reduce((s, st) => s + st.value, 0);
  const totalWeighted = pipeline.acquisition.reduce((s, st) => s + st.weighted, 0);

  return (
    <div>
      {/* View Tabs */}
      <div style={{ display: 'flex', gap: '8px', marginBottom: '20px' }}>
        {['pipeline', 'bowtie', 'forecast'].map(v => (
          <button key={v} className={`btn btn-sm ${view === v ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setView(v)}>
            {v === 'pipeline' ? 'Pipeline Board' : v === 'bowtie' ? 'Bow-Tie View' : 'Quarterly Forecast'}
          </button>
        ))}
      </div>

      {/* Stats */}
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon blue">$</div>
          <div className="stat-info"><h3>{formatCurrency(totalPipeline)}</h3><p>Total Pipeline</p></div>
        </div>
        <div className="stat-card">
          <div className="stat-icon green">$</div>
          <div className="stat-info"><h3>{formatCurrency(totalWeighted)}</h3><p>Weighted Value</p></div>
        </div>
        <div className="stat-card">
          <div className="stat-icon purple">#</div>
          <div className="stat-info"><h3>7</h3><p>Open Opportunities</p></div>
        </div>
        <div className="stat-card">
          <div className="stat-icon cyan">%</div>
          <div className="stat-info"><h3>43%</h3><p>Avg Win Rate</p></div>
        </div>
      </div>

      {/* Pipeline Board */}
      {view === 'pipeline' && (
        <div className="pipeline-container">
          {pipeline.acquisition.map((stage) => (
            <div className="pipeline-stage" key={stage.stage}>
              <div className="pipeline-stage-header">
                <div>
                  <div className="pipeline-stage-name">{stage.stage}</div>
                  <div style={{ fontSize: '12px', color: 'var(--accent-green)', fontWeight: 600 }}>{formatCurrency(stage.value)}</div>
                </div>
                <div className="pipeline-stage-count">{stage.count}</div>
              </div>
              {stage.opportunities && stage.opportunities.map((opp, i) => (
                <div className="pipeline-deal" key={i}>
                  <div className="pipeline-deal-title">{opp.title}</div>
                  <div className="pipeline-deal-value">{formatCurrency(opp.value)}</div>
                  <div className="pipeline-deal-client">{opp.client} - {opp.service}</div>
                  <div style={{ marginTop: '6px' }}>
                    <div className="progress-bar">
                      <div className="progress-fill" style={{ width: `${opp.probability}%`, background: opp.probability > 60 ? 'var(--accent-green)' : opp.probability > 30 ? 'var(--accent-yellow)' : 'var(--accent-orange)' }}></div>
                    </div>
                    <span style={{ fontSize: '10px', color: 'var(--text-muted)' }}>{opp.probability}% probability</span>
                  </div>
                </div>
              ))}
            </div>
          ))}
        </div>
      )}

      {/* Bow-Tie View */}
      {view === 'bowtie' && (
        <div className="card">
          <div className="card-title" style={{ marginBottom: '20px', textAlign: 'center' }}>Bow-Tie Revenue Model</div>
          <div className="bowtie-container">
            {/* Left side - Acquisition */}
            <div className="bowtie-side">
              {pipeline.acquisition.map((stage, i) => {
                const widths = [100, 160, 200, 240];
                return (
                  <div key={stage.stage} className="bowtie-bar" style={{
                    width: `${widths[i]}px`,
                    background: `rgba(74, 144, 217, ${0.4 + i * 0.15})`,
                    marginLeft: 'auto',
                    borderRadius: '4px 0 0 4px',
                  }}>
                    <span style={{ marginRight: 'auto' }}>{stage.stage}</span>
                    <span>{stage.count}</span>
                  </div>
                );
              })}
            </div>

            {/* Center - Closed Won */}
            <div className="bowtie-center">
              Closed<br/>Won
            </div>

            {/* Right side - Expansion */}
            <div className="bowtie-side">
              {pipeline.expansion.map((stage, i) => {
                const widths = [240, 200, 160, 100];
                return (
                  <div key={stage.stage} className="bowtie-bar" style={{
                    width: `${widths[i]}px`,
                    background: `rgba(52, 199, 89, ${0.4 + i * 0.15})`,
                    borderRadius: '0 4px 4px 0',
                  }}>
                    <span>{stage.stage}</span>
                    <span style={{ marginLeft: 'auto' }}>{stage.count}</span>
                  </div>
                );
              })}
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px', marginTop: '24px' }}>
            <div>
              <h4 style={{ fontSize: '13px', color: 'var(--accent-blue)', marginBottom: '8px' }}>Acquisition Pipeline</h4>
              {pipeline.acquisition.map(s => (
                <div key={s.stage} style={{ display: 'flex', justifyContent: 'space-between', padding: '6px 0', borderBottom: '1px solid var(--border)' }}>
                  <span style={{ fontSize: '13px' }}>{s.stage} ({s.count})</span>
                  <span style={{ fontSize: '13px', fontWeight: 600 }}>{formatCurrency(s.value)}</span>
                </div>
              ))}
            </div>
            <div>
              <h4 style={{ fontSize: '13px', color: 'var(--accent-green)', marginBottom: '8px' }}>Expansion Pipeline</h4>
              {pipeline.expansion.map(s => (
                <div key={s.stage} style={{ display: 'flex', justifyContent: 'space-between', padding: '6px 0', borderBottom: '1px solid var(--border)' }}>
                  <span style={{ fontSize: '13px' }}>{s.stage} ({s.count})</span>
                  <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>{s.description}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Service Category Breakdown */}
          <div style={{ marginTop: '24px' }}>
            <h4 style={{ fontSize: '13px', color: 'var(--text-secondary)', marginBottom: '12px' }}>Pipeline by Service Category</h4>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '12px' }}>
              {[
                { service: 'Full Truckload (FTL)', value: 435000, deals: 2, color: 'var(--accent-blue)' },
                { service: 'Hazmat Transport', value: 200000, deals: 1, color: 'var(--accent-red)' },
                { service: 'Oversize', value: 120000, deals: 1, color: 'var(--accent-purple)' },
                { service: 'Intermodal', value: 175000, deals: 1, color: 'var(--accent-cyan)' },
                { service: 'Small Package', value: 45000, deals: 1, color: 'var(--accent-yellow)' },
                { service: 'Refrigerated', value: 95000, deals: 1, color: 'var(--accent-green)' },
              ].map(s => (
                <div key={s.service} style={{ padding: '12px', background: 'var(--bg-hover)', borderRadius: 'var(--radius-md)', borderLeft: `3px solid ${s.color}` }}>
                  <div style={{ fontSize: '12px', color: 'var(--text-muted)' }}>{s.service}</div>
                  <div style={{ fontSize: '18px', fontWeight: 700, marginTop: '4px' }}>{formatCurrency(s.value)}</div>
                  <div style={{ fontSize: '11px', color: 'var(--text-muted)' }}>{s.deals} deal(s)</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Quarterly Forecast */}
      {view === 'forecast' && (
        <div className="card">
          <div className="card-title" style={{ marginBottom: '20px' }}>Quarterly Forecast</div>
          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>Quarter</th>
                  <th>Opportunities</th>
                  <th>Total Pipeline</th>
                  <th>Weighted Value</th>
                  <th>Committed (80%+)</th>
                  <th>Best Case (50%+)</th>
                </tr>
              </thead>
              <tbody>
                {quarterly.map(q => (
                  <tr key={q.quarter}>
                    <td style={{ fontWeight: 600, color: 'var(--text-primary)', fontSize: '14px' }}>{q.quarter}</td>
                    <td>{q.opportunities}</td>
                    <td style={{ fontWeight: 600 }}>{formatCurrency(q.total_pipeline)}</td>
                    <td style={{ color: 'var(--accent-blue)', fontWeight: 600 }}>{formatCurrency(q.weighted_value)}</td>
                    <td style={{ color: 'var(--accent-green)', fontWeight: 600 }}>{formatCurrency(q.committed)}</td>
                    <td style={{ color: 'var(--accent-cyan)', fontWeight: 600 }}>{formatCurrency(q.best_case)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Visual forecast bars */}
          <div style={{ marginTop: '20px' }}>
            {quarterly.map(q => {
              const maxVal = Math.max(...quarterly.map(x => x.total_pipeline)) || 1;
              return (
                <div key={q.quarter} style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '12px' }}>
                  <span style={{ width: '60px', fontSize: '13px', fontWeight: 600 }}>{q.quarter}</span>
                  <div style={{ flex: 1 }}>
                    <div className="progress-bar" style={{ height: '20px', position: 'relative' }}>
                      <div className="progress-fill" style={{ width: `${(q.total_pipeline / maxVal) * 100}%`, background: 'rgba(74, 144, 217, 0.3)', position: 'absolute' }}></div>
                      <div className="progress-fill" style={{ width: `${(q.best_case / maxVal) * 100}%`, background: 'rgba(50, 212, 222, 0.5)', position: 'absolute' }}></div>
                      <div className="progress-fill" style={{ width: `${(q.committed / maxVal) * 100}%`, background: 'var(--accent-green)', position: 'absolute' }}></div>
                    </div>
                  </div>
                  <span style={{ width: '80px', fontSize: '13px', fontWeight: 600, textAlign: 'right' }}>
                    {formatCurrency(q.weighted_value)}
                  </span>
                </div>
              );
            })}
            <div style={{ display: 'flex', gap: '16px', marginTop: '8px', fontSize: '11px', color: 'var(--text-muted)' }}>
              <span><span style={{ display: 'inline-block', width: '12px', height: '12px', background: 'var(--accent-green)', borderRadius: '2px', marginRight: '4px', verticalAlign: 'middle' }}></span>Committed</span>
              <span><span style={{ display: 'inline-block', width: '12px', height: '12px', background: 'rgba(50, 212, 222, 0.5)', borderRadius: '2px', marginRight: '4px', verticalAlign: 'middle' }}></span>Best Case</span>
              <span><span style={{ display: 'inline-block', width: '12px', height: '12px', background: 'rgba(74, 144, 217, 0.3)', borderRadius: '2px', marginRight: '4px', verticalAlign: 'middle' }}></span>Total Pipeline</span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
