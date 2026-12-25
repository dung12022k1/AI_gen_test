"""ORCH-02: Deterministic Evidence Verifier using rapidfuzz (>= 80% threshold)."""

from __future__ import annotations

import re
from typing import Iterable

from rapidfuzz import fuzz

from core.schemas import (
    AnchoredBlock,
    ApprovedReqBaseline,
    ClarificationQuestion,
    DocumentSnapshot,
    EvidenceCheckResult,
    EvidenceCitation,
    RequirementAnalysisOutput,
    RequirementReviewAuditOutput,
    TCReviewFinding,
    TestCase,
    TestCaseDeltaOutput,
    TestCaseDesignOutput,
    TestCaseReviewAuditOutput,
    UserClarificationSnapshot,
    VerificationSummary,
    normalize_anchor_id,
)


DEFAULT_FUZZY_THRESHOLD = 80.0


def _normalize_text(text: str) -> str:
    """Normalize whitespace and casing for deterministic fuzzy verification."""
    return re.sub(r"\s+", " ", text).strip().lower()


class EvidenceVerifier:
    """Verifies every EvidenceCitation against the immutable v0 DocumentSnapshot."""

    def __init__(self, threshold: float = DEFAULT_FUZZY_THRESHOLD) -> None:
        self.threshold = threshold

    def verify_citation(
        self,
        citation: EvidenceCitation,
        block_map: dict[str, AnchoredBlock],
        entity_path: str,
    ) -> EvidenceCheckResult:
        """Check one EvidenceCitation against its referenced AnchoredBlock."""
        canonical_anchor = normalize_anchor_id(citation.anchor_id)
        block = block_map.get(canonical_anchor)
        if block is None:
            return EvidenceCheckResult(
                entity_path=entity_path,
                anchor_id=canonical_anchor,
                quoted_text=citation.quoted_text,
                status="UNVERIFIED_CLAIM",
                match_score=0.0,
                reason=f"Anchor ID '{canonical_anchor}' does not exist in DocumentSnapshot.",
            )

        norm_quote = _normalize_text(citation.quoted_text)
        norm_block = _normalize_text(block.text)

        if not norm_quote:
            return EvidenceCheckResult(
                entity_path=entity_path,
                anchor_id=canonical_anchor,
                quoted_text=citation.quoted_text,
                status="UNVERIFIED_CLAIM",
                match_score=0.0,
                reason="Empty quoted_text.",
            )

        if norm_quote in norm_block:
            score = 100.0
        elif len(norm_quote) < 5:
            # Guard against 1-4 char tokens scoring high via partial_ratio
            score = round(float(fuzz.ratio(norm_quote, norm_block)), 2)
        elif len(norm_quote) > len(norm_block) * 1.15:
            # Guard against stuffing long invented text around a short real block
            score = round(float(fuzz.ratio(norm_quote, norm_block)), 2)
        else:
            score = round(float(fuzz.partial_ratio(norm_quote, norm_block)), 2)

        if score >= self.threshold:
            return EvidenceCheckResult(
                entity_path=entity_path,
                anchor_id=canonical_anchor,
                quoted_text=citation.quoted_text,
                status="VERIFIED",
                match_score=score,
                reason="Matched original document block.",
            )

        return EvidenceCheckResult(
            entity_path=entity_path,
            anchor_id=canonical_anchor,
            quoted_text=citation.quoted_text,
            status="UNVERIFIED_CLAIM",
            match_score=score,
            reason=(
                f"Fuzzy similarity {score:.1f}% < {self.threshold:.1f}% threshold "
                f"against block [{canonical_anchor}]."
            ),
        )

    def _merged_block_map(
        self,
        snapshot: DocumentSnapshot,
        user_clarifications: UserClarificationSnapshot | None = None,
    ) -> dict[str, AnchoredBlock]:
        """Combine immutable v0 SRS blocks and Gate 1 [USER-ANS-xxx] blocks."""
        merged = snapshot.block_map()
        if user_clarifications is not None:
            merged.update(user_clarifications.block_map())
        return merged

    def _summarize(
        self,
        artifact_name: str,
        items: Iterable[tuple[str, EvidenceCitation]],
        snapshot: DocumentSnapshot,
        user_clarifications: UserClarificationSnapshot | None = None,
    ) -> VerificationSummary:
        block_map = self._merged_block_map(snapshot, user_clarifications)
        results = [
            self.verify_citation(citation, block_map, entity_path)
            for entity_path, citation in items
        ]
        verified_count = sum(1 for r in results if r.status == "VERIFIED")
        unverified_count = len(results) - verified_count
        return VerificationSummary(
            artifact_name=artifact_name,
            threshold=self.threshold,
            total_citations=len(results),
            verified_count=verified_count,
            unverified_count=unverified_count,
            results=results,
        )

    def verify_requirement_analysis(
        self,
        snapshot: DocumentSnapshot,
        analysis: RequirementAnalysisOutput,
    ) -> VerificationSummary:
        """Verify all EvidenceCitations produced by Agent 01."""
        pairs: list[tuple[str, EvidenceCitation]] = []
        for req in analysis.requirements:
            for idx, cit in enumerate(req.evidence):
                pairs.append((f"requirements[{req.requirement_id}].evidence[{idx}]", cit))
        for flow in analysis.functional_flows:
            for idx, cit in enumerate(flow.evidence):
                pairs.append((f"functional_flows[{flow.flow_id}].evidence[{idx}]", cit))
        for br in analysis.business_rules:
            for idx, cit in enumerate(br.evidence):
                pairs.append((f"business_rules[{br.rule_id}].evidence[{idx}]", cit))
        for vr in analysis.validation_rules:
            for idx, cit in enumerate(vr.evidence):
                pairs.append((f"validation_rules[{vr.val_id}].evidence[{idx}]", cit))
        for gap in analysis.ambiguities_and_gaps:
            for idx, cit in enumerate(gap.evidence):
                pairs.append((f"ambiguities_and_gaps[{gap.gap_id}].evidence[{idx}]", cit))
        for cq in analysis.clarification_questions:
            for idx, cit in enumerate(cq.evidence):
                pairs.append((f"clarification_questions[{cq.question_id}].evidence[{idx}]", cit))
        if analysis.system_design_summary:
            for api in analysis.system_design_summary.api_specifications:
                for idx, cit in enumerate(api.evidence):
                    pairs.append((f"system_design.api[{api.api_id}].evidence[{idx}]", cit))
            for tbl in analysis.system_design_summary.database_tables:
                for idx, cit in enumerate(tbl.evidence):
                    pairs.append((f"system_design.db[{tbl.table_id}].evidence[{idx}]", cit))
        if analysis.figma_ui_summary:
            for scr in analysis.figma_ui_summary.screens:
                for idx, cit in enumerate(scr.evidence):
                    pairs.append((f"figma.screen[{scr.screen_id}].evidence[{idx}]", cit))
        for xd in analysis.cross_document_findings:
            for idx, cit in enumerate(xd.source_a_evidence):
                pairs.append((f"cross_doc[{xd.finding_id}].source_a[{idx}]", cit))
            for idx, cit in enumerate(xd.source_b_evidence):
                pairs.append((f"cross_doc[{xd.finding_id}].source_b[{idx}]", cit))
        return self._summarize("RequirementAnalysisOutput", pairs, snapshot)

    def verify_req_review_audit(
        self,
        snapshot: DocumentSnapshot,
        audit: RequirementReviewAuditOutput,
    ) -> VerificationSummary:
        """Verify citations attached to Agent 03 Audit findings."""
        pairs: list[tuple[str, EvidenceCitation]] = []
        for finding in audit.findings:
            for idx, cit in enumerate(finding.evidence):
                pairs.append((f"findings[{finding.finding_id}].evidence[{idx}]", cit))
        for cq in audit.clarification_questions:
            for idx, cit in enumerate(cq.evidence):
                pairs.append((f"clarification_questions[{cq.question_id}].evidence[{idx}]", cit))
        return self._summarize("RequirementReviewAuditOutput", pairs, snapshot)

    def verify_test_case_design(
        self,
        snapshot: DocumentSnapshot,
        design: TestCaseDesignOutput,
        user_clarifications: UserClarificationSnapshot | None = None,
    ) -> VerificationSummary:
        """Verify citations on all TestScenarios and TestCases from Agent 02."""
        pairs: list[tuple[str, EvidenceCitation]] = []
        for ts in design.test_scenarios:
            for idx, cit in enumerate(ts.evidence):
                pairs.append((f"test_scenarios[{ts.test_scenario_id}].evidence[{idx}]", cit))
        for tc in design.test_cases:
            pairs.append((f"test_cases[{tc.test_case_id}].evidence_reference", tc.evidence_reference))
        for cq in design.clarification_questions:
            for idx, cit in enumerate(cq.evidence):
                pairs.append((f"clarification_questions[{cq.question_id}].evidence[{idx}]", cit))
        return self._summarize("TestCaseDesignOutput", pairs, snapshot, user_clarifications)

    def verify_test_case_delta(
        self,
        snapshot: DocumentSnapshot,
        delta: TestCaseDeltaOutput,
        user_clarifications: UserClarificationSnapshot | None = None,
    ) -> VerificationSummary:
        """Verify citations on added/updated items in Agent 02 Step 8 Delta output."""
        pairs: list[tuple[str, EvidenceCitation]] = []
        for ts in delta.added_scenarios:
            for idx, cit in enumerate(ts.evidence):
                pairs.append((f"added_scenarios[{ts.test_scenario_id}].evidence[{idx}]", cit))
        for tc in delta.added_test_cases:
            pairs.append((f"added_test_cases[{tc.test_case_id}].evidence_reference", tc.evidence_reference))
        for tc in delta.updated_test_cases:
            pairs.append((f"updated_test_cases[{tc.test_case_id}].evidence_reference", tc.evidence_reference))
        for note in delta.change_notes:
            if note.evidence_reference is not None:
                pairs.append(
                    (f"change_notes[{note.ticket_id}/{note.target_test_case_id}].evidence_reference", note.evidence_reference)
                )
        return self._summarize("TestCaseDeltaOutput", pairs, snapshot, user_clarifications)

    def verify_tc_review_audit(
        self,
        snapshot: DocumentSnapshot,
        audit: TestCaseReviewAuditOutput,
        user_clarifications: UserClarificationSnapshot | None = None,
    ) -> VerificationSummary:
        """Verify citations attached to Agent 04 Audit findings."""
        pairs: list[tuple[str, EvidenceCitation]] = []
        for finding in audit.findings:
            for idx, cit in enumerate(finding.evidence):
                pairs.append((f"findings[{finding.finding_id}].evidence[{idx}]", cit))
        return self._summarize("TestCaseReviewAuditOutput", pairs, snapshot, user_clarifications)

    def verify_finding_citations(
        self,
        snapshot: DocumentSnapshot,
        finding: TCReviewFinding,
        user_clarifications: UserClarificationSnapshot | None = None,
    ) -> list[EvidenceCheckResult]:
        """Verify citations for a single Test Case review finding."""
        block_map = self._merged_block_map(snapshot, user_clarifications)
        return [
            self.verify_citation(cit, block_map, f"findings[{finding.finding_id}].evidence[{idx}]")
            for idx, cit in enumerate(finding.evidence)
        ]

    def detect_ungrounded_or_skipped_test_cases(
        self,
        *,
        test_cases: list[TestCase],
        snapshot: DocumentSnapshot,
        baseline: ApprovedReqBaseline,
        user_clarifications: UserClarificationSnapshot | None = None,
    ) -> list[dict[str, str]]:
        """Deterministic Zero-Flow-Invention check on Test Cases.

        Flags:
        1. Test Cases generated for branches explicitly skipped by the user at Gate 1.
        2. Test Cases whose evidence_reference fails ORCH-02 verification.
        3. Classic ungrounded Mobile flow inventions not mentioned anywhere in SRS or [USER-ANS-*].
        """
        block_map = self._merged_block_map(snapshot, user_clarifications)
        corpus_parts = [snapshot.to_anchored_text(), baseline.summary]
        if user_clarifications is not None:
            corpus_parts.append(user_clarifications.to_anchored_text())
        for req in baseline.requirements:
            corpus_parts.append(f"{req.title} {req.description}")
        corpus = _normalize_text(" ".join(corpus_parts))

        skipped_set = {s.strip().upper() for s in baseline.skipped_req_ids}
        invented_mobile_phrases = (
            "forgot password",
            "quên mật khẩu",
            "xoay màn hình",
            "screen rotation",
            "orientation change",
            "airplane mode",
            "chế độ máy bay",
            "camera permission",
            "quyền camera",
            "gps permission",
            "quyền vị trí",
            "push notification",
            "face id",
            "faceid",
            "touch id",
            "touchid",
            "sinh trắc học",
            "biometric",
            "ẩn app",
            "app background",
            "chạy nền",
        )

        violations: list[dict[str, str]] = []
        for tc in test_cases:
            req_key = tc.requirement_id.strip().upper()
            if req_key in skipped_set:
                violations.append(
                    {
                        "test_case_id": tc.test_case_id,
                        "reason_code": "SKIPPED_BRANCH_GENERATED",
                        "detail": (
                            f"{tc.test_case_id} targets skipped requirement '{tc.requirement_id}' "
                            "which user marked 'Bỏ qua nhánh này (Không sinh TC)'."
                        ),
                    }
                )
                continue

            ev_check = self.verify_citation(
                tc.evidence_reference,
                block_map,
                f"test_cases[{tc.test_case_id}].evidence_reference",
            )
            if ev_check.status == "UNVERIFIED_CLAIM":
                violations.append(
                    {
                        "test_case_id": tc.test_case_id,
                        "reason_code": "UNGROUNDED_EVIDENCE",
                        "detail": f"{tc.test_case_id} failed ORCH-02: {ev_check.reason}",
                    }
                )

            tc_text = _normalize_text(
                " ".join(
                    [
                        tc.test_case_description,
                        " ".join(tc.preconditions),
                        " ".join(tc.test_steps),
                        tc.expected_result,
                    ]
                )
            )
            for phrase in invented_mobile_phrases:
                if phrase in tc_text and phrase not in corpus:
                    violations.append(
                        {
                            "test_case_id": tc.test_case_id,
                            "reason_code": "INVENTED_FLOW",
                            "detail": (
                                f"{tc.test_case_id} mentions Mobile behavior '{phrase}' "
                                "which does not exist in SRS or [USER-ANS-*]."
                            ),
                        }
                    )
                    break

        return violations
