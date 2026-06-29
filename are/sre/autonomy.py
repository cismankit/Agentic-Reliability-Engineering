"""Autonomy levels and human approval gates for SRE workflows."""
from __future__ import annotations

from enum import Enum


class AutonomyLevel(str, Enum):
    """How much the agent may do without human intervention."""

    OBSERVE_ONLY = "observe-only"
    SUGGEST = "suggest"
    ACT_WITH_APPROVAL = "act-with-approval"
    ACT_AUTONOMOUS = "act-autonomous"

    @classmethod
    def from_str(cls, value: str) -> AutonomyLevel:
        normalized = value.strip().lower().replace("_", "-")
        for level in cls:
            if level.value == normalized:
                return level
        raise ValueError(
            f"unknown autonomy level {value!r}; "
            f"use one of: {', '.join(l.value for l in cls)}"
        )


def should_run_phase(level: AutonomyLevel, phase: str) -> bool:
    if phase == "observe":
        return True
    if phase == "decide":
        return level != AutonomyLevel.OBSERVE_ONLY
    if phase == "act":
        return level in (AutonomyLevel.ACT_WITH_APPROVAL, AutonomyLevel.ACT_AUTONOMOUS)
    if phase == "verify":
        return level != AutonomyLevel.OBSERVE_ONLY
    return False


def needs_approval(
    level: AutonomyLevel,
    destructive: bool,
    auto_approve_safe: bool = False,
) -> bool:
    """Return True if the act step must pause for human approval."""
    if level == AutonomyLevel.OBSERVE_ONLY or level == AutonomyLevel.SUGGEST:
        return False
    if level == AutonomyLevel.ACT_AUTONOMOUS and not destructive:
        return False
    if level == AutonomyLevel.ACT_WITH_APPROVAL:
        if destructive:
            return True
        return not auto_approve_safe
    if level == AutonomyLevel.ACT_AUTONOMOUS and destructive:
        return True
    return False
