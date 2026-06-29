# Roadmap

The repo climbs one rung at a time. Stages 0–1 ship runnable. The **ARE reliability layer**
(reliability workflow catalog under `are/sre/`) ships demo workflows plus an **MCP server**.
Stages 2–5 extend the loop program layer.

## ARE platform — capability matrix

| Domain | Workflow(s) / surface | Status | Next |
|--------|----------------------|--------|------|
| Agent loop reliability | stage0, stage1, workflow executor | ✅ demo | Stage 2 state persistence |
| Autonomy governance | levels + audit + MCP `are_autonomy_levels` | ✅ shipped | Policy-as-YAML |
| Monitoring & alerting | `health_check`, MCP ops tools | ✅ demo | Real Prometheus/Datadog observe steps |
| Incident response | `log_scan`, `incident_triage`, MCP incidents | ✅ demo / stub | PagerDuty + Slack act integrations |
| On-call & runbooks | YAML catalog, MCP `are_run_workflow` | ✅ scaffold | Versioned runbooks UI |
| Capacity & performance | — | 🔜 | Latency/saturation observe from metrics backend |
| Change & release | `deploy_verify` | ✅ stub | Canary analysis, rollback automation |
| Postmortems | `postmortem_draft` | ✅ stub | LLM-assisted timeline from audit log |
| Toil reduction | — | 🔜 | Detect repeat manual steps from audit |
| Error budgets | `slo_burn` | ✅ demo | Multi-window burn, policy enforcement |
| **MCP exposure** | `python -m are.mcp_server` | ✅ shipped | Remote SSE via `are.mcp_remote` |

### Reliability primitives (shipped)

- `are/sre/activities.py` — canonical activity registry (SRE activities under ARE umbrella)
- `are/sre/workflows/*.yaml` — declarative reliability runbooks
- `are/sre/verifiers/` — shell, HTTP, metric, pytest
- `shared/sre_runner.py` — observe → decide → act → verify executor
- `are/mcp_server/` — stdio MCP tools, resources, prompts
- Autonomy levels + human gates + `logs/are_audit.jsonl`

CLI: `python -m are reliability` (primary), `python -m are sre` (alias).

---

## Stage 2 — State (variables / heap)
Add a persistence layer *outside* the context window: a `progress.md` the agent
rewrites each turn, so a fresh context can resume where the last one stopped.
This is the insight that makes the Ralph loop robust — the context resets, the
state on disk doesn't.
- Demo to film: kill the loop mid-run, restart it, watch it pick up the thread.

## Stage 3 — Decomposition (functions / interfaces)
Split the single agent into **maker** and **checker** sub-agents with an explicit
contract between them (what the maker must hand over, what the checker returns).
This is the orchestrator-worker pattern, and it's the first rung that is genuinely
*multi-agent*. The contract is the point — it's the closest thing we have to a
function signature between agents.
- Open question this surfaces: there is no type system enforcing that contract.

## Stage 4 — The program (architecture)
Lift the hand-rolled control flow into a **declarative graph** (LangGraph, or a
LoopScript-style spec). Nodes are agents and checks; edges are the conditions.
Now the loop is *described*, not *coded* — the same shift from imperative to
declarative that every maturing field goes through.
- This is where the multi-agent / Emergence angle lives: the graph IS the program.
- Reliability workflows are early Stage 4: YAML graphs with verifier nodes.

## Stage 5 — What's still missing (unnamed)
The honest ending. Run the convergence experiment from arXiv:2512.10350 on our
own loops: show one configuration contract to a stable answer and another diverge.
Then list what has no name yet:
- no type system between agents
- halting as the *central* problem, not the edge case
- observability built for non-deterministic systems
- composition that survives stochasticity

This rung is the "invite me to talk about this" hook. It's a question, not a
product, and that's the most valuable thing to be holding right now.

---

### Contributing / following
Each stage is an issue. If you want to argue about what the missing layer should
be called, that's exactly the conversation this repo wants to host.
