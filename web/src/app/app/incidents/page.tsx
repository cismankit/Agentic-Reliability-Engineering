"use client";

import { useCallback, useEffect, useState } from "react";
import { SeverityBadge } from "@/components/app/severity-badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { clientApi, type Incident } from "@/lib/api-client";

export default function IncidentsPage() {
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [loading, setLoading] = useState(true);
  const [title, setTitle] = useState("");
  const [severity, setSeverity] = useState("warning");
  const [service, setService] = useState("demo-api");

  const load = useCallback(async () => {
    try {
      const data = await clientApi.incidents();
      setIncidents(data.incidents);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    if (!title.trim()) return;
    await clientApi.createIncident({ title, severity, service });
    setTitle("");
    await load();
  }

  async function handleResolve(id: string) {
    await clientApi.resolveIncident(id);
    await load();
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold">Incidents</h1>
        <p className="text-sm text-muted">Create, track, and resolve incidents</p>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-1">
          <CardHeader>
            <CardTitle>Create incident</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleCreate} className="space-y-3">
              <Input placeholder="Title" value={title} onChange={(e) => setTitle(e.target.value)} />
              <select
                className="flex h-9 w-full rounded-md border border-border bg-background px-3 text-sm"
                value={severity}
                onChange={(e) => setSeverity(e.target.value)}
              >
                <option value="info">info</option>
                <option value="warning">warning</option>
                <option value="critical">critical</option>
              </select>
              <Input placeholder="Service" value={service} onChange={(e) => setService(e.target.value)} />
              <Button type="submit" className="w-full">Create</Button>
            </form>
          </CardContent>
        </Card>

        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>All incidents</CardTitle>
          </CardHeader>
          <CardContent>
            {loading ? (
              <p className="text-muted">Loading…</p>
            ) : incidents.length === 0 ? (
              <p className="text-muted">No incidents</p>
            ) : (
              <ul className="space-y-3">
                {incidents.map((inc) => (
                  <li
                    key={inc.id}
                    className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-border p-4"
                  >
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-xs text-muted">{inc.id}</span>
                        <SeverityBadge severity={inc.severity} />
                        <span className="text-xs text-muted">{inc.status}</span>
                      </div>
                      <p className="mt-1 font-medium">{inc.title}</p>
                      {inc.runbook && (
                        <p className="text-xs text-accent">Runbook: {inc.runbook}</p>
                      )}
                    </div>
                    {inc.status === "open" && (
                      <Button variant="outline" size="sm" onClick={() => handleResolve(inc.id)}>
                        Resolve
                      </Button>
                    )}
                  </li>
                ))}
              </ul>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
