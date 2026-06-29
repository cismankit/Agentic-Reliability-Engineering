"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Activity,
  Cable,
  ClipboardList,
  LayoutDashboard,
  Server,
  Workflow,
} from "lucide-react";
import { cn } from "@/lib/utils";

const links = [
  { href: "/app", label: "Command center", icon: LayoutDashboard },
  { href: "/app/incidents", label: "Incidents", icon: Activity },
  { href: "/app/workflows", label: "Workflows", icon: Workflow },
  { href: "/app/services", label: "Services", icon: Server },
  { href: "/app/connectors", label: "Connectors", icon: Cable },
  { href: "/app/audit", label: "Audit", icon: ClipboardList },
];

export function AppSidebar() {
  const pathname = usePathname();

  return (
    <aside className="flex w-56 shrink-0 flex-col border-r border-border bg-card/50">
      <div className="border-b border-border px-4 py-5">
        <Link href="/" className="font-mono text-xs uppercase tracking-widest text-accent">
          ARE
        </Link>
        <p className="mt-1 text-sm font-semibold">Ops Dashboard</p>
      </div>
      <nav className="flex flex-1 flex-col gap-1 p-3">
        {links.map(({ href, label, icon: Icon }) => {
          const active = pathname === href || (href !== "/app" && pathname.startsWith(href));
          return (
            <Link
              key={href}
              href={href}
              className={cn(
                "flex items-center gap-2 rounded-lg px-3 py-2 text-sm transition-colors",
                active ? "bg-accent/15 text-accent" : "text-muted hover:bg-border/40 hover:text-foreground"
              )}
            >
              <Icon className="h-4 w-4" />
              {label}
            </Link>
          );
        })}
      </nav>
      <div className="border-t border-border p-3 text-xs text-muted">
        Polls API every 5s
      </div>
    </aside>
  );
}
