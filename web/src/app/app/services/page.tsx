"use client";

import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { clientApi, type ServiceRow } from "@/lib/api-client";

export default function ServicesPage() {
  const [services, setServices] = useState<ServiceRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    clientApi
      .services()
      .then((d) => setServices(d.services))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold">Services</h1>
        <p className="text-sm text-muted">Registered services and health probes</p>
      </div>

      {error && (
        <div className="rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-red-400">{error}</div>
      )}

      <Card>
        <CardHeader>
          <CardTitle>Registry</CardTitle>
        </CardHeader>
        <CardContent>
          {loading ? (
            <p className="text-muted">Loading…</p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-border text-left text-muted">
                    <th className="pb-3 pr-4">Status</th>
                    <th className="pb-3 pr-4">ID</th>
                    <th className="pb-3 pr-4">Name</th>
                    <th className="pb-3 pr-4">Owner</th>
                    <th className="pb-3 pr-4">Health URL</th>
                    <th className="pb-3">SLO</th>
                  </tr>
                </thead>
                <tbody>
                  {services.map((row) => {
                    const svc = row.service as Record<string, string | number>;
                    const healthy = Boolean(row.health?.healthy);
                    return (
                      <tr key={String(svc.id)} className="border-b border-border/50">
                        <td className="py-3 pr-4">
                          <span
                            className={`inline-block h-2.5 w-2.5 rounded-full ${healthy ? "bg-emerald-500" : "bg-red-500"}`}
                            title={healthy ? "healthy" : "unhealthy"}
                          />
                        </td>
                        <td className="py-3 pr-4 font-mono text-xs">{String(svc.id)}</td>
                        <td className="py-3 pr-4">{String(svc.name)}</td>
                        <td className="py-3 pr-4 text-muted">{String(svc.owner)}</td>
                        <td className="py-3 pr-4 font-mono text-xs text-muted">{String(svc.health_url)}</td>
                        <td className="py-3">{String(svc.slo_target_pct)}%</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
