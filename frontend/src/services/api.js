const API_BASE = import.meta.env.VITE_API_URL || '/api';

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options
  });
  if (!res.ok) {
    const msg = await res.text();
    throw new Error(`API ${res.status}: ${msg}`);
  }
  return res.json();
}

export const api = {
  listAgents: () => request('/agents'),
  createAgent: (payload) =>
    request('/agents', { method: 'POST', body: JSON.stringify(payload) }),
  listWorkflows: () => request('/workflows'),
  createWorkflow: (payload) =>
    request('/workflows', { method: 'POST', body: JSON.stringify(payload) }),
  executeWorkflow: (workflowId, payload) =>
    request(`/workflows/${workflowId}/execute`, {
      method: 'POST',
      body: JSON.stringify(payload)
    }),
  getExecution: (executionId) => request(`/executions/${executionId}`)
};
