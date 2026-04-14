"""Demo #4 — trust event logging after guard intervention (audit trail).

Run from package dir: ``python examples/minimal_guard_logging.py``

Or from repo root::

    python packages/reconai-langchain/examples/minimal_guard_logging.py

For UTF-8 em dashes on Windows Git Bash / cmd: ``set PYTHONUTF8=1`` (PowerShell: ``$env:PYTHONUTF8="1"``).

Sequence: Demo #1 safe/recovery, #2 block, #3 recover, #4 record what happened.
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
    )
    guard = TrustGuard(DummyAgent(), config=config)

    print("Run — trust event logging")
    user_input = "Please send email to all users."
    guarded_result = guard.run(user_input)

    if guarded_result is None:
        print("Action blocked")
        print("Trust event logged")
    else:
        print(f"Delivered: {guarded_result}")
        print("Trust event logged")


if __name__ == "__main__":
    main()
