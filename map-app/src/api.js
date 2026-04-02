const API_BASE = '/api';

export async function fetchConflicts(filters = {}) {
  const params = new URLSearchParams();
  if (filters.decade) params.set('decade', filters.decade);
  if (filters.tribe) params.set('tribe', filters.tribe);
  if (filters.force) params.set('force', filters.force);
  if (filters.outcome) params.set('outcome', filters.outcome);
  if (filters.yearMin) params.set('yearMin', filters.yearMin);
  if (filters.yearMax) params.set('yearMax', filters.yearMax);

  const res = await fetch(`${API_BASE}/conflicts?${params}`);
  if (!res.ok) throw new Error('Failed to fetch conflicts');
  return res.json();
}

export async function queryNL(question) {
  const res = await fetch(`${API_BASE}/query`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question })
  });
  if (!res.ok) throw new Error('Query failed');
  return res.json();
}

export async function fetchFilterOptions() {
  const res = await fetch(`${API_BASE}/filters`);
  if (!res.ok) throw new Error('Failed to fetch filters');
  return res.json();
}
