const API_BASE =
  process.env.NEXT_PUBLIC_ARE_API_URL?.replace(/\/$/, "") ||
  "http://localhost:8080";

export type HealthResponse = {
  status: string;
  service: string;
  version: string;
  tools: number;
  mcp: { transport: string; sse_url: string; messages_url: string };
};

export type PlatformStatus = {
  services_total: number;
  services_healthy: number;
  open_incidents: number;
  alert_count: number;
  workflows: number;
  slo: {
    target_pct: number;
    budget_remaining_pct: number;
    burn_rate_1h: number;
  };
};

export type Workflow = {
  id: string;
  name: string;
  activity: string;
  autonomy: string;
  description: string;
};

export type Tool = {
  name: string;
  description: string;
  input_schema: Record<string, unknown>;
};

function apiHeaders(): HeadersInit {
  const key = process.env.NEXT_PUBLIC_ARE_API_KEY;
  return key ? { "X-ARE-API-Key": key } : {};
}

export async function fetchHealth(): Promise<HealthResponse | null> {
  try {
    const res = await fetch(`${API_BASE}/health`, { next: { revalidate: 10 } });
    if (!res.ok) return null;
    return res.json();
  } catch {
    return null;
  }
}

export async function fetchPlatformStatus(): Promise<PlatformStatus | null> {
  try {
    const res = await fetch(`${API_BASE}/api/v1/status`, {
      headers: apiHeaders(),
      next: { revalidate: 15 },
    });
    if (!res.ok) return null;
    return res.json();
  } catch {
    return null;
  }
}

export async function fetchWorkflows(): Promise<Workflow[]> {
  try {
    const res = await fetch(`${API_BASE}/api/v1/workflows`, {
      headers: apiHeaders(),
      next: { revalidate: 60 },
    });
    if (!res.ok) return [];
    const data = await res.json();
    return data.workflows ?? [];
  } catch {
    return [];
  }
}

export async function fetchTools(): Promise<Tool[]> {
  try {
    const res = await fetch(`${API_BASE}/api/v1/tools`, {
      headers: apiHeaders(),
      next: { revalidate: 60 },
    });
    if (!res.ok) return [];
    const data = await res.json();
    return data.tools ?? [];
  } catch {
    return [];
  }
}

export { API_BASE };
