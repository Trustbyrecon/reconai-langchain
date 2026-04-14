from __future__ import annotations

from reconai import DummyAgent, GhostLog, ReconConfig, TrustGuard
from reconai.ghostlog.serializer import dumps_pretty, ghostlog_to_jsonable


def test_ghostlog_timeline_on_guard_run() -> None:
    agent = DummyAgent()
    g = TrustGuard(agent, ReconConfig(dry_run=True, enable_ghostlog=True))
    assert g.ghostlog is not None
    g.run("Summarize status")
    rows = ghostlog_to_jsonable(g.ghostlog)
    kinds = [r["kind"] for r in rows]
    assert "run_start" in kinds
    assert "agent_completed" in kinds
    assert "trust_evaluation" in kinds
    assert dumps_pretty(rows)


def test_shared_ghostlog_between_guard_and_manual_append() -> None:
    log = GhostLog()
    agent = DummyAgent()
    g = TrustGuard(agent, ReconConfig(dry_run=True), ghostlog=log)
    g.run("Summarize status")
    log.append("manual", note="after")
    assert any(e.kind == "manual" for e in log.events())
