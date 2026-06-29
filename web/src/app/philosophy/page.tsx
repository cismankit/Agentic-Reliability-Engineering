import { CodeBlock } from "@/components/code-block";

const ladder = [
  { stage: 0, name: "Bare loop", analogue: "while", status: "runnable" },
  { stage: 1, name: "Verifier + stop rule", analogue: "if / backpressure", status: "runnable" },
  { stage: 2, name: "State outside context", analogue: "variables / heap", status: "roadmap" },
  { stage: 3, name: "Maker/checker contract", analogue: "functions / interfaces", status: "roadmap" },
  { stage: 4, name: "Declarative agent graph", analogue: "the program", status: "roadmap" },
  { stage: 5, name: "What's still missing", analogue: "unnamed", status: "open question" },
];

export default function PhilosophyPage() {
  return (
    <div className="mx-auto max-w-6xl px-4 py-16 sm:px-6">
      <p className="font-mono text-sm text-accent">Philosophy</p>
      <h1 className="mt-2 text-4xl font-bold tracking-tight">
        Loop → Program
      </h1>
      <p className="mt-6 max-w-3xl text-lg text-muted">
        A <code className="rounded bg-muted/40 px-1.5 py-0.5 font-mono text-sm">for</code> loop
        is not a program — it&apos;s a control-flow primitive. The agent loop is the same:
        a <code className="rounded bg-muted/40 px-1.5 py-0.5 font-mono text-sm">while</code> wrapped
        around a sampler. The field named the loop before it named the program.
      </p>

      <section className="mt-16">
        <h2 className="text-2xl font-bold">The one disanalogy that changes everything</h2>
        <p className="mt-4 max-w-3xl text-muted">
          Classical loops are deterministic. Agent loops wrap a <em>stochastic</em> core.
          Halting is the pathological edge case in CS — in agent loops,{" "}
          <strong className="text-foreground">halting is the central engineering problem</strong>.
          The missing program layer probably looks more like control theory and distributed
          systems than classical software architecture.
        </p>
      </section>

      <section className="mt-16">
        <h2 className="text-2xl font-bold">The ladder</h2>
        <p className="mt-2 text-muted">
          This repo climbs one runnable stage at a time. Stages 0–1 ship today; reliability
          workflows are early Stage 4 — YAML graphs with verifier nodes.
        </p>
        <div className="mt-8 overflow-x-auto">
          <table className="w-full min-w-[600px] text-left text-sm">
            <thead>
              <tr className="border-b border-border text-muted">
                <th className="py-3 pr-4">Stage</th>
                <th className="py-3 pr-4">What we add</th>
                <th className="py-3 pr-4">Classical analogue</th>
                <th className="py-3">Status</th>
              </tr>
            </thead>
            <tbody>
              {ladder.map((row) => (
                <tr key={row.stage} className="border-b border-border/60">
                  <td className="py-4 pr-4 font-mono">{row.stage}</td>
                  <td className="py-4 pr-4">{row.name}</td>
                  <td className="py-4 pr-4 text-muted">{row.analogue}</td>
                  <td className="py-4">
                    <span
                      className={
                        row.status === "runnable"
                          ? "text-emerald-500"
                          : "text-muted"
                      }
                    >
                      {row.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="mt-16">
        <h2 className="text-2xl font-bold">Observe → Decide → Act → Verify</h2>
        <p className="mt-4 max-w-3xl text-muted">
          ARE applies the Stage 1 pattern to operations: agents collect signals,
          evaluate severity, act with human gates when required, and run verifiers
          to confirm outcomes. Autonomy levels gate each phase.
        </p>
        <CodeBlock>{`observe → decide → act → verify
   ↑                      |
   └──── feedback ────────┘`}</CodeBlock>
      </section>

      <section className="mt-16">
        <h2 className="text-2xl font-bold">Autonomy governance</h2>
        <div className="mt-6 grid gap-4 sm:grid-cols-2">
          {[
            { level: "observe-only", desc: "Collect signals; no decisions or actions." },
            { level: "suggest", desc: "Decide and suggest remediation; verify outcomes." },
            { level: "act-with-approval", desc: "Execute safe steps; pause for destructive." },
            { level: "act-autonomous", desc: "Full loop with destructive gates unless approved." },
          ].map((item) => (
            <div key={item.level} className="rounded-lg border border-border bg-card p-4">
              <code className="font-mono text-sm text-accent">{item.level}</code>
              <p className="mt-2 text-sm text-muted">{item.desc}</p>
            </div>
          ))}
        </div>
        <p className="mt-6 text-sm text-muted">
          All actions append to <code className="font-mono">logs/are_audit.jsonl</code>.
        </p>
      </section>
    </div>
  );
}
