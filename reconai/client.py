"""HTTP bridge to Recon.AI backend. Endpoint shapes are stubs until public agent-run API ships."""

from __future__ import annotations

import logging
import uuid
from typing import Any

import httpx

from reconai.types import ReconConfig

logger = logging.getLogger(__name__)


class ReconClient:
    """POST helpers aligned with a future `/runs` surface; use `dry_run` until APIs are public."""

    def __init__(self, config: ReconConfig) -> None:
        self._config = config

    def _headers(self) -> dict[str, str]:
        h = {"Content-Type": "application/json", **dict(self._config.extra_headers)}
        if self._config.api_key:
            h["Authorization"] = f"Bearer {self._config.api_key}"
        return h

    def _url(self, path: str) -> str:
        base = self._config.base_url.rstrip("/")
        return f"{base}{path}"

    def start_run(self, input_payload: Any) -> str:
        run_id = str(uuid.uuid4())
        if self._config.dry_run:
            logger.debug("ReconClient.start_run dry_run id=%s input=%r", run_id, input_payload)
            return run_id
        body = {
            "input": input_payload,
            "team_id": self._config.team_id,
            "source": self._config.source,
            "source_env": self._config.source_env,
        }
        try:
            with httpx.Client(timeout=self._config.timeout_seconds) as client:
                r = client.post(self._url("/runs"), json=body, headers=self._headers())
                r.raise_for_status()
                data = r.json()
                return str(data.get("run_id", run_id))
        except Exception as exc:
            logger.warning("ReconClient.start_run failed: %s; using local id", exc)
            return run_id

    def log_result(self, run_id: str, result: Any, score: Any | None = None) -> None:
        if self._config.dry_run:
            logger.debug("ReconClient.log_result dry_run id=%s score=%s", run_id, score)
            return
        body = {"result": result, "score": score}
        try:
            with httpx.Client(timeout=self._config.timeout_seconds) as client:
                r = client.post(
                    self._url(f"/runs/{run_id}/result"),
                    json=body,
                    headers=self._headers(),
                )
                r.raise_for_status()
        except Exception as exc:
            logger.warning("ReconClient.log_result failed: %s", exc)

    def log_recovery(self, run_id: str, recovered: Any) -> None:
        if self._config.dry_run:
            logger.debug("ReconClient.log_recovery dry_run id=%s", run_id)
            return
        try:
            with httpx.Client(timeout=self._config.timeout_seconds) as client:
                r = client.post(
                    self._url(f"/runs/{run_id}/recovery"),
                    json={"recovered": recovered},
                    headers=self._headers(),
                )
                r.raise_for_status()
        except Exception as exc:
            logger.warning("ReconClient.log_recovery failed: %s", exc)

    def raise_incident(self, run_id: str, payload: Any, reason: str) -> None:
        if self._config.dry_run:
            logger.debug(
                "ReconClient.raise_incident dry_run id=%s reason=%s payload=%r",
                run_id,
                reason,
                payload,
            )
            return
        try:
            with httpx.Client(timeout=self._config.timeout_seconds) as client:
                r = client.post(
                    self._url("/trust-incidents"),
                    json={"run_id": run_id, "payload": payload, "reason": reason},
                    headers=self._headers(),
                )
                r.raise_for_status()
        except Exception as exc:
            logger.warning("ReconClient.raise_incident failed: %s", exc)

    def raise_approval(self, run_id: str, payload: Any) -> None:
        if self._config.dry_run:
            logger.debug("ReconClient.raise_approval dry_run id=%s payload=%r", run_id, payload)
            return
        try:
            with httpx.Client(timeout=self._config.timeout_seconds) as client:
                r = client.post(
                    self._url("/trust-approvals"),
                    json={"run_id": run_id, "payload": payload},
                    headers=self._headers(),
                )
                r.raise_for_status()
        except Exception as exc:
            logger.warning("ReconClient.raise_approval failed: %s", exc)

    def log_trust_event(self, run_id: str, event_type: str, payload: Any) -> None:
        """Record a trust decision for audit / analytics.

        Stub → ``/runs/{id}/trust-events`` when live.
        """

        if self._config.dry_run:
            logger.debug(
                "ReconClient.log_trust_event dry_run id=%s type=%s payload=%r",
                run_id,
                event_type,
                payload,
            )
            return
        body = {"event_type": event_type, "payload": payload}
        try:
            with httpx.Client(timeout=self._config.timeout_seconds) as client:
                r = client.post(
                    self._url(f"/runs/{run_id}/trust-events"),
                    json=body,
                    headers=self._headers(),
                )
                r.raise_for_status()
        except Exception as exc:
            logger.warning("ReconClient.log_trust_event failed: %s", exc)