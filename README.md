[![MseeP.ai Security Assessment Badge](https://mseep.net/pr/cismankit-agentic-reliability-engineering-badge.png)](https://mseep.ai/app/cismankit-agentic-reliability-engineering)

# Agentic Reliability Engineering (ARE)

**Reliability through autonomous agent loops with human gates — not traditional SRE runbooks alone.**

> No hype. No panic. Just clarity.

This repo started as **Loop → Program** — a field study in agent control flow. It now ships **ARE**: a platform where reliability work runs as **agent-verified loops** (observe → decide → act → verify) with autonomy governance, audit trails, and an **MCP server** so any client (Cursor, Claude Desktop, etc.) can invoke workflows and ops tools.

---

## What is ARE?

**ARE = Agentic Reliability Engineering** — reliability engineering where autonomous agents run closed loops with verifiers and human approval gates.

SRE practices are **one category** inside ARE, not the whole story:

| ARE domain | What it covers |
|------------|----------------|
| **Agent loop reliability** | observe→decide→act→verify, halting, verifiers (Stage 0/1 coding loops + workflow executor) |
| **Autonomy governance** | Levels (`observe-only` … `act-autonomous`), approval gates, append-only audit |
| **Reliability workflows** | Health, incidents, deploys — YAML catalogs under `are/sre/workflows/` framed as agent-verified loops |
| **Coding/task loops** | stage0/stage1 teaching loops for agent control-flow primitives |
| **Extensibility** | Add workflows/tools via YAML + MCP; local-first, no cloud required for demos |

The `are/sre/` module is the **reliability workflow catalog** (historically SRE-centric; kept for compatibility). CLI: `python -m are reliability` (primary) or `python -m are sre` (alias).

---

## ARE vs traditional SRE-only

| SRE practice | Traditional approach | What ARE adds |
|--------------|---------------------|---------------|
| Monitoring & alerting | Dashboards, pager rules | Agent loop observes SLIs, decides severity, suggests/acts on alerts |
| Incident response | Runbooks in wiki, manual triage | Declarative YAML runbooks + automated observe/decide with human gates |
| On-call | Page → human executes steps | `act-with-approval` autonomy — agent runs safe steps, pauses for destructive |
| Error budgets | Spreadsheets, policy docs | Simulated burn-rate workflows with verifiers and audit trail |
| Postmortems | Manual doc writing | Audit log → draft outline (stub workflow) |
| Toil reduction | One-off scripts | Reusable workflow catalog extensible by agents **and MCP clients** |

**Core loop (Stage 1 pattern applied to ops):**

```
observe → decide → act → verify
   ↑                      |
   └──── feedback ────────┘
```

**Autonomy levels** (per workflow): `observe-only` · `suggest` · `act-with-approval` · `act-autonomous`

**Human gates:** destructive actions require explicit approval unless configured otherwise. All actions append to `logs/are_audit.jsonl`.

---

## Ops Platform (local)

ARE includes a **runnable local ops platform** under `are/platform/` — service registry, incident manager, alert engine, scheduler, and a multi-page Streamlit dashboard. No cloud dependencies required for core workflows.

### Architecture

```mermaid
flowchart TB
  subgraph CLI["python -m are"]
    ops[ops status / watch / incidents]
    rel[reliability / sre run workflows]
    mcp[mcp_server stdio]
  end
  subgraph Platform["are/platform"]
    reg[Service Registry]
    inc[Incident Manager]
    alert[Alert Engine]
    sched[Scheduler]
    pm[Postmortem Generator]
  end
  subgraph Data["data/ + fixtures/"]
    svc[data/services.yaml]
    inj[data/incidents.json]
    fix[fixtures/demo.log + metrics.json]
    audit[logs/are_audit.jsonl]
  end
  subgraph Workflows["6 YAML runbooks"]
    hc[health_check]
    ls[log_scan]
    slo[slo_burn]
    tri[incident_triage]
    dep[deploy_verify]
    post[postmortem_draft]
  end
  ops --> Platform
  rel --> Workflows
  mcp --> Platform
  mcp --> Workflows
  Workflows --> Platform
  Platform --> Data
  sched --> alert
  alert --> inc
```

### Ops commands

| Command | What it does |
|---------|--------------|
| `python -m are ops status` | Services healthy, open incidents, SLO budget, recent alerts |
| `python -m are ops status --dashboard` | ASCII dashboard summary |
| `python -m are ops services` | List registered services |
| `python -m are ops incidents list` | List incidents |
| `python -m are ops incidents create "title"` | Create incident |
| `python -m are ops incidents resolve INC-001` | Resolve incident |
| `python -m are ops alerts` | Evaluate alert rules |
| `python -m are ops alerts --to-incident` | Fire alerts → create incidents |
| `python -m are ops watch` | Periodic health loop (Ctrl+C to stop) |
| `python -m are ops watch --once` | Single health tick |
| `python -m are ops dashboard` | ASCII dashboard |
| `python -m are ops dashboard --streamlit` | Launch Streamlit UI |

### Workflows (all 6 runnable locally)

| Workflow | Observe | Decide | Act | Verify |
|----------|---------|--------|-----|--------|
| `health_check` | HTTP probe | healthy/unhealthy | suggest restart | optional HTTP 200 |
| `log_scan` | `fixtures/demo.log` | error patterns | remediation suggest | log exists |
| `slo_burn` | `fixtures/metrics.json` | burn rate rules | freeze flag (destructive) | metric threshold |
| `incident_triage` | alerts + health | classify severity | create incident | incidents store |
| `deploy_verify` | current version | deploy ready | bump version file | pytest + health |
| `postmortem_draft` | audit + incidents | has history | write markdown | postmortems dir |

```bash
python -m are sre demo-server          # terminal 2 for health_check (alias: reliability)
python -m are reliability run health_check --yes
python -m are reliability run incident_triage --yes
python -m are reliability run deploy_verify --yes
python -m are reliability run postmortem_draft --yes
```

### Autonomy model

| Level | Observe | Decide | Act | Verify |
|-------|---------|--------|-----|--------|
| `observe-only` | ✓ | — | — | — |
| `suggest` | ✓ | ✓ | suggest only | ✓ |
| `act-with-approval` | ✓ | ✓ | ✓ (gates) | ✓ |
| `act-autonomous` | ✓ | ✓ | ✓ (destructive gated) | ✓ |

Use `--yes` to auto-approve safe actions; `--approve-all` for destructive steps.

### Data layout

| Path | Purpose |
|------|---------|
| `data/services.yaml` | Service registry (health URLs, SLO targets, owners) |
| `data/incidents.json` | Incident store (CRUD via CLI/UI/workflows) |
| `data/postmortems/` | Generated postmortem markdown drafts |
| `fixtures/demo.log` | Sample app log for log_scan / alerts |
| `fixtures/metrics.json` | SLO metrics for slo_burn / alerts |
| `fixtures/deploy/version.txt` | Simulated deploy version |
| `logs/are_audit.jsonl` | Append-only audit trail |

### Production-ready vs local-demo

| Component | Status |
|-----------|--------|
| YAML runbook executor + verifiers | **Production-ready pattern** — extend with real integrations |
| Service registry / incidents (file-backed) | **Local-demo** — swap for Postgres/API in prod |
| Alert engine (rule-based) | **Local-demo** — wire to Prometheus/Datadog |
| Autonomy gates + audit log | **Production-ready pattern** |
| Streamlit dashboard | **Local-demo** — ops UI for dev; use Grafana/PagerDuty in prod |
| LLM-enhanced triage/postmortem | **Optional** — workflows run rule-based without LLM |

---

In 2026 the field coined **loop engineering** — designing the system that prompts an agent instead of prompting it yourself. The lineage runs *prompt → context → harness → loop*, each layer wrapping the last. The technique underneath it, the **Ralph loop**, is older: Geoffrey Huntley's "a coding agent in a `while` loop," deterministically bad in an undeterministic world, and it works.

Here's the claim this repo exists to test:

**The agent loop is a control-flow primitive — the `for`/`while`/`if` of agentic systems. It is necessary and it is not a program.**

We spent decades climbing from those primitives to *programs*: procedures, types, contracts, modules, architecture. Agent engineering has the primitive solid and a few named patterns, but the layers above it are still being argued into existence. The field **named the loop before it named the program.**

This repo climbs that ladder one runnable stage at a time, and ends by pointing at the rung that doesn't have a name — which is the most interesting place to stand.

## The ladder

| Stage | What we add | Classical analogue | Status |
|------:|-------------|--------------------|--------|
| 0 | A bare loop that asks and writes | `while` | ✅ runnable |
| 1 | A verifier + stop rule + feedback | `if` / backpressure | ✅ runnable |
| 2 | State that survives a context reset | variables / heap | 🔜 roadmap |
| 3 | Maker/checker split with a contract | functions / interfaces | 🔜 roadmap |
| 4 | A declarative graph of agents | the program / architecture | 🔜 roadmap |
| 5 | What's *still* missing | (unnamed) | 🔜 the open question |

See [`docs/LADDER.md`](docs/LADDER.md) for the full argument.

## Quickstart

```bash
pip install -r requirements.txt
cp .env.example .env
set -a && source .env && set +a

# Unified CLI (recommended)
python -m are status
python -m are run stage0
python -m are run stage1
python -m are test          # wiring test, zero tokens

# SRE workflows (no LLM required for demos) — `reliability` is primary; `sre` is alias
python -m are reliability list
python -m are reliability run log_scan
python -m are reliability run slo_burn --yes          # auto-approve safe actions
python -m are reliability run health_check            # needs demo server (see below)
python -m are sre demo-server                         # terminal 2: local :8765/health
python -m are reliability status
python -m are reliability activities                  # activity → ARE phase mapping

# MCP server (stdio — for Cursor, Claude Desktop, etc.)
python -m are.mcp_server --list-tools
python -m are.mcp_server --help

# Ops platform
python -m are ops status
python -m are ops watch --once
python -m are ops incidents list
python -m are ops dashboard

# Web UI (multi-page ops dashboard + coding loops)
streamlit run ui/app.py

# Or run stages directly (still supported)
python stage0_bare_loop/run.py
python stage1_guardrails/run.py

# Prove the loop works without spending a token:
python -m pytest tests/test_wiring.py -q
```

### CLI commands

| Command | What it does |
|---------|--------------|
| `python -m are status` | Show backend, model, and whether Ollama (or your endpoint) is reachable |
| `python -m are run stage0` | Bare loop — ask and write, no verification |
| `python -m are run stage1` | Guardrails — tests after each iteration, halt when green |
| `python -m are run stage1 -n 10` | Override max iterations |
| `python -m are -i` | Interactive stage picker |
| `python -m are test` | Run wiring tests (stub agent, no LLM) |
| `python -m are reliability list` | List reliability workflows and activity coverage |
| `python -m are reliability run <workflow>` | Run observe → decide → act → verify |
| `python -m are reliability status` | Workflow catalog + recent audit entries |
| `python -m are sre demo-server` | Local health endpoint for `health_check` (alias) |
| `python -m are ops status` | Ops platform health summary |
| `python -m are ops watch --once` | Single health-check tick |
| `python -m are ops dashboard` | ASCII ops dashboard |

See **Ops Platform** section above for full ops command reference.

### Web UI

```bash
streamlit run ui/app.py
```

**Ops dashboard:** sidebar navigation — Overview, Incidents, Workflows, Services, Audit log, Coding loops.

**Coding loops page:** pick backend, model, stage (0 or 1), run agent loop with live logs.

**Workflows page:** pick workflow, set autonomy, run observe → decide → act → verify.

### Local setup (default)

Runs against [Ollama](https://ollama.com) on your machine — no cloud API key needed.

```bash
# 1. Install Ollama (macOS)
brew install ollama

# 2. Start the server (or launch the Ollama app)
ollama serve

# 3. Pull a model (gemma4 is the default; qwen2.5-coder:7b is great for code)
ollama pull gemma4:latest

# 4. Run stages as above — .env already points at localhost:11434
```

Environment variables (see `.env.example`):

| Variable | Default | Purpose |
|----------|---------|---------|
| `AGENT_BACKEND` | `ollama` | `ollama`, `openai` (any OpenAI-compatible URL), or `anthropic` |
| `AGENT_MODEL` | `gemma4:latest` | Model name in Ollama or your endpoint |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama API base (no `/v1` suffix) |

For LM Studio or vLLM, set `AGENT_BACKEND=openai`, `OPENAI_BASE_URL=http://localhost:1234/v1`, and `AGENT_MODEL` to the served model name.

For Anthropic cloud instead, set `AGENT_BACKEND=anthropic`, add `ANTHROPIC_API_KEY`, and optionally override `AGENT_MODEL`.

The task each stage solves lives in [`task/`](task/) — Roman-numeral conversion with a round-trip property and real edge cases. Small enough that the *control flow* is the star; tricky enough that you watch the loop iterate.

## Why this and not another Ralph demo

The single-agent coding loop is a crowded room. The empty room is one rung up and one domain over: **the program layer for *multiple* agents** — where "the loop runs, but where's the architecture?" stops being a metaphor and becomes the actual engineering problem. That's where Stages 3–5 go, and it's the part this repo is really about.

## Where this connects to real work

Research already naming the missing layer:
- *Agentic Software Engineering* (arXiv:2509.06216) — proposes **LoopScript**, a declarative language for an agent's workflow.
- *Dynamics of Agentic Loops* (arXiv:2512.10350) — loops as dynamical systems; contraction toward a stable attractor vs. unbounded divergence.
- *DALIA* (arXiv:2601.17435) — names "a critical missing component: a declarative layer connecting goals, capabilities and execution."

The orchestration frameworks that *are* the emerging program layer: LangGraph (graph/state machine), CrewAI (roles), OpenAI Agents SDK (handoffs), Google ADK (hierarchy), Anthropic Claude Agent SDK. Protocols: MCP + A2A.

Full reading list in [`docs/LADDER.md`](docs/LADDER.md).

---

## Connect via MCP

ARE exposes a **local stdio MCP server** so any MCP client can call platform ops, reliability workflows, and governance tools without duplicating logic.

### Setup

```bash
pip install -r requirements.txt
```

Copy [`mcp-config.example.json`](mcp-config.example.json) and set `cwd` to your ARE repo root (absolute path).

### Cursor

Add to **Cursor Settings → MCP** (or merge into your MCP config):

```json
{
  "mcpServers": {
    "are": {
      "command": "python",
      "args": ["-m", "are.mcp_server"],
      "cwd": "/absolute/path/to/Agentic-Realiability-Engineering (ARE)"
    }
  }
}
```

Use the same Python interpreter where you ran `pip install -r requirements.txt` (e.g. `.venv/bin/python` instead of `python` if needed).

### Claude Desktop

Edit `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) or `%APPDATA%\Claude\claude_desktop_config.json` (Windows) with the same `mcpServers.are` block.

### Available MCP tools

| Tool | Purpose |
|------|---------|
| `are_status` | Platform overview (services, incidents, alerts, SLO) |
| `are_list_workflows` | Reliability workflow catalog |
| `are_run_workflow` | Run workflow by name + autonomy + auto_approve |
| `are_list_incidents` / `are_create_incident` / `are_resolve_incident` | Incident CRUD |
| `are_list_services` | Service registry |
| `are_run_watch_once` | Single health watch tick |
| `are_audit_log` | Recent audit entries |
| `are_run_stage` | Run stage0/stage1 coding loop (requires LLM) |
| `are_autonomy_levels` | Explain governance model |
| `are_reliability_phases` | Explain observe/decide/act/verify |
| `are_run_history` | Workflow run history |
| `are_list_connectors` | Configured connectors |
| `are_trigger_webhook_test` | Test connector delivery |

**Resources:** `are://services`, `are://audit`, `are://workflows/{name}`

**Prompts:** `reliability_triage` — incident triage template with ARE context

### Example (CLI smoke)

```bash
python -m are.mcp_server --list-tools
python -m are.mcp_server --help
```

In a connected client, ask: *"Use are_status and are_list_workflows to summarize platform health."*

---

## Remote MCP + marketing site

ARE ships a **FastAPI remote server** (SSE MCP + REST API) and a **Next.js marketing site**.

### Remote API

```bash
pip install -r requirements.txt
uvicorn are.mcp_remote.app:app --port 8080

# Or
python -m are.mcp_remote

curl http://localhost:8080/health
curl http://localhost:8080/api/v1/status
curl http://localhost:8080/api/v1/workflows
curl http://localhost:8080/api/v1/tools
```

| Endpoint | Purpose |
|----------|---------|
| `GET /health` | Liveness + tool count |
| `GET /api/v1/status` | Platform status (`are.platform.status`) |
| `GET /api/v1/workflows` | Workflow catalog |
| `GET /api/v1/incidents` | List/create incidents |
| `GET /api/v1/services` | Service registry + health |
| `GET /api/v1/alerts` | Evaluate alert rules |
| `GET /api/v1/runs` | Workflow run history |
| `POST /api/v1/workflows/{name}/run` | Trigger workflow via HTTP |
| `GET /api/v1/connectors` | Connector status |
| `GET /api/v1/audit` | Searchable audit log |
| `GET /metrics` | Prometheus metrics export |
| `GET /api/v1/tools` | MCP tool definitions |
| `POST /api/v1/tools/call` | Invoke tool via REST (`{"name":"are_status","arguments":{}}`) |
| `GET /mcp/sse` | MCP SSE transport |
| `POST /mcp/messages/` | MCP client messages |

Optional auth: set `ARE_API_KEY` in `.env` and pass `X-ARE-API-Key` header (or `Authorization: Bearer`).

### Marketing site + live dashboard

```bash
cd web && npm install && npm run dev
```

See [`web/README.md`](web/README.md). Set `NEXT_PUBLIC_ARE_API_URL=http://localhost:8080` for live status.

**Live ops dashboard:** `http://localhost:3000/app` — command center, incidents, workflows, services, connectors, audit (polls API every 5s).

### Docker

```bash
docker compose up --build
# API: http://localhost:8080
# Web: http://localhost:3000
```

### Deploy

Full production guide (domains, env, Vercel + Railway): **[`docs/DEPLOY.md`](docs/DEPLOY.md)**.

| Component | Options |
|-----------|---------|
| API | Railway, Fly.io, Render, any container host (`Dockerfile` at repo root) |
| Web | Vercel (`web/`), set `NEXT_PUBLIC_ARE_API_URL` to hosted API |
| MCP clients | stdio locally; remote SSE URL for hosted API |

---

## Follow the build

This is a flagship I'm building in the open. Stages 2–5 land as I go — see [`ROADMAP.md`](ROADMAP.md). If the "where's the program" question is yours too, open an issue or reach out.

— Ankit · RobotBod.AI · *Where AI Gets a Body*

## License
MIT
