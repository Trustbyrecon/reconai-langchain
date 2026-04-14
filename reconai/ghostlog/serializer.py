"""Serialize GhostLog timelines to JSON-friendly structures."""

from __future__ import annotations

import json
from typing import Any

from reconai.ghostlog.timeline import GhostLog


def ghostlog_to_jsonable(log: GhostLog) -> list[dict[str, Any]]:
    return log.to_list()


def dumps_pretty(events: list[dict[str, Any]], *, indent: int = 2) -> str:
    return json.dumps(events, indent=indent, default=str)
