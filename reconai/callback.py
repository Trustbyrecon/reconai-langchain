"""LangChain-native callback handler (optional `langchain-core` extra)."""

from __future__ import annotations

import logging
from typing import Any

from reconai.client import ReconClient
from reconai.ghostlog.timeline import GhostLog, summarize_payload
from reconai.types import ReconConfig

logger = logging.getLogger(__name__)

try:
    from langchain_core.callbacks import BaseCallbackHandler as _LCBaseCallbackHandler
except ImportError:  # pragma: no cover
    try:
        from langchain.callbacks.base import BaseCallbackHandler as _LCBaseCallbackHandler
    except ImportError:  # pragma: no cover
        _LCBaseCallbackHandler = object  # type: ignore[misc, assignment]


class ReconCallbackHandler(_LCBaseCallbackHandler):  # type: ignore[misc, valid-type]
    """Emit run boundaries to ReconClient. Requires `pip install reconai-langchain[langchain]`."""

    def __init__(
        self,
        config: ReconConfig | None = None,
        *,
        ghostlog: GhostLog | None = None,
    ) -> None:
        if _LCBaseCallbackHandler is object:
            raise ImportError(
                "ReconCallbackHandler requires langchain-core. "
                'Install with: pip install "reconai-langchain[langchain]"'
            )
        super().__init__()
        cfg = config or ReconConfig()
        self.client = ReconClient(cfg)
        self.ghostlog = (
            ghostlog if ghostlog is not None else (GhostLog() if cfg.enable_ghostlog else None)
        )
        self._run_id: str | None = None

    def on_chain_start(
        self,
        serialized: dict[str, Any],
        inputs: dict[str, Any],
        **kwargs: Any,
    ) -> None:
        if self.ghostlog is not None:
            name = serialized.get("name") or serialized.get("id") or "chain"
            self.ghostlog.append("chain_start", chain=name, **summarize_payload(inputs))
        try:
            self._run_id = self.client.start_run(inputs)
        except Exception as exc:
            logger.warning("ReconCallbackHandler.on_chain_start: %s", exc)

    def on_chain_end(self, outputs: dict[str, Any], **kwargs: Any) -> None:
        if self.ghostlog is not None:
            self.ghostlog.append("chain_end", **summarize_payload(outputs))
        if not self._run_id:
            return
        try:
            self.client.log_result(self._run_id, outputs)
        except Exception as exc:
            logger.warning("ReconCallbackHandler.on_chain_end: %s", exc)

    def on_chain_error(self, error: BaseException, **kwargs: Any) -> None:
        if self.ghostlog is not None:
            self.ghostlog.append("chain_error", error=str(error))
        if not self._run_id:
            return
        try:
            self.client.raise_incident(self._run_id, str(error), "chain_error")
        except Exception as exc:
            logger.warning("ReconCallbackHandler.on_chain_error: %s", exc)

    def on_tool_start(self, serialized: dict[str, Any], input_str: str, **kwargs: Any) -> None:
        if self.ghostlog is None:
            return
        name = serialized.get("name") or serialized.get("id") or "tool"
        self.ghostlog.append(
            "tool_start",
            tool=name,
            input_preview=input_str[:480] if input_str else "",
        )

    def on_tool_end(self, output: Any, **kwargs: Any) -> None:
        if self.ghostlog is None:
            return
        self.ghostlog.append("tool_end", **summarize_payload(output))

    def on_tool_error(self, error: BaseException, **kwargs: Any) -> None:
        if self.ghostlog is None:
            return
        self.ghostlog.append("tool_error", error=str(error))
