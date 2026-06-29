"use client";

const API_BASE =
  process.env.NEXT_PUBLIC_ARE_API_URL?.replace(/\/$/, "") ||
  "http://localhost:8080";

function apiHeaders(): HeadersInit {
  const key = process.env.NEXT_PUBLIC_ARE_API_KEY;
  return key ? { "X-ARE-API-Key": key, "Content-Type": "application/json" } : { "Content-Type": "application/json" };
}

async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: { ...apiHeaders(), ...init?.headers },
    cache: "no-store",
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `HTTP ${res.status}`);
  }
  return res.json();
}

export type PlatformStatus = {
  services_total: number;
  services_healthy: number;
  open_incidents: number;
  alert_count: number;
  workflows: number;
  slo: { target_pct: number; budget_remaining_pct: number; burn_rate_1h: number };
  services: Array<{ service: Record<string, unknown>; health: Record<string, unknown> }>;
  incidents: Array<Record<string, unknown>>;
  recent_alerts: Array<Record<string, unknown>>;
  recent_audit: Array<Record<string, unknown>>;
};

export type Incident = {
  id: string;
  title: string;
  severity: string;
  status: string;
  service: string;
  runbook: string;
  description: string;
  created_at: string;
};

export type Workflow = {
  id: string;
  name: string;
  activity: string;
  autonomy: string;
  description: string;
};

export type WorkflowRun = {
  id: string;
  workflow: string;
  autonomy: string;
  started_at: string;
  finished_at: string;
  duration_ms: number;
  passed: boolean | null;
};

export type Connector = {
  id: string;
  kind: string;
  enabled: boolean;
  url_configured?: boolean;
};

export type ServiceRow = {
  service: Record<string, unknown>;
  health: Record<string, unknown>;
};

export const clientApi = {
  status: () => apiFetch<PlatformStatus>("/api/v1/status"),
  incidents: (status?: string) =>
    apiFetch<{ count: number; incidents: Incident[] }>(
      `/api/v1/incidents${status ? `?status=${status}` : ""}`
    ),
  createIncident: (body: Partial<Incident> & { title: string }) =>
    apiFetch<Incident>("/api/v1/incidents", { method: "POST", body: JSON.stringify(body) }),
  resolveIncident: (id: string) =>
    apiFetch<Incident>(`/api/v1/incidents/${id}/resolve`, { method: "POST" }),
  workflows: () => apiFetch<{ count: number; workflows: Workflow[] }>("/api/v1/workflows"),
  runWorkflow: (name: string, body: { autonomy?: string; auto_approve?: boolean }) =>
    apiFetch<{ workflow: string; events: Array<Record<string, unknown>>; passed: boolean | null }>(
      `/api/v1/workflows/${name}/run`,
      { method: "POST", body: JSON.stringify(body) }
    ),
  runs: (limit = 20) => apiFetch<{ count: number; runs: WorkflowRun[] }>(`/api/v1/runs?limit=${limit}`),
  services: () => apiFetch<{ count: number; services: ServiceRow[] }>("/api/v1/services"),
  alerts: () => apiFetch<{ count: number; alerts: Array<Record<string, unknown>> }>("/api/v1/alerts"),
  connectors: () => apiFetch<{ count: number; connectors: Connector[] }>("/api/v1/connectors"),
  testConnector: (connector_id: string) =>
    apiFetch<{ success: boolean; message: string }>("/api/v1/connectors/test", {
      method: "POST",
      body: JSON.stringify({ connector_id }),
    }),
  audit: (limit = 50, q?: string) =>
    apiFetch<{ count: number; entries: Array<Record<string, unknown>> }>(
      `/api/v1/audit?limit=${limit}${q ? `&q=${encodeURIComponent(q)}` : ""}`
    ),
};

export { API_BASE };
