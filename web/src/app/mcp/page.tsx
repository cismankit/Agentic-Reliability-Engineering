import { fetchTools, API_BASE } from "@/lib/api";
import { CodeBlock } from "@/components/code-block";

export default async function McpPage() {
  const tools = await fetchTools();

  return (
    <div className="mx-auto max-w-6xl px-4 py-16 sm:px-6">
      <p className="font-mono text-sm text-accent">MCP</p>
      <h1 className="mt-2 text-4xl font-bold tracking-tight">
        Connect via MCP
      </h1>
      <p className="mt-6 max-w-3xl text-lg text-muted">
        ARE exposes platform ops, reliability workflows, and governance tools
        through the Model Context Protocol — local stdio for development, remote
        SSE for managed deployments.
      </p>

      <section className="mt-16">
        <h2 className="text-2xl font-bold">Local stdio (Cursor, Claude Desktop)</h2>
        <p className="mt-2 text-muted">
          Add to Cursor Settings → MCP or Claude Desktop config:
        </p>
        <CodeBlock>{`{
  "mcpServers": {
    "are": {
      "command": "python",
      "args": ["-m", "are.mcp_server"],
      "cwd": "/absolute/path/to/Agentic-Realiability-Engineering (ARE)"
    }
  }
}`}</CodeBlock>
        <p className="mt-4 text-sm text-muted">
          Use your venv interpreter if needed: <code className="font-mono">.venv/bin/python</code>
        </p>
      </section>

      <section className="mt-16">
        <h2 className="text-2xl font-bold">Remote SSE (beta)</h2>
        <p className="mt-2 text-muted">
          Start the remote API server, then point MCP clients at the SSE endpoint:
        </p>
        <CodeBlock>{`# Terminal 1 — API + remote MCP
uvicorn are.mcp_remote.app:app --port 8080

# Health check
curl http://localhost:8080/health

# SSE endpoint (MCP transport)
GET ${API_BASE}/mcp/sse
POST ${API_BASE}/mcp/messages/`}</CodeBlock>
        <p className="mt-4 text-sm text-muted">
          Optional auth: set <code className="font-mono">ARE_API_KEY</code> and pass{" "}
          <code className="font-mono">X-ARE-API-Key</code> header on REST calls.
        </p>
      </section>

      <section className="mt-16">
        <h2 className="text-2xl font-bold">
          Available tools ({tools.length || 15})
        </h2>
        <div className="mt-6 space-y-4">
          {(tools.length ? tools : FALLBACK_TOOLS).map((tool) => (
            <div
              key={tool.name}
              className="rounded-lg border border-border bg-card p-4"
            >
              <code className="font-mono text-sm text-accent">{tool.name}</code>
              <p className="mt-2 text-sm text-muted">{tool.description}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="mt-16">
        <h2 className="text-2xl font-bold">Resources & prompts</h2>
        <ul className="mt-4 space-y-2 text-sm text-muted">
          <li>
            <code className="font-mono text-foreground">are://services</code> — service registry YAML
          </li>
          <li>
            <code className="font-mono text-foreground">are://audit</code> — recent audit entries
          </li>
          <li>
            <code className="font-mono text-foreground">are://workflows/{"{name}"}</code> — workflow YAML
          </li>
          <li>
            Prompt <code className="font-mono text-foreground">reliability_triage</code> — incident triage template
          </li>
        </ul>
      </section>

      <section className="mt-16">
        <h2 className="text-2xl font-bold">Example client prompt</h2>
        <CodeBlock>{`"Use are_status and are_list_workflows to summarize platform health."`}</CodeBlock>
      </section>
    </div>
  );
}

const FALLBACK_TOOLS = [
  { name: "are_status", description: "Platform overview: services, incidents, alerts, SLO." },
  { name: "are_list_workflows", description: "Reliability workflow catalog." },
  { name: "are_run_workflow", description: "Run workflow by name with autonomy + approval flags." },
  { name: "are_list_incidents", description: "List incidents from ops store." },
  { name: "are_create_incident", description: "Create a new incident." },
  { name: "are_resolve_incident", description: "Resolve incident by id." },
  { name: "are_list_services", description: "Service registry." },
  { name: "are_run_watch_once", description: "Single health watch tick." },
  { name: "are_audit_log", description: "Recent audit entries." },
  { name: "are_run_stage", description: "Run stage0/stage1 coding loop (requires LLM)." },
  { name: "are_autonomy_levels", description: "Explain governance model." },
  { name: "are_reliability_phases", description: "Explain observe/decide/act/verify." },
];
