"""Marketing-friendly entrypoint — thin facade over TrustGuard."""

from __future__ import annotations

from typing import Any

from reconai.guard import TrustGuard
from reconai.types import ReconConfig


class ReconMonitor:
    """Public entrypoint: ``ReconMonitor.wrap(agent, ...)`` returns a ``TrustGuard``."""

    @staticmethod
    def wrap(agent: Any, config: ReconConfig | None = None, **cfg_kwargs: Any) -> TrustGuard:
        """Wrap a LangChain-style agent; forwards ``ghostlog=`` to ``TrustGuard``."""

        ghostlog = cfg_kwargs.pop("ghostlog", None)
        return TrustGuard(agent=agent, config=config, ghostlog=ghostlog, **cfg_kwargs)
