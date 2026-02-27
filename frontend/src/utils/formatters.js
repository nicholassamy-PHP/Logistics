export function formatCurrency(amount, currency = 'USD') {
  if (amount == null) return '$0.00';
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency,
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(amount);
}

export function formatNumber(num) {
  if (num == null) return '0';
  return new Intl.NumberFormat('en-US').format(num);
}

export function formatDate(dateStr) {
  if (!dateStr) return '-';
  return new Date(dateStr).toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  });
}

export function formatDateTime(dateStr) {
  if (!dateStr) return '-';
  return new Date(dateStr).toLocaleString('en-US', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

export function getStatusColor(status) {
  const map = {
    available: 'success',
    active: 'success',
    delivered: 'success',
    paid: 'success',
    cleared: 'success',
    in_transit: 'info',
    dispatched: 'info',
    on_trip: 'info',
    pending: 'neutral',
    planned: 'neutral',
    draft: 'neutral',
    prospect: 'neutral',
    maintenance: 'warning',
    at_border: 'warning',
    customs_hold: 'warning',
    at_customs: 'warning',
    overdue: 'danger',
    cancelled: 'danger',
    out_of_service: 'danger',
    churned: 'danger',
    closed_lost: 'danger',
  };
  return map[status] || 'neutral';
}

export function getCountryFlag(code) {
  const flags = { MX: 'MX', US: 'US', CA: 'CA' };
  return flags[code] || code;
}
