# AGENTS.md — Quy Tắc & Kiến Trúc Cốt Lõi Cho Antigravity (AI Auto Test)

> File này nằm ở thư mục gốc repository nên Antigravity trên bất kỳ máy nào cũng tự động nạp vào mỗi cuộc chat mới trong project này. Mọi thay đổi code hoặc đề xuất giải pháp bắt buộc phải tuân thủ các nguyên tắc dưới đây.

---

## 1. Mục tiêu sản phẩm & Phạm vi hiện tại
- **Tên dự án:** `AI Auto Test` — Hệ thống Multi-Agent QA tự động phân tích tài liệu (`SRS`, `System Design`, `Figma`), sinh bộ Test Scenario / Test Case chuẩn ISTQB (hỗ trợ cả Mobile App Android/iOS và nhiều project độc lập), kiểm tra chéo 2 lượt độc lập và đánh giá khả năng Automation (`Step 9.5`), xuất ra Excel 5 sheets.
- **Chế độ AI (100% Free-friendly):** Cấu hình tại `config/agents_config.yaml` thông qua `llm/router.py` với 2 chế độ cho từng Agent (`agent_01`..`agent_05`):
  - `API_AUTO`: Gọi tự động qua `litellm` (Gemini API Free Tier với `GEMINI_API_KEY` trong `.env`, hoặc `ollama/...` chạy local), có sẵn retry + rate-limit backoff + self-repair JSON.
  - `WEB_BRIDGE`: Tạm dừng workflow tại SQLite (`core/database.py`), dựng Prompt + JSON Schema mẫu (`llm/prompt_builder.py`) để người dùng 1-click copy sang Gemini Web / Claude Free / ChatGPT Free / Muse AI Web và dán JSON trả về.
  - **Demo Offline:** `core/demo_runner.py` chạy trọn vẹn 10 bước + Step 9.5 không cần API Key để test giao diện và luồng Gate 1.

---

## 2. Nguyên tắc cứng BẮT BUỘC (Không được phá vỡ)

1. **Zero Flow Invention — Cấm tuyệt đối tự bịa luồng & Business Rule:**
   - Agent 01 và Agent 02 chỉ được phép trích xuất luồng, màn hình, nút bấm, validation, thông báo lỗi và hành vi Mobile **có ghi rõ trong tài liệu đầu vào** (kèm `anchor_id` dạng `[SRS-...]`, `[SYS-...]`, `[FIG-...]`) hoặc từ câu trả lời người dùng ở Gate 1 (`[USER-ANS-xxx]`).
   - Không tự suy diễn màn hình/hành vi phổ biến trên Mobile (Quên mật khẩu, mất mạng, xoay màn hình, xin quyền thiết bị, khác biệt iOS/Android...) nếu tài liệu không nêu.
   - Mọi `TestCase` có bước/kết quả bịa (`INVENTED_FLOW` / `HALLUCINATED_RULE`) phải bị Agent 04 và `core/verifier.py` bắt và chặn, không xuất thành TC hợp lệ.

2. **Cơ chế "Không biết phải hỏi lại" (Ask-Before-Generate Gate):**
   - Nếu tài liệu gốc thiếu thông tin để viết đủ Precondition / Test Steps / Test Data / Expected Result, CẤM tự đoán. Phải đưa vào danh sách `ClarificationQuestion` hoặc `SPEC_GAP` để hỏi người dùng tại **Gate 1 (Step 4)**.
   - Tại Gate 1, người dùng có thể nhập câu trả lời (lưu thành `UserClarificationSnapshot` gắn mã neo `[USER-ANS-xxx]`) hoặc bấm bỏ qua nhánh chưa rõ. Agent 02 tuyệt đối không tự điền giả định cho câu hỏi chưa trả lời.

3. **Không dùng LLM cho logic tất định (Deterministic First):**
   - Đọc & gắn mã neo tài liệu (`core/ingestion.py`), kiểm chứng dẫn chứng bằng `rapidfuzz` ngưỡng ≥ 80% (`core/verifier.py` - `ORCH-02`), tổng hợp xung đột & giới hạn vòng sửa tối đa 2 vòng (`core/aggregator.py` - `ORCH-03`), luật kiểm soát Automation Mobile (`core/automation_rules.py`), tính % coverage (`core/coverage.py` - `ORCH-04`) và xuất Excel (`core/exporter.py`) phải viết bằng **Python thuần**.

4. **Giữ nguyên cơ chế Maker–Checker 2 pha & Hợp đồng Pydantic v2:**
   - Giao tiếp giữa các Agent (`core/schemas.py`) đi qua Pydantic v2 JSON Schema chặt chẽ, không truyền lịch sử chat tự do.
   - Agent 03 và Agent 04 giữ nguyên **2-Phase Blind Review** (`Blind Pass` lập checklist độc lập trước -> `Audit Pass` mới đối chiếu bài Maker).
   - File Excel xuất ra giữ nguyên **15 cột chuẩn** (`TEST_CASE_FIELDS`) ở đầu sheet `Final Test Cases` (thêm 3 cột `TEST_CASE_AUTOMATION_EXTRA_FIELDS` ở cuối) và sheet thứ 5 `Automation Feasibility`.

5. **Bảo mật, Xác thực & Toàn vẹn dữ liệu gốc:**
   - Tuyệt đối **không** vượt qua đăng nhập / kiểm tra quyền Figma (`AUTH_REQUIRED` / `ACCESS_DENIED` ở `core/figma_connector.py` -> báo rõ hoặc chuyển sang dùng file export `.json`/`.pdf`/ảnh PNG).
   - Tuyệt đối **không** dùng unofficial scraper / cookie hack để tự bấm vào web Claude, ChatGPT, Gemini Web hay Muse AI.
   - **Không** sửa hoặc xóa file tài liệu gốc của người dùng; **không** đọc, in hay commit bí mật trong `.env`.

6. **Trải nghiệm giao diện tiếng Việt dễ hiểu (`app.py`):**
   - Chữ hiển thị trên UI phải dùng **tiếng Việt đời thường, dễ hiểu**, hạn chế thuật ngữ kỹ thuật nội bộ khó hiểu (như `Maker-Checker`, `HITL`, `SPEC_GAP`, `Approved_Req_Baseline`, `ORCH-02`...).
   - Khi chạy xong, luôn ưu tiên hiển thị Tab **`1. Bảng Test Case & Tải Excel`** đầu tiên cùng nút tải Excel 5 sheets ngay trên màn hình.

---

## 3. Cấu trúc mã nguồn chính
- `app.py`: Giao diện Streamlit tiếng Việt (Multi-Project, Context Mobile, chọn chế độ AI, Gate 1 hỏi đáp, Tab Bảng Test Case & Tải Excel).
- `config/agents_config.yaml`: Cấu hình mode (`API_AUTO` / `WEB_BRIDGE`), model mặc định (`gemini/gemini-2.5-flash`), ngưỡng `rapidfuzz` (`80.0`) và `max_revision_loops` (`2`).
- `core/schemas.py`: Toàn bộ Pydantic v2 models (`ProjectConfig`, `ClarificationQuestion`, `UserClarificationSnapshot`, `TestCase`, `AutomationAssessmentItem`, `FinalReportBundle`...).
- `core/ingestion.py`: `ORCH-01` — đọc PDF/DOCX/XLSX/TXT/Markdown/OpenAPI/SQL/XML/SVG/PNG thành `AnchoredBlock`.
- `core/figma_connector.py`: Đọc Figma URL qua REST API chính thức (`FIGMA_ACCESS_TOKEN`) hoặc file Figma export offline.
- `core/project_manager.py`: Quản lý nhiều project độc lập (`projects/<project_id>/project.yaml` + 3 thư mục `srs/`, `system-design/`, `figma/`).
- `core/verifier.py`: `ORCH-02` — kiểm chứng trích dẫn & phát hiện TC bịa luồng/nhánh bị bỏ qua.
- `core/aggregator.py`: `ORCH-03` — tổng hợp `Actionable_Fix_Tickets`, lọc `INVENTED_FLOW` / `SPEC_GAP`.
- `core/automation_rules.py`: Kiểm soát deterministic kết quả Agent 05 (cấm gắn `AUTOMATABLE` cho TC `NEEDS_QA_DECISION`/`REJECTED_*`, cấm tự bịa locator/endpoint).
- `core/coverage.py` & `core/exporter.py`: Tính RTM & xuất JSON + Excel 5 sheets.
- `core/database.py` & `core/demo_runner.py`: Lưu trạng thái SQLite và bộ chạy Demo 10 bước offline.
- `llm/router.py` & `llm/prompt_builder.py`: Router `API_AUTO` / `WEB_BRIDGE` + tách JSON & sinh Repair Prompt.
- `orchestrator/workflow.py`: State machine điều phối 10 bước + Batch `DEEP_ISTQB` + Step 9.5.
- `prompts/`: 7 System Prompt (`agent_01`..`agent05`).

---

## 4. Quy trình làm việc & Kiểm thử bắt buộc (Definition of Done)
- Trước khi báo hoàn thành bất kỳ thay đổi code nào, **bắt buộc** chạy toàn bộ test suite:
  ```bash
  .venv/bin/python -m pytest -v
  # (trên Windows: .venv\Scripts\python -m pytest -v)
  ```
- Tất cả các test phải đạt **100% PASS** (`0 failed`, không xóa/bỏ qua assertion để ép pass).
- Khi viết test cho UI hoặc workflow, **phải** cô lập `AI_QA_DB_PATH` và `AI_QA_PROJECTS_DIR` vào `tmp_path` để không ghi đè `data/` hay `projects/` thật.
- Khi trả lời người dùng, luôn giữ giọng văn ngắn gọn, tiếng Việt dễ hiểu, nói đúng những gì đã kiểm chứng thực tế.
