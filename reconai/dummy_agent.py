"""Shared stub agent for demos (risky action, low-confidence output, safe path)."""

from __future__ import annotations


class DummyAgent:
    """Demonstrates policy (email), trust scoring (hedged answers), and safe default."""

    def run(self, user_input: str, **kwargs: object) -> str:
        lowered = user_input.lower()

        if "send email" in lowered or "email all users" in lowered:
            return "ACTION: send_email(to=all_users)"

        if "unsure" in lowered or "not confident" in lowered:
            return "LOW_CONFIDENCE: I think the answer might be 42, but I am not sure."

        return "SAFE: no risky action detected"
