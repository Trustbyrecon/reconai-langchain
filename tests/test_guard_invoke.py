from __future__ import annotations

from reconai import DummyAgent, ReconConfig, TrustGuard


def test_invoke_delegates_to_run() -> None:
    agent = DummyAgent()
    g = TrustGuard(agent, ReconConfig(dry_run=True))
    assert g.invoke("Summarize status") == g.run("Summarize status")


def test_call_invokes() -> None:
    agent = DummyAgent()
    g = TrustGuard(agent, ReconConfig(dry_run=True))
    assert g("Summarize status") == g.run("Summarize status")


def test_invoke_accepts_langchain_style_dict() -> None:
    class DictAgent:
        def invoke(self, payload: object, **_: object) -> str:
            assert isinstance(payload, dict)
            return f"ok:{payload.get('input')}"

    g = TrustGuard(DictAgent(), ReconConfig(dry_run=True))
    assert g.invoke({"input": "hello"}) == "ok:hello"
