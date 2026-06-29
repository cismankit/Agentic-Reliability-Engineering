"use client";

import { useCallback, useEffect, useState } from "react";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { clientApi } from "@/lib/api-client";

export default function AuditPage() {
  const [entries, setEntries] = useState<Array<Record<string, unknown>>>([]);
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(true);

  const load = useCallback(async (q?: string) => {
    setLoading(true);
    try {
      const data = await clientApi.audit(100, q);
      setEntries(data.entries);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold">Audit log</h1>
        <p className="text-sm text-muted">Append-only reliability workflow audit trail</p>
      </div>

      <div className="flex gap-3">
        <Input
          placeholder="Search workflow, event, phase…"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          className="max-w-md"
        />
        <button
          type="button"
          onClick={() => load(query || undefined)}
          className="rounded-md bg-accent px-4 py-2 text-sm font-medium text-accent-foreground"
        >
          Search
        </button>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Entries</CardTitle>
        </CardHeader>
        <CardContent>
          {loading ? (
            <p className="text-muted">Loading…</p>
          ) : entries.length === 0 ? (
            <p className="text-muted">No entries</p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full font-mono text-xs">
                <thead>
                  <tr className="border-b border-border text-left text-muted">
                    <th className="pb-2 pr-4">Time</th>
                    <th className="pb-2 pr-4">Event</th>
                    <th className="pb-2 pr-4">Workflow</th>
                    <th className="pb-2">Phase</th>
                  </tr>
                </thead>
                <tbody>
                  {[...entries].reverse().map((e, i) => (
                    <tr key={i} className="border-b border-border/40">
                      <td className="py-2 pr-4 text-muted">{String(e.ts ?? "").slice(0, 19)}</td>
                      <td className="py-2 pr-4">{String(e.event)}</td>
                      <td className="py-2 pr-4">{String(e.workflow ?? "")}</td>
                      <td className="py-2 w-2">{String(e.phase ?? "")}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
