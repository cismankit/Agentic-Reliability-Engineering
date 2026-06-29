"use client";

import { useEffect, useState } from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { clientApi, type Connector } from "@/lib/api-client";

export default function ConnectorsPage() {
  const [connectors, setConnectors] = useState<Connector[]>([]);
  const [testing, setTesting] = useState<string | null>(null);
  const [results, setResults] = useState<Record<string, string>>({});

  useEffect(() => {
    clientApi.connectors().then((d) => setConnectors(d.connectors));
  }, []);

  async function test(id: string) {
    setTesting(id);
    try {
      const r = await clientApi.testConnector(id);
      setResults((prev) => ({
        ...prev,
        [id]: r.success ? `OK: ${r.message}` : `Failed: ${r.message}`,
      }));
    } catch (e) {
      setResults((prev) => ({
        ...prev,
        [id]: e instanceof Error ? e.message : "error",
      }));
    } finally {
      setTesting(null);
    }
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold">Connectors</h1>
        <p className="text-sm text-muted">Outbound webhooks, Slack, GitHub status, health probes</p>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        {connectors.map((c) => (
          <Card key={c.id}>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-base">{c.id}</CardTitle>
              <Badge variant={c.enabled ? "success" : "outline"}>
                {c.enabled ? "enabled" : "disabled"}
              </Badge>
            </CardHeader>
            <CardContent className="space-y-3">
              <p className="text-sm text-muted">
                Kind: <span className="font-mono text-foreground">{c.kind}</span>
              </p>
              {"url_configured" in c && (
                <p className="text-xs text-muted">
                  URL: {c.url_configured ? "configured" : "not set"}
                </p>
              )}
              <Button
                variant="outline"
                size="sm"
                disabled={testing === c.id}
                onClick={() => test(c.id)}
              >
                {testing === c.id ? "Testing…" : "Test webhook"}
              </Button>
              {results[c.id] && (
                <p className="text-xs font-mono text-muted">{results[c.id]}</p>
              )}
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
