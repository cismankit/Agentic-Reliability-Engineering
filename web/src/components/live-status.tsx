"use client";

import { useEffect, useState } from "react";
import { API_BASE, type HealthResponse, type PlatformStatus } from "@/lib/api";

type LiveData = {
  health: HealthResponse | null;
  status: PlatformStatus | null;
  error: string | null;
  loading: boolean;
};

export function LiveStatus() {
  const [data, setData] = useState<LiveData>({
    health: null,
    status: null,
    error: null,
    loading: true,
  });

  useEffect(() => {
    let cancelled = false;

    async function load() {
      try {
        const headers: HeadersInit = {};
        const key = process.env.NEXT_PUBLIC_ARE_API_KEY;
        if (key) headers["X-ARE-API-Key"] = key;

        const [healthRes, statusRes] = await Promise.all([
          fetch(`${API_BASE}/health`),
          fetch(`${API_BASE}/api/v1/status`, { headers }),
        ]);

        if (cancelled) return;

        const health = healthRes.ok ? await healthRes.json() : null;
        const status = statusRes.ok ? await statusRes.json() : null;

        setData({
          health,
          status,
          error: health ? null : `Backend unreachable at ${API_BASE}`,
          loading: false,
        });
      } catch {
        if (!cancelled) {
          setData({
            health: null,
            status: null,
            error: `Cannot reach ARE API at ${API_BASE}`,
            loading: false,
          });
        }
      }
    }

    load();
    const interval = setInterval(load, 30000);
    return () => {
      cancelled = true;
      clearInterval(interval);
    };
  }, []);

  if (data.loading) {
    return (
      <div className="rounded-xl border border-border bg-card p-6">
        <p className="text-sm text-muted">Loading live platform status…</p>
      </div>
    );
  }

  if (data.error || !data.health) {
    return (
      <div className="rounded-xl border border-amber-500/40 bg-amber-500/5 p-6">
        <div className="flex items-center gap-2">
          <span className="h-2 w-2 rounded-full bg-amber-400" />
          <h3 className="font-semibold">API offline</h3>
        </div>
        <p className="mt-2 text-sm text-muted">{data.error}</p>
        <p className="mt-3 font-mono text-xs text-muted">
          uvicorn are.mcp_remote.app:app --port 8080
        </p>
      </div>
    );
  }

  const s = data.status;

  return (
    <div className="rounded-xl border border-border bg-card p-6 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <span className="h-2 w-2 animate-pulse rounded-full bg-emerald-400" />
          <h3 className="font-semibold">Live platform status</h3>
        </div>
        <span className="font-mono text-xs text-muted">
          v{data.health.version} · {data.health.tools} MCP tools
        </span>
      </div>
      {s ? (
        <dl className="mt-6 grid grid-cols-2 gap-4 sm:grid-cols-4">
          <Stat label="Services healthy" value={`${s.services_healthy}/${s.services_total}`} />
          <Stat label="Open incidents" value={String(s.open_incidents)} />
          <Stat label="Active alerts" value={String(s.alert_count)} />
          <Stat label="Workflows" value={String(s.workflows)} />
          <Stat
            label="SLO budget"
            value={`${s.slo.budget_remaining_pct}%`}
            sub={`${s.slo.burn_rate_1h}x burn (1h)`}
          />
        </dl>
      ) : (
        <p className="mt-4 text-sm text-muted">
          Health endpoint online. Start the full API for detailed status.
        </p>
      )}
    </div>
  );
}

function Stat({
  label,
  value,
  sub,
}: {
  label: string;
  value: string;
  sub?: string;
}) {
  return (
    <div className="rounded-lg bg-muted/40 px-4 py-3">
      <dt className="text-xs text-muted">{label}</dt>
      <dd className="mt-1 text-xl font-semibold tabular-nums">{value}</dd>
      {sub && <dd className="text-xs text-muted">{sub}</dd>}
    </div>
  );
}
