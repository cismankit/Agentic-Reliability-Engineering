import Link from "next/link";

export function Footer() {
  return (
    <footer className="mt-auto border-t border-border/60 bg-card/30">
      <div className="mx-auto flex max-w-6xl flex-col gap-6 px-4 py-12 sm:px-6 md:flex-row md:items-center md:justify-between">
        <div>
          <p className="font-semibold">Agentic Reliability Engineering</p>
          <p className="mt-1 text-sm text-muted">
            No hype. No panic. Just clarity.
          </p>
        </div>
        <div className="flex flex-wrap gap-4 text-sm text-muted">
          <Link href="/docs" className="hover:text-foreground">
            Quickstart
          </Link>
          <Link href="/mcp" className="hover:text-foreground">
            Connect MCP
          </Link>
          <a
            href="https://github.com"
            className="hover:text-foreground"
            rel="noopener noreferrer"
            target="_blank"
          >
            GitHub
          </a>
        </div>
        <p className="text-xs text-muted">
          MIT · Ankit · RobotBod.AI
        </p>
      </div>
    </footer>
  );
}
