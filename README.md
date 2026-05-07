# reconai-langchain

[![PyPI](https://img.shields.io/badge/pypi-not%20published%20yet-lightgrey)](https://pypi.org/project/reconai-langchain/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

**Installable adapter for LangChain** — add visibility into agent runs: local evaluation-style signals, an optional in-process execution timeline, retry/reprompt patterns, and HTTP hooks for a **deployed Recon.AI** backend when you set `dry_run=False` and credentials.

With **`dry_run=True`** (the default), nothing leaves your machine unless you opt in—suitable for local dev and CI.

## Install

**Until the first PyPI release**, install from this repository:

```bash
pip install "reconai-langchain[langchain] @ git+https://github.com/Trustbyrecon/reconai-langchain.git"
```

After publish to [PyPI](https://pypi.org/project/reconai-langchain/):

```bash
pip install "reconai-langchain[langchain]"
```

**Python 3.10+**

## Five-minute demos

Examples `01`→`04`, a suggested talk track, and optional real-LLM example live in **[reconai-langchain-quickstart](https://github.com/Trustbyrecon/reconai-langchain-quickstart)**.

## Wrap your agent

```python
from reconai import ReconConfig, ReconMonitor

agent = ...  # LangChain-compatible: implement .run() or .invoke()

guarded = ReconMonitor.wrap(agent, ReconConfig(dry_run=True, team_id="your_team"))
result = guarded.invoke({"input": "Your task"})
```

`ReconMonitor.wrap` returns **`TrustGuard`**. Use `.run(...)`, `.invoke(...)`, or call the guard directly.

> **Demo vs production:** `dry_run` uses **local, illustrative** signals so you can build and teach without a backend. **Production evaluation depth and policy** come from **your Recon deployment** when wired—do not assume demo scores match production.

This package focuses on **developer visibility** and **local evaluation signals**. Production deployments may incorporate additional context, policies, and runtime signals.

## LangChain callbacks

```python
from reconai import GhostLog, ReconCallbackHandler, ReconConfig

# callbacks = [ReconCallbackHandler(ReconConfig(dry_run=True), ghostlog=log)]
```

Requires the adapter with the **`[langchain]`** extra (install as above).

## Configuration (summary)

| Field | Purpose |
|--------|---------|
| `api_key` | Bearer token for Recon HTTP APIs |
| `base_url` | API origin for your deployment |
| `team_id` / `source` / `source_env` | Run scoping metadata |
| `dry_run` | Skip HTTP; local ids and demo signals |
| `enable_ghostlog` | In-process **GhostLog** timeline on the guard |
| `demo_narration` | Optional narrated stderr for recordings |

See source and tests for additional demo-oriented fields.

## What’s included

- **`TrustGuard` / `ReconMonitor`** — wrap agents, local demo scoring, policy hooks, recovery loop
- **`GhostLog`**, **`print_ghostlog_timeline`** — timeline for demos and debugging
- **`ReconCallbackHandler`** — LangChain chain/tool visibility
- **`ReconClient`** — HTTP surface for Recon endpoints when not in `dry_run`

## Examples (this repo)

```bash
git clone https://github.com/Trustbyrecon/reconai-langchain.git
cd reconai-langchain
pip install ".[langchain]"
python examples/minimal_guard.py
```

More under `examples/`.

## License

MIT — see [LICENSE](LICENSE).

## Links

- **Demos:** [Trustbyrecon/reconai-langchain-quickstart](https://github.com/Trustbyrecon/reconai-langchain-quickstart)
- **PyPI (when live):** [reconai-langchain](https://pypi.org/project/reconai-langchain/)
