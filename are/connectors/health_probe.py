"""HTTP health probe connector — unified health checks via registry."""
from __future__ import annotations

from typing import Any

from are.connectors.base import Connector, DeliveryResult
from are.platform.events import PlatformEvent
from are.platform.registry import check_service_health, load_services


class HealthProbeConnector(Connector):
    kind = "health_probe"

    def supports(self, event_type: str) -> bool:
        return event_type in ("health.check", "connector.test")

    def probe_all(self) -> list[dict[str, Any]]:
        results = []
        service_ids = self.config.get("services")
        for svc in load_services():
            if service_ids and svc.id not in service_ids:
                continue
            results.append({"service": svc.to_dict(), "health": check_service_health(svc)})
        return results

    def deliver(self, event: PlatformEvent) -> DeliveryResult:
        if not self.enabled:
            return DeliveryResult(self.id, False, "connector disabled")

        results = self.probe_all()
        unhealthy = [r for r in results if not r["health"].get("healthy")]
        if event.type == "connector.test":
            msg = f"probed {len(results)} service(s), {len(unhealthy)} unhealthy"
            return DeliveryResult(self.id, True, msg, {"results": results})

        return DeliveryResult(
            self.id,
            len(unhealthy) == 0,
            f"{len(results) - len(unhealthy)}/{len(results)} healthy",
            {"results": results},
        )

    def status(self) -> dict[str, Any]:
        s = super().status()
        results = self.probe_all()
        s["services_probed"] = len(results)
        s["healthy"] = sum(1 for r in results if r["health"].get("healthy"))
        return s
