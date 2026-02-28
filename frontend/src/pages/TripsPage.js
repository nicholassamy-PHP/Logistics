import React, { useState, useEffect } from 'react';
import { formatCurrency, formatDateTime, getStatusColor } from '../utils/formatters';
import { fleetAPI } from '../utils/api';

const demoTrips = [
  { id: 1, trip_number: 'TRP-2025-001', vehicle: 'TRK-002', driver: 'Miguel Torres', origin_name: 'Monterrey, NL', destination_name: 'Dallas, TX', status: 'in_transit', border_crossing_point: 'Laredo', scheduled_departure: '2025-12-18T06:00:00', scheduled_arrival: '2025-12-19T14:00:00', revenue: 4500, total_cost: 2800 },
  { id: 2, trip_number: 'TRP-2025-002', vehicle: 'TRK-004', driver: 'Roberto Garcia', origin_name: 'Ciudad Juarez, CHIH', destination_name: 'El Paso, TX', status: 'at_border', border_crossing_point: 'El Paso', scheduled_departure: '2025-12-18T08:00:00', scheduled_arrival: '2025-12-18T16:00:00', revenue: 2200, total_cost: 1100 },
  { id: 3, trip_number: 'TRP-2025-003', vehicle: 'TRK-001', driver: 'Carlos Mendoza', origin_name: 'Guadalajara, JAL', destination_name: 'San Antonio, TX', status: 'planned', border_crossing_point: 'Laredo', scheduled_departure: '2025-12-20T05:00:00', scheduled_arrival: '2025-12-22T10:00:00', revenue: 6800, total_cost: 0 },
  { id: 4, trip_number: 'TRP-2025-004', vehicle: 'TRK-007', driver: 'James Wilson', origin_name: 'Detroit, MI', destination_name: 'Toronto, ON', status: 'in_transit', border_crossing_point: 'Detroit-Windsor', scheduled_departure: '2025-12-18T09:00:00', scheduled_arrival: '2025-12-18T18:00:00', revenue: 3200, total_cost: 1800 },
  { id: 5, trip_number: 'TRP-2025-005', vehicle: 'TRK-003', driver: 'Carlos Mendoza', origin_name: 'Hermosillo, SON', destination_name: 'Phoenix, AZ', status: 'delivered', border_crossing_point: 'Nogales', scheduled_departure: '2025-12-16T07:00:00', actual_arrival: '2025-12-17T15:30:00', revenue: 3800, total_cost: 2400 },
];

function formatTrip(t) {
  return {
    id: t.id,
    trip_number: t.trip_number,
    vehicle: t.vehicle?.unit_number || t.vehicle || '-',
    driver: t.driver ? `${t.driver.first_name} ${t.driver.last_name}` : (typeof t.driver === 'string' ? t.driver : '-'),
    origin_name: t.origin_name,
    destination_name: t.destination_name,
    status: t.status,
    border_crossing_point: t.border_crossing_point || '-',
    scheduled_departure: t.scheduled_departure,
    scheduled_arrival: t.scheduled_arrival,
    actual_arrival: t.actual_arrival,
    revenue: t.revenue || 0,
    total_cost: t.total_cost || 0,
  };
}

export default function TripsPage() {
  const [trips, setTrips] = useState(demoTrips);
  const [filter, setFilter] = useState('all');
  const [expandedTrip, setExpandedTrip] = useState(null);

  useEffect(() => {
    fleetAPI.getTrips().then(data => {
      if (Array.isArray(data) && data.length > 0) setTrips(data.map(formatTrip));
    }).catch(() => {});
  }, []);

  const filtered = filter === 'all' ? trips : trips.filter(t => t.status === filter);

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <div style={{ display: 'flex', gap: '8px' }}>
          {['all', 'planned', 'in_transit', 'at_border', 'delivered'].map(s => (
            <button
              key={s}
              className={`btn btn-sm ${filter === s ? 'btn-primary' : 'btn-secondary'}`}
              onClick={() => setFilter(s)}
            >
              {s === 'all' ? 'All' : s.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
            </button>
          ))}
        </div>
        <button className="btn btn-primary">+ New Trip</button>
      </div>

      <div className="card">
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Trip #</th>
                <th>Route</th>
                <th>Vehicle / Driver</th>
                <th>Border</th>
                <th>Status</th>
                <th>Schedule</th>
                <th>Revenue</th>
                <th>Cost</th>
                <th>Margin</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((t) => {
                const margin = t.revenue - t.total_cost;
                const marginPct = t.revenue > 0 ? ((margin / t.revenue) * 100).toFixed(0) : 0;
                return (
                  <React.Fragment key={t.id}>
                    <tr onClick={() => setExpandedTrip(expandedTrip === t.id ? null : t.id)} style={{ cursor: 'pointer' }}>
                      <td style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{t.trip_number}</td>
                      <td>
                        <div style={{ fontSize: '12px' }}>{t.origin_name}</div>
                        <div style={{ fontSize: '11px', color: 'var(--accent-cyan)' }}>-&gt; {t.destination_name}</div>
                      </td>
                      <td>
                        <div style={{ fontSize: '12px' }}>{t.vehicle}</div>
                        <div style={{ fontSize: '11px', color: 'var(--text-muted)' }}>{t.driver}</div>
                      </td>
                      <td><span className="badge info">{t.border_crossing_point}</span></td>
                      <td><span className={`badge ${getStatusColor(t.status)}`}>{t.status.replace(/_/g, ' ')}</span></td>
                      <td>
                        <div style={{ fontSize: '11px' }}>Dep: {formatDateTime(t.scheduled_departure)}</div>
                        <div style={{ fontSize: '11px' }}>Arr: {formatDateTime(t.scheduled_arrival || t.actual_arrival)}</div>
                      </td>
                      <td style={{ color: 'var(--accent-green)', fontWeight: 600 }}>{formatCurrency(t.revenue)}</td>
                      <td style={{ color: 'var(--accent-orange)' }}>{formatCurrency(t.total_cost)}</td>
                      <td style={{ color: margin > 0 ? 'var(--accent-green)' : 'var(--accent-red)', fontWeight: 600 }}>
                        {formatCurrency(margin)} ({marginPct}%)
                      </td>
                    </tr>
                    {expandedTrip === t.id && (
                      <tr>
                        <td colSpan="9" style={{ background: 'var(--bg-hover)', padding: '16px' }}>
                          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '16px' }}>
                            <div>
                              <h4 style={{ fontSize: '12px', color: 'var(--text-muted)', marginBottom: '8px' }}>Trip Timeline</h4>
                              <div style={{ fontSize: '13px' }}>Departure: {formatDateTime(t.scheduled_departure)}</div>
                              <div style={{ fontSize: '13px' }}>Border crossing: {t.border_crossing_point}</div>
                              <div style={{ fontSize: '13px' }}>ETA: {formatDateTime(t.scheduled_arrival)}</div>
                            </div>
                            <div>
                              <h4 style={{ fontSize: '12px', color: 'var(--text-muted)', marginBottom: '8px' }}>Cost Breakdown</h4>
                              <div style={{ fontSize: '13px' }}>Fuel: {formatCurrency(t.total_cost * 0.45)}</div>
                              <div style={{ fontSize: '13px' }}>Tolls: {formatCurrency(t.total_cost * 0.15)}</div>
                              <div style={{ fontSize: '13px' }}>Driver per diem: {formatCurrency(t.total_cost * 0.2)}</div>
                              <div style={{ fontSize: '13px' }}>Border fees: {formatCurrency(t.total_cost * 0.1)}</div>
                              <div style={{ fontSize: '13px' }}>Other: {formatCurrency(t.total_cost * 0.1)}</div>
                            </div>
                            <div>
                              <h4 style={{ fontSize: '12px', color: 'var(--text-muted)', marginBottom: '8px' }}>Actions</h4>
                              <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                                <button className="btn btn-sm btn-secondary">Add Fuel Stop</button>
                                <button className="btn btn-sm btn-secondary">Log Rest Break</button>
                                <button className="btn btn-sm btn-secondary">Update Status</button>
                                <button className="btn btn-sm btn-secondary">View GPS Trail</button>
                              </div>
                            </div>
                          </div>
                        </td>
                      </tr>
                    )}
                  </React.Fragment>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
