"""Strict Pydantic v2 schemas for Orchestrator, Agents 01-04, and 15-field Test Cases."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
import hashlib
import json
from typing import Any, Literal, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator


def utc_now_iso() -> str:
    """Return an ISO-8601 UTC timestamp string."""
    return datetime.now(timezone.utc).isoformat()


def normalize_anchor_id(raw: str) -> str:
    """Normalize '[SRS-P01-B03]' or '[USER-ANS-001]' to canonical uppercase ID."""
    cleaned = raw.strip()
    if cleaned.startswith("[") and cleaned.endswith("]"):
        cleaned = cleaned[1:-1].strip()
    return cleaned.upper()


def _coerce_str_list(value: Any) -> list[str]:
    """Coerce a newline/semicolon string or list of scalars into a clean list of strings."""
    if value is None:
        return []
    if isinstance(value, str):
        lines = [line.strip() for line in value.splitlines() if line.strip()]
        return lines
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    return [str(value).strip()]


def _normalize_priority(value: Any) -> str:
    """Normalize priority variants (P0/P1/P2/P3 or Critical/High/Medium/Low) cleanly."""
    if not isinstance(value, str):
        raise ValueError("priority must be a string")
    token = value.strip().lower()
    mapping = {
        "p0": "Critical",
        "critical": "Critical",
        "blocker": "Critical",
        "p1": "High",
        "high": "High",
        "p2": "Medium",
        "medium": "Medium",
        "med": "Medium",
        "p3": "Low",
        "low": "Low",
    }
    if token in mapping:
        return mapping[token]
    raise ValueError(
        f"Invalid priority '{value}'. Allowed: Critical, High, Medium, Low (or P0-P3)."
    )


def _normalize_test_type(value: Any) -> str:
    """Normalize ISTQB test_type categories cleanly."""
    if not isinstance(value, str):
        raise ValueError("test_type must be a string")
    token = value.strip().lower().replace("_", " ").replace("-", " ")
    mapping = {
        "functional": "Functional",
        "validation": "Validation",
        "negative": "Negative",
        "boundary": "Boundary",
        "edge case": "Edge Case",
        "edge": "Edge Case",
    }
    if token in mapping:
        return mapping[token]
    raise ValueError(
        f"Invalid test_type '{value}'. Allowed: Functional, Validation, Negative, Boundary, Edge Case."
    )


# Exact 15 mandatory Test Case columns (Section 2.3)
TEST_CASE_FIELDS: tuple[str, ...] = (
    "requirement_id",
    "requirement_description",
    "test_scenario_id",
    "test_case_id",
    "test_case_description",
    "preconditions",
    "test_steps",
    "test_data",
    "expected_result",
    "priority",
    "test_type",
    "coverage_mapping",
    "review_status",
    "reviewer_comments",
    "evidence_reference",
)

# Extra columns appended AFTER the 15 mandatory columns in Excel (Sheet 2)
TEST_CASE_AUTOMATION_EXTRA_FIELDS: tuple[str, ...] = (
    "Automation Feasibility",
    "Recommended Layer",
    "Automation Reason",
)


# ---------------------------------------------------------------------------
# Evidence & Ingestion (ORCH-01 & ORCH-02)
# ---------------------------------------------------------------------------


class EvidenceCitation(BaseModel):
    """Exact citation pointing back to an immutable AnchoredBlock in the source document."""

    model_config = ConfigDict(extra="forbid")

    anchor_id: str = Field(..., min_length=3, description="Block anchor ID, e.g. SRS-P01-B03")
    quoted_text: str = Field(..., min_length=1, description="Verbatim snippet from that block")

    @field_validator("anchor_id")
    @classmethod
    def _clean_anchor(cls, v: str) -> str:
        normalized = normalize_anchor_id(v)
        if not normalized:
            raise ValueError("anchor_id cannot be empty")
        return normalized

    @field_validator("quoted_text")
    @classmethod
    def _clean_quote(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("quoted_text cannot be empty")
        return cleaned


class AnchoredBlock(BaseModel):
    """Immutable indexed unit of text extracted by ORCH-01."""

    anchor_id: str
    source_type: Literal[
        "pdf",
        "docx",
        "xlsx",
        "txt",
        "openapi",
        "sql",
        "diagram",
        "figma_api",
        "figma_json",
        "figma_image",
    ]
    source_origin: Literal["SRS", "SYSTEM_DESIGN", "FIGMA", "USER_CLARIFICATION"] = "SRS"
    location_label: str
    text: str
    char_count: int


class DocumentSnapshot(BaseModel):
    """Immutable v0 snapshot of an ingested requirement document."""

    doc_id: str
    filename: str
    file_hash: str
    version: str = "v0"
    created_at: str = Field(default_factory=utc_now_iso)
    blocks: list[AnchoredBlock]

    def to_anchored_text(self) -> str:
        """Render document blocks with immutable anchor prefixes for LLM prompts."""
        return "\n".join(f"[{b.anchor_id}] {b.text}" for b in self.blocks)

    def block_map(self) -> dict[str, AnchoredBlock]:
        """Return anchor_id -> AnchoredBlock lookup table."""
        return {normalize_anchor_id(b.anchor_id): b for b in self.blocks}


class EvidenceCheckResult(BaseModel):
    """Result of ORCH-02 deterministic verification for a single EvidenceCitation."""

    entity_path: str
    anchor_id: str
    quoted_text: str
    status: Literal["VERIFIED", "UNVERIFIED_CLAIM"]
    match_score: float
    reason: str = ""


class VerificationSummary(BaseModel):
    """Aggregated ORCH-02 verification report for an artifact."""

    artifact_name: str
    threshold: float = 80.0
    total_citations: int
    verified_count: int
    unverified_count: int
    results: list[EvidenceCheckResult] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Agent 01: Requirement Analyst (Maker A)
# ---------------------------------------------------------------------------


class RequirementItem(BaseModel):
    """Traceable atomic requirement derived from the SRS."""

    model_config = ConfigDict(extra="forbid")

    requirement_id: str = Field(..., min_length=2, description="Unique ID e.g. REQ-001")
    title: str = Field(..., min_length=2)
    description: str = Field(..., min_length=3)
    category: Literal["Functional", "BusinessRule", "Validation", "NonFunctional", "Security", "Other"]
    related_flow_ids: list[str] = Field(default_factory=list)
    related_rule_ids: list[str] = Field(default_factory=list)
    evidence: list[EvidenceCitation] = Field(..., min_length=1)


class FunctionalFlow(BaseModel):
    """End-to-end or sub-flow behavior extracted from the SRS."""

    model_config = ConfigDict(extra="forbid")

    flow_id: str = Field(..., min_length=2, description="e.g. FLOW-01")
    title: str = Field(..., min_length=2)
    actor: str = Field(..., min_length=1)
    preconditions: list[str] = Field(default_factory=list)
    steps: list[str] = Field(..., min_length=1)
    postconditions: list[str] = Field(default_factory=list)
    evidence: list[EvidenceCitation] = Field(..., min_length=1)

    @field_validator("preconditions", "steps", "postconditions", mode="before")
    @classmethod
    def _coerce_lists(cls, v: Any) -> list[str]:
        return _coerce_str_list(v)


class BusinessRule(BaseModel):
    """Explicit business rule stated in the SRS."""

    model_config = ConfigDict(extra="forbid")

    rule_id: str = Field(..., min_length=2, description="e.g. BR-01")
    description: str = Field(..., min_length=3)
    condition: str = Field(..., min_length=1)
    outcome: str = Field(..., min_length=1)
    evidence: list[EvidenceCitation] = Field(..., min_length=1)


class ValidationRule(BaseModel):
    """Field or payload validation rule stated in the SRS."""

    model_config = ConfigDict(extra="forbid")

    val_id: str = Field(..., min_length=2, description="e.g. VAL-01")
    field_name: str = Field(..., min_length=1)
    constraint: str = Field(..., min_length=1)
    error_handling: str = Field(..., min_length=1)
    evidence: list[EvidenceCitation] = Field(..., min_length=1)


class AmbiguityGap(BaseModel):
    """Missing, contradictory, or ambiguous specification item requiring BA/PO answer."""

    model_config = ConfigDict(extra="forbid")

    gap_id: str = Field(..., min_length=2, description="e.g. GAP-01")
    severity: Literal["HIGH", "MEDIUM", "LOW"]
    issue_type: Literal["MISSING_INFO", "AMBIGUOUS", "CONTRADICTION", "UNDEFINED_EDGE_CASE"]
    description: str = Field(..., min_length=3)
    question_for_ba_po: str = Field(..., min_length=3)
    evidence: list[EvidenceCitation] = Field(..., min_length=1)


class ClarificationQuestion(BaseModel):
    """Mandatory Ask-Before-Generate question emitted whenever spec lacks details."""

    model_config = ConfigDict(extra="forbid")

    question_id: str = Field(..., min_length=2, description="e.g. Q-001")
    related_req_id: Optional[str] = None
    missing_info_type: Literal[
        "MISSING_FLOW",
        "MISSING_EXPECTED_RESULT",
        "MISSING_VALIDATION",
        "MISSING_MOBILE_BEHAVIOR",
        "AMBIGUOUS_SPEC",
    ]
    question_for_user: str = Field(..., min_length=3)
    impact_if_unanswered: str = Field(..., min_length=3)
    evidence: list[EvidenceCitation] = Field(default_factory=list)


class UserClarificationItem(BaseModel):
    """Human decision recorded at Gate 1 with immutable [USER-ANS-xxx] anchor ID."""

    anchor_id: str = Field(..., description="e.g. USER-ANS-001")
    question_id: str
    related_req_id: Optional[str] = None
    missing_info_type: str = "AMBIGUOUS_SPEC"
    question_for_user: str
    impact_if_unanswered: str = ""
    decision: Literal["ANSWERED", "SKIPPED_BRANCH", "DEFERRED"]
    user_answer: str = ""
    evidence: list[EvidenceCitation] = Field(default_factory=list)

    def to_anchored_text(self) -> str:
        """Render as anchored block usable for Agent 02 citation and ORCH-02 verification."""
        if self.decision == "ANSWERED":
            return f"[{self.anchor_id}] Question ({self.question_id}): {self.question_for_user} | User Answer: {self.user_answer}"
        return f"[{self.anchor_id}] Question ({self.question_id}): {self.question_for_user} | Decision: {self.decision}"


class UserClarificationSnapshot(BaseModel):
    """Immutable snapshot of Gate 1 user answers & skipped requirement branches."""

    version: str = "v1"
    created_at: str = Field(default_factory=utc_now_iso)
    items: list[UserClarificationItem] = Field(default_factory=list)
    skipped_req_ids: list[str] = Field(default_factory=list)

    def block_map(self) -> dict[str, AnchoredBlock]:
        """Expose answered [USER-ANS-xxx] items as AnchoredBlocks for ORCH-02 verification."""
        blocks: dict[str, AnchoredBlock] = {}
        for item in self.items:
            if item.decision == "ANSWERED" and item.user_answer.strip():
                aid = normalize_anchor_id(item.anchor_id)
                text = item.to_anchored_text()
                blocks[aid] = AnchoredBlock(
                    anchor_id=aid,
                    source_type="txt",
                    location_label=f"Gate 1 User Clarification ({item.question_id})",
                    text=text,
                    char_count=len(text),
                )
        return blocks

    def to_anchored_text(self) -> str:
        """Render answered clarifications and skipped branches for downstream prompts."""
        lines = [item.to_anchored_text() for item in self.items]
        if self.skipped_req_ids:
            lines.append(
                f"SKIPPED BRANCHES (DO NOT GENERATE TEST CASES): {', '.join(self.skipped_req_ids)}"
            )
        return "\n".join(lines)


class APISpecItem(BaseModel):
    """API specification item extracted from System Design / OpenAPI."""

    model_config = ConfigDict(extra="forbid")

    api_id: str = Field(..., min_length=2)
    method: str = Field(..., min_length=2)
    path: str = Field(..., min_length=1)
    summary: str = ""
    request_rules: list[str] = Field(default_factory=list)
    response_rules: list[str] = Field(default_factory=list)
    error_codes: list[str] = Field(default_factory=list)
    evidence: list[EvidenceCitation] = Field(default_factory=list)


class DBTableItem(BaseModel):
    """Database table/entity extracted from System Design / SQL / DBML."""

    model_config = ConfigDict(extra="forbid")

    table_id: str = Field(..., min_length=2)
    table_name: str = Field(..., min_length=1)
    columns: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)
    evidence: list[EvidenceCitation] = Field(default_factory=list)


class SystemDesignExtract(BaseModel):
    """Structured System Design summary (Section B)."""

    model_config = ConfigDict(extra="forbid")

    system_architecture: list[str] = Field(default_factory=list)
    api_specifications: list[APISpecItem] = Field(default_factory=list)
    database_tables: list[DBTableItem] = Field(default_factory=list)
    data_flows: list[str] = Field(default_factory=list)
    technical_constraints: list[str] = Field(default_factory=list)


class FigmaScreenItem(BaseModel):
    """Screen & UI state extracted from Figma Design (Section C)."""

    model_config = ConfigDict(extra="forbid")

    screen_id: str = Field(..., min_length=2)
    screen_name: str = Field(..., min_length=1)
    ui_components: list[str] = Field(default_factory=list)
    navigation_targets: list[str] = Field(default_factory=list)
    user_interactions: list[str] = Field(default_factory=list)
    ui_states: list[str] = Field(default_factory=list)
    error_and_empty_states: list[str] = Field(default_factory=list)
    evidence: list[EvidenceCitation] = Field(default_factory=list)


class FigmaUIExtract(BaseModel):
    """Structured Figma UI & interaction summary (Section C)."""

    model_config = ConfigDict(extra="forbid")

    screens: list[FigmaScreenItem] = Field(default_factory=list)


class CrossDocumentFinding(BaseModel):
    """Cross-Document Review finding (SRS vs System Design vs Figma — Section D)."""

    model_config = ConfigDict(extra="forbid")

    finding_id: str = Field(..., min_length=2)
    comparison_pair: Literal[
        "SRS_VS_SYSTEM_DESIGN",
        "SRS_VS_FIGMA",
        "SYSTEM_DESIGN_VS_FIGMA",
    ]
    issue_type: Literal["MISSING", "CONTRADICTION", "INCONSISTENCY"]
    severity: Literal["CRITICAL", "HIGH", "MEDIUM", "LOW"]
    description: str = Field(..., min_length=3)
    question_for_user: str = Field(..., min_length=3)
    source_a_evidence: list[EvidenceCitation] = Field(default_factory=list)
    source_b_evidence: list[EvidenceCitation] = Field(default_factory=list)


class RequirementAnalysisOutput(BaseModel):
    """Complete Agent 01 structured output (Step 2 — Single or Multi-Source)."""

    model_config = ConfigDict(extra="forbid")

    version: str = "v1.0_draft"
    summary: str = Field(..., min_length=5)
    requirements: list[RequirementItem] = Field(..., min_length=1)
    functional_flows: list[FunctionalFlow] = Field(default_factory=list)
    business_rules: list[BusinessRule] = Field(default_factory=list)
    validation_rules: list[ValidationRule] = Field(default_factory=list)
    ambiguities_and_gaps: list[AmbiguityGap] = Field(default_factory=list)
    clarification_questions: list[ClarificationQuestion] = Field(default_factory=list)
    system_design_summary: Optional[SystemDesignExtract] = None
    figma_ui_summary: Optional[FigmaUIExtract] = None
    cross_document_findings: list[CrossDocumentFinding] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Agent 03: Requirement Reviewer (Checker A — 2-Phase Blind Review)
# ---------------------------------------------------------------------------


class BlindChecklistItem(BaseModel):
    """Independent checklist item generated in Pass 3A without seeing Agent 01."""

    model_config = ConfigDict(extra="forbid")

    item_id: str = Field(..., min_length=2, description="e.g. CHK-01")
    category: Literal["FLOW", "BUSINESS_RULE", "VALIDATION_RULE", "AMBIGUITY"]
    summary: str = Field(..., min_length=3)
    expected_elements: list[str] = Field(default_factory=list)
    evidence: list[EvidenceCitation] = Field(..., min_length=1)

    @field_validator("expected_elements", mode="before")
    @classmethod
    def _coerce_expected(cls, v: Any) -> list[str]:
        return _coerce_str_list(v)


class RequirementReviewBlindOutput(BaseModel):
    """Agent 03 Pass 3A output: independent checklist from anchored SRS only."""

    model_config = ConfigDict(extra="forbid")

    independent_checklist: list[BlindChecklistItem] = Field(..., min_length=1)
    independent_gaps: list[AmbiguityGap] = Field(default_factory=list)
    clarification_questions: list[ClarificationQuestion] = Field(default_factory=list)


class ReqReviewFinding(BaseModel):
    """Finding from Agent 03 Pass 3B comparing Blind Checklist + SRS vs Agent 01."""

    model_config = ConfigDict(extra="forbid")

    finding_id: str = Field(..., min_length=2, description="e.g. RF-01")
    defect_origin: Literal["AGENT_DEFECT", "SPEC_GAP"]
    finding_type: Literal[
        "MISSING_FLOW",
        "MISSING_RULE",
        "MISSING_REQUIREMENT",
        "CONTRADICTION",
        "HALLUCINATED_RULE",
        "INCORRECT_MAPPING",
        "AMBIGUOUS_SPEC",
    ]
    severity: Literal["CRITICAL", "HIGH", "MEDIUM", "LOW"]
    target_id: Optional[str] = None
    description: str = Field(..., min_length=3)
    suggested_fix: Optional[str] = None
    question_for_ba_po: Optional[str] = None
    evidence: list[EvidenceCitation] = Field(default_factory=list)


class RequirementReviewAuditOutput(BaseModel):
    """Agent 03 Pass 3B output."""

    model_config = ConfigDict(extra="forbid")

    overall_assessment: Literal["PASS", "NEEDS_REVISION", "BLOCKED_BY_SPEC_GAPS"]
    findings: list[ReqReviewFinding] = Field(default_factory=list)
    clarification_questions: list[ClarificationQuestion] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Gate 1 HITL & Approved Requirement Baseline
# ---------------------------------------------------------------------------


class ResolvedGapItem(BaseModel):
    """Gap item recorded in baseline along with BA/PO/QA resolution at Gate 1."""

    gap_id: str
    origin: Literal["AGENT_01", "AGENT_03", "ORCH_02"]
    severity: str
    issue_type: str
    description: str
    question_for_ba_po: str
    evidence: list[EvidenceCitation] = Field(default_factory=list)
    resolution_status: Literal["OPEN", "ANSWERED", "DEFERRED", "WAIVED"] = "OPEN"
    user_resolution: str = ""


class ApprovedReqBaseline(BaseModel):
    """Locked Requirement Baseline passed from Step 4 into Step 5."""

    baseline_version: str = "v1.0_approved"
    approved_at: str = Field(default_factory=utc_now_iso)
    summary: str
    requirements: list[RequirementItem]
    functional_flows: list[FunctionalFlow] = Field(default_factory=list)
    business_rules: list[BusinessRule] = Field(default_factory=list)
    validation_rules: list[ValidationRule] = Field(default_factory=list)
    resolved_gaps: list[ResolvedGapItem] = Field(default_factory=list)
    clarification_questions: list[ClarificationQuestion] = Field(default_factory=list)
    user_clarifications: list[UserClarificationItem] = Field(default_factory=list)
    skipped_req_ids: list[str] = Field(default_factory=list)
    reviewer_agent_defects: list[ReqReviewFinding] = Field(default_factory=list)
    unverified_claims_notes: list[str] = Field(default_factory=list)
    system_design_summary: Optional[SystemDesignExtract] = None
    figma_ui_summary: Optional[FigmaUIExtract] = None
    cross_document_findings: list[CrossDocumentFinding] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Agent 02: Test Case Generator (Maker B) — Exact 15-field TestCase
# ---------------------------------------------------------------------------


class TestScenario(BaseModel):
    """ISTQB Test Scenario mapped 100% to a requirement_id."""

    model_config = ConfigDict(extra="forbid")

    test_scenario_id: str = Field(..., min_length=2, description="e.g. TS-001")
    requirement_id: str = Field(..., min_length=2)
    title: str = Field(..., min_length=3)
    category: Literal["Functional", "Validation", "Negative", "Boundary", "Edge Case"]
    istqb_technique: Literal[
        "Equivalence Partitioning",
        "Boundary Value Analysis",
        "Decision Table",
        "State Transition",
        "Error Guessing",
        "Use Case Testing",
    ]
    description: str = Field(..., min_length=3)
    evidence: list[EvidenceCitation] = Field(..., min_length=1)

    @field_validator("category", mode="before")
    @classmethod
    def _clean_cat(cls, v: Any) -> str:
        return _normalize_test_type(v)


class TestCase(BaseModel):
    """Mandatory 15-field Senior QA Test Case contract."""

    model_config = ConfigDict(extra="forbid")

    requirement_id: str = Field(..., min_length=2)
    requirement_description: str = Field(..., min_length=3)
    test_scenario_id: str = Field(..., min_length=2)
    test_case_id: str = Field(..., min_length=2)
    test_case_description: str = Field(..., min_length=3)
    preconditions: list[str] = Field(default_factory=list)
    test_steps: list[str] = Field(..., min_length=1)
    test_data: dict[str, Any] | str = Field(default="")
    expected_result: str = Field(..., min_length=2)
    priority: Literal["Critical", "High", "Medium", "Low"]
    test_type: Literal["Functional", "Validation", "Negative", "Boundary", "Edge Case"]
    coverage_mapping: str = Field(..., min_length=2)
    review_status: Literal[
        "DRAFT",
        "APPROVED",
        "NEEDS_FIX",
        "UPDATED",
        "NEEDS_QA_DECISION",
        "REJECTED_DUPLICATE",
        "REJECTED_INVENTED",
    ] = "DRAFT"
    reviewer_comments: str = ""
    evidence_reference: EvidenceCitation

    @field_validator("preconditions", "test_steps", mode="before")
    @classmethod
    def _clean_list_fields(cls, v: Any) -> list[str]:
        return _coerce_str_list(v)

    @field_validator("priority", mode="before")
    @classmethod
    def _clean_priority(cls, v: Any) -> str:
        return _normalize_priority(v)

    @field_validator("test_type", mode="before")
    @classmethod
    def _clean_type(cls, v: Any) -> str:
        return _normalize_test_type(v)

    @field_validator("test_data", mode="before")
    @classmethod
    def _clean_test_data(cls, v: Any) -> dict[str, Any] | str:
        if v is None:
            return ""
        if isinstance(v, (dict, str)):
            return v
        return json.dumps(v, ensure_ascii=False)

    def format_test_data(self) -> str:
        """Return printable string representation of test_data."""
        if isinstance(self.test_data, dict):
            return json.dumps(self.test_data, ensure_ascii=False, indent=2)
        return str(self.test_data)

    def to_export_row(self) -> dict[str, str]:
        """Serialize into the exact 15 columns required by Excel/RTM export."""
        return {
            "requirement_id": self.requirement_id,
            "requirement_description": self.requirement_description,
            "test_scenario_id": self.test_scenario_id,
            "test_case_id": self.test_case_id,
            "test_case_description": self.test_case_description,
            "preconditions": "\n".join(self.preconditions),
            "test_steps": "\n".join(f"{idx}. {step}" for idx, step in enumerate(self.test_steps, start=1)),
            "test_data": self.format_test_data(),
            "expected_result": self.expected_result,
            "priority": self.priority,
            "test_type": self.test_type,
            "coverage_mapping": self.coverage_mapping,
            "review_status": self.review_status,
            "reviewer_comments": self.reviewer_comments,
            "evidence_reference": f"[{self.evidence_reference.anchor_id}] {self.evidence_reference.quoted_text}",
        }


class TestCaseDesignOutput(BaseModel):
    """Complete Agent 02 output (Step 5)."""

    model_config = ConfigDict(extra="forbid")

    version: str = "v1.0_draft"
    test_scenarios: list[TestScenario] = Field(default_factory=list)
    test_cases: list[TestCase] = Field(default_factory=list)
    clarification_questions: list[ClarificationQuestion] = Field(default_factory=list)


class DeltaChangeNote(BaseModel):
    """Note explaining each Delta Revision action taken in Step 8."""

    model_config = ConfigDict(extra="forbid")

    ticket_id: str = Field(..., min_length=2)
    target_test_case_id: str = Field(..., min_length=2)
    action: Literal["ADDED", "MODIFIED", "REMOVED", "DISPUTED"]
    rationale: str = Field(..., min_length=3)
    evidence_reference: Optional[EvidenceCitation] = None


class TestCaseDeltaOutput(BaseModel):
    """Agent 02 Step 8 Delta Revision output (local changes only)."""

    model_config = ConfigDict(extra="forbid")

    revision_round: int = Field(..., ge=1, le=2)
    addressed_ticket_ids: list[str] = Field(default_factory=list)
    added_scenarios: list[TestScenario] = Field(default_factory=list)
    added_test_cases: list[TestCase] = Field(default_factory=list)
    updated_test_cases: list[TestCase] = Field(default_factory=list)
    removed_test_case_ids: list[str] = Field(default_factory=list)
    change_notes: list[DeltaChangeNote] = Field(default_factory=list)
    clarification_questions: list[ClarificationQuestion] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Agent 04: Test Case Reviewer (Checker B — 2-Phase Blind Review)
# ---------------------------------------------------------------------------


class BlindTestCondition(BaseModel):
    """Independent test condition derived in Pass 4A without seeing Agent 02."""

    model_config = ConfigDict(extra="forbid")

    condition_id: str = Field(..., min_length=2, description="e.g. COND-01")
    requirement_id: str = Field(..., min_length=2)
    istqb_technique: str = Field(..., min_length=2)
    test_type: Literal["Functional", "Validation", "Negative", "Boundary", "Edge Case"]
    expected_behavior: str = Field(..., min_length=3)
    evidence: list[EvidenceCitation] = Field(..., min_length=1)

    @field_validator("test_type", mode="before")
    @classmethod
    def _clean_tt(cls, v: Any) -> str:
        return _normalize_test_type(v)


class TestCaseReviewBlindOutput(BaseModel):
    """Agent 04 Pass 4A output: independent expected coverage conditions."""

    model_config = ConfigDict(extra="forbid")

    expected_conditions: list[BlindTestCondition] = Field(..., min_length=1)


class TCReviewFinding(BaseModel):
    """Finding from Agent 04 Pass 4B / Step 9 comparing Test Cases against Baseline & SRS."""

    model_config = ConfigDict(extra="forbid")

    finding_id: str = Field(..., min_length=2, description="e.g. TF-01")
    defect_origin: Literal["AGENT_DEFECT", "SPEC_GAP"]
    finding_type: Literal[
        "MISSING_CASE",
        "DUPLICATE_PAIR",
        "WRONG_EXPECTED_RESULT",
        "UNEXECUTABLE_STEPS",
        "MISSING_COVERAGE_MAPPING",
        "HALLUCINATED_EXPECTATION",
        "INVENTED_FLOW",
        "UNGROUNDED_STEP",
        "AMBIGUOUS_SPEC",
    ]
    severity: Literal["CRITICAL", "HIGH", "MEDIUM", "LOW"]
    affected_test_case_ids: list[str] = Field(default_factory=list)
    affected_requirement_id: Optional[str] = None
    description: str = Field(..., min_length=3)
    recommended_action: str = Field(..., min_length=3)
    evidence: list[EvidenceCitation] = Field(default_factory=list)


class TestCaseReviewAuditOutput(BaseModel):
    """Agent 04 Pass 4B / Step 9 output."""

    model_config = ConfigDict(extra="forbid")

    overall_verdict: Literal["APPROVED", "NEEDS_REVISION"]
    findings: list[TCReviewFinding] = Field(default_factory=list)
    clarification_questions: list[ClarificationQuestion] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Fix Tickets, Change History, Coverage, Orchestrator State
# ---------------------------------------------------------------------------


class ActionableFixTicket(BaseModel):
    """Validated AGENT_DEFECT ticket passed from ORCH-03 to Agent 02 Step 8."""

    ticket_id: str
    source_finding_id: str
    finding_type: str
    severity: str
    affected_test_case_ids: list[str] = Field(default_factory=list)
    affected_requirement_id: Optional[str] = None
    instruction: str
    evidence: list[EvidenceCitation] = Field(default_factory=list)
    evidence_verified: bool = True
    status: Literal["OPEN", "RESOLVED", "DISPUTED", "NEEDS_QA_DECISION"] = "OPEN"
    qa_decision_note: str = ""


class ChangeHistoryEntry(BaseModel):
    """Immutable audit trail entry persisted in SQLite and Excel Audit Trail."""

    run_id: str
    round_num: int
    step_name: str
    entity_type: Literal["REQUIREMENT", "TEST_SCENARIO", "TEST_CASE", "TICKET", "RUN"]
    entity_id: str
    action: str
    summary: str
    ticket_id: Optional[str] = None
    actor: str
    timestamp: str = Field(default_factory=utc_now_iso)


class RTMRow(BaseModel):
    """One row of the deterministic Requirement Traceability Matrix."""

    requirement_id: str
    title: str
    category: str
    test_scenario_ids: list[str] = Field(default_factory=list)
    test_case_ids: list[str] = Field(default_factory=list)
    is_covered: bool


class CoverageMetrics(BaseModel):
    """Pure Python coverage report computed by ORCH-04."""

    total_requirements: int
    covered_requirements: int
    uncovered_requirement_ids: list[str] = Field(default_factory=list)
    requirement_coverage_pct: float
    total_scenarios: int
    total_test_cases: int
    by_test_type: dict[str, int] = Field(default_factory=dict)
    by_priority: dict[str, int] = Field(default_factory=dict)
    by_review_status: dict[str, int] = Field(default_factory=dict)
    open_spec_gaps_count: int = 0
    unverified_claims_count: int = 0
    needs_qa_decision_count: int = 0
    rtm_rows: list[RTMRow] = Field(default_factory=list)


class WorkflowStep(str, Enum):
    """Fine-grained states of the Stateful State Machine."""

    STEP_1_INGEST = "STEP_1_INGEST"
    STEP_2_REQ_ANALYSIS = "STEP_2_REQ_ANALYSIS"
    STEP_3A_REQ_REVIEW_BLIND = "STEP_3A_REQ_REVIEW_BLIND"
    STEP_3B_REQ_REVIEW_AUDIT = "STEP_3B_REQ_REVIEW_AUDIT"
    STEP_4_VERIFY_AND_GATE1 = "STEP_4_VERIFY_AND_GATE1"
    STEP_5_TC_GENERATION = "STEP_5_TC_GENERATION"
    STEP_6A_TC_REVIEW_BLIND = "STEP_6A_TC_REVIEW_BLIND"
    STEP_6B_TC_REVIEW_AUDIT = "STEP_6B_TC_REVIEW_AUDIT"
    STEP_7_AGGREGATE_TICKETS = "STEP_7_AGGREGATE_TICKETS"
    STEP_8_DELTA_REVISION = "STEP_8_DELTA_REVISION"
    STEP_9_DELTA_REVIEW = "STEP_9_DELTA_REVIEW"
    STEP_9_5_AUTO_ASSESSMENT = "STEP_9_5_AUTO_ASSESSMENT"
    STEP_10_COVERAGE_AND_EXPORT = "STEP_10_COVERAGE_AND_EXPORT"


# ---------------------------------------------------------------------------
# Mobile Technical Context & Agent 05 Automation Feasibility
# ---------------------------------------------------------------------------


class MobileTechnicalContext(BaseModel):
    """Optional user-provided Mobile technical context for Step 9.5 assessment."""

    model_config = ConfigDict(extra="forbid")

    target_platform: Literal["Android", "iOS", "Both", "Chưa rõ"] = "Chưa rõ"
    app_tech: Literal["Native (Kotlin/Swift)", "Flutter", "React Native", "Chưa rõ"] = "Chưa rõ"
    has_test_ids: Literal["Có", "Không", "Chưa rõ"] = "Chưa rõ"
    has_staging_mocks: Literal["Có", "Một phần", "Không", "Chưa rõ"] = "Chưa rõ"
    notes: str = ""


class AutomationAssessmentItem(BaseModel):
    """Per-TestCase Mobile Automation Feasibility assessment emitted by Agent 05."""

    model_config = ConfigDict(extra="forbid")

    tc_id: str = Field(..., min_length=2)
    automation_feasibility: Literal[
        "AUTOMATABLE",
        "PARTIALLY_AUTOMATABLE",
        "MANUAL_ONLY",
        "NEEDS_TECH_CLARIFICATION",
    ]
    recommended_test_layer: Literal["MOBILE_UI", "API_LEVEL", "HYBRID_API_UI", "MANUAL"]
    automation_priority: Literal["High", "Medium", "Low", "N/A"]
    feasibility_reason: str = Field(..., min_length=3)
    prerequisites_or_blockers: list[str] = Field(default_factory=list)
    clarification_needed_for_auto: str = ""

    @field_validator("prerequisites_or_blockers", mode="before")
    @classmethod
    def _coerce_blockers(cls, v: Any) -> list[str]:
        return _coerce_str_list(v)


class AutomationAssessmentOutput(BaseModel):
    """Agent 05 output assessing every final Test Case."""

    model_config = ConfigDict(extra="forbid")

    assessments: list[AutomationAssessmentItem] = Field(default_factory=list)


class AutomationSummaryMetrics(BaseModel):
    """Pure-Python deterministic Automation Feasibility metrics (core/automation_rules.py)."""

    total_assessed: int = 0
    counts_by_feasibility: dict[str, int] = Field(default_factory=dict)
    counts_by_layer: dict[str, int] = Field(default_factory=dict)
    automatable_rate_by_priority: dict[str, dict[str, Any]] = Field(default_factory=dict)
    automatable_rate_by_test_type: dict[str, dict[str, Any]] = Field(default_factory=dict)
    rule_overrides_applied: list[str] = Field(default_factory=list)


class RunStatus(str, Enum):
    """Execution status persisted in SQLite runs table."""

    RUNNING = "RUNNING"
    WAITING_FOR_WEB_RESPONSE = "WAITING_FOR_WEB_RESPONSE"
    WAITING_GATE_1_HITL = "WAITING_GATE_1_HITL"
    WAITING_GATE_2_QA_DECISION = "WAITING_GATE_2_QA_DECISION"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class WebBridgeTask(BaseModel):
    """Pending WEB_BRIDGE payload persisted while awaiting human paste."""

    agent_id: str
    pass_name: str
    ui_label: str
    target_platform: str
    schema_name: str
    composed_prompt: str
    last_error: Optional[str] = None
    repair_prompt: Optional[str] = None
    last_raw_response: Optional[str] = None
    created_at: str = Field(default_factory=utc_now_iso)


class GenerationSettings(BaseModel):
    """Controls Test Case batch sharding and ISTQB depth."""

    model_config = ConfigDict(extra="forbid")

    depth_mode: Literal["DEEP_ISTQB", "STANDARD"] = "DEEP_ISTQB"
    batch_size: int = Field(default=3, ge=1, le=20)


class FigmaSourceConfig(BaseModel):
    """Per-project Figma links, REST token env var, and offline export files."""

    model_config = ConfigDict(extra="forbid")

    urls: list[str] = Field(default_factory=list)
    access_mode: Literal["AUTO", "REST_API", "OFFLINE_EXPORT"] = "AUTO"
    token_env_var: str = "FIGMA_ACCESS_TOKEN"
    export_files: list[str] = Field(default_factory=list)


class ProjectConfig(BaseModel):
    """Dedicated per-project manifest stored at projects/<project_id>/project.yaml."""

    model_config = ConfigDict(extra="forbid")

    project_id: str = Field(..., min_length=2)
    name: str = Field(..., min_length=2)
    description: str = ""
    app_type: Literal["Mobile App", "Web App", "API / Backend", "Multi-Platform"] = "Mobile App"
    mobile_context: MobileTechnicalContext = Field(default_factory=MobileTechnicalContext)
    generation_settings: GenerationSettings = Field(default_factory=GenerationSettings)
    srs_files: list[str] = Field(default_factory=list)
    system_design_files: list[str] = Field(default_factory=list)
    figma: FigmaSourceConfig = Field(default_factory=FigmaSourceConfig)
    created_at: str = Field(default_factory=utc_now_iso)
    updated_at: str = Field(default_factory=utc_now_iso)


class FigmaAccessReport(BaseModel):
    """Status report of accessing a Figma URL without bypassing auth."""

    url: str
    file_key: Optional[str] = None
    node_id: Optional[str] = None
    status: Literal[
        "ACCESSIBLE",
        "AUTH_REQUIRED",
        "ACCESS_DENIED",
        "INVALID_URL",
        "OFFLINE_ONLY",
        "ERROR",
    ]
    message: str
    frames_extracted: int = 0


class SourceInspectionItem(BaseModel):
    """Inspection entry for one source file or Figma URL."""

    source_kind: Literal["SRS", "SYSTEM_DESIGN", "FIGMA"]
    source_name: str
    format_or_type: str
    readable: bool
    anchor_count: int = 0
    status: str
    notes: str = ""


class MultiSourceSnapshot(BaseModel):
    """Combined anchored snapshot across SRS, System Design, and Figma for a Project run."""

    bundle_id: str
    project_id: Optional[str] = None
    created_at: str = Field(default_factory=utc_now_iso)
    srs_blocks: list[AnchoredBlock] = Field(default_factory=list)
    system_design_blocks: list[AnchoredBlock] = Field(default_factory=list)
    figma_blocks: list[AnchoredBlock] = Field(default_factory=list)
    figma_reports: list[FigmaAccessReport] = Field(default_factory=list)
    inspection_items: list[SourceInspectionItem] = Field(default_factory=list)

    def all_blocks(self) -> list[AnchoredBlock]:
        return [*self.srs_blocks, *self.system_design_blocks, *self.figma_blocks]

    def to_anchored_text(self) -> str:
        """Render grouped anchored sections cleanly for LLM prompts."""
        sections: list[str] = []
        if self.srs_blocks:
            sections.append("### SOURCE 1: SRS DOCUMENT")
            sections.extend(f"[{b.anchor_id}] {b.text}" for b in self.srs_blocks)
        if self.system_design_blocks:
            sections.append("")
            sections.append("### SOURCE 2: SYSTEM DESIGN (ARCHITECTURE / API / DB)")
            sections.extend(f"[{b.anchor_id}] {b.text}" for b in self.system_design_blocks)
        if self.figma_blocks:
            sections.append("")
            sections.append("### SOURCE 3: FIGMA DESIGN (SCREENS / UI / INTERACTIONS / STATES)")
            sections.extend(f"[{b.anchor_id}] {b.text}" for b in self.figma_blocks)
        return "\n".join(sections).strip()

    def to_document_snapshot(self, filename: str = "multi_source_bundle") -> DocumentSnapshot:
        """Convert into unified DocumentSnapshot compatible with ORCH-02 & FinalReportBundle."""
        combined = self.all_blocks()
        digest = hashlib.sha256(self.to_anchored_text().encode("utf-8")).hexdigest() if combined else ""
        return DocumentSnapshot(
            doc_id=self.bundle_id,
            filename=filename,
            file_hash=digest,
            version="v0",
            created_at=self.created_at,
            blocks=combined,
        )


class FinalReportBundle(BaseModel):
    """Top-level JSON export generated in Step 10."""

    run_id: str
    project_id: Optional[str] = None
    generated_at: str = Field(default_factory=utc_now_iso)
    document: DocumentSnapshot
    baseline: ApprovedReqBaseline
    coverage: CoverageMetrics
    test_scenarios: list[TestScenario]
    test_cases: list[TestCase]
    fix_tickets: list[ActionableFixTicket]
    change_history: list[ChangeHistoryEntry]
    mobile_context: Optional[MobileTechnicalContext] = None
    automation_assessments: list[AutomationAssessmentItem] = Field(default_factory=list)
    automation_summary: Optional[AutomationSummaryMetrics] = None
    multi_source: Optional[MultiSourceSnapshot] = None
