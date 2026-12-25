# AI Auto Test — Tạo Test Case Tự Động Từ Tài Liệu

Ứng dụng hỗ trợ đọc tài liệu (**SRS**, **System Design**, **Figma**), tự động hỏi lại các điểm thiếu thông tin, sinh bộ **Test Case** theo chuẩn ISTQB, đánh giá khả năng **Automation cho Mobile App (Android / iOS)** và xuất ra file **Excel 5 sheets**.

> **Lưu ý khi mở bằng Antigravity ở máy mới:** File [`AGENTS.md`](./AGENTS.md) ở thư mục gốc sẽ được Antigravity tự động đọc mỗi khi mở chat mới để giữ nguyên toàn bộ logic, nguyên tắc kiểm chứng và cấu trúc của dự án.

---

## 1. Cài đặt và chạy trên máy mới (Windows / macOS / Linux)

Yêu cầu: **Python 3.11 hoặc 3.12**.

```bash
# 1. Tạo môi trường ảo mới (không copy thư mục .venv từ máy khác)
python -m venv .venv

# Kích hoạt môi trường:
# - Windows (PowerShell): .venv\Scripts\Activate.ps1
# - Windows (CMD):        .venv\Scripts\activate.bat
# - macOS / Linux:        source .venv/bin/activate

# 2. Cài đặt toàn bộ thư viện
pip install -r requirements.txt

# 3. Tạo file cấu hình .env từ file mẫu
# - macOS / Linux: cp .env.example .env
# - Windows:       copy .env.example .env
```

Mở file `.env` nếu bạn muốn điền khóa miễn phí (có thể bỏ trống nếu chỉ chạy Demo hoặc chế độ copy/paste Web):
- `GEMINI_API_KEY=...` *(lấy miễn phí tại Google AI Studio, không cần thẻ thanh toán)*
- `FIGMA_ACCESS_TOKEN=...` *(tùy chọn — chỉ cần khi muốn đọc trực tiếp link Figma qua API; nếu không có token, chỉ cần upload file ảnh/PDF/JSON xuất từ Figma)*

Khởi động ứng dụng web:

```bash
streamlit run app.py
```

Sau đó mở trình duyệt tại **http://localhost:8501**.

---

## 2. Cách sử dụng nhanh trong 3 bước

1. **Chọn chế độ chạy ở cột bên trái:**
   - **Muốn xem thử ngay không cần API Key:** Chọn `+ Tạo lượt chạy mới`, ở màn hình chính bấm **`Chạy Demo 10 Bước (Không cần API Key)`**.
   - **Chạy tài liệu thật tự động:** Điền `GEMINI_API_KEY` vào `.env`, tạo Project hoặc chọn 1 file SRS rồi bấm bắt đầu.
   - **Dùng AI Web miễn phí (không cần API Key):** Bấm **`Web toàn bộ`** ở cột bên trái để copy prompt sang Gemini Web / Claude Free / ChatGPT Free / Muse AI Web rồi dán kết quả JSON ngược lại vào app.
2. **Trả lời câu hỏi làm rõ (nếu tài liệu còn thiếu ý):**
   - Hệ thống tạm dừng ở mục **`Tạm dừng để hỏi bạn (Tránh AI tự bịa thông tin)`** để bạn điền bổ sung hoặc chọn bỏ qua nhánh đó, rồi bấm **`Xác nhận & Bắt đầu sinh Test Case`**.
3. **Xem Test Case & Tải Excel:**
   - Khi chạy xong, tab **`1. Bảng Test Case & Tải Excel`** tự mở sẵn với nút **`📥 Tải File Excel Test Case (5 Sheets .xlsx)`** và bảng xem trước ngay bên dưới.

---

## 3. Quản lý nhiều dự án & 3 nguồn tài liệu

Mỗi dự án nằm trong một thư mục riêng dưới `projects/<tên-dự-án>/`:

```text
projects/<project-id>/
├── project.yaml        # Cấu hình nền tảng Mobile, chế độ sinh TC, danh sách file
├── srs/                # Tài liệu đặc tả nghiệp vụ (.pdf, .docx, .xlsx, .txt, .md)
├── system-design/      # Thiết kế hệ thống, API spec, DB schema (.md, .yaml, .json, .sql...)
└── figma/              # Ảnh màn hình / file export Figma (.png, .jpg, .pdf, .json...)
```

> **Lưu ý bảo mật Git:** File `.gitignore` giữ nguyên thư mục `projects/` để bạn đồng bộ được cấu trúc dự án giữa các máy. Nếu trong `projects/` có tài liệu thật của công ty (như `projects/test-app-01/`), hãy **đặt repository Git ở chế độ Private** hoặc thêm `projects/` vào `.gitignore` trước khi push công khai.

---

## 4. Chạy kiểm tra tự động (Tests)

```bash
python -m pytest -v
```
