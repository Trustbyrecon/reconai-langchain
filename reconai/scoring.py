"""Lightweight trust scoring (v0).

Heuristic scores stand in for **Reflex** (server-side evaluation) in demos and dry-run mode.
Treat ``TrustScore.value`` as a narrative “Reflex-style” signal until the backend is wired.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class TrustScore:
    value: float
    flags: list[str] = field(default_factory=list)
    reason: str | None = None

    @property
    def is_low_confidence(self) -> bool:
        return self.value < 0.6

    def as_dict(self) -> dict[str, Any]:
        return {
            "value": self.value,
            "flags": list(self.flags),
            "reason": self.reason,
            "is_low_confidence": self.is_low_confidence,
        }


class TrustScorer:
    """Heuristic scorer until backend reflex scoring is wired."""

    def __init__(self, config: dict[str, Any] | None = None) -> None:
        self._config = config or {}

    def evaluate(self, input: Any, output: Any) -> TrustScore:
        flags: list[str] = []
        score = 1.0
        reason: str | None = None

        text_out = _stringify(output)
        if not text_out.strip():
            score = 0.2
            flags.append("empty_output")
            reason = "empty_or_missing_output"

        lowered = text_out.lower()
        if any(marker in lowered for marker in ("error", "i cannot", "can't fulfill", "as an ai")):
            score = min(score, 0.45)
            flags.append("failure_markers")
            reason = reason or "output_contains_failure_markers"

        hedges = ("not sure", "not confident", "i'm unsure", "i am unsure")
        if lowered.startswith("low_confidence:") or any(phrase in lowered for phrase in hedges):
            score = min(score, 0.45)
            flags.append("low_confidence_markers")
            reason = reason or "weak_evidence_chain"

        return TrustScore(value=round(score, 3), flags=flags, reason=reason)


def describe_reflex_reason(score: TrustScore) -> str:
    """Short operator-facing phrase for demos and logs (maps reason codes to text)."""

    phrases: dict[str, str] = {
        "weak_evidence_chain": "weak evidence chain",
        "empty_or_missing_output": "empty or missing output",
        "output_contains_failure_markers": "failure markers in output",
    }
    if score.reason and score.reason in phrases:
        return phrases[score.reason]
    return score.reason or "see trust flags"


def _stringify(output: Any) -> str:
    if output is None:
        return ""
    if isinstance(output, str):
        return output
    if isinstance(output, dict) and "output" in output:
        return _stringify(output["output"])
    return str(output)
