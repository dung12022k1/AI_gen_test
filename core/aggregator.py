"""ORCH-03: Deterministic Maker-Checker Conflict & Diff Aggregator + Delta Merger."""

from __future__ import annotations

from copy import deepcopy
from typing import Any

from core.schemas import (
    ActionableFixTicket,
    ApprovedReqBaseline,
    ChangeHistoryEntry,
    ClarificationQuestion,
    DocumentSnapshot,
    ReqReviewFinding,
    RequirementAnalysisOutput,
    RequirementReviewAuditOutput,
    ResolvedGapItem,
    TCReviewFinding,
    TestCase,
    TestCaseDeltaOutput,
    TestCaseReviewAuditOutput,
    TestScenario,
    UserClarificationItem,
    UserClarificationSnapshot,
    VerificationSummary,
)
from core.verifier import EvidenceVerifier


STRUCTURAL_DEFECT_TYPES_ALLOWING_TC_ONLY = {
    "DUPLICATE_PAIR",
    "UNEXECUTABLE_STEPS",
    "MISSING_COVERAGE_MAPPING",
    "INVENTED_FLOW",
    "UNGROUNDED_STEP",
    "HALLUCINATED_EXPECTATION",
}


def build_gate1_gaps_and_defects(
    *,
    doc_snapshot: DocumentSnapshot,
    req_analysis: RequirementAnalysisOutput,
    req_audit: RequirementReviewAuditOutput,
    verifier: EvidenceVerifier,
) -> tuple[
    list[ResolvedGapItem],
    list[ClarificationQuestion],
    list[ReqReviewFinding],
    list[str],
    VerificationSummary,
    VerificationSummary,
]:
    """Verify Agent 01 & Agent 03 citations and aggregate SPEC_GAP, ClarificationQuestions, and AGENT_DEFECT items."""
    v_a1 = verifier.verify_requirement_analysis(doc_snapshot, req_analysis)
    v_a3 = verifier.verify_req_review_audit(doc_snapshot, req_audit)

    unverified_notes: list[str] = []
    for res in v_a1.results:
        if res.status == "UNVERIFIED_CLAIM":
            unverified_notes.append(
                f"[Agent 01] {res.entity_path} -> [{res.anchor_id}] {res.reason}"
            )

    gaps: list[ResolvedGapItem] = []
    for g in req_analysis.ambiguities_and_gaps:
        gaps.append(
            ResolvedGapItem(
                gap_id=g.gap_id,
                origin="AGENT_01",
                severity=g.severity,
                issue_type=g.issue_type,
                description=g.description,
                question_for_ba_po=g.question_for_ba_po,
                evidence=g.evidence,
            )
        )

    clarifications_by_id: dict[str, ClarificationQuestion] = {}
    for cq in req_analysis.clarification_questions:
        clarifications_by_id[cq.question_id] = cq
    for cq in req_audit.clarification_questions:
        clarifications_by_id.setdefault(cq.question_id, cq)
    for xd in req_analysis.cross_document_findings:
        qid = f"Q-{xd.finding_id}"
        if qid not in clarifications_by_id:
            clarifications_by_id[qid] = ClarificationQuestion(
                question_id=qid,
                related_req_id=None,
                missing_info_type="AMBIGUOUS_SPEC",
                question_for_user=f"[{xd.comparison_pair} | {xd.issue_type}] {xd.question_for_user}",
                impact_if_unanswered=xd.description,
                evidence=[*xd.source_a_evidence, *xd.source_b_evidence],
            )

    known_a1_ids = (
        {r.requirement_id for r in req_analysis.requirements}
        | {f.flow_id for f in req_analysis.functional_flows}
        | {b.rule_id for b in req_analysis.business_rules}
        | {v.val_id for v in req_analysis.validation_rules}
    )

    valid_agent_defects: list[ReqReviewFinding] = []
    block_map = doc_snapshot.block_map()

    for finding in req_audit.findings:
        ev_checks = [
            verifier.verify_citation(c, block_map, f"{finding.finding_id}.evidence[{i}]")
            for i, c in enumerate(finding.evidence)
        ]
        has_verified_evidence = any(chk.status == "VERIFIED" for chk in ev_checks)

        if finding.defect_origin == "SPEC_GAP":
            gaps.append(
                ResolvedGapItem(
                    gap_id=finding.finding_id,
                    origin="AGENT_03",
                    severity=finding.severity,
                    issue_type=finding.finding_type,
                    description=finding.description,
                    question_for_ba_po=finding.question_for_ba_po or f"Clarify specification: {finding.description}",
                    evidence=finding.evidence,
                )
            )
            continue

        # AGENT_DEFECT: accept if verified SRS evidence OR valid HALLUCINATED_RULE targeting an Agent 01 ID
        is_valid_hallucination_catch = (
            finding.finding_type == "HALLUCINATED_RULE"
            and finding.target_id in known_a1_ids
        )
        if has_verified_evidence or is_valid_hallucination_catch:
            valid_agent_defects.append(finding)
        else:
            unverified_notes.append(
                f"[Agent 03 UNVERIFIED_CLAIM] {finding.finding_id} ({finding.finding_type}) dropped: no valid SRS evidence."
            )

    return (
        gaps,
        list(clarifications_by_id.values()),
        valid_agent_defects,
        unverified_notes,
        v_a1,
        v_a3,
    )


def lock_approved_baseline(
    *,
    req_analysis: RequirementAnalysisOutput,
    gaps: list[ResolvedGapItem],
    clarification_questions: list[ClarificationQuestion] | None = None,
    agent_defects: list[ReqReviewFinding],
    unverified_notes: list[str],
    user_resolutions: dict[str, dict[str, Any]] | None = None,
    user_clarification_inputs: dict[str, dict[str, Any]] | None = None,
) -> tuple[ApprovedReqBaseline, UserClarificationSnapshot]:
    """Apply Gate 1 HITL decisions, emit [USER-ANS-xxx] anchors, and lock ApprovedReqBaseline."""
    res_map = user_resolutions or {}
    final_gaps: list[ResolvedGapItem] = []

    for gap in gaps:
        updated = gap.model_copy(deep=True)
        if gap.gap_id in res_map:
            entry = res_map[gap.gap_id]
            answer = str(entry.get("answer", "")).strip()
            status = str(entry.get("status", "ANSWERED" if answer else "WAIVED")).upper()
            if status not in {"OPEN", "ANSWERED", "DEFERRED", "WAIVED"}:
                status = "ANSWERED" if answer else "WAIVED"
            updated.resolution_status = status  # type: ignore[assignment]
            updated.user_resolution = answer
        elif updated.resolution_status == "OPEN":
            updated.resolution_status = "WAIVED"
        final_gaps.append(updated)

    c_questions = list(clarification_questions or [])
    c_inputs = user_clarification_inputs or {}
    user_items: list[UserClarificationItem] = []
    skipped_req_ids: list[str] = []

    ans_counter = 1
    for cq in c_questions:
        entry = c_inputs.get(cq.question_id, {})
        raw_decision = str(entry.get("decision", "")).strip().upper()
        answer_text = str(entry.get("answer", "")).strip()

        if raw_decision in {"ANSWERED", "SKIPPED_BRANCH", "DEFERRED"}:
            decision = raw_decision
        elif answer_text:
            decision = "ANSWERED"
        else:
            decision = "SKIPPED_BRANCH"

        if decision == "SKIPPED_BRANCH" and cq.related_req_id:
            if cq.related_req_id not in skipped_req_ids:
                skipped_req_ids.append(cq.related_req_id)

        user_items.append(
            UserClarificationItem(
                anchor_id=f"USER-ANS-{ans_counter:03d}",
                question_id=cq.question_id,
                related_req_id=cq.related_req_id,
                missing_info_type=cq.missing_info_type,
                question_for_user=cq.question_for_user,
                impact_if_unanswered=cq.impact_if_unanswered,
                decision=decision,  # type: ignore[arg-type]
                user_answer=answer_text,
                evidence=list(cq.evidence),
            )
        )
        ans_counter += 1

    # Also allow Gate 1 gap answers with non-empty text to be cited via USER-ANS-xxx if needed
    for g in final_gaps:
        if g.resolution_status == "ANSWERED" and g.user_resolution.strip():
            user_items.append(
                UserClarificationItem(
                    anchor_id=f"USER-ANS-{ans_counter:03d}",
                    question_id=g.gap_id,
                    related_req_id=None,
                    missing_info_type=g.issue_type,
                    question_for_user=g.question_for_ba_po,
                    impact_if_unanswered=g.description,
                    decision="ANSWERED",
                    user_answer=g.user_resolution,
                    evidence=list(g.evidence),
                )
            )
            ans_counter += 1

    clarification_snapshot = UserClarificationSnapshot(
        items=user_items,
        skipped_req_ids=skipped_req_ids,
    )

    baseline = ApprovedReqBaseline(
        baseline_version="v1.0_approved",
        summary=req_analysis.summary,
        requirements=deepcopy(req_analysis.requirements),
        functional_flows=deepcopy(req_analysis.functional_flows),
        business_rules=deepcopy(req_analysis.business_rules),
        validation_rules=deepcopy(req_analysis.validation_rules),
        resolved_gaps=final_gaps,
        clarification_questions=c_questions,
        user_clarifications=user_items,
        skipped_req_ids=skipped_req_ids,
        reviewer_agent_defects=deepcopy(agent_defects),
        unverified_claims_notes=list(unverified_notes),
        system_design_summary=deepcopy(req_analysis.system_design_summary),
        figma_ui_summary=deepcopy(req_analysis.figma_ui_summary),
        cross_document_findings=deepcopy(req_analysis.cross_document_findings),
    )
    return baseline, clarification_snapshot


def aggregate_tc_fix_tickets(
    *,
    doc_snapshot: DocumentSnapshot,
    tc_audit: TestCaseReviewAuditOutput,
    current_test_cases: list[TestCase],
    verifier: EvidenceVerifier,
    ticket_prefix_num: int = 1,
    baseline: ApprovedReqBaseline | None = None,
    user_clarifications: UserClarificationSnapshot | None = None,
) -> tuple[list[ActionableFixTicket], list[ResolvedGapItem], list[str], VerificationSummary]:
    """Filter Agent 04 findings + ORCH-02 grounding checks into ActionableFixTickets and new SPEC_GAPs."""
    v_summary = verifier.verify_tc_review_audit(doc_snapshot, tc_audit, user_clarifications)
    existing_tc_ids = {tc.test_case_id for tc in current_test_cases}

    tickets: list[ActionableFixTicket] = []
    new_gaps: list[ResolvedGapItem] = []
    unverified_notes: list[str] = []

    next_num = ticket_prefix_num
    flagged_tc_ids_by_agent04: set[str] = set()

    for finding in tc_audit.findings:
        if finding.defect_origin == "SPEC_GAP":
            new_gaps.append(
                ResolvedGapItem(
                    gap_id=finding.finding_id,
                    origin="AGENT_03",
                    severity=finding.severity,
                    issue_type=finding.finding_type,
                    description=finding.description,
                    question_for_ba_po=finding.recommended_action,
                    evidence=finding.evidence,
                    resolution_status="OPEN",
                )
            )
            continue

        checks = verifier.verify_finding_citations(doc_snapshot, finding, user_clarifications)
        has_citations = len(checks) > 0
        all_verified = has_citations and all(c.status == "VERIFIED" for c in checks)
        any_verified = any(c.status == "VERIFIED" for c in checks)

        targets_real_tc = any(tc_id in existing_tc_ids for tc_id in finding.affected_test_case_ids)
        structural_tc_defect = (
            finding.finding_type in STRUCTURAL_DEFECT_TYPES_ALLOWING_TC_ONLY
            and targets_real_tc
            and (not has_citations or any_verified)
        )

        if has_citations and not any_verified:
            unverified_notes.append(
                f"[Agent 04 UNVERIFIED_CLAIM] Finding {finding.finding_id} ({finding.finding_type}) rejected: citation failed ORCH-02."
            )
            continue

        if not has_citations and not structural_tc_defect:
            unverified_notes.append(
                f"[Agent 04 UNVERIFIED_CLAIM] Finding {finding.finding_id} ({finding.finding_type}) rejected: missing SRS evidence."
            )
            continue

        flagged_tc_ids_by_agent04.update(finding.affected_test_case_ids)
        tickets.append(
            ActionableFixTicket(
                ticket_id=f"TKT-{next_num:03d}",
                source_finding_id=finding.finding_id,
                finding_type=finding.finding_type,
                severity=finding.severity,
                affected_test_case_ids=list(finding.affected_test_case_ids),
                affected_requirement_id=finding.affected_requirement_id,
                instruction=f"{finding.description} | Action: {finding.recommended_action}",
                evidence=list(finding.evidence),
                evidence_verified=all_verified or structural_tc_defect,
                status="OPEN",
            )
        )
        next_num += 1

    # Also enforce deterministic ORCH-02 Zero-Flow-Invention checks (skipped branches / invented mobile flows / bad evidence)
    if baseline is not None:
        violations = verifier.detect_ungrounded_or_skipped_test_cases(
            test_cases=current_test_cases,
            snapshot=doc_snapshot,
            baseline=baseline,
            user_clarifications=user_clarifications,
        )
        for v in violations:
            tc_id = v["test_case_id"]
            if tc_id in flagged_tc_ids_by_agent04:
                continue
            tickets.append(
                ActionableFixTicket(
                    ticket_id=f"TKT-{next_num:03d}",
                    source_finding_id=f"ORCH02-{v['reason_code']}-{tc_id}",
                    finding_type="INVENTED_FLOW" if v["reason_code"] in {"INVENTED_FLOW", "SKIPPED_BRANCH_GENERATED"} else "UNGROUNDED_STEP",
                    severity="HIGH",
                    affected_test_case_ids=[tc_id],
                    instruction=(
                        f"{v['detail']} | Action: Remove fabricated/skipped-branch Test Case {tc_id} "
                        "or cite valid [SRS-...] / [USER-ANS-...] evidence."
                    ),
                    evidence=[],
                    evidence_verified=True,
                    status="OPEN",
                )
            )
            next_num += 1

    for cq in tc_audit.clarification_questions:
        new_gaps.append(
            ResolvedGapItem(
                gap_id=cq.question_id,
                origin="AGENT_03",
                severity="MEDIUM",
                issue_type=cq.missing_info_type,
                description=cq.impact_if_unanswered,
                question_for_ba_po=cq.question_for_user,
                evidence=cq.evidence,
                resolution_status="OPEN",
            )
        )

    return tickets, new_gaps, unverified_notes, v_summary


def apply_delta_revision(
    *,
    run_id: str,
    round_num: int,
    current_scenarios: list[TestScenario],
    current_test_cases: list[TestCase],
    delta: TestCaseDeltaOutput,
    tickets: list[ActionableFixTicket],
    doc_snapshot: DocumentSnapshot,
    verifier: EvidenceVerifier,
    user_clarifications: UserClarificationSnapshot | None = None,
) -> tuple[
    list[TestScenario],
    list[TestCase],
    list[ActionableFixTicket],
    list[ChangeHistoryEntry],
    VerificationSummary,
]:
    """Deterministically apply Step 8 Delta Revision changes and build Change_History."""
    v_delta = verifier.verify_test_case_delta(doc_snapshot, delta, user_clarifications)
    history: list[ChangeHistoryEntry] = []

    scenarios_by_id = {s.test_scenario_id: s.model_copy(deep=True) for s in current_scenarios}
    for ts in delta.added_scenarios:
        if ts.test_scenario_id not in scenarios_by_id:
            scenarios_by_id[ts.test_scenario_id] = ts.model_copy(deep=True)
            history.append(
                ChangeHistoryEntry(
                    run_id=run_id,
                    round_num=round_num,
                    step_name="STEP_8_DELTA_REVISION",
                    entity_type="TEST_SCENARIO",
                    entity_id=ts.test_scenario_id,
                    action="ADDED",
                    summary=f"Added scenario '{ts.title}' for {ts.requirement_id}",
                    actor="Agent 02",
                )
            )

    cases_by_id: dict[str, TestCase] = {
        tc.test_case_id: tc.model_copy(deep=True) for tc in current_test_cases
    }

    for tc_id in delta.removed_test_case_ids:
        if tc_id in cases_by_id:
            del cases_by_id[tc_id]
            history.append(
                ChangeHistoryEntry(
                    run_id=run_id,
                    round_num=round_num,
                    step_name="STEP_8_DELTA_REVISION",
                    entity_type="TEST_CASE",
                    entity_id=tc_id,
                    action="REMOVED",
                    summary=f"Removed duplicate/obsolete test case {tc_id}",
                    actor="Agent 02",
                )
            )

    for updated_tc in delta.updated_test_cases:
        tc_copy = updated_tc.model_copy(deep=True)
        tc_copy.review_status = "UPDATED"
        cases_by_id[tc_copy.test_case_id] = tc_copy
        history.append(
            ChangeHistoryEntry(
                run_id=run_id,
                round_num=round_num,
                step_name="STEP_8_DELTA_REVISION",
                entity_type="TEST_CASE",
                entity_id=tc_copy.test_case_id,
                action="MODIFIED",
                summary=f"Updated {tc_copy.test_case_id} in Delta Round {round_num}",
                actor="Agent 02",
            )
        )

    for added_tc in delta.added_test_cases:
        tc_copy = added_tc.model_copy(deep=True)
        tc_copy.review_status = "UPDATED"
        cases_by_id[tc_copy.test_case_id] = tc_copy
        history.append(
            ChangeHistoryEntry(
                run_id=run_id,
                round_num=round_num,
                step_name="STEP_8_DELTA_REVISION",
                entity_type="TEST_CASE",
                entity_id=tc_copy.test_case_id,
                action="ADDED",
                summary=f"Added new test case {tc_copy.test_case_id} for {tc_copy.requirement_id}",
                actor="Agent 02",
            )
        )

    # Update ticket statuses based on change_notes + addressed_ticket_ids
    note_by_ticket = {n.ticket_id: n for n in delta.change_notes}
    addressed_set = set(delta.addressed_ticket_ids)
    updated_tickets: list[ActionableFixTicket] = []

    for tkt in tickets:
        t_copy = tkt.model_copy(deep=True)
        note = note_by_ticket.get(tkt.ticket_id)
        if note:
            if note.action == "DISPUTED":
                t_copy.status = "DISPUTED"
            else:
                t_copy.status = "RESOLVED"
            history.append(
                ChangeHistoryEntry(
                    run_id=run_id,
                    round_num=round_num,
                    step_name="STEP_8_DELTA_REVISION",
                    entity_type="TICKET",
                    entity_id=tkt.ticket_id,
                    action=note.action,
                    summary=note.rationale,
                    ticket_id=tkt.ticket_id,
                    actor="Agent 02",
                )
            )
        elif tkt.ticket_id in addressed_set and t_copy.status == "OPEN":
            t_copy.status = "RESOLVED"
        updated_tickets.append(t_copy)

    return (
        list(scenarios_by_id.values()),
        list(cases_by_id.values()),
        updated_tickets,
        history,
        v_delta,
    )
