"""Tests for Multi-Project workspaces, 3-Source Ingestion (SRS + System Design + Figma), and Deep Batch TC Generation."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import openpyxl
from PIL import Image
import pytest

from core.database import DatabaseManager
from core.figma_connector import fetch_figma_url, parse_figma_url
from core.project_manager import ProjectManager
from core.schemas import (
    APISpecItem,
    AutomationAssessmentItem,
    AutomationAssessmentOutput,
    BlindChecklistItem,
    BlindTestCondition,
    CrossDocumentFinding,
    DBTableItem,
    EvidenceCitation,
    FigmaScreenItem,
    FigmaSourceConfig,
    FigmaUIExtract,
    GenerationSettings,
    MobileTechnicalContext,
    RequirementAnalysisOutput,
    RequirementItem,
    RequirementReviewAuditOutput,
    RequirementReviewBlindOutput,
    RunStatus,
    SystemDesignExtract,
    TestCase,
    TestCaseDesignOutput,
    TestCaseReviewAuditOutput,
    TestCaseReviewBlindOutput,
    TestScenario,
    WorkflowStep,
)
from orchestrator.workflow import QAOrchestrator


def _wrap_json(model) -> str:
    return f"```json\n{model.model_dump_json(indent=2)}\n```"


def _sample_figma_json() -> dict:
    return {
        "document": {
            "children": [
                {
                    "name": "Mobile Transfer Flow",
                    "children": [
                        {
                            "id": "10:20",
                            "name": "TransferScreen",
                            "type": "FRAME",
                            "children": [
                                {"id": "10:21", "name": "PhoneInput", "type": "TEXT", "characters": "Phone (10 digits)"},
                                {
                                    "id": "10:22",
                                    "name": "ConfirmBtn",
                                    "type": "COMPONENT",
                                    "transitionNodeID": "10:30",
                                },
                                {"id": "10:23", "name": "ErrorToast_InvalidPhone", "type": "COMPONENT"},
                                {"id": "10:24", "name": "EmptyState_NoHistory", "type": "COMPONENT"},
                            ],
                        }
                    ],
                }
            ]
        }
    }


def test_figma_url_parser_and_auth_enforcement(monkeypatch: pytest.MonkeyPatch) -> None:
    fk, nid = parse_figma_url("https://www.figma.com/design/AbCdEf123456/SmartPay?node-id=10-20")
    assert fk == "AbCdEf123456"
    assert nid == "10:20"

    # Without token -> AUTH_REQUIRED, never bypasses auth
    monkeypatch.delenv("FIGMA_ACCESS_TOKEN", raising=False)
    rep_no_tok, blocks_no_tok = fetch_figma_url("https://www.figma.com/design/AbCdEf123456/SmartPay")
    assert rep_no_tok.status == "AUTH_REQUIRED"
    assert blocks_no_tok == []

    # HTTP 403 -> ACCESS_DENIED
    def fake_403(*args, **kwargs):
        return SimpleNamespace(status_code=403, json=lambda: {})

    rep_403, blocks_403 = fetch_figma_url(
        "https://www.figma.com/design/AbCdEf123456/SmartPay",
        token="tok-bad",
        http_get_fn=fake_403,
    )
    assert rep_403.status == "ACCESS_DENIED"
    assert blocks_403 == []

    # HTTP 200 -> extracts Figma screen/components/interactions/states
    def fake_200(*args, **kwargs):
        return SimpleNamespace(status_code=200, json=_sample_figma_json)

    rep_ok, blocks_ok = fetch_figma_url(
        "https://www.figma.com/design/AbCdEf123456/SmartPay",
        token="tok-good",
        http_get_fn=fake_200,
    )
    assert rep_ok.status == "ACCESSIBLE"
    assert len(blocks_ok) == 1
    assert blocks_ok[0].source_origin == "FIGMA"
    assert "TransferScreen" in blocks_ok[0].text
    assert "ErrorToast_InvalidPhone" in blocks_ok[0].text


def test_multi_project_yaml_and_3_source_ingestion(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("FIGMA_ACCESS_TOKEN", "fig-secret-test")
    pm = ProjectManager(tmp_path / "projects")

    p1 = pm.create_project(
        name="SmartPay Mobile",
        app_type="Mobile App",
        mobile_context=MobileTechnicalContext(target_platform="Both", app_tech="Flutter", has_test_ids="Có"),
        generation_settings=GenerationSettings(depth_mode="DEEP_ISTQB", batch_size=2),
    )
    p2 = pm.create_project(name="CRM Web Portal", app_type="Web App")
    assert len(pm.list_projects()) == 2
    assert (tmp_path / "projects" / p1.project_id / "project.yaml").exists()
    assert (tmp_path / "projects" / p2.project_id / "project.yaml").exists()

    # Add SRS + OpenAPI JSON + SQL + Figma URL + Figma offline PNG into p1
    pm.add_uploaded_file(
        p1.project_id,
        "srs",
        "srs.txt",
        b"REQ-1: Transfer amount between 10,000 and 20,000,000 VND.\n\nREQ-2: Phone must be 10 digits.",
    )
    openapi = {
        "openapi": "3.0.0",
        "info": {"title": "SmartPay API", "version": "1.0"},
        "paths": {
            "/api/v1/transfers": {
                "post": {
                    "summary": "Execute transfer",
                    "responses": {"200": {"description": "OK"}, "400": {"description": "ERR_INVALID_AMOUNT"}},
                }
            }
        },
    }
    pm.add_uploaded_file(p1.project_id, "system-design", "api.json", json.dumps(openapi).encode("utf-8"))
    pm.add_uploaded_file(
        p1.project_id,
        "system-design",
        "schema.sql",
        b"CREATE TABLE wallets (id VARCHAR(36) PRIMARY KEY, phone VARCHAR(11) NOT NULL);",
    )
    img_path = tmp_path / "frame.png"
    Image.new("RGB", (390, 844), color="white").save(img_path)
    pm.add_uploaded_file(p1.project_id, "figma", "transfer_screen.png", img_path.read_bytes())

    cfg = pm.load_project(p1.project_id)
    cfg.figma = FigmaSourceConfig(urls=["https://www.figma.com/design/Key999/SmartPay"], access_mode="AUTO")
    pm.save_project(cfg)

    snap = pm.inspect_and_ingest_project(
        p1.project_id,
        http_get_fn=lambda *a, **kw: SimpleNamespace(status_code=200, json=_sample_figma_json),
    )
    assert len(snap.srs_blocks) == 2
    assert len(snap.system_design_blocks) >= 3  # OpenAPI info + endpoint + SQL table
    assert len(snap.figma_blocks) == 2  # REST screen + offline PNG
    assert any(b.anchor_id.startswith("SRS-") for b in snap.srs_blocks)
    assert any(b.anchor_id.startswith("SYS-") for b in snap.system_design_blocks)
    assert any(b.anchor_id.startswith("FIG-") for b in snap.figma_blocks)


def test_e2e_multi_project_3_sources_cross_doc_and_batch_deep_tc(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("FIGMA_ACCESS_TOKEN", "fig-test")
    pm = ProjectManager(tmp_path / "projects")
    db = DatabaseManager(tmp_path / "multi.db")

    proj = pm.create_project(
        name="Wallet MultiSource",
        app_type="Mobile App",
        mobile_context=MobileTechnicalContext(target_platform="Android", app_tech="Flutter", has_test_ids="Có", has_staging_mocks="Có"),
        generation_settings=GenerationSettings(depth_mode="DEEP_ISTQB", batch_size=2),
    )
    pm.add_uploaded_file(
        proj.project_id,
        "srs",
        "srs.txt",
        b"Phone must be 10 digits.\n\nAmount min 10,000 max 20,000,000.\n\nOTP valid 120s.",
    )
    pm.add_uploaded_file(
        proj.project_id,
        "system-design",
        "db.sql",
        b"CREATE TABLE transfers (id INT PRIMARY KEY, phone VARCHAR(11) NOT NULL, amount BIGINT NOT NULL);",
    )
    pm.add_uploaded_file(
        proj.project_id,
        "figma",
        "figma_dump.json",
        json.dumps(_sample_figma_json()).encode("utf-8"),
    )

    batch_prompts_seen: list[str] = []

    def fake_completion(**kwargs):
        msg = kwargs["messages"][-1]["content"]
        if "Bước 2 - Requirement Analysis" in msg:
            assert "SOURCE 1: SRS DOCUMENT" in msg
            assert "SOURCE 2: SYSTEM DESIGN" in msg
            assert "SOURCE 3: FIGMA DESIGN" in msg
            out = RequirementAnalysisOutput(
                summary="Multi-Source Mobile Wallet",
                requirements=[
                    RequirementItem(
                        requirement_id="REQ-001",
                        title="Phone validation",
                        description="10 digits phone",
                        category="Validation",
                        evidence=[EvidenceCitation(anchor_id="SRS-P01-B001", quoted_text="Phone must be 10 digits.")],
                    ),
                    RequirementItem(
                        requirement_id="REQ-002",
                        title="Amount bounds",
                        description="10,000 to 20,000,000",
                        category="BusinessRule",
                        evidence=[EvidenceCitation(anchor_id="SRS-P01-B002", quoted_text="Amount min 10,000 max 20,000,000.")],
                    ),
                    RequirementItem(
                        requirement_id="REQ-003",
                        title="OTP timeout",
                        description="120s TTL",
                        category="Security",
                        evidence=[EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="OTP valid 120s.")],
                    ),
                ],
                system_design_summary=SystemDesignExtract(
                    database_tables=[
                        DBTableItem(
                            table_id="DB-01",
                            table_name="transfers",
                            columns=["id", "phone VARCHAR(11)", "amount BIGINT"],
                            constraints=["PRIMARY KEY(id)", "NOT NULL"],
                            evidence=[EvidenceCitation(anchor_id="SYS-DB-001", quoted_text="phone VARCHAR(11) NOT NULL")],
                        )
                    ]
                ),
                figma_ui_summary=FigmaUIExtract(
                    screens=[
                        FigmaScreenItem(
                            screen_id="SCR-01",
                            screen_name="TransferScreen",
                            ui_components=["PhoneInput", "ConfirmBtn"],
                            error_and_empty_states=["ErrorToast_InvalidPhone", "EmptyState_NoHistory"],
                            evidence=[EvidenceCitation(anchor_id="FIG-E01-N10_20", quoted_text="TransferScreen")],
                        )
                    ]
                ),
                cross_document_findings=[
                    CrossDocumentFinding(
                        finding_id="XD-001",
                        comparison_pair="SRS_VS_SYSTEM_DESIGN",
                        issue_type="INCONSISTENCY",
                        severity="MEDIUM",
                        description="SRS requires 10 digits while DB allows VARCHAR(11).",
                        question_for_user="Confirm whether DB allows leading + or 10 digits only.",
                        source_a_evidence=[EvidenceCitation(anchor_id="SRS-P01-B001", quoted_text="Phone must be 10 digits.")],
                        source_b_evidence=[EvidenceCitation(anchor_id="SYS-DB-001", quoted_text="phone VARCHAR(11)")],
                    )
                ],
            )
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(out)))])

        if "Bước 3A - Blind Review" in msg:
            out = RequirementReviewBlindOutput(
                independent_checklist=[
                    BlindChecklistItem(
                        item_id="CHK-01",
                        category="VALIDATION_RULE",
                        summary="Phone 10 digits",
                        evidence=[EvidenceCitation(anchor_id="SRS-P01-B001", quoted_text="Phone must be 10 digits.")],
                    )
                ]
            )
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(out)))])

        if "Bước 3B - Audit Review" in msg:
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(RequirementReviewAuditOutput(overall_assessment="PASS", findings=[]))))])

        if "Bước 5 (Batch 1/2)" in msg:
            batch_prompts_seen.append("B1")
            assert "REQ-001" in msg and "REQ-002" in msg
            out = TestCaseDesignOutput(
                test_scenarios=[
                    TestScenario(
                        test_scenario_id="TS-1",
                        requirement_id="REQ-001",
                        title="Phone UI + ErrorToast",
                        category="Validation",
                        istqb_technique="Equivalence Partitioning",
                        description="Verify Figma ErrorToast_InvalidPhone",
                        evidence=[EvidenceCitation(anchor_id="FIG-E01-N10_20", quoted_text="ErrorToast_InvalidPhone")],
                    ),
                    TestScenario(
                        test_scenario_id="TS-2",
                        requirement_id="REQ-002",
                        title="Amount BVA",
                        category="Boundary",
                        istqb_technique="Boundary Value Analysis",
                        description="Verify min/max bounds",
                        evidence=[EvidenceCitation(anchor_id="SRS-P01-B002", quoted_text="Amount min 10,000 max 20,000,000.")],
                    ),
                ],
                test_cases=[
                    TestCase(
                        requirement_id="REQ-001",
                        requirement_description="10 digits phone",
                        test_scenario_id="TS-1",
                        test_case_id="TC-1",
                        test_case_description="Invalid phone displays ErrorToast_InvalidPhone",
                        preconditions=["On TransferScreen"],
                        test_steps=["Enter 12345", "Tap ConfirmBtn"],
                        test_data={"phone": "12345"},
                        expected_result="ErrorToast_InvalidPhone shown",
                        priority="High",
                        test_type="Negative",
                        coverage_mapping="REQ-001 + FIG-E01-N10_20",
                        evidence_reference=EvidenceCitation(anchor_id="FIG-E01-N10_20", quoted_text="ErrorToast_InvalidPhone"),
                    ),
                    TestCase(
                        requirement_id="REQ-002",
                        requirement_description="Amount bounds",
                        test_scenario_id="TS-2",
                        test_case_id="TC-2",
                        test_case_description="Min boundary 10,000 VND",
                        preconditions=["On TransferScreen"],
                        test_steps=["Enter 10000", "Tap ConfirmBtn"],
                        test_data={"amount": 10000},
                        expected_result="Accepted",
                        priority="High",
                        test_type="Boundary",
                        coverage_mapping="REQ-002",
                        evidence_reference=EvidenceCitation(anchor_id="SRS-P01-B002", quoted_text="Amount min 10,000"),
                    ),
                ],
            )
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(out)))])

        if "Bước 5 (Batch 2/2)" in msg:
            batch_prompts_seen.append("B2")
            assert "REQ-003" in msg
            out = TestCaseDesignOutput(
                test_scenarios=[
                    TestScenario(
                        test_scenario_id="TS-1",  # Deliberately same local ID -> orchestrator must renumber cleanly!
                        requirement_id="REQ-003",
                        title="OTP 120s TTL",
                        category="Functional",
                        istqb_technique="State Transition",
                        description="Verify OTP expires at 120s",
                        evidence=[EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="OTP valid 120s.")],
                    )
                ],
                test_cases=[
                    TestCase(
                        requirement_id="REQ-003",
                        requirement_description="120s TTL",
                        test_scenario_id="TS-1",
                        test_case_id="TC-1",  # Deliberately same local ID -> renumbered to TC-003!
                        test_case_description="OTP valid within 120s",
                        preconditions=["OTP sent"],
                        test_steps=["Submit OTP at 119s"],
                        test_data={"elapsed_sec": 119},
                        expected_result="OTP accepted",
                        priority="Critical",
                        test_type="Boundary",
                        coverage_mapping="REQ-003",
                        evidence_reference=EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="OTP valid 120s."),
                    )
                ],
            )
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(out)))])

        if "Bước 6A - Blind Review" in msg:
            out = TestCaseReviewBlindOutput(
                expected_conditions=[
                    BlindTestCondition(
                        condition_id="COND-01",
                        requirement_id="REQ-001",
                        istqb_technique="EP",
                        test_type="Negative",
                        expected_behavior="ErrorToast_InvalidPhone",
                        evidence=[EvidenceCitation(anchor_id="FIG-E01-N10_20", quoted_text="ErrorToast_InvalidPhone")],
                    )
                ]
            )
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(out)))])

        if "Bước 6B - Audit Review" in msg:
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(TestCaseReviewAuditOutput(overall_verdict="APPROVED", findings=[]))))])

        if "Bước 9.5 - Mobile Automation Feasibility" in msg:
            out = AutomationAssessmentOutput(
                assessments=[
                    AutomationAssessmentItem(
                        tc_id="TC-001",
                        automation_feasibility="AUTOMATABLE",
                        recommended_test_layer="MOBILE_UI",
                        automation_priority="High",
                        feasibility_reason="UI error toast test.",
                    ),
                    AutomationAssessmentItem(
                        tc_id="TC-002",
                        automation_feasibility="AUTOMATABLE",
                        recommended_test_layer="API_LEVEL",
                        automation_priority="High",
                        feasibility_reason="Amount boundary check.",
                    ),
                    AutomationAssessmentItem(
                        tc_id="TC-003",
                        automation_feasibility="PARTIALLY_AUTOMATABLE",
                        recommended_test_layer="HYBRID_API_UI",
                        automation_priority="High",
                        feasibility_reason="Requires staging clock/OTP mock.",
                    ),
                ]
            )
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(out)))])

        raise AssertionError(f"Unexpected prompt: {msg[:180]}")

    all_api = {f"agent_0{i}": {"mode": "API_AUTO"} for i in range(1, 6)}
    orch = QAOrchestrator(
        db=db,
        config_path="config/agents_config.yaml",
        export_dir=tmp_path / "exports",
        completion_fn=fake_completion,
    )
    run_id = orch.start_run_from_project(
        project_id=proj.project_id,
        project_manager=pm,
        agent_overrides=all_api,
    )
    run = orch.run_until_pause_or_complete(run_id)
    assert run["status"] == RunStatus.WAITING_GATE_1_HITL.value

    run = orch.submit_gate1_resolution(
        run_id,
        user_clarification_inputs={
            "Q-XD-001": {"answer": "10 numeric digits only", "decision": "ANSWERED"},
        },
    )
    assert run["status"] == RunStatus.COMPLETED.value
    assert batch_prompts_seen == ["B1", "B2"]

    final_snap = db.get_latest_snapshot(run_id, "FINAL_OUTPUT")
    report = json.loads(Path(final_snap["payload"]["json_path"]).read_text(encoding="utf-8"))
    assert report["project_id"] == proj.project_id
    assert [tc["test_case_id"] for tc in report["test_cases"]] == ["TC-001", "TC-002", "TC-003"]
    assert report["coverage"]["requirement_coverage_pct"] == 100.0
    assert report["multi_source"]["srs_blocks"]
    assert report["multi_source"]["system_design_blocks"]
    assert report["multi_source"]["figma_blocks"]

    wb = openpyxl.load_workbook(final_snap["payload"]["xlsx_path"])
    assert "CROSS_DOC" in str(wb["Requirement Gaps & Questions"].cell(row=3, column=2).value)
