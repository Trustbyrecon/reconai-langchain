"""
Recon.AI LangChain adapter — control layer for unreliable agents.

Install::

    pip install packages/reconai-langchain
    # or, with LangChain callbacks:
    pip install "reconai-langchain[langchain]"

Quickstart::

    from reconai import TrustGuard, ReconConfig

    guarded = TrustGuard(agent, ReconConfig(dry_run=True))
    result = guarded.invoke({"input": "Your task"})  # or .run("Your task")

    # Marketing alias:
    from reconai import ReconMonitor

    guarded = ReconMonitor.wrap(agent, ReconConfig(dry_run=True))
"""

from reconai.callback import ReconCallbackHandler
from reconai.client import ReconClient
from reconai.dummy_agent import DummyAgent
from reconai.ghostlog import GhostLog, dumps_pretty, ghostlog_to_jsonable, summarize_payload
from reconai.guard import TrustGuard
from reconai.monitor import ReconMonitor
from reconai.policy import PolicyDecision, PolicyEngine
from reconai.recovery import RecoveryEngine
from reconai.scoring import TrustScore, TrustScorer, describe_reflex_reason
from reconai.types import ReconConfig
from reconai.ui import print_ghostlog_timeline, recon_step_line

__all__ = [
    "DummyAgent",
    "dumps_pretty",
    "GhostLog",
    "ghostlog_to_jsonable",
    "ReconCallbackHandler",
    "ReconClient",
    "ReconConfig",
    "ReconMonitor",
    "describe_reflex_reason",
    "summarize_payload",
    "TrustGuard",
    "TrustScore",
    "TrustScorer",
    "RecoveryEngine",
    "PolicyEngine",
    "PolicyDecision",
    "print_ghostlog_timeline",
    "recon_step_line",
]

__version__ = "0.1.0"
