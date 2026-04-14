"""Minimal TrustGuard demo: no LangChain required.

Product narrative on stdout; Recon loggers stay quiet unless you raise their level.

For UTF-8 terminals (em dashes): Windows `chcp 65001` or use a UTF-8 terminal.

Optional video pacing: set DEMO_PAUSE_SEC = 0.5 below.
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

# System noise off; prints are the story. Use logging.DEBUG on "reconai" for engineering detail.
logging.getLogger("reconai").setLevel(logging.ERROR)
logging.basicConfig(level=logging.WARNING)

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from reconai import ReconConfig, TrustGuard  # noqa: E402

# Set to 0.5 (seconds) for a more “alive” recording; keep 0 for snappy CI / local runs.
DEMO_PAUSE_SEC = 0.0


class DummyAgent:
    """Stub agent: empty output simulates a bad run so TrustGuard can recover."""

    def run(self, input: str, **kwargs: object) -> str:
        # Exact match only — substring would match the recovery reprompt and loop empty forever.
        if input.lower().strip() == "trigger empty":
            return ""
        return f"done: {input}"


if __name__ == "__main__":
    agent = DummyAgent()
    guarded = TrustGuard(
        agent,
        ReconConfig(
            dry_run=True,
            demo_narration=True,
            demo_narration_pause_sec=DEMO_PAUSE_SEC,
        ),
    )

    print("Run 1 — normal")
    print(guarded.run("Hello world"))
    print()
    print("Run 2 — low confidence")
    # Narration for detection + retry is emitted inside TrustGuard / RecoveryEngine (correct order).
    print(guarded.run("trigger empty"))
