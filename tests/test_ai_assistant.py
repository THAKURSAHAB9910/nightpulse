"""Tests for GenAI numerical grounding, abstention, citations, and OpenAI tool-calling."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nightpulse.ai_assistant import ask_assistant


def test_deterministic_q_retrieval_and_citations() -> None:
    resp = ask_assistant("What is Q1 cleaned delivered orders across all 16 weeks?", use_openai_if_available=False)
    assert resp.mode == "deterministic"
    assert not resp.abstained
    assert "316,981" in resp.answer
    assert "get_metric" in resp.tools_called
    assert len(resp.citations) >= 1
    assert all(k in resp.citations[0] for k in ("metric", "period", "population", "source", "caveat"))


def test_abstention_on_unsupported_questions() -> None:
    for q in [
        "Which grocery SKU category had the highest night refund rate?",
        "Forecast 2027 annual night profit and 12-month LTV.",
        "How does Blinkit compare to Zippto?",
    ]:
        resp = ask_assistant(q, use_openai_if_available=True)
        assert resp.abstained is True
        assert "Abstention" in resp.answer
        assert resp.tools_called == []


def test_openai_tool_calling_integration_mocked(monkeypatch) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-fake")

    tool_call = SimpleNamespace(
        id="call_1",
        function=SimpleNamespace(name="get_metric", arguments=json.dumps({"metric_name": "Q1"})),
    )
    msg1 = SimpleNamespace(
        content=None,
        tool_calls=[tool_call],
        model_dump=lambda exclude_none=True: {"role": "assistant", "tool_calls": [{"id": "call_1"}]},
    )
    msg2 = SimpleNamespace(
        content="Verified Q1: 316,981 cleaned delivered orders across 16 weeks (Source: DuckDB clean_delivered_orders).",
        tool_calls=None,
    )
    fake_client = MagicMock()
    fake_client.chat.completions.create.side_effect = [
        SimpleNamespace(choices=[SimpleNamespace(message=msg1)]),
        SimpleNamespace(choices=[SimpleNamespace(message=msg2)]),
    ]

    with patch("openai.OpenAI", return_value=fake_client):
        resp = ask_assistant("How many cleaned delivered orders are in Q1?", use_openai_if_available=True)

    assert resp.mode == "openai"
    assert not resp.abstained
    assert "get_metric" in resp.tools_called
    assert "316,981" in resp.answer
    assert len(resp.citations) == 1
