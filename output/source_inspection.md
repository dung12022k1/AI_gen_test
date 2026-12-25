# BÁO CÁO KIỂM TRA NGUỒN TÀI LIỆU (`source_inspection.md`)

- **Thời điểm kiểm tra:** `2026-12-25T11:18:56+07:00`
- **Workspace:** `/home/adminpc/Downloads/Antigravity (1)/test_auto`
- **Phạm vi:** Kiểm tra cấu trúc `input/`, định dạng hiện có, khả năng đọc của hệ thống hiện tại, khả năng truy cập Figma và đề xuất phương án trích xuất cho 3 nguồn tài liệu (`SRS`, `System Design`, `Figma`). **Chưa triển khai code Document Analyzer, chưa chỉnh sửa/xóa tài liệu, chưa sinh Test Case.**

---

## 1. Kết quả kiểm tra cấu trúc thư mục `input/`

| Đường dẫn dự kiến | Trạng thái thực tế | Chi tiết ghi nhận |
| :--- | :--- | :--- |
| `input/` | **KHÔNG TỒN TẠI** | Chưa có thư mục `input/` tại workspace root. |
| `input/srs/` | **KHÔNG TỒN TẠI** | Chưa có file tài liệu SRS nào trong `input/srs/`. |
| `input/system-design/` | **KHÔNG TỒN TẠI** | Chưa có file tài liệu System Design nào trong `input/system-design/`. |
| `input/figma/figma_link.md` | **KHÔNG TỒN TẠI** | Chưa có thư mục `input/figma/` và chưa có file `figma_link.md`. |

> **Trạng thái dữ liệu:** Hiện tại **chưa có tài liệu đầu vào thật** trong `input/` để xác định định dạng file cụ thể hay đọc URL Figma thực tế. Tất cả nhận định dưới đây phân biệt rõ phần **đã xác nhận từ codebase/môi trường hiện có** và phần **cần người dùng bổ sung / làm rõ**.

---

## 2. Xác định định dạng file SRS và System Design

* **SRS (`input/srs/`):** **Chưa xác định được** do thư mục `input/srs/` chưa tồn tại và chưa có file.
* **System Design (`input/system-design/`):** **Chưa xác định được** do thư mục `input/system-design/` chưa tồn tại và chưa có file.

*(Tài liệu mẫu duy nhất đang có trong repo là `samples/sample_srs.txt`, dùng cho demo MVP trước đó, không nằm trong `input/`.)*

---

## 3. Kiểm tra khả năng đọc các định dạng hiện có trong codebase

Qua kiểm tra trực tiếp `core/ingestion.py` (`ORCH-01`) và môi trường `.venv` (Python 3.12.3):

| Định dạng | Thư viện hiện có | Khả năng đọc hiện tại | Giới hạn / Khoảng trống cần nâng cấp cho Multi-Source |
| :--- | :--- | :--- | :--- |
| `.pdf` | `pymupdf` (`2.3`) | **Đọc được text block theo trang**, sắp xếp thứ tự đọc, gắn neo. | Chưa trích xuất được **hình ảnh/sơ đồ kiến trúc, sequence diagram, wireframe** nhúng trong PDF (hoặc PDF dạng scan ảnh không có text layer). |
| `.docx` | `python-docx` (`1.2.0`) | **Đọc được đoạn văn và bảng** đúng thứ tự body. | Chưa trích xuất được **ảnh sơ đồ, embedded diagrams** hoặc comment/track-changes trong Word. |
| `.xlsx` | `openpyxl` (`3.1.5`) | **Đọc được từng sheet & dòng** (ghép tên cột vào giá trị). | Chưa hỗ trợ `.xls` cũ; sheet nhiều bảng ghép trong 1 tab có thể làm lệch header dòng 1. |
| `.txt`, `.md` | Python thuần (`utf-8`) | **Đọc được theo đoạn/block**, giữ nguyên block Mermaid/text. | Chưa tách ngữ nghĩa chuyên biệt cho OpenAPI/JSON/YAML/code blocks hoặc bảng Markdown lớn. |
| `.json`, `.yaml`, `.yml` *(OpenAPI/Swagger/Schema)* | `pyyaml`, `json` (đã có trong `.venv`) | **Chưa nằm trong `SUPPORTED_EXTENSIONS`** của `core/ingestion.py`. | Cần bổ sung parser riêng để bóc API Specification (endpoints, method, request/response schema, error codes). |
| `.sql`, `.dbml`, `.prisma` *(Database Schema)* | Chưa có parser chuyên dụng | **Chưa hỗ trợ** trong `core/ingestion.py`. | Cần bổ sung parser để bóc bảng, cột, kiểu dữ liệu, khóa chính/ngoại, ràng buộc DB. |
| `.png`, `.jpg`, `.jpeg`, `.svg`, `.drawio` *(Sơ đồ / Mockup)* | `pillow` (`13.0.0`), `lxml` (`6.2.1`) có sẵn | **Chưa hỗ trợ** trong `core/ingestion.py`. | `.drawio`/`.svg` có thể đọc XML/text nhãn; ảnh raster cần OCR hoặc Vision model (`API_AUTO`/`WEB_BRIDGE`) kèm trích dẫn vị trí. |
| `.doc`, `.pptx` | Chưa cài thư viện | **Không hỗ trợ**. | Cần chuyển đổi sang `.docx`/`.pdf` trước khi đưa vào `input/`. |

**Lưu ý kiến trúc gắn mã neo (`core/ingestion.py`):**
* Hiện `core/ingestion.py` đang gắn cứng tiền tố `SRS-` (`SRS-P01-B01`, `SRS-S01-B001`). Khi mở rộng phân tích chéo 3 nguồn, cần tham số hóa tiền tố nguồn để truy vết bằng chứng chính xác: `[SRS-...]`, `[SYS-...]`, `[FIG-...]`.

---

## 4. Kiểm tra URL Figma từ `input/figma/figma_link.md`

* **URL đọc được:** **Không có** (do `input/figma/figma_link.md` chưa tồn tại).

---

## 5. Kiểm tra khả năng truy cập Figma URL & trạng thái xác thực

* **Khả năng truy cập URL thực tế:** **Chưa kiểm tra được** vì chưa có URL từ `input/figma/figma_link.md`.
* **Kiểm tra năng lực tích hợp Figma hiện có trên workspace/môi trường:**
  * Chưa có **Figma MCP Server / Figma Plugin** được cài đặt và kết nối tài khoản trong phiên hiện tại (kiểm tra danh sách plugin đang cài không thấy provider Figma).
  * Trong `.env` hiện chưa có `FIGMA_ACCESS_TOKEN`.
  * Có plugin **Figma** chính thức trên Agent Marketplace (`antigravity-plugins-partners/plugin/figma`) có thể cài và đăng nhập qua cơ chế chính thức nếu bạn muốn đọc trực tiếp file Figma.
* **Nguyên tắc xác thực & quyền truy cập:**
  * Nếu link Figma ở chế độ **Private / Organization / Cần đăng nhập** hoặc chưa cấp quyền token/plugin: hệ thống **sẽ báo dừng rõ ràng (`AUTH_REQUIRED` / `ACCESS_DENIED`)** để bạn cấp quyền (đăng nhập plugin chính thức, cấp Figma Personal Access Token có quyền đọc file, hoặc export JSON/PDF/ảnh thủ công), **tuyệt đối không vượt qua xác thực, không dùng cookie hack hoặc unofficial scraper**.

---

## 6. Đề xuất phương án trích xuất nội dung cho từng nguồn (chuẩn bị cho Document Analyzer)

### A. Nguồn 1 — SRS Document (`input/srs/`)
* **Mục tiêu trích xuất:** `Functional Requirements`, `Business Rules`, `Validation`, `User Flows`, `Constraints`.
* **Cách trích xuất đề xuất:**
  1. Dùng `ORCH-01` (`core/ingestion.py` mở rộng `source_prefix="SRS"`) đọc `.pdf` / `.docx` / `.xlsx` / `.md` / `.txt` thành `AnchoredBlock` bất biến `[SRS-...]`.
  2. Nếu SRS chứa ảnh/sơ đồ luồng trong PDF/DOCX: tách ảnh ra thư mục tạm chỉ đọc kèm neo `[SRS-Pxx-IMGxx]` để phân tích bổ sung (hoặc gắn cờ `NEEDS_VISUAL_REVIEW` nếu chạy thuần text).
  3. Chuẩn hóa đầu ra Pydantic có `EvidenceCitation` trỏ về `[SRS-...]`, tách bạch giữa mục **Đã xác nhận** và **Cần làm rõ**.

### B. Nguồn 2 — System Design Document (`input/system-design/`)
* **Mục tiêu trích xuất:** `System Architecture`, `API Specification`, `Database`, `Data Flow`, `Technical Constraints`.
* **Cách trích xuất đề xuất:**
  1. **Tài liệu văn bản/bảng** (`.pdf`, `.docx`, `.md`, `.txt`, `.xlsx`): dùng parser gắn mã neo riêng `[SYS-...]` (`SYS-P01-B01`, `SYS-S01-B01`).
  2. **Spec cấu trúc kỹ thuật (nếu có):**
     * OpenAPI / Swagger (`.json`, `.yaml`, `.yml`): parser Python tất định đọc từng `path + method`, parameter validation, request/response schema, HTTP status/error codes thành block `[SYS-API-xxx]`.
     * Database schema (`.sql`, `.dbml`): parser bóc tên bảng, cột, kiểu dữ liệu, độ dài, NOT NULL/UNIQUE/FK thành block `[SYS-DB-xxx]`.
     * Sơ đồ text (`.mmd` / khối `mermaid` trong `.md`, `.drawio` XML): giữ nguyên cú pháp/nhãn node-edge thành `[SYS-DIAG-xxx]`.

### C. Nguồn 3 — Figma Design (`input/figma/figma_link.md`)
* **Mục tiêu trích xuất:** `Screens`, `UI Components`, `Navigation`, `User Interactions`, `UI States`, `Error and Empty States`.
* **Cách trích xuất đề xuất (ưu tiên đường chính thống, không vượt xác thực):**
  1. **Parser `figma_link.md`:** Trích xuất `file_key` và `node-id` (nếu link trỏ tới frame/page cụ thể) từ URL hợp lệ (`figma.com/file/...`, `figma.com/design/...`, `figma.com/proto/...`).
  2. **Phương án 1 (Khuyên dùng — Chính thống qua Figma MCP / Figma REST API):**
     * Dùng **Figma Plugin chính thức (`antigravity-plugins-partners/plugin/figma`)** sau khi bạn cài và đăng nhập, **HOẶC** gọi Figma REST API chính thức (`/v1/files/{file_key}`, `/v1/files/{file_key}/nodes`) bằng `FIGMA_ACCESS_TOKEN` của chính bạn trong `.env`.
     * Trích xuất cây Page $\rightarrow$ Frame (`Screens`) $\rightarrow$ Components/Text/Labels (`UI Components`), Prototype `reactions`/`transitionNodeID` (`Navigation` & `User Interactions`), và các variant/frame trạng thái (`UI States`, `Error and Empty States`), gắn mã neo `[FIG-N<node_id>]`.
  3. **Phương án 2 (Fallback khi không thể cấp token/login trực tiếp trên môi trường):**
     * Hỗ trợ đọc file export offline do bạn đặt vào `input/figma/` (VD: JSON xuất từ Figma API, hoặc PDF/ảnh export từng frame kèm danh sách frame) để gắn neo `[FIG-...]` mà không đụng tới xác thực tài khoản.

### D. Định hướng Cross-Document Review (Sau khi trích xuất đủ 3 nguồn)
* Xây dựng bộ đối chiếu chéo (`SRS ↔ System Design`, `SRS ↔ Figma`, `System Design ↔ Figma`) xuất kèm **bằng chứng hai đầu** (`[SRS-...]`, `[SYS-...]`, `[FIG-...]`) cho mỗi phát hiện:
  * **Thiếu sót (`MISSING`):** VD: SRS có rule nhưng System Design chưa có API/validation hoặc Figma thiếu màn hình/Error State.
  * **Mâu thuẫn (`CONTRADICTION`):** VD: độ dài/kiểu dữ liệu ở SRS khác ràng buộc cột DB trong System Design hoặc khác giới hạn input trên Figma.
  * **Không nhất quán (`INCONSISTENCY`):** VD: tên trạng thái, luồng điều hướng, mã lỗi, nhãn nút giữa 3 nguồn không khớp.
* Giữ nguyên kỷ luật **Không tự suy diễn Business Rules** — mọi điểm mơ hồ đẩy sang danh sách **Cần làm rõ (`NEEDS_CLARIFICATION`)**.

---

## 7. Cần bạn xác nhận & bổ sung trước khi triển khai Document Analyzer

1. **Tạo thư mục `input/` và đặt tài liệu mẫu/thật vào:**
   * `input/srs/` (file SRS)
   * `input/system-design/` (file System Design / OpenAPI / SQL nếu có)
   * `input/figma/figma_link.md` (chứa URL Figma)
2. **Xác nhận quyền truy cập Figma:** File Figma là **Public view**, dùng **Figma Plugin đăng nhập sẵn**, dùng **FIGMA_ACCESS_TOKEN**, hay **export offline**?
3. **Xác nhận phạm vi triển khai tiếp theo:** Bạn muốn mình bắt tay code **Document Analyzer (SRS + System Design + Figma + Cross-Document Review)** theo thiết kế trên chưa?
