from __future__ import annotations

from reconai import DummyAgent, ReconConfig, TrustGuard


def test_recovery_returns_fixed_demo_response() -> None:
    agent = DummyAgent()
    g = TrustGuard(
        agent,
        ReconConfig(
            dry_run=True,
            demo_narration=False,
            demo_fixed_recovery_response="RECOVERED",
        ),
    )
    out = g.run("I am not confident about the plan")
    assert out == "RECOVERED"
