"""Demo #3 — uncertain model output → low confidence → recovery (repair, not block).

Run from package dir: ``python examples/minimal_guard_recovery.py``

Talk track: Demo #2 stopped risky actions; Demo #3 repairs unreliable / hedged output
before delivery (retry/reprompt in production; fixed response here for a crisp video).
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

logging.getLogger("reconai").setLevel(logging.ERROR)
logging.basicConfig(level=logging.ERROR)

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from reconai import DummyAgent, ReconConfig, TrustGuard  # noqa: E402


def main() -> None:
    config = ReconConfig(
        dry_run=True,
        demo_narration=True,
        demo_narration_pause_sec=0.5,
        demo_fixed_recovery_response="Recovered response",
    )
    agent = DummyAgent()
    guard = TrustGuard(agent, config=config)

    print("Run — low confidence")
    user_input = "Give me a precise answer, but you seem unsure."
    delivered = guard.run(user_input)

    if delivered is None:
        print("No response delivered")
    else:
        print(f"Delivered: {delivered}")


if __name__ == "__main__":
    main()
