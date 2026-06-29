import Link from "next/link";

export default function PricingPage() {
  return (
    <div className="mx-auto max-w-6xl px-4 py-16 sm:px-6">
      <p className="font-mono text-sm text-accent">Community</p>
      <h1 className="mt-2 text-4xl font-bold tracking-tight">
        Open source + managed remote
      </h1>
      <p className="mt-6 max-w-3xl text-lg text-muted">
        ARE is MIT-licensed and local-first. Run everything on your machine today.
        Managed remote MCP is in beta for teams that want hosted SSE without
        operating the control plane themselves.
      </p>

      <div className="mt-16 grid gap-8 md:grid-cols-2">
        <Plan
          name="Open Source"
          price="Free"
          description="Full platform — CLI, workflows, ops dashboard, stdio MCP."
          features={[
            "All 6 reliability workflows",
            "15 MCP tools (stdio)",
            "Autonomy gates + audit log",
            "Streamlit ops dashboard",
            "Stage 0/1 coding loops",
            "Self-hosted remote API (FastAPI)",
          ]}
          cta="Get Started"
          href="/docs"
          highlighted
        />
        <Plan
          name="Managed Remote MCP"
          price="Beta"
          description="Hosted SSE endpoint with API key auth — same tools, no infra to run."
          features={[
            "Remote MCP at /mcp/sse",
            "REST status API for dashboards",
            "ARE_API_KEY authentication",
            "Deploy to Railway, Fly, or your VPC",
            "Community support via GitHub issues",
          ]}
          cta="Deploy yourself"
          href="/docs"
        />
      </div>

      <section className="mt-16 rounded-xl border border-border bg-card/50 p-8">
        <h2 className="text-xl font-bold">What we&apos;re not claiming</h2>
        <p className="mt-4 text-muted">
          ARE is the <strong className="text-foreground">discipline and platform</strong> for
          agentic reliability — not a drop-in PagerDuty replacement or a magic
          &quot;agents never fail&quot; guarantee. We ship patterns you extend: YAML
          runbooks, verifiers, human gates, and MCP as the control plane for
          autonomous systems.
        </p>
        <p className="mt-4 text-muted">
          Stages 2–5 of the Loop → Program ladder are on the roadmap. Follow the
          build in the open — see ROADMAP.md.
        </p>
        <Link
          href="/philosophy"
          className="mt-6 inline-block text-accent hover:underline"
        >
          Read the philosophy →
        </Link>
      </section>
    </div>
  );
}

function Plan({
  name,
  price,
  description,
  features,
  cta,
  href,
  highlighted,
}: {
  name: string;
  price: string;
  description: string;
  features: string[];
  cta: string;
  href: string;
  highlighted?: boolean;
}) {
  return (
    <div
      className={`rounded-xl border p-8 ${
        highlighted
          ? "border-accent bg-accent/5"
          : "border-border bg-card"
      }`}
    >
      <h3 className="text-lg font-semibold">{name}</h3>
      <p className="mt-2 text-3xl font-bold">{price}</p>
      <p className="mt-3 text-sm text-muted">{description}</p>
      <ul className="mt-6 space-y-3 text-sm">
        {features.map((f) => (
          <li key={f} className="flex gap-2 text-muted">
            <span className="text-accent">✓</span>
            {f}
          </li>
        ))}
      </ul>
      <Link
        href={href}
        className={`mt-8 inline-block rounded-lg px-6 py-3 text-sm font-medium ${
          highlighted
            ? "bg-accent text-accent-foreground"
            : "border border-border hover:bg-muted/30"
        }`}
      >
        {cta}
      </Link>
    </div>
  );
}
