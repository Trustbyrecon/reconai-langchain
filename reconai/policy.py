"""Policy hooks — maps to Recon v16-style rules; extend with server evaluation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from reconai.scoring import TrustScore


@dataclass
class PolicyDecision:
    requires_approval: bool = False
    blocked: bool = False


class PolicyEngine:
    """v0 local rules. Replace with tool-name / policy-id keyed config from Recon."""

    def __init__(self, config: dict[str, Any] | None = None) -> None:
        self._config = config or {}
        self._approval_markers: tuple[str, ...] = tuple(
            self._config.get("approval_markers", ("send_email", "wire_transfer", "delete_user"))
        )
        self._blocked_markers: tuple[str, ...] = tuple(
            self._config.get("blocked_markers", ("rm -rf", "drop database"))
        )

    def evaluate(self, result: Any, score: TrustScore) -> PolicyDecision:
        text = str(result).lower()
        if any(b in text for b in self._blocked_markers):
            return PolicyDecision(blocked=True)
        if any(a in text for a in self._approval_markers):
            return PolicyDecision(requires_approval=True)
        threshold = self._config.get("approval_below_score")
        if threshold is not None and score.value < float(threshold):
            return PolicyDecision(requires_approval=True)
        return PolicyDecision()
