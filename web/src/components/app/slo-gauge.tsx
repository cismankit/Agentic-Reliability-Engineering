"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export function SloBurnGauge({
  budgetRemaining,
  burnRate,
  target,
}: {
  budgetRemaining: number;
  burnRate: number;
  target: number;
}) {
  const pct = Math.min(100, Math.max(0, budgetRemaining));
  const burnPct = Math.min(100, burnRate * 25);

  return (
    <Card>
      <CardHeader className="pb-2">
        <CardTitle className="text-sm font-medium text-muted">SLO error budget</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <div>
          <div className="mb-1 flex justify-between text-xs">
            <span className="text-muted">Budget remaining</span>
            <span className="font-mono">{budgetRemaining}%</span>
          </div>
          <div className="h-2 overflow-hidden rounded-full bg-border">
            <div
              className="h-full rounded-full bg-accent transition-all"
              style={{ width: `${pct}%` }}
            />
          </div>
        </div>
        <div>
          <div className="mb-1 flex justify-between text-xs">
            <span className="text-muted">1h burn rate</span>
            <span className="font-mono">{burnRate}x</span>
          </div>
          <div className="h-2 overflow-hidden rounded-full bg-border">
            <div
              className={`h-full rounded-full transition-all ${burnRate >= 2 ? "bg-red-500" : "bg-amber-500/80"}`}
              style={{ width: `${burnPct}%` }}
            />
          </div>
        </div>
        <p className="text-xs text-muted">Target: {target}% availability</p>
      </CardContent>
    </Card>
  );
}
