"""Deterministic Python guardrails and statistics for Agent 05 Mobile Automation Feasibility."""

from __future__ import annotations

from collections import Counter
import re
from typing import Any

from core.schemas import (
    ApprovedReqBaseline,
    AutomationAssessmentItem,
    AutomationAssessmentOutput,
    AutomationSummaryMetrics,
    DocumentSnapshot,
    MobileTechnicalContext,
    TestCase,
    UserClarificationSnapshot,
)


FEASIBILITY_LEVELS = (
    "AUTOMATABLE",
    "PARTIALLY_AUTOMATABLE",
    "MANUAL_ONLY",
    "NEEDS_TECH_CLARIFICATION",
)

LAYER_LEVELS = (
    "MOBILE_UI",
    "API_LEVEL",
    "HYBRID_API_UI",
    "MANUAL",
)

BLOCKED_REVIEW_STATUSES = {
    "NEEDS_QA_DECISION",
    "REJECTED_DUPLICATE",
    "REJECTED_INVENTED",
}

# Patterns detecting concrete technical IDs / XPaths / API paths that should not be invented
CONCRETE_TECH_ID_PATTERNS = (
    re.compile(r"\b[a-z][a-z0-9_]*(?:\.[a-z0-9_]+)+:id/[A-Za-z0-9_]+\b"),
    re.compile(r"//(?:android\.widget|XCUIElementType|\*)\[[^\]]+\]"),
    re.compile(r"(?<![A-Za-z0-9:/])/(?:api|v\d+)/[A-Za-z0-9_./{}-]+"),
)


def _build_grounding_corpus(
    *,
    doc_snapshot: DocumentSnapshot,
    baseline: ApprovedReqBaseline,
    test_cases: list[TestCase],
    mobile_context: MobileTechnicalContext,
    user_clarifications: UserClarificationSnapshot | None,
) -> str:
    """Build lowercase reference corpus of all authentic identifiers provided to Agent 05."""
    parts = [
        doc_snapshot.to_anchored_text(),
        baseline.model_dump_json(),
        mobile_context.model_dump_json(),
    ]
    if user_clarifications is not None:
        parts.append(user_clarifications.to_anchored_text())
    for tc in test_cases:
        parts.append(tc.model_dump_json())
    return "\n".join(parts).lower()


def _find_ungrounded_tech_tokens(text: str, corpus: str) -> list[str]:
    """Return concrete technical locators/endpoints mentioned in text but absent from corpus."""
    found: list[str] = []
    for pat in CONCRETE_TECH_ID_PATTERNS:
        for match in pat.findall(text):
            token = str(match).strip().lower()
            if token and token not in corpus:
                found.append(str(match).strip())
    return found


def enforce_automation_rules(
    *,
    raw_output: AutomationAssessmentOutput,
    test_cases: list[TestCase],
    doc_snapshot: DocumentSnapshot,
    baseline: ApprovedReqBaseline,
    mobile_context: MobileTechnicalContext | None = None,
    user_clarifications: UserClarificationSnapshot | None = None,
) -> tuple[list[AutomationAssessmentItem], AutomationSummaryMetrics]:
    """Validate and enforce hard Python rules on Agent 05 Mobile Automation assessments."""
    ctx = mobile_context or MobileTechnicalContext()
    corpus = _build_grounding_corpus(
        doc_snapshot=doc_snapshot,
        baseline=baseline,
        test_cases=test_cases,
        mobile_context=ctx,
        user_clarifications=user_clarifications,
    )

    tc_by_id = {tc.test_case_id: tc for tc in test_cases}
    raw_by_id: dict[str, AutomationAssessmentItem] = {}
    overrides: list[str] = []

    for item in raw_output.assessments:
        if item.tc_id not in tc_by_id:
            overrides.append(
                f"Ignored assessment for unknown tc_id '{item.tc_id}'."
            )
            continue
        raw_by_id[item.tc_id] = item.model_copy(deep=True)

    final_items: list[AutomationAssessmentItem] = []
    for tc in test_cases:
        item = raw_by_id.get(tc.test_case_id)
        if item is None:
            overrides.append(
                f"Missing Agent 05 assessment for {tc.test_case_id}; defaulted to NEEDS_TECH_CLARIFICATION."
            )
            item = AutomationAssessmentItem(
                tc_id=tc.test_case_id,
                automation_feasibility="NEEDS_TECH_CLARIFICATION",
                recommended_test_layer="MANUAL",
                automation_priority="N/A",
                feasibility_reason="Agent 05 did not return an assessment for this Test Case.",
                prerequisites_or_blockers=["Cần đánh giá kỹ thuật bổ sung cho Test Case này."],
                clarification_needed_for_auto="Cần xác nhận khả năng automation cho Test Case bị thiếu đánh giá.",
            )

        # Rule 1: Unresolved / Rejected Test Cases cannot be marked AUTOMATABLE
        if tc.review_status in BLOCKED_REVIEW_STATUSES:
            if item.automation_feasibility != "NEEDS_TECH_CLARIFICATION":
                overrides.append(
                    f"{tc.test_case_id} has review_status={tc.review_status}; "
                    f"overrode {item.automation_feasibility} -> NEEDS_TECH_CLARIFICATION."
                )
            item.automation_feasibility = "NEEDS_TECH_CLARIFICATION"
            item.recommended_test_layer = "MANUAL"
            item.automation_priority = "N/A"
            note = f"Bị chặn auto bởi review_status={tc.review_status}."
            if note not in item.feasibility_reason:
                item.feasibility_reason = f"{note} {item.feasibility_reason}".strip()

        # Rule 2: Prevent invented locators / API endpoints not in SRS / Baseline / TestCases
        tech_text = " ".join(
            [item.feasibility_reason, " ".join(item.prerequisites_or_blockers)]
        )
        invented_tokens = _find_ungrounded_tech_tokens(tech_text, corpus)
        if invented_tokens:
            overrides.append(
                f"{tc.test_case_id} referenced ungrounded technical locator/endpoint "
                f"{', '.join(invented_tokens)}; forced NEEDS_TECH_CLARIFICATION."
            )
            item.automation_feasibility = "NEEDS_TECH_CLARIFICATION"
            item.clarification_needed_for_auto = (
                f"Xác nhận locator/endpoint thực tế (AI không được tự giả định: {', '.join(invented_tokens)})."
            )
            item.prerequisites_or_blockers.append(
                f"UNVERIFIED_TECH_CLAIM: {', '.join(invented_tokens)}"
            )

        # Rule 3: Missing testID / accessibilityId / resource-id prevents full stable MOBILE_UI auto
        if (
            ctx.has_test_ids == "Không"
            and item.recommended_test_layer == "MOBILE_UI"
            and item.automation_feasibility == "AUTOMATABLE"
        ):
            overrides.append(
                f"{tc.test_case_id} targets MOBILE_UI while has_test_ids='Không'; "
                "downgraded AUTOMATABLE -> PARTIALLY_AUTOMATABLE."
            )
            item.automation_feasibility = "PARTIALLY_AUTOMATABLE"
            blocker = "App chưa có testID / accessibilityId / resource-id ổn định."
            if blocker not in item.prerequisites_or_blockers:
                item.prerequisites_or_blockers.append(blocker)
            if not item.clarification_needed_for_auto:
                item.clarification_needed_for_auto = "Dev có thể bổ sung testID/accessibilityId cho các control trên màn hình này không?"

        # Rule 4: MANUAL_ONLY aligns with MANUAL layer
        if item.automation_feasibility == "MANUAL_ONLY" and item.recommended_test_layer != "MANUAL":
            overrides.append(
                f"{tc.test_case_id} is MANUAL_ONLY; normalized layer {item.recommended_test_layer} -> MANUAL."
            )
            item.recommended_test_layer = "MANUAL"

        final_items.append(item)

    metrics = calculate_automation_summary(
        test_cases=test_cases,
        assessments=final_items,
        overrides=overrides,
    )
    return final_items, metrics


def _breakdown_rates(
    pairs: list[tuple[str, str]],
) -> dict[str, dict[str, Any]]:
    """Compute per-group automation counts and percentages cleanly in pure Python."""
    grouped: dict[str, Counter[str]] = {}
    for group_key, feasibility in pairs:
        grouped.setdefault(group_key, Counter())[feasibility] += 1

    out: dict[str, dict[str, Any]] = {}
    for group_key, cnt in sorted(grouped.items()):
        total = sum(cnt.values())
        auto_cnt = cnt.get("AUTOMATABLE", 0)
        partial_cnt = cnt.get("PARTIALLY_AUTOMATABLE", 0)
        manual_cnt = cnt.get("MANUAL_ONLY", 0)
        clarify_cnt = cnt.get("NEEDS_TECH_CLARIFICATION", 0)
        out[group_key] = {
            "total": total,
            "automatable": auto_cnt,
            "partially_automatable": partial_cnt,
            "manual_only": manual_cnt,
            "needs_tech_clarification": clarify_cnt,
            "automatable_pct": round((auto_cnt / total) * 100.0, 2) if total else 0.0,
            "auto_or_partial_pct": round(((auto_cnt + partial_cnt) / total) * 100.0, 2) if total else 0.0,
        }
    return out


def calculate_automation_summary(
    *,
    test_cases: list[TestCase],
    assessments: list[AutomationAssessmentItem],
    overrides: list[str] | None = None,
) -> AutomationSummaryMetrics:
    """Compute deterministic Automation Feasibility KPIs by Priority and Test Type."""
    tc_by_id = {tc.test_case_id: tc for tc in test_cases}
    feas_counter = Counter(a.automation_feasibility for a in assessments)
    layer_counter = Counter(a.recommended_test_layer for a in assessments)

    counts_by_feas = {lvl: feas_counter.get(lvl, 0) for lvl in FEASIBILITY_LEVELS}
    counts_by_layer = {lyr: layer_counter.get(lyr, 0) for lyr in LAYER_LEVELS}

    priority_pairs: list[tuple[str, str]] = []
    type_pairs: list[tuple[str, str]] = []
    for a in assessments:
        tc = tc_by_id.get(a.tc_id)
        if tc is None:
            continue
        priority_pairs.append((tc.priority, a.automation_feasibility))
        type_pairs.append((tc.test_type, a.automation_feasibility))

    return AutomationSummaryMetrics(
        total_assessed=len(assessments),
        counts_by_feasibility=counts_by_feas,
        counts_by_layer=counts_by_layer,
        automatable_rate_by_priority=_breakdown_rates(priority_pairs),
        automatable_rate_by_test_type=_breakdown_rates(type_pairs),
        rule_overrides_applied=list(overrides or []),
    )
