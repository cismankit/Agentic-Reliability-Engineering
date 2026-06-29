import { fetchWorkflows } from "@/lib/api";
import { CodeBlock } from "@/components/code-block";

export default async function PlatformPage() {
  const workflows = await fetchWorkflows();

  return (
    <div className="mx-auto max-w-6xl px-4 py-16 sm:px-6">
      <p className="font-mono text-sm text-accent">Platform</p>
      <h1 className="mt-2 text-4xl font-bold tracking-tight">
        What ARE ships today
      </h1>
      <p className="mt-6 max-w-3xl text-lg text-muted">
        A local-first ops platform with service registry, incident manager, alert
        engine, scheduler, YAML workflow executor, Streamlit dashboard, CLI, and
        MCP server. No cloud required for core workflows.
      </p>

      <section className="mt-16">
        <h2 className="text-2xl font-bold">Surfaces</h2>
        <div className="mt-8 grid gap-6 md:grid-cols-2">
          <Feature
            title="Unified CLI"
            items={[
              "python -m are status — backend and model reachability",
              "python -m are run stage0|stage1 — coding agent loops",
              "python -m are reliability run <workflow> — YAML runbooks",
              "python -m are ops status|watch|incidents — ops platform",
            ]}
          />
          <Feature
            title="MCP server"
            items={[
              "stdio transport for Cursor, Claude Desktop",
              "Remote SSE at /mcp/sse (beta)",
              "15 tools — status, workflows, incidents, audit, connectors",
              "Resources: are://services, are://audit, workflows",
            ]}
          />
          <Feature
            title="Ops platform"
            items={[
              "Service registry (data/services.yaml)",
              "Incident store + alert engine",
              "Scheduler with health watch loop",
              "Streamlit dashboard: streamlit run ui/app.py",
            ]}
          />
          <Feature
            title="Workflow executor"
            items={[
              "observe → decide → act → verify phases",
              "Verifiers: HTTP, shell, pytest, metrics",
              "Autonomy levels + human approval gates",
              "Append-only audit trail",
            ]}
          />
        </div>
      </section>

      <section className="mt-16">
        <h2 className="text-2xl font-bold">
          Reliability workflows ({workflows.length || 6} runnable)
        </h2>
        <div className="mt-6 overflow-x-auto">
          <table className="w-full min-w-[640px] text-left text-sm">
            <thead>
              <tr className="border-b border-border text-muted">
                <th className="py-3 pr-4">ID</th>
                <th className="py-3 pr-4">Activity</th>
                <th className="py-3 pr-4">Autonomy</th>
                <th className="py-3">Description</th>
              </tr>
            </thead>
            <tbody>
              {(workflows.length ? workflows : FALLBACK_WORKFLOWS).map((w) => (
                <tr key={w.id} className="border-b border-border/60">
                  <td className="py-3 pr-4 font-mono text-accent">{w.id}</td>
                  <td className="py-3 pr-4">{w.activity}</td>
                  <td className="py-3 pr-4 font-mono text-xs">{w.autonomy}</td>
                  <td className="py-3 text-muted">{w.description}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="mt-16">
        <h2 className="text-2xl font-bold">Quick commands</h2>
        <CodeBlock>{`python -m are ops status
python -m are reliability run health_check --yes
python -m are reliability run incident_triage --yes
python -m are ops watch --once
streamlit run ui/app.py`}</CodeBlock>
      </section>

      <section className="mt-16 rounded-xl border border-border bg-card/50 p-6">
        <h2 className="text-xl font-bold">Honest scope</h2>
        <p className="mt-3 text-muted">
          ARE ships the <strong className="text-foreground">discipline and platform patterns</strong> for
          agentic reliability — not a production pager replacement. YAML executor, autonomy
          gates, and audit are production-ready patterns; file-backed stores and rule-based
          alerts are local-demo surfaces you swap for Postgres, Prometheus, and PagerDuty.
        </p>
      </section>
    </div>
  );
}

function Feature({ title, items }: { title: string; items: string[] }) {
  return (
    <div className="rounded-xl border border-border bg-card p-6">
      <h3 className="font-semibold">{title}</h3>
      <ul className="mt-4 space-y-2 text-sm text-muted">
        {items.map((item) => (
          <li key={item} className="flex gap-2">
            <span className="text-accent">→</span>
            <span className="font-mono text-xs leading-relaxed text-foreground">{item}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

const FALLBACK_WORKFLOWS = [
  { id: "health_check", activity: "monitoring", autonomy: "suggest", description: "HTTP probe → healthy/unhealthy → suggest restart" },
  { id: "log_scan", activity: "incident_response", autonomy: "suggest", description: "Scan demo.log for error patterns" },
  { id: "slo_burn", activity: "error_budget", autonomy: "act-with-approval", description: "Burn rate rules with freeze flag" },
  { id: "incident_triage", activity: "incident_response", autonomy: "act-with-approval", description: "Classify severity, create incident" },
  { id: "deploy_verify", activity: "change_release", autonomy: "act-with-approval", description: "Bump version, pytest + health verify" },
  { id: "postmortem_draft", activity: "postmortem", autonomy: "suggest", description: "Draft from audit + incidents" },
];
