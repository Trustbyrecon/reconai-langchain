"""Configuration and shared types for the Recon.AI LangChain adapter."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field


@dataclass
class ReconConfig:
    """SDK configuration. Wire `base_url` to your Recon API when available."""

    api_key: str | None = None
    base_url: str = "https://api.recon.ai"
    team_id: str | None = None
    source: str | None = "langchain"
    source_env: str | None = None
    # When True, HTTP calls are skipped but local run ids and logging still flow.
    dry_run: bool = True
    timeout_seconds: float = 30.0
    extra_headers: Mapping[str, str] = field(default_factory=dict)
    # Narration lines during low-confidence recovery (demos / video).
    demo_narration: bool = False
    # Pause between narration lines (0 = none; ~0.5 for recordings).
    demo_narration_pause_sec: float = 0.0
    # If set, recovery returns this string (skips live retry; tight demos).
    demo_fixed_recovery_response: str | None = None
    # If True, TrustGuard records a GhostLog timeline (see ``guard.ghostlog``).
    enable_ghostlog: bool = False
