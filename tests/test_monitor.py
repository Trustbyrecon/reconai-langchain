from __future__ import annotations

from reconai import DummyAgent, GhostLog, ReconConfig, ReconMonitor, TrustGuard


def test_wrap_returns_trust_guard() -> None:
    agent = DummyAgent()
    g = ReconMonitor.wrap(agent, ReconConfig(dry_run=True))
    assert isinstance(g, TrustGuard)
    assert g.run("Summarize status") == "SAFE: no risky action detected"


def test_wrap_forwards_ghostlog_kwarg() -> None:
    log = GhostLog()
    g = ReconMonitor.wrap(DummyAgent(), ReconConfig(dry_run=True), ghostlog=log)
    assert g.ghostlog is log
