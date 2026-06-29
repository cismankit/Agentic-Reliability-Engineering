"use client";

import { cn } from "@/lib/utils";

export function TerminalLog({ lines, className }: { lines: string[]; className?: string }) {
  return (
    <div
      className={cn(
        "max-h-80 overflow-y-auto rounded-lg border border-border bg-[#0a0f1a] p-4 font-mono text-xs leading-relaxed text-emerald-400/90",
        className
      )}
    >
      {lines.length === 0 ? (
        <span className="text-muted">Waiting for output…</span>
      ) : (
        lines.map((line, i) => (
          <div key={i} className="whitespace-pre-wrap">
            <span className="mr-2 select-none text-teal-600/60">{">"}</span>
            {line}
          </div>
        ))
      )}
    </div>
  );
}
