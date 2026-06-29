import { CodeBlock } from "@/components/code-block";

export default function DocsPage() {
  return (
    <div className="mx-auto max-w-6xl px-4 py-16 sm:px-6">
      <p className="font-mono text-sm text-accent">Docs</p>
      <h1 className="mt-2 text-4xl font-bold tracking-tight">Quickstart</h1>
      <p className="mt-6 max-w-3xl text-lg text-muted">
        Real commands from the ARE repository — no placeholders. Local-first
        with Ollama by default; reliability workflows run without an LLM.
      </p>

      <section className="mt-12">
        <h2 className="text-xl font-bold">1. Install</h2>
        <CodeBlock>{`pip install -r requirements.txt
cp .env.example .env
set -a && source .env && set +a`}</CodeBlock>
      </section>

      <section className="mt-12">
        <h2 className="text-xl font-bold">2. Verify wiring (zero tokens)</h2>
        <CodeBlock>{`python -m are test
python -m pytest tests/test_wiring.py -q`}</CodeBlock>
      </section>

      <section className="mt-12">
        <h2 className="text-xl font-bold">3. Platform status</h2>
        <CodeBlock>{`python -m are status
python -m are ops status
python -m are reliability status`}</CodeBlock>
      </section>

      <section className="mt-12">
        <h2 className="text-xl font-bold">4. Run reliability workflows</h2>
        <CodeBlock>{`python -m are reliability list
python -m are reliability run log_scan
python -m are reliability run slo_burn --yes
python -m are sre demo-server          # terminal 2 for health_check
python -m are reliability run health_check --yes`}</CodeBlock>
      </section>

      <section className="mt-12">
        <h2 className="text-xl font-bold">5. Agent coding loops</h2>
        <CodeBlock>{`# Requires Ollama or configured LLM backend
ollama serve
ollama pull gemma4:latest

python -m are run stage0
python -m are run stage1
python -m are run stage1 -n 10`}</CodeBlock>
      </section>

      <section className="mt-12">
        <h2 className="text-xl font-bold">6. MCP server</h2>
        <CodeBlock>{`python -m are.mcp_server --list-tools
python -m are.mcp_server --help`}</CodeBlock>
      </section>

      <section className="mt-12">
        <h2 className="text-xl font-bold">7. Remote API + marketing site</h2>
        <CodeBlock>{`# API (MCP SSE + REST)
uvicorn are.mcp_remote.app:app --port 8080
curl http://localhost:8080/health
curl http://localhost:8080/api/v1/workflows

# Marketing site
cd web && npm install && npm run dev`}</CodeBlock>
      </section>

      <section className="mt-12">
        <h2 className="text-xl font-bold">8. Docker</h2>
        <CodeBlock>{`docker compose up --build
# API: http://localhost:8080
# Web: http://localhost:3000`}</CodeBlock>
      </section>

      <section className="mt-12 rounded-xl border border-border bg-card/50 p-6">
        <h2 className="text-xl font-bold">Environment variables</h2>
        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-border text-muted">
                <th className="py-2 pr-4">Variable</th>
                <th className="py-2 pr-4">Default</th>
                <th className="py-2">Purpose</th>
              </tr>
            </thead>
            <tbody className="text-muted">
              <tr className="border-b border-border/60">
                <td className="py-2 pr-4 font-mono text-foreground">AGENT_BACKEND</td>
                <td className="py-2 pr-4">ollama</td>
                <td className="py-2">LLM backend for coding loops</td>
              </tr>
              <tr className="border-b border-border/60">
                <td className="py-2 pr-4 font-mono text-foreground">ARE_API_KEY</td>
                <td className="py-2 pr-4">—</td>
                <td className="py-2">Optional remote API auth</td>
              </tr>
              <tr>
                <td className="py-2 pr-4 font-mono text-foreground">NEXT_PUBLIC_ARE_API_URL</td>
                <td className="py-2 pr-4">localhost:8080</td>
                <td className="py-2">Marketing site API target</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
