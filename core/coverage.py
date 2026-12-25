"""ORCH-04: Pure-Python Requirement Traceability Matrix (RTM) & Coverage Calculator."""

from __future__ import annotations

from collections import Counter

from core.schemas import (
    ApprovedReqBaseline,
    CoverageMetrics,
    RTMRow,
    TestCase,
    TestScenario,
)


def calculate_coverage(
    baseline: ApprovedReqBaseline,
    test_scenarios: list[TestScenario],
    test_cases: list[TestCase],
    unverified_claims_count: int = 0,
) -> CoverageMetrics:
    """Compute 100% deterministic requirement coverage and breakdowns without any LLM."""
    req_to_scenarios: dict[str, list[str]] = {}
    req_to_cases: dict[str, list[str]] = {}

    for ts in test_scenarios:
        req_key = ts.requirement_id.strip().upper()
        req_to_scenarios.setdefault(req_key, []).append(ts.test_scenario_id)

    for tc in test_cases:
        req_key = tc.requirement_id.strip().upper()
        req_to_cases.setdefault(req_key, []).append(tc.test_case_id)

    rtm_rows: list[RTMRow] = []
    uncovered_ids: list[str] = []

    for req in baseline.requirements:
        req_key = req.requirement_id.strip().upper()
        linked_ts = req_to_scenarios.get(req_key, [])
        linked_tc = req_to_cases.get(req_key, [])
        covered = len(linked_tc) > 0
        if not covered:
            uncovered_ids.append(req.requirement_id)
        rtm_rows.append(
            RTMRow(
                requirement_id=req.requirement_id,
                title=req.title,
                category=req.category,
                test_scenario_ids=linked_ts,
                test_case_ids=linked_tc,
                is_covered=covered,
            )
        )

    total_reqs = len(baseline.requirements)
    covered_reqs = total_reqs - len(uncovered_ids)
    coverage_pct = round((covered_reqs / total_reqs) * 100.0, 2) if total_reqs > 0 else 0.0

    type_counts = Counter(tc.test_type for tc in test_cases)
    priority_counts = Counter(tc.priority for tc in test_cases)
    status_counts = Counter(tc.review_status for tc in test_cases)

    open_gaps = sum(1 for g in baseline.resolved_gaps if g.resolution_status == "OPEN")
    needs_qa = status_counts.get("NEEDS_QA_DECISION", 0)

    return CoverageMetrics(
        total_requirements=total_reqs,
        covered_requirements=covered_reqs,
        uncovered_requirement_ids=uncovered_ids,
        requirement_coverage_pct=coverage_pct,
        total_scenarios=len(test_scenarios),
        total_test_cases=len(test_cases),
        by_test_type=dict(type_counts),
        by_priority=dict(priority_counts),
        by_review_status=dict(status_counts),
        open_spec_gaps_count=open_gaps,
        unverified_claims_count=unverified_claims_count,
        needs_qa_decision_count=needs_qa,
        rtm_rows=rtm_rows,
    )
