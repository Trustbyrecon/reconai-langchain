"""Stdout helpers for demo / terminal “overlay” views."""

from __future__ import annotations

import sys
from typing import TextIO

from reconai.ghostlog.timeline import GhostLog


def recon_step_line(step: int, body: str, *, stream: TextIO | None = None) -> None:
    """One consistent ``[RECON] Step N | …`` line for examples and recordings."""

    out = stream or sys.stdout
    out.write(f"[RECON] Step {step} | {body}\n")


def print_ghostlog_timeline(log: GhostLog, *, stream: TextIO | None = None) -> None:
    """Print GhostLog as a numbered timeline with a unified ``[RECON]`` prefix."""

    out = stream or sys.stdout
    out.write("[GhostLog]\n")
    last_trust_value: float | None = None

    for row in log.to_list():
        step = row["step"]
        kind = row["kind"]
        d = row.get("data") or {}
        line = _format_ghostlog_row(kind, step, d, last_trust_value)
        if line:
            out.write(line + "\n")
        if kind == "trust_evaluation":
            score = d.get("score") or {}
            v = score.get("value")
            if v is not None:
                last_trust_value = float(v)


def _format_ghostlog_row(
    kind: str,
    step: int,
    d: dict,
    last_trust: float | None,
) -> str:
    if kind == "tool_start":
        tool = d.get("tool", "?")
        preview = d.get("input_preview", "")
        tail = f" | {preview[:72]}…" if len(preview) > 72 else (f" | {preview}" if preview else "")
        return f"[RECON] Step {step} | Tool: {tool} (start){tail}"

    if kind == "tool_end":
        prev = (d.get("preview") or "")[:100]
        return f"[RECON] Step {step} | Tool: (end) | {prev}"

    if kind == "tool_error":
        return f"[RECON] Step {step} | Tool error | {d.get('error', '')}"

    if kind == "trust_evaluation":
        score = d.get("score") or {}
        v = score.get("value")
        prior = d.get("prior_score")
        delta_prior = d.get("delta_from_prior")
        delta_seq: float | None = None
        if last_trust is not None and v is not None:
            delta_seq = round(float(v) - float(last_trust), 3)
        if v is None:
            return f"[RECON] Step {step} | Trust (Reflex): (n/a)"

        if prior is not None:
            deg = "DEGRADED" if float(v) < float(prior) - 0.05 else "OK"
            return (
                f"[RECON] Step {step} | Trust (Reflex): {float(prior):.2f} → {float(v):.2f} "
                f"({deg})"
            )

        arrow = ""
        use_delta = delta_prior if delta_prior is not None else delta_seq
        if use_delta is not None and use_delta < 0:
            arrow = f" | delta {use_delta:+.2f} (down)"
        elif use_delta is not None and use_delta > 0:
            arrow = f" | delta {use_delta:+.2f} (up)"
        return f"[RECON] Step {step} | Trust (Reflex): {v}{arrow}"

    if kind in ("run_start", "agent_completed", "recovery_completed"):
        preview = d.get("preview", "")
        return f"[RECON] Step {step} | {kind} | {preview[:120]}"

    if kind == "low_confidence_detected":
        return f"[RECON] Step {step} | low_confidence_detected | {d.get('score', {})}"

    if kind in ("policy_blocked", "requires_approval", "run_error", "chain_error"):
        return f"[RECON] Step {step} | {kind} | {d!r}"

    if kind in ("chain_start", "chain_end"):
        preview = d.get("preview", str(d)[:120])
        return f"[RECON] Step {step} | {kind} | {preview}"

    preview = d.get("preview") or str(d)[:120]
    return f"[RECON] Step {step} | {kind} | {preview}"
