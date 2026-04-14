"""TrustGuard — one-line control wrapper around any LangChain agent with run()/invoke()."""

from __future__ import annotations

import logging
import time
from typing import Any

from reconai.client import ReconClient
from reconai.ghostlog.timeline import GhostLog, summarize_payload
from reconai.policy import PolicyEngine
from reconai.recovery import RecoveryEngine
from reconai.scoring import TrustScorer
from reconai.types import ReconConfig

logger = logging.getLogger(__name__)


class TrustGuard:
    def __init__(
        self,
        agent: Any,
        config: ReconConfig | None = None,
        *,
        ghostlog: GhostLog | None = None,
        **cfg_kwargs: Any,
    ) -> None:
        self.agent = agent
        self.config = config or ReconConfig(
            **{k: v for k, v in cfg_kwargs.items() if v is not None},
        )
        dict_cfg = {k: v for k, v in cfg_kwargs.items()}
        dict_cfg["demo_narration"] = self.config.demo_narration
        dict_cfg["demo_narration_pause_sec"] = self.config.demo_narration_pause_sec
        dict_cfg["demo_fixed_recovery_response"] = self.config.demo_fixed_recovery_response
        self.client = ReconClient(self.config)
        self.scorer = TrustScorer(dict_cfg)
        self.recovery = RecoveryEngine(dict_cfg)
        self.policy = PolicyEngine(dict_cfg)
        if ghostlog is not None:
            self.ghostlog = ghostlog
        elif self.config.enable_ghostlog:
            self.ghostlog = GhostLog()
        else:
            self.ghostlog = None

    def invoke(self, input: Any, **kwargs: Any) -> Any:
        """LangChain-style entrypoint; forwards the same payload shape to the wrapped agent."""
        return self.run(input, **kwargs)

    def __call__(self, input: Any, **kwargs: Any) -> Any:
        return self.invoke(input, **kwargs)

    def run(self, input: Any, **kwargs: Any) -> Any:
        run_id = self.client.start_run(input)
        try:
            if self.ghostlog is not None:
                self.ghostlog.append("run_start", **summarize_payload(input))
            result = self._invoke_agent(input, **kwargs)
            if self.ghostlog is not None:
                self.ghostlog.append("agent_completed", **summarize_payload(result))
            score = self.scorer.evaluate(input, result)
            self.client.log_result(run_id, result, score.as_dict())
            if self.ghostlog is not None:
                self.ghostlog.append("trust_evaluation", score=score.as_dict())

            decision = self.policy.evaluate(result, score)
            score_dict = score.as_dict()
            outcome_payload = {"result": result, "score": score_dict}
            if decision.blocked:
                if self.ghostlog is not None:
                    self.ghostlog.append("policy_blocked", reason="policy_block")
                self.client.raise_incident(run_id, outcome_payload, "policy_block")
                self.client.log_trust_event(run_id, "policy_block", outcome_payload)
                return None
            if decision.requires_approval:
                if self.ghostlog is not None:
                    self.ghostlog.append("requires_approval", reason="policy_or_score_gate")
                if self.config.demo_narration:
                    print("Recon detected risky action", flush=True)
                    if self.config.demo_narration_pause_sec > 0:
                        time.sleep(self.config.demo_narration_pause_sec)
                    print("Approval required", flush=True)
                self.client.raise_approval(run_id, outcome_payload)
                self.client.log_trust_event(run_id, "requires_approval", outcome_payload)
                return None
            if score.is_low_confidence:
                if self.ghostlog is not None:
                    self.ghostlog.append("low_confidence_detected", score=score_dict)
                if self.config.demo_narration:
                    print("Recon detected low confidence", flush=True)
                    if self.config.demo_narration_pause_sec > 0:
                        time.sleep(self.config.demo_narration_pause_sec)
                self.client.log_trust_event(run_id, "low_confidence", outcome_payload)
                recovered = self.recovery.handle(self.agent, input, result)
                self.client.log_recovery(run_id, recovered)
                if self.ghostlog is not None:
                    self.ghostlog.append("recovery_completed", **summarize_payload(recovered))
                return recovered

            return result
        except Exception as exc:
            if self.ghostlog is not None:
                self.ghostlog.append("run_error", error=str(exc))
            self.client.raise_incident(run_id, str(exc), "exception")
            raise

    def _invoke_agent(self, input: Any, **kwargs: Any) -> Any:
        if hasattr(self.agent, "invoke"):
            out = self.agent.invoke(input, **kwargs)
            if isinstance(out, dict) and "output" in out:
                return out["output"]
            return out
        if hasattr(self.agent, "run"):
            return self.agent.run(input, **kwargs)
        raise TypeError("Wrapped agent must implement run() or invoke()")
