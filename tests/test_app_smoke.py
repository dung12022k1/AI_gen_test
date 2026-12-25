"""Smoke and UI interaction tests for Streamlit app.py, Multi-Project workspace, and Demo 10-step runner."""

from __future__ import annotations

from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest

from core.ingestion import ingest_document


ROOT_DIR = Path(__file__).resolve().parent.parent


def test_sample_srs_ingests_cleanly() -> None:
    snap = ingest_document(ROOT_DIR / "samples" / "sample_srs.txt")
    assert len(snap.blocks) >= 5
    assert snap.blocks[0].anchor_id == "SRS-P01-B001"


def test_streamlit_app_renders_and_starts_sample_run_in_web_mode(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_QA_DB_PATH", str(tmp_path / "ui_test.db"))
    monkeypatch.setenv("AI_QA_PROJECTS_DIR", str(tmp_path / "projects"))
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    at = AppTest.from_file(str(ROOT_DIR / "app.py"), default_timeout=15)
    at.run()
    assert not at.exception
    assert any("AI Auto Test" in t.value for t in at.title)

    # Default config is now API_AUTO; click "Web toàn bộ" preset and start sample run
    agent01_radio = next(r for r in at.sidebar.radio if r.key == "mode_agent_01_new")
    assert agent01_radio.value == "API_AUTO"
    assert any(r.key == "mode_agent_05_new" for r in at.sidebar.radio)

    web_preset_btn = next(b for b in at.sidebar.button if b.label == "Web toàn bộ")
    web_preset_btn.click().run()
    assert not at.exception

    sample_btn = next(b for b in at.button if b.label == "Dùng SRS mẫu (SmartPay Mobile App)")
    sample_btn.click().run()
    assert not at.exception
    assert any("Đang chờ bạn gửi sang Web AI" in m.value and "Gemini Web Pro" in m.value for m in at.info)


def test_streamlit_demo_10_step_completes_with_generated_test_cases(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("AI_QA_DB_PATH", str(tmp_path / "ui_demo.db"))
    monkeypatch.setenv("AI_QA_PROJECTS_DIR", str(tmp_path / "projects"))
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    at = AppTest.from_file(str(ROOT_DIR / "app.py"), default_timeout=15)
    at.run()
    assert not at.exception

    demo_btn = next(b for b in at.button if "Chạy Demo 10 Bước" in b.label)
    demo_btn.click().run()
    assert not at.exception
    # Demo pauses at Gate 1 HITL for Q-001 & GAP-01
    assert any("Tạm dừng để hỏi bạn" in w.value for w in at.warning)

    # Confirm Gate 1 (skips REQ-005, runs Batch 1 & 2, Step 6A/6B, Step 9.5, Step 10 Export!)
    gate1_submit = next(b for b in at.button if "Xác nhận & Bắt đầu sinh Test Case" in b.label)
    gate1_submit.click().run()
    assert not at.exception
    assert any("Đã hoàn thành!" in s.value for s in at.success)


def test_streamlit_create_multi_project_workspace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AI_QA_DB_PATH", str(tmp_path / "ui_proj.db"))
    proj_dir = tmp_path / "projects"
    monkeypatch.setenv("AI_QA_PROJECTS_DIR", str(proj_dir))

    at = AppTest.from_file(str(ROOT_DIR / "app.py"), default_timeout=15)
    at.run()
    assert not at.exception

    name_input = next(t for t in at.sidebar.text_input if t.label == "Tên Project")
    name_input.set_value("Alpha Mobile App")
    create_btn = next(b for b in at.sidebar.button if "Tạo Project" in b.label)
    create_btn.click().run()

    assert not at.exception
    assert (proj_dir / "alpha-mobile-app" / "project.yaml").exists()
    assert any("Alpha Mobile App" in s.value for s in at.subheader)
