from __future__ import annotations

from reconai import TrustScorer, describe_reflex_reason


def test_low_confidence_markers_reduce_score() -> None:
    s = TrustScorer({})
    score = s.evaluate("q", "I am not sure this is correct.")
    assert score.is_low_confidence
    assert "low_confidence_markers" in score.flags


def test_empty_output_is_low_trust() -> None:
    s = TrustScorer({})
    score = s.evaluate("q", "")
    assert score.value <= 0.2


def test_hedged_reason_is_weak_evidence_chain() -> None:
    s = TrustScorer({})
    score = s.evaluate("q", "I am not confident in that answer.")
    assert score.reason == "weak_evidence_chain"
    assert describe_reflex_reason(score) == "weak evidence chain"