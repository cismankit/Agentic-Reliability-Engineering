"use client";

import { useCallback, useEffect, useState } from "react";
import { StatusCard } from "@/components/app/status-card";
import { SloBurnGauge } from "@/components/app/slo-gauge";
import { SeverityBadge } from "@/components/app/severity-badge";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { clientApi, type PlatformStatus, type WorkflowRun } from "@/lib/api-client";

export default function CommandCenterPage() {
  const [status, setStatus] = useState<PlatformStatus | null>(null);
  const [runs, setRuns] = useState<WorkflowRun[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const refresh = useCallback(async () => {
    try {
      const [s, r] = await Promise.all([clientApi.status(), clientApi.runs(8)]);
      setStatus(s);
      setRuns(r.runs);
      setError(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refresh();
    const id = setInterval(refresh, 5000);
    return () => clearInterval(id);
  }, [refresh]);

  if (loading && !status) {
    return <p className="text-muted">Loading command center…</p>;
  }

  if (error && !status) {
    return (
      <div className="rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-red-400">
        API unreachable: {error}. Start with{" "}
        <code className="text-sm">uvicorn are.mcp_remote.app:app --port 8080</code>
      </div>
    );
  }

  if (!status) return null;

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold">Command center</h1>
        <p className="text-sm text-muted">Live platform health — refreshes every 5s</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatusCard
          title="Services healthy"
          value={`${status.services_healthy}/${status.services_total}`}
        />
        <StatusCard title="Open incidents" value={status.open_incidents} />
        <StatusCard title="Active alerts" value={status.alert_count} />
        <StatusCard title="Workflows" value={status.workflows} />
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Service health</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid gap-3 sm:grid-cols-2">
                {status.services.map((hr) => {
                  const healthy = Boolean(hr.health?.healthy);
                  const svc = hr.service as { id: string; name: string };
                  return (
                    <div
                      key={svc.id}
                      className="flex items-center gap-3 rounded-lg border border-border p-3"
                    >
                      <span
                        className={`h-2.5 w-2.5 shrink-0 rounded-full ${healthy ? "bg-emerald-500" : "bg-red-500"}`}
                      />
                      <div>
                        <p className="font-medium">{svc.name}</p>
                        <p className="text-xs text-muted font-mono">{svc.id}</p>
                      </div>
                    </div>
                  );
                })}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Open incidents</CardTitle>
            </CardHeader>
            <CardContent>
              {status.incidents.length === 0 ? (
                <p className="text-sm text-muted">No open incidents</p>
              ) : (
                <ul className="space-y-2">
                  {status.incidents.map((inc) => (
                    <li
                      key={String(inc.id)}
                      className="flex items-center justify-between rounded-lg border border-border px-3 py-2"
                    >
                      <div>
                        <span className="font-mono text-xs text-muted">{String(inc.id)}</span>
                        <p className="text-sm">{String(inc.title)}</p>
                      </div>
                      <SeverityBadge severity={String(inc.severity)} />
                    </li>
                  ))}
                </ul>
              )}
            </CardContent>
          </Card>
        </div>

        <div className="space-y-6">
          <SloBurnGauge
            budgetRemaining={status.slo.budget_remaining_pct}
            burnRate={status.slo.burn_rate_1h}
            target={status.slo.target_pct}
          />

          <Card>
            <CardHeader>
              <CardTitle>Recent workflow runs</CardTitle>
            </CardHeader>
            <CardContent>
              {runs.length === 0 ? (
                <p className="text-sm text-muted">No runs recorded yet</p>
              ) : (
                <ul className="space-y-2 text-sm">
                  {runs.map((run) => (
                    <li key={run.id} className="flex items-center justify-between">
                      <span className="font-mono">{run.workflow}</span>
                      <Badge variant={run.passed ? "success" : run.passed === false ? "critical" : "outline"}>
                        {run.passed === true ? "pass" : run.passed === false ? "fail" : "—"}
                      </Badge>
                    </li>
                  ))}
                </ul>
              )}
            </CardContent>
          </Card>
        </div>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Live audit feed</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="max-h-48 overflow-y-auto font-mono text-xs">
            {(status.recent_audit ?? []).map((e, i) => (
              <div key={i} className="border-b border-border/50 py-1 text-muted">
                <span className="text-accent">{String(e.ts ?? "").slice(0, 19)}</span>{" "}
                {String(e.event)} {String(e.workflow ?? "")} {String(e.phase ?? "")}
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
