"""Dual-Mode LLM Router (API_AUTO via LiteLLM + WEB_BRIDGE human-relayed pause)."""

from __future__ import annotations

from copy import deepcopy
import os
from pathlib import Path
import time
from typing import Any, Callable, TypeVar

from dotenv import load_dotenv
import litellm
from pydantic import BaseModel
import yaml

from core.schemas import WebBridgeTask
from llm.prompt_builder import build_prompt_bundle, load_system_prompt, parse_and_validate


T = TypeVar("T", bound=BaseModel)


class WebBridgePauseException(Exception):
    """Raised when an Agent configured in WEB_BRIDGE mode requires human paste."""

    def __init__(self, task: WebBridgeTask) -> None:
        super().__init__(f"WEB_BRIDGE pause required for {task.agent_id}/{task.pass_name}")
        self.task = task


class MissingCredentialsError(RuntimeError):
    """Raised when API_AUTO requires an API key that is not configured."""


class LLMExecutionError(RuntimeError):
    """Raised when API_AUTO exhausts retries or self-repair attempts."""


def load_agents_config(config_path: str | Path = "config/agents_config.yaml") -> dict[str, Any]:
    """Load YAML configuration for Dual-Mode LLM Router and workflow thresholds."""
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Agents config file not found: {path}")
    with path.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def _is_rate_limit_or_transient(exc: Exception) -> bool:
    """Detect rate-limit (429) or transient transport/server exceptions worth retrying."""
    transient_names = {
        "RateLimitError",
        "ServiceUnavailableError",
        "APIConnectionError",
        "Timeout",
        "InternalServerError",
        "BadGatewayError",
    }
    if type(exc).__name__ in transient_names:
        return True
    msg = str(exc).lower()
    return any(tok in msg for tok in ("429", "rate limit", "quota", "resource_exhausted", "temporarily unavailable", "timeout"))


class DualModeLLMRouter:
    """Routes each Agent pass to either API_AUTO (LiteLLM) or WEB_BRIDGE (human-relayed UI)."""

    def __init__(
        self,
        config_path: str | Path = "config/agents_config.yaml",
        overrides: dict[str, dict[str, Any]] | None = None,
        completion_fn: Callable[..., Any] | None = None,
        sleep_fn: Callable[[float], None] = time.sleep,
        base_dir: str | Path | None = None,
    ) -> None:
        load_dotenv(override=False)
        self.config_path = Path(config_path)
        self.base_dir = Path(base_dir) if base_dir else self.config_path.resolve().parent.parent
        self.raw_config = load_agents_config(self.config_path)
        self.overrides = deepcopy(overrides) if overrides else {}
        self.completion_fn = completion_fn or litellm.completion
        self.sleep_fn = sleep_fn

    @property
    def workflow_settings(self) -> dict[str, Any]:
        return dict(self.raw_config.get("workflow", {}))

    @property
    def llm_defaults(self) -> dict[str, Any]:
        return dict(self.raw_config.get("llm_defaults", {}))

    def get_agent_config(self, agent_id: str) -> dict[str, Any]:
        """Return effective agent configuration merged with runtime overrides."""
        base = deepcopy(self.raw_config.get("agents", {}).get(agent_id, {}))
        if not base:
            raise KeyError(f"Unknown agent_id '{agent_id}' in {self.config_path}")
        if agent_id in self.overrides:
            for k, v in self.overrides[agent_id].items():
                if v is not None:
                    base[k] = v
        return base

    def get_effective_agent_overrides(self) -> dict[str, dict[str, Any]]:
        """Snapshot current mode/model/web_target per agent for persistence in SQLite."""
        out: dict[str, dict[str, Any]] = {}
        for agent_id in self.raw_config.get("agents", {}):
            cfg = self.get_agent_config(agent_id)
            out[agent_id] = {
                "mode": cfg.get("mode", "API_AUTO"),
                "api_model": cfg.get("api_model", "gemini/gemini-2.5-flash"),
                "web_target": cfg.get("web_target", "Gemini Web Pro"),
            }
        return out

    def _resolve_prompt_path(self, rel_or_abs: str) -> Path:
        p = Path(rel_or_abs)
        if p.is_absolute():
            return p
        candidate = self.base_dir / p
        if candidate.exists():
            return candidate
        return p

    def _call_with_backoff(self, model: str, messages: list[dict[str, str]]) -> str:
        """Invoke LiteLLM with exponential backoff for Free Tier rate limits."""
        defaults = self.llm_defaults
        max_retries = int(defaults.get("max_retries", 4))
        backoff = float(defaults.get("initial_backoff_sec", 2.0))
        multiplier = float(defaults.get("backoff_multiplier", 2.0))
        temperature = float(defaults.get("temperature", 0.1))
        timeout_sec = int(defaults.get("timeout_sec", 90))

        # Check credentials only when using hosted Gemini API without custom test mock
        if self.completion_fn is litellm.completion and model.startswith("gemini/"):
            if not os.getenv("GEMINI_API_KEY", "").strip():
                raise MissingCredentialsError(
                    "GEMINI_API_KEY chưa được cấu hình trong file `.env`. "
                    "Hãy thêm key Free Tier từ Google AI Studio, chuyển sang `ollama/...`, "
                    "hoặc đổi Agent sang chế độ `WEB_BRIDGE` trên sidebar."
                )

        last_exc: Exception | None = None
        for attempt in range(max_retries + 1):
            try:
                kwargs: dict[str, Any] = {
                    "model": model,
                    "messages": messages,
                    "temperature": temperature,
                    "timeout": timeout_sec,
                }
                if model.startswith("ollama/"):
                    ollama_base = os.getenv("OLLAMA_API_BASE", "").strip()
                    if ollama_base:
                        kwargs["api_base"] = ollama_base
                else:
                    kwargs["response_format"] = {"type": "json_object"}

                resp = self.completion_fn(**kwargs)
                content = resp.choices[0].message.content
                if not content:
                    raise ValueError("LLM returned empty message content.")
                return str(content)
            except Exception as exc:
                last_exc = exc
                # Retry without response_format if provider complains about json_object parameter
                if "response_format" in str(exc).lower() and attempt == 0:
                    try:
                        resp = self.completion_fn(
                            model=model,
                            messages=messages,
                            temperature=temperature,
                            timeout=timeout_sec,
                        )
                        return str(resp.choices[0].message.content or "")
                    except Exception as inner_exc:
                        last_exc = inner_exc

                if attempt < max_retries and _is_rate_limit_or_transient(last_exc):
                    self.sleep_fn(backoff)
                    backoff *= multiplier
                    continue
                raise LLMExecutionError(
                    f"API_AUTO call failed for model '{model}': {last_exc}"
                ) from last_exc

        raise LLMExecutionError(f"API_AUTO call exhausted retries: {last_exc}")

    def run_pass(
        self,
        *,
        agent_id: str,
        pass_name: str,
        context_sections: list[tuple[str, str]],
        schema_cls: type[T],
        ui_label_override: str | None = None,
    ) -> tuple[T, dict[str, Any]]:
        """Execute an agent pass in API_AUTO or pause cleanly in WEB_BRIDGE mode."""
        cfg = self.get_agent_config(agent_id)
        pass_cfg = cfg.get("passes", {}).get(pass_name)
        if not pass_cfg:
            raise KeyError(f"Pass '{pass_name}' not configured for '{agent_id}'.")

        mode = str(cfg.get("mode", "API_AUTO")).upper()
        base_label = ui_label_override or pass_cfg.get("ui_label", f"{agent_id} - {pass_name}")
        target_platform = str(cfg.get("web_target", "Web AI"))
        system_prompt = load_system_prompt(self._resolve_prompt_path(pass_cfg["prompt_file"]))

        if mode == "WEB_BRIDGE":
            composed_prompt = build_prompt_bundle(
                system_prompt=system_prompt,
                task_label=base_label,
                context_sections=context_sections,
                schema_cls=schema_cls,
                include_system_prompt=True,
            )
            full_ui_label = f"{base_label}: Dán sang {target_platform}"
            raise WebBridgePauseException(
                WebBridgeTask(
                    agent_id=agent_id,
                    pass_name=pass_name,
                    ui_label=full_ui_label,
                    target_platform=target_platform,
                    schema_name=schema_cls.__name__,
                    composed_prompt=composed_prompt,
                )
            )

        if mode != "API_AUTO":
            raise ValueError(f"Unsupported agent mode '{mode}' for {agent_id}.")

        user_prompt = build_prompt_bundle(
            system_prompt=system_prompt,
            task_label=base_label,
            context_sections=context_sections,
            schema_cls=schema_cls,
            include_system_prompt=False,
        )
        model = str(cfg.get("api_model", "gemini/gemini-2.5-flash")).strip()
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        raw_response = self._call_with_backoff(model, messages)
        parsed, error_details, repair_prompt = parse_and_validate(raw_response, schema_cls)

        max_repairs = int(self.workflow_settings.get("max_api_repair_attempts", 2))
        attempts = 0
        while parsed is None and attempts < max_repairs:
            attempts += 1
            repair_messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": repair_prompt or ""},
            ]
            raw_response = self._call_with_backoff(model, repair_messages)
            parsed, error_details, repair_prompt = parse_and_validate(raw_response, schema_cls)

        if parsed is None:
            raise LLMExecutionError(
                f"Model '{model}' failed Pydantic validation after {attempts} repair attempt(s):\n{error_details}"
            )

        meta = {
            "mode": "API_AUTO",
            "model": model,
            "repair_attempts": attempts,
            "composed_prompt": user_prompt,
            "raw_response": raw_response,
        }
        return parsed, meta
