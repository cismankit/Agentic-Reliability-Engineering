import Link from "next/link";
import { LiveStatus } from "@/components/live-status";

export default function HomePage() {
  return (
    <div className="gradient-mesh">
      <section className="mx-auto max-w-6xl px-4 py-20 sm:px-6 sm:py-28">
        <p className="font-mono text-sm uppercase tracking-widest text-accent">
          Agentic Reliability Engineering
        </p>
        <h1 className="mt-4 max-w-3xl text-4xl font-bold tracking-tight text-balance sm:text-5xl lg:text-6xl">
          Engineering agentic AI systems — reliability is the big question.
        </h1>
        <p className="mt-6 max-w-2xl text-lg text-muted text-balance">
          Autonomous agents are proliferating. Capability outpaces trust: halting,
          verification, governance, and audit still lag behind. ARE is the
          discipline and control plane for making agentic systems trustworthy —
          not SRE-only, but loops, verifiers, human gates, workflows, and MCP
          for the world.
        </p>
        <div className="mt-10 flex flex-wrap gap-4">
          <Link
            href="/app"
            className="rounded-lg bg-accent px-6 py-3 font-medium text-accent-foreground transition hover:opacity-90"
          >
            Open Dashboard
          </Link>
          <Link
            href="/docs"
            className="rounded-lg border border-border px-6 py-3 font-medium transition hover:bg-muted/30"
          >
            Get Started
          </Link>
          <a
            href="https://github.com"
            className="rounded-lg border border-border px-6 py-3 font-medium transition hover:bg-muted/30"
            rel="noopener noreferrer"
            target="_blank"
          >
            GitHub
          </a>
        </div>
      </section>

      <section className="mx-auto max-w-6xl px-4 pb-16 sm:px-6">
        <LiveStatus />
      </section>

      <section className="border-y border-border/60 bg-card/40 py-20">
        <div className="mx-auto max-w-6xl px-4 sm:px-6">
          <h2 className="text-2xl font-bold">The agentic reliability crisis</h2>
          <div className="mt-8 grid gap-8 md:grid-cols-3">
            <ProblemCard
              title="Loops without halting"
              body="The agent loop is a control-flow primitive — necessary, not a program. In stochastic systems, knowing when to stop is the central engineering problem, not an edge case."
            />
            <ProblemCard
              title="Capability without verification"
              body="Observe → decide → act ships fast. Verify and audit trail behind. Destructive actions need gates; autonomy levels need enforcement, not policy slides."
            />
            <ProblemCard
              title="SRE patterns, agentic scale"
              body="Traditional runbooks don't compose across MCP clients, multi-agent graphs, and non-deterministic cores. ARE unifies reliability workflows under one loop model."
            />
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-6xl px-4 py-20 sm:px-6">
        <h2 className="text-2xl font-bold">The ARE thesis</h2>
        <p className="mt-4 max-w-3xl text-muted">
          <strong className="text-foreground">ARE = Agentic Reliability Engineering</strong> —
          reliability where autonomous agents run closed loops with verifiers and
          human approval gates. SRE is one category inside ARE, not the whole story.
        </p>
        <div className="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {[
            { title: "Agent loop reliability", desc: "observe→decide→act→verify, halting, verifiers" },
            { title: "Autonomy governance", desc: "Levels, approval gates, append-only audit" },
            { title: "Reliability workflows", desc: "6 YAML runbooks — health, incidents, deploys" },
            { title: "MCP control plane", desc: "15 tools for any MCP client" },
          ].map((item) => (
            <div key={item.title} className="rounded-xl border border-border bg-card p-5">
              <h3 className="font-semibold">{item.title}</h3>
              <p className="mt-2 text-sm text-muted">{item.desc}</p>
            </div>
          ))}
        </div>
        <p className="mt-8 font-mono text-sm text-accent">
          observe → decide → act → verify
        </p>
      </section>

      <section className="border-t border-border/60 bg-card/30 py-16">
        <div className="mx-auto max-w-6xl px-4 sm:px-6">
          <h2 className="text-center text-2xl font-bold">Built in the open</h2>
          <div className="mt-10 grid gap-6 sm:grid-cols-3">
            <SocialProof stat="Open source" detail="MIT licensed — extend workflows, verifiers, connectors" />
            <SocialProof stat="MCP native" detail="15 stdio tools + remote SSE API for any client" />
            <SocialProof stat="69+ tests" detail="Workflow executor, platform, connectors, REST API" />
          </div>
        </div>
      </section>

      <section className="border-t border-border/60 py-16">
        <div className="mx-auto max-w-6xl px-4 text-center sm:px-6">
          <h2 className="text-2xl font-bold">That&apos;s where we come in.</h2>
          <p className="mx-auto mt-4 max-w-2xl text-muted">
            Local-first platform: CLI, ops dashboard, workflow executor, and MCP —
            runnable today without cloud dependencies.
          </p>
          <Link
            href="/app"
            className="mt-8 inline-block rounded-lg bg-accent px-6 py-3 font-medium text-accent-foreground"
          >
            Open live dashboard
          </Link>
        </div>
      </section>
    </div>
  );
}

function ProblemCard({ title, body }: { title: string; body: string }) {
  return (
    <div className="rounded-xl border border-border bg-background p-6">
      <h3 className="font-semibold">{title}</h3>
      <p className="mt-3 text-sm text-muted">{body}</p>
    </div>
  );
}

function SocialProof({ stat, detail }: { stat: string; detail: string }) {
  return (
    <div className="rounded-xl border border-border bg-background p-6 text-center">
      <p className="font-mono text-2xl font-bold text-accent">{stat}</p>
      <p className="mt-2 text-sm text-muted">{detail}</p>
    </div>
  );
}
