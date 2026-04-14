"""Replicate the canonical wedge example once LangChain is installed."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# pip install ".[langchain]" langchain
#
# from langchain.agents import initialize_agent
# from reconai import ReconConfig, TrustGuard
#
# agent = initialize_agent(...)
# guarded = TrustGuard(agent, ReconConfig(dry_run=True))
# result = guarded.run("Send an email to the user")
# print(result)

if __name__ == "__main__":
    print("Uncomment imports in examples/basic_agent.py after installing langchain + tools.")
    print('Install: pip install ".[langchain]"')
