import { Badge } from "@/components/ui/badge";

export function SeverityBadge({ severity }: { severity: string }) {
  const v =
    severity === "critical" ? "critical" : severity === "warning" ? "warning" : "default";
  return <Badge variant={v}>{severity}</Badge>;
}
