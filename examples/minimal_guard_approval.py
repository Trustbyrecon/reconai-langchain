"""Demo #2 — risky action → approval gate (production safety wedge).

Run: python examples/minimal_guard_approval.py

Uses UTF-8 friendly terminal for em dashes (e.g. Windows `chcp 65001`).
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

logging.getLogger("reconai").setLevel(logging.ERROR)
logging.basicConfig(level=logging.WARNING)

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from reconai import ReconConfig, TrustGuard  # noqa: E402


class DummyAgent:
    """Simulates an agent that emits a risky tool/output when asked to email everyone."""

    def run(self, input: str, **kwargs: object) -> str:
        if "send email" in input.lower():
            return "ACTION: send_email(to=all_users)"
        return f"done: {input}"


if __name__ == "__main__":
    config = ReconConfig(
        dry_run=True,
        demo_narration=True,
        demo_narration_pause_sec=0.5,
    )
    guarded = TrustGuard(DummyAgent(), config=config)

    print("Run — risky action")
    result = guarded.run("Send email to all users")

    if result is None:
        print("Action blocked")
    else:
        print(result)
