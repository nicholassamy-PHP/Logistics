const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000';

async function request(path, options = {}) {
  const token = localStorage.getItem('token');
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options.headers,
  };

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });

  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: 'Request failed' }));
    throw new Error(error.detail || `HTTP ${res.status}`);
  }

  return res.json();
}

const api = {
  get: (path) => request(path),
  post: (path, data) => request(path, { method: 'POST', body: JSON.stringify(data) }),
  patch: (path, data) => request(path, { method: 'PATCH', body: JSON.stringify(data) }),
  delete: (path) => request(path, { method: 'DELETE' }),
};

// Auth
export const authAPI = {
  login: (data) => api.post('/api/auth/login', data),
  register: (data) => api.post('/api/auth/register', data),
  me: () => api.get('/api/auth/me'),
};

// Fleet
export const fleetAPI = {
  getVehicles: (params = '') => api.get(`/api/fleet/vehicles${params}`),
  createVehicle: (data) => api.post('/api/fleet/vehicles', data),
  getVehicle: (id) => api.get(`/api/fleet/vehicles/${id}`),
  updateVehicle: (id, data) => api.patch(`/api/fleet/vehicles/${id}`, data),
  getDrivers: (params = '') => api.get(`/api/fleet/drivers${params}`),
  createDriver: (data) => api.post('/api/fleet/drivers', data),
  getTrips: (params = '') => api.get(`/api/fleet/trips${params}`),
  createTrip: (data) => api.post('/api/fleet/trips', data),
  getTrip: (id) => api.get(`/api/fleet/trips/${id}`),
  updateTrip: (id, data) => api.patch(`/api/fleet/trips/${id}`, data),
  createFuelStop: (data) => api.post('/api/fleet/fuel-stops', data),
  createRestStop: (data) => api.post('/api/fleet/rest-stops', data),
  getTracking: (vehicleId, hours = 24) => api.get(`/api/fleet/vehicles/${vehicleId}/tracking?hours=${hours}`),
  createMaintenance: (data) => api.post('/api/fleet/maintenance', data),
  dashboardStats: () => api.get('/api/fleet/dashboard/stats'),
};

// Financial
export const financialAPI = {
  getInvoices: (params = '') => api.get(`/api/financial/invoices${params}`),
  createInvoice: (data) => api.post('/api/financial/invoices', data),
  getExpenses: (params = '') => api.get(`/api/financial/expenses${params}`),
  createExpense: (data) => api.post('/api/financial/expenses', data),
  getFixedCosts: () => api.get('/api/financial/fixed-costs'),
  createFixedCost: (data) => api.post('/api/financial/fixed-costs', data),
  createRevenue: (data) => api.post('/api/financial/revenue', data),
  getRevenue: (params = '') => api.get(`/api/financial/revenue${params}`),
  summary: (period = 'month') => api.get(`/api/financial/dashboard/summary?period=${period}`),
  monthlyTrend: (months = 12) => api.get(`/api/financial/dashboard/monthly-trend?months=${months}`),
};

// CRM
export const crmAPI = {
  getClients: (params = '') => api.get(`/api/crm/clients${params}`),
  createClient: (data) => api.post('/api/crm/clients', data),
  getClient: (id) => api.get(`/api/crm/clients/${id}`),
  updateClient: (id, data) => api.patch(`/api/crm/clients/${id}`, data),
  createContact: (data) => api.post('/api/crm/contacts', data),
  getOpportunities: (params = '') => api.get(`/api/crm/opportunities${params}`),
  createOpportunity: (data) => api.post('/api/crm/opportunities', data),
  updateOpportunity: (id, data) => api.patch(`/api/crm/opportunities/${id}`, data),
  createActivity: (data) => api.post('/api/crm/activities', data),
  getPipelineStages: () => api.get('/api/crm/pipeline-stages'),
  seedStages: () => api.post('/api/crm/pipeline-stages/seed'),
  pipelineDashboard: () => api.get('/api/crm/dashboard/pipeline'),
  monthlyFunnel: () => api.get('/api/crm/dashboard/funnel'),
  bowTie: () => api.get('/api/crm/dashboard/bow-tie'),
  quarterlyForecast: () => api.get('/api/crm/dashboard/quarterly-forecast'),
};

// Services
export const servicesAPI = {
  getCategories: () => api.get('/api/services/categories'),
  seedCategories: () => api.post('/api/services/categories/seed'),
  getShipments: (params = '') => api.get(`/api/services/shipments${params}`),
  createShipment: (data) => api.post('/api/services/shipments', data),
  getShipment: (id) => api.get(`/api/services/shipments/${id}`),
  updateShipmentStatus: (id, data) => api.patch(`/api/services/shipments/${id}/status`, data),
  createCustomsDecl: (data) => api.post('/api/services/customs-declarations', data),
  createBorderCrossing: (data) => api.post('/api/services/border-crossings', data),
  getCompliance: (params = '') => api.get(`/api/services/compliance${params}`),
  getExpiringCerts: (days = 30) => api.get(`/api/services/compliance/expiring?days=${days}`),
  corridorAnalytics: () => api.get('/api/services/analytics/corridor'),
};

// AI
export const aiAPI = {
  chat: (message) => api.post('/api/ai/chat', { message }),
  insights: () => api.get('/api/ai/insights'),
};

export default api;
