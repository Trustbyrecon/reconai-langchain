"""In-memory execution timeline (GhostLog) for dry-run demos and local debugging."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any


def _preview(text: str, limit: int = 320) -> str:
    t = text.strip().replace("\n", " ")
    if len(t) <= limit:
        return t
    return t[: limit - 3] + "..."


def summarize_payload(payload: Any, limit: int = 320) -> dict[str, Any]:
    if isinstance(payload, dict):
        return {
            "shape": "dict",
            "keys": list(payload.keys())[:24],
            "preview": _preview(str(payload), limit),
        }
    return {"shape": type(payload).__name__, "preview": _preview(str(payload), limit)}


@dataclass
class TimelineEvent:
    kind: str
    data: dict[str, Any]
    ts: float = field(default_factory=time.monotonic)


class GhostLog:
    """Append-only timeline of agent / tool / trust events (v0, local-only)."""

    def __init__(self) -> None:
        self._events: list[TimelineEvent] = []

    def append(self, kind: str, **data: Any) -> None:
        self._events.append(TimelineEvent(kind=kind, data=dict(data)))

    def clear(self) -> None:
        self._events.clear()

    def events(self) -> list[TimelineEvent]:
        return list(self._events)

    def to_list(self) -> list[dict[str, Any]]:
        """JSON-friendly rows with 1-based ``step`` indices (GhostLog lite structure)."""

        return [
            {"step": i + 1, "kind": e.kind, "ts": e.ts, "data": e.data}
            for i, e in enumerate(self._events)
        ]
