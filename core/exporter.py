"""ORCH-04: Deterministic Final JSON and 5-Sheet Excel Exporter (15 standard columns + Automation Feasibility)."""

from __future__ import annotations

from pathlib import Path

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from core.schemas import (
    TEST_CASE_AUTOMATION_EXTRA_FIELDS,
    TEST_CASE_FIELDS,
    FinalReportBundle,
)


SHEET_NAMES = (
    "Summary Dashboard",
    "Final Test Cases",
    "Requirement Gaps & Questions",
    "Review Audit Trail",
    "Automation Feasibility",
)

HEADER_FILL = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
SUBHEADER_FILL = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True, size=11)
SECTION_FONT = Font(color="1F4E78", bold=True, size=12)
WRAP_ALIGN = Alignment(vertical="top", wrap_text=True)

STATUS_FILLS = {
    "APPROVED": PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid"),
    "UPDATED": PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid"),
    "NEEDS_QA_DECISION": PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid"),
    "NEEDS_FIX": PatternFill(start_color="F8CBAD", end_color="F8CBAD", fill_type="solid"),
    "REJECTED_DUPLICATE": PatternFill(start_color="EDEDED", end_color="EDEDED", fill_type="solid"),
    "REJECTED_INVENTED": PatternFill(start_color="F4CCCC", end_color="F4CCCC", fill_type="solid"),
}

FEASIBILITY_FILLS = {
    "AUTOMATABLE": PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid"),
    "PARTIALLY_AUTOMATABLE": PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid"),
    "MANUAL_ONLY": PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid"),
    "NEEDS_TECH_CLARIFICATION": PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid"),
}


def _auto_fit_columns(ws: openpyxl.worksheet.worksheet.Worksheet, max_width: int = 55) -> None:
    """Adjust column widths based on cell content with sensible bounds."""
    for col_cells in ws.columns:
        col_idx = col_cells[0].column
        col_letter = get_column_letter(col_idx)
        longest = 12
        for cell in col_cells:
            val = str(cell.value or "")
            for line in val.splitlines():
                longest = max(longest, len(line) + 3)
        ws.column_dimensions[col_letter].width = min(longest, max_width)


def _style_header_row(ws: openpyxl.worksheet.worksheet.Worksheet, row_idx: int = 1) -> None:
    """Apply consistent navy header styling."""
    for cell in ws[row_idx]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)


def export_final_json(bundle: FinalReportBundle, output_path: str | Path) -> Path:
    """Export the full FinalReportBundle to UTF-8 JSON."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(bundle.model_dump_json(indent=2), encoding="utf-8")
    return path


def export_final_excel(bundle: FinalReportBundle, output_path: str | Path) -> Path:
    """Export the 5-sheet Excel report preserving exact 15 columns + Automation Feasibility sheet."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    wb = openpyxl.Workbook()
    auto_by_tc = {a.tc_id: a for a in bundle.automation_assessments}
    tc_by_id = {tc.test_case_id: tc for tc in bundle.test_cases}

    # ------------------------------------------------------------------
    # Sheet 1: Summary Dashboard
    # ------------------------------------------------------------------
    ws_sum = wb.active
    ws_sum.title = SHEET_NAMES[0]

    ws_sum["A1"] = "AI AUTO TEST — MULTI-SOURCE QA SUMMARY DASHBOARD"
    ws_sum["A1"].font = Font(color="1F4E78", bold=True, size=14)
    ws_sum["A2"] = f"Run ID: {bundle.run_id}" + (f" | Project: {bundle.project_id}" if bundle.project_id else "")
    ws_sum["A3"] = f"Source Document: {bundle.document.filename} (SHA256: {bundle.document.file_hash[:12]}...)"
    ws_sum["A4"] = f"Baseline Version: {bundle.baseline.baseline_version} | Generated: {bundle.generated_at}"
    if bundle.multi_source:
        ms = bundle.multi_source
        ws_sum["A5"] = (
            f"Multi-Source Blocks: SRS={len(ms.srs_blocks)} | SystemDesign={len(ms.system_design_blocks)} | "
            f"Figma={len(ms.figma_blocks)} | CrossDocFindings={len(bundle.baseline.cross_document_findings)}"
        )
    elif bundle.mobile_context:
        mc = bundle.mobile_context
        ws_sum["A5"] = (
            f"Mobile Context: Platform={mc.target_platform} | Tech={mc.app_tech} | "
            f"testIDs={mc.has_test_ids} | StagingMocks={mc.has_staging_mocks}"
        )

    metrics_rows = [
        ("Metric", "Value"),
        ("Total Requirements", bundle.coverage.total_requirements),
        ("Covered Requirements", bundle.coverage.covered_requirements),
        ("Requirement Coverage (%)", f"{bundle.coverage.requirement_coverage_pct:.2f}%"),
        ("Uncovered Requirements", ", ".join(bundle.coverage.uncovered_requirement_ids) or "None"),
        ("Skipped Branches (Gate 1)", ", ".join(bundle.baseline.skipped_req_ids) or "None"),
        ("Total Test Scenarios", bundle.coverage.total_scenarios),
        ("Total Test Cases", bundle.coverage.total_test_cases),
        ("Open Spec Gaps", bundle.coverage.open_spec_gaps_count),
        ("Unverified Claims Flagged", bundle.coverage.unverified_claims_count),
        ("Needs QA Decision Cases", bundle.coverage.needs_qa_decision_count),
    ]
    start_row = 7
    for offset, (k, v) in enumerate(metrics_rows):
        r = start_row + offset
        ws_sum.cell(row=r, column=1, value=k)
        ws_sum.cell(row=r, column=2, value=v)
        if offset == 0:
            _style_header_row(ws_sum, r)
        else:
            ws_sum.cell(row=r, column=1).font = Font(bold=True)
            ws_sum.cell(row=r, column=2).alignment = WRAP_ALIGN

    # Breakdown tables
    bd_row = start_row + len(metrics_rows) + 2
    ws_sum.cell(row=bd_row, column=1, value="Breakdown by Test Type").font = SECTION_FONT
    ws_sum.cell(row=bd_row, column=3, value="Breakdown by Priority").font = SECTION_FONT
    ws_sum.cell(row=bd_row, column=5, value="Breakdown by Review Status").font = SECTION_FONT

    for idx, (k, v) in enumerate(sorted(bundle.coverage.by_test_type.items()), start=1):
        ws_sum.cell(row=bd_row + idx, column=1, value=k)
        ws_sum.cell(row=bd_row + idx, column=2, value=v)
    for idx, (k, v) in enumerate(sorted(bundle.coverage.by_priority.items()), start=1):
        ws_sum.cell(row=bd_row + idx, column=3, value=k)
        ws_sum.cell(row=bd_row + idx, column=4, value=v)
    for idx, (k, v) in enumerate(sorted(bundle.coverage.by_review_status.items()), start=1):
        ws_sum.cell(row=bd_row + idx, column=5, value=k)
        ws_sum.cell(row=bd_row + idx, column=6, value=v)

    # Automation Feasibility Summary Table + Chart
    auto_row = bd_row + max(
        len(bundle.coverage.by_test_type),
        len(bundle.coverage.by_priority),
        len(bundle.coverage.by_review_status),
        1,
    ) + 2
    ws_sum.cell(row=auto_row, column=1, value="Mobile Automation Feasibility Summary").font = SECTION_FONT
    auto_hdr_row = auto_row + 1
    ws_sum.cell(row=auto_hdr_row, column=1, value="Feasibility")
    ws_sum.cell(row=auto_hdr_row, column=2, value="Count")
    ws_sum.cell(row=auto_hdr_row, column=3, value="Share (%)")
    for c_i in (1, 2, 3):
        cell = ws_sum.cell(row=auto_hdr_row, column=c_i)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT

    if bundle.automation_summary and bundle.automation_summary.total_assessed > 0:
        asum = bundle.automation_summary
        feas_items = list(asum.counts_by_feasibility.items())
        for idx, (feas, count) in enumerate(feas_items, start=1):
            r = auto_hdr_row + idx
            pct = round((count / asum.total_assessed) * 100.0, 2)
            ws_sum.cell(row=r, column=1, value=feas)
            ws_sum.cell(row=r, column=2, value=count)
            ws_sum.cell(row=r, column=3, value=f"{pct:.2f}%")

        # Native Excel Bar Chart next to summary
        chart = BarChart()
        chart.title = "Automation Feasibility Breakdown"
        chart.y_axis.title = "Test Cases"
        data_ref = Reference(ws_sum, min_col=2, min_row=auto_hdr_row, max_row=auto_hdr_row + len(feas_items))
        cats_ref = Reference(ws_sum, min_col=1, min_row=auto_hdr_row + 1, max_row=auto_hdr_row + len(feas_items))
        chart.add_data(data_ref, titles_from_data=True)
        chart.set_categories(cats_ref)
        chart.legend = None
        chart.width = 14
        chart.height = 7
        ws_sum.add_chart(chart, f"E{auto_row}")

        # Breakdown by Priority & Test Type
        rate_row = auto_hdr_row + len(feas_items) + 2
        ws_sum.cell(row=rate_row, column=1, value="Automation Rate by Priority").font = SECTION_FONT
        r_hdr = rate_row + 1
        for c_i, h in enumerate(["Priority", "Total", "Automatable", "Partial", "Manual Only", "Clarify", "Auto %"], start=1):
            c = ws_sum.cell(row=r_hdr, column=c_i, value=h)
            c.fill = HEADER_FILL
            c.font = HEADER_FONT
        for offset, (pkey, stats) in enumerate(asum.automatable_rate_by_priority.items(), start=1):
            rr = r_hdr + offset
            ws_sum.cell(row=rr, column=1, value=pkey)
            ws_sum.cell(row=rr, column=2, value=stats["total"])
            ws_sum.cell(row=rr, column=3, value=stats["automatable"])
            ws_sum.cell(row=rr, column=4, value=stats["partially_automatable"])
            ws_sum.cell(row=rr, column=5, value=stats["manual_only"])
            ws_sum.cell(row=rr, column=6, value=stats["needs_tech_clarification"])
            ws_sum.cell(row=rr, column=7, value=f"{stats['automatable_pct']:.2f}%")

        tt_row = r_hdr + len(asum.automatable_rate_by_priority) + 2
        ws_sum.cell(row=tt_row, column=1, value="Automation Rate by Test Type").font = SECTION_FONT
        tt_hdr = tt_row + 1
        for c_i, h in enumerate(["Test Type", "Total", "Automatable", "Partial", "Manual Only", "Clarify", "Auto %"], start=1):
            c = ws_sum.cell(row=tt_hdr, column=c_i, value=h)
            c.fill = HEADER_FILL
            c.font = HEADER_FONT
        for offset, (tkey, stats) in enumerate(asum.automatable_rate_by_test_type.items(), start=1):
            rr = tt_hdr + offset
            ws_sum.cell(row=rr, column=1, value=tkey)
            ws_sum.cell(row=rr, column=2, value=stats["total"])
            ws_sum.cell(row=rr, column=3, value=stats["automatable"])
            ws_sum.cell(row=rr, column=4, value=stats["partially_automatable"])
            ws_sum.cell(row=rr, column=5, value=stats["manual_only"])
            ws_sum.cell(row=rr, column=6, value=stats["needs_tech_clarification"])
            ws_sum.cell(row=rr, column=7, value=f"{stats['automatable_pct']:.2f}%")
        rtm_anchor_row = tt_hdr + len(asum.automatable_rate_by_test_type) + 3
    else:
        ws_sum.cell(row=auto_hdr_row + 1, column=1, value="No automation assessments available")
        rtm_anchor_row = auto_hdr_row + 4

    # Requirement Traceability Matrix (RTM)
    ws_sum.cell(row=rtm_anchor_row - 1, column=1, value="Requirement Traceability Matrix (RTM)").font = SECTION_FONT
    rtm_headers = ["requirement_id", "title", "category", "test_scenario_ids", "test_case_ids", "is_covered"]
    for c_idx, h in enumerate(rtm_headers, start=1):
        c = ws_sum.cell(row=rtm_anchor_row, column=c_idx, value=h)
        c.fill = HEADER_FILL
        c.font = HEADER_FONT

    for r_offset, row_item in enumerate(bundle.coverage.rtm_rows, start=1):
        r = rtm_anchor_row + r_offset
        ws_sum.cell(row=r, column=1, value=row_item.requirement_id)
        ws_sum.cell(row=r, column=2, value=row_item.title).alignment = WRAP_ALIGN
        ws_sum.cell(row=r, column=3, value=row_item.category)
        ws_sum.cell(row=r, column=4, value=", ".join(row_item.test_scenario_ids)).alignment = WRAP_ALIGN
        ws_sum.cell(row=r, column=5, value=", ".join(row_item.test_case_ids)).alignment = WRAP_ALIGN
        ws_sum.cell(row=r, column=6, value="YES" if row_item.is_covered else "NO")

    _auto_fit_columns(ws_sum)

    # ------------------------------------------------------------------
    # Sheet 2: Final Test Cases (Exact 15 Mandatory Columns FIRST + 3 Automation Columns AFTER)
    # ------------------------------------------------------------------
    ws_tc = wb.create_sheet(title=SHEET_NAMES[1])
    tc_all_headers = list(TEST_CASE_FIELDS) + list(TEST_CASE_AUTOMATION_EXTRA_FIELDS)
    ws_tc.append(tc_all_headers)
    _style_header_row(ws_tc, 1)
    ws_tc.freeze_panes = "A2"

    review_status_col_idx = TEST_CASE_FIELDS.index("review_status") + 1
    feas_col_idx = len(TEST_CASE_FIELDS) + 1
    for r_idx, tc in enumerate(bundle.test_cases, start=2):
        row_dict = tc.to_export_row()
        auto_item = auto_by_tc.get(tc.test_case_id)
        row_vals = [row_dict[col] for col in TEST_CASE_FIELDS] + [
            auto_item.automation_feasibility if auto_item else "",
            auto_item.recommended_test_layer if auto_item else "",
            auto_item.feasibility_reason if auto_item else "",
        ]
        ws_tc.append(row_vals)
        for c_idx in range(1, len(tc_all_headers) + 1):
            ws_tc.cell(row=r_idx, column=c_idx).alignment = WRAP_ALIGN
        if tc.review_status in STATUS_FILLS:
            ws_tc.cell(row=r_idx, column=review_status_col_idx).fill = STATUS_FILLS[tc.review_status]
        if auto_item and auto_item.automation_feasibility in FEASIBILITY_FILLS:
            ws_tc.cell(row=r_idx, column=feas_col_idx).fill = FEASIBILITY_FILLS[auto_item.automation_feasibility]

    if bundle.test_cases:
        ws_tc.auto_filter.ref = f"A1:{get_column_letter(len(tc_all_headers))}{len(bundle.test_cases) + 1}"
    _auto_fit_columns(ws_tc, max_width=50)

    # ------------------------------------------------------------------
    # Sheet 3: Requirement Gaps & Questions (SPEC_GAP + ClarificationQuestions + [USER-ANS-xxx])
    # ------------------------------------------------------------------
    ws_gaps = wb.create_sheet(title=SHEET_NAMES[2])
    gap_headers = [
        "item_id / anchor",
        "origin",
        "severity / missing_type",
        "related_req_id",
        "description / impact",
        "question_for_user / ba_po",
        "resolution_status",
        "user_resolution",
        "evidence_citations",
    ]
    ws_gaps.append(gap_headers)
    _style_header_row(ws_gaps, 1)
    ws_gaps.freeze_panes = "A2"

    row_cursor = 2
    for gap in bundle.baseline.resolved_gaps:
        ev_text = "\n".join(f"[{e.anchor_id}] {e.quoted_text}" for e in gap.evidence)
        ws_gaps.append(
            [
                gap.gap_id,
                gap.origin,
                f"{gap.severity} | {gap.issue_type}",
                "",
                gap.description,
                gap.question_for_ba_po,
                gap.resolution_status,
                gap.user_resolution,
                ev_text,
            ]
        )
        for c_idx in range(1, len(gap_headers) + 1):
            ws_gaps.cell(row=row_cursor, column=c_idx).alignment = WRAP_ALIGN
        row_cursor += 1

    recorded_q_ids = {u.question_id for u in bundle.baseline.user_clarifications}
    for uitem in bundle.baseline.user_clarifications:
        ev_text = "\n".join(f"[{e.anchor_id}] {e.quoted_text}" for e in uitem.evidence)
        ws_gaps.append(
            [
                f"{uitem.question_id} [{uitem.anchor_id}]",
                "USER_CLARIFICATION",
                uitem.missing_info_type,
                uitem.related_req_id or "",
                uitem.impact_if_unanswered,
                uitem.question_for_user,
                uitem.decision,
                uitem.user_answer,
                ev_text,
            ]
        )
        for c_idx in range(1, len(gap_headers) + 1):
            ws_gaps.cell(row=row_cursor, column=c_idx).alignment = WRAP_ALIGN
        row_cursor += 1

    for cq in bundle.baseline.clarification_questions:
        if cq.question_id in recorded_q_ids:
            continue
        ev_text = "\n".join(f"[{e.anchor_id}] {e.quoted_text}" for e in cq.evidence)
        ws_gaps.append(
            [
                cq.question_id,
                "ASK_BEFORE_GENERATE",
                cq.missing_info_type,
                cq.related_req_id or "",
                cq.impact_if_unanswered,
                cq.question_for_user,
                "OPEN",
                "",
                ev_text,
            ]
        )
        for c_idx in range(1, len(gap_headers) + 1):
            ws_gaps.cell(row=row_cursor, column=c_idx).alignment = WRAP_ALIGN
        row_cursor += 1

    for xd in bundle.baseline.cross_document_findings:
        ev_a = " ; ".join(f"[{e.anchor_id}] {e.quoted_text}" for e in xd.source_a_evidence)
        ev_b = " ; ".join(f"[{e.anchor_id}] {e.quoted_text}" for e in xd.source_b_evidence)
        ws_gaps.append(
            [
                xd.finding_id,
                f"CROSS_DOC ({xd.comparison_pair})",
                f"{xd.severity} | {xd.issue_type}",
                "",
                xd.description,
                xd.question_for_user,
                "LOGGED",
                "",
                f"Source A: {ev_a}\nSource B: {ev_b}".strip(),
            ]
        )
        for c_idx in range(1, len(gap_headers) + 1):
            ws_gaps.cell(row=row_cursor, column=c_idx).alignment = WRAP_ALIGN
        row_cursor += 1

    _auto_fit_columns(ws_gaps, max_width=55)

    # ------------------------------------------------------------------
    # Sheet 4: Review Audit Trail
    # ------------------------------------------------------------------
    ws_audit = wb.create_sheet(title=SHEET_NAMES[3])
    audit_headers = [
        "timestamp",
        "round_num",
        "step_name",
        "actor",
        "entity_type",
        "entity_id",
        "action",
        "ticket_id",
        "summary",
    ]
    ws_audit.append(audit_headers)
    _style_header_row(ws_audit, 1)
    ws_audit.freeze_panes = "A2"

    for r_idx, ch in enumerate(bundle.change_history, start=2):
        ws_audit.append(
            [
                ch.timestamp,
                ch.round_num,
                ch.step_name,
                ch.actor,
                ch.entity_type,
                ch.entity_id,
                ch.action,
                ch.ticket_id or "",
                ch.summary,
            ]
        )
        for c_idx in range(1, len(audit_headers) + 1):
            ws_audit.cell(row=r_idx, column=c_idx).alignment = WRAP_ALIGN
    _auto_fit_columns(ws_audit, max_width=60)

    # ------------------------------------------------------------------
    # Sheet 5: Automation Feasibility
    # ------------------------------------------------------------------
    ws_auto = wb.create_sheet(title=SHEET_NAMES[4])
    auto_headers = [
        "TC ID",
        "Priority",
        "Test Type",
        "Feasibility",
        "Recommended Layer",
        "Auto Priority",
        "Reason",
        "Prerequisites / Blockers",
        "Tech Questions",
    ]
    ws_auto.append(auto_headers)
    _style_header_row(ws_auto, 1)
    ws_auto.freeze_panes = "A2"

    for r_idx, item in enumerate(bundle.automation_assessments, start=2):
        tc = tc_by_id.get(item.tc_id)
        ws_auto.append(
            [
                item.tc_id,
                tc.priority if tc else "",
                tc.test_type if tc else "",
                item.automation_feasibility,
                item.recommended_test_layer,
                item.automation_priority,
                item.feasibility_reason,
                "\n".join(item.prerequisites_or_blockers),
                item.clarification_needed_for_auto,
            ]
        )
        for c_idx in range(1, len(auto_headers) + 1):
            ws_auto.cell(row=r_idx, column=c_idx).alignment = WRAP_ALIGN
        if item.automation_feasibility in FEASIBILITY_FILLS:
            ws_auto.cell(row=r_idx, column=4).fill = FEASIBILITY_FILLS[item.automation_feasibility]

    if bundle.automation_assessments:
        ws_auto.auto_filter.ref = f"A1:{get_column_letter(len(auto_headers))}{len(bundle.automation_assessments) + 1}"
    _auto_fit_columns(ws_auto, max_width=55)

    wb.save(str(path))
    return path
