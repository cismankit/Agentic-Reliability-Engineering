"use client";

import { useCallback, useEffect, useState } from "react";
import { TerminalLog } from "@/components/app/terminal-log";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { clientApi, type Workflow } from "@/lib/api-client";

export default function WorkflowsPage() {
  const [workflows, setWorkflows] = useState<Workflow[]>([]);
  const [selected, setSelected] = useState("");
  const [autonomy, setAutonomy] = useState("");
  const [autoApprove, setAutoApprove] = useState(true);
  const [running, setRunning] = useState(false);
  const [log, setLog] = useState<string[]>([]);

  useEffect(() => {
    clientApi.workflows().then((d) => {
      setWorkflows(d.workflows);
      if (d.workflows[0]) {
        setSelected(d.workflows[0].id);
        setAutonomy(d.workflows[0].autonomy);
      }
    });
  }, []);

  const onSelect = useCallback(
    (id: string) => {
      setSelected(id);
      const wf = workflows.find((w) => w.id === id);
      if (wf) setAutonomy(wf.autonomy);
    },
    [workflows]
  );

  async function runWorkflow() {
    if (!selected) return;
    setRunning(true);
    setLog([`Starting ${selected}…`]);
    try {
      const result = await clientApi.runWorkflow(selected, {
        autonomy: autonomy || undefined,
        auto_approve: autoApprove,
      });
      const lines = result.events.map((e) => {
        const phase = e.phase ? `[${e.phase}] ` : "";
        const step = e.step_id ? `${e.step_id}: ` : "";
        return `${phase}${step}${e.message ?? e.kind}`;
      });
      setLog(lines.length ? lines : ["Workflow completed"]);
    } catch (e) {
      setLog([`Error: ${e instanceof Error ? e.message : "failed"}`]);
    } finally {
      setRunning(false);
    }
  }

  const book = workflows.find((w) => w.id === selected);

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold">Workflows</h1>
        <p className="text-sm text-muted">Run observe → decide → act → verify loops</p>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <Card>
          <CardHeader>
            <CardTitle>Catalog</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <select
              className="flex h-9 w-full rounded-md border border-border bg-background px-3 text-sm"
              value={selected}
              onChange={(e) => onSelect(e.target.value)}
            >
              {workflows.map((w) => (
                <option key={w.id} value={w.id}>
                  {w.name}
                </option>
              ))}
            </select>
            {book && <p className="text-sm text-muted">{book.description}</p>}
            <div>
              <label className="text-xs text-muted">Autonomy</label>
              <select
                className="mt-1 flex h-9 w-full rounded-md border border-border bg-background px-3 text-sm"
                value={autonomy}
                onChange={(e) => setAutonomy(e.target.value)}
              >
                <option value="observe-only">observe-only</option>
                <option value="suggest">suggest</option>
                <option value="act-with-approval">act-with-approval</option>
                <option value="act-autonomous">act-autonomous</option>
              </select>
            </div>
            <label className="flex items-center gap-2 text-sm">
              <input
                type="checkbox"
                checked={autoApprove}
                onChange={(e) => setAutoApprove(e.target.checked)}
              />
              Auto-approve safe actions
            </label>
            <Button onClick={runWorkflow} disabled={running} className="w-full">
              {running ? "Running…" : "Run workflow"}
            </Button>
          </CardContent>
        </Card>

        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Live log</CardTitle>
          </CardHeader>
          <CardContent>
            <TerminalLog lines={log} className="min-h-[320px]" />
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
