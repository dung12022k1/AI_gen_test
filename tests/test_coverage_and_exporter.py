"""Unit tests for ORCH-04 pure-Python Coverage Calculator and 4-Sheet Excel Exporter."""

from __future__ import annotations

import json
from pathlib import Path

import openpyxl

from core.automation_rules import calculate_automation_summary
from core.coverage import calculate_coverage
from core.exporter import SHEET_NAMES, export_final_excel, export_final_json
from core.schemas import (
    AnchoredBlock,
    ApprovedReqBaseline,
    AutomationAssessmentItem,
    ChangeHistoryEntry,
    DocumentSnapshot,
    EvidenceCitation,
    FinalReportBundle,
    MobileTechnicalContext,
    RequirementItem,
    ResolvedGapItem,
    TEST_CASE_AUTOMATION_EXTRA_FIELDS,
    TEST_CASE_FIELDS,
    TestCase,
    TestScenario,
)


def test_coverage_and_4_sheet_excel_export(tmp_path: Path) -> None:
    doc = DocumentSnapshot(
        doc_id="doc-1",
        filename="srs.txt",
        file_hash="deadbeef123456",
        blocks=[
            AnchoredBlock(
                anchor_id="SRS-P01-B01",
                source_type="txt",
                location_label="Block 1",
                text="Minimum transfer is 10,000 VND.",
                char_count=31,
            )
        ],
    )
    baseline = ApprovedReqBaseline(
        summary="Transfer SRS",
        requirements=[
            RequirementItem(
                requirement_id="REQ-001",
                title="Min amount",
                description="Minimum 10,000 VND",
                category="BusinessRule",
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B01", quoted_text="10,000 VND")],
            ),
            RequirementItem(
                requirement_id="REQ-002",
                title="Uncovered rule",
                description="Not covered yet",
                category="Functional",
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B01", quoted_text="Minimum transfer")],
            ),
        ],
        resolved_gaps=[
            ResolvedGapItem(
                gap_id="GAP-01",
                origin="AGENT_01",
                severity="MEDIUM",
                issue_type="AMBIGUOUS",
                description="VIP fee unspecified",
                question_for_ba_po="What is VIP fee?",
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B01", quoted_text="Minimum transfer")],
                resolution_status="ANSWERED",
                user_resolution="0 VND fee",
            )
        ],
    )
    scenarios = [
        TestScenario(
            test_scenario_id="TS-001",
            requirement_id="REQ-001",
            title="Boundary minimum",
            category="Boundary",
            istqb_technique="Boundary Value Analysis",
            description="Test min boundary",
            evidence=[EvidenceCitation(anchor_id="SRS-P01-B01", quoted_text="10,000 VND")],
        )
    ]
    cases = [
        TestCase(
            requirement_id="REQ-001",
            requirement_description="Minimum 10,000 VND",
            test_scenario_id="TS-001",
            test_case_id="TC-001",
            test_case_description="Transfer 10,000 VND succeeds",
            preconditions=["KYC verified"],
            test_steps=["Enter 10000", "Submit"],
            test_data={"amount": 10000},
            expected_result="Transaction SUCCESS",
            priority="High",
            test_type="Boundary",
            coverage_mapping="REQ-001 -> BVA min",
            review_status="APPROVED",
            reviewer_comments="LGTM",
            evidence_reference=EvidenceCitation(anchor_id="SRS-P01-B01", quoted_text="10,000 VND"),
        )
    ]

    cov = calculate_coverage(baseline, scenarios, cases)
    assert cov.total_requirements == 2
    assert cov.covered_requirements == 1
    assert cov.uncovered_requirement_ids == ["REQ-002"]
    assert cov.requirement_coverage_pct == 50.0
    assert cov.by_test_type == {"Boundary": 1}
    assert cov.by_review_status == {"APPROVED": 1}

    auto_items = [
        AutomationAssessmentItem(
            tc_id="TC-001",
            automation_feasibility="AUTOMATABLE",
            recommended_test_layer="API_LEVEL",
            automation_priority="High",
            feasibility_reason="Validates amount boundary via deterministic backend rule.",
            prerequisites_or_blockers=["Staging test wallet account"],
            clarification_needed_for_auto="",
        )
    ]
    auto_sum = calculate_automation_summary(test_cases=cases, assessments=auto_items)

    bundle = FinalReportBundle(
        run_id="run-test-1",
        document=doc,
        baseline=baseline,
        coverage=cov,
        test_scenarios=scenarios,
        test_cases=cases,
        fix_tickets=[],
        change_history=[
            ChangeHistoryEntry(
                run_id="run-test-1",
                round_num=0,
                step_name="STEP_10_COVERAGE_AND_EXPORT",
                entity_type="RUN",
                entity_id="run-test-1",
                action="EXPORTED",
                summary="Done",
                actor="ORCH-04",
            )
        ],
        mobile_context=MobileTechnicalContext(target_platform="Both", app_tech="Flutter"),
        automation_assessments=auto_items,
        automation_summary=auto_sum,
    )

    json_out = export_final_json(bundle, tmp_path / "final_report.json")
    xlsx_out = export_final_excel(bundle, tmp_path / "final_test_report.xlsx")

    assert json.loads(json_out.read_text(encoding="utf-8"))["run_id"] == "run-test-1"
    wb = openpyxl.load_workbook(str(xlsx_out))
    assert tuple(wb.sheetnames) == SHEET_NAMES
    assert len(wb.sheetnames) == 5

    ws_tc = wb["Final Test Cases"]
    headers = tuple(cell.value for cell in ws_tc[1])
    assert headers[:15] == TEST_CASE_FIELDS
    assert headers[15:] == TEST_CASE_AUTOMATION_EXTRA_FIELDS
    assert ws_tc.cell(row=2, column=4).value == "TC-001"
    assert ws_tc.cell(row=2, column=13).value == "APPROVED"
    assert ws_tc.cell(row=2, column=16).value == "AUTOMATABLE"
    assert ws_tc.cell(row=2, column=17).value == "API_LEVEL"

    ws_auto = wb["Automation Feasibility"]
    assert ws_auto.cell(row=2, column=1).value == "TC-001"
    assert ws_auto.cell(row=2, column=4).value == "AUTOMATABLE"
