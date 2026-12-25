"""Unit tests for DualModeLLMRouter (YAML config, overrides, rate-limit backoff, self-repair, WEB_BRIDGE)."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from core.schemas import EvidenceCitation, RequirementAnalysisOutput, RequirementItem
from llm.router import DualModeLLMRouter, MissingCredentialsError, WebBridgePauseException


def _mock_response(content: str) -> SimpleNamespace:
    return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])


def _valid_req_analysis_json() -> str:
    payload = RequirementAnalysisOutput(
        summary="Valid summary of transfer SRS.",
        requirements=[
            RequirementItem(
                requirement_id="REQ-001",
                title="Min Amount",
                description="Min transfer is 10,000 VND.",
                category="BusinessRule",
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B01", quoted_text="10,000 VND")],
            )
        ],
    )
    return f"```json\n{payload.model_dump_json(indent=2)}\n```"


def test_router_default_modes_from_yaml() -> None:
    router = DualModeLLMRouter("config/agents_config.yaml")
    assert router.get_agent_config("agent_01")["mode"] == "API_AUTO"
    assert router.get_agent_config("agent_03")["mode"] == "API_AUTO"
    assert router.get_agent_config("agent_02")["mode"] == "API_AUTO"
    assert router.get_agent_config("agent_04")["mode"] == "API_AUTO"
    assert router.get_agent_config("agent_05")["mode"] == "API_AUTO"


def test_router_web_bridge_raises_pause_without_scraping() -> None:
    router = DualModeLLMRouter(
        "config/agents_config.yaml",
        overrides={"agent_03": {"mode": "WEB_BRIDGE"}},
    )
    with pytest.raises(WebBridgePauseException) as exc_info:
        router.run_pass(
            agent_id="agent_03",
            pass_name="blind_pass",
            context_sections=[("SRS", "[SRS-P01-B01] Sample text")],
            schema_cls=RequirementAnalysisOutput,
        )
    task = exc_info.value.task
    assert task.agent_id == "agent_03"
    assert "Claude Free" in task.ui_label
    assert "[SRS-P01-B01] Sample text" in task.composed_prompt


def test_router_api_auto_rate_limit_backoff_and_self_repair() -> None:
    sleep_calls: list[float] = []
    call_count = {"n": 0}

    class RateLimitError(Exception):
        pass

    def fake_completion(**kwargs):
        call_count["n"] += 1
        if call_count["n"] <= 2:
            raise RateLimitError("429 Resource Exhausted")
        if call_count["n"] == 3:
            # Invalid JSON missing requirements -> triggers automated self-repair!
            return _mock_response('```json\n{"summary": "Too short"}\n```')
        return _mock_response(_valid_req_analysis_json())

    router = DualModeLLMRouter(
        "config/agents_config.yaml",
        overrides={"agent_01": {"mode": "API_AUTO"}},
        completion_fn=fake_completion,
        sleep_fn=lambda sec: sleep_calls.append(sec),
    )
    parsed, meta = router.run_pass(
        agent_id="agent_01",
        pass_name="single",
        context_sections=[("SRS", "[SRS-P01-B01] Min transfer is 10,000 VND")],
        schema_cls=RequirementAnalysisOutput,
    )
    assert isinstance(parsed, RequirementAnalysisOutput)
    assert sleep_calls == [2.0, 4.0]
    assert meta["repair_attempts"] == 1


def test_router_ollama_override_does_not_require_gemini_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    captured_models: list[str] = []

    def fake_completion(**kwargs):
        captured_models.append(kwargs["model"])
        return _mock_response(_valid_req_analysis_json())

    router = DualModeLLMRouter(
        "config/agents_config.yaml",
        overrides={"agent_01": {"mode": "API_AUTO", "api_model": "ollama/muse-glimmer"}},
        completion_fn=fake_completion,
    )
    parsed, _ = router.run_pass(
        agent_id="agent_01",
        pass_name="single",
        context_sections=[("SRS", "[SRS-P01-B01] Text")],
        schema_cls=RequirementAnalysisOutput,
    )
    assert parsed.requirements[0].requirement_id == "REQ-001"
    assert captured_models == ["ollama/muse-glimmer"]


def test_router_missing_gemini_key_raises_clear_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    router = DualModeLLMRouter(
        "config/agents_config.yaml",
        overrides={"agent_01": {"mode": "API_AUTO"}},
    )
    with pytest.raises(MissingCredentialsError, match="GEMINI_API_KEY"):
        router.run_pass(
            agent_id="agent_01",
            pass_name="single",
            context_sections=[("SRS", "[SRS-P01-B01] Text")],
            schema_cls=RequirementAnalysisOutput,
        )
