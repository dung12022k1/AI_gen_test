"""Tests for Mobile Zero-Flow-Invention, Ask-Before-Generate Gate, and Deterministic Automation Rules."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import openpyxl

from core.automation_rules import enforce_automation_rules
from core.database import DatabaseManager
from core.schemas import (
    AnchoredBlock,
    ApprovedReqBaseline,
    AutomationAssessmentItem,
    AutomationAssessmentOutput,
    BlindChecklistItem,
    BlindTestCondition,
    ClarificationQuestion,
    DeltaChangeNote,
    DocumentSnapshot,
    EvidenceCitation,
    MobileTechnicalContext,
    RequirementAnalysisOutput,
    RequirementItem,
    RequirementReviewAuditOutput,
    RequirementReviewBlindOutput,
    RunStatus,
    TCReviewFinding,
    TestCase,
    TestCaseDeltaOutput,
    TestCaseDesignOutput,
    TestCaseReviewAuditOutput,
    TestCaseReviewBlindOutput,
    TestScenario,
    UserClarificationItem,
    UserClarificationSnapshot,
    WorkflowStep,
)
from core.verifier import EvidenceVerifier
from orchestrator.workflow import QAOrchestrator


def _wrap_json(model) -> str:
    return f"```json\n{model.model_dump_json(indent=2)}\n```"


def test_automation_rules_enforce_blockers_no_invented_locators_and_metrics() -> None:
    doc = DocumentSnapshot(
        doc_id="doc-m1",
        filename="mobile.txt",
        file_hash="hash1",
        blocks=[
            AnchoredBlock(
                anchor_id="SRS-P01-B001",
                source_type="txt",
                location_label="Block 1",
                text="User taps Confirm Transfer and validates 10-digit phone.",
                char_count=58,
            )
        ],
    )
    baseline = ApprovedReqBaseline(
        summary="Mobile transfer",
        requirements=[
            RequirementItem(
                requirement_id="REQ-001",
                title="Phone check",
                description="10 digits",
                category="Validation",
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B001", quoted_text="10-digit phone")],
            )
        ],
    )
    cases = [
        TestCase(
            requirement_id="REQ-001",
            requirement_description="10 digits",
            test_scenario_id="TS-001",
            test_case_id="TC-001",
            test_case_description="Check valid phone UI",
            preconditions=["On Transfer screen"],
            test_steps=["Enter 0901234567", "Tap Confirm Transfer"],
            test_data={"phone": "0901234567"},
            expected_result="Proceeds cleanly",
            priority="Critical",
            test_type="Validation",
            coverage_mapping="REQ-001",
            review_status="APPROVED",
            evidence_reference=EvidenceCitation(anchor_id="SRS-P01-B001", quoted_text="10-digit phone"),
        ),
        TestCase(
            requirement_id="REQ-001",
            requirement_description="10 digits",
            test_scenario_id="TS-001",
            test_case_id="TC-002",
            test_case_description="Disputed phone case",
            preconditions=["On Transfer screen"],
            test_steps=["Enter 0901234567"],
            test_data={},
            expected_result="Disputed",
            priority="High",
            test_type="Negative",
            coverage_mapping="REQ-001",
            review_status="NEEDS_QA_DECISION",
            evidence_reference=EvidenceCitation(anchor_id="SRS-P01-B001", quoted_text="10-digit phone"),
        ),
        TestCase(
            requirement_id="REQ-001",
            requirement_description="10 digits",
            test_scenario_id="TS-001",
            test_case_id="TC-003",
            test_case_description="Tap confirm",
            preconditions=["On Transfer screen"],
            test_steps=["Tap Confirm Transfer"],
            test_data={},
            expected_result="Submits form",
            priority="Medium",
            test_type="Functional",
            coverage_mapping="REQ-001",
            review_status="APPROVED",
            evidence_reference=EvidenceCitation(anchor_id="SRS-P01-B001", quoted_text="Confirm Transfer"),
        ),
    ]

    raw_auto = AutomationAssessmentOutput(
        assessments=[
            # TC-001: UI test while has_test_ids='Không' -> must downgrade to PARTIALLY_AUTOMATABLE
            AutomationAssessmentItem(
                tc_id="TC-001",
                automation_feasibility="AUTOMATABLE",
                recommended_test_layer="MOBILE_UI",
                automation_priority="High",
                feasibility_reason="UI validation works well.",
            ),
            # TC-002: NEEDS_QA_DECISION falsely marked AUTOMATABLE -> must force NEEDS_TECH_CLARIFICATION
            AutomationAssessmentItem(
                tc_id="TC-002",
                automation_feasibility="AUTOMATABLE",
                recommended_test_layer="API_LEVEL",
                automation_priority="High",
                feasibility_reason="Looks fine.",
            ),
            # TC-003: Agent 05 invented concrete Android resource-id & API endpoint -> must flag & downgrade
            AutomationAssessmentItem(
                tc_id="TC-003",
                automation_feasibility="AUTOMATABLE",
                recommended_test_layer="HYBRID_API_UI",
                automation_priority="Medium",
                feasibility_reason="Click com.smartpay.app:id/btn_fake_confirm and verify /api/v2/hidden_transfer.",
            ),
        ]
    )

    items, summary = enforce_automation_rules(
        raw_output=raw_auto,
        test_cases=cases,
        doc_snapshot=doc,
        baseline=baseline,
        mobile_context=MobileTechnicalContext(
            target_platform="Android",
            app_tech="Flutter",
            has_test_ids="Không",
            has_staging_mocks="Một phần",
        ),
    )

    by_id = {i.tc_id: i for i in items}
    assert by_id["TC-001"].automation_feasibility == "PARTIALLY_AUTOMATABLE"
    assert by_id["TC-002"].automation_feasibility == "NEEDS_TECH_CLARIFICATION"
    assert by_id["TC-002"].recommended_test_layer == "MANUAL"
    assert by_id["TC-003"].automation_feasibility == "NEEDS_TECH_CLARIFICATION"
    assert "com.smartpay.app:id/btn_fake_confirm" in by_id["TC-003"].clarification_needed_for_auto
    assert summary.total_assessed == 3
    assert summary.counts_by_feasibility["PARTIALLY_AUTOMATABLE"] == 1
    assert summary.counts_by_feasibility["NEEDS_TECH_CLARIFICATION"] == 2
    assert "Critical" in summary.automatable_rate_by_priority
    assert len(summary.rule_overrides_applied) >= 3


def test_verifier_accepts_user_ans_and_detects_invented_mobile_flows_and_skipped_branch() -> None:
    doc = DocumentSnapshot(
        doc_id="doc-zfi",
        filename="mobile.txt",
        file_hash="hash2",
        blocks=[
            AnchoredBlock(
                anchor_id="SRS-P01-B001",
                source_type="txt",
                location_label="Block 1",
                text="User logs in with registered phone number and 6-digit PIN.",
                char_count=62,
            )
        ],
    )
    clarifications = UserClarificationSnapshot(
        items=[
            UserClarificationItem(
                anchor_id="USER-ANS-001",
                question_id="Q-001",
                related_req_id="REQ-001",
                question_for_user="What happens on wrong PIN?",
                decision="ANSWERED",
                user_answer="Show inline message Incorrect PIN.",
            )
        ],
        skipped_req_ids=["REQ-002"],
    )
    baseline = ApprovedReqBaseline(
        summary="Login",
        requirements=[
            RequirementItem(
                requirement_id="REQ-001",
                title="PIN Login",
                description="Login with phone + PIN",
                category="Functional",
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B001", quoted_text="6-digit PIN")],
            )
        ],
        skipped_req_ids=["REQ-002"],
    )

    tc_valid_user_ans = TestCase(
        requirement_id="REQ-001",
        requirement_description="Login with phone + PIN",
        test_scenario_id="TS-001",
        test_case_id="TC-001",
        test_case_description="Wrong PIN shows inline error",
        preconditions=["User on Login screen"],
        test_steps=["Enter wrong PIN", "Tap Login"],
        test_data={"pin": "000000"},
        expected_result="Show inline message Incorrect PIN.",
        priority="High",
        test_type="Negative",
        coverage_mapping="REQ-001",
        evidence_reference=EvidenceCitation(anchor_id="USER-ANS-001", quoted_text="Show inline message Incorrect PIN."),
    )
    tc_invented_mobile = TestCase(
        requirement_id="REQ-001",
        requirement_description="Login with phone + PIN",
        test_scenario_id="TS-001",
        test_case_id="TC-002",
        test_case_description="Verify FaceID login fallback and Forgot Password link",
        preconditions=["Device has FaceID"],
        test_steps=["Tap FaceID icon", "Verify Forgot Password screen opens"],
        test_data={},
        expected_result="FaceID unlocks account",
        priority="Medium",
        test_type="Functional",
        coverage_mapping="REQ-001",
        evidence_reference=EvidenceCitation(anchor_id="SRS-P01-B001", quoted_text="6-digit PIN"),
    )
    tc_skipped_branch = TestCase(
        requirement_id="REQ-002",
        requirement_description="Network drop handling",
        test_scenario_id="TS-002",
        test_case_id="TC-003",
        test_case_description="Skipped branch should not exist",
        preconditions=["On screen"],
        test_steps=["Disable Wi-Fi"],
        test_data={},
        expected_result="Banner shown",
        priority="Low",
        test_type="Edge Case",
        coverage_mapping="REQ-002",
        evidence_reference=EvidenceCitation(anchor_id="SRS-P01-B001", quoted_text="6-digit PIN"),
    )

    verifier = EvidenceVerifier(threshold=80.0)
    summary = verifier.verify_test_case_design(
        doc,
        TestCaseDesignOutput(
            test_scenarios=[
                TestScenario(
                    test_scenario_id="TS-001",
                    requirement_id="REQ-001",
                    title="Login",
                    category="Functional",
                    istqb_technique="Use Case Testing",
                    description="Login flow",
                    evidence=[EvidenceCitation(anchor_id="SRS-P01-B001", quoted_text="6-digit PIN")],
                )
            ],
            test_cases=[tc_valid_user_ans, tc_invented_mobile, tc_skipped_branch],
        ),
        user_clarifications=clarifications,
    )
    assert summary.verified_count == 4  # [USER-ANS-001] passed ORCH-02!

    violations = verifier.detect_ungrounded_or_skipped_test_cases(
        test_cases=[tc_valid_user_ans, tc_invented_mobile, tc_skipped_branch],
        snapshot=doc,
        baseline=baseline,
        user_clarifications=clarifications,
    )
    codes = {v["test_case_id"]: v["reason_code"] for v in violations}
    assert "TC-001" not in codes
    assert codes["TC-002"] == "INVENTED_FLOW"
    assert codes["TC-003"] == "SKIPPED_BRANCH_GENERATED"


def test_e2e_ask_before_generate_user_ans_and_invented_flow_rejection(tmp_path: Path) -> None:
    db = DatabaseManager(tmp_path / "mobile_e2e.db")
    srs_path = Path("samples/sample_srs.txt")

    def fake_completion(**kwargs):
        msg = kwargs["messages"][-1]["content"]
        if "Bước 2 - Requirement Analysis" in msg:
            out = RequirementAnalysisOutput(
                summary="SmartPay Mobile Transfer & eKYC",
                requirements=[
                    RequirementItem(
                        requirement_id="REQ-001",
                        title="Transfer Phone & Amount Validation",
                        description="10-digit phone starting with 0, amount 10,000 - 20,000,000 VND.",
                        category="Validation",
                        evidence=[EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="must be exactly 10 numeric digits starting with '0'")],
                    ),
                    RequirementItem(
                        requirement_id="REQ-002",
                        title="eKYC Chip CCCD & Liveness",
                        description="Rear camera CCCD + NFC + 3D Liveness 5s.",
                        category="Functional",
                        evidence=[EvidenceCitation(anchor_id="SRS-P01-B004", quoted_text="3D facial liveness scan within 5 seconds")],
                    ),
                    RequirementItem(
                        requirement_id="REQ-003",
                        title="Network Loss During Transfer",
                        description="Handle disconnection after tapping Confirm Transfer.",
                        category="Functional",
                        evidence=[EvidenceCitation(anchor_id="SRS-P01-B005", quoted_text="loses network connectivity right after the user taps")],
                    ),
                ],
                clarification_questions=[
                    ClarificationQuestion(
                        question_id="Q-001",
                        related_req_id="REQ-001",
                        missing_info_type="MISSING_EXPECTED_RESULT",
                        question_for_user="Khi nhấn Confirm Transfer với số tiền hợp lệ < 100,000 VND thì hiển thị màn hình gì?",
                        impact_if_unanswered="Không thể chốt expected_result chính xác cho ca thành công.",
                        evidence=[EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="taps \"Confirm Transfer\"")],
                    ),
                    ClarificationQuestion(
                        question_id="Q-002",
                        related_req_id="REQ-003",
                        missing_info_type="MISSING_MOBILE_BEHAVIOR",
                        question_for_user="Khi mất mạng lúc bấm Confirm Transfer, app hiển thị popup retry hay banner offline?",
                        impact_if_unanswered="Chưa rõ UI & hành vi retry khi mất mạng.",
                        evidence=[EvidenceCitation(anchor_id="SRS-P01-B005", quoted_text="Exact retry popup, offline banner text")],
                    ),
                ],
            )
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(out)))])

        if "Bước 3A - Blind Review" in msg:
            out = RequirementReviewBlindOutput(
                independent_checklist=[
                    BlindChecklistItem(
                        item_id="CHK-01",
                        category="VALIDATION_RULE",
                        summary="Phone 10 digits starting with 0",
                        expected_elements=["10 numeric digits", "Invalid phone number format"],
                        evidence=[EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="Invalid phone number format")],
                    )
                ]
            )
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(out)))])

        if "Bước 3B - Audit Review" in msg:
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(RequirementReviewAuditOutput(overall_assessment="PASS", findings=[]))))])

        if "Bước 5 - Test Case Generation" in msg:
            assert "USER-ANS-001" in msg
            assert "SKIPPED BRANCHES (DO NOT GENERATE TEST CASES): REQ-003" in msg
            out = TestCaseDesignOutput(
                test_scenarios=[
                    TestScenario(
                        test_scenario_id="TS-001",
                        requirement_id="REQ-001",
                        title="Transfer Success & Validation",
                        category="Functional",
                        istqb_technique="Use Case Testing",
                        description="Valid transfer",
                        evidence=[EvidenceCitation(anchor_id="USER-ANS-001", quoted_text="User Answer: Hiển thị màn hình Biên nhận Thành công")],
                    ),
                    TestScenario(
                        test_scenario_id="TS-002",
                        requirement_id="REQ-002",
                        title="eKYC Hardware",
                        category="Functional",
                        istqb_technique="Use Case Testing",
                        description="CCCD & Liveness",
                        evidence=[EvidenceCitation(anchor_id="SRS-P01-B004", quoted_text="3D facial liveness scan within 5 seconds")],
                    ),
                ],
                test_cases=[
                    TestCase(
                        requirement_id="REQ-001",
                        requirement_description="Transfer validation",
                        test_scenario_id="TS-001",
                        test_case_id="TC-001",
                        test_case_description="Valid transfer < 100k shows success receipt",
                        preconditions=["Logged in"],
                        test_steps=["Enter valid phone 0901234567 and amount 50000", "Tap Confirm Transfer"],
                        test_data={"phone": "0901234567", "amount": 50000},
                        expected_result="Hiển thị màn hình Biên nhận Thành công",
                        priority="High",
                        test_type="Functional",
                        coverage_mapping="REQ-001 -> USER-ANS-001",
                        evidence_reference=EvidenceCitation(anchor_id="USER-ANS-001", quoted_text="Hiển thị màn hình Biên nhận Thành công"),
                    ),
                    TestCase(
                        requirement_id="REQ-002",
                        requirement_description="eKYC CCCD + Liveness",
                        test_scenario_id="TS-002",
                        test_case_id="TC-002",
                        test_case_description="Complete CCCD NFC & 3D Liveness",
                        preconditions=["On eKYC screen"],
                        test_steps=["Align CCCD to rear camera", "Tap NFC scan", "Complete 3D facial liveness in 5s"],
                        test_data={},
                        expected_result="Wallet KYC status updates to VERIFIED",
                        priority="Critical",
                        test_type="Functional",
                        coverage_mapping="REQ-002",
                        evidence_reference=EvidenceCitation(anchor_id="SRS-P01-B004", quoted_text="wallet KYC status updates to VERIFIED"),
                    ),
                    # Deliberate hallucination by Agent 02 -> caught by Agent 04 & removed in Step 8!
                    TestCase(
                        requirement_id="REQ-001",
                        requirement_description="Transfer validation",
                        test_scenario_id="TS-001",
                        test_case_id="TC-INVENTED",
                        test_case_description="Tap Forgot Password link on Transfer screen",
                        preconditions=["On screen"],
                        test_steps=["Tap Forgot Password"],
                        test_data={},
                        expected_result="Reset password screen opens",
                        priority="Low",
                        test_type="Functional",
                        coverage_mapping="REQ-001",
                        evidence_reference=EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="Confirm Transfer"),
                    ),
                ],
            )
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(out)))])

        if "Bước 6A - Blind Review" in msg:
            out = TestCaseReviewBlindOutput(
                expected_conditions=[
                    BlindTestCondition(
                        condition_id="COND-01",
                        requirement_id="REQ-001",
                        istqb_technique="Use Case Testing",
                        test_type="Functional",
                        expected_behavior="Success receipt shown",
                        evidence=[EvidenceCitation(anchor_id="USER-ANS-001", quoted_text="Hiển thị màn hình Biên nhận Thành công")],
                    )
                ]
            )
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(out)))])

        if "Bước 6B - Audit Review" in msg:
            out = TestCaseReviewAuditOutput(
                overall_verdict="NEEDS_REVISION",
                findings=[
                    TCReviewFinding(
                        finding_id="TF-INV",
                        defect_origin="AGENT_DEFECT",
                        finding_type="INVENTED_FLOW",
                        severity="CRITICAL",
                        affected_test_case_ids=["TC-INVENTED"],
                        affected_requirement_id="REQ-001",
                        description="TC-INVENTED introduces Forgot Password flow not in SRS.",
                        recommended_action="Remove TC-INVENTED.",
                    )
                ],
            )
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(out)))])

        if "Bước 8 (Vòng 1/2)" in msg:
            out = TestCaseDeltaOutput(
                revision_round=1,
                addressed_ticket_ids=["TKT-001"],
                removed_test_case_ids=["TC-INVENTED"],
                change_notes=[
                    DeltaChangeNote(
                        ticket_id="TKT-001",
                        target_test_case_id="TC-INVENTED",
                        action="REMOVED",
                        rationale="Removed invented Forgot Password case.",
                    )
                ],
            )
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(out)))])

        if "Bước 9 (Vòng 1/2)" in msg:
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(TestCaseReviewAuditOutput(overall_verdict="APPROVED", findings=[]))))])

        if "Bước 9.5 - Mobile Automation Feasibility" in msg:
            out = AutomationAssessmentOutput(
                assessments=[
                    AutomationAssessmentItem(
                        tc_id="TC-001",
                        automation_feasibility="AUTOMATABLE",
                        recommended_test_layer="MOBILE_UI",
                        automation_priority="High",
                        feasibility_reason="Form validation & button navigation with testIDs available.",
                    ),
                    AutomationAssessmentItem(
                        tc_id="TC-002",
                        automation_feasibility="MANUAL_ONLY",
                        recommended_test_layer="MANUAL",
                        automation_priority="N/A",
                        feasibility_reason="Requires physical CCCD NFC + real-time 3D facial liveness.",
                        prerequisites_or_blockers=["Physical chip ID card & real camera device"],
                    ),
                ]
            )
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(out)))])

        raise AssertionError(f"Unexpected prompt: {msg[:180]}")

    all_api = {
        f"agent_0{i}": {"mode": "API_AUTO"} for i in range(1, 6)
    }
    orch = QAOrchestrator(
        db=db,
        config_path="config/agents_config.yaml",
        export_dir=tmp_path / "exports",
        completion_fn=fake_completion,
    )
    run_id = orch.start_run_from_file(
        srs_path,
        agent_overrides=all_api,
        mobile_context=MobileTechnicalContext(
            target_platform="Both",
            app_tech="Flutter",
            has_test_ids="Có",
            has_staging_mocks="Có",
        ),
    )
    run = orch.run_until_pause_or_complete(run_id)
    assert run["status"] == RunStatus.WAITING_GATE_1_HITL.value

    # User answers Q-001 (creates USER-ANS-001) and skips Q-002 (skips REQ-003)
    run = orch.submit_gate1_resolution(
        run_id,
        user_clarification_inputs={
            "Q-001": {"answer": "Hiển thị màn hình Biên nhận Thành công", "decision": "ANSWERED"},
            "Q-002": {"answer": "", "decision": "SKIPPED_BRANCH"},
        },
    )
    assert run["status"] == RunStatus.COMPLETED.value

    final_snap = db.get_latest_snapshot(run_id, "FINAL_OUTPUT")
    json_path = Path(final_snap["payload"]["json_path"])
    xlsx_path = Path(final_snap["payload"]["xlsx_path"])
    report = json.loads(json_path.read_text(encoding="utf-8"))

    exported_tc_ids = [tc["test_case_id"] for tc in report["test_cases"]]
    assert exported_tc_ids == ["TC-001", "TC-002"]  # TC-INVENTED removed, skipped REQ-003 never added
    assert report["baseline"]["skipped_req_ids"] == ["REQ-003"]
    assert report["automation_summary"]["counts_by_feasibility"]["AUTOMATABLE"] == 1
    assert report["automation_summary"]["counts_by_feasibility"]["MANUAL_ONLY"] == 1

    wb = openpyxl.load_workbook(str(xlsx_path))
    assert "Automation Feasibility" in wb.sheetnames
    assert wb["Automation Feasibility"].cell(row=2, column=4).value == "AUTOMATABLE"
    assert wb["Automation Feasibility"].cell(row=3, column=4).value == "MANUAL_ONLY"
