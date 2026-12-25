"""Unit tests for prompt composition, JSON extraction, 15-field TestCase schema, and Repair Prompts."""

from __future__ import annotations

import json

from core.schemas import TEST_CASE_FIELDS, TestCase, TestCaseDesignOutput
from llm.prompt_builder import build_prompt_bundle, extract_json_from_response, parse_and_validate


def test_extract_json_ignores_surrounding_prose() -> None:
    raw = """Sure! Here is the structured JSON output you requested:

```json
{
  "version": "v1.0_draft",
  "test_scenarios": [
    {
      "test_scenario_id": "TS-001",
      "requirement_id": "REQ-001",
      "title": "Valid transfer amount",
      "category": "Boundary",
      "istqb_technique": "Boundary Value Analysis",
      "description": "Verify min boundary 10,000 VND",
      "evidence": [{"anchor_id": "[SRS-P01-B01]", "quoted_text": "Minimum transfer amount"}]
    }
  ],
  "test_cases": [
    {
      "requirement_id": "REQ-001",
      "requirement_description": "Min amount is 10,000 VND",
      "test_scenario_id": "TS-001",
      "test_case_id": "TC-001",
      "test_case_description": "Transfer exactly 10,000 VND",
      "preconditions": "User logged in\\nWallet KYC verified",
      "test_steps": "Open Transfer\\nEnter 10000\\nConfirm",
      "test_data": {"amount": 10000},
      "expected_result": "Transfer succeeds",
      "priority": "P1",
      "test_type": "Boundary",
      "coverage_mapping": "REQ-001 -> BR-01 (BVA min)",
      "review_status": "DRAFT",
      "reviewer_comments": "",
      "evidence_reference": {"anchor_id": "SRS-P01-B01", "quoted_text": "Minimum transfer amount"}
    }
  ]
}
```

Let me know if you want additional test cases!"""

    parsed, err, repair = parse_and_validate(raw, TestCaseDesignOutput)
    assert err is None
    assert repair is None
    assert parsed is not None
    tc = parsed.test_cases[0]
    assert tc.priority == "High"  # Normalized from P1
    assert len(tc.preconditions) == 2
    assert len(tc.test_steps) == 3
    assert tc.evidence_reference.anchor_id == "SRS-P01-B01"
    export_row = tc.to_export_row()
    assert tuple(export_row.keys()) == TEST_CASE_FIELDS


def test_validation_failure_generates_targeted_repair_prompt() -> None:
    bad_raw = """```json
{
  "version": "v1.0_draft",
  "test_scenarios": [
    {
      "test_scenario_id": "TS-001",
      "requirement_id": "REQ-001",
      "title": "Valid transfer",
      "category": "Boundary",
      "istqb_technique": "Boundary Value Analysis",
      "description": "Check min",
      "evidence": [{"anchor_id": "SRS-P01-B01", "quoted_text": "min 10000"}]
    }
  ],
  "test_cases": [
    {
      "requirement_id": "REQ-001",
      "requirement_description": "Min 10,000",
      "test_scenario_id": "TS-001",
      "test_case_id": "TC-001",
      "test_case_description": "Check min",
      "test_steps": ["Enter 10000"],
      "priority": "High",
      "test_type": "Boundary",
      "coverage_mapping": "REQ-001"
    }
  ]
}
```"""
    parsed, err, repair = parse_and_validate(bad_raw, TestCaseDesignOutput)
    assert parsed is None
    assert err is not None
    assert "expected_result" in err
    assert "evidence_reference" in err
    assert repair is not None
    assert "=== JSON REPAIR REQUEST ===" in repair
    assert "expected_result" in repair


def test_syntax_error_reports_exact_line_and_column() -> None:
    broken = '```json\n{\n  "version": "v1.0_draft",\n  "test_scenarios": [\n```'
    parsed, err, repair = parse_and_validate(broken, TestCaseDesignOutput)
    assert parsed is None
    assert err is not None
    assert "JSON Syntax Error at line" in err
    assert repair is not None


def test_build_prompt_bundle_contains_schema_and_sections() -> None:
    bundle = build_prompt_bundle(
        system_prompt="System prompt text",
        task_label="Bước 2 - Requirement Analysis",
        context_sections=[("ANCHORED SRS", "[SRS-P01-B01] Hello")],
        schema_cls=TestCase,
        include_system_prompt=True,
    )
    assert "System prompt text" in bundle
    assert "[SRS-P01-B01] Hello" in bundle
    assert "evidence_reference" in bundle
    assert json.loads(json.dumps(TestCase.model_json_schema()))
