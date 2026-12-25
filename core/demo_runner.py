"""Self-contained deterministic Demo completion function for previewing the full 10-step pipeline without an API key."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

from core.schemas import (
    AmbiguityGap,
    AutomationAssessmentItem,
    AutomationAssessmentOutput,
    BlindChecklistItem,
    BlindTestCondition,
    BusinessRule,
    ClarificationQuestion,
    EvidenceCitation,
    FunctionalFlow,
    RequirementAnalysisOutput,
    RequirementItem,
    RequirementReviewAuditOutput,
    RequirementReviewBlindOutput,
    TestCase,
    TestCaseDesignOutput,
    TestCaseReviewAuditOutput,
    TestCaseReviewBlindOutput,
    TestScenario,
    ValidationRule,
)


def _wrap(model: Any) -> SimpleNamespace:
    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=f"```json\n{model.model_dump_json(indent=2)}\n```"))]
    )


def sample_demo_completion(**kwargs: Any) -> SimpleNamespace:
    """Simulated deterministic LLM responder ONLY for the UI Demo button using samples/sample_srs.txt."""
    user_msg = str(kwargs["messages"][-1]["content"])

    if "Bước 2 - Requirement Analysis" in user_msg:
        out = RequirementAnalysisOutput(
            summary="SmartPay Mobile Wallet (Android/iOS): Instant Transfer, OTP, eKYC CCCD/Liveness, and under-specified network disconnect.",
            requirements=[
                RequirementItem(
                    requirement_id="REQ-001",
                    title="Recipient Phone Client Validation",
                    description="Recipient Phone Number must be exactly 10 numeric digits starting with '0'; invalid shows 'Invalid phone number format'.",
                    category="Validation",
                    related_flow_ids=["FLOW-01"],
                    related_rule_ids=["VAL-01"],
                    evidence=[EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="must be exactly 10 numeric digits starting with '0'")],
                ),
                RequirementItem(
                    requirement_id="REQ-002",
                    title="Transfer Amount Limits & Error Code",
                    description="Minimum 10,000 VND and maximum 20,000,000 VND per transaction; out of range returns ERR_INVALID_AMOUNT.",
                    category="BusinessRule",
                    related_flow_ids=["FLOW-01"],
                    related_rule_ids=["BR-01"],
                    evidence=[EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="minimum 10,000 VND and maximum 20,000,000 VND per transaction")],
                ),
                RequirementItem(
                    requirement_id="REQ-003",
                    title="OTP Verification for Transfers >= 100,000 VND",
                    description="6-digit numeric SMS OTP valid 120s; 3 consecutive wrong attempts cancel transaction and lock transfers 15 minutes.",
                    category="Security",
                    related_flow_ids=["FLOW-01"],
                    related_rule_ids=["BR-02"],
                    evidence=[EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="6-digit numeric OTP sent via SMS (valid for 120 seconds")],
                ),
                RequirementItem(
                    requirement_id="REQ-004",
                    title="eKYC Chip CCCD NFC & 3D Liveness Scan",
                    description="Align chip CCCD at rear camera, tap NFC scan, and complete 3D facial liveness within 5s to reach VERIFIED.",
                    category="Functional",
                    related_flow_ids=["FLOW-02"],
                    evidence=[EvidenceCitation(anchor_id="SRS-P01-B004", quoted_text="3D facial liveness scan within 5 seconds")],
                ),
                RequirementItem(
                    requirement_id="REQ-005",
                    title="Network Disconnection During Confirm Transfer",
                    description="Handle network connectivity loss right after user taps Confirm Transfer.",
                    category="Functional",
                    evidence=[EvidenceCitation(anchor_id="SRS-P01-B005", quoted_text="loses network connectivity right after the user taps \"Confirm Transfer\"")],
                ),
            ],
            functional_flows=[
                FunctionalFlow(
                    flow_id="FLOW-01",
                    title="Instant Wallet Transfer",
                    actor="Registered Mobile User",
                    preconditions=["User on Transfer screen"],
                    steps=["Enter Recipient Phone Number", "Enter Transfer Amount", "Tap Confirm Transfer", "Enter 6-digit OTP if >= 100,000 VND"],
                    evidence=[EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="On the Transfer screen, user enters Recipient Phone Number")],
                ),
                FunctionalFlow(
                    flow_id="FLOW-02",
                    title="eKYC Identity Verification",
                    actor="Registered Mobile User",
                    preconditions=["User opens eKYC screen"],
                    steps=["Align chip CCCD in front of rear camera", "Tap NFC scan", "Complete real-time 3D facial liveness scan within 5 seconds"],
                    postconditions=["Wallet KYC status updates to VERIFIED"],
                    evidence=[EvidenceCitation(anchor_id="SRS-P01-B004", quoted_text="opens the eKYC screen and aligns the chip-based citizen ID card")],
                ),
            ],
            business_rules=[
                BusinessRule(
                    rule_id="BR-01",
                    description="Per-transaction transfer amount boundaries",
                    condition="Transfer submitted",
                    outcome="10,000 <= amount <= 20,000,000 else ERR_INVALID_AMOUNT",
                    evidence=[EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="return error code ERR_INVALID_AMOUNT")],
                ),
                BusinessRule(
                    rule_id="BR-02",
                    description="OTP requirement and retry lockout",
                    condition="amount >= 100,000 VND",
                    outcome="Require 6-digit OTP (120s); 3 wrong tries lock 15 minutes",
                    evidence=[EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="3 consecutive wrong attempts cancel the transaction and lock transfers for 15 minutes")],
                ),
            ],
            validation_rules=[
                ValidationRule(
                    val_id="VAL-01",
                    field_name="Recipient Phone Number",
                    constraint="Exactly 10 numeric digits starting with '0'",
                    error_handling="Display inline error \"Invalid phone number format\"",
                    evidence=[EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="display inline error \"Invalid phone number format\"")],
                ),
            ],
            ambiguities_and_gaps=[
                AmbiguityGap(
                    gap_id="GAP-01",
                    severity="HIGH",
                    issue_type="MISSING_INFO",
                    description="Network disconnection UI popup, offline banner text, and idempotency behavior are undefined.",
                    question_for_ba_po="Khi mất mạng ngay sau khi bấm Confirm Transfer, app hiển thị thông báo gì và có giữ trạng thái idempotent không?",
                    evidence=[EvidenceCitation(anchor_id="SRS-P01-B005", quoted_text="Exact retry popup, offline banner text, and idempotency status are NOT yet specified")],
                )
            ],
            clarification_questions=[
                ClarificationQuestion(
                    question_id="Q-001",
                    related_req_id="REQ-005",
                    missing_info_type="MISSING_MOBILE_BEHAVIOR",
                    question_for_user="Khi mất mạng ngay lúc bấm Confirm Transfer, màn hình hiển thị popup gì và nút Retry hoạt động thế nào?",
                    impact_if_unanswered="Cấm tự đoán UI mất mạng — cần trả lời hoặc bỏ qua nhánh REQ-005.",
                    evidence=[EvidenceCitation(anchor_id="SRS-P01-B005", quoted_text="Exact retry popup, offline banner text, and idempotency status are NOT yet specified")],
                )
            ],
        )
        return _wrap(out)

    if "Bước 3A - Blind Review" in user_msg:
        return _wrap(
            RequirementReviewBlindOutput(
                independent_checklist=[
                    BlindChecklistItem(
                        item_id="CHK-01",
                        category="VALIDATION_RULE",
                        summary="Phone 10 digits starting with 0",
                        expected_elements=["Invalid phone number format"],
                        evidence=[EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="Invalid phone number format")],
                    ),
                    BlindChecklistItem(
                        item_id="CHK-02",
                        category="BUSINESS_RULE",
                        summary="Amount min 10,000 max 20,000,000",
                        expected_elements=["ERR_INVALID_AMOUNT"],
                        evidence=[EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="ERR_INVALID_AMOUNT")],
                    ),
                ]
            )
        )

    if "Bước 3B - Audit Review" in user_msg:
        return _wrap(RequirementReviewAuditOutput(overall_assessment="PASS", findings=[]))

    if "Bước 5" in user_msg:
        all_scenarios = [
            TestScenario(
                test_scenario_id="TS-001",
                requirement_id="REQ-001",
                title="Recipient Phone Validation (EP/Negative)",
                category="Validation",
                istqb_technique="Equivalence Partitioning",
                description="Verify client validation for 10-digit phone starting with 0",
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="Invalid phone number format")],
            ),
            TestScenario(
                test_scenario_id="TS-002",
                requirement_id="REQ-002",
                title="Amount Boundary Value Analysis",
                category="Boundary",
                istqb_technique="Boundary Value Analysis",
                description="Verify min 10,000 and max 20,000,000 VND boundaries",
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="minimum 10,000 VND and maximum 20,000,000 VND")],
            ),
            TestScenario(
                test_scenario_id="TS-003",
                requirement_id="REQ-003",
                title="OTP & Lockout Rules",
                category="Functional",
                istqb_technique="State Transition",
                description="Verify OTP required >= 100,000 VND and 3x lock 15 min",
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="lock transfers for 15 minutes")],
            ),
            TestScenario(
                test_scenario_id="TS-004",
                requirement_id="REQ-004",
                title="eKYC CCCD NFC & 3D Liveness",
                category="Functional",
                istqb_technique="Use Case Testing",
                description="Verify chip CCCD scan + 5s 3D liveness",
                evidence=[EvidenceCitation(anchor_id="SRS-P01-B004", quoted_text="wallet KYC status updates to VERIFIED")],
            ),
        ]
        all_cases = [
            TestCase(
                requirement_id="REQ-001",
                requirement_description="Phone must be 10 digits starting with 0.",
                test_scenario_id="TS-001",
                test_case_id="TC-001",
                test_case_description="Invalid phone format (not starting with 0) shows inline error",
                preconditions=["User on Transfer screen"],
                test_steps=["Enter Recipient Phone Number = 1901234567", "Tap Confirm Transfer"],
                test_data={"recipient_phone": "1901234567", "amount": 50000},
                expected_result="Display inline error \"Invalid phone number format\"",
                priority="High",
                test_type="Validation",
                coverage_mapping="REQ-001 -> VAL-01 (Negative)",
                evidence_reference=EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="display inline error \"Invalid phone number format\""),
            ),
            TestCase(
                requirement_id="REQ-001",
                requirement_description="Phone must be 10 digits starting with 0.",
                test_scenario_id="TS-001",
                test_case_id="TC-002",
                test_case_description="Invalid phone length (9 digits) shows inline error",
                preconditions=["User on Transfer screen"],
                test_steps=["Enter Recipient Phone Number = 090123456", "Move focus out / tap Confirm Transfer"],
                test_data={"recipient_phone": "090123456"},
                expected_result="Display inline error \"Invalid phone number format\"",
                priority="High",
                test_type="Boundary",
                coverage_mapping="REQ-001 -> VAL-01 (BVA length-1)",
                evidence_reference=EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="must be exactly 10 numeric digits starting with '0'"),
            ),
            TestCase(
                requirement_id="REQ-002",
                requirement_description="Amount bounds 10,000 - 20,000,000 VND.",
                test_scenario_id="TS-002",
                test_case_id="TC-003",
                test_case_description="Below minimum boundary (9,999 VND) returns ERR_INVALID_AMOUNT",
                preconditions=["User on Transfer screen"],
                test_steps=["Enter valid phone 0901234567 and amount 9999", "Tap Confirm Transfer"],
                test_data={"recipient_phone": "0901234567", "amount": 9999},
                expected_result="System returns error code ERR_INVALID_AMOUNT",
                priority="Critical",
                test_type="Boundary",
                coverage_mapping="REQ-002 -> BR-01 (BVA min-1)",
                evidence_reference=EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="return error code ERR_INVALID_AMOUNT"),
            ),
            TestCase(
                requirement_id="REQ-002",
                requirement_description="Amount bounds 10,000 - 20,000,000 VND.",
                test_scenario_id="TS-002",
                test_case_id="TC-004",
                test_case_description="Above maximum boundary (20,000,001 VND) returns ERR_INVALID_AMOUNT",
                preconditions=["User on Transfer screen"],
                test_steps=["Enter valid phone 0901234567 and amount 20000001", "Tap Confirm Transfer"],
                test_data={"recipient_phone": "0901234567", "amount": 20000001},
                expected_result="System returns error code ERR_INVALID_AMOUNT",
                priority="Critical",
                test_type="Boundary",
                coverage_mapping="REQ-002 -> BR-01 (BVA max+1)",
                evidence_reference=EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="maximum 20,000,000 VND per transaction"),
            ),
            TestCase(
                requirement_id="REQ-003",
                requirement_description="OTP >= 100,000 VND, 120s TTL, 3 wrong attempts lock 15 min.",
                test_scenario_id="TS-003",
                test_case_id="TC-005",
                test_case_description="3 consecutive wrong OTP attempts cancel transfer and lock 15 minutes",
                preconditions=["Transfer >= 100,000 VND submitted", "6-digit SMS OTP sent"],
                test_steps=["Submit wrong OTP attempt 1", "Submit wrong OTP attempt 2", "Submit wrong OTP attempt 3"],
                test_data={"amount": 100000, "otp": "000000"},
                expected_result="Transaction is cancelled and transfer feature is locked for 15 minutes",
                priority="Critical",
                test_type="Negative",
                coverage_mapping="REQ-003 -> BR-02 (Retry lock)",
                evidence_reference=EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="3 consecutive wrong attempts cancel the transaction and lock transfers for 15 minutes"),
            ),
            TestCase(
                requirement_id="REQ-004",
                requirement_description="eKYC CCCD NFC + 3D facial liveness in 5 seconds.",
                test_scenario_id="TS-004",
                test_case_id="TC-006",
                test_case_description="Complete chip CCCD NFC scan & real-time 3D facial liveness within 5s",
                preconditions=["User opens eKYC screen", "Physical chip CCCD ready"],
                test_steps=["Align chip CCCD in front of rear camera", "Tap NFC scan", "Complete real-time 3D facial liveness scan within 5 seconds"],
                test_data={"liveness_timeout_sec": 5},
                expected_result="Wallet KYC status updates to VERIFIED",
                priority="High",
                test_type="Functional",
                coverage_mapping="REQ-004 -> FLOW-02",
                evidence_reference=EvidenceCitation(anchor_id="SRS-P01-B004", quoted_text="wallet KYC status updates to VERIFIED"),
            ),
        ]

        # Respect TARGET BATCH REQUIREMENTS if multi-batch is active
        target_reqs = {
            r for r in ("REQ-001", "REQ-002", "REQ-003", "REQ-004", "REQ-005")
            if f'"{r}"' in user_msg
        }
        if "TARGET BATCH REQUIREMENTS" in user_msg and target_reqs:
            # Extract requirement_ids JSON list specifically if present
            import json as _json
            marker = "### TARGET BATCH REQUIREMENTS"
            idx = user_msg.find(marker)
            if idx != -1:
                section_chunk = user_msg[idx : idx + 2000]
                batch_reqs = {r for r in ("REQ-001", "REQ-002", "REQ-003", "REQ-004", "REQ-005") if f'"{r}"' in section_chunk.split("### ")[1]}
                if batch_reqs:
                    target_reqs = batch_reqs
        else:
            target_reqs = {"REQ-001", "REQ-002", "REQ-003", "REQ-004"}

        # If user answered Q-001 for REQ-005 in Gate 1, include grounded TC citing USER-ANS-001
        if "REQ-005" in target_reqs and "USER-ANS-001" in user_msg:
            import re as _re
            m_ans = _re.search(r"\[USER-ANS-001\][^\n]*?User Answer:\s*(.+)", user_msg)
            ans_quote = m_ans.group(1).strip() if m_ans else "User Answer"
            all_scenarios.append(
                TestScenario(
                    test_scenario_id="TS-005",
                    requirement_id="REQ-005",
                    title="Network Disconnection Handling (User Clarified)",
                    category="Edge Case",
                    istqb_technique="Error Guessing",
                    description="Verify behavior clarified in USER-ANS-001",
                    evidence=[EvidenceCitation(anchor_id="USER-ANS-001", quoted_text=ans_quote)],
                )
            )
            all_cases.append(
                TestCase(
                    requirement_id="REQ-005",
                    requirement_description="Handle network loss after Confirm Transfer.",
                    test_scenario_id="TS-005",
                    test_case_id="TC-007",
                    test_case_description="Network loss during Confirm Transfer follows clarified behavior",
                    preconditions=["User on Transfer screen", "Network disconnects after tapping Confirm Transfer"],
                    test_steps=["Enter valid transfer details", "Disconnect network and tap Confirm Transfer"],
                    test_data={"network": "offline"},
                    expected_result=ans_quote,
                    priority="High",
                    test_type="Edge Case",
                    coverage_mapping="REQ-005 -> USER-ANS-001",
                    evidence_reference=EvidenceCitation(anchor_id="USER-ANS-001", quoted_text=ans_quote),
                )
            )

        sel_scenarios = [s for s in all_scenarios if s.requirement_id in target_reqs]
        sel_cases = [c for c in all_cases if c.requirement_id in target_reqs]
        return _wrap(TestCaseDesignOutput(test_scenarios=sel_scenarios, test_cases=sel_cases))

    if "Bước 6A - Blind Review" in user_msg:
        return _wrap(
            TestCaseReviewBlindOutput(
                expected_conditions=[
                    BlindTestCondition(
                        condition_id="COND-01",
                        requirement_id="REQ-001",
                        istqb_technique="EP",
                        test_type="Validation",
                        expected_behavior="Invalid phone number format shown",
                        evidence=[EvidenceCitation(anchor_id="SRS-P01-B003", quoted_text="Invalid phone number format")],
                    )
                ]
            )
        )

    if "Bước 9.5 - Mobile Automation Feasibility" in user_msg:
        items = []
        mapping = {
            "TC-001": AutomationAssessmentItem(
                tc_id="TC-001",
                automation_feasibility="AUTOMATABLE",
                recommended_test_layer="MOBILE_UI",
                automation_priority="High",
                feasibility_reason="Client-side phone input validation & inline error text are deterministic on Mobile UI.",
                prerequisites_or_blockers=["Xác nhận testID/accessibilityId cho ô nhập số điện thoại nếu app chưa gắn."],
            ),
            "TC-002": AutomationAssessmentItem(
                tc_id="TC-002",
                automation_feasibility="AUTOMATABLE",
                recommended_test_layer="MOBILE_UI",
                automation_priority="High",
                feasibility_reason="Boundary length check on client input field runs reliably via Appium UI.",
            ),
            "TC-003": AutomationAssessmentItem(
                tc_id="TC-003",
                automation_feasibility="AUTOMATABLE",
                recommended_test_layer="API_LEVEL",
                automation_priority="High",
                feasibility_reason="Amount min boundary & ERR_INVALID_AMOUNT validate faster and less flaky at API_LEVEL.",
            ),
            "TC-004": AutomationAssessmentItem(
                tc_id="TC-004",
                automation_feasibility="AUTOMATABLE",
                recommended_test_layer="API_LEVEL",
                automation_priority="High",
                feasibility_reason="Amount max boundary & ERR_INVALID_AMOUNT validate deterministically at API_LEVEL.",
            ),
            "TC-005": AutomationAssessmentItem(
                tc_id="TC-005",
                automation_feasibility="PARTIALLY_AUTOMATABLE",
                recommended_test_layer="HYBRID_API_UI",
                automation_priority="High",
                feasibility_reason="Cần môi trường Staging cho phép reset lock 15 phút và test OTP sai 3 lần.",
                prerequisites_or_blockers=["API reset lock/cooldown hoặc Staging test accounts"],
            ),
            "TC-006": AutomationAssessmentItem(
                tc_id="TC-006",
                automation_feasibility="MANUAL_ONLY",
                recommended_test_layer="MANUAL",
                automation_priority="N/A",
                feasibility_reason="Quét CCCD gắn chip qua NFC vật lý và Liveness khuôn mặt 3D trực tiếp 5s cần thao tác thiết bị thật.",
                prerequisites_or_blockers=["Thẻ CCCD vật lý + người thật kiểm tra liveness"],
            ),
        }
        for tc_id, item in mapping.items():
            if tc_id in user_msg:
                items.append(item)
        return _wrap(AutomationAssessmentOutput(assessments=items))

    if "Bước 6B - Audit Review" in user_msg or "Bước 9 (" in user_msg or "Bước 9 -" in user_msg:
        return _wrap(TestCaseReviewAuditOutput(overall_verdict="APPROVED", findings=[]))

    raise ValueError(f"Demo completion received unexpected prompt: {user_msg[:180]}")
