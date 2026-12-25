"""Giao diện Streamlit cho AI Auto Test — Đơn giản, rõ ràng, hỗ trợ nhiều Project."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
import pandas as pd
import streamlit as st

from core.automation_rules import calculate_automation_summary
from core.coverage import calculate_coverage
from core.database import DatabaseManager
from core.demo_runner import sample_demo_completion
from core.figma_connector import FIGMA_OFFLINE_EXTENSIONS
from core.ingestion import SRS_EXTENSIONS, SYSTEM_DESIGN_EXTENSIONS
from core.project_manager import ProjectManager
from core.schemas import (
    ActionableFixTicket,
    ApprovedReqBaseline,
    AutomationAssessmentItem,
    ClarificationQuestion,
    DocumentSnapshot,
    FigmaSourceConfig,
    GenerationSettings,
    MobileTechnicalContext,
    MultiSourceSnapshot,
    ProjectConfig,
    ReqReviewFinding,
    RequirementAnalysisOutput,
    ResolvedGapItem,
    RunStatus,
    TEST_CASE_AUTOMATION_EXTRA_FIELDS,
    TEST_CASE_FIELDS,
    TestCase,
    TestScenario,
    WebBridgeTask,
    WorkflowStep,
)
from llm.router import load_agents_config
from orchestrator.workflow import STEP_NUM_MAP, QAOrchestrator


APP_ROOT = Path(__file__).resolve().parent
CONFIG_PATH = APP_ROOT / "config" / "agents_config.yaml"
SAMPLE_SRS_PATH = APP_ROOT / "samples" / "sample_srs.txt"

STATUS_LABELS_VI: dict[str, str] = {
    RunStatus.RUNNING.value: "Đang xử lý...",
    RunStatus.WAITING_FOR_WEB_RESPONSE.value: "Chờ dán kết quả từ Web AI",
    RunStatus.WAITING_GATE_1_HITL.value: "Chờ bạn trả lời câu hỏi làm rõ",
    RunStatus.WAITING_GATE_2_QA_DECISION.value: "Chờ QA chốt kết quả",
    RunStatus.COMPLETED.value: "Hoàn thành",
    RunStatus.FAILED.value: "Bị dừng do lỗi",
}

STEP_LABELS_VI: dict[WorkflowStep, str] = {
    WorkflowStep.STEP_1_INGEST: "Bước 1/10: Đọc tài liệu",
    WorkflowStep.STEP_2_REQ_ANALYSIS: "Bước 2/10: Phân tích yêu cầu",
    WorkflowStep.STEP_3A_REQ_REVIEW_BLIND: "Bước 3A/10: Kiểm tra độc lập tài liệu",
    WorkflowStep.STEP_3B_REQ_REVIEW_AUDIT: "Bước 3B/10: Đối chiếu lỗi phân tích",
    WorkflowStep.STEP_4_VERIFY_AND_GATE1: "Bước 4/10: Xác nhận thông tin còn thiếu",
    WorkflowStep.STEP_5_TC_GENERATION: "Bước 5/10: Sinh Test Case",
    WorkflowStep.STEP_6A_TC_REVIEW_BLIND: "Bước 6A/10: Kiểm tra độ phủ Test Case",
    WorkflowStep.STEP_6B_TC_REVIEW_AUDIT: "Bước 6B/10: Soi lỗi Test Case",
    WorkflowStep.STEP_7_AGGREGATE_TICKETS: "Bước 7/10: Tổng hợp điểm cần sửa",
    WorkflowStep.STEP_8_DELTA_REVISION: "Bước 8/10: Sửa Test Case theo góp ý",
    WorkflowStep.STEP_9_DELTA_REVIEW: "Bước 9/10: Kiểm tra lại phần đã sửa",
    WorkflowStep.STEP_9_5_AUTO_ASSESSMENT: "Bước 9.5/10: Đánh giá Auto Mobile",
    WorkflowStep.STEP_10_COVERAGE_AND_EXPORT: "Bước 10/10: Hoàn tất & Xuất Excel",
}


def _init_services() -> tuple[DatabaseManager, QAOrchestrator, ProjectManager, dict[str, Any]]:
    load_dotenv(APP_ROOT / ".env", override=False)
    raw_db = os.getenv("AI_QA_DB_PATH", "data/ai_qa.db")
    db_path = Path(raw_db) if Path(raw_db).is_absolute() else (APP_ROOT / raw_db)
    db = DatabaseManager(db_path)
    raw_projects = os.getenv("AI_QA_PROJECTS_DIR", "projects")
    proj_dir = Path(raw_projects) if Path(raw_projects).is_absolute() else (APP_ROOT / raw_projects)
    pm = ProjectManager(proj_dir)
    orch = QAOrchestrator(
        db=db,
        config_path=CONFIG_PATH,
        export_dir=APP_ROOT / "data" / "exports",
    )
    yaml_cfg = load_agents_config(CONFIG_PATH)
    return db, orch, pm, yaml_cfg


def _orchestrator_for_run(db: DatabaseManager, run_id: str | None) -> QAOrchestrator:
    """Return real QAOrchestrator, or attach sample_demo_completion ONLY for runs flagged DEMO_MODE."""
    demo_snap = db.get_latest_snapshot(run_id, "DEMO_MODE") if run_id else None
    is_demo = bool(demo_snap and demo_snap["payload"].get("enabled"))
    return QAOrchestrator(
        db=db,
        config_path=CONFIG_PATH,
        export_dir=APP_ROOT / "data" / "exports",
        completion_fn=sample_demo_completion if is_demo else None,
    )


def _save_gemini_key_to_env(api_key: str) -> None:
    """Safely update GEMINI_API_KEY in .env without modifying other variables."""
    env_path = APP_ROOT / ".env"
    lines = env_path.read_text(encoding="utf-8").splitlines() if env_path.exists() else []
    updated = False
    new_lines: list[str] = []
    for line in lines:
        if line.startswith("GEMINI_API_KEY="):
            new_lines.append(f"GEMINI_API_KEY={api_key.strip()}")
            updated = True
        else:
            new_lines.append(line)
    if not updated:
        new_lines.insert(0, f"GEMINI_API_KEY={api_key.strip()}")
    env_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")


def _render_sidebar(
    db: DatabaseManager,
    orch: QAOrchestrator,
    pm: ProjectManager,
    yaml_cfg: dict[str, Any],
) -> tuple[str | None, str | None, dict[str, dict[str, Any]], MobileTechnicalContext, GenerationSettings]:
    st.sidebar.title("AI Auto Test")
    st.sidebar.caption("Tạo Test Case chuẩn từ SRS, System Design & Figma")

    if st.session_state.get("gemini_key_input"):
        os.environ["GEMINI_API_KEY"] = str(st.session_state["gemini_key_input"]).strip()

    has_gemini_key = bool(os.getenv("GEMINI_API_KEY", "").strip())
    agents_yaml = yaml_cfg.get("agents", {})
    all_web_default = all(cfg.get("mode") == "WEB_BRIDGE" for cfg in agents_yaml.values())

    if has_gemini_key:
        st.sidebar.success("Đã có GEMINI_API_KEY (chạy tự động được)")
    elif all_web_default:
        st.sidebar.info("Đang dùng chế độ Copy–Paste sang Web AI miễn phí")
    else:
        st.sidebar.info("Chưa có GEMINI_API_KEY: nhập key bên dưới để chạy tự động, hoặc bấm **Chạy thử Demo** / chuyển sang **Web toàn bộ**.")

    with st.sidebar.expander("Nhập GEMINI_API_KEY (Miễn phí)", expanded=not has_gemini_key and not all_web_default):
        key_val = st.text_input(
            "Dán GEMINI_API_KEY (ẩn ký tự)",
            type="password",
            key="gemini_key_input",
            placeholder="AIza...",
        )
        if key_val.strip() and st.button("Lưu key vào .env", use_container_width=True):
            _save_gemini_key_to_env(key_val)
            os.environ["GEMINI_API_KEY"] = key_val.strip()
            st.success("Đã lưu GEMINI_API_KEY.")
            st.rerun()

    # 1. Project Workspace Selector
    st.sidebar.divider()
    st.sidebar.subheader("1. Chọn Dự án (Project)")
    projects = pm.list_projects()
    proj_options = ["Chạy nhanh 1 file (không tạo Project)"] + [
        f"{p.project_id} | {p.name}" for p in projects
    ]
    active_proj_id = st.session_state.get("selected_project_id")
    proj_default_idx = 0
    if active_proj_id:
        for i, p in enumerate(projects, start=1):
            if p.project_id == active_proj_id:
                proj_default_idx = i
                break

    chosen_proj_label = st.sidebar.selectbox("Dự án hiện tại", proj_options, index=proj_default_idx)
    selected_project_id: str | None = None
    selected_project: ProjectConfig | None = None
    if chosen_proj_label != "Chạy nhanh 1 file (không tạo Project)":
        selected_project_id = chosen_proj_label.split(" | ")[0].strip()
        if st.session_state.get("selected_project_id") != selected_project_id:
            st.session_state["selected_run_id"] = None
        st.session_state["selected_project_id"] = selected_project_id
        selected_project = pm.load_project(selected_project_id)
    else:
        st.session_state["selected_project_id"] = None

    with st.sidebar.expander("+ Tạo Project mới", expanded=False):
        with st.form("create_project_form"):
            new_name = st.text_input("Tên Project", placeholder="VD: SmartPay Mobile")
            new_app_type = st.selectbox(
                "Loại ứng dụng",
                options=["Mobile App", "Web App", "API / Backend", "Multi-Platform"],
            )
            new_desc = st.text_input("Mô tả ngắn", placeholder="VD: Tính năng chuyển tiền")
            if st.form_submit_button("Tạo Project", use_container_width=True):
                if not new_name.strip():
                    st.warning("Vui lòng nhập Tên Project.")
                else:
                    try:
                        created = pm.create_project(
                            name=new_name,
                            description=new_desc,
                            app_type=new_app_type,
                        )
                        st.session_state["selected_project_id"] = created.project_id
                        st.session_state["selected_run_id"] = None
                        st.success(f"Đã tạo dự án `{created.project_id}`")
                        st.rerun()
                    except Exception as exc:
                        st.error(str(exc))

    # 2. Runs within Project
    st.sidebar.divider()
    st.sidebar.subheader("2. Lịch sử chạy (Runs)")
    runs = db.list_runs(limit=25, project_id=selected_project_id)
    run_options = ["+ Tạo lượt chạy mới"] + [
        f"{r['run_id']} | {r['doc_filename']} [{STATUS_LABELS_VI.get(r['status'], r['status'])}]"
        for r in runs
    ]
    default_idx = 0
    active_id = st.session_state.get("selected_run_id")
    if active_id:
        for i, r in enumerate(runs, start=1):
            if r["run_id"] == active_id:
                default_idx = i
                break

    selected_label = st.sidebar.selectbox("Chọn lượt chạy", run_options, index=default_idx)
    selected_run_id: str | None = None
    selected_run: dict[str, Any] | None = None
    if selected_label != "+ Tạo lượt chạy mới":
        selected_run_id = selected_label.split(" | ")[0].strip()
        st.session_state["selected_run_id"] = selected_run_id
        selected_run = db.get_run(selected_run_id)
    else:
        st.session_state["selected_run_id"] = None

    # 3. Mobile Context & Batch Deep TC Settings
    st.sidebar.divider()
    st.sidebar.subheader("3. Thông tin Mobile & Số lượng TC")

    existing_mc = selected_project.mobile_context if selected_project else MobileTechnicalContext()
    existing_gen = selected_project.generation_settings if selected_project else GenerationSettings()
    if selected_run_id:
        mc_snap = db.get_latest_snapshot(selected_run_id, "MOBILE_TECH_CONTEXT")
        if mc_snap:
            existing_mc = MobileTechnicalContext.model_validate(mc_snap["payload"])
        gen_snap = db.get_latest_snapshot(selected_run_id, "GENERATION_SETTINGS")
        if gen_snap:
            existing_gen = GenerationSettings.model_validate(gen_snap["payload"])

    plat_opts = ["Chưa rõ", "Android", "iOS", "Both"]
    tech_opts = ["Chưa rõ", "Native (Kotlin/Swift)", "Flutter", "React Native"]
    id_opts = ["Chưa rõ", "Có", "Không"]
    mock_opts = ["Chưa rõ", "Có", "Một phần", "Không"]
    depth_opts = ["DEEP_ISTQB", "STANDARD"]

    ctx_scope_key = f"{selected_project_id or 'quick'}_{selected_run_id or 'new'}"
    with st.sidebar.expander("Cấu hình App Mobile & Độ chi tiết", expanded=False):
        target_platform = st.selectbox(
            "Nền tảng",
            options=plat_opts,
            index=plat_opts.index(existing_mc.target_platform),
            key=f"mc_plat_{ctx_scope_key}",
        )
        app_tech = st.selectbox(
            "Công nghệ app",
            options=tech_opts,
            index=tech_opts.index(existing_mc.app_tech),
            key=f"mc_tech_{ctx_scope_key}",
        )
        has_test_ids = st.selectbox(
            "Có testID / resource-id cho Auto không?",
            options=id_opts,
            index=id_opts.index(existing_mc.has_test_ids),
            key=f"mc_ids_{ctx_scope_key}",
        )
        has_staging_mocks = st.selectbox(
            "Có tài khoản test / giả lập OTP-API không?",
            options=mock_opts,
            index=mock_opts.index(existing_mc.has_staging_mocks),
            key=f"mc_mock_{ctx_scope_key}",
        )
        mc_notes = st.text_input(
            "Ghi chú thêm",
            value=existing_mc.notes,
            key=f"mc_notes_{ctx_scope_key}",
        )
        depth_mode = st.selectbox(
            "Mức độ sinh Test Case",
            options=depth_opts,
            index=depth_opts.index(existing_gen.depth_mode),
            help="DEEP_ISTQB: sinh kỹ nhiều ca (Happy, Negative, Boundary, API, UI). STANDARD: sinh cơ bản.",
            key=f"gen_depth_{ctx_scope_key}",
        )
        batch_size = int(
            st.number_input(
                "Số yêu cầu mỗi lượt sinh",
                min_value=1,
                max_value=20,
                value=int(existing_gen.batch_size),
                help="Chia nhỏ để sinh được nhiều Test Case mà AI không bị cắt bớt câu trả lời.",
                key=f"gen_batch_{ctx_scope_key}",
            )
        )
        mobile_ctx = MobileTechnicalContext(
            target_platform=target_platform,  # type: ignore[arg-type]
            app_tech=app_tech,  # type: ignore[arg-type]
            has_test_ids=has_test_ids,  # type: ignore[arg-type]
            has_staging_mocks=has_staging_mocks,  # type: ignore[arg-type]
            notes=mc_notes,
        )
        gen_settings = GenerationSettings(
            depth_mode=depth_mode,  # type: ignore[arg-type]
            batch_size=batch_size,
        )
        if selected_run is not None and st.button("Lưu thông tin vào lượt chạy này", use_container_width=True):
            orch.update_mobile_context(selected_run["run_id"], mobile_ctx)
            st.success("Đã lưu.")

    # 4. Dual-Mode LLM Router
    st.sidebar.divider()
    st.sidebar.subheader("4. Cách AI hoạt động")
    st.sidebar.caption("Chọn `API_AUTO` (tự chạy) hoặc `WEB_BRIDGE` (copy dán sang Web)")

    p_col1, p_col2 = st.sidebar.columns(2)
    if p_col1.button("Auto toàn bộ", use_container_width=True):
        for aid in agents_yaml:
            st.session_state[f"mode_{aid}_{selected_run_id or 'new'}"] = "API_AUTO"
        if selected_run is not None:
            preset_ov = {aid: {"mode": "API_AUTO"} for aid in agents_yaml}
            run_orch = _orchestrator_for_run(db, selected_run["run_id"])
            updated_run = run_orch.update_run_agent_configs(selected_run["run_id"], preset_ov)
            if updated_run["status"] == RunStatus.RUNNING.value:
                run_orch.run_until_pause_or_complete(selected_run["run_id"])
        st.rerun()

    if p_col2.button("Web toàn bộ", use_container_width=True):
        for aid in agents_yaml:
            st.session_state[f"mode_{aid}_{selected_run_id or 'new'}"] = "WEB_BRIDGE"
        if selected_run is not None:
            preset_ov = {aid: {"mode": "WEB_BRIDGE"} for aid in agents_yaml}
            run_orch = _orchestrator_for_run(db, selected_run["run_id"])
            run_orch.update_run_agent_configs(selected_run["run_id"], preset_ov)
        st.rerun()

    overrides: dict[str, dict[str, Any]] = {}
    existing_cfg = selected_run["agent_configs"] if selected_run else {}

    for agent_id, cfg in agents_yaml.items():
        current_agent = existing_cfg.get(agent_id, {})
        default_mode = current_agent.get("mode", cfg.get("mode", "API_AUTO"))
        default_model = current_agent.get("api_model", cfg.get("api_model", "gemini/gemini-2.5-flash"))
        default_web = current_agent.get("web_target", cfg.get("web_target", "Claude Free (claude.ai)"))
        web_options = list(
            cfg.get(
                "web_options",
                ["Claude Free (claude.ai)", "ChatGPT Free (chatgpt.com)", "Gemini Web Pro", "Muse AI Web"],
            )
        )
        if default_web not in web_options:
            web_options.insert(0, default_web)

        with st.sidebar.expander(f"{cfg.get('name', agent_id)} ({default_mode})", expanded=False):
            mode = st.radio(
                "Chế độ",
                options=["API_AUTO", "WEB_BRIDGE"],
                index=0 if default_mode == "API_AUTO" else 1,
                key=f"mode_{agent_id}_{selected_run_id or 'new'}",
                horizontal=True,
            )
            if mode == "API_AUTO":
                api_model = st.text_input(
                    "Model AI (VD: gemini/gemini-2.5-flash hoặc ollama/...)",
                    value=default_model,
                    key=f"model_{agent_id}_{selected_run_id or 'new'}",
                )
                web_target = default_web
            else:
                web_target = st.selectbox(
                    "Web AI sử dụng",
                    options=web_options,
                    index=web_options.index(default_web),
                    key=f"web_{agent_id}_{selected_run_id or 'new'}",
                )
                api_model = default_model

            overrides[agent_id] = {
                "mode": mode,
                "api_model": api_model,
                "web_target": web_target,
            }

    if selected_run is not None:
        if st.sidebar.button("Áp dụng & Chạy tiếp", use_container_width=True):
            run_orch = _orchestrator_for_run(db, selected_run["run_id"])
            run_orch.update_mobile_context(selected_run["run_id"], mobile_ctx)
            updated_run = run_orch.update_run_agent_configs(selected_run["run_id"], overrides)
            if updated_run["status"] == RunStatus.RUNNING.value:
                run_orch.run_until_pause_or_complete(selected_run["run_id"])
            st.rerun()

    return selected_project_id, selected_run_id, overrides, mobile_ctx, gen_settings


def _render_project_workspace(
    pm: ProjectManager,
    orch: QAOrchestrator,
    project_id: str,
    overrides: dict[str, dict[str, Any]],
    mobile_ctx: MobileTechnicalContext,
    gen_settings: GenerationSettings,
) -> None:
    cfg = pm.sync_project_folder(project_id)
    cfg_file = pm.config_path(project_id)

    st.subheader(f"Dự án: {cfg.name}")
    st.caption(
        f"File cấu hình riêng: `{cfg_file}` | Loại: `{cfg.app_type}` | "
        f"Sinh Test Case: `{gen_settings.depth_mode}` ({gen_settings.batch_size} yêu cầu/lượt)"
    )

    c_srs, c_sys, c_fig = st.columns(3)

    with c_srs:
        st.markdown("#### 1. Tài liệu SRS")
        srs_uploads = st.file_uploader(
            "Tải lên SRS (PDF, Word, Excel, TXT, MD)",
            type=[e.lstrip(".") for e in sorted(SRS_EXTENSIONS)],
            accept_multiple_files=True,
            key=f"up_srs_{project_id}",
        )
        if srs_uploads and st.button("Lưu file SRS", key=f"save_srs_{project_id}", use_container_width=True):
            for f in srs_uploads:
                pm.add_uploaded_file(project_id, "srs", f.name, f.getvalue())
            st.success(f"Đã lưu {len(srs_uploads)} file SRS.")
            st.rerun()
        st.write(cfg.srs_files or ["*(Chưa có file SRS)*"])

    with c_sys:
        st.markdown("#### 2. Tài liệu Thiết kế (System Design)")
        sys_uploads = st.file_uploader(
            "Tải lên System Design / OpenAPI / SQL",
            type=[e.lstrip(".") for e in sorted(SYSTEM_DESIGN_EXTENSIONS)],
            accept_multiple_files=True,
            key=f"up_sys_{project_id}",
        )
        if sys_uploads and st.button("Lưu file Thiết kế", key=f"save_sys_{project_id}", use_container_width=True):
            for f in sys_uploads:
                pm.add_uploaded_file(project_id, "system-design", f.name, f.getvalue())
            st.success(f"Đã lưu {len(sys_uploads)} file Thiết kế.")
            st.rerun()
        st.write(cfg.system_design_files or ["*(Không bắt buộc)*"])

    with c_fig:
        st.markdown("#### 3. Thiết kế Figma")
        has_figma_token = bool(os.getenv(cfg.figma.token_env_var, "").strip())
        if has_figma_token:
            st.success(f"Đã có `{cfg.figma.token_env_var}`")
        else:
            st.caption(f"Nếu link Figma khóa quyền, hãy thêm `{cfg.figma.token_env_var}` vào `.env` hoặc tải file export bên dưới.")

        figma_urls_text = st.text_area(
            "Dán link Figma (mỗi dòng 1 link)",
            value="\n".join(cfg.figma.urls),
            height=90,
            key=f"fig_urls_{project_id}",
        )
        fig_mode = st.selectbox(
            "Cách đọc Figma",
            options=["AUTO", "REST_API", "OFFLINE_EXPORT"],
            index=["AUTO", "REST_API", "OFFLINE_EXPORT"].index(cfg.figma.access_mode),
            key=f"fig_mode_{project_id}",
        )
        fig_uploads = st.file_uploader(
            "Hoặc tải file export từ Figma (JSON, PDF, Ảnh)",
            type=[e.lstrip(".") for e in sorted(FIGMA_OFFLINE_EXTENSIONS)],
            accept_multiple_files=True,
            key=f"up_fig_{project_id}",
        )
        if st.button("Lưu thông tin Figma & Dự án", key=f"save_fig_{project_id}", use_container_width=True):
            cfg.mobile_context = mobile_ctx
            cfg.generation_settings = gen_settings
            cfg.figma = FigmaSourceConfig(
                urls=[u.strip() for u in figma_urls_text.splitlines() if u.strip()],
                access_mode=fig_mode,  # type: ignore[arg-type]
                token_env_var=cfg.figma.token_env_var,
                export_files=cfg.figma.export_files,
            )
            pm.save_project(cfg)
            for f in fig_uploads or []:
                pm.add_uploaded_file(project_id, "figma", f.name, f.getvalue())
            st.success("Đã lưu cấu hình dự án.")
            st.rerun()
        st.write(cfg.figma.export_files or ["*(Chưa có file export)*"])

    st.divider()
    act1, act2 = st.columns(2)
    with act1:
        if st.button("Kiểm tra khả năng đọc tài liệu", use_container_width=True):
            cfg.mobile_context = mobile_ctx
            cfg.generation_settings = gen_settings
            pm.save_project(cfg)
            snap = pm.inspect_and_ingest_project(project_id)
            st.session_state[f"inspection_{project_id}"] = snap.model_dump()

    with act2:
        if st.button("Bắt đầu Phân tích & Sinh Test Case", type="primary", use_container_width=True):
            cfg.mobile_context = mobile_ctx
            cfg.generation_settings = gen_settings
            pm.save_project(cfg)
            try:
                rid = orch.start_run_from_project(
                    project_id=project_id,
                    project_manager=pm,
                    agent_overrides=overrides,
                )
                orch.run_until_pause_or_complete(rid)
                st.session_state["selected_run_id"] = rid
                st.rerun()
            except Exception as exc:
                st.error(str(exc))

    cached_insp = st.session_state.get(f"inspection_{project_id}")
    if cached_insp:
        snap = MultiSourceSnapshot.model_validate(cached_insp)
        st.markdown("### Kết quả kiểm tra nguồn tài liệu")
        st.caption(
            f"Số đoạn đọc được — SRS: `{len(snap.srs_blocks)}` | System Design: `{len(snap.system_design_blocks)}` | Figma: `{len(snap.figma_blocks)}`"
        )
        if snap.inspection_items:
            st.dataframe(pd.DataFrame([i.model_dump() for i in snap.inspection_items]), use_container_width=True)
        for rep in snap.figma_reports:
            if rep.status in {"AUTH_REQUIRED", "ACCESS_DENIED"}:
                st.warning(f"Figma `{rep.url}` [{rep.status}]: {rep.message}")


def _render_progress_header(db: DatabaseManager, run: dict[str, Any]) -> None:
    step = WorkflowStep(run["current_step"])
    step_num = STEP_NUM_MAP[step]
    step_text = STEP_LABELS_VI.get(step, step.value)
    if step == WorkflowStep.STEP_5_TC_GENERATION:
        bstate = db.get_latest_snapshot(run["run_id"], "STEP5_BATCH_STATE")
        if bstate and bstate["payload"].get("total_batches", 1) > 1:
            p = bstate["payload"]
            step_text = f"Bước 5/10: Sinh Test Case (Lượt {p['next_batch_idx'] + 1}/{p['total_batches']})"

    status = run["status"]
    status_vi = STATUS_LABELS_VI.get(status, status)

    st.markdown(f"**Tiến trình hiện tại:** {step_text} — **Trạng thái:** `{status_vi}`")
    st.caption(f"Mã lượt chạy: `{run['run_id']}` | Dự án: `{run.get('project_id') or 'Chạy nhanh 1 file'}` | Số lần sửa lại: `{run['revision_round']}/2`")

    pct = 0.95 if step == WorkflowStep.STEP_9_5_AUTO_ASSESSMENT else min(max(step_num / 10.0, 0.05), 1.0)
    st.progress(pct)


def _render_web_bridge_panel(orch: QAOrchestrator, run: dict[str, Any]) -> None:
    task: WebBridgeTask = run["pending_web_task"]
    st.info(
        f"**Đang chờ bạn gửi sang Web AI ({task.target_platform})** — `{task.ui_label}`\n\n"
        "1. Bấm nút **Copy** ở góc trên bên phải khung **Prompt** bên dưới.\n"
        f"2. Dán sang trang **{task.target_platform}** để AI trả lời.\n"
        "3. Copy kết quả AI trả về, dán vào ô bên dưới rồi bấm **Gửi kết quả**."
    )

    if task.last_error:
        st.error("Kết quả AI trả về bị thiếu hoặc sai định dạng — hãy copy **Prompt sửa lỗi** bên dưới dán lại cho AI:")
        st.code(task.last_error, language="text")
        if task.repair_prompt:
            with st.expander("Prompt sửa lỗi (Bấm icon góc phải để Copy)", expanded=True):
                st.code(task.repair_prompt, language="markdown")

    with st.expander("1. Copy Prompt này dán sang Web AI", expanded=not bool(task.last_error)):
        st.code(task.composed_prompt, language="markdown")
        st.download_button(
            "Tải Prompt về máy (.txt)",
            data=task.composed_prompt.encode("utf-8"),
            file_name=f"{run['run_id']}_{task.agent_id}_{task.pass_name}_prompt.txt",
            mime="text/plain",
        )

    with st.form(key=f"web_bridge_form_{run['run_id']}_{task.agent_id}_{task.pass_name}_{task.created_at}"):
        pasted = st.text_area(
            "2. Dán câu trả lời từ Web AI vào đây",
            value=task.last_raw_response or "",
            height=240,
        )
        submitted = st.form_submit_button("Gửi kết quả & Chạy bước tiếp theo", type="primary")
        if submitted:
            if not pasted.strip():
                st.warning("Vui lòng dán câu trả lời của AI trước khi bấm Gửi.")
            else:
                ok, _ = orch.submit_web_bridge_response(run["run_id"], pasted)
                if ok:
                    st.success("Đã kiểm tra hợp lệ! Đang chạy tiếp...")
                st.rerun()


def _render_gate1_panel(db: DatabaseManager, orch: QAOrchestrator, run: dict[str, Any]) -> None:
    st.warning(
        "**Tạm dừng để hỏi bạn (Tránh AI tự bịa thông tin)**\n\n"
        "Tài liệu hiện đang thiếu hoặc mâu thuẫn một số chi tiết bên dưới. "
        "Bạn hãy **trả lời trực tiếp**, hoặc chọn **Bỏ qua nhánh này (Không sinh TC)** rồi bấm xác nhận để sang bước sinh Test Case."
    )
    gate1_snap = db.get_latest_snapshot(run["run_id"], "GATE1_PENDING")
    payload = (
        gate1_snap["payload"]
        if gate1_snap
        else {"gaps": [], "clarification_questions": [], "agent_defects": [], "unverified_notes": []}
    )
    gaps = [ResolvedGapItem.model_validate(g) for g in payload.get("gaps", [])]
    questions = [ClarificationQuestion.model_validate(q) for q in payload.get("clarification_questions", [])]
    defects = [ReqReviewFinding.model_validate(d) for d in payload.get("agent_defects", [])]
    notes = list(payload.get("unverified_notes", []))

    if notes:
        with st.expander(f"Cảnh báo trích dẫn chưa khớp tài liệu gốc ({len(notes)})", expanded=False):
            for n in notes:
                st.write(f"- {n}")

    if defects:
        with st.expander(f"Góp ý từ bước kiểm tra chéo ({len(defects)})", expanded=False):
            for d in defects:
                st.markdown(f"**[{d.finding_id}]** {d.description}")
                if d.suggested_fix:
                    st.caption(f"Gợi ý: {d.suggested_fix}")

    with st.form(key=f"gate1_form_{run['run_id']}"):
        resolutions: dict[str, dict[str, Any]] = {}
        clar_inputs: dict[str, dict[str, Any]] = {}

        if questions:
            st.subheader(f"Câu hỏi cần bạn làm rõ ({len(questions)})")
            for cq in questions:
                ev_str = ", ".join(f"[{e.anchor_id}] \"{e.quoted_text}\"" for e in cq.evidence)
                st.markdown(f"**{cq.question_id}** (Yêu cầu `{cq.related_req_id or 'Chung'}`): {cq.question_for_user}")
                st.caption(f"Nếu bỏ trống: {cq.impact_if_unanswered} | Trích từ: {ev_str or 'Không có'}")
                c1, c2 = st.columns([3, 1.6])
                ans = c1.text_input("Câu trả lời của bạn", key=f"g1_cq_ans_{cq.question_id}")
                action_label = c2.selectbox(
                    "Xử lý",
                    options=["Trả lời & Sinh Test Case", "Bỏ qua nhánh này (Không sinh TC)", "Tạm hoãn"],
                    index=0 if ans.strip() else 1,
                    key=f"g1_cq_dec_{cq.question_id}",
                )
                if action_label == "Trả lời & Sinh Test Case" and ans.strip():
                    decision = "ANSWERED"
                elif action_label == "Tạm hoãn":
                    decision = "DEFERRED"
                else:
                    decision = "SKIPPED_BRANCH"
                clar_inputs[cq.question_id] = {"answer": ans, "decision": decision}
                st.divider()

        if gaps:
            st.subheader(f"Điểm thiếu sót cần BA/PO xác nhận ({len(gaps)})")
            for g in gaps:
                ev_str = ", ".join(f"[{e.anchor_id}] \"{e.quoted_text}\"" for e in g.evidence)
                st.markdown(f"**{g.gap_id}**: {g.question_for_ba_po}")
                st.caption(f"Chi tiết: {g.description} | Trích từ: {ev_str}")
                c1, c2 = st.columns([3, 1])
                ans = c1.text_input("Ghi chú / Quyết định", key=f"g1_ans_{g.gap_id}")
                status = c2.selectbox(
                    "Trạng thái",
                    options=["ANSWERED", "DEFERRED", "WAIVED"],
                    index=0 if ans.strip() else 2,
                    key=f"g1_st_{g.gap_id}",
                )
                resolutions[g.gap_id] = {"answer": ans, "status": status}
                st.divider()

        if not questions and not gaps:
            st.info("Không có câu hỏi mở; bấm nút bên dưới để bắt đầu sinh Test Case.")

        confirm = st.form_submit_button("Xác nhận & Bắt đầu sinh Test Case", type="primary")
        if confirm:
            orch.submit_gate1_resolution(
                run["run_id"],
                user_resolutions=resolutions,
                user_clarification_inputs=clar_inputs,
            )
            st.rerun()


def _render_gate2_panel(db: DatabaseManager, orch: QAOrchestrator, run: dict[str, Any]) -> None:
    st.error("**Cần QA chốt cuối (sau 2 lần tự sửa vẫn còn điểm chưa thống nhất)**")
    tkt_snap = db.get_latest_snapshot(run["run_id"], "FIX_TICKETS")
    tickets = [ActionableFixTicket.model_validate(t) for t in (tkt_snap["payload"] if tkt_snap else [])]
    pending = [t for t in tickets if t.status == "NEEDS_QA_DECISION"]

    with st.form(key=f"gate2_form_{run['run_id']}"):
        decisions: dict[str, dict[str, str]] = {}
        for t in pending:
            st.markdown(f"**{t.ticket_id}** — Test Case liên quan: {', '.join(t.affected_test_case_ids)}")
            st.write(t.instruction)
            c1, c2 = st.columns([1.2, 2])
            choice = c1.selectbox(
                "Quyết định của bạn",
                options=["MARK_APPROVED", "APPROVE_AS_IS", "REJECT_INVENTED", "SKIP_TEST_CASE"],
                key=f"g2_dec_{t.ticket_id}",
            )
            note = c2.text_input("Ghi chú", key=f"g2_note_{t.ticket_id}")
            decisions[t.ticket_id] = {"decision": choice, "note": note}
            st.divider()

        if st.form_submit_button("Chốt quyết định & Xuất báo cáo", type="primary"):
            orch.submit_gate2_qa_decisions(run["run_id"], decisions)
            st.rerun()


def _render_inspector_tabs(db: DatabaseManager, run: dict[str, Any]) -> None:
    run_id = run["run_id"]
    tab_tc, tab_req, tab_src, tab_log = st.tabs(
        [
            "1. Bảng Test Case & Tải Excel",
            "2. Yêu cầu & Điểm mâu thuẫn",
            "3. Tài liệu gốc đã đọc",
            "4. Nhật ký chạy",
        ]
    )

    with tab_tc:
        final_snap = db.get_latest_snapshot(run_id, "FINAL_OUTPUT")
        base_snap = db.get_latest_snapshot(run_id, "APPROVED_BASELINE")
        tc_snap = db.get_latest_snapshot(run_id, "CURRENT_TEST_CASES")
        ts_snap = db.get_latest_snapshot(run_id, "CURRENT_SCENARIOS")
        tkt_snap = db.get_latest_snapshot(run_id, "FIX_TICKETS")
        auto_snap = db.get_latest_snapshot(run_id, "AUTOMATION_ASSESSMENT")

        if final_snap:
            payload = final_snap["payload"]
            json_path = Path(payload["json_path"])
            xlsx_path = Path(payload["xlsx_path"])
            st.success("Đã hoàn thành! Bạn có thể xem bảng Test Case và tải file báo cáo Excel 5 sheets ngay bên dưới.")
            dl1, dl2 = st.columns(2)
            if xlsx_path.exists():
                dl1.download_button(
                    "📥 Tải File Excel Test Case (5 Sheets .xlsx)",
                    data=xlsx_path.read_bytes(),
                    file_name=f"{run_id}_final_test_report.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    type="primary",
                    use_container_width=True,
                )
            if json_path.exists():
                dl2.download_button(
                    "📥 Tải Dữ liệu JSON (.json)",
                    data=json_path.read_bytes(),
                    file_name=f"{run_id}_final_report.json",
                    mime="application/json",
                    use_container_width=True,
                )

        if base_snap and tc_snap:
            base = ApprovedReqBaseline.model_validate(base_snap["payload"])
            scenarios = [TestScenario.model_validate(x) for x in (ts_snap["payload"] if ts_snap else [])]
            active_cases = [
                TestCase.model_validate(x)
                for x in tc_snap["payload"]
                if x.get("review_status") != "REJECTED_INVENTED"
            ]
            cov = calculate_coverage(base, scenarios, active_cases, len(base.unverified_claims_notes))
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Độ phủ yêu cầu", f"{cov.requirement_coverage_pct:.1f}%")
            m2.metric("Yêu cầu có TC", f"{cov.covered_requirements}/{cov.total_requirements}")
            m3.metric("Tổng Test Case", cov.total_test_cases)
            m4.metric("Cần QA chốt", cov.needs_qa_decision_count)

        auto_by_tc: dict[str, AutomationAssessmentItem] = {}
        if auto_snap and auto_snap["payload"]:
            auto_items = [AutomationAssessmentItem.model_validate(a) for a in auto_snap["payload"]]
            auto_by_tc = {a.tc_id: a for a in auto_items}
            if base_snap and tc_snap:
                asum = calculate_automation_summary(test_cases=active_cases, assessments=auto_items)
                a1, a2, a3, a4 = st.columns(4)
                a1.metric("Auto ổn định", asum.counts_by_feasibility.get("AUTOMATABLE", 0))
                a2.metric("Auto 1 phần", asum.counts_by_feasibility.get("PARTIALLY_AUTOMATABLE", 0))
                a3.metric("Test tay (Manual)", asum.counts_by_feasibility.get("MANUAL_ONLY", 0))
                a4.metric("Cần hỏi Dev", asum.counts_by_feasibility.get("NEEDS_TECH_CLARIFICATION", 0))

        if tc_snap:
            cases = [TestCase.model_validate(x) for x in tc_snap["payload"]]
            feas_filter = "Tất cả"
            if auto_by_tc:
                feas_filter = st.selectbox(
                    "Lọc Test Case theo khả năng Automation",
                    options=[
                        "Tất cả",
                        "AUTOMATABLE",
                        "PARTIALLY_AUTOMATABLE",
                        "MANUAL_ONLY",
                        "NEEDS_TECH_CLARIFICATION",
                    ],
                    key=f"filter_feas_{run_id}",
                )

            rows = []
            for tc in cases:
                a_item = auto_by_tc.get(tc.test_case_id)
                if feas_filter != "Tất cả":
                    if not a_item or a_item.automation_feasibility != feas_filter:
                        continue
                r_dict = tc.to_export_row()
                r_dict["Automation Feasibility"] = a_item.automation_feasibility if a_item else ""
                r_dict["Recommended Layer"] = a_item.recommended_test_layer if a_item else ""
                r_dict["Automation Reason"] = a_item.feasibility_reason if a_item else ""
                rows.append(r_dict)

            cols = list(TEST_CASE_FIELDS) + list(TEST_CASE_AUTOMATION_EXTRA_FIELDS)
            st.subheader(f"Bảng Test Case ({len(rows)} ca)")
            st.dataframe(pd.DataFrame(rows, columns=cols), use_container_width=True)

            if auto_by_tc:
                filtered_assessments = [
                    a.model_dump()
                    for a in auto_by_tc.values()
                    if feas_filter == "Tất cả" or a.automation_feasibility == feas_filter
                ]
                with st.expander(f"Chi tiết đánh giá khả năng Auto Mobile ({len(filtered_assessments)} ca)"):
                    st.dataframe(pd.DataFrame(filtered_assessments), use_container_width=True)
        else:
            st.info("Chưa có Test Case — hãy hoàn tất bước phân tích & xác nhận câu hỏi ở trên.")

        if tkt_snap and tkt_snap["payload"]:
            tickets = [ActionableFixTicket.model_validate(t) for t in tkt_snap["payload"]]
            with st.expander(f"Danh sách điểm cần sửa trong quá trình Review ({len(tickets)})"):
                st.dataframe(pd.DataFrame([t.model_dump() for t in tickets]), use_container_width=True)

    with tab_req:
        base_snap = db.get_latest_snapshot(run_id, "APPROVED_BASELINE")
        req_snap = db.get_latest_snapshot(run_id, "REQ_ANALYSIS_V1")
        if base_snap:
            base = ApprovedReqBaseline.model_validate(base_snap["payload"])
            st.success(f"Đã chốt {len(base.requirements)} yêu cầu đầu vào")
            st.dataframe(pd.DataFrame([r.model_dump() for r in base.requirements]), use_container_width=True)
            if base.cross_document_findings:
                st.subheader(f"Mâu thuẫn / Thiếu sót giữa các tài liệu ({len(base.cross_document_findings)})")
                st.dataframe(pd.DataFrame([c.model_dump() for c in base.cross_document_findings]), use_container_width=True)
            if base.user_clarifications:
                st.subheader("Câu trả lời của bạn & Nhánh bỏ qua")
                st.dataframe(pd.DataFrame([u.model_dump() for u in base.user_clarifications]), use_container_width=True)
            if base.resolved_gaps:
                st.subheader("Các điểm thiếu trong tài liệu (Gaps)")
                st.dataframe(pd.DataFrame([g.model_dump() for g in base.resolved_gaps]), use_container_width=True)
        elif req_snap:
            req = RequirementAnalysisOutput.model_validate(req_snap["payload"])
            st.info(f"Bản phân tích nháp ({len(req.requirements)} yêu cầu)")
            st.dataframe(pd.DataFrame([r.model_dump() for r in req.requirements]), use_container_width=True)
        else:
            st.caption("Chưa có dữ liệu phân tích yêu cầu.")

    with tab_src:
        ms_snap = db.get_latest_snapshot(run_id, "MULTI_SOURCE_V0")
        doc_snap = db.get_latest_snapshot(run_id, "DOCUMENT_V0")
        if ms_snap:
            ms = MultiSourceSnapshot.model_validate(ms_snap["payload"])
            st.caption(
                f"Đã đọc: SRS ({len(ms.srs_blocks)} đoạn) | System Design ({len(ms.system_design_blocks)} đoạn) | Figma ({len(ms.figma_blocks)} đoạn)"
            )
            if ms.inspection_items:
                st.dataframe(pd.DataFrame([i.model_dump() for i in ms.inspection_items]), use_container_width=True)
            st.text_area("Nội dung đã gắn mã trích dẫn", value=ms.to_anchored_text(), height=260, disabled=True)
        elif doc_snap:
            doc = DocumentSnapshot.model_validate(doc_snap["payload"])
            st.caption(f"Tài liệu: `{doc.filename}` ({len(doc.blocks)} đoạn)")
            st.text_area("Nội dung đã gắn mã trích dẫn", value=doc.to_anchored_text(), height=260, disabled=True)

    with tab_log:
        history = db.list_change_history(run_id)
        if history:
            st.dataframe(pd.DataFrame([h.model_dump() for h in history]), use_container_width=True)
        else:
            st.caption("Chưa có nhật ký chạy.")


def main() -> None:
    st.set_page_config(page_title="AI Auto Test", layout="wide")
    db, orch, pm, yaml_cfg = _init_services()
    selected_project_id, selected_run_id, overrides, mobile_ctx, gen_settings = _render_sidebar(db, orch, pm, yaml_cfg)

    st.title("AI Auto Test — Tạo Test Case tự động từ Tài liệu")

    if selected_run_id is None:
        if selected_project_id:
            _render_project_workspace(pm, orch, selected_project_id, overrides, mobile_ctx, gen_settings)
            return

        st.info(
            "**Cách sử dụng nhanh (3 bước):**\n"
            "1. Nếu chưa có `GEMINI_API_KEY`, bạn bấm ngay nút **Chạy Demo 10 Bước** bên dưới để xem toàn bộ kết quả mẫu.\n"
            "2. Muốn chạy **tự động với tài liệu thật**: dán `GEMINI_API_KEY` (miễn phí từ Google AI Studio) vào menu bên trái, hoặc bấm **Web toàn bộ** để dùng miễn phí qua ChatGPT/Claude/Gemini Web.\n"
            "3. Muốn quản lý **nhiều dự án** với đủ **SRS + System Design + Figma**: mở menu bên trái $\\rightarrow$ **1. Chọn Dự án** $\\rightarrow$ **+ Tạo Project mới**."
        )

        uploaded = st.file_uploader(
            "Tải lên 1 file tài liệu SRS để chạy nhanh (PDF, Word, Excel, TXT, MD)",
            type=["pdf", "docx", "xlsx", "txt", "md"],
        )
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            if st.button("Chạy từ file vừa tải lên", type="primary", disabled=uploaded is None, use_container_width=True):
                assert uploaded is not None
                rid = orch.start_run_from_bytes(
                    uploaded.name,
                    uploaded.getvalue(),
                    upload_dir=APP_ROOT / "data" / "uploads",
                    agent_overrides=overrides,
                    mobile_context=mobile_ctx,
                    generation_settings=gen_settings,
                )
                orch.run_until_pause_or_complete(rid)
                st.session_state["selected_run_id"] = rid
                st.rerun()
        with col_b:
            if st.button("Dùng SRS mẫu (SmartPay Mobile App)", use_container_width=True):
                rid = orch.start_run_from_file(
                    SAMPLE_SRS_PATH,
                    agent_overrides=overrides,
                    mobile_context=mobile_ctx,
                    generation_settings=gen_settings,
                )
                orch.run_until_pause_or_complete(rid)
                st.session_state["selected_run_id"] = rid
                st.rerun()
        with col_c:
            if st.button("Chạy Demo 10 Bước (Không cần API Key)", use_container_width=True):
                demo_ov = {aid: {"mode": "API_AUTO"} for aid in yaml_cfg.get("agents", {})}
                demo_orch = QAOrchestrator(
                    db=db,
                    config_path=CONFIG_PATH,
                    export_dir=APP_ROOT / "data" / "exports",
                    completion_fn=sample_demo_completion,
                )
                rid = demo_orch.start_run_from_file(
                    SAMPLE_SRS_PATH,
                    agent_overrides=demo_ov,
                    mobile_context=mobile_ctx,
                    generation_settings=gen_settings,
                )
                db.save_snapshot(rid, 1, "DEMO_MODE", "v1", {"enabled": True})
                demo_orch.run_until_pause_or_complete(rid)
                st.session_state["selected_run_id"] = rid
                st.rerun()
        return

    run = db.get_run(selected_run_id)
    if run is None:
        st.error("Không tìm thấy lượt chạy này.")
        return

    run_orch = _orchestrator_for_run(db, selected_run_id)
    if db.get_latest_snapshot(selected_run_id, "DEMO_MODE"):
        st.info("Đang chạy **Bản Demo mẫu** (dữ liệu mô phỏng để xem thử kết quả, không cần API Key).")

    _render_progress_header(db, run)
    st.divider()

    status = run["status"]
    if status == RunStatus.FAILED.value:
        st.error(f"Bị dừng tại `{run['current_step']}`: {run['error_message']}")
        if st.button("Thử chạy lại bước hiện tại", type="primary"):
            run_orch.resume_after_error(run["run_id"])
            st.rerun()
    elif status == RunStatus.WAITING_FOR_WEB_RESPONSE.value:
        _render_web_bridge_panel(run_orch, run)
    elif status == RunStatus.WAITING_GATE_1_HITL.value:
        _render_gate1_panel(db, run_orch, run)
    elif status == RunStatus.WAITING_GATE_2_QA_DECISION.value:
        _render_gate2_panel(db, run_orch, run)
    elif status == RunStatus.RUNNING.value:
        if st.button("Tiếp tục chạy", type="primary"):
            run_orch.run_until_pause_or_complete(run["run_id"])
            st.rerun()

    st.divider()
    _render_inspector_tabs(db, run)


if __name__ == "__main__":
    main()
