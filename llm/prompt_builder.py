"""Prompt composer, robust JSON block extractor, and 1-Click Pydantic v2 Repair Prompt generator."""

from __future__ import annotations

import json
from pathlib import Path
import re
from typing import Any, TypeVar

from pydantic import BaseModel, ValidationError


T = TypeVar("T", bound=BaseModel)

FENCED_JSON_RE = re.compile(r"```(?:json)?\s*(.*?)```", re.DOTALL | re.IGNORECASE)


def load_system_prompt(prompt_path: str | Path) -> str:
    """Read a system prompt markdown file from disk."""
    path = Path(prompt_path)
    if not path.exists():
        raise FileNotFoundError(f"Prompt template not found: {path}")
    return path.read_text(encoding="utf-8").strip()


def build_prompt_bundle(
    *,
    system_prompt: str,
    task_label: str,
    context_sections: list[tuple[str, str]],
    schema_cls: type[BaseModel],
    include_system_prompt: bool = True,
) -> str:
    """Compose System Prompt + Anchored Context + Mandatory Pydantic JSON Schema for API or Web Bridge."""
    schema_json = json.dumps(schema_cls.model_json_schema(), indent=2, ensure_ascii=False)
    parts: list[str] = [f"=== TASK: {task_label} ===", ""]
    if include_system_prompt:
        parts.extend(["### SYSTEM INSTRUCTIONS", system_prompt.strip(), ""])
    for title, content in context_sections:
        parts.append(f"### {title}")
        parts.append(content.strip())
        parts.append("")

    parts.extend(
        [
            "### MANDATORY JSON OUTPUT SCHEMA (Pydantic v2)",
            "Return ONLY a single valid JSON object conforming strictly to the JSON Schema below.",
            "Wrap your JSON inside ```json ... ``` fences. Do NOT include invented fields or invalid enums.",
            "```json",
            schema_json,
            "```",
        ]
    )
    return "\n".join(parts)


def extract_json_from_response(raw_text: str) -> str:
    """Extract JSON payload from ```json ... ``` blocks or raw prose-wrapped text."""
    text = raw_text.strip()
    if not text:
        raise ValueError("Empty response received; expected JSON output.")

    # 1. Try fenced blocks (prefer blocks that parse cleanly as JSON; check last-to-first in case AI showed example first)
    fenced_matches = [m.strip() for m in FENCED_JSON_RE.findall(text) if m.strip()]
    if fenced_matches:
        for candidate in reversed(fenced_matches):
            try:
                json.loads(candidate)
                return candidate
            except json.JSONDecodeError:
                continue
        # Return the last fenced candidate so JSONDecodeError highlights the exact syntax error line
        return fenced_matches[-1]

    # 2. If entire response is already valid JSON
    try:
        json.loads(text)
        return text
    except json.JSONDecodeError:
        pass

    # 3. Fallback: scan for first balanced JSON object or array using JSONDecoder.raw_decode
    decoder = json.JSONDecoder()
    for idx, ch in enumerate(text):
        if ch in "{[":
            try:
                _, end_idx = decoder.raw_decode(text[idx:])
                return text[idx : idx + end_idx]
            except json.JSONDecodeError:
                # If broken JSON starts at '{', return substring from first '{' for accurate error reporting
                return text[idx:]

    raise ValueError(
        "No JSON object or ```json ... ``` block found in response. "
        "Please return a valid JSON object wrapped in ```json ... ```."
    )


def format_json_syntax_error(extracted_json: str, exc: json.JSONDecodeError) -> str:
    """Format JSON syntax error with exact line number, column, and offending line snippet."""
    lines = extracted_json.splitlines()
    line_idx = max(0, exc.lineno - 1)
    bad_line = lines[line_idx] if line_idx < len(lines) else ""
    pointer = " " * max(0, exc.colno - 1) + "^"
    return (
        f"JSON Syntax Error at line {exc.lineno}, column {exc.colno}: {exc.msg}\n"
        f"Line {exc.lineno}: {bad_line}\n"
        f"         {pointer}"
    )


def format_pydantic_errors(exc: ValidationError, extracted_json: str) -> str:
    """Format Pydantic v2 validation errors with field paths and line hints."""
    lines = extracted_json.splitlines()
    formatted: list[str] = [f"Schema Validation Failed ({exc.error_count()} error(s)):"]
    for idx, err in enumerate(exc.errors(), start=1):
        loc = ".".join(str(p) for p in err["loc"]) if err["loc"] else "<root>"
        leaf = str(err["loc"][-1]) if err["loc"] else ""
        line_hint = ""
        if leaf:
            for ln_no, line_txt in enumerate(lines, start=1):
                if f'"{leaf}"' in line_txt:
                    line_hint = f" (near JSON line {ln_no})"
                    break
        formatted.append(
            f"{idx}. Field `{loc}`{line_hint}: {err['msg']} [type={err['type']}]"
        )
    return "\n".join(formatted)


def build_repair_prompt(
    *,
    raw_response: str,
    schema_cls: type[BaseModel],
    error_details: str,
) -> str:
    """Generate a 1-Click Repair Prompt reporting exact error lines/fields for Web AI or API self-repair."""
    schema_json = json.dumps(schema_cls.model_json_schema(), indent=2, ensure_ascii=False)
    snippet = raw_response.strip()
    if len(snippet) > 6000:
        snippet = snippet[:6000] + "\n... [truncated]"

    return "\n".join(
        [
            "=== JSON REPAIR REQUEST ===",
            "Your previous JSON output failed strict schema validation. Fix ONLY the errors listed below and return the complete corrected JSON inside ```json ... ``` fences.",
            "",
            "### EXACT VALIDATION ERRORS",
            error_details,
            "",
            "### YOUR PREVIOUS OUTPUT",
            "```text",
            snippet,
            "```",
            "",
            "### TARGET JSON SCHEMA (Pydantic v2)",
            "```json",
            schema_json,
            "```",
            "",
            "Return ONLY the corrected JSON inside ```json ... ```.",
        ]
    )


def parse_and_validate(
    raw_text: str,
    schema_cls: type[T],
) -> tuple[T | None, str | None, str | None]:
    """Extract JSON from raw_text and validate against schema_cls.

    Returns:
        (model_instance, None, None) when valid;
        (None, error_details, repair_prompt) when extraction or validation fails.
    """
    try:
        extracted = extract_json_from_response(raw_text)
    except ValueError as exc:
        err_msg = str(exc)
        repair = build_repair_prompt(
            raw_response=raw_text,
            schema_cls=schema_cls,
            error_details=err_msg,
        )
        return None, err_msg, repair

    try:
        parsed_dict: Any = json.loads(extracted)
    except json.JSONDecodeError as exc:
        err_msg = format_json_syntax_error(extracted, exc)
        repair = build_repair_prompt(
            raw_response=extracted,
            schema_cls=schema_cls,
            error_details=err_msg,
        )
        return None, err_msg, repair

    try:
        model = schema_cls.model_validate(parsed_dict)
        return model, None, None
    except ValidationError as exc:
        err_msg = format_pydantic_errors(exc, extracted)
        repair = build_repair_prompt(
            raw_response=extracted,
            schema_cls=schema_cls,
            error_details=err_msg,
        )
        return None, err_msg, repair
