"""ARE ops platform — service registry, incidents, alerts, scheduler."""
from are.platform.alerts import Alert, alert_to_incident, evaluate_all
from are.platform.incidents import Incident, create_incident, list_incidents, resolve_incident
from are.platform.postmortem import generate_postmortem_draft
from are.platform.registry import Service, load_services, register_service
from are.platform.scheduler import run_watch_tick, watch_loop
from are.platform.status import ascii_dashboard, platform_status

__all__ = [
    "Alert",
    "Incident",
    "Service",
    "alert_to_incident",
    "ascii_dashboard",
    "create_incident",
    "evaluate_all",
    "generate_postmortem_draft",
    "list_incidents",
    "load_services",
    "platform_status",
    "register_service",
    "resolve_incident",
    "run_watch_tick",
    "watch_loop",
]
