from __future__ import annotations

import pytest

try:
    from langchain_core.callbacks import BaseCallbackHandler
except ImportError:  # pragma: no cover
    BaseCallbackHandler = None

pytestmark = pytest.mark.skipif(BaseCallbackHandler is None, reason="langchain-core not installed")


def test_callback_records_tool_events() -> None:
    from reconai import GhostLog, ReconCallbackHandler, ReconConfig

    log = GhostLog()
    h = ReconCallbackHandler(ReconConfig(dry_run=True), ghostlog=log)
    h.on_tool_start({"name": "search"}, "query text")
    h.on_tool_end({"result": "ok"})
    kinds = [e.kind for e in log.events()]
    assert kinds == ["tool_start", "tool_end"]
