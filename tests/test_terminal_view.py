from __future__ import annotations

from io import StringIO

from reconai import GhostLog, print_ghostlog_timeline


def test_print_ghostlog_timeline_formats_steps() -> None:
    log = GhostLog()
    log.append("tool_start", tool="search", input_preview="q")
    log.append("trust_evaluation", score={"value": 0.78, "flags": [], "reason": None})
    buf = StringIO()
    print_ghostlog_timeline(log, stream=buf)
    text = buf.getvalue()
    assert "[GhostLog]" in text
    assert "[RECON] Step 1 |" in text
    assert "Tool: search (start)" in text
    assert "Trust (Reflex): 0.78" in text
