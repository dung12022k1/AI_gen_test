"""End-to-end 10-step Stateful Orchestrator integration tests (API_AUTO, WEB_BRIDGE, Gate 1, Delta 2-loop Guardrail)."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import openpyxl

from core.database import DatabaseManager
from core.schemas import (
    AmbiguityGap,
    AutomationAssessmentItem,
    AutomationAssessmentOutput,
    BlindChecklistItem,
    BlindTestCondition,
    BusinessRule,
    DeltaChangeNote,
    EvidenceCitation,
    FunctionalFlow,
    ReqReviewFinding,
    RequirementAnalysisOutput,
    RequirementItem,
    RequirementReviewAuditOutput,
    RequirementReviewBlindOutput,
    RunStatus,
    TCReviewFinding,
    TEST_CASE_FIELDS,
    TestCase,
    TestCaseDeltaOutput,
    TestCaseDesignOutput,
    TestCaseReviewAuditOutput,
    TestCaseReviewBlindOutput,
    TestScenario,
    ValidationRule,
    WorkflowStep,
)
from orchestrator.workflow import QAOrchestrator


def _wrap_json(model_or_dict) -> str:
    if hasattr(model_or_dict, "model_dump_json"):
        body = model_or_dict.model_dump_json(indent=2)
    else:
        body = json.dumps(model_or_dict, indent=2)
    return f"Here is the output:\n```json\n{body}\n```"


def _sample_srs_file(tmp_path: Path) -> Path:
    p = tmp_path / "ewallet_srs.txt"
    p.write_text(
        "Minimum transfer amount per transaction is 10,000 VND and maximum is 20,000,000 VND.\n\n"
        "For transfers >= 100,000 VND, system requires a 6-digit OTP valid for 120 seconds.\n\n"
        "VIP fee schedule is handled separately.",
        encoding="utf-8",
    )
    return p


def _a1_payload() -> RequirementAnalysisOutput:
    return RequirementAnalysisOutput(
        summary="E-Wallet Transfer & OTP Rules",
        requirements=[
            RequirementItem(
                requirement_id="REQ-001",
                title="Transfer Amount Limits",
                description="Min 10,000 VND, Max 20,000,000 VND.",
                category="BusinessRule",
                related_flow_ids=["FLOW-01"],
                related_rule_ids=["BR-01"],
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B001", quoted_text="Minimum transfer amount per transaction is 10,000 VND")],
            ),
            RequirementItem(
                requirement_id="REQ-002",
                title="OTP Requirement",
                description="Transfers >= 100,000 VND require 6-digit OTP valid 120s.",
                category="Validation",
                related_flow_ids=["FLOW-01"],
                related_rule_ids=["VAL-01"],
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B002", quoted_text="transfers >= 100,000 VND, system requires a 6-digit OTP valid for 120 seconds")],
            ),
        ],
        functional_flows=[
            FunctionalFlow(
                flow_id="FLOW-01",
                title="Transfer Flow",
                actor="Wallet User",
                steps=["Enter amount", "Submit OTP if >= 100,000"],
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B002", quoted_text="transfers >= 100,000 VND")],
            )
        ],
        business_rules=[
            BusinessRule(
                rule_id="BR-01",
                description="Amount bounds",
                condition="transfer requested",
                outcome="10,000 <= amount <= 20,000,000",
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B001", quoted_text="maximum is 20,000,000 VND")],
            )
        ],
        validation_rules=[
            ValidationRule(
                val_id="VAL-01",
                field_name="otp",
                constraint="6 digits, 120s TTL",
                error_handling="Reject expired OTP",
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B002", quoted_text="6-digit OTP valid for 120 seconds")],
            )
        ],
        ambiguities_and_gaps=[
            AmbiguityGap(
                gap_id="GAP-01",
                severity="MEDIUM",
                issue_type="MISSING_INFO",
                description="VIP fee schedule is undefined.",
                question_for_ba_po="What transfer fee applies to VIP users?",
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="VIP fee schedule is handled separately.")],
            )
        ],
    )


def _a3_blind_payload() -> RequirementReviewBlindOutput:
    return RequirementReviewBlindOutput(
        independent_checklist=[
            BlindChecklistItem(
                item_id="CHK-01",
                category="BUSINESS_RULE",
                summary="Transfer min 10,000 max 20,000,000 VND",
                expected_elements=["10,000", "20,000,000"],
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B001", quoted_text="10,000 VND")],
            )
        ],
        independent_gaps=[],
    )


def _a3_audit_payload() -> RequirementReviewAuditOutput:
    return RequirementReviewAuditOutput(
        overall_assessment="PASS",
        findings=[],
    )


def _a2_tc_design_payload() -> TestCaseDesignOutput:
    return TestCaseDesignOutput(
        test_scenarios=[
            TestScenario(
                test_scenario_id="TS-001",
                requirement_id="REQ-001",
                title="Amount Boundaries",
                category="Boundary",
                istqb_technique="Boundary Value Analysis",
                description="Verify min/max limits",
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B001", quoted_text="Minimum transfer amount per transaction is 10,000 VND")],
            ),
            TestScenario(
                test_scenario_id="TS-002",
                requirement_id="REQ-002",
                title="OTP Check",
                category="Functional",
                istqb_technique="Decision Table",
                description="Verify OTP required >= 100,000",
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B002", quoted_text="6-digit OTP valid for 120 seconds")],
            ),
        ],
        test_cases=[
            TestCase(
                requirement_id="REQ-001",
                requirement_description="Min 10,000 VND, Max 20,000,000 VND.",
                test_scenario_id="TS-001",
                test_case_id="TC-001",
                test_case_description="Transfer 10,000 VND succeeds",
                preconditions=["Logged in"],
                test_steps=["Enter 10000", "Confirm"],
                test_data={"amount": 10000},
                expected_result="Transfer succeeds",
                priority="High",
                test_type="Boundary",
                coverage_mapping="REQ-001 -> BR-01",
                evidence_reference=EvidenceCitation(anchor_id="SRS-P01-B001", quoted_text="10,000 VND"),
            ),
            TestCase(
                requirement_id="REQ-002",
                requirement_description="Transfers >= 100,000 VND require 6-digit OTP valid 120s.",
                test_scenario_id="TS-002",
                test_case_id="TC-002",
                test_case_description="Transfer 100,000 VND prompts OTP",
                preconditions=["Logged in"],
                test_steps=["Enter 100000", "Submit"],
                test_data={"amount": 100000},
                expected_result="OTP valid for 60s",  # Intentional wrong TTL -> caught by Agent 04!
                priority="Critical",
                test_type="Functional",
                coverage_mapping="REQ-002 -> VAL-01",
                evidence_reference=EvidenceCitation(anchor_id="SRS-P01-B002", quoted_text="6-digit OTP valid for 120 seconds"),
            ),
        ],
    )


def _a4_blind_payload() -> TestCaseReviewBlindOutput:
    return TestCaseReviewBlindOutput(
        expected_conditions=[
            BlindTestCondition(
                condition_id="COND-01",
                requirement_id="REQ-002",
                istqb_technique="Boundary Value Analysis",
                test_type="Validation",
                expected_behavior="OTP valid for 120 seconds",
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B002", quoted_text="valid for 120 seconds")],
            )
        ]
    )


def _a4_audit_with_one_real_and_one_hallucinated_finding() -> TestCaseReviewAuditOutput:
    return TestCaseReviewAuditOutput(
        overall_verdict="NEEDS_REVISION",
        findings=[
            TCReviewFinding(
                finding_id="TF-01",
                defect_origin="AGENT_DEFECT",
                finding_type="WRONG_EXPECTED_RESULT",
                severity="HIGH",
                affected_test_case_ids=["TC-002"],
                affected_requirement_id="REQ-002",
                description="TC-002 says OTP valid 60s, but SRS specifies 120 seconds.",
                recommended_action="Update TC-002 expected_result to 120 seconds.",
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B002", quoted_text="6-digit OTP valid for 120 seconds")],
            ),
            TCReviewFinding(
                finding_id="TF-FAKE",
                defect_origin="AGENT_DEFECT",
                finding_type="MISSING_CASE",
                severity="LOW",
                affected_test_case_ids=[],
                affected_requirement_id="REQ-001",
                description="Hallucinated claim about crypto wallet.",
                recommended_action="Add crypto test.",
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B001", quoted_text="Bitcoin transfers must settle in 5 blocks.")],
            ),
        ],
    )


def _a2_delta_fix_tc002() -> TestCaseDeltaOutput:
    return TestCaseDeltaOutput(
        revision_round=1,
        addressed_ticket_ids=["TKT-001"],
        updated_test_cases=[
            TestCase(
                requirement_id="REQ-002",
                requirement_description="Transfers >= 100,000 VND require 6-digit OTP valid 120s.",
                test_scenario_id="TS-002",
                test_case_id="TC-002",
                test_case_description="Transfer 100,000 VND prompts OTP",
                preconditions=["Logged in"],
                test_steps=["Enter 100000", "Submit"],
                test_data={"amount": 100000},
                expected_result="OTP screen shown; OTP valid for 120 seconds",
                priority="Critical",
                test_type="Functional",
                coverage_mapping="REQ-002 -> VAL-01",
                review_status="UPDATED",
                reviewer_comments="Fixed TTL to 120s per TKT-001",
                evidence_reference=EvidenceCitation(anchor_id="SRS-P01-B002", quoted_text="6-digit OTP valid for 120 seconds"),
            )
        ],
        change_notes=[
            DeltaChangeNote(
                ticket_id="TKT-001",
                target_test_case_id="TC-002",
                action="MODIFIED",
                rationale="Corrected OTP TTL expectation from 60s to 120s.",
                evidence_reference=EvidenceCitation(anchor_id="SRS-P01-B002", quoted_text="6-digit OTP valid for 120 seconds"),
            )
        ],
    )


def test_full_10_step_e2e_api_auto_with_gate1_and_delta_loop(tmp_path: Path) -> None:
    srs = _sample_srs_file(tmp_path)
    db = DatabaseManager(tmp_path / "test.db")
    prompts_seen: list[tuple[str, str]] = []

    def fake_completion(**kwargs):
        user_msg = kwargs["messages"][-1]["content"]
        if "Bước 2 - Requirement Analysis" in user_msg:
            prompts_seen.append(("3_A1", user_msg))
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(_a1_payload())))])
        if "Bước 3A - Blind Review" in user_msg:
            # Verify strict Blind Pass isolation: Agent 01's draft must NOT appear!
            assert "AGENT 01 REQUIREMENT ANALYSIS" not in user_msg
            assert "v1.0_draft" not in user_msg
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(_a3_blind_payload())))])
        if "Bước 3B - Audit Review" in user_msg:
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(_a3_audit_payload())))])
        if "Bước 5 - Test Case Generation" in user_msg:
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(_a2_tc_design_payload())))])
        if "Bước 6A - Blind Review" in user_msg:
            # Verify strict Blind Pass isolation: Agent 02's test cases must NOT appear!
            assert "TC-001" not in user_msg
            assert "TC-002" not in user_msg
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(_a4_blind_payload())))])
        if "Bước 6B - Audit Review" in user_msg:
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(_a4_audit_with_one_real_and_one_hallucinated_finding())))])
        if "Bước 8 (Vòng 1/2) - Delta Revision" in user_msg:
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(_a2_delta_fix_tc002())))])
        if "Bước 9 (Vòng 1/2) - Delta Re-review" in user_msg:
            approved = TestCaseReviewAuditOutput(overall_verdict="APPROVED", findings=[])
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(approved)))])
        if "Bước 9.5 - Mobile Automation Feasibility" in user_msg:
            auto_out = AutomationAssessmentOutput(
                assessments=[
                    AutomationAssessmentItem(
                        tc_id="TC-001",
                        automation_feasibility="AUTOMATABLE",
                        recommended_test_layer="API_LEVEL",
                        automation_priority="High",
                        feasibility_reason="Boundary validation verified cleanly via API.",
                    ),
                    AutomationAssessmentItem(
                        tc_id="TC-002",
                        automation_feasibility="PARTIALLY_AUTOMATABLE",
                        recommended_test_layer="HYBRID_API_UI",
                        automation_priority="High",
                        feasibility_reason="Requires OTP mock on Staging.",
                        prerequisites_or_blockers=["Staging OTP mock endpoint"],
                    ),
                ]
            )
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(auto_out)))])
        raise AssertionError(f"Unexpected prompt: {user_msg[:200]}")

    all_api_overrides = {
        "agent_01": {"mode": "API_AUTO"},
        "agent_03": {"mode": "API_AUTO"},
        "agent_02": {"mode": "API_AUTO"},
        "agent_04": {"mode": "API_AUTO"},
        "agent_05": {"mode": "API_AUTO"},
    }
    orch = QAOrchestrator(
        db=db,
        config_path="config/agents_config.yaml",
        export_dir=tmp_path / "exports",
        completion_fn=fake_completion,
    )
    run_id = orch.start_run_from_file(srs, agent_overrides=all_api_overrides)
    run = orch.run_until_pause_or_complete(run_id)

    # Should pause at Gate 1 HITL due to GAP-01
    assert run["status"] == RunStatus.WAITING_GATE_1_HITL.value
    assert run["current_step"] == WorkflowStep.STEP_4_VERIFY_AND_GATE1.value

    run = orch.submit_gate1_resolution(
        run_id,
        {"GAP-01": {"answer": "VIP fee is 0 VND", "status": "ANSWERED"}},
    )

    assert run["status"] == RunStatus.COMPLETED.value
    assert run["current_step"] == WorkflowStep.STEP_10_COVERAGE_AND_EXPORT.value
    assert run["revision_round"] == 1

    # Verify TF-FAKE was filtered out by ORCH-02, only TKT-001 created
    tkt_snap = db.get_latest_snapshot(run_id, "FIX_TICKETS")
    assert len(tkt_snap["payload"]) == 1
    assert tkt_snap["payload"][0]["ticket_id"] == "TKT-001"
    assert tkt_snap["payload"][0]["status"] == "RESOLVED"

    # Verify Change_History captured Delta Revision & Export
    history = db.list_change_history(run_id)
    actions = [h.action for h in history]
    assert "MODIFIED" in actions
    assert "EXPORTED" in actions

    final_snap = db.get_latest_snapshot(run_id, "FINAL_OUTPUT")
    xlsx_path = Path(final_snap["payload"]["xlsx_path"])
    assert xlsx_path.exists()
    wb = openpyxl.load_workbook(str(xlsx_path))
    assert tuple(wb["Final Test Cases"][1][c].value for c in range(15)) == TEST_CASE_FIELDS


def test_mixed_web_bridge_repair_mode_switch_and_two_loop_guardrail(tmp_path: Path) -> None:
    srs = _sample_srs_file(tmp_path)
    db = DatabaseManager(tmp_path / "mixed.db")

    def fake_completion(**kwargs):
        user_msg = kwargs["messages"][-1]["content"]
        if "Bước 2 - Requirement Analysis" in user_msg:
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(_a1_payload())))])
        if "Bước 5 - Test Case Generation" in user_msg:
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(_a2_tc_design_payload())))])
        if "Bước 8 (Vòng 1/2)" in user_msg or "Bước 8 (Vòng 2/2)" in user_msg:
            # Agent 02 disputes or keeps triggering unresolved ticket
            delta = TestCaseDeltaOutput(
                revision_round=1 if "Vòng 1/2" in user_msg else 2,
                addressed_ticket_ids=["TKT-001"],
                change_notes=[
                    DeltaChangeNote(
                        ticket_id="TKT-001",
                        target_test_case_id="TC-002",
                        action="DISPUTED",
                        rationale="Disputed for guardrail test",
                    )
                ],
            )
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(delta)))])
        if "Bước 9" in user_msg:
            # Switched Agent 04 to API_AUTO mid-run -> returns unresolved finding!
            unresolved = TestCaseReviewAuditOutput(
                overall_verdict="NEEDS_REVISION",
                findings=[
                    TCReviewFinding(
                        finding_id="TF-PERSIST",
                        defect_origin="AGENT_DEFECT",
                        finding_type="WRONG_EXPECTED_RESULT",
                        severity="HIGH",
                        affected_test_case_ids=["TC-002"],
                        affected_requirement_id="REQ-002",
                        description="Still mismatched OTP TTL.",
                        recommended_action="Set 120s.",
                        evidence=[EvidenceCitation(anchor_id="SRS-P01-B002", quoted_text="valid for 120 seconds")],
                    )
                ],
            )
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=_wrap_json(unresolved)))])
        raise AssertionError(f"Unexpected API call: {user_msg[:150]}")

    orch = QAOrchestrator(
        db=db,
        config_path="config/agents_config.yaml",
        export_dir=tmp_path / "exports",
        completion_fn=fake_completion,
    )
    # Mixed config: Agent 01 & 02 API_AUTO, Agent 03, 04 & 05 WEB_BRIDGE
    run_id = orch.start_run_from_file(
        srs,
        agent_overrides={
            "agent_01": {"mode": "API_AUTO"},
            "agent_02": {"mode": "API_AUTO"},
            "agent_03": {"mode": "WEB_BRIDGE"},
            "agent_04": {"mode": "WEB_BRIDGE"},
            "agent_05": {"mode": "WEB_BRIDGE"},
        },
    )
    run = orch.run_until_pause_or_complete(run_id)

    # Paused at Step 3A in WEB_BRIDGE (Claude Free)
    assert run["status"] == RunStatus.WAITING_FOR_WEB_RESPONSE.value
    assert run["current_step"] == WorkflowStep.STEP_3A_REQ_REVIEW_BLIND.value
    assert "Claude Free" in run["pending_web_task"].ui_label

    # Submit malformed JSON -> fails validation & generates 1-Click Repair Prompt
    ok, run = orch.submit_web_bridge_response(run_id, "```json\n{\"bad\": true}\n```")
    assert ok is False
    assert run["status"] == RunStatus.WAITING_FOR_WEB_RESPONSE.value
    assert run["pending_web_task"].repair_prompt is not None
    assert "independent_checklist" in run["pending_web_task"].repair_prompt

    # Submit valid Step 3A response -> automatically pauses at Step 3B
    ok, run = orch.submit_web_bridge_response(run_id, _wrap_json(_a3_blind_payload()))
    assert ok is True
    assert run["current_step"] == WorkflowStep.STEP_3B_REQ_REVIEW_AUDIT.value
    assert run["status"] == RunStatus.WAITING_FOR_WEB_RESPONSE.value

    # Submit valid Step 3B response -> hits Gate 1 HITL
    ok, run = orch.submit_web_bridge_response(run_id, _wrap_json(_a3_audit_payload()))
    assert ok is True
    assert run["status"] == RunStatus.WAITING_GATE_1_HITL.value

    # Resolve Gate 1 -> Step 5 runs in API_AUTO -> pauses at Step 6A (ChatGPT Free)
    run = orch.submit_gate1_resolution(run_id, {"GAP-01": {"answer": "Waived", "status": "WAIVED"}})
    assert run["status"] == RunStatus.WAITING_FOR_WEB_RESPONSE.value
    assert run["current_step"] == WorkflowStep.STEP_6A_TC_REVIEW_BLIND.value
    assert "ChatGPT Free" in run["pending_web_task"].ui_label

    # Step 6A & 6B via WEB_BRIDGE
    ok, run = orch.submit_web_bridge_response(run_id, _wrap_json(_a4_blind_payload()))
    assert ok is True
    assert run["current_step"] == WorkflowStep.STEP_6B_TC_REVIEW_AUDIT.value

    ok, run = orch.submit_web_bridge_response(run_id, _wrap_json(_a4_audit_with_one_real_and_one_hallucinated_finding()))
    assert ok is True

    # Step 7 created TKT-001, Step 8 (API_AUTO) ran Delta Round 1, and Step 9 paused in WEB_BRIDGE for Agent 04
    assert run["revision_round"] == 1
    assert run["current_step"] == WorkflowStep.STEP_9_DELTA_REVIEW.value
    assert run["status"] == RunStatus.WAITING_FOR_WEB_RESPONSE.value

    # Switch Agent 04 from WEB_BRIDGE to API_AUTO mid-pause & resume -> runs Step 9 R1 -> Step 8 R2 -> Step 9 R2 -> Gate 2!
    orch.update_run_agent_configs(run_id, {"agent_04": {"mode": "API_AUTO"}})
    run = orch.run_until_pause_or_complete(run_id)

    # Should loop Step 8 -> Step 9 twice and stop at Gate 2 NEEDS_QA_DECISION!
    assert run["revision_round"] == 2
    assert run["status"] == RunStatus.WAITING_GATE_2_QA_DECISION.value

    tkt_snap = db.get_latest_snapshot(run_id, "FIX_TICKETS")
    assert any(t["status"] == "NEEDS_QA_DECISION" for t in tkt_snap["payload"])

    # Resolve Gate 2 -> advances to Step 9.5 (Agent 05 in WEB_BRIDGE)
    decisions = {
        t["ticket_id"]: {"decision": "MARK_APPROVED", "note": "QA signed off"}
        for t in tkt_snap["payload"]
        if t["status"] == "NEEDS_QA_DECISION"
    }
    run = orch.submit_gate2_qa_decisions(run_id, decisions)
    assert run["status"] == RunStatus.WAITING_FOR_WEB_RESPONSE.value
    assert run["current_step"] == WorkflowStep.STEP_9_5_AUTO_ASSESSMENT.value

    auto_out = AutomationAssessmentOutput(
        assessments=[
            AutomationAssessmentItem(
                tc_id="TC-001",
                automation_feasibility="AUTOMATABLE",
                recommended_test_layer="API_LEVEL",
                automation_priority="High",
                feasibility_reason="Boundary validation.",
            ),
            AutomationAssessmentItem(
                tc_id="TC-002",
                automation_feasibility="AUTOMATABLE",
                recommended_test_layer="MOBILE_UI",
                automation_priority="Medium",
                feasibility_reason="UI verification.",
            ),
        ]
    )
    ok, run = orch.submit_web_bridge_response(run_id, _wrap_json(auto_out))
    assert ok is True
    assert run["status"] == RunStatus.COMPLETED.value
    assert run["current_step"] == WorkflowStep.STEP_10_COVERAGE_AND_EXPORT.value


def test_all_web_bridge_default_e2e_completes_without_api_key(
    tmp_path: Path,
    monkeypatch,
) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    srs = _sample_srs_file(tmp_path)
    db = DatabaseManager(tmp_path / "all_web.db")

    orch = QAOrchestrator(
        db=db,
        config_path="config/agents_config.yaml",
        export_dir=tmp_path / "exports",
    )
    # All 5 agents overridden to WEB_BRIDGE
    all_web = {f"agent_0{i}": {"mode": "WEB_BRIDGE"} for i in range(1, 6)}
    run_id = orch.start_run_from_file(srs, agent_overrides=all_web)
    run = orch.run_until_pause_or_complete(run_id)

    assert run["status"] == RunStatus.WAITING_FOR_WEB_RESPONSE.value
    assert run["current_step"] == WorkflowStep.STEP_2_REQ_ANALYSIS.value
    assert "Gemini Web Pro" in run["pending_web_task"].ui_label

    ok, run = orch.submit_web_bridge_response(run_id, _wrap_json(_a1_payload()))
    assert ok is True
    assert run["current_step"] == WorkflowStep.STEP_3A_REQ_REVIEW_BLIND.value

    ok, run = orch.submit_web_bridge_response(run_id, _wrap_json(_a3_blind_payload()))
    assert ok is True
    assert run["current_step"] == WorkflowStep.STEP_3B_REQ_REVIEW_AUDIT.value

    ok, run = orch.submit_web_bridge_response(run_id, _wrap_json(_a3_audit_payload()))
    assert ok is True
    assert run["status"] == RunStatus.WAITING_GATE_1_HITL.value

    run = orch.submit_gate1_resolution(run_id, {"GAP-01": {"answer": "0 VND", "status": "ANSWERED"}})
    assert run["status"] == RunStatus.WAITING_FOR_WEB_RESPONSE.value
    assert run["current_step"] == WorkflowStep.STEP_5_TC_GENERATION.value

    ok, run = orch.submit_web_bridge_response(run_id, _wrap_json(_a2_tc_design_payload()))
    assert ok is True
    assert run["current_step"] == WorkflowStep.STEP_6A_TC_REVIEW_BLIND.value

    ok, run = orch.submit_web_bridge_response(run_id, _wrap_json(_a4_blind_payload()))
    assert ok is True
    assert run["current_step"] == WorkflowStep.STEP_6B_TC_REVIEW_AUDIT.value

    approved_audit = TestCaseReviewAuditOutput(overall_verdict="APPROVED", findings=[])
    ok, run = orch.submit_web_bridge_response(run_id, _wrap_json(approved_audit))
    assert ok is True
    assert run["status"] == RunStatus.WAITING_FOR_WEB_RESPONSE.value
    assert run["current_step"] == WorkflowStep.STEP_9_5_AUTO_ASSESSMENT.value

    auto_out = AutomationAssessmentOutput(
        assessments=[
            AutomationAssessmentItem(
                tc_id="TC-001",
                automation_feasibility="AUTOMATABLE",
                recommended_test_layer="API_LEVEL",
                automation_priority="High",
                feasibility_reason="Pure amount boundary.",
            ),
            AutomationAssessmentItem(
                tc_id="TC-002",
                automation_feasibility="PARTIALLY_AUTOMATABLE",
                recommended_test_layer="HYBRID_API_UI",
                automation_priority="High",
                feasibility_reason="Requires OTP mock.",
            ),
        ]
    )
    ok, run = orch.submit_web_bridge_response(run_id, _wrap_json(auto_out))
    assert ok is True
    assert run["status"] == RunStatus.COMPLETED.value
    assert run["current_step"] == WorkflowStep.STEP_10_COVERAGE_AND_EXPORT.value

