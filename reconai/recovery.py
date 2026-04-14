"""Auto-recovery: retry and reprompt — the wedge behavior."""

from __future__ import annotations

import logging
import time
from typing import Any

logger = logging.getLogger(__name__)


def _run_agent(agent: Any, input: Any, **kwargs: Any) -> Any:
    if hasattr(agent, "invoke"):
        out = agent.invoke(input, **kwargs)
        if isinstance(out, dict) and "output" in out:
            return out["output"]
        return out
    if hasattr(agent, "run"):
        return agent.run(input, **kwargs)
    raise TypeError("Agent must implement run() or invoke()")


class RecoveryEngine:
    def __init__(self, config: dict[str, Any] | None = None) -> None:
        self._config = config or {}

    def handle(self, agent: Any, input: Any, failed_output: Any) -> Any:
        fixed = self._config.get("demo_fixed_recovery_response")
        if fixed is not None:
            if self._config.get("demo_narration"):
                print("Recovery triggered", flush=True)
                pause = float(self._config.get("demo_narration_pause_sec") or 0)
                if pause > 0:
                    time.sleep(pause)
            logger.debug("RecoveryEngine: demo fixed response")
            return fixed

        if self._config.get("demo_narration"):
            print("Recon retrying...", flush=True)
            pause = float(self._config.get("demo_narration_pause_sec") or 0)
            if pause > 0:
                time.sleep(pause)
        logger.debug("RecoveryEngine: retrying agent run")
        try:
            retry_out = _run_agent(agent, input)
            if _nonempty_output(retry_out):
                return retry_out
        except Exception as first_exc:
            logger.warning("RecoveryEngine: retry failed (%s); reprompting", first_exc)
        reprompt = f"Retry carefully. Prior attempt failed. Task: {input}"
        return _run_agent(agent, reprompt)


def _nonempty_output(output: Any) -> bool:
    if output is None:
        return False
    if isinstance(output, str):
        return bool(output.strip())
    if isinstance(output, dict) and "output" in output:
        return _nonempty_output(output.get("output"))
    return True
