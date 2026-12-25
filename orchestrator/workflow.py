"""10-Step Stateful QA Orchestrator (Maker-Checker + Dual-Mode Pause/Resume + 2-Loop Guardrail)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable, Type

from pydantic import BaseModel

from core.aggregator import (
    aggregate_tc_fix_tickets,
    apply_delta_revision,
    build_gate1_gaps_and_defects,
    lock_approved_baseline,
)
from core.automation_rules import enforce_automation_rules
from core.coverage import calculate_coverage
from core.database import DatabaseManager
from core.exporter import export_final_excel, export_final_json
from core.ingestion import ingest_document, ingest_uploaded_bytes
from core.project_manager import ProjectManager
from core.schemas import (
    ActionableFixTicket,
    ApprovedReqBaseline,
    AutomationAssessmentItem,
    AutomationAssessmentOutput,
    AutomationSummaryMetrics,
    ChangeHistoryEntry,
    ClarificationQuestion,
    DocumentSnapshot,
    FinalReportBundle,
    GenerationSettings,
    MobileTechnicalContext,
    MultiSourceSnapshot,
    ProjectConfig,
    ReqReviewFinding,
    RequirementAnalysisOutput,
    RequirementReviewAuditOutput,
    RequirementReviewBlindOutput,
    ResolvedGapItem,
    RunStatus,
    TestCase,
    TestCaseDeltaOutput,
    TestCaseDesignOutput,
    TestCaseReviewAuditOutput,
    TestCaseReviewBlindOutput,
    TestScenario,
    UserClarificationSnapshot,
    WebBridgeTask,
    WorkflowStep,
)
from core.verifier import EvidenceVerifier
from llm.prompt_builder import parse_and_validate
from llm.router import (
    DualModeLLMRouter,
    LLMExecutionError,
    MissingCredentialsError,
    WebBridgePauseException,
)


STEP_SCHEMA_MAP: dict[WorkflowStep, Type[BaseModel]] = {
    WorkflowStep.STEP_2_REQ_ANALYSIS: RequirementAnalysisOutput,
    WorkflowStep.STEP_3A_REQ_REVIEW_BLIND: RequirementReviewBlindOutput,
    WorkflowStep.STEP_3B_REQ_REVIEW_AUDIT: RequirementReviewAuditOutput,
    WorkflowStep.STEP_5_TC_GENERATION: TestCaseDesignOutput,
    WorkflowStep.STEP_6A_TC_REVIEW_BLIND: TestCaseReviewBlindOutput,
    WorkflowStep.STEP_6B_TC_REVIEW_AUDIT: TestCaseReviewAuditOutput,
    WorkflowStep.STEP_8_DELTA_REVISION: TestCaseDeltaOutput,
    WorkflowStep.STEP_9_DELTA_REVIEW: TestCaseReviewAuditOutput,
    WorkflowStep.STEP_9_5_AUTO_ASSESSMENT: AutomationAssessmentOutput,
}

STEP_NUM_MAP: dict[WorkflowStep, int] = {
    WorkflowStep.STEP_1_INGEST: 1,
    WorkflowStep.STEP_2_REQ_ANALYSIS: 2,
    WorkflowStep.STEP_3A_REQ_REVIEW_BLIND: 3,
    WorkflowStep.STEP_3B_REQ_REVIEW_AUDIT: 3,
    WorkflowStep.STEP_4_VERIFY_AND_GATE1: 4,
    WorkflowStep.STEP_5_TC_GENERATION: 5,
    WorkflowStep.STEP_6A_TC_REVIEW_BLIND: 6,
    WorkflowStep.STEP_6B_TC_REVIEW_AUDIT: 6,
    WorkflowStep.STEP_7_AGGREGATE_TICKETS: 7,
    WorkflowStep.STEP_8_DELTA_REVISION: 8,
    WorkflowStep.STEP_9_DELTA_REVIEW: 9,
    WorkflowStep.STEP_9_5_AUTO_ASSESSMENT: 9,
    WorkflowStep.STEP_10_COVERAGE_AND_EXPORT: 10,
}


class QAOrchestrator:
    """Deterministic state machine driving the 10-step Multi-Agent Maker-Checker workflow."""

    def __init__(
        self,
        *,
        db: DatabaseManager,
        config_path: str | Path = "config/agents_config.yaml",
        export_dir: str | Path = "data/exports",
        completion_fn: Callable[..., Any] | None = None,
        sleep_fn: Callable[[float], None] | None = None,
    ) -> None:
        self.db = db
        self.config_path = Path(config_path)
        self.export_dir = Path(export_dir)
        self.completion_fn = completion_fn
        self.sleep_fn = sleep_fn

    def _make_router(self, overrides: dict[str, Any] | None = None) -> DualModeLLMRouter:
        kwargs: dict[str, Any] = {
            "config_path": self.config_path,
            "overrides": overrides,
            "completion_fn": self.completion_fn,
        }
        if self.sleep_fn is not None:
            kwargs["sleep_fn"] = self.sleep_fn
        return DualModeLLMRouter(**kwargs)

    def _make_verifier(self, router: DualModeLLMRouter) -> EvidenceVerifier:
        threshold = float(router.workflow_settings.get("evidence_fuzzy_threshold", 80.0))
        return EvidenceVerifier(threshold=threshold)

    # ------------------------------------------------------------------
    # Step 1: Document Ingestion -> v0 Snapshot
    # ------------------------------------------------------------------

    def start_run_from_file(
        self,
        file_path: str | Path,
        agent_overrides: dict[str, dict[str, Any]] | None = None,
        mobile_context: MobileTechnicalContext | None = None,
        generation_settings: GenerationSettings | None = None,
    ) -> str:
        """Step 1: Ingest document from disk, persist DOCUMENT_V0, and queue Step 2."""
        snapshot = ingest_document(file_path)
        return self._create_run_with_snapshot(
            snapshot,
            agent_overrides,
            mobile_context,
            generation_settings=generation_settings,
        )

    def start_run_from_bytes(
        self,
        filename: str,
        raw_bytes: bytes,
        upload_dir: str | Path = "data/uploads",
        agent_overrides: dict[str, dict[str, Any]] | None = None,
        mobile_context: MobileTechnicalContext | None = None,
        generation_settings: GenerationSettings | None = None,
    ) -> str:
        """Step 1: Ingest uploaded bytes, persist DOCUMENT_V0, and queue Step 2."""
        snapshot = ingest_uploaded_bytes(filename, raw_bytes, upload_dir)
        return self._create_run_with_snapshot(
            snapshot,
            agent_overrides,
            mobile_context,
            generation_settings=generation_settings,
        )

    def start_run_from_project(
        self,
        *,
        project_id: str,
        project_manager: ProjectManager,
        agent_overrides: dict[str, dict[str, Any]] | None = None,
        http_get_fn: Callable[..., Any] | None = None,
    ) -> str:
        """Step 1 (Multi-Source): Inspect & ingest all SRS, System Design, and Figma sources of a Project."""
        cfg = project_manager.load_project(project_id)
        multi_source = project_manager.inspect_and_ingest_project(
            project_id,
            http_get_fn=http_get_fn,
        )
        doc_snapshot = multi_source.to_document_snapshot(filename=f"project:{cfg.project_id}")
        if not doc_snapshot.blocks:
            raise ValueError(
                f"Project '{cfg.name}' chưa có nội dung nguồn đọc được (SRS / System Design / Figma)."
            )
        return self._create_run_with_snapshot(
            doc_snapshot,
            agent_overrides,
            cfg.mobile_context,
            generation_settings=cfg.generation_settings,
            project_config=cfg,
            multi_source=multi_source,
        )

    def _create_run_with_snapshot(
        self,
        snapshot: DocumentSnapshot,
        agent_overrides: dict[str, dict[str, Any]] | None,
        mobile_context: MobileTechnicalContext | None = None,
        *,
        generation_settings: GenerationSettings | None = None,
        project_config: ProjectConfig | None = None,
        multi_source: MultiSourceSnapshot | None = None,
    ) -> str:
        router = self._make_router(agent_overrides)
        effective_cfg = router.get_effective_agent_overrides()
        run_id = self.db.create_run(
            doc_filename=snapshot.filename,
            doc_id=snapshot.doc_id,
            agent_configs=effective_cfg,
            project_id=project_config.project_id if project_config else None,
        )
        self.db.save_snapshot(run_id, 1, "DOCUMENT_V0", "v0", snapshot)
        if multi_source is not None:
            self.db.save_snapshot(run_id, 1, "MULTI_SOURCE_V0", "v0", multi_source)
        if project_config is not None:
            self.db.save_snapshot(run_id, 1, "PROJECT_CONFIG", "v1", project_config)
        if mobile_context is not None:
            self.db.save_snapshot(run_id, 1, "MOBILE_TECH_CONTEXT", "v1", mobile_context)
        if generation_settings is not None:
            self.db.save_snapshot(run_id, 1, "GENERATION_SETTINGS", "v1", generation_settings)
        self.db.add_change_history(
            ChangeHistoryEntry(
                run_id=run_id,
                round_num=0,
                step_name="STEP_1_INGEST",
                entity_type="RUN",
                entity_id=snapshot.doc_id,
                action="INGESTED",
                summary=(
                    f"Ingested '{snapshot.filename}' into {len(snapshot.blocks)} immutable anchored blocks"
                    + (
                        f" (SRS={len(multi_source.srs_blocks)}, SYS={len(multi_source.system_design_blocks)}, FIG={len(multi_source.figma_blocks)})."
                        if multi_source
                        else "."
                    )
                ),
                actor="ORCH-01",
            )
        )
        self.db.update_run_state(
            run_id,
            current_step=WorkflowStep.STEP_2_REQ_ANALYSIS,
            status=RunStatus.RUNNING,
        )
        return run_id

    def update_mobile_context(
        self,
        run_id: str,
        mobile_context: MobileTechnicalContext,
    ) -> None:
        """Persist or update MobileTechnicalContext for an existing run."""
        self._require_run(run_id)
        self.db.save_snapshot(run_id, 1, "MOBILE_TECH_CONTEXT", "v1", mobile_context)

    def update_run_agent_configs(
        self,
        run_id: str,
        agent_overrides: dict[str, dict[str, Any]],
    ) -> dict[str, Any]:
        """Update per-agent mode/model/web_target dynamically from Streamlit UI."""
        run = self._require_run(run_id)
        merged_overrides = {
            aid: dict(cfg) for aid, cfg in run["agent_configs"].items()
        }
        for aid, patch in agent_overrides.items():
            merged_overrides.setdefault(aid, {}).update(
                {k: v for k, v in patch.items() if v is not None}
            )
        router = self._make_router(merged_overrides)
        effective = router.get_effective_agent_overrides()

        pending: WebBridgeTask | None = run["pending_web_task"]
        new_status = run["status"]
        # If run was paused for WEB_BRIDGE and user switched that agent to API_AUTO, clear web task to resume
        if (
            run["status"] == RunStatus.WAITING_FOR_WEB_RESPONSE.value
            and pending is not None
            and effective.get(pending.agent_id, {}).get("mode") == "API_AUTO"
        ):
            pending = None
            new_status = RunStatus.RUNNING.value

        self.db.update_run_state(
            run_id,
            agent_configs=effective,
            pending_web_task=pending,
            status=new_status,
            error_message=None,
        )
        return self._require_run(run_id)

    # ------------------------------------------------------------------
    # Execution Loop (Runs until Pause, Gate, or Completion)
    # ------------------------------------------------------------------

    def run_until_pause_or_complete(self, run_id: str) -> dict[str, Any]:
        """Advance the stateful workflow deterministically until WEB_BRIDGE pause, HITL gate, or completion."""
        while True:
            run = self._require_run(run_id)
            status = run["status"]
            if status in {
                RunStatus.WAITING_FOR_WEB_RESPONSE.value,
                RunStatus.WAITING_GATE_1_HITL.value,
                RunStatus.WAITING_GATE_2_QA_DECISION.value,
                RunStatus.COMPLETED.value,
            }:
                return run

            step = WorkflowStep(run["current_step"])
            router = self._make_router(run["agent_configs"])
            verifier = self._make_verifier(router)

            try:
                if step == WorkflowStep.STEP_2_REQ_ANALYSIS:
                    self._exec_step_2(run_id, router, verifier)
                elif step == WorkflowStep.STEP_3A_REQ_REVIEW_BLIND:
                    self._exec_step_3a(run_id, router)
                elif step == WorkflowStep.STEP_3B_REQ_REVIEW_AUDIT:
                    self._exec_step_3b(run_id, router)
                elif step == WorkflowStep.STEP_4_VERIFY_AND_GATE1:
                    self._exec_step_4(run_id, verifier)
                elif step == WorkflowStep.STEP_5_TC_GENERATION:
                    self._exec_step_5(run_id, router, verifier)
                elif step == WorkflowStep.STEP_6A_TC_REVIEW_BLIND:
                    self._exec_step_6a(run_id, router)
                elif step == WorkflowStep.STEP_6B_TC_REVIEW_AUDIT:
                    self._exec_step_6b(run_id, router)
                elif step == WorkflowStep.STEP_7_AGGREGATE_TICKETS:
                    self._exec_step_7(run_id, router, verifier)
                elif step == WorkflowStep.STEP_8_DELTA_REVISION:
                    self._exec_step_8(run_id, router, verifier)
                elif step == WorkflowStep.STEP_9_DELTA_REVIEW:
                    self._exec_step_9(run_id, router, verifier)
                elif step == WorkflowStep.STEP_9_5_AUTO_ASSESSMENT:
                    self._exec_step_9_5(run_id, router)
                elif step == WorkflowStep.STEP_10_COVERAGE_AND_EXPORT:
                    self._exec_step_10(run_id)
            except WebBridgePauseException as pause:
                self.db.log_llm_invocation(
                    run_id=run_id,
                    agent_id=pause.task.agent_id,
                    pass_name=pause.task.pass_name,
                    mode="WEB_BRIDGE",
                    provider_or_target=pause.task.target_platform,
                    status="WAITING_FOR_WEB_RESPONSE",
                    prompt_text=pause.task.composed_prompt,
                )
                self.db.update_run_state(
                    run_id,
                    status=RunStatus.WAITING_FOR_WEB_RESPONSE,
                    pending_web_task=pause.task,
                    error_message=None,
                )
                return self._require_run(run_id)
            except (MissingCredentialsError, LLMExecutionError, Exception) as exc:
                self.db.update_run_state(
                    run_id,
                    status=RunStatus.FAILED,
                    error_message=str(exc),
                )
                return self._require_run(run_id)

    def resume_after_error(self, run_id: str) -> dict[str, Any]:
        """Reset FAILED status back to RUNNING on current_step and retry execution."""
        run = self._require_run(run_id)
        if run["status"] == RunStatus.FAILED.value:
            self.db.update_run_state(run_id, status=RunStatus.RUNNING, error_message=None)
        return self.run_until_pause_or_complete(run_id)

    # ------------------------------------------------------------------
    # WEB_BRIDGE Human-Relayed Response Submission & Validation
    # ------------------------------------------------------------------

    def submit_web_bridge_response(
        self,
        run_id: str,
        raw_response: str,
    ) -> tuple[bool, dict[str, Any]]:
        """Parse, Pydantic-validate, verify ORCH-02, and resume workflow after WEB_BRIDGE paste."""
        run = self._require_run(run_id)
        if run["status"] != RunStatus.WAITING_FOR_WEB_RESPONSE.value or not run["pending_web_task"]:
            raise ValueError(f"Run {run_id} is not waiting for a WEB_BRIDGE response.")

        step = WorkflowStep(run["current_step"])
        pending: WebBridgeTask = run["pending_web_task"]
        schema_cls = STEP_SCHEMA_MAP[step]

        parsed, error_details, repair_prompt = parse_and_validate(raw_response, schema_cls)
        if parsed is None:
            pending.last_error = error_details
            pending.repair_prompt = repair_prompt
            pending.last_raw_response = raw_response
            self.db.log_llm_invocation(
                run_id=run_id,
                agent_id=pending.agent_id,
                pass_name=pending.pass_name,
                mode="WEB_BRIDGE",
                provider_or_target=pending.target_platform,
                status="VALIDATION_FAILED",
                prompt_text=pending.composed_prompt,
                response_text=raw_response,
                error_text=error_details,
            )
            self.db.update_run_state(run_id, pending_web_task=pending)
            return False, self._require_run(run_id)

        self.db.log_llm_invocation(
            run_id=run_id,
            agent_id=pending.agent_id,
            pass_name=pending.pass_name,
            mode="WEB_BRIDGE",
            provider_or_target=pending.target_platform,
            status="SUCCESS",
            prompt_text=pending.composed_prompt,
            response_text=raw_response,
        )

        router = self._make_router(run["agent_configs"])
        verifier = self._make_verifier(router)
        self._commit_step_artifact(run_id, step, parsed, verifier)
        return True, self.run_until_pause_or_complete(run_id)

    # ------------------------------------------------------------------
    # Gate 1 (HITL) & Gate 2 (NEEDS_QA_DECISION) Resolutions
    # ------------------------------------------------------------------

    def submit_gate1_resolution(
        self,
        run_id: str,
        user_resolutions: dict[str, dict[str, Any]] | None = None,
        user_clarification_inputs: dict[str, dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Confirm BA/PO answers for SPEC_GAP & ClarificationQuestions, emit [USER-ANS-xxx], and lock Baseline."""
        run = self._require_run(run_id)
        if run["status"] != RunStatus.WAITING_GATE_1_HITL.value:
            raise ValueError(f"Run {run_id} is not waiting at Gate 1 HITL.")

        gate1_snap = self.db.get_latest_snapshot(run_id, "GATE1_PENDING")
        if gate1_snap is None:
            raise ValueError("Missing GATE1_PENDING snapshot.")
        payload = gate1_snap["payload"]

        req_analysis = RequirementAnalysisOutput.model_validate(
            self.db.get_latest_snapshot(run_id, "REQ_ANALYSIS_V1")["payload"]
        )
        gaps = [ResolvedGapItem.model_validate(g) for g in payload.get("gaps", [])]
        clarification_questions = [
            ClarificationQuestion.model_validate(q)
            for q in payload.get("clarification_questions", [])
        ]
        defects = [ReqReviewFinding.model_validate(d) for d in payload.get("agent_defects", [])]
        unverified_notes = list(payload.get("unverified_notes", []))

        baseline, clarification_snapshot = lock_approved_baseline(
            req_analysis=req_analysis,
            gaps=gaps,
            clarification_questions=clarification_questions,
            agent_defects=defects,
            unverified_notes=unverified_notes,
            user_resolutions=user_resolutions,
            user_clarification_inputs=user_clarification_inputs,
        )
        self.db.save_snapshot(run_id, 4, "USER_CLARIFICATIONS", clarification_snapshot.version, clarification_snapshot)
        self.db.save_snapshot(run_id, 4, "APPROVED_BASELINE", baseline.baseline_version, baseline)
        self.db.add_change_history(
            ChangeHistoryEntry(
                run_id=run_id,
                round_num=0,
                step_name="STEP_4_VERIFY_AND_GATE1",
                entity_type="REQUIREMENT",
                entity_id="APPROVED_BASELINE",
                action="BASELINE_LOCKED",
                summary=(
                    f"Locked {len(baseline.requirements)} requirement(s), "
                    f"{len(clarification_snapshot.items)} clarification item(s), "
                    f"{len(clarification_snapshot.skipped_req_ids)} skipped branch(es)."
                ),
                actor="Human QA / BA",
            )
        )
        self.db.update_run_state(
            run_id,
            current_step=WorkflowStep.STEP_5_TC_GENERATION,
            status=RunStatus.RUNNING,
        )
        return self.run_until_pause_or_complete(run_id)

    def submit_gate2_qa_decisions(
        self,
        run_id: str,
        decisions: dict[str, dict[str, str]],
    ) -> dict[str, Any]:
        """Resolve remaining NEEDS_QA_DECISION tickets after 2 loops and advance to Step 9.5."""
        run = self._require_run(run_id)
        if run["status"] != RunStatus.WAITING_GATE_2_QA_DECISION.value:
            raise ValueError(f"Run {run_id} is not waiting at Gate 2 QA Decision.")

        tickets = self._load_fix_tickets(run_id)
        test_cases = self._load_current_test_cases(run_id)
        tc_by_id = {tc.test_case_id: tc for tc in test_cases}

        updated_tickets: list[ActionableFixTicket] = []
        for tkt in tickets:
            t_copy = tkt.model_copy(deep=True)
            if t_copy.status == "NEEDS_QA_DECISION":
                dec = decisions.get(t_copy.ticket_id, {})
                choice = dec.get("decision", "APPROVE_AS_IS").upper()
                note = dec.get("note", "").strip()
                t_copy.qa_decision_note = note or choice
                if choice in {"SKIP_TEST_CASE", "REJECT_INVENTED"}:
                    for tc_id in t_copy.affected_test_case_ids:
                        if choice == "REJECT_INVENTED" and tc_id in tc_by_id:
                            tc_by_id[tc_id].review_status = "REJECTED_INVENTED"
                            tc_by_id[tc_id].reviewer_comments = note or f"[QA Rejected Invented] {t_copy.instruction}"
                        else:
                            tc_by_id.pop(tc_id, None)
                    t_copy.status = "RESOLVED"
                elif choice == "MARK_APPROVED":
                    for tc_id in t_copy.affected_test_case_ids:
                        if tc_id in tc_by_id:
                            tc_by_id[tc_id].review_status = "APPROVED"
                            if note:
                                tc_by_id[tc_id].reviewer_comments = note
                    t_copy.status = "RESOLVED"
                else:
                    for tc_id in t_copy.affected_test_case_ids:
                        if tc_id in tc_by_id:
                            tc_by_id[tc_id].review_status = "APPROVED"
                            tc_by_id[tc_id].reviewer_comments = (
                                f"[QA Decision: {choice}] {note or t_copy.instruction}"
                            )
                    t_copy.status = "RESOLVED"

                self.db.add_change_history(
                    ChangeHistoryEntry(
                        run_id=run_id,
                        round_num=run["revision_round"],
                        step_name="STEP_9_DELTA_REVIEW",
                        entity_type="TICKET",
                        entity_id=t_copy.ticket_id,
                        action=f"QA_DECISION_{choice}",
                        summary=t_copy.qa_decision_note,
                        ticket_id=t_copy.ticket_id,
                        actor="Senior QA (Human)",
                    )
                )
            updated_tickets.append(t_copy)

        self.db.save_snapshot(
            run_id,
            9,
            "FIX_TICKETS",
            f"round_{run['revision_round']}_resolved",
            [t.model_dump() for t in updated_tickets],
        )
        self.db.save_snapshot(
            run_id,
            9,
            "CURRENT_TEST_CASES",
            f"round_{run['revision_round']}_qa_decided",
            [tc.model_dump() for tc in tc_by_id.values()],
        )
        self.db.update_run_state(
            run_id,
            current_step=WorkflowStep.STEP_9_5_AUTO_ASSESSMENT,
            status=RunStatus.RUNNING,
        )
        return self.run_until_pause_or_complete(run_id)

    # ------------------------------------------------------------------
    # Step Implementations (1..10)
    # ------------------------------------------------------------------

    def _exec_step_2(
        self,
        run_id: str,
        router: DualModeLLMRouter,
        verifier: EvidenceVerifier,
    ) -> None:
        anchored_text = self._load_anchored_text(run_id)
        parsed, meta = router.run_pass(
            agent_id="agent_01",
            pass_name="single",
            context_sections=[
                ("ANCHORED MULTI-SOURCE DOCUMENTS (v0)", anchored_text),
            ],
            schema_cls=RequirementAnalysisOutput,
        )
        self._log_api_success(run_id, "agent_01", "single", meta)
        self._commit_step_artifact(run_id, WorkflowStep.STEP_2_REQ_ANALYSIS, parsed, verifier)

    def _exec_step_3a(self, run_id: str, router: DualModeLLMRouter) -> None:
        anchored_text = self._load_anchored_text(run_id)
        # Strict Blind Pass: NEVER send Agent 01's draft!
        parsed, meta = router.run_pass(
            agent_id="agent_03",
            pass_name="blind_pass",
            context_sections=[
                ("ANCHORED SOURCE DOCUMENTS (v0) — BLIND PASS ONLY", anchored_text),
            ],
            schema_cls=RequirementReviewBlindOutput,
        )
        self._log_api_success(run_id, "agent_03", "blind_pass", meta)
        self._commit_step_artifact(run_id, WorkflowStep.STEP_3A_REQ_REVIEW_BLIND, parsed, None)

    def _exec_step_3b(self, run_id: str, router: DualModeLLMRouter) -> None:
        anchored_text = self._load_anchored_text(run_id)
        blind = RequirementReviewBlindOutput.model_validate(
            self.db.get_latest_snapshot(run_id, "REQ_REVIEW_BLIND")["payload"]
        )
        a1 = RequirementAnalysisOutput.model_validate(
            self.db.get_latest_snapshot(run_id, "REQ_ANALYSIS_V1")["payload"]
        )
        parsed, meta = router.run_pass(
            agent_id="agent_03",
            pass_name="audit_pass",
            context_sections=[
                ("ANCHORED SOURCE DOCUMENTS (v0)", anchored_text),
                ("YOUR PHASE 3A BLIND CHECKLIST", blind.model_dump_json(indent=2)),
                ("AGENT 01 REQUIREMENT ANALYSIS DRAFT (v1.0_draft)", a1.model_dump_json(indent=2)),
            ],
            schema_cls=RequirementReviewAuditOutput,
        )
        self._log_api_success(run_id, "agent_03", "audit_pass", meta)
        self._commit_step_artifact(run_id, WorkflowStep.STEP_3B_REQ_REVIEW_AUDIT, parsed, None)

    def _exec_step_4(self, run_id: str, verifier: EvidenceVerifier) -> None:
        doc = self._load_doc_snapshot(run_id)
        a1 = RequirementAnalysisOutput.model_validate(
            self.db.get_latest_snapshot(run_id, "REQ_ANALYSIS_V1")["payload"]
        )
        a3_audit = RequirementReviewAuditOutput.model_validate(
            self.db.get_latest_snapshot(run_id, "REQ_REVIEW_AUDIT")["payload"]
        )

        gaps, clarification_questions, agent_defects, unverified_notes, v_a1, v_a3 = build_gate1_gaps_and_defects(
            doc_snapshot=doc,
            req_analysis=a1,
            req_audit=a3_audit,
            verifier=verifier,
        )
        self.db.save_snapshot(
            run_id,
            4,
            "VERIFICATION_REQ",
            "v1",
            {
                "agent_01": v_a1.model_dump(),
                "agent_03": v_a3.model_dump(),
            },
        )

        if gaps or clarification_questions or agent_defects or unverified_notes:
            self.db.save_snapshot(
                run_id,
                4,
                "GATE1_PENDING",
                "v1",
                {
                    "gaps": [g.model_dump() for g in gaps],
                    "clarification_questions": [q.model_dump() for q in clarification_questions],
                    "agent_defects": [d.model_dump() for d in agent_defects],
                    "unverified_notes": unverified_notes,
                },
            )
            self.db.update_run_state(
                run_id,
                current_step=WorkflowStep.STEP_4_VERIFY_AND_GATE1,
                status=RunStatus.WAITING_GATE_1_HITL,
            )
            return

        # Clean SRS & clean review -> auto-lock ApprovedReqBaseline
        baseline, clarification_snapshot = lock_approved_baseline(
            req_analysis=a1,
            gaps=[],
            clarification_questions=[],
            agent_defects=[],
            unverified_notes=[],
        )
        self.db.save_snapshot(run_id, 4, "USER_CLARIFICATIONS", clarification_snapshot.version, clarification_snapshot)
        self.db.save_snapshot(run_id, 4, "APPROVED_BASELINE", baseline.baseline_version, baseline)
        self.db.add_change_history(
            ChangeHistoryEntry(
                run_id=run_id,
                round_num=0,
                step_name="STEP_4_VERIFY_AND_GATE1",
                entity_type="REQUIREMENT",
                entity_id="APPROVED_BASELINE",
                action="BASELINE_AUTO_LOCKED",
                summary=f"Auto-locked {len(baseline.requirements)} requirements (0 SPEC_GAPs, 0 clarification questions, 0 unverified claims).",
                actor="ORCH-02 / ORCH-03",
            )
        )
        self.db.update_run_state(
            run_id,
            current_step=WorkflowStep.STEP_5_TC_GENERATION,
            status=RunStatus.RUNNING,
        )

    def _exec_step_5(
        self,
        run_id: str,
        router: DualModeLLMRouter,
        verifier: EvidenceVerifier,
    ) -> None:
        anchored_text = self._load_anchored_text(run_id)
        baseline = self._load_baseline(run_id)
        clarifications = self._load_user_clarifications(run_id)
        gen_settings = self._load_generation_settings(run_id)

        skipped_set = {s.strip().upper() for s in baseline.skipped_req_ids}
        active_reqs = [
            r for r in baseline.requirements
            if r.requirement_id.strip().upper() not in skipped_set
        ]
        if not active_reqs:
            empty_out = TestCaseDesignOutput(test_scenarios=[], test_cases=[])
            self._commit_step_artifact(run_id, WorkflowStep.STEP_5_TC_GENERATION, empty_out, verifier)
            return

        bsize = max(1, int(gen_settings.batch_size))
        batches = [active_reqs[i : i + bsize] for i in range(0, len(active_reqs), bsize)]
        total_batches = len(batches)

        batch_state = self._load_step5_batch_state(run_id)
        batch_idx = int(batch_state.get("next_batch_idx", 0)) if batch_state else 0
        if batch_idx >= total_batches:
            batch_idx = 0
        target_reqs = batches[batch_idx]

        ui_label = (
            f"Bước 5 (Batch {batch_idx + 1}/{total_batches}) - Test Case Generation"
            if total_batches > 1
            else "Bước 5 - Test Case Generation"
        )

        sections = [
            (
                "WORKFLOW MODE",
                f"INITIAL GENERATION (Step 5) — Apply ISTQB techniques, obey Zero Flow Invention, skip skipped_req_ids, and generate all 15 mandatory fields.",
            ),
            (
                "GENERATION DEPTH",
                f"{gen_settings.depth_mode} — Generate thorough, granular Test Cases grounded in [SRS-...], [SYS-...], [FIG-...], and [USER-ANS-...].",
            ),
        ]
        if total_batches > 1:
            sections.append(
                (
                    "TARGET BATCH REQUIREMENTS",
                    json.dumps(
                        {
                            "batch": f"{batch_idx + 1}/{total_batches}",
                            "requirement_ids": [r.requirement_id for r in target_reqs],
                            "requirements": [r.model_dump() for r in target_reqs],
                        },
                        indent=2,
                        ensure_ascii=False,
                    ),
                )
            )
        sections.append(("APPROVED REQUIREMENT BASELINE", baseline.model_dump_json(indent=2)))
        if clarifications.items or clarifications.skipped_req_ids:
            sections.append(("USER CLARIFICATIONS & SKIPPED BRANCHES", clarifications.to_anchored_text()))
        sections.append(("ANCHORED SOURCE DOCUMENTS (v0)", anchored_text))

        parsed, meta = router.run_pass(
            agent_id="agent_02",
            pass_name="single",
            ui_label_override=ui_label,
            context_sections=sections,
            schema_cls=TestCaseDesignOutput,
        )
        self._log_api_success(run_id, "agent_02", f"single_b{batch_idx + 1}", meta)
        self._commit_step_artifact(run_id, WorkflowStep.STEP_5_TC_GENERATION, parsed, verifier)

    def _exec_step_6a(self, run_id: str, router: DualModeLLMRouter) -> None:
        anchored_text = self._load_anchored_text(run_id)
        baseline = self._load_baseline(run_id)
        clarifications = self._load_user_clarifications(run_id)
        sections = [
            ("APPROVED REQUIREMENT BASELINE — BLIND PASS ONLY", baseline.model_dump_json(indent=2)),
        ]
        if clarifications.items or clarifications.skipped_req_ids:
            sections.append(("USER CLARIFICATIONS & SKIPPED BRANCHES", clarifications.to_anchored_text()))
        sections.append(("ANCHORED SOURCE DOCUMENTS (v0)", anchored_text))
        # Strict Blind Pass: NEVER send Agent 02's test cases!
        parsed, meta = router.run_pass(
            agent_id="agent_04",
            pass_name="blind_pass",
            context_sections=sections,
            schema_cls=TestCaseReviewBlindOutput,
        )
        self._log_api_success(run_id, "agent_04", "blind_pass", meta)
        self._commit_step_artifact(run_id, WorkflowStep.STEP_6A_TC_REVIEW_BLIND, parsed, None)

    def _exec_step_6b(self, run_id: str, router: DualModeLLMRouter) -> None:
        anchored_text = self._load_anchored_text(run_id)
        baseline = self._load_baseline(run_id)
        clarifications = self._load_user_clarifications(run_id)
        blind = TestCaseReviewBlindOutput.model_validate(
            self.db.get_latest_snapshot(run_id, "TC_REVIEW_BLIND")["payload"]
        )
        scenarios = self._load_current_scenarios(run_id)
        cases = self._load_current_test_cases(run_id)
        sections = [
            ("APPROVED REQUIREMENT BASELINE", baseline.model_dump_json(indent=2)),
        ]
        if clarifications.items or clarifications.skipped_req_ids:
            sections.append(("USER CLARIFICATIONS & SKIPPED BRANCHES", clarifications.to_anchored_text()))
        sections.extend(
            [
                ("ANCHORED SOURCE DOCUMENTS (v0)", anchored_text),
                ("YOUR PHASE 4A BLIND EXPECTED COVERAGE", blind.model_dump_json(indent=2)),
                (
                    "AGENT 02 TEST SCENARIOS & TEST CASES (v1.0_draft)",
                    json.dumps(
                        {
                            "test_scenarios": [s.model_dump() for s in scenarios],
                            "test_cases": [c.model_dump() for c in cases],
                        },
                        indent=2,
                        ensure_ascii=False,
                    ),
                ),
            ]
        )
        parsed, meta = router.run_pass(
            agent_id="agent_04",
            pass_name="audit_pass",
            context_sections=sections,
            schema_cls=TestCaseReviewAuditOutput,
        )
        self._log_api_success(run_id, "agent_04", "audit_pass", meta)
        self._commit_step_artifact(run_id, WorkflowStep.STEP_6B_TC_REVIEW_AUDIT, parsed, None)

    def _exec_step_7(
        self,
        run_id: str,
        router: DualModeLLMRouter,
        verifier: EvidenceVerifier,
    ) -> None:
        doc = self._load_doc_snapshot(run_id)
        baseline = self._load_baseline(run_id)
        clarifications = self._load_user_clarifications(run_id)
        tc_audit = TestCaseReviewAuditOutput.model_validate(
            self.db.get_latest_snapshot(run_id, "TC_REVIEW_AUDIT")["payload"]
        )
        cases = self._load_current_test_cases(run_id)
        tickets, new_gaps, unverified_notes, v_summary = aggregate_tc_fix_tickets(
            doc_snapshot=doc,
            tc_audit=tc_audit,
            current_test_cases=cases,
            verifier=verifier,
            baseline=baseline,
            user_clarifications=clarifications,
        )
        self.db.save_snapshot(run_id, 7, "VERIFICATION_TC_REVIEW", "r0", v_summary)

        if new_gaps or unverified_notes or tc_audit.clarification_questions:
            self._append_baseline_gaps_and_notes(
                run_id,
                new_gaps,
                unverified_notes,
                tc_audit.clarification_questions,
            )

        self.db.save_snapshot(
            run_id,
            7,
            "FIX_TICKETS",
            "r0",
            [t.model_dump() for t in tickets],
        )

        # Annotate affected test cases with NEEDS_FIX / reviewer_comments
        self._annotate_cases_from_tickets(run_id, cases, tickets, step_num=7)

        if not tickets:
            self._mark_remaining_cases_approved(run_id, step_num=7)
            self.db.add_change_history(
                ChangeHistoryEntry(
                    run_id=run_id,
                    round_num=0,
                    step_name="STEP_7_AGGREGATE_TICKETS",
                    entity_type="RUN",
                    entity_id=run_id,
                    action="REVIEW_APPROVED",
                    summary="0 actionable AGENT_DEFECT tickets; all Test Cases approved. Moving to Step 9.5 Automation Assessment.",
                    actor="ORCH-03",
                )
            )
            self.db.update_run_state(
                run_id,
                current_step=WorkflowStep.STEP_9_5_AUTO_ASSESSMENT,
                status=RunStatus.RUNNING,
            )
            return

        self.db.add_change_history(
            ChangeHistoryEntry(
                run_id=run_id,
                round_num=0,
                step_name="STEP_7_AGGREGATE_TICKETS",
                entity_type="TICKET",
                entity_id=",".join(t.ticket_id for t in tickets),
                action="CREATED_FIX_TICKETS",
                summary=f"Created {len(tickets)} verified ActionableFixTicket(s) for Step 8 Delta Revision.",
                actor="ORCH-03",
            )
        )
        self.db.update_run_state(
            run_id,
            current_step=WorkflowStep.STEP_8_DELTA_REVISION,
            status=RunStatus.RUNNING,
        )

    def _exec_step_8(
        self,
        run_id: str,
        router: DualModeLLMRouter,
        verifier: EvidenceVerifier,
    ) -> None:
        run = self._require_run(run_id)
        next_round = int(run["revision_round"]) + 1
        anchored_text = self._load_anchored_text(run_id)
        baseline = self._load_baseline(run_id)
        clarifications = self._load_user_clarifications(run_id)
        scenarios = self._load_current_scenarios(run_id)
        cases = self._load_current_test_cases(run_id)
        open_tickets = [t for t in self._load_fix_tickets(run_id) if t.status in {"OPEN", "DISPUTED"}]

        sections = [
            (
                "WORKFLOW MODE",
                f"DELTA REVISION MODE (Step 8, Round {next_round}). Apply LOCAL changes ONLY for the open tickets below.",
            ),
            (
                "ACTIONABLE FIX TICKETS",
                json.dumps([t.model_dump() for t in open_tickets], indent=2, ensure_ascii=False),
            ),
            ("APPROVED REQUIREMENT BASELINE", baseline.model_dump_json(indent=2)),
        ]
        if clarifications.items or clarifications.skipped_req_ids:
            sections.append(("USER CLARIFICATIONS & SKIPPED BRANCHES", clarifications.to_anchored_text()))
        sections.extend(
            [
                (
                    "CURRENT TEST SCENARIOS & TEST CASES",
                    json.dumps(
                        {
                            "test_scenarios": [s.model_dump() for s in scenarios],
                            "test_cases": [c.model_dump() for c in cases],
                        },
                        indent=2,
                        ensure_ascii=False,
                    ),
                ),
                ("ANCHORED SOURCE DOCUMENTS (v0)", anchored_text),
            ]
        )

        parsed, meta = router.run_pass(
            agent_id="agent_02",
            pass_name="delta_revision",
            ui_label_override=f"Bước 8 (Vòng {next_round}/2) - Delta Revision",
            context_sections=sections,
            schema_cls=TestCaseDeltaOutput,
        )
        self._log_api_success(run_id, "agent_02", f"delta_revision_r{next_round}", meta)
        self._commit_step_artifact(run_id, WorkflowStep.STEP_8_DELTA_REVISION, parsed, verifier)

    def _exec_step_9(
        self,
        run_id: str,
        router: DualModeLLMRouter,
        verifier: EvidenceVerifier,
    ) -> None:
        run = self._require_run(run_id)
        round_num = int(run["revision_round"])
        anchored_text = self._load_anchored_text(run_id)
        baseline = self._load_baseline(run_id)
        clarifications = self._load_user_clarifications(run_id)
        delta_snap = self.db.get_latest_snapshot(run_id, "TC_DELTA")
        delta = TestCaseDeltaOutput.model_validate(delta_snap["payload"])
        cases = self._load_current_test_cases(run_id)
        tickets = self._load_fix_tickets(run_id)

        sections = [
            (
                "REVIEW SCOPE",
                f"STEP 9 DELTA RE-REVIEW (Round {round_num}). Audit whether the Delta Revision properly resolved all Fix Tickets.",
            ),
            ("APPROVED REQUIREMENT BASELINE", baseline.model_dump_json(indent=2)),
        ]
        if clarifications.items or clarifications.skipped_req_ids:
            sections.append(("USER CLARIFICATIONS & SKIPPED BRANCHES", clarifications.to_anchored_text()))
        sections.extend(
            [
                ("ANCHORED SOURCE DOCUMENTS (v0)", anchored_text),
                (
                    "FIX TICKETS TO VERIFY",
                    json.dumps([t.model_dump() for t in tickets], indent=2, ensure_ascii=False),
                ),
                ("AGENT 02 DELTA REVISION PAYLOAD", delta.model_dump_json(indent=2)),
                (
                    "UPDATED CURRENT TEST CASES",
                    json.dumps([c.model_dump() for c in cases], indent=2, ensure_ascii=False),
                ),
            ]
        )

        parsed, meta = router.run_pass(
            agent_id="agent_04",
            pass_name="delta_audit",
            ui_label_override=f"Bước 9 (Vòng {round_num}/2) - Delta Re-review",
            context_sections=sections,
            schema_cls=TestCaseReviewAuditOutput,
        )
        self._log_api_success(run_id, "agent_04", f"delta_audit_r{round_num}", meta)
        self._commit_step_artifact(run_id, WorkflowStep.STEP_9_DELTA_REVIEW, parsed, verifier)

    def _exec_step_9_5(
        self,
        run_id: str,
        router: DualModeLLMRouter,
    ) -> None:
        anchored_text = self._load_anchored_text(run_id)
        baseline = self._load_baseline(run_id)
        clarifications = self._load_user_clarifications(run_id)
        mobile_ctx = self._load_mobile_context(run_id)
        cases = [
            tc for tc in self._load_current_test_cases(run_id)
            if tc.review_status != "REJECTED_INVENTED"
        ]

        if not cases:
            empty_output = AutomationAssessmentOutput(assessments=[])
            self._commit_step_artifact(run_id, WorkflowStep.STEP_9_5_AUTO_ASSESSMENT, empty_output, None)
            return

        sections = [
            ("MOBILE TECHNICAL CONTEXT", mobile_ctx.model_dump_json(indent=2)),
            ("APPROVED REQUIREMENT BASELINE", baseline.model_dump_json(indent=2)),
        ]
        if clarifications.items or clarifications.skipped_req_ids:
            sections.append(("USER CLARIFICATIONS & SKIPPED BRANCHES", clarifications.to_anchored_text()))
        sections.extend(
            [
                ("ANCHORED SOURCE DOCUMENTS (v0)", anchored_text),
                (
                    "FINAL TEST CASES TO ASSESS FOR MOBILE AUTOMATION",
                    json.dumps([tc.model_dump() for tc in cases], indent=2, ensure_ascii=False),
                ),
            ]
        )

        parsed, meta = router.run_pass(
            agent_id="agent_05",
            pass_name="single",
            ui_label_override="Bước 9.5 - Mobile Automation Feasibility",
            context_sections=sections,
            schema_cls=AutomationAssessmentOutput,
        )
        self._log_api_success(run_id, "agent_05", "single", meta)
        self._commit_step_artifact(run_id, WorkflowStep.STEP_9_5_AUTO_ASSESSMENT, parsed, None)

    def _exec_step_10(self, run_id: str) -> None:
        run = self._require_run(run_id)
        doc = self._load_doc_snapshot(run_id)
        baseline = self._load_baseline(run_id)
        scenarios = self._load_current_scenarios(run_id)
        all_cases = self._load_current_test_cases(run_id)
        # Never export REJECTED_INVENTED test cases as valid deliverables
        cases = [tc for tc in all_cases if tc.review_status != "REJECTED_INVENTED"]
        tickets = self._load_fix_tickets(run_id)
        history = self.db.list_change_history(run_id)
        mobile_ctx = self._load_mobile_context(run_id)
        auto_items = self._load_automation_assessments(run_id)
        auto_summary = self._load_automation_summary(run_id)
        multi_source = self._load_multi_source(run_id)

        unverified_count = len(baseline.unverified_claims_notes)
        coverage = calculate_coverage(
            baseline=baseline,
            test_scenarios=scenarios,
            test_cases=cases,
            unverified_claims_count=unverified_count,
        )
        bundle = FinalReportBundle(
            run_id=run_id,
            project_id=run.get("project_id"),
            document=doc,
            baseline=baseline,
            coverage=coverage,
            test_scenarios=scenarios,
            test_cases=cases,
            fix_tickets=tickets,
            change_history=history,
            mobile_context=mobile_ctx,
            automation_assessments=auto_items,
            automation_summary=auto_summary,
            multi_source=multi_source,
        )
        run_export_dir = self.export_dir / run_id
        json_path = export_final_json(bundle, run_export_dir / "final_report.json")
        xlsx_path = export_final_excel(bundle, run_export_dir / "final_test_report.xlsx")

        self.db.save_snapshot(
            run_id,
            10,
            "FINAL_OUTPUT",
            "final",
            {
                "json_path": str(json_path),
                "xlsx_path": str(xlsx_path),
                "coverage": coverage.model_dump(),
                "automation_summary": auto_summary.model_dump() if auto_summary else None,
            },
        )
        self.db.add_change_history(
            ChangeHistoryEntry(
                run_id=run_id,
                round_num=int(run["revision_round"]),
                step_name="STEP_10_COVERAGE_AND_EXPORT",
                entity_type="RUN",
                entity_id=run_id,
                action="EXPORTED",
                summary=(
                    f"Coverage={coverage.requirement_coverage_pct:.2f}% "
                    f"({coverage.covered_requirements}/{coverage.total_requirements} reqs, "
                    f"{coverage.total_test_cases} TCs). Exported JSON & 5-sheet Excel."
                ),
                actor="ORCH-04",
            )
        )
        self.db.update_run_state(
            run_id,
            current_step=WorkflowStep.STEP_10_COVERAGE_AND_EXPORT,
            status=RunStatus.COMPLETED,
            pending_web_task=None,
            error_message=None,
        )

    # ------------------------------------------------------------------
    # Artifact Commit & Step Transitions (Shared by API_AUTO & WEB_BRIDGE)
    # ------------------------------------------------------------------

    def _commit_step_artifact(
        self,
        run_id: str,
        step: WorkflowStep,
        artifact: BaseModel,
        verifier: EvidenceVerifier | None,
    ) -> None:
        run = self._require_run(run_id)
        doc = self._load_doc_snapshot(run_id)
        router = self._make_router(run["agent_configs"])
        if verifier is None:
            verifier = self._make_verifier(router)

        if step == WorkflowStep.STEP_2_REQ_ANALYSIS:
            assert isinstance(artifact, RequirementAnalysisOutput)
            self.db.save_snapshot(run_id, 2, "REQ_ANALYSIS_V1", artifact.version, artifact)
            self.db.add_change_history(
                ChangeHistoryEntry(
                    run_id=run_id,
                    round_num=0,
                    step_name=step.value,
                    entity_type="REQUIREMENT",
                    entity_id=f"{len(artifact.requirements)}_reqs",
                    action="ANALYZED",
                    summary=f"Agent 01 extracted {len(artifact.requirements)} requirements, {len(artifact.functional_flows)} flows, {len(artifact.business_rules)} BRs, {len(artifact.ambiguities_and_gaps)} gaps.",
                    actor="Agent 01",
                )
            )
            self.db.update_run_state(
                run_id,
                current_step=WorkflowStep.STEP_3A_REQ_REVIEW_BLIND,
                status=RunStatus.RUNNING,
                pending_web_task=None,
                error_message=None,
            )

        elif step == WorkflowStep.STEP_3A_REQ_REVIEW_BLIND:
            assert isinstance(artifact, RequirementReviewBlindOutput)
            self.db.save_snapshot(run_id, 3, "REQ_REVIEW_BLIND", "v1", artifact)
            self.db.update_run_state(
                run_id,
                current_step=WorkflowStep.STEP_3B_REQ_REVIEW_AUDIT,
                status=RunStatus.RUNNING,
                pending_web_task=None,
                error_message=None,
            )

        elif step == WorkflowStep.STEP_3B_REQ_REVIEW_AUDIT:
            assert isinstance(artifact, RequirementReviewAuditOutput)
            self.db.save_snapshot(run_id, 3, "REQ_REVIEW_AUDIT", "v1", artifact)
            self.db.add_change_history(
                ChangeHistoryEntry(
                    run_id=run_id,
                    round_num=0,
                    step_name=step.value,
                    entity_type="REQUIREMENT",
                    entity_id="REQ_REVIEW",
                    action=f"AUDITED_{artifact.overall_assessment}",
                    summary=f"Agent 03 logged {len(artifact.findings)} finding(s).",
                    actor="Agent 03",
                )
            )
            self.db.update_run_state(
                run_id,
                current_step=WorkflowStep.STEP_4_VERIFY_AND_GATE1,
                status=RunStatus.RUNNING,
                pending_web_task=None,
                error_message=None,
            )

        elif step == WorkflowStep.STEP_5_TC_GENERATION:
            assert isinstance(artifact, TestCaseDesignOutput)
            clarifications = self._load_user_clarifications(run_id)
            baseline = self._load_baseline(run_id)
            gen_settings = self._load_generation_settings(run_id)

            skipped_set = {s.strip().upper() for s in baseline.skipped_req_ids}
            active_reqs = [
                r for r in baseline.requirements
                if r.requirement_id.strip().upper() not in skipped_set
            ]
            bsize = max(1, int(gen_settings.batch_size))
            total_batches = max(1, (len(active_reqs) + bsize - 1) // bsize) if active_reqs else 1
            batch_state = self._load_step5_batch_state(run_id) or {}
            batch_idx = int(batch_state.get("next_batch_idx", 0))

            acc_scenarios = [TestScenario.model_validate(s) for s in batch_state.get("accumulated_scenarios", [])]
            acc_cases = [TestCase.model_validate(c) for c in batch_state.get("accumulated_cases", [])]
            acc_questions = [ClarificationQuestion.model_validate(q) for q in batch_state.get("accumulated_questions", [])]

            if total_batches == 1:
                acc_scenarios = list(artifact.test_scenarios)
                acc_cases = list(artifact.test_cases)
                acc_questions = list(artifact.clarification_questions)
            else:
                # Renumber batch scenarios & cases cleanly so IDs never collide across batches
                ts_remap: dict[str, str] = {}
                for ts in artifact.test_scenarios:
                    ts_copy = ts.model_copy(deep=True)
                    new_ts_id = f"TS-{len(acc_scenarios) + 1:03d}"
                    ts_remap[ts.test_scenario_id] = new_ts_id
                    ts_copy.test_scenario_id = new_ts_id
                    acc_scenarios.append(ts_copy)
                for tc in artifact.test_cases:
                    tc_copy = tc.model_copy(deep=True)
                    tc_copy.test_case_id = f"TC-{len(acc_cases) + 1:03d}"
                    if tc_copy.test_scenario_id in ts_remap:
                        tc_copy.test_scenario_id = ts_remap[tc_copy.test_scenario_id]
                    acc_cases.append(tc_copy)
                acc_questions.extend(artifact.clarification_questions)

            if batch_idx + 1 < total_batches:
                self.db.save_snapshot(
                    run_id,
                    5,
                    "STEP5_BATCH_STATE",
                    f"b{batch_idx + 1}",
                    {
                        "next_batch_idx": batch_idx + 1,
                        "total_batches": total_batches,
                        "accumulated_scenarios": [s.model_dump() for s in acc_scenarios],
                        "accumulated_cases": [c.model_dump() for c in acc_cases],
                        "accumulated_questions": [q.model_dump() for q in acc_questions],
                    },
                )
                self.db.add_change_history(
                    ChangeHistoryEntry(
                        run_id=run_id,
                        round_num=0,
                        step_name=step.value,
                        entity_type="TEST_CASE",
                        entity_id=f"batch_{batch_idx + 1}_of_{total_batches}",
                        action="BATCH_GENERATED",
                        summary=(
                            f"Completed Step 5 Batch {batch_idx + 1}/{total_batches} "
                            f"(+{len(artifact.test_cases)} TCs; total so far={len(acc_cases)})."
                        ),
                        actor="Agent 02",
                    )
                )
                self.db.update_run_state(
                    run_id,
                    current_step=WorkflowStep.STEP_5_TC_GENERATION,
                    status=RunStatus.RUNNING,
                    pending_web_task=None,
                    error_message=None,
                )
                return

            merged_design = TestCaseDesignOutput(
                version="v1.0_draft",
                test_scenarios=acc_scenarios,
                test_cases=acc_cases,
                clarification_questions=acc_questions,
            )
            v_tc = verifier.verify_test_case_design(doc, merged_design, clarifications)
            self.db.save_snapshot(run_id, 5, "TC_DESIGN_V1", merged_design.version, merged_design)
            self.db.save_snapshot(run_id, 5, "VERIFICATION_TC_V1", "v1", v_tc)
            self.db.save_snapshot(
                run_id,
                5,
                "CURRENT_SCENARIOS",
                "v1",
                [s.model_dump() for s in merged_design.test_scenarios],
            )
            self.db.save_snapshot(
                run_id,
                5,
                "CURRENT_TEST_CASES",
                "v1",
                [tc.model_dump() for tc in merged_design.test_cases],
            )
            notes = [
                f"[Agent 02] {r.entity_path} -> [{r.anchor_id}] {r.reason}"
                for r in v_tc.results
                if r.status == "UNVERIFIED_CLAIM"
            ]
            if notes or merged_design.clarification_questions:
                self._append_baseline_gaps_and_notes(
                    run_id,
                    [],
                    notes,
                    merged_design.clarification_questions,
                )

            self.db.add_change_history(
                ChangeHistoryEntry(
                    run_id=run_id,
                    round_num=0,
                    step_name=step.value,
                    entity_type="TEST_CASE",
                    entity_id=f"{len(merged_design.test_cases)}_TCs",
                    action="GENERATED",
                    summary=(
                        f"Agent 02 generated {len(merged_design.test_scenarios)} scenarios, "
                        f"{len(merged_design.test_cases)} test cases across {total_batches} batch(es), "
                        f"{len(merged_design.clarification_questions)} clarification question(s) "
                        f"(ORCH-02 verified {v_tc.verified_count}/{v_tc.total_citations})."
                    ),
                    actor="Agent 02",
                )
            )
            self.db.update_run_state(
                run_id,
                current_step=WorkflowStep.STEP_6A_TC_REVIEW_BLIND,
                status=RunStatus.RUNNING,
                pending_web_task=None,
                error_message=None,
            )

        elif step == WorkflowStep.STEP_6A_TC_REVIEW_BLIND:
            assert isinstance(artifact, TestCaseReviewBlindOutput)
            self.db.save_snapshot(run_id, 6, "TC_REVIEW_BLIND", "v1", artifact)
            self.db.update_run_state(
                run_id,
                current_step=WorkflowStep.STEP_6B_TC_REVIEW_AUDIT,
                status=RunStatus.RUNNING,
                pending_web_task=None,
                error_message=None,
            )

        elif step == WorkflowStep.STEP_6B_TC_REVIEW_AUDIT:
            assert isinstance(artifact, TestCaseReviewAuditOutput)
            self.db.save_snapshot(run_id, 6, "TC_REVIEW_AUDIT", "v1", artifact)
            self.db.add_change_history(
                ChangeHistoryEntry(
                    run_id=run_id,
                    round_num=0,
                    step_name=step.value,
                    entity_type="TEST_CASE",
                    entity_id="TC_REVIEW",
                    action=f"AUDITED_{artifact.overall_verdict}",
                    summary=f"Agent 04 logged {len(artifact.findings)} finding(s).",
                    actor="Agent 04",
                )
            )
            self.db.update_run_state(
                run_id,
                current_step=WorkflowStep.STEP_7_AGGREGATE_TICKETS,
                status=RunStatus.RUNNING,
                pending_web_task=None,
                error_message=None,
            )

        elif step == WorkflowStep.STEP_8_DELTA_REVISION:
            assert isinstance(artifact, TestCaseDeltaOutput)
            next_round = int(run["revision_round"]) + 1
            scenarios = self._load_current_scenarios(run_id)
            cases = self._load_current_test_cases(run_id)
            tickets = self._load_fix_tickets(run_id)
            clarifications = self._load_user_clarifications(run_id)

            new_scenarios, new_cases, new_tickets, history, v_delta = apply_delta_revision(
                run_id=run_id,
                round_num=next_round,
                current_scenarios=scenarios,
                current_test_cases=cases,
                delta=artifact,
                tickets=tickets,
                doc_snapshot=doc,
                verifier=verifier,
                user_clarifications=clarifications,
            )
            self.db.save_snapshot(run_id, 8, "TC_DELTA", f"r{next_round}", artifact)
            self.db.save_snapshot(run_id, 8, "VERIFICATION_TC_DELTA", f"r{next_round}", v_delta)
            self.db.save_snapshot(
                run_id,
                8,
                "CURRENT_SCENARIOS",
                f"r{next_round}",
                [s.model_dump() for s in new_scenarios],
            )
            self.db.save_snapshot(
                run_id,
                8,
                "CURRENT_TEST_CASES",
                f"r{next_round}",
                [c.model_dump() for c in new_cases],
            )
            self.db.save_snapshot(
                run_id,
                8,
                "FIX_TICKETS",
                f"r{next_round}",
                [t.model_dump() for t in new_tickets],
            )
            for entry in history:
                self.db.add_change_history(entry)
            notes = [
                f"[Agent 02 Delta R{next_round}] {r.entity_path} -> [{r.anchor_id}] {r.reason}"
                for r in v_delta.results
                if r.status == "UNVERIFIED_CLAIM"
            ]
            if notes or artifact.clarification_questions:
                self._append_baseline_gaps_and_notes(
                    run_id,
                    [],
                    notes,
                    artifact.clarification_questions,
                )

            self.db.update_run_state(
                run_id,
                current_step=WorkflowStep.STEP_9_DELTA_REVIEW,
                status=RunStatus.RUNNING,
                revision_round=next_round,
                pending_web_task=None,
                error_message=None,
            )

        elif step == WorkflowStep.STEP_9_DELTA_REVIEW:
            assert isinstance(artifact, TestCaseReviewAuditOutput)
            round_num = int(run["revision_round"])
            max_loops = int(router.workflow_settings.get("max_revision_loops", 2))
            cases = self._load_current_test_cases(run_id)
            existing_tickets = self._load_fix_tickets(run_id)
            next_tkt_num = len(existing_tickets) + 1
            baseline = self._load_baseline(run_id)
            clarifications = self._load_user_clarifications(run_id)

            new_tickets, new_gaps, unverified_notes, v_summary = aggregate_tc_fix_tickets(
                doc_snapshot=doc,
                tc_audit=artifact,
                current_test_cases=cases,
                verifier=verifier,
                ticket_prefix_num=next_tkt_num,
                baseline=baseline,
                user_clarifications=clarifications,
            )
            self.db.save_snapshot(run_id, 9, "TC_REVIEW_AUDIT", f"r{round_num}", artifact)
            self.db.save_snapshot(run_id, 9, "VERIFICATION_TC_DELTA_REVIEW", f"r{round_num}", v_summary)
            if new_gaps or unverified_notes or artifact.clarification_questions:
                self._append_baseline_gaps_and_notes(
                    run_id,
                    new_gaps,
                    unverified_notes,
                    artifact.clarification_questions,
                )

            disputed_tickets = [t for t in existing_tickets if t.status == "DISPUTED"]
            unresolved_exist = bool(new_tickets or disputed_tickets)

            if not unresolved_exist:
                self._mark_remaining_cases_approved(run_id, step_num=9, round_num=round_num)
                self.db.add_change_history(
                    ChangeHistoryEntry(
                        run_id=run_id,
                        round_num=round_num,
                        step_name=step.value,
                        entity_type="TEST_CASE",
                        entity_id="DELTA_REVIEW",
                        action="APPROVED",
                        summary=f"Step 9 Round {round_num} approved all changes; moving to Step 9.5 Automation Assessment.",
                        actor="Agent 04",
                    )
                )
                self.db.update_run_state(
                    run_id,
                    current_step=WorkflowStep.STEP_9_5_AUTO_ASSESSMENT,
                    status=RunStatus.RUNNING,
                    pending_web_task=None,
                    error_message=None,
                )
                return

            if round_num < max_loops:
                combined_tickets = existing_tickets + new_tickets
                self.db.save_snapshot(
                    run_id,
                    9,
                    "FIX_TICKETS",
                    f"r{round_num}_reopen",
                    [t.model_dump() for t in combined_tickets],
                )
                self._annotate_cases_from_tickets(run_id, cases, new_tickets, step_num=9, round_num=round_num)
                self.db.add_change_history(
                    ChangeHistoryEntry(
                        run_id=run_id,
                        round_num=round_num,
                        step_name=step.value,
                        entity_type="TICKET",
                        entity_id=",".join(t.ticket_id for t in new_tickets) or "DISPUTED",
                        action="REOPENED_FOR_ROUND_2",
                        summary=f"{len(new_tickets)} defect(s) remain after Round {round_num}; looping to Step 8 (Round {round_num + 1}/{max_loops}).",
                        actor="ORCH-03",
                    )
                )
                self.db.update_run_state(
                    run_id,
                    current_step=WorkflowStep.STEP_8_DELTA_REVISION,
                    status=RunStatus.RUNNING,
                    pending_web_task=None,
                    error_message=None,
                )
                return

            # Loop guardrail reached (max 2 loops)
            escalated_tickets: list[ActionableFixTicket] = []
            escalated_tc_ids: set[str] = set()
            invented_tc_ids: set[str] = set()
            invented_questions: list[ClarificationQuestion] = []

            for t in existing_tickets + new_tickets:
                t_copy = t.model_copy(deep=True)
                if t_copy.status in {"OPEN", "DISPUTED"}:
                    if t_copy.finding_type in {"INVENTED_FLOW", "UNGROUNDED_STEP", "HALLUCINATED_EXPECTATION"}:
                        invented_tc_ids.update(t_copy.affected_test_case_ids)
                        t_copy.status = "RESOLVED"
                        t_copy.qa_decision_note = "Rejected ungrounded/invented flow by Zero-Flow-Invention guardrail."
                        invented_questions.append(
                            ClarificationQuestion(
                                question_id=f"Q-{t_copy.ticket_id}",
                                related_req_id=t_copy.affected_requirement_id,
                                missing_info_type="MISSING_FLOW",
                                question_for_user=f"Xác nhận hành vi thực tế cho nhánh bị loại ({', '.join(t_copy.affected_test_case_ids)}): {t_copy.instruction}",
                                impact_if_unanswered="Test Case tự suy diễn đã bị loại bỏ khỏi danh sách xuất.",
                                evidence=list(t_copy.evidence),
                            )
                        )
                    else:
                        t_copy.status = "NEEDS_QA_DECISION"
                        escalated_tc_ids.update(t_copy.affected_test_case_ids)
                escalated_tickets.append(t_copy)

            if invented_questions:
                self._append_baseline_gaps_and_notes(run_id, [], [], invented_questions)

            updated_cases: list[TestCase] = []
            for tc in cases:
                tc_copy = tc.model_copy(deep=True)
                if tc_copy.test_case_id in invented_tc_ids:
                    tc_copy.review_status = "REJECTED_INVENTED"
                elif tc_copy.test_case_id in escalated_tc_ids:
                    tc_copy.review_status = "NEEDS_QA_DECISION"
                elif tc_copy.review_status in {"DRAFT", "UPDATED"}:
                    tc_copy.review_status = "APPROVED"
                updated_cases.append(tc_copy)

            self.db.save_snapshot(
                run_id,
                9,
                "FIX_TICKETS",
                f"r{round_num}_escalated",
                [t.model_dump() for t in escalated_tickets],
            )
            self.db.save_snapshot(
                run_id,
                9,
                "CURRENT_TEST_CASES",
                f"r{round_num}_escalated",
                [tc.model_dump() for tc in updated_cases],
            )

            if not escalated_tc_ids:
                # Only invented cases remained and were deterministically rejected -> proceed to Step 9.5
                self.db.add_change_history(
                    ChangeHistoryEntry(
                        run_id=run_id,
                        round_num=round_num,
                        step_name=step.value,
                        entity_type="TEST_CASE",
                        entity_id=",".join(sorted(invented_tc_ids)) or run_id,
                        action="REJECTED_INVENTED",
                        summary=f"Rejected {len(invented_tc_ids)} ungrounded/invented Test Case(s) and converted to clarification questions.",
                        actor="ORCH-02 / ORCH-03",
                    )
                )
                self.db.update_run_state(
                    run_id,
                    current_step=WorkflowStep.STEP_9_5_AUTO_ASSESSMENT,
                    status=RunStatus.RUNNING,
                    pending_web_task=None,
                    error_message=None,
                )
                return

            self.db.add_change_history(
                ChangeHistoryEntry(
                    run_id=run_id,
                    round_num=round_num,
                    step_name=step.value,
                    entity_type="RUN",
                    entity_id=run_id,
                    action="ESCALATED_NEEDS_QA_DECISION",
                    summary=f"Reached max {max_loops} revision loops with unresolved items; flagged NEEDS_QA_DECISION.",
                    actor="ORCH-03",
                )
            )
            self.db.update_run_state(
                run_id,
                current_step=WorkflowStep.STEP_9_DELTA_REVIEW,
                status=RunStatus.WAITING_GATE_2_QA_DECISION,
                pending_web_task=None,
                error_message=None,
            )

        elif step == WorkflowStep.STEP_9_5_AUTO_ASSESSMENT:
            assert isinstance(artifact, AutomationAssessmentOutput)
            baseline = self._load_baseline(run_id)
            clarifications = self._load_user_clarifications(run_id)
            mobile_ctx = self._load_mobile_context(run_id)
            cases = [
                tc for tc in self._load_current_test_cases(run_id)
                if tc.review_status != "REJECTED_INVENTED"
            ]
            enforced_items, summary_metrics = enforce_automation_rules(
                raw_output=artifact,
                test_cases=cases,
                doc_snapshot=doc,
                baseline=baseline,
                mobile_context=mobile_ctx,
                user_clarifications=clarifications,
            )
            self.db.save_snapshot(
                run_id,
                9,
                "AUTOMATION_ASSESSMENT",
                "v1",
                [item.model_dump() for item in enforced_items],
            )
            self.db.save_snapshot(
                run_id,
                9,
                "AUTOMATION_SUMMARY",
                "v1",
                summary_metrics,
            )
            self.db.add_change_history(
                ChangeHistoryEntry(
                    run_id=run_id,
                    round_num=int(run["revision_round"]),
                    step_name=step.value,
                    entity_type="TEST_CASE",
                    entity_id=f"{summary_metrics.total_assessed}_TCs",
                    action="ASSESSED_MOBILE_AUTOMATION",
                    summary=(
                        f"Assessed {summary_metrics.total_assessed} TC(s): "
                        f"AUTOMATABLE={summary_metrics.counts_by_feasibility.get('AUTOMATABLE', 0)}, "
                        f"PARTIAL={summary_metrics.counts_by_feasibility.get('PARTIALLY_AUTOMATABLE', 0)}, "
                        f"MANUAL={summary_metrics.counts_by_feasibility.get('MANUAL_ONLY', 0)}, "
                        f"CLARIFY={summary_metrics.counts_by_feasibility.get('NEEDS_TECH_CLARIFICATION', 0)}."
                    ),
                    actor="Agent 05 + automation_rules",
                )
            )
            self.db.update_run_state(
                run_id,
                current_step=WorkflowStep.STEP_10_COVERAGE_AND_EXPORT,
                status=RunStatus.RUNNING,
                pending_web_task=None,
                error_message=None,
            )

    # ------------------------------------------------------------------
    # Internal Helpers
    # ------------------------------------------------------------------

    def _require_run(self, run_id: str) -> dict[str, Any]:
        run = self.db.get_run(run_id)
        if run is None:
            raise KeyError(f"Run '{run_id}' not found in SQLite database.")
        return run

    def _load_doc_snapshot(self, run_id: str) -> DocumentSnapshot:
        snap = self.db.get_latest_snapshot(run_id, "DOCUMENT_V0")
        if snap is None:
            raise ValueError(f"Missing DOCUMENT_V0 snapshot for run {run_id}")
        return DocumentSnapshot.model_validate(snap["payload"])

    def _load_multi_source(self, run_id: str) -> MultiSourceSnapshot | None:
        snap = self.db.get_latest_snapshot(run_id, "MULTI_SOURCE_V0")
        if snap is None:
            return None
        return MultiSourceSnapshot.model_validate(snap["payload"])

    def _load_anchored_text(self, run_id: str) -> str:
        ms = self._load_multi_source(run_id)
        if ms is not None:
            return ms.to_anchored_text()
        return self._load_doc_snapshot(run_id).to_anchored_text()

    def _load_generation_settings(self, run_id: str) -> GenerationSettings:
        snap = self.db.get_latest_snapshot(run_id, "GENERATION_SETTINGS")
        if snap is None:
            return GenerationSettings()
        return GenerationSettings.model_validate(snap["payload"])

    def _load_step5_batch_state(self, run_id: str) -> dict[str, Any] | None:
        snap = self.db.get_latest_snapshot(run_id, "STEP5_BATCH_STATE")
        return snap["payload"] if snap else None

    def _load_baseline(self, run_id: str) -> ApprovedReqBaseline:
        snap = self.db.get_latest_snapshot(run_id, "APPROVED_BASELINE")
        if snap is None:
            raise ValueError(f"Missing APPROVED_BASELINE snapshot for run {run_id}")
        return ApprovedReqBaseline.model_validate(snap["payload"])

    def _load_current_scenarios(self, run_id: str) -> list[TestScenario]:
        snap = self.db.get_latest_snapshot(run_id, "CURRENT_SCENARIOS")
        if snap is None:
            return []
        return [TestScenario.model_validate(s) for s in snap["payload"]]

    def _load_current_test_cases(self, run_id: str) -> list[TestCase]:
        snap = self.db.get_latest_snapshot(run_id, "CURRENT_TEST_CASES")
        if snap is None:
            return []
        return [TestCase.model_validate(c) for c in snap["payload"]]

    def _load_fix_tickets(self, run_id: str) -> list[ActionableFixTicket]:
        snap = self.db.get_latest_snapshot(run_id, "FIX_TICKETS")
        if snap is None:
            return []
        return [ActionableFixTicket.model_validate(t) for t in snap["payload"]]

    def _load_user_clarifications(self, run_id: str) -> UserClarificationSnapshot:
        snap = self.db.get_latest_snapshot(run_id, "USER_CLARIFICATIONS")
        if snap is None:
            return UserClarificationSnapshot()
        return UserClarificationSnapshot.model_validate(snap["payload"])

    def _load_mobile_context(self, run_id: str) -> MobileTechnicalContext:
        snap = self.db.get_latest_snapshot(run_id, "MOBILE_TECH_CONTEXT")
        if snap is None:
            return MobileTechnicalContext()
        return MobileTechnicalContext.model_validate(snap["payload"])

    def _load_automation_assessments(self, run_id: str) -> list[AutomationAssessmentItem]:
        snap = self.db.get_latest_snapshot(run_id, "AUTOMATION_ASSESSMENT")
        if snap is None:
            return []
        return [AutomationAssessmentItem.model_validate(a) for a in snap["payload"]]

    def _load_automation_summary(self, run_id: str) -> AutomationSummaryMetrics | None:
        snap = self.db.get_latest_snapshot(run_id, "AUTOMATION_SUMMARY")
        if snap is None:
            return None
        return AutomationSummaryMetrics.model_validate(snap["payload"])

    def _append_baseline_gaps_and_notes(
        self,
        run_id: str,
        new_gaps: list[ResolvedGapItem],
        new_notes: list[str],
        new_questions: list[ClarificationQuestion] | None = None,
    ) -> None:
        baseline = self._load_baseline(run_id)
        existing_gap_ids = {g.gap_id for g in baseline.resolved_gaps}
        for g in new_gaps:
            if g.gap_id not in existing_gap_ids:
                baseline.resolved_gaps.append(g)
                existing_gap_ids.add(g.gap_id)
        existing_q_ids = {q.question_id for q in baseline.clarification_questions}
        for q in new_questions or []:
            if q.question_id not in existing_q_ids:
                baseline.clarification_questions.append(q)
                existing_q_ids.add(q.question_id)
        baseline.unverified_claims_notes.extend(new_notes)
        self.db.save_snapshot(run_id, 7, "APPROVED_BASELINE", baseline.baseline_version, baseline)

    def _annotate_cases_from_tickets(
        self,
        run_id: str,
        cases: list[TestCase],
        tickets: list[ActionableFixTicket],
        step_num: int,
        round_num: int = 0,
    ) -> None:
        tc_comments: dict[str, list[str]] = {}
        for t in tickets:
            for tc_id in t.affected_test_case_ids:
                tc_comments.setdefault(tc_id, []).append(f"[{t.ticket_id}] {t.instruction}")

        updated: list[TestCase] = []
        for tc in cases:
            tc_copy = tc.model_copy(deep=True)
            if tc_copy.test_case_id in tc_comments:
                tc_copy.review_status = "NEEDS_FIX"
                tc_copy.reviewer_comments = " ; ".join(tc_comments[tc_copy.test_case_id])
            updated.append(tc_copy)

        self.db.save_snapshot(
            run_id,
            step_num,
            "CURRENT_TEST_CASES",
            f"r{round_num}_annotated",
            [c.model_dump() for c in updated],
        )

    def _mark_remaining_cases_approved(
        self,
        run_id: str,
        step_num: int,
        round_num: int = 0,
    ) -> None:
        cases = self._load_current_test_cases(run_id)
        updated: list[TestCase] = []
        for tc in cases:
            tc_copy = tc.model_copy(deep=True)
            if tc_copy.review_status != "NEEDS_QA_DECISION":
                tc_copy.review_status = "APPROVED"
            updated.append(tc_copy)
        self.db.save_snapshot(
            run_id,
            step_num,
            "CURRENT_TEST_CASES",
            f"r{round_num}_approved",
            [c.model_dump() for c in updated],
        )

    def _log_api_success(
        self,
        run_id: str,
        agent_id: str,
        pass_name: str,
        meta: dict[str, Any],
    ) -> None:
        self.db.log_llm_invocation(
            run_id=run_id,
            agent_id=agent_id,
            pass_name=pass_name,
            mode="API_AUTO",
            provider_or_target=str(meta.get("model", "")),
            status="SUCCESS",
            prompt_text=str(meta.get("composed_prompt", "")),
            response_text=str(meta.get("raw_response", "")),
        )
