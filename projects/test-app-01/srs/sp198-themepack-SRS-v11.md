# Tài liệu đặc tả yêu cầu phần mềm - Ứng dụng tùy biến màn hình chính Android

## 1. Thông tin tài liệu

| Mục | Giá trị |
|---|---|
| Dự án | SP198 - ThemePack |
| Phiên bản | 11 |
| Trạng thái | READY_FOR_REVIEW |
| Xem trên Panda | http://localhost:5173/artifact-versions/01a26457-92ca-73fa-b102-2d3da30c9b5c |

### Lịch sử phiên bản

| Phiên bản | Nhãn | Thời điểm | Người phụ trách | Lý do | Mô tả |
|---|---|---|---|---|---|
| 1 | 1.0 | 2026-12-10T09:03:24.724Z | AI (mock BA Agent) | AI sinh noi dung | AI sinh noi dung |
| 2 | 2.0 | 2026-12-11T04:09:25.593Z | AI (mock BA Agent) | AI sinh noi dung | AI sinh noi dung |
| 3 | 3.0 | 2026-12-11T04:38:11.541Z | AI (mock BA Agent) | AI sinh noi dung | AI sinh noi dung |
| 4 | 4.0 | 2026-12-11T06:21:22.990Z | AI (mock BA Agent) | AI sinh noi dung | AI sinh noi dung |
| 5 | 5.0 | 2026-12-11T06:50:18.347Z | AI (mock BA Agent) | AI sinh noi dung | AI sinh noi dung |
| 6 | 6.0 | 2026-12-11T07:21:11.036Z | AI (mock BA Agent) | AI sinh noi dung | AI sinh noi dung |
| 7 | 7.0 | 2026-12-11T07:24:24.448Z | AI (mock BA Agent) | AI sinh noi dung | AI sinh noi dung |
| 8 | 8.0 | 2026-12-11T07:27:20.617Z | AI (mock BA Agent) | AI sinh noi dung | AI sinh noi dung |
| 9 | 9.0 | 2026-12-11T07:28:46.916Z | AI (mock BA Agent) | AI sinh noi dung | AI sinh noi dung |
| 10 | 10.0 | 2026-12-11T08:56:47.825Z | AI (mock BA Agent) | AI sinh noi dung | AI sinh noi dung |
| 11 | 11.0 | 2026-12-11T09:03:10.543Z | AI (mock BA Agent) | AI sinh noi dung | AI sinh noi dung |

## 2. Tài liệu nghiệp vụ tổng quan

### 2.1 Tổng quan

Ứng dụng Android, phát hành trên Google Play, giúp người dùng thay đổi đồng bộ hình nền, biểu tượng ứng dụng và tiện ích trên màn hình chính chỉ bằng vài thao tác, không cần kiến thức kỹ thuật hay thiết kế. Hỗ trợ từ Android 8.0 trở lên, chỉ dành cho điện thoại; không có phiên bản trên nền tảng khác. Tên sản phẩm chính thức chưa chốt; thiết kế hiện dùng tên Themes Pack.

Bối cảnh: người dùng muốn màn hình chính có phong cách thống nhất thường phải tự tìm và phối hình nền, bộ biểu tượng, tiện ích từ nhiều nguồn; một số người thích phong cách giao diện iOS nhưng dùng thiết bị Android; nhiều người muốn đưa ảnh, màu và phông chữ riêng lên màn hình chính nhưng không biết dùng công cụ thiết kế.

Giá trị mang lại:
- Tất cả trong một: mỗi Chủ đề là gói phối sẵn gồm Hình nền, Biểu tượng và Tiện ích cùng phong cách; người dùng áp dụng tất cả trong một luồng (một lần bắt đầu, có thể cần xác nhận nhiều lần trong hộp thoại hệ thống) hoặc áp dụng từng thành phần [⚠ Vấn đề #14](#issue-iss-014).
- Tự do chọn riêng: Hình nền, Biểu tượng và Tiện ích có thư viện độc lập với nhiều mẫu hơn nội dung tuyển chọn trong Chủ đề.
- Phong cách iOS trên Android thể hiện qua nội dung Chủ đề, Biểu tượng và Tiện ích.
- Dấu ấn cá nhân: Tự thiết kế Biểu tượng và Tiện ích từ ảnh, màu và phông chữ tự chọn; ảnh cá nhân không rời khỏi thiết bị.

Mô hình kiếm tiền duy nhất là quảng cáo bên trong giao diện ứng dụng; không có mua trong ứng dụng hay gói thuê bao. Ứng dụng không yêu cầu tài khoản; nội dung Chủ đề và các thư viện do đội dự án chuẩn bị, phát hành qua máy chủ và cập nhật không cần cập nhật ứng dụng.

Điều hướng chính: Splash → chọn ngôn ngữ lần đầu → giới thiệu 3 màn hình → Home (lần mở sau: Splash → Home). Từ Home người dùng vào danh sách Chủ đề, thư viện Hình nền, Biểu tượng, Tiện ích, Tự thiết kế, Của tôi và Cài đặt. Mọi lần áp dụng thành công đều ghi mục tương ứng vào Của tôi.

Quy tắc lỗi dùng chung:
- Mất kết nối mạng khi tải dữ liệu từ máy chủ → hiển thị màn hình No Internet (Whoops!) kèm nút Retry và nút Go setting mở cài đặt mạng của thiết bị.
- Ngoại tuyến nhưng có dữ liệu trong bộ nhớ đệm → hiển thị dữ liệu bộ nhớ đệm gần nhất, chỉ cho áp dụng thành phần đã đủ tài nguyên trên thiết bị.
- Ngoại tuyến và thiếu tài nguyên cần thiết → hiển thị thông báo yêu cầu kết nối mạng, giữ nguyên màn hình hiện tại.
- API trả lỗi → hiển thị thông báo lỗi ngắn kèm nút Retry; Retry gọi lại đúng yêu cầu vừa thất bại.
- Yêu cầu quá 15 giây chưa phản hồi → coi là hết thời gian chờ, ẩn Loading, hiển thị thông báo lỗi kèm nút Retry.
- Trong thời gian xử lý (tải danh sách, lấy tài nguyên, áp dụng) → hiển thị Loading hoặc khung chờ và khóa nút đang xử lý để chặn thao tác lặp.
- Danh sách hoặc danh mục rỗng → hiển thị thông báo chưa có nội dung kèm nút xem tất cả.
- Thao tác áp dụng thất bại hoàn toàn → báo lỗi, giữ nguyên trạng thái trước, không ghi Của tôi, không lưu tài nguyên dở dang.
- Không đủ bộ nhớ thiết bị → báo lỗi không đủ dung lượng, không thay đổi gì trên thiết bị.
- Người dùng từ chối quyền → chỉ tính năng cần quyền đó bị ảnh hưởng; từ chối vĩnh viễn thì hiển thị hướng dẫn kèm nút mở cài đặt hệ thống, không hỏi lặp lại.
- Lỗi tải quảng cáo hoặc không có quảng cáo → ẩn vùng quảng cáo, không để khoảng trống, không ảnh hưởng tính năng.

### 2.2 Phạm vi

Phạm vi là Phiên bản 1.0 (Giai đoạn 1), mọi hạng mục ở mức P1, bắt buộc để phát hành:
- Khởi đầu: Splash có logo chuyển động (logo tĩnh khi hệ thống tắt hiệu ứng), chọn ngôn ngữ lần đầu trong danh sách 11 ngôn ngữ [⚠ Vấn đề #2](#issue-iss-002), giới thiệu 3 màn hình [⚠ Vấn đề #3](#issue-iss-003), giải thích trước khi xin quyền theo ngữ cảnh. Splash không có nút, không chứa quảng cáo, không yêu cầu quyền [⚠ Vấn đề #1](#issue-iss-001).
- Chủ đề: duyệt theo danh mục, cuộn tải thêm, kéo xuống làm mới, dùng bộ nhớ đệm khi ngoại tuyến [⚠ Vấn đề #4](#issue-iss-004); xem chi tiết; Áp dụng tất cả (bảng tóm tắt, chạy tuần tự Hình nền → Biểu tượng → Tiện ích, Bỏ qua, Dừng, màn hình kết quả, Thử lại) [⚠ Vấn đề #12](#issue-iss-012) hoặc áp dụng từng thành phần. Mỗi lần áp dụng chỉ lấy tài nguyên của thành phần cần dùng.
- Hình nền: thư viện độc lập, xem trước toàn màn hình, đặt cho Màn hình chính, Màn hình khóa hoặc Cả hai [⚠ Vấn đề #10](#issue-iss-010).
- Biểu tượng: thư viện bộ biểu tượng, tự ghép với ứng dụng đã cài, đổi ứng dụng đích và tên, tạo lối tắt trên màn hình chính [⚠ Vấn đề #5](#issue-iss-005).
- Tiện ích: đồng hồ, lịch, thời tiết, pin, ảnh; chọn mẫu hoặc tải ảnh lên; kích thước Nhỏ 2x2, Vừa 4x2, Lớn 4x4 [⚠ Vấn đề #16](#issue-iss-016).
- Tự thiết kế Biểu tượng (cắt ảnh, màu nền, viền, chữ và phông chữ, xuất thành lối tắt) và Tự thiết kế Tiện ích; quản lý danh sách thiết kế đã lưu [⚠ Vấn đề #9](#issue-iss-009).
- Của tôi: quản lý thành phần đã áp dụng thành công theo ba nhóm Hình nền, Biểu tượng, Tiện ích; mở lại, áp dụng lại, xóa có xác nhận [⚠ Vấn đề #6](#issue-iss-006).
- Cài đặt: Ngôn ngữ, Đánh giá ứng dụng, Chia sẻ, Chính sách, phiên bản ứng dụng, trạng thái quyền, chia sẻ dữ liệu phân tích, đồng ý quảng cáo, trợ giúp [⚠ Vấn đề #7](#issue-iss-007) [⚠ Vấn đề #8](#issue-iss-008).
- Quảng cáo trong giao diện ứng dụng, có danh sách màn hình loại trừ và xin sự đồng ý khi thị trường yêu cầu [⚠ Vấn đề #15](#issue-iss-015).
- Màn hình phụ dùng chung: No Internet, hộp thoại thoát ứng dụng, màn hình chào mừng quay lại [⚠ Vấn đề #11](#issue-iss-011).
Mã use case trong tài liệu được đánh số liên tục theo tài liệu này, không theo đánh số section Figma [⚠ Vấn đề #13](#issue-iss-013).

Tính năng trong phạm vi (theo phân tích nguồn):
- Khởi động, chọn ngôn ngữ lần đầu, giới thiệu và cấp quyền (nhóm: Khởi đầu)
- Danh sách Chủ đề (nhóm: Chủ đề)
- Chi tiết và áp dụng Chủ đề (nhóm: Chủ đề)
- Thư viện Hình nền (nhóm: Hình nền)
- Đổi biểu tượng ứng dụng (nhóm: Biểu tượng)
- Tiện ích màn hình chính (nhóm: Tiện ích)
- Tự thiết kế Biểu tượng và Tiện ích (nhóm: Tự thiết kế)
- Quản lý thành phần đã áp dụng (nhóm: Của tôi)
- Cài đặt và trợ giúp (nhóm: Cài đặt)
- Quảng cáo (nhóm: Kiếm tiền)

Cảnh báo sơ đồ Mermaid (tự động, cần BA kiểm tra): 1 sơ đồ có thể bị vẽ lỗi, giữ ảnh.
- tại useCases[11].activityDiagram: có thể bị vẽ lỗi (ảnh không ổn định), BA kiểm tra

### 2.3 Ngoài phạm vi

Không thuộc Phiên bản 1.0:
- Bảng điều khiển nhanh phong cách iOS và Đảo thông tin động (Dynamic Island): để dành cho phiên bản sau, chỉ xem xét khi tài liệu Feature List bổ sung.
- Tải thủ công toàn bộ một Chủ đề để dùng sau.
- Trình khởi chạy thay thế màn hình chính mặc định; thay biểu tượng gốc trong ngăn ứng dụng hoặc can thiệp hệ thống bằng quyền root.
- Bàn phím tùy biến, màn hình khóa tùy biến, hình nền động, hình nền video.
- Tài khoản người dùng, đồng bộ đám mây, chia sẻ thiết kế, cộng đồng.
- Tạo nội dung bằng trí tuệ nhân tạo.
- Mua trong ứng dụng, gói thuê bao, gói gỡ quảng cáo [⚠ Vấn đề #5](#issue-iss-005).
- Giao diện tối ưu riêng cho máy tính bảng, thiết bị gập và đồng hồ.
- Công cụ quản trị nội dung phía máy chủ.
- Dịch vụ nền thường trực và các quyền hiển thị trên ứng dụng khác, thay đổi cài đặt hệ thống, hiển thị thông báo.

Tính năng ngoài phạm vi (theo phân tích nguồn):
- Bảng điều khiển nhanh phong cách iOS: PRD ghi ngoài phạm vi, để dành cho phiên bản sau (Phase 2). (nguồn: "Bảng điều khiển nhanh phong cách iOS: chưa triển khai trong phiên bản đầu, để dành cho phiên bản sau.")
- Đảo thông tin động (Dynamic Island): Chưa có trong Feature List nên không thuộc Phiên bản 1.0. (nguồn: "Đảo thông tin động (Dynamic Island): chưa có trong tài liệu Feature List nên không thuộc Phiên bản 1.0.")
- Tải thủ công toàn bộ một Chủ đề: Liệt kê trong danh sách Ngoài phạm vi. (nguồn: "Tải thủ công toàn bộ một Chủ đề để dùng sau.")
- Trình khởi chạy thay thế: Ngoài phạm vi, chỉ xem xét ở phiên bản sau. (nguồn: "Trình khởi chạy thay thế màn hình chính mặc định của thiết bị.")
- Thay biểu tượng gốc / can thiệp root: Liệt kê trong danh sách Ngoài phạm vi. (nguồn: "Thay đổi biểu tượng gốc trong ngăn ứng dụng hoặc can thiệp hệ thống bằng quyền root.")
- Bàn phím tùy biến, màn hình khóa tùy biến, hình nền động và video: Liệt kê trong danh sách Ngoài phạm vi. (nguồn: "Bàn phím tùy biến, màn hình khóa tùy biến, hình nền động và hình nền video.")
- Tài khoản, đồng bộ đám mây, chia sẻ thiết kế, cộng đồng: Liệt kê trong danh sách Ngoài phạm vi. (nguồn: "Tài khoản người dùng, đồng bộ đám mây, chia sẻ thiết kế và cộng đồng.")
- Tạo nội dung bằng trí tuệ nhân tạo: Liệt kê trong danh sách Ngoài phạm vi. (nguồn: "Tạo nội dung bằng trí tuệ nhân tạo.")
- Mua trong ứng dụng, thuê bao, gói gỡ quảng cáo: Đã chốt chỉ kiếm tiền bằng quảng cáo. (nguồn: "Mua trong ứng dụng, gói thuê bao và gói gỡ quảng cáo (đã chốt chỉ kiếm tiền bằng quảng cáo).")
- Giao diện tối ưu cho máy tính bảng, thiết bị gập, đồng hồ: Liệt kê trong danh sách Ngoài phạm vi. (nguồn: "Giao diện tối ưu riêng cho máy tính bảng, thiết bị gập và đồng hồ.")

## 3. Tổng hợp đặc tả

### 3.1 Sơ đồ luồng chính

FIG-001 — Luồng tổng thể của ứng dụng tùy biến màn hình chính

![Luồng tổng thể của ứng dụng tùy biến màn hình chính](images/FIG-001.png)

```mermaid
flowchart TD
    SP["Splash"] -->|Lần đầu| LFO["Chọn ngôn ngữ"]
    SP -->|Lần sau| HOME["Home"]
    LFO --> OB1["OB 1"]
    OB1 --> OB2["OB 2 chọn phong cách"]
    OB2 --> OB3["OB 3 gợi ý Chủ đề"]
    OB3 --> HOME
    HOME --> TL["Danh sách Chủ đề"]
    TL --> TD1["Chi tiết Chủ đề"]
    TD1 --> SETAS["Bảng Set As"]
    HOME --> SR["Search"]
    HOME --> WL["Thư viện Wallpaper"]
    WL --> WP["Preview hình nền"]
    WP --> WS["Wallpaper Set"]
    HOME --> IS["Icons Set"]
    IS --> SI["Selected Icons"]
    SI --> SA["Select App"]
    HOME --> DIY["DIY Icons"]
    HOME --> WG["Thư viện Widget"]
    WG --> CS["Choose Size Widget"]
    CS --> OK["Set up Successfully"]
    HOME --> MINE["Mine"]
    MINE --> MT["My Theme"]
    MINE --> LG["Languages"]
    HOME -.->|Back| QUIT["Popup Quit App"]
    TD1 -.->|Back| TL
    TL -.->|Back| HOME
    WP -.->|Back| WL
    WL -.->|Back| HOME
    SA -.->|Back| SI
    SI -.->|Back| IS
    IS -.->|Back| HOME
    DIY -.->|Back| HOME
    CS -.->|Back| WG
    WG -.->|Back| HOME
    MT -.->|Back| MINE
    MINE -.->|Back| HOME
    SR -.->|Back| HOME
  LG -.->|"Quay lại"| MINE
```

### 3.2 Sơ đồ use case

FIG-002 — Sơ đồ use case tổng quan

![Sơ đồ use case tổng quan](images/FIG-002.png)

```mermaid
flowchart LR
  A1(("Người dùng"))
  U1["UC-001 Khởi động lần đầu và chọn ngôn ngữ"]
  U2["UC-002 Cấp quyền theo ngữ cảnh"]
  U3["UC-003 Duyệt danh sách Chủ đề"]
  U4["UC-004 Áp dụng tất cả một Chủ đề"]
  U5["UC-005 Áp dụng từng thành phần của Chủ đề"]
  U6["UC-006 Thử lại thành phần chưa hoàn tất"]
  U7["UC-007 Đặt hình nền từ thư viện"]
  U8["UC-008 Đổi biểu tượng bằng lối tắt"]
  U9["UC-009 Thêm tiện ích từ mẫu có sẵn"]
  U10["UC-010 Thêm tiện ích bằng ảnh tải lên"]
  U11["UC-011 Chỉnh sửa tiện ích đã thêm"]
  U12["UC-012 Tự thiết kế Biểu tượng"]
  U13["UC-013 Tự thiết kế Tiện ích"]
  U14["UC-014 Quản lý danh sách thiết kế"]
  U15["UC-015 Xem và áp dụng lại mục trong Của tôi"]
  U16["UC-016 Xóa mục trong Của tôi"]
  U17["UC-017 Đổi ngôn ngữ trong Cài đặt"]
  U18["UC-018 Đánh giá và chia sẻ ứng dụng"]
  U19["UC-019 Quản lý quyền, dữ liệu và xem trợ giúp"]
  U20["UC-020 Hiển thị quảng cáo"]
  SYS(("Hệ thống"))
  A1 --> U1
  A1 --> U2
  A1 --> U3
  A1 --> U4
  A1 --> U5
  A1 --> U6
  A1 --> U7
  A1 --> U8
  A1 --> U9
  A1 --> U10
  A1 --> U11
  A1 --> U12
  A1 --> U13
  A1 --> U14
  A1 --> U15
  A1 --> U16
  A1 --> U17
  A1 --> U18
  A1 --> U19
  A1 --> U20
  U20 --> SYS
```

### 3.3 Danh sách use case

| Mã | Tên | Mục tiêu |
|---|---|---|
| UC-001 | Khởi động lần đầu và chọn ngôn ngữ | Đưa người dùng từ lúc mở ứng dụng đến Home với ngôn ngữ phù hợp và hiểu giá trị ứng dụng. |
| UC-002 | Cấp quyền theo ngữ cảnh | Xin quyền đúng lúc cần, có giải thích, và cho tính năng tiếp tục khi quyền bị từ chối. |
| UC-003 | Duyệt danh sách Chủ đề | Cho người dùng khám phá Chủ đề theo danh mục và mở Chủ đề muốn xem. |
| UC-004 | Áp dụng tất cả một Chủ đề | Áp dụng Hình nền, Biểu tượng và Tiện ích của một Chủ đề trong một luồng với một lần bắt đầu. |
| UC-005 | Áp dụng từng thành phần của Chủ đề | Áp dụng riêng Hình nền, Biểu tượng hoặc Tiện ích của một Chủ đề theo thứ tự bất kỳ. |
| UC-006 | Thử lại thành phần chưa hoàn tất | Áp dụng lại riêng thành phần thất bại, thành công một phần hoặc bị bỏ qua sau luồng Áp dụng tất cả. |
| UC-007 | Đặt hình nền từ thư viện | Chọn hình nền từ thư viện độc lập, xem trước và đặt cho Màn hình chính, Màn hình khóa hoặc Cả hai. |
| UC-008 | Đổi biểu tượng bằng lối tắt | Chọn bộ biểu tượng, chỉnh ứng dụng đích và tạo lối tắt có biểu tượng mới trên màn hình chính. |
| UC-009 | Thêm tiện ích từ mẫu có sẵn | Thêm một tiện ích từ mẫu có sẵn trong thư viện Tiện ích vào màn hình chính với kích thước đã chọn. |
| UC-010 | Thêm tiện ích bằng ảnh tải lên | Tạo tiện ích Ảnh hoặc tiện ích có nền ảnh từ ảnh người dùng chọn trên thiết bị và thêm vào màn hình chính. |
| UC-011 | Chỉnh sửa tiện ích đã thêm | Cho phép người dùng sửa cấu hình của một tiện ích đang hiển thị trên màn hình chính mà không ảnh hưởng tiện ích khác. |
| UC-012 | Tự thiết kế Biểu tượng | Cho phép người dùng tự tạo biểu tượng cá nhân từ kiểu, màu, kích thước, nền ảnh hoặc màu rồi xuất thành lối tắt trên màn hình chính. |
| UC-013 | Tự thiết kế Tiện ích | Cho phép người dùng tự tạo tiện ích cá nhân từ loại, mẫu, nền, phông chữ và kích thước rồi lưu và thêm lên màn hình chính. |
| UC-014 | Quản lý danh sách thiết kế trong My Theme | Cho phép người dùng xem trong My Theme các thiết kế Biểu tượng và Tiện ích đã tự tạo, mở lại để sửa, áp dụng hoặc xóa. |
| UC-015 | Xem và áp dụng lại mục trong Của tôi | Xem các thành phần đã áp dụng thành công và áp dụng lại riêng từng mục. |
| UC-016 | Xóa mục trong Của tôi | Gỡ một mục khỏi Của tôi sau khi xác nhận, màn hình chính không thay đổi. |
| UC-017 | Đổi ngôn ngữ trong Cài đặt | Đổi ngôn ngữ giao diện ứng dụng, áp dụng ngay không cần khởi động lại. |
| UC-018 | Đánh giá và chia sẻ ứng dụng | Cho người dùng đánh giá ứng dụng trên Google Play và chia sẻ đường dẫn tải ứng dụng. |
| UC-019 | Quản lý quyền, dữ liệu và xem trợ giúp | Xem trạng thái quyền, quản lý chia sẻ dữ liệu và đồng ý quảng cáo, đọc chính sách và trợ giúp. |
| UC-020 | Hiển thị quảng cáo | Tải và hiển thị quảng cáo trong giao diện ứng dụng tại vị trí đã chốt, tôn trọng danh sách màn hình loại trừ và lựa chọn đồng ý của người dùng, không ảnh hưởng thao tác áp dụng. |

## 4. Chi tiết use case

### 4.1 UC-001 — Khởi động lần đầu và chọn ngôn ngữ

**Mục tiêu**

Đưa người dùng từ lúc mở ứng dụng đến Home với ngôn ngữ phù hợp và hiểu giá trị ứng dụng.

**Mô tả**

Luồng khởi đầu của ứng dụng Themes Pack.
- Lần mở đầu tiên: Splash -> Languages -> OB 1 -> OB 2 -> OB 3 -> Home.
- Các lần mở sau: Splash -> Home.
- Splash: logo chuyển động, tên Themes Pack, thanh tiến trình; tự chuyển khi khởi tạo xong.
- Languages: danh sách 11 ngôn ngữ ghi bằng tên gốc, chọn sẵn ngôn ngữ thiết bị, nút Save [⚠ Vấn đề #2](#issue-iss-002).
- Giới thiệu 3 màn: OB 1 Make it yours; OB 2 What style do you like? (chọn phong cách Christmas, New Year, IOS Style, Anime, Cute, Minimal); OB 3 Recomened for you (Chủ đề gợi ý, Get Theme, Go to Home) [⚠ Vấn đề #3](#issue-iss-003) [⚠ Vấn đề #17](#issue-iss-017).
- Màn Welcome Back! chào người dùng quay lại, nút Explore Now [⚠ Vấn đề #11](#issue-iss-011).

**Tác nhân**

- Người dùng

**Điều kiện kích hoạt**

Người dùng mở ứng dụng (khởi động nguội).

**Điều kiện trước**

- Ứng dụng đã được cài trên thiết bị Android 8.0 trở lên.

**Điều kiện sau**

- Thành công: Ngôn ngữ được lưu, giới thiệu được đánh dấu hoàn tất hoặc bỏ qua, Home hiển thị.
- Thất bại: Người dùng thoát trước khi nhấn Save thì lần mở sau hiển thị lại Languages.

**Luồng chính**

FIG-087 — Minh hoạ luồng Khởi động lần đầu và chọn ngôn ngữ

![Minh hoạ luồng Khởi động lần đầu và chọn ngôn ngữ](images/FIG-087.png)

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn biểu tượng Themes Pack trên thiết bị. | 2 | Hiển thị màn Splash. | ![splash1](images/FIG-042.png) |
| 3 | — | 4 | Logo chạy hiệu ứng, thanh tiến trình tăng dần. | (cùng màn hình trên) |
| 5 | — | 6 | Mục Language System - English được chọn sẵn, nút Save bật. | ![LFO - trạng thái mặc định](images/FIG-038.png) |
| 7 | Nhấn một mục, ví dụ Spanish. | 8 | Mục được chọn có viền hồng và dấu tích, mục cũ bỏ chọn. | ![LFO - đã chọn ngôn ngữ khác](images/FIG-037.png) |
| 9 | Nhấn nút Save góc trên phải. | 10 | Nút Save bị khóa trong lúc lưu. | (cùng màn hình trên) |
| 11 | — | 12 | OB 1 hiển thị bằng ngôn ngữ đã chọn, chỉ báo 1 of 3. | ![OB 1](images/FIG-039.png) |
| 13 | Nhấn nút Next. | 14 | Chuyển sang OB 2. | (cùng màn hình trên) |
| 15 | — | 16 | Chỉ báo 2 of 3, lưới 6 phong cách, nút Next tắt. | ![OB 2](images/FIG-040.png) |
| 17 | Nhấn thẻ Christmas rồi nhấn Next. | 18 | Thẻ được chọn có viền hồng và dấu tích, Next bật. | (cùng màn hình trên) |
| 19 | — | 20 | Chỉ báo 3 of 3, thẻ Chủ đề hiển thị khung chờ rồi ảnh xem trước. | ![OB 3](images/FIG-041.png) |
| 21 | Nhấn nút Go to Home. | 22 | Chuyển sang Home. | (cùng màn hình trên) |
| 23 | — | 24 | Home hiển thị banner, lối vào thư viện và lưới Chủ đề. | ![Home](images/FIG-044.png) |

**Luồng thay thế**

**Mở ứng dụng các lần sau**

Rẽ từ: luồng chính – bước 1

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn biểu tượng Themes Pack. | 2 | Hiển thị Splash. | ![splash1](images/FIG-042.png) |
| 3 | — | 4 | Khởi tạo xong, bỏ qua Languages và giới thiệu, chuyển thẳng tới Home. | — |

Quay về: bước 24 của luồng chính

**Chào mừng người dùng quay lại**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn biểu tượng Themes Pack. | 2 | Sau Splash hiển thị màn Welcome Back!. | ![Welcome Back!](images/FIG-073.png) |
| 3 | Nhấn nút Explore Now. | 4 | Chuyển tới Home. | (cùng màn hình trên) |

Quay về: bước 24 của luồng chính

**Thiết bị tắt hiệu ứng chuyển động**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn biểu tượng Themes Pack. | 2 | Splash hiển thị logo tĩnh. | ![splash1](images/FIG-042.png) |
| 3 | — | 4 | Khởi tạo xong thì chuyển tiếp ngay. | — |

Quay về: bước 6 của luồng chính

**Giữ ngôn ngữ chọn sẵn**

Rẽ từ: luồng chính – bước 7

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Save khi Language System - English đang được chọn. | 2 | Ngôn ngữ thiết bị được lưu. | ![LFO - trạng thái mặc định](images/FIG-038.png) |

Quay về: bước 12 của luồng chính

**Nhấn Save liên tiếp**

Rẽ từ: luồng chính – bước 9

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Save nhanh nhiều lần. | 2 | Save bị khóa sau lần nhấn đầu, chỉ lưu một lần. | ![LFO - đã chọn ngôn ngữ khác](images/FIG-037.png) |

Quay về: bước 12 của luồng chính

**Bỏ qua giới thiệu**

Rẽ từ: luồng chính – bước 13

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Bỏ qua tại OB 1. | 2 | Giới thiệu được đánh dấu đã bỏ qua. | ![OB 1](images/FIG-039.png) |
| 3 | — | 4 | Chuyển tới Home. | — |

Quay về: bước 24 của luồng chính

**Vuốt xem Chủ đề gợi ý**

Rẽ từ: luồng chính – bước 20

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Vuốt ngang vùng thẻ. | 2 | Thẻ Chủ đề kế tiếp nằm giữa màn. | ![OB 3](images/FIG-041.png) |

Quay về: bước 21 của luồng chính

**Nhấn Get Theme tại OB 3**

Rẽ từ: luồng chính – bước 21

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Get Theme. | 2 | Nút bị khóa trong lúc chuyển màn. | ![OB 3](images/FIG-041.png) |
| 3 | — | 4 | Đánh dấu hoàn tất giới thiệu và mở chi tiết Chủ đề đang chọn. | — |

**Back tại màn Languages**

Rẽ từ: luồng chính – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back của hệ thống. | 2 | Ứng dụng đóng, ngôn ngữ không được lưu. | ![LFO - trạng thái mặc định](images/FIG-038.png) |
| 3 | — | 4 | Lần mở sau hiển thị lại màn Languages. | — |

**Back tại OB 1**

Rẽ từ: luồng chính – bước 12

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back của hệ thống. | 2 | Ứng dụng đóng, ngôn ngữ đã lưu được giữ. | ![OB 1](images/FIG-039.png) |
| 3 | — | 4 | Lần mở sau hiển thị Splash rồi OB 1. | — |

**Back tại OB 2**

Rẽ từ: luồng chính – bước 16

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back của hệ thống. | 2 | Quay lại OB 1, phong cách đã chọn được giữ. | ![OB 2](images/FIG-040.png) |

Quay về: bước 12 của luồng chính

**Back tại OB 3**

Rẽ từ: luồng chính – bước 20

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back của hệ thống. | 2 | Quay lại OB 2, phong cách đã chọn được giữ. | ![OB 3](images/FIG-041.png) |

Quay về: bước 16 của luồng chính

**App vào nền rồi mở lại**

Rẽ từ: luồng chính – bước 16

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Quay lại ứng dụng từ danh sách ứng dụng gần đây. | 2 | Hiển thị đúng màn giới thiệu đang xem, giữ lựa chọn. | ![OB 2](images/FIG-040.png) |

Quay về: bước 16 của luồng chính

**Luồng ngoại lệ**

**Khởi tạo quá ngưỡng**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Logo dừng lặp hiệu ứng, thanh tiến trình giữ nguyên. | ![splash1](images/FIG-042.png) |
| 3 | — | 4 | Chuyển tiếp ngay khi khởi tạo xong. | — |

Quay về: bước 6 của luồng chính

**Mất kết nối khi tải gợi ý**

Rẽ từ: luồng chính – bước 20

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Vùng thẻ hiển thị thông báo cần kết nối mạng kèm Retry, Go to Home vẫn bật. | ![OB 3](images/FIG-041.png) |
| 3 | Nhấn nút Retry trong vùng thẻ. | 4 | Hiển thị khung chờ và tải lại. | (cùng màn hình trên) |

Quay về: bước 20 của luồng chính

**Tải gợi ý quá lâu**

Rẽ từ: luồng chính – bước 20

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ẩn khung chờ, hiển thị thông báo lỗi kèm Retry. | ![OB 3](images/FIG-041.png) |
| 3 | Nhấn nút Retry. | 4 | Tải lại Chủ đề gợi ý. | (cùng màn hình trên) |

Quay về: bước 20 của luồng chính

**API gợi ý trả lỗi**

Rẽ từ: luồng chính – bước 20

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Hiển thị thông báo lỗi ngắn kèm Retry. | ![OB 3](images/FIG-041.png) |
| 3 | Nhấn nút Retry. | 4 | Gọi lại yêu cầu vừa thất bại. | (cùng màn hình trên) |

Quay về: bước 20 của luồng chính

**Quy tắc nghiệp vụ**

- Khi mở ứng dụng lần đầu thì thứ tự là Splash -> Languages -> OB 1 -> OB 2 -> OB 3 -> Home.
- Khi ngôn ngữ đã lưu và giới thiệu đã hoàn tất hoặc bỏ qua thì các lần mở sau đi Splash -> Home.
- Nếu ngôn ngữ thiết bị có trong danh sách thì mục Language System được chọn sẵn; nếu không thì English được chọn sẵn.
- Danh sách ngôn ngữ gồm 11 ngôn ngữ, mỗi ngôn ngữ ghi bằng tên gốc của chính ngôn ngữ đó [⚠ Vấn đề #2](#issue-iss-002).
- Nút Save luôn active vì danh sách luôn có đúng 1 ngôn ngữ được chọn.
- Nếu người dùng thoát trước khi nhấn Save thì lần mở sau hiển thị lại Languages.
- Khi đã hoàn tất hoặc bỏ qua giới thiệu thì giới thiệu không tự hiện lại.
- Lựa chọn phong cách ở OB 2 mặc định ở trạng thái chưa chọn; Next chuyển sang active ngay khi chọn một phong cách.
- OB 3 gợi ý Chủ đề theo phong cách đã chọn ở OB 2 [⚠ Vấn đề #17](#issue-iss-017).
- Splash không có nút, không chứa quảng cáo và không yêu cầu quyền [⚠ Vấn đề #1](#issue-iss-001).
- Splash, Languages và các màn giới thiệu không yêu cầu quyền và không hiển thị quảng cáo.
- Ngôn ngữ chọn ở Languages đổi lại được trong Cài đặt; lựa chọn sau thay thế lựa chọn trước.

**Yêu cầu phi chức năng**

- Splash hiển thị không quá 2 giây trong trường hợp thông thường.
- Khởi động nguội đến khi Home tương tác được không quá 3 giây, không tính Languages, giới thiệu và thời gian tải nội dung từ mạng.
- Đổi ngôn ngữ áp dụng ngay cho toàn bộ giao diện, không cần khởi động lại ứng dụng.
- Splash, Languages và giới thiệu hoàn tất được khi không có mạng; chỉ phần gợi ý ở OB 3 cần mạng.
- Tải gợi ý ở OB 3 có khung chờ, quá 15 giây thì báo lỗi kèm Retry.
- Ứng dụng vào nền rồi mở lại thì giữ đúng màn và lựa chọn đang có.
- Nút và mục chọn có nhãn cho trình đọc màn hình, vùng chạm tối thiểu 48 x 48 dp.
- Ghi nhận sự kiện hoàn tất Languages kèm ngôn ngữ đã chọn, hoàn tất và bỏ qua giới thiệu.
- Nâng cấp ứng dụng không làm mất ngôn ngữ đã chọn và trạng thái giới thiệu.

**Kiểm tra dữ liệu (Validation)**

- Mã ngôn ngữ lưu phải thuộc danh sách 11 ngôn ngữ hỗ trợ.
- Tại Languages phải có đúng 1 ngôn ngữ được chọn khi nhấn Save.
- Tại OB 2 chỉ được chọn 1 phong cách trong 6 phong cách hiển thị.

**API/Dữ liệu**

| Tên | Đầu vào | Đầu ra | Tích hợp |
|---|---|---|---|
| Lấy Chủ đề gợi ý cho OB 3 | Phong cách đã chọn ở OB 2, mã ngôn ngữ giao diện. | Danh sách Chủ đề gợi ý: mã Chủ đề, tên, ảnh xem trước. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Lưu ngôn ngữ và trạng thái giới thiệu | Mã ngôn ngữ đã chọn, cờ đã hoàn tất hoặc bỏ qua giới thiệu, phong cách đã chọn. | Cấu hình khởi đầu dùng để quyết định điều hướng ở lần mở sau. | Lưu trên máy |

**Sơ đồ luồng người dùng**

FIG-003 — Luồng Khởi đầu: khởi động, chọn ngôn ngữ lần đầu, giới thiệu và cấp quyền

![Luồng Khởi đầu: khởi động, chọn ngôn ngữ lần đầu, giới thiệu và cấp quyền](images/FIG-003.png)

```mermaid
flowchart TD
  N_START(("Bắt đầu"))
  S1(["Mở ứng dụng"])
  S2["Hiển thị Splash"]
  S3["Hiển thị màn Languages"]
  S4(["Chọn ngôn ngữ"])
  S5(["Nhấn Save"])
  S6["Lưu ngôn ngữ, hiển thị OB 1"]
  S7(["Nhấn Next"])
  S8["Hiển thị OB 2"]
  S9(["Chọn phong cách, nhấn Next"])
  S10["Hiển thị Chủ đề gợi ý"]
  S11(["Nhấn Go to Home"])
  S12["Hiển thị Home"]
  N_END(("Kết thúc"))
  F1S1(["Mở ứng dụng lần sau"])
  F1S2["Chuyển tới Home"]
  F2S1(["Mở lại ứng dụng"])
  F2S2(["Nhấn Explore Now"])
  F3S1(["Mở ứng dụng"])
  F3S2["Chuyển tiếp khi khởi tạo xong"]
  F4S1(["Nhấn Save ngay"])
  F5S1(["Nhấn Save liên tiếp"])
  F6S1(["Nhấn Bỏ qua"])
  F6S2["Về màn Home"]
  F7S1(["Vuốt thẻ Chủ đề"])
  F8S1(["Nhấn Get Theme"])
  F8S2["Mở chi tiết Chủ đề"]
  F9S1(["Nhấn Back"])
  F9S2["Hiển thị lại Languages"]
  F10S1(["Nhấn Back"])
  F10S2["Hiển thị lại OB 1"]
  F11S1(["Nhấn Back"])
  F12S1(["Nhấn Back"])
  F13S1(["Mở lại sau khi vào nền"])
  F14S1["Khởi tạo quá lâu"]
  F14S2["Chuyển tiếp khi xong"]
  F15S1["Mất kết nối"]
  F15S2(["Nhấn Retry"])
  F16S1["Hết thời gian chờ"]
  F16S2(["Nhấn Retry"])
  F17S1["API trả lỗi"]
  F17S2(["Nhấn Retry"])
  N_HOME(["Trang chủ"])
  N_START --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> S6
  S6 --> S7
  S7 --> S8
  S8 --> S9
  S9 --> S10
  S10 --> S11
  S11 --> S12
  S11 -->|"Về trang chủ"| N_HOME
  S12 --> N_END
  S1 -->|"Thay thế: Mở ứng dụng các lần sau"| F1S1
  F1S1 --> F1S2
  F1S2 -.->|"Quay lại"| S12
  S2 -->|"Thay thế: Chào mừng người dùng quay lại"| F2S1
  F2S1 --> F2S2
  F2S2 -.->|"Quay lại"| S12
  S2 -->|"Thay thế: Thiết bị tắt hiệu ứng chuyển động"| F3S1
  F3S1 --> F3S2
  F3S2 -.->|"Quay lại"| S3
  S4 -->|"Thay thế: Giữ ngôn ngữ chọn sẵn"| F4S1
  F4S1 -.->|"Quay lại"| S6
  S5 -->|"Thay thế: Nhấn Save liên tiếp"| F5S1
  F5S1 -.->|"Quay lại"| S6
  S7 -->|"Thay thế: Bỏ qua giới thiệu"| F6S1
  F6S1 --> F6S2
  F6S2 -.->|"Quay lại"| S12
  S10 -->|"Thay thế: Vuốt xem Chủ đề gợi ý"| F7S1
  F7S1 -.->|"Quay lại"| S11
  S11 -->|"Thay thế: Nhấn Get Theme tại OB 3"| F8S1
  F8S1 --> F8S2
  F8S2 --> N_END
  S3 -->|"Thay thế: Back tại màn Languages"| F9S1
  F9S1 --> F9S2
  F9S2 --> N_END
  S6 -->|"Thay thế: Back tại OB 1"| F10S1
  F10S1 --> F10S2
  F10S2 --> N_END
  S8 -->|"Thay thế: Back tại OB 2"| F11S1
  F11S1 -.->|"Quay lại"| S6
  S10 -->|"Thay thế: Back tại OB 3"| F12S1
  F12S1 -.->|"Quay lại"| S8
  S8 -->|"Thay thế: App vào nền rồi mở lại"| F13S1
  F13S1 -.->|"Quay lại"| S8
  S2 -->|"Ngoại lệ: Khởi tạo quá ngưỡng"| F14S1
  F14S1 --> F14S2
  F14S2 -.->|"Quay lại"| S3
  S10 -->|"Ngoại lệ: Mất kết nối khi tải gợi ý"| F15S1
  F15S1 --> F15S2
  F15S2 -.->|"Quay lại"| S10
  S10 -->|"Ngoại lệ: Tải gợi ý quá lâu"| F16S1
  F16S1 --> F16S2
  F16S2 -.->|"Quay lại"| S10
  S10 -->|"Ngoại lệ: API gợi ý trả lỗi"| F17S1
  F17S1 --> F17S2
  F17S2 -.->|"Quay lại"| S10
  N_HOME --> N_END
```

**Screen Description**

| Màn | Mô tả màn hình | Giao diện |
|---|---|---|
| splash1 | - Màn Splash hiển thị ở mọi lần khởi động nguội, trong lúc ứng dụng khởi tạo.<br>- Nội dung chính:<br>+ Logo trong khung bo góc: Animation<br>+ Tên: Themes Pack<br>+ Progress bar: tăng theo tiến độ khởi tạo<br>+ Dòng chữ: This action may contain advertising [⚠ Vấn đề #1](#issue-iss-001)<br>- Không có nút, không quảng cáo, không yêu cầu quyền.<br><br>Loading:<br>- Trong thời gian khởi tạo → logo chạy hiệu ứng, thanh tiến trình tăng dần.<br>- Thiết bị tắt hiệu ứng chuyển động → hiển thị logo tĩnh.<br>- Khởi tạo xong → lần đầu chuyển sang Languages; các lần sau chuyển sang Home.<br>- Khởi tạo quá 2 giây → dừng lặp hiệu ứng, chuyển tiếp ngay khi xong.<br><br>Back:<br>- User nhấn Back → thoát ứng dụng. | ![splash1 - màn hình khởi động Themes Pack](images/FIG-042.png) |
| LFO - trạng thái mặc định | - Màn Languages cho người dùng chọn ngôn ngữ giao diện ở lần mở đầu tiên.<br>- Nội dung chính:<br>+ Tiêu đề: Languages<br>+ Button: Save<br>+ List ngôn ngữ (Radio, cờ + tên) [⚠ Vấn đề #2](#issue-iss-002):<br>> Language System - English<br>> English<br>> Spanish<br>> Portugese<br>> Hindi<br>> Korean<br>> Japanese<br>> Germany<br>> French<br>> Italy<br>> Indonesia<br>- Language System - [ngôn ngữ thiết bị] mặc định ở trạng thái đã chọn (viền hồng, dấu tích).<br><br>Save:<br>- User nhấn Save → hệ thống lưu ngôn ngữ, đổi giao diện ngay, chuyển sang OB 1.<br>- Save luôn active.<br>- Trong thời gian lưu → khóa Save, chặn nhấn lặp.<br><br>Back:<br>- User nhấn Back → thoát ứng dụng, không lưu; lần mở sau hiển thị lại Languages. | ![LFO - chọn ngôn ngữ lần đầu (khung 2)](images/FIG-038.png) |
| LFO - đã chọn ngôn ngữ khác | - Trạng thái màn Languages sau khi người dùng chọn một ngôn ngữ khác mục chọn sẵn.<br>- Nội dung chính: mục vừa chọn (ví dụ Spanish) có viền hồng và dấu tích; mục chọn trước bỏ chọn.<br><br>Save:<br>- User nhấn Save → hệ thống lưu Spanish, đổi giao diện ngay sang Spanish, chuyển sang OB 1.<br>- Chọn mục → mục đó active, mục cũ deactive.<br><br>Back:<br>- User nhấn Back → thoát ứng dụng, không lưu lựa chọn. | ![LFO - chọn ngôn ngữ lần đầu (khung 1)](images/FIG-037.png) |
| OB 1 | - Màn giới thiệu thứ nhất, giới thiệu giá trị ứng dụng.<br>- Nội dung chính:<br>+ Chỉ báo trang: 1 of 3<br>+ Hình minh họa màn hình chính đã tùy biến<br>+ Tiêu đề: Make it yours<br>+ Mô tả: Explore themes, widgets, and wallpapers.<br><br>Next:<br>- User nhấn Next → chuyển sang OB 2.<br><br>Bỏ qua:<br>- User nhấn Bỏ qua → đánh dấu đã bỏ qua giới thiệu, chuyển sang Home [⚠ Vấn đề #3](#issue-iss-003).<br><br>Back:<br>- User nhấn Back → thoát ứng dụng, ngôn ngữ đã lưu được giữ; lần mở sau hiển thị OB 1. | ![OB 1 - Make it yours](images/FIG-039.png) |
| OB 2 | - Màn giới thiệu thứ hai, người dùng chọn phong cách yêu thích.<br>- Nội dung chính:<br>+ Chỉ báo trang: 2 of 3<br>+ Tiêu đề: What style do you like?<br>+ Mô tả: Choose the style you love.<br>+ Lưới phong cách (Radio card, ảnh + tên):<br>> Christmas<br>> New Year<br>> IOS Style<br>> Anime<br>> Cute<br>> Minimal<br>- Lựa chọn phong cách mặc định ở trạng thái chưa chọn.<br><br>Next:<br>- Chưa chọn phong cách → Next deactive.<br>- Đã chọn phong cách → Next active; User nhấn Next → chuyển sang OB 3.<br><br>Bỏ qua:<br>- User nhấn Bỏ qua → đánh dấu đã bỏ qua giới thiệu, chuyển sang Home [⚠ Vấn đề #3](#issue-iss-003).<br><br>Back:<br>- User nhấn Back → quay lại OB 1, giữ phong cách đã chọn. | ![OB 2 - What style do you like?](images/FIG-040.png) |
| OB 3 | - Màn giới thiệu thứ ba, gợi ý Chủ đề hợp phong cách đã chọn [⚠ Vấn đề #17](#issue-iss-017).<br>- Nội dung chính:<br>+ Chỉ báo trang: 3 of 3<br>+ Tiêu đề: Recomened for you<br>+ Mô tả: Themes that match your style.<br>+ Carousel thẻ Chủ đề: vuốt trái phải để đổi thẻ<br><br>Get Theme:<br>- User nhấn Get Theme → hệ thống đánh dấu hoàn tất giới thiệu, mở chi tiết Chủ đề đang ở giữa.<br>- Chưa tải xong Chủ đề → Get Theme deactive; tải xong → Get Theme active.<br><br>Go to Home:<br>- User nhấn Go to Home → đánh dấu hoàn tất giới thiệu, chuyển sang Home.<br>- Go to Home luôn active, kể cả khi ngoại tuyến.<br><br>Loading:<br>- Trong thời gian tải gợi ý → thẻ hiển thị khung chờ.<br>- Thành công → hiển thị ảnh xem trước Chủ đề.<br><br>Error:<br>- Mất mạng, API lỗi, quá 15 giây → hiển thị thông báo lỗi kèm Retry trong vùng thẻ; Retry → tải lại gợi ý.<br><br>Back:<br>- User nhấn Back → quay lại OB 2. | ![OB 3 - Recomened for you](images/FIG-041.png) |
| Home | - Màn Home là điểm kết thúc của luồng khởi đầu; chi tiết thành phần mô tả tại UC-003.<br>- Nội dung chính: banner Get Theme, lối vào Icons Set, DIY Icons, Widgets, Wallpaper, tab Category, lưới Chủ đề.<br><br>Back:<br>- User nhấn Back → hiển thị hộp thoại Quit App. | ![Home - màn hình chính với Get Theme, Icons Set, DIY Icons, Widgets, Wallpaper](images/FIG-044.png) |
| Welcome Back! | - Màn chào mừng người dùng quay lại sau thời gian không sử dụng [⚠ Vấn đề #11](#issue-iss-011).<br>- Nội dung chính:<br>+ Ảnh ghép các màn hình chính đã tùy biến<br>+ Tiêu đề: Welcome Back!<br>+ Mô tả: Let’s make your screen more magical!<br><br>Explore Now:<br>- User nhấn Explore Now → chuyển sang Home.<br><br>Back:<br>- User nhấn Back → chuyển sang Home. | ![Welcome Back! - chào mừng người dùng quay lại](images/FIG-073.png) |

### 4.2 UC-002 — Cấp quyền theo ngữ cảnh

**Mục tiêu**

Xin quyền đúng lúc cần, có giải thích, và cho tính năng tiếp tục khi quyền bị từ chối.

**Mô tả**

Khi người dùng dùng tính năng cần quyền, ứng dụng giải thích lý do trước rồi mới mở hộp thoại quyền của hệ thống.
- Quyền hiện dùng: vị trí gần đúng, chỉ cho tiện ích thời tiết.
- Ảnh cá nhân chọn qua trình chọn ảnh của hệ thống nên không xin quyền đọc thư viện ảnh.
- Kết quả xử lý:
+ Cấp quyền -> tiếp tục tính năng.
+ Từ chối -> chỉ tính năng cần quyền bị ảnh hưởng, chuyển sang nhập thành phố thủ công.
+ Từ chối vĩnh viễn -> hiển thị hướng dẫn kèm nút mở cài đặt hệ thống.

**Tác nhân**

- Người dùng

**Điều kiện kích hoạt**

Người dùng dùng tính năng cần quyền vị trí gần đúng (thêm tiện ích thời tiết) khi ứng dụng chưa có quyền.

**Điều kiện trước**

- Ứng dụng chưa được cấp quyền vị trí gần đúng.
- Người dùng đang ở luồng thêm tiện ích thời tiết.

**Điều kiện sau**

- Thành công: Quyền vị trí gần đúng được cấp, tiện ích thời tiết dùng vị trí gần đúng.
- Thất bại: Quyền bị từ chối, tiện ích thời tiết chuyển sang nhập thành phố thủ công; các tính năng khác không bị ảnh hưởng.

**Luồng chính**

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Áp dụng ở mẫu tiện ích thời tiết. | 2 | Ứng dụng kiểm tra quyền vị trí. | — |
| 3 | — | 4 | Màn giải thích có nút Tiếp tục và Để sau. | — |
| 5 | Nhấn nút Tiếp tục. | 6 | Nút Tiếp tục bị khóa. | — |
| 7 | — | 8 | Mở hộp thoại quyền vị trí gần đúng của Android. | — |
| 9 | Nhấn tùy chọn cho phép của hộp thoại. | 10 | Hộp thoại đóng. | — |
| 11 | — | 12 | Ghi nhận quyền đã cấp và tiếp tục luồng thêm tiện ích thời tiết. | — |

**Luồng thay thế**

**Đã có quyền vị trí**

Rẽ từ: luồng chính – bước 1

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Áp dụng ở mẫu tiện ích thời tiết. | 2 | Không hiển thị giải thích và hộp thoại. | — |

Quay về: bước 12 của luồng chính

**Chọn Để sau**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Để sau. | 2 | Màn giải thích đóng, không mở hộp thoại hệ thống. | — |
| 3 | — | 4 | Hiển thị ô nhập thành phố thủ công cho tiện ích thời tiết. | — |

**Back tại màn giải thích**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back của hệ thống. | 2 | Đóng màn giải thích, quay về màn tiện ích, giữ lựa chọn mẫu và kích thước. | — |

**Nhấn Tiếp tục liên tiếp**

Rẽ từ: luồng chính – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nhanh nhiều lần. | 2 | Chỉ một hộp thoại quyền được mở. | — |

Quay về: bước 8 của luồng chính

**App vào nền khi đang xin quyền**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Mở lại ứng dụng. | 2 | Luồng tiếp tục tại bước xin quyền. | — |

Quay về: bước 8 của luồng chính

**Luồng ngoại lệ**

**Từ chối quyền vị trí**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn tùy chọn từ chối. | 2 | Hộp thoại đóng. | — |
| 3 | — | 4 | Chuyển tiện ích thời tiết sang nhập thành phố thủ công, các mục khác tiếp tục. | — |

**Quyền bị từ chối vĩnh viễn**

Rẽ từ: luồng chính – bước 1

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Áp dụng ở mẫu tiện ích thời tiết. | 2 | Không mở hộp thoại hệ thống. | — |
| 3 | — | 4 | Hiển thị hướng dẫn cấp quyền kèm nút Mở cài đặt và nút nhập thành phố. | — |
| 5 | Nhấn nút Mở cài đặt. | 6 | Mở trang cài đặt ứng dụng của hệ thống. | — |

**Quay lại sau khi cấp trong Cài đặt**

Rẽ từ: Quyền bị từ chối vĩnh viễn – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Back từ trang cài đặt. | 2 | Ứng dụng kiểm tra lại quyền và nhận quyền đã cấp. | — |

Quay về: bước 12 của luồng chính

**Quay lại khi chưa cấp trong Cài đặt**

Rẽ từ: Quyền bị từ chối vĩnh viễn – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Back từ trang cài đặt. | 2 | Ứng dụng kiểm tra lại quyền, vẫn chưa có quyền. | — |
| 3 | — | 4 | Hiển thị ô nhập thành phố thủ công, không hỏi quyền lặp lại. | — |

**Thu hồi quyền vị trí**

Rẽ từ: luồng chính – bước 12

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Tắt quyền vị trí của ứng dụng trong cài đặt. | 2 | Tiện ích thời tiết giữ dữ liệu cuối kèm thời điểm cập nhật. | — |
| 3 | — | 4 | Lần dùng tính năng cần quyền tiếp theo hiển thị lại màn giải thích. | — |

**Quy tắc nghiệp vụ**

- Khi người dùng dùng tính năng cần quyền thì ứng dụng mới xin quyền, không xin gộp ở đầu luồng.
- Ứng dụng luôn hiển thị giải thích lý do trước khi mở hộp thoại quyền của hệ thống.
- Cấp quyền -> tiếp tục tính năng ngay tại bước đang dừng.
- Từ chối quyền -> chỉ tính năng cần quyền bị ảnh hưởng, chuyển sang phương án thay thế (nhập thành phố thủ công).
- Từ chối vĩnh viễn -> hiển thị hướng dẫn kèm nút Mở cài đặt, không hỏi lặp lại.
- Splash, Languages và các màn giới thiệu không yêu cầu quyền.
- Ứng dụng không xin quyền đọc thư viện ảnh; ảnh chỉ chọn qua trình chọn ảnh của hệ thống.
- Vị trí gần đúng chỉ dùng để lấy thời tiết, không dùng cho phân tích hành vi hay quảng cáo.
- Luồng cấp quyền không hiển thị quảng cáo.

**Yêu cầu phi chức năng**

- Hộp thoại quyền mở trong 1 giây sau khi nhấn Tiếp tục.
- Trạng thái quyền được kiểm tra lại mỗi khi ứng dụng trở lại tiền cảnh.
- Ứng dụng tạm vào nền do hộp thoại hệ thống hoặc trang cài đặt thì luồng tiếp tục tại bước hiện tại khi quay lại.
- Dữ liệu vị trí không gửi cho bộ công cụ quảng cáo hay phân tích; khai báo quyền trên Google Play khớp hành vi thực tế.
- Màn giải thích có nhãn cho trình đọc màn hình, vùng chạm tối thiểu 48 x 48 dp.

**Kiểm tra dữ liệu (Validation)**

- Quyền được xin chỉ là quyền vị trí gần đúng `ACCESS_COARSE_LOCATION`; không xin vị trí chính xác.
- Trạng thái quyền được đọc lại từ hệ thống mỗi khi người dùng quay về ứng dụng, không dùng giá trị lưu cũ.

**API/Dữ liệu**

| Tên | Đầu vào | Đầu ra | Tích hợp |
|---|---|---|---|
| Kiểm tra và xin quyền vị trí gần đúng | Tên quyền cần xin, ngữ cảnh tính năng (tiện ích thời tiết). | Trạng thái quyền: đã cấp, bị từ chối, bị từ chối vĩnh viễn. | Lưu trên máy |

**Sơ đồ luồng người dùng**

FIG-074 — Sơ đồ luồng người dùng (hệ thống tự vẽ từ use case)

![Sơ đồ luồng người dùng (hệ thống tự vẽ từ use case)](images/FIG-074.png)

```mermaid
flowchart TD
  N_START(("Bắt đầu"))
  S1(["Chọn tiện ích thời tiết"])
  S2["Hiển thị giải thích quyền"]
  S3(["Nhấn Tiếp tục"])
  S4["Mở hộp thoại quyền"]
  S5(["Nhấn Cho phép"])
  S6["Tiếp tục tính năng"]
  N_END(("Kết thúc"))
  F1S1(["Chọn tiện ích thời tiết"])
  F2S1(["Nhấn Để sau"])
  F2S2["Hiển thị nhập thành phố"]
  F3S1(["Nhấn Back"])
  F4S1(["Nhấn Tiếp tục liên tiếp"])
  F5S1(["Quay lại ứng dụng"])
  F6S1(["Từ chối quyền"])
  F6S2["Chuyển nhập thành phố"]
  F7S1(["Chọn tiện ích thời tiết"])
  F7S2["Hiển thị hướng dẫn cấp quyền"]
  F7S3(["Nhấn Mở cài đặt"])
  F8S1(["Quay lại ứng dụng"])
  F9S1(["Quay lại ứng dụng"])
  F9S2["Hiển thị nhập thành phố"]
  F10S1(["Thu hồi quyền"])
  F10S2["Hiển thị lại giải thích"]
  N_START --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> S6
  S6 --> N_END
  S1 -->|"Thay thế: Đã có quyền vị trí"| F1S1
  F1S1 -.->|"Quay lại"| S6
  S2 -->|"Thay thế: Chọn Để sau"| F2S1
  F2S1 --> F2S2
  F2S2 --> N_END
  S2 -->|"Thay thế: Back tại màn giải thích"| F3S1
  F3S1 --> N_END
  S3 -->|"Thay thế: Nhấn Tiếp tục liên tiếp"| F4S1
  F4S1 -.->|"Quay lại"| S4
  S4 -->|"Thay thế: App vào nền khi đang xin quyền"| F5S1
  F5S1 -.->|"Quay lại"| S4
  S4 -->|"Ngoại lệ: Từ chối quyền vị trí"| F6S1
  F6S1 --> F6S2
  F6S2 --> N_END
  S1 -->|"Ngoại lệ: Quyền bị từ chối vĩnh viễn"| F7S1
  F7S1 --> F7S2
  F7S2 --> F7S3
  F7S3 -->|"Ngoại lệ: Quay lại sau khi cấp trong Cài đặt"| F8S1
  F8S1 -.->|"Quay lại"| S6
  F7S3 -->|"Ngoại lệ: Quay lại khi chưa cấp trong Cài đặt"| F9S1
  F9S1 --> F9S2
  F9S2 --> N_END
  S6 -->|"Ngoại lệ: Thu hồi quyền vị trí"| F10S1
  F10S1 --> F10S2
  F10S2 --> N_END
```

### 4.3 UC-003 — Duyệt danh sách Chủ đề

**Mục tiêu**

Cho người dùng khám phá Chủ đề theo danh mục và mở Chủ đề muốn xem.

**Mô tả**

Home là nơi khám phá Chủ đề; mỗi Chủ đề là gói phối sẵn gồm Hình nền, Biểu tượng và Tiện ích cùng phong cách.
- Nội dung Home:
+ Thanh trên: biểu tượng tài khoản (Mine), tên Themes Pack, biểu tượng tìm kiếm
+ Banner Chủ đề nổi bật kèm Get Theme
+ Lối vào thư viện: Icons Set, DIY Icons, Widgets, Wallpaper
+ Tab Category
+ Lưới Chủ đề: ảnh xem trước và tên
- Thao tác: lọc theo danh mục, cuộn tải thêm, kéo xuống làm mới, về đầu trang bằng mũi tên, tìm kiếm.
- Nhấn một Chủ đề mở màn Name of category dạng thẻ vuốt, nhấn Get Theme để mở chi tiết Chủ đề.
- Ngoại tuyến: hiển thị danh sách trong bộ nhớ đệm gần nhất; chưa có thì hiển thị màn Whoops!.

**Tác nhân**

- Người dùng

**Điều kiện kích hoạt**

Người dùng vào Home sau Splash, sau giới thiệu, hoặc quay về Home từ màn khác.

**Điều kiện trước**

- Đã hoàn tất luồng khởi đầu (UC-001).

**Điều kiện sau**

- Thành công: Danh sách Chủ đề hiển thị theo danh mục, người dùng mở được chi tiết Chủ đề.
- Thất bại: Hiển thị thông báo lỗi kèm Retry; ngoại tuyến không có bộ nhớ đệm thì hiển thị màn Whoops!.

**Luồng chính**

FIG-088 — Minh hoạ luồng Duyệt danh sách Chủ đề

![Minh hoạ luồng Duyệt danh sách Chủ đề](images/FIG-088.png)

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Mở ứng dụng hoặc nhấn Go to Home. | 2 | Home hiển thị khung chờ. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Lưới hiển thị thẻ khung chờ. | (cùng màn hình trên) |
| 5 | — | 6 | Tab Category đầu tiên được tô hồng, lưới 3 cột ảnh xem trước. | (cùng màn hình trên) |
| 7 | Nhấn một tab Category. | 8 | Tab vừa chọn được tô hồng, tab cũ bỏ chọn. | (cùng màn hình trên) |
| 9 | — | 10 | Lưới hiển thị khung chờ rồi ảnh xem trước của danh mục. | (cùng màn hình trên) |
| 11 | Vuốt lên trên lưới Chủ đề. | 12 | Thanh tab dính trên đầu, mũi tên lên đầu trang xuất hiện. | ![Home - Khi scoll xuống dưới](images/FIG-043.png) |
| 13 | — | 14 | Thẻ khung chờ được thay bằng ảnh xem trước mới. | (cùng màn hình trên) |
| 15 | Nhấn ảnh xem trước của Chủ đề. | 16 | Mở màn Name of category. | (cùng màn hình trên) |
| 17 | — | 18 | Lớp phủ tối với dòng Swipe left or right to see more themes và mũi tên trái phải. | ![Themes - hướng dẫn vuốt](images/FIG-017.png) |
| 19 | Vuốt ngang vùng thẻ. | 20 | Lớp hướng dẫn đóng, thẻ Chủ đề kế tiếp nằm giữa màn. | ![Themes - danh sách Chủ đề theo danh mục](images/FIG-018.png) |
| 21 | Nhấn nút Get Theme cuối màn. | 22 | Nút bị khóa trong lúc chuyển màn. | (cùng màn hình trên) |
| 23 | — | 24 | Mở màn chi tiết của Chủ đề đang ở giữa. | — |

**Luồng thay thế**

**Nhấn Get Theme ở banner**

Rẽ từ: luồng chính – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Get Theme trên banner Chủ đề nổi bật. | 2 | Mở màn Name of category của Chủ đề banner. | ![Home](images/FIG-044.png) |

Quay về: bước 18 của luồng chính

**Kéo xuống làm mới**

Rẽ từ: luồng chính – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Vuốt xuống ở đầu Home. | 2 | Hiển thị biểu tượng làm mới. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Tải lại danh sách của danh mục đang chọn và cập nhật bộ nhớ đệm. | — |

Quay về: bước 6 của luồng chính

**Về đầu trang**

Rẽ từ: luồng chính – bước 14

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn biểu tượng mũi tên hồng góc dưới phải. | 2 | Lưới cuộn về đầu trang, mũi tên ẩn. | ![Home - Khi scoll xuống dưới](images/FIG-043.png) |

Quay về: bước 6 của luồng chính

**Tìm kiếm Chủ đề**

Rẽ từ: luồng chính – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn biểu tượng kính lúp góc trên phải. | 2 | Mở màn Search với ô nhập và gợi ý từ khóa. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Gợi ý Cute Blue, Fresh, BTS và ba nhóm nội dung. | ![Search - gợi ý từ khóa](images/FIG-021.png) |
| 5 | Gõ từ khóa vào ô tìm kiếm, ví dụ Pink, hoặc nhấn một gợi ý. | 6 | Kết quả hiển thị theo ba nhóm Themes, Icon, Widget. | ![Search - kết quả tìm kiếm](images/FIG-023.png) |
| 7 | Nhấn ảnh xem trước Chủ đề. | 8 | Mở màn Name of category của Chủ đề đó. | (cùng màn hình trên) |

**Xóa từ khóa tìm kiếm**

Rẽ từ: Tìm kiếm Chủ đề – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn X cuối ô nhập. | 2 | Ô nhập trống, hiển thị lại gợi ý từ khóa. | ![Search - kết quả tìm kiếm](images/FIG-023.png) |

**Chọn bộ biểu tượng từ kết quả**

Rẽ từ: Tìm kiếm Chủ đề – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn ảnh xem trước bộ biểu tượng trong nhóm Icon. | 2 | Mở màn Selected Icons của bộ biểu tượng đó (UC-008). | ![Search - kết quả tìm kiếm](images/FIG-023.png) |

**Chọn tiện ích từ kết quả**

Rẽ từ: Tìm kiếm Chủ đề – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn ảnh xem trước tiện ích trong nhóm Widget. | 2 | Mở bảng Choose Size Widget của tiện ích đó. | ![Search - kết quả tìm kiếm](images/FIG-023.png) |

**Xem thêm kết quả của một nhóm**

Rẽ từ: Tìm kiếm Chủ đề – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn mũi tên xem thêm cạnh tên nhóm, ví dụ nhóm Themes. | 2 | Mở danh sách đầy đủ kết quả của nhóm đó theo từ khóa đang tìm, cuộn dọc và tải thêm khi cuộn tới cuối. | ![Search - kết quả tìm kiếm](images/FIG-023.png) |

**Back tại màn Search**

Rẽ từ: Tìm kiếm Chủ đề – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn mũi tên Back góc trên trái. | 2 | Về Home, giữ tab và vị trí cuộn, xóa từ khóa. | ![Search - gợi ý từ khóa](images/FIG-021.png) |

Quay về: bước 6 của luồng chính

**Back tại màn Name of category**

Rẽ từ: luồng chính – bước 19

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn mũi tên Back góc trên trái. | 2 | Về Home, giữ tab đang chọn và vị trí cuộn. | ![Themes - danh sách Chủ đề theo danh mục](images/FIG-018.png) |

Quay về: bước 6 của luồng chính

**Back tại Home**

Rẽ từ: luồng chính – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back của hệ thống. | 2 | Hiển thị hộp thoại Quit App với Cancel và Quit. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Hiển thị hộp thoại Do you really want to quit app?. | — |

**Cancel ở hộp thoại Quit App**

Rẽ từ: Back tại Home – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Cancel. | 2 | Đóng hộp thoại, ở lại Home. | ![Home](images/FIG-044.png) |

Quay về: bước 6 của luồng chính

**Quit ở hộp thoại Quit App**

Rẽ từ: Back tại Home – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Quit. | 2 | Ứng dụng đóng. | ![Home](images/FIG-044.png) |

**Đổi tab liên tiếp**

Rẽ từ: luồng chính – bước 7

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nhanh nhiều tab. | 2 | Chỉ hiển thị Chủ đề của tab cuối cùng, yêu cầu cũ bị hủy. | ![Home](images/FIG-044.png) |

Quay về: bước 10 của luồng chính

**Nhấn Get Theme liên tiếp**

Rẽ từ: luồng chính – bước 21

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nhanh nhiều lần. | 2 | Get Theme bị khóa sau lần đầu, chỉ mở một màn chi tiết. | ![Themes - danh sách Chủ đề theo danh mục](images/FIG-018.png) |

Quay về: bước 24 của luồng chính

**App vào nền rồi mở lại**

Rẽ từ: luồng chính – bước 10

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Quay lại ứng dụng từ danh sách gần đây. | 2 | Giữ tab đang chọn và vị trí cuộn, không tải lại dữ liệu đã có. | ![Home](images/FIG-044.png) |

Quay về: bước 10 của luồng chính

**Luồng ngoại lệ**

**Ngoại tuyến có bộ nhớ đệm**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Hiển thị danh sách bộ nhớ đệm kèm thông báo đang ngoại tuyến. | ![Home](images/FIG-044.png) |

Quay về: bước 6 của luồng chính

**Ngoại tuyến không có bộ nhớ đệm**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Hiển thị màn Whoops! kèm Go setting, Retry và lối vào Của tôi. | ![no internet](images/FIG-070.png) |
| 3 | Nhấn nút Go setting. | 4 | Mở cài đặt mạng của thiết bị. | (cùng màn hình trên) |

**Quay lại sau khi bật mạng**

Rẽ từ: Ngoại tuyến không có bộ nhớ đệm – bước 3

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Back từ cài đặt mạng. | 2 | Ứng dụng tự tải lại danh sách. | ![no internet](images/FIG-070.png) |

Quay về: bước 4 của luồng chính

**Nhấn Retry tại màn Whoops!**

Rẽ từ: Ngoại tuyến không có bộ nhớ đệm – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Retry. | 2 | Hiển thị Loading và tải lại danh sách. | ![no internet](images/FIG-070.png) |

Quay về: bước 4 của luồng chính

**Tải danh sách quá lâu**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ẩn khung chờ, hiển thị thông báo lỗi kèm Retry. | ![Home](images/FIG-044.png) |
| 3 | Nhấn nút Retry. | 4 | Hiển thị khung chờ và tải lại. | (cùng màn hình trên) |

Quay về: bước 4 của luồng chính

**API trả lỗi khi tải danh sách**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Hiển thị thông báo lỗi ngắn kèm Retry. | ![Home](images/FIG-044.png) |
| 3 | Nhấn nút Retry. | 4 | Gọi lại yêu cầu vừa thất bại. | (cùng màn hình trên) |

Quay về: bước 4 của luồng chính

**Danh mục chưa có nội dung**

Rẽ từ: luồng chính – bước 10

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Hiển thị thông báo chưa có nội dung kèm nút xem tất cả. | ![Home](images/FIG-044.png) |
| 3 | Nhấn nút xem tất cả. | 4 | Chọn danh mục tất cả và tải danh sách. | (cùng màn hình trên) |

Quay về: bước 10 của luồng chính

**Lỗi khi tải thêm**

Rẽ từ: luồng chính – bước 14

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Cuối lưới hiển thị dòng lỗi kèm Retry, giữ các Chủ đề đã tải. | ![Home - Khi scoll xuống dưới](images/FIG-043.png) |
| 3 | Nhấn nút Retry. | 4 | Tải lại trang vừa thất bại. | (cùng màn hình trên) |

Quay về: bước 14 của luồng chính

**Không có kết quả tìm kiếm**

Rẽ từ: Tìm kiếm Chủ đề – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Gõ từ khóa, ví dụ Pinkkclaskc. | 2 | Mỗi nhóm Themes, Icon, Widget hiển thị No result. | ![Search - không có kết quả](images/FIG-022.png) |

**Mất kết nối khi tìm kiếm**

Rẽ từ: Tìm kiếm Chủ đề – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Hiển thị thông báo cần kết nối mạng kèm Retry, giữ từ khóa. | ![Search - gợi ý từ khóa](images/FIG-021.png) |
| 3 | Nhấn nút Retry. | 4 | Gửi lại từ khóa và hiển thị kết quả. | (cùng màn hình trên) |

**Lỗi tải ảnh xem trước**

Rẽ từ: luồng chính – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Thẻ đó hiển thị ảnh giữ chỗ, các thẻ khác hiển thị bình thường. | ![Home](images/FIG-044.png) |

Quay về: bước 6 của luồng chính

**Quy tắc nghiệp vụ**

- Khi vào Home thì tab Category đầu tiên mặc định ở trạng thái đã chọn.
- Chỉ hiển thị Chủ đề có ít nhất 1 Hình nền, 1 bộ Biểu tượng và 1 Tiện ích cùng phong cách.
- Chỉ hiển thị nội dung đã được xác nhận quyền sử dụng.
- Danh mục và Chủ đề lấy từ máy chủ, thay đổi không cần cập nhật ứng dụng.
- Danh sách chỉ dùng ảnh xem trước; không có thao tác tải thủ công toàn bộ Chủ đề.
- Danh sách tải lần đầu được lưu bộ nhớ đệm; khi ngoại tuyến thì hiển thị bản đệm gần nhất.
- Khi kéo xuống làm mới thì gọi lại máy chủ và thay bản đệm của danh mục đang chọn.
- Khi đổi tab Category thì lưới chỉ hiển thị Chủ đề thuộc danh mục vừa chọn.
- Mũi tên lên đầu trang mặc định ở trạng thái ẩn; khi cuộn xuống quá màn đầu thì mũi tên hiện.
- Lớp hướng dẫn vuốt chỉ hiện ở lần đầu mở màn Name of category.
- Get Theme mở chi tiết của Chủ đề đang nằm giữa màn Name of category.
- Kết quả tìm kiếm chia ba nhóm Themes, Icon, Widget; nhóm không khớp hiển thị No result.
- Trong kết quả tìm kiếm: nhấn Chủ đề nhóm Themes mở màn Name of category; nhấn bộ biểu tượng nhóm Icon mở màn Selected Icons của bộ đó (UC-008); nhấn tiện ích nhóm Widget mở bảng Choose Size Widget của tiện ích đó.
- Mũi tên xem thêm của mỗi nhóm mở danh sách đầy đủ kết quả của riêng nhóm đó theo từ khóa đang tìm.

**Yêu cầu phi chức năng**

- Khởi động nguội đến khi Home tương tác được không quá 3 giây, không tính thời gian tải nội dung từ mạng.
- Danh sách hiển thị khung chờ trong lúc tải; yêu cầu quá 15 giây thì báo lỗi kèm Retry.
- Lưới chỉ tải ảnh thu nhỏ; ảnh đầy đủ chỉ tải khi xem trước hoặc áp dụng.
- Mọi kết nối tới máy chủ dùng HTTPS.
- Quay lại Home từ màn khác thì giữ tab đang chọn và vị trí cuộn.
- Đổi tab nhanh thì hủy yêu cầu cũ, chỉ hiển thị dữ liệu của tab cuối.
- Bố cục chịu được chuỗi dài hơn tiếng Anh mà không cắt chữ ở tab Category và tên Chủ đề.
- Nút và thẻ Chủ đề có nhãn cho trình đọc màn hình, vùng chạm tối thiểu 48 x 48 dp.
- Ghi nhận sự kiện mở chi tiết Chủ đề.

**Kiểm tra dữ liệu (Validation)**

- Từ khóa tìm kiếm được bỏ khoảng trắng hai đầu; từ khóa rỗng thì không gửi yêu cầu.
- Mã danh mục gửi lên phải thuộc danh sách danh mục máy chủ trả về.
- Chủ đề chỉ được hiển thị khi có mã, tên và ảnh xem trước hợp lệ.

**API/Dữ liệu**

| Tên | Đầu vào | Đầu ra | Tích hợp |
|---|---|---|---|
| Lấy danh mục và banner | Mã ngôn ngữ giao diện. | Danh sách danh mục (mã, tên) và Chủ đề nổi bật cho banner (mã, tên, ảnh). | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Lấy danh sách Chủ đề theo danh mục | Mã danh mục, số trang, mã ngôn ngữ. | Danh sách Chủ đề (mã, tên, ảnh xem trước thu nhỏ) và cờ còn trang tiếp. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Tìm kiếm nội dung | Từ khóa đã chuẩn hóa, mã ngôn ngữ. | Kết quả chia nhóm Themes, Icon, Widget (mã, tên, ảnh xem trước) và danh sách gợi ý từ khóa. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Bộ nhớ đệm danh sách Chủ đề | Danh mục, banner, danh sách Chủ đề tải gần nhất. | Dữ liệu hiển thị khi ngoại tuyến. | Lưu trên máy |

**Sơ đồ luồng người dùng**

FIG-004 — Luồng Chủ đề: duyệt danh sách, xem chi tiết và áp dụng Chủ đề

![Luồng Chủ đề: duyệt danh sách, xem chi tiết và áp dụng Chủ đề](images/FIG-004.png)

```mermaid
flowchart TD
  N_START(("Bắt đầu"))
  S1(["Vào Home"])
  S2["Tải danh sách Chủ đề"]
  S3["Hiển thị Home đầy đủ"]
  S4(["Chọn danh mục"])
  S5["Hiển thị Chủ đề theo danh mục"]
  S6(["Cuộn xuống"])
  S7["Tải thêm Chủ đề"]
  S8(["Chọn Chủ đề"])
  S9["Hiển thị hướng dẫn vuốt"]
  S10(["Vuốt xem Chủ đề"])
  S11(["Nhấn Get Theme"])
  S12["Mở chi tiết Chủ đề"]
  N_END(("Kết thúc"))
  F1S1(["Nhấn Get Theme banner"])
  F2S1(["Kéo xuống làm mới"])
  F2S2["Tải lại danh sách"]
  F3S1(["Nhấn mũi tên lên"])
  F4S1(["Nhấn tìm kiếm"])
  F4S2["Hiển thị màn Search"]
  F4S3(["Nhập từ khóa"])
  F4S4(["Chọn Chủ đề từ kết quả"])
  F5S1(["Xóa từ khóa"])
  F6S1(["Chọn bộ biểu tượng từ kết quả"])
  F7S1(["Chọn tiện ích từ kết quả"])
  F8S1(["Nhấn xem thêm"])
  F9S1(["Nhấn Back"])
  F10S1(["Nhấn Back"])
  F11S1(["Nhấn Back"])
  F11S2["Hiện hộp thoại Quit App"]
  F12S1(["Nhấn Cancel"])
  F13S1(["Nhấn Quit"])
  F14S1(["Đổi tab liên tiếp"])
  F15S1(["Nhấn Get Theme liên tiếp"])
  F16S1(["Mở lại ứng dụng"])
  F17S1["Mất kết nối khi tải"]
  F18S1["Mất kết nối khi tải"]
  F18S2(["Nhấn Go setting"])
  F19S1(["Quay lại ứng dụng"])
  F20S1(["Nhấn Retry"])
  F21S1["Hết thời gian chờ"]
  F21S2(["Nhấn Retry"])
  F22S1["API trả lỗi"]
  F22S2(["Nhấn Retry"])
  F23S1["Danh mục rỗng"]
  F23S2(["Nhấn xem tất cả"])
  F24S1["Lỗi khi tải thêm"]
  F24S2(["Nhấn Retry"])
  F25S1(["Nhập từ khóa không khớp"])
  F26S1["Mất kết nối khi tìm"]
  F26S2(["Nhấn Retry"])
  F27S1["Ảnh xem trước lỗi"]
  N_HOME(["Trang chủ"])
  N_START --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> S6
  S6 --> S7
  S7 --> S8
  S8 --> S9
  S9 --> S10
  S10 --> S11
  S11 --> S12
  S1 -->|"Về trang chủ"| N_HOME
  S12 --> N_END
  S3 -->|"Thay thế: Nhấn Get Theme ở banner"| F1S1
  F1S1 -.->|"Quay lại"| S9
  S3 -->|"Thay thế: Kéo xuống làm mới"| F2S1
  F2S1 --> F2S2
  F2S2 -.->|"Quay lại"| S3
  S7 -->|"Thay thế: Về đầu trang"| F3S1
  F3S1 -.->|"Quay lại"| S3
  S3 -->|"Thay thế: Tìm kiếm Chủ đề"| F4S1
  F4S1 --> F4S2
  F4S2 --> F4S3
  F4S3 --> F4S4
  F4S4 --> N_END
  F4S3 -->|"Thay thế: Xóa từ khóa tìm kiếm"| F5S1
  F5S1 --> N_END
  F4S3 -->|"Thay thế: Chọn bộ biểu tượng từ kết quả"| F6S1
  F6S1 --> N_END
  F4S3 -->|"Thay thế: Chọn tiện ích từ kết quả"| F7S1
  F7S1 --> N_END
  F4S3 -->|"Thay thế: Xem thêm kết quả của một nhóm"| F8S1
  F8S1 --> N_END
  F4S2 -->|"Thay thế: Back tại màn Search"| F9S1
  F9S1 -.->|"Quay lại"| S3
  S10 -->|"Thay thế: Back tại màn Name of category"| F10S1
  F10S1 -.->|"Quay lại"| S3
  S3 -->|"Thay thế: Back tại Home"| F11S1
  F11S1 --> F11S2
  F11S2 -->|"Thay thế: Cancel ở hộp thoại Quit App"| F12S1
  F12S1 -.->|"Quay lại"| S3
  F11S2 -->|"Thay thế: Quit ở hộp thoại Quit App"| F13S1
  F13S1 --> N_END
  S4 -->|"Thay thế: Đổi tab liên tiếp"| F14S1
  F14S1 -.->|"Quay lại"| S5
  S11 -->|"Thay thế: Nhấn Get Theme liên tiếp"| F15S1
  F15S1 -.->|"Quay lại"| S12
  S5 -->|"Thay thế: App vào nền rồi mở lại"| F16S1
  F16S1 -.->|"Quay lại"| S5
  S2 -->|"Ngoại lệ: Ngoại tuyến có bộ nhớ đệm"| F17S1
  F17S1 -.->|"Quay lại"| S3
  S2 -->|"Ngoại lệ: Ngoại tuyến không có bộ nhớ đệm"| F18S1
  F18S1 --> F18S2
  F18S2 -->|"Ngoại lệ: Quay lại sau khi bật mạng"| F19S1
  F19S1 -.->|"Quay lại"| S2
  F18S1 -->|"Ngoại lệ: Nhấn Retry tại màn Whoops!"| F20S1
  F20S1 -.->|"Quay lại"| S2
  S2 -->|"Ngoại lệ: Tải danh sách quá lâu"| F21S1
  F21S1 --> F21S2
  F21S2 -.->|"Quay lại"| S2
  S2 -->|"Ngoại lệ: API trả lỗi khi tải danh sách"| F22S1
  F22S1 --> F22S2
  F22S2 -.->|"Quay lại"| S2
  S5 -->|"Ngoại lệ: Danh mục chưa có nội dung"| F23S1
  F23S1 --> F23S2
  F23S2 -.->|"Quay lại"| S5
  S7 -->|"Ngoại lệ: Lỗi khi tải thêm"| F24S1
  F24S1 --> F24S2
  F24S2 -.->|"Quay lại"| S7
  F4S3 -->|"Ngoại lệ: Không có kết quả tìm kiếm"| F25S1
  F25S1 --> N_END
  F4S3 -->|"Ngoại lệ: Mất kết nối khi tìm kiếm"| F26S1
  F26S1 --> F26S2
  F26S2 --> N_END
  S3 -->|"Ngoại lệ: Lỗi tải ảnh xem trước"| F27S1
  F27S1 -.->|"Quay lại"| S3
  N_HOME --> N_END
```

**Screen Description**

| Màn | Mô tả màn hình | Giao diện |
|---|---|---|
| Home | - Màn Home để khám phá Chủ đề và vào các thư viện.<br>- Thanh trên:<br>+ Button tài khoản: mở Mine<br>+ Tiêu đề: Themes Pack<br>+ Button tìm kiếm: mở Search<br>- Banner Chủ đề nổi bật (Carousel, chỉ báo chấm):<br>+ Button: Get Theme<br>- Lối vào thư viện (Button):<br>> Icons Set<br>> DIY Icons<br>> Widgets<br>> Wallpaper<br>- Tab Category: tab đầu mặc định đã chọn (nền hồng)<br>- Lưới Chủ đề 3 cột: ảnh xem trước, nhấn mở màn Name of category<br><br>Get Theme:<br>- User nhấn Get Theme trên banner → hệ thống mở màn Name of category của Chủ đề banner.<br><br>Category:<br>- User nhấn tab → hệ thống tải và hiển thị Chủ đề của danh mục.<br>- Tab được chọn → active (nền hồng); tab khác → deactive (nền xám).<br><br>Loading:<br>- Trong thời gian tải → hiển thị thẻ khung chờ.<br>- Kéo xuống ở đầu trang → làm mới danh sách.<br><br>Error:<br>- API lỗi, quá 15 giây → hiển thị thông báo lỗi kèm Retry; Retry → gọi lại.<br>- Ngoại tuyến có bộ nhớ đệm → hiển thị bản đệm; không có → chuyển màn Whoops!.<br>- Danh mục rỗng → thông báo chưa có nội dung kèm nút xem tất cả.<br><br>Back:<br>- User nhấn Back → hiển thị hộp thoại Quit App (Cancel, Quit). | ![Home - màn hình chính với Get Theme, Icons Set, DIY Icons, Widgets, Wallpaper](images/FIG-044.png) |
| Home - Khi scoll xuống dưới | - Trạng thái Home khi người dùng cuộn xuống lưới Chủ đề.<br>- Nội dung chính: thanh trên và tab Category dính đầu màn, lưới Chủ đề, thẻ khung chờ cuối lưới, mũi tên lên đầu trang.<br><br>Mũi tên lên đầu trang:<br>- User nhấn mũi tên → hệ thống cuộn lưới về đầu trang, ẩn mũi tên.<br><br>Loading:<br>- Cuộn tới cuối lưới → hiển thị thẻ khung chờ, tải trang kế tiếp.<br>- Thành công → thay khung chờ bằng ảnh xem trước.<br><br>Error:<br>- Tải thêm thất bại → dòng lỗi cuối lưới kèm Retry, giữ các Chủ đề đã tải; Retry → tải lại trang đó.<br><br>Back:<br>- User nhấn Back → hiển thị hộp thoại Quit App. | ![Home - Khi scoll xuống dưới](images/FIG-043.png) |
| Themes - hướng dẫn vuốt | - Màn Name of category ở lần mở đầu tiên, có lớp phủ hướng dẫn vuốt.<br>- Nội dung chính:<br>+ Tiêu đề: Name of category<br>+ Lớp phủ tối: Swipe left or right to see more themes, mũi tên trái phải, biểu tượng bàn tay<br>+ Button: Get Theme (bị lớp phủ che)<br><br>Vuốt:<br>- User vuốt trái phải → lớp phủ đóng, hiển thị Chủ đề kế tiếp.<br><br>Back:<br>- User nhấn Back → về Home, giữ tab và vị trí cuộn. | ![Themes - danh sách Chủ đề theo danh mục với Get Theme (khung 1)](images/FIG-017.png) |
| Themes - danh sách Chủ đề theo danh mục | - Màn Name of category hiển thị các Chủ đề của danh mục dạng thẻ vuốt.<br>- Nội dung chính:<br>+ Tiêu đề: Name of category<br>+ Carousel thẻ Chủ đề: thẻ giữa lớn, thẻ hai bên lộ một phần<br>+ Button: Get Theme<br><br>Get Theme:<br>- User nhấn Get Theme → hệ thống mở chi tiết Chủ đề đang ở giữa.<br>- Ảnh thẻ giữa chưa tải xong → Get Theme deactive; tải xong → Get Theme active.<br>- Sau khi nhấn → khóa nút, chặn nhấn lặp.<br><br>Loading:<br>- Trong thời gian tải ảnh → thẻ hiển thị khung chờ.<br><br>Error:<br>- Tải ảnh thất bại → thẻ hiển thị ảnh giữ chỗ kèm Retry; Retry → tải lại ảnh.<br><br>Back:<br>- User nhấn Back → về Home, giữ tab và vị trí cuộn. | ![Themes - danh sách Chủ đề theo danh mục với Get Theme (khung 2)](images/FIG-018.png) |
| Search - gợi ý từ khóa | - Màn Search để tìm Chủ đề, bộ biểu tượng và tiện ích.<br>- Nội dung chính:<br>+ Input tìm kiếm: con trỏ sẵn sàng nhập<br>+ Gợi ý từ khóa (Chip):<br>> Cute Blue<br>> Fresh<br>> BTS<br>+ Nhóm Themes: List ngang ảnh xem trước, mũi tên xem thêm<br>+ Nhóm Icon: List ngang bộ biểu tượng, mũi tên xem thêm<br>+ Nhóm Widget: List ngang tiện ích, mũi tên xem thêm<br><br>Gợi ý từ khóa:<br>- User nhấn chip → hệ thống điền từ khóa và hiển thị kết quả.<br><br>Themes:<br>- User nhấn một Chủ đề → hệ thống mở màn Name of category của Chủ đề đó.<br><br>Icon:<br>- User nhấn một bộ biểu tượng → hệ thống mở màn Selected Icons của bộ đó (UC-008).<br><br>Widget:<br>- User nhấn một tiện ích → hệ thống mở bảng Choose Size Widget của tiện ích đó.<br><br>Mũi tên xem thêm:<br>- User nhấn mũi tên xem thêm của một nhóm → hệ thống mở danh sách đầy đủ nội dung của riêng nhóm đó.<br><br>Loading:<br>- Trong thời gian tìm kiếm → hiển thị khung chờ ở từng nhóm.<br><br>Error:<br>- Mất mạng, API lỗi → thông báo lỗi kèm Retry, giữ từ khóa; Retry → gửi lại.<br><br>Back:<br>- User nhấn Back → về Home. | ![Search - gợi ý từ khóa tìm kiếm](images/FIG-021.png) |
| Search - kết quả tìm kiếm | - Trạng thái Search khi có kết quả khớp từ khóa.<br>- Nội dung chính:<br>+ Input tìm kiếm: từ khóa đã nhập (ví dụ Pink), Button X xóa từ khóa<br>+ Nhóm Themes, Icon, Widget: kết quả khớp, mũi tên xem thêm<br><br>Chọn kết quả Themes:<br>- User nhấn một Chủ đề trong Themes → hệ thống mở màn Name of category của Chủ đề đó.<br><br>Chọn kết quả Icon:<br>- User nhấn một bộ biểu tượng trong Icon → hệ thống mở màn Selected Icons của bộ đó (UC-008).<br><br>Chọn kết quả Widget:<br>- User nhấn một tiện ích trong Widget → hệ thống mở bảng Choose Size Widget của tiện ích đó.<br><br>Mũi tên xem thêm:<br>- User nhấn mũi tên xem thêm của một nhóm → hệ thống mở danh sách đầy đủ kết quả của nhóm đó theo từ khóa đang tìm.<br>- Cuộn tới cuối danh sách → tải thêm trang kết quả kế tiếp.<br><br>Xóa từ khóa:<br>- User nhấn X → ô nhập trống, hiển thị lại gợi ý từ khóa.<br><br>Loading:<br>- Trong thời gian tải danh sách đầy đủ → hiển thị khung chờ.<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm Retry; Retry → gọi lại.<br><br>Back:<br>- User nhấn Back → về Home. | ![Search - kết quả theo Themes, Icon, Widget khi nhập từ khóa](images/FIG-023.png) |
| Search - không có kết quả | - Trạng thái Search khi từ khóa không khớp nội dung nào.<br>- Nội dung chính:<br>+ Input tìm kiếm: từ khóa đã nhập (ví dụ Pinkkclaskc), Button X<br>+ Nhóm Themes, Icon, Widget: hình minh họa hộp rỗng và dòng No result.<br><br>Xóa từ khóa:<br>- User nhấn X → ô nhập trống, hiển thị lại gợi ý từ khóa.<br><br>Back:<br>- User nhấn Back → về Home. | ![Search - không có kết quả (No result.)](images/FIG-022.png) |
| no internet | - Màn Whoops! hiển thị khi ngoại tuyến và chưa có danh sách trong bộ nhớ đệm.<br>- Nội dung chính:<br>+ Hình minh họa mất kết nối<br>+ Tiêu đề: Whoops!<br>+ Mô tả: No internet connection was found. Check you connection of try again<br>+ Button: Go setting<br>+ Button: Retry<br>+ Lối vào Của tôi<br><br>Go setting:<br>- User nhấn Go setting → hệ thống mở cài đặt mạng của thiết bị; quay lại khi có mạng → tự tải lại danh sách.<br><br>Retry:<br>- User nhấn Retry → hiển thị Loading, tải lại danh sách.<br>- Thành công → hiển thị Home. Thất bại → giữ màn Whoops!.<br><br>Back:<br>- User nhấn Back → hiển thị hộp thoại Quit App. | ![no internet - Whoops! không có kết nối mạng](images/FIG-070.png) |

### 4.4 UC-004 — Áp dụng tất cả một Chủ đề

**Mục tiêu**

Áp dụng Hình nền, Biểu tượng và Tiện ích của một Chủ đề trong một luồng với một lần bắt đầu.

**Mô tả**

Cho phép người dùng dùng nguyên một Chủ đề: chọn thành phần trong bảng tóm tắt rồi để ứng dụng chạy tuần tự Hình nền → Biểu tượng → Tiện ích. Áp dụng tất cả là một lần bắt đầu nhưng có thể cần xác nhận nhiều lần trong hộp thoại hệ thống [⚠ Vấn đề #14](#issue-iss-014).
- Bảng tóm tắt hiển thị: danh sách ba thành phần kèm ô chọn, thành phần không khả dụng bị làm mờ kèm lý do; đích hình nền (Home screen, Lock screen, Both); số lối tắt dự kiến (số ứng dụng đã cài khớp với bộ Biểu tượng); số tiện ích dự kiến; lưu ý lối tắt và tiện ích có thể cần xác nhận từng mục [⚠ Vấn đề #12](#issue-iss-012).
- Trong khi chạy: tiến độ bước hiện tại (ví dụ "lối tắt 2/6"), nút Bỏ qua, nút Dừng.
- Màn hình kết quả: từng thành phần với một nhãn Thành công, Thành công một phần (kèm số mục thành công trên tổng số), Thất bại (kèm lý do ngắn), Đã bỏ qua, Không khả dụng; nút Thử lại cho phần chưa xong (UC-006).
- Lối vào: nút Apply all ở đáy màn Install [⚠ Vấn đề #20](#issue-iss-020).

**Tác nhân**

- Người dùng
- Hệ thống

**Điều kiện kích hoạt**

Người dùng nhấn Apply all ở màn Install của một Chủ đề.

**Điều kiện trước**

- Người dùng đang ở màn Install của một Chủ đề, mở từ danh sách Chủ đề (UC-003).
- Thông tin Chủ đề đã tải xong và có ít nhất một thành phần khả dụng.

**Điều kiện sau**

- Thành công: các mục được hệ thống xác nhận được ghi vào Của tôi; phần có ít nhất một mục thành công chuyển sang Applied.
- Thành công một phần: chỉ các mục thành công được ghi vào Của tôi; phần chưa xong có nút Thử lại.
- Thất bại hoặc bỏ qua toàn bộ: màn hình chính và trạng thái các phần giữ nguyên, Của tôi không ghi gì.

**Luồng chính**

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Apply all ở đáy màn Install. | 2 | Nút Apply all hiển thị Loading và bị khóa. | ![Themes](images/FIG-014.png) |
| 3 | — | 4 | Kiểm tra khả dụng từng thành phần và dung lượng trống cho tài nguyên cần dùng. | — |
| 5 | — | 6 | Mọi thành phần khả dụng được chọn sẵn; đích hình nền chọn sẵn Both khi thiết bị hỗ trợ. | — |
| 7 | Tích hoặc bỏ tích ô thành phần, chọn Home screen, Lock screen hoặc Both. | 8 | Số lối tắt và số tiện ích dự kiến cập nhật theo lựa chọn. | — |
| 9 | Nhấn nút Bắt đầu. | 10 | Bảng tóm tắt đóng, hiển thị tiến độ bước Hình nền kèm nút Bỏ qua và Dừng. | — |
| 11 | — | 12 | Hiển thị Loading của bước Hình nền. | — |
| 13 | — | 14 | Hiển thị tiến độ dạng "lối tắt 2/6". | — |
| 15 | Nhấn nút thêm trong hộp thoại ghim lối tắt của hệ thống. | 16 | Tiến độ lối tắt tăng sau mỗi lần xác nhận. | — |
| 17 | — | 18 | Hiển thị tiến độ của bước Tiện ích. | — |
| 19 | Nhấn nút thêm trong hộp thoại ghim tiện ích của hệ thống. | 20 | Tiến độ tiện ích tăng sau mỗi lần xác nhận. | — |
| 21 | — | 22 | Mỗi thành phần có một nhãn kết quả; phần chưa xong có nút Thử lại. | — |
| 23 | Nhấn nút đóng ở màn hình kết quả. | 24 | Phần có ít nhất một mục thành công hiển thị Applied. | ![Themes](images/FIG-014.png) |

**Luồng thay thế**

**Nhấn Apply all liên tiếp**

Rẽ từ: luồng chính – bước 1

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn liên tiếp nút Apply all. | 2 | Nút đã khóa, các lần nhấn sau không có tác dụng. | ![Themes](images/FIG-014.png) |
| 3 | — | 4 | Chỉ mở một bảng tóm tắt. | — |

Quay về: bước 6 của luồng chính

**Đóng bảng tóm tắt**

Rẽ từ: luồng chính – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút đóng của bảng tóm tắt. | 2 | Màn Install giữ nguyên trạng thái các nút. | ![Themes](images/FIG-014.png) |

Quay về: bước 1 của luồng chính

**Bỏ chọn thành phần**

Rẽ từ: luồng chính – bước 7

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Bỏ tích ô thành phần. | 2 | Thành phần bỏ chọn hiển thị là sẽ bị bỏ qua. | — |
| 3 | — | 4 | Loại thành phần khỏi luồng và cập nhật số mục dự kiến. | — |

Quay về: bước 9 của luồng chính

**Bỏ qua bước Hình nền**

Rẽ từ: luồng chính – bước 12

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Bỏ qua. | 2 | Gắn nhãn Đã bỏ qua cho Hình nền, giữ hình nền hiện tại và chuyển sang bước Biểu tượng. | — |

Quay về: bước 14 của luồng chính

**Bỏ qua bước Biểu tượng**

Rẽ từ: luồng chính – bước 14

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Bỏ qua. | 2 | Giữ các lối tắt đã xác nhận, tính các lối tắt còn lại là bỏ qua và chuyển sang bước Tiện ích. | — |

Quay về: bước 18 của luồng chính

**Bỏ qua bước Tiện ích**

Rẽ từ: luồng chính – bước 18

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Bỏ qua. | 2 | Giữ các tiện ích đã xác nhận và chuyển sang màn hình kết quả. | — |

Quay về: bước 22 của luồng chính

**Nhấn Dừng giữa luồng**

Rẽ từ: luồng chính – bước 14

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Dừng. | 2 | Hiển thị hộp thoại xác nhận dừng áp dụng. | — |

**Xác nhận dừng**

Rẽ từ: Nhấn Dừng giữa luồng – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Dừng của hộp thoại. | 2 | Tính các thành phần chưa xử lý là Đã bỏ qua và chuyển sang màn hình kết quả. | — |

Quay về: bước 22 của luồng chính

**Tiếp tục sau Dừng**

Rẽ từ: Nhấn Dừng giữa luồng – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Tiếp tục của hộp thoại. | 2 | Đóng hộp thoại và chạy tiếp bước hiện tại. | — |

Quay về: bước 14 của luồng chính

**Nhấn Back khi đang chạy**

Rẽ từ: luồng chính – bước 14

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Back của thiết bị. | 2 | Hiển thị hộp thoại xác nhận dừng áp dụng. | — |

**Xác nhận dừng sau Back**

Rẽ từ: Nhấn Back khi đang chạy – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Dừng của hộp thoại. | 2 | Tính các thành phần chưa xử lý là Đã bỏ qua và chuyển sang màn hình kết quả. | — |

Quay về: bước 22 của luồng chính

**Ở lại sau Back**

Rẽ từ: Nhấn Back khi đang chạy – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Tiếp tục của hộp thoại. | 2 | Đóng hộp thoại và chạy tiếp bước hiện tại. | — |

Quay về: bước 14 của luồng chính

**Hủy xác nhận một lối tắt**

Rẽ từ: luồng chính – bước 15

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Hủy của hộp thoại hệ thống. | 2 | Tính lối tắt đó là chưa hoàn tất và chuyển sang lối tắt kế tiếp. | — |

Quay về: bước 14 của luồng chính

**Hủy xác nhận một tiện ích**

Rẽ từ: luồng chính – bước 19

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Hủy của hộp thoại hệ thống. | 2 | Tính tiện ích đó là chưa hoàn tất, xóa cấu hình đã chuẩn bị và chuyển sang tiện ích kế tiếp. | — |

Quay về: bước 18 của luồng chính

**Xin quyền vị trí cho thời tiết**

Rẽ từ: luồng chính – bước 18

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Đến lượt tiện ích thời tiết khi chưa có quyền vị trí và chưa có thành phố. | — |
| 3 | — | 4 | Hiển thị màn giải thích lý do cần quyền vị trí gần đúng. | — |
| 5 | Nhấn nút Tiếp tục. | 6 | Hộp thoại quyền vị trí của hệ thống hiển thị. | — |

**Cho phép quyền vị trí**

Rẽ từ: Xin quyền vị trí cho thời tiết – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Cho phép. | 2 | Dùng vị trí gần đúng và tiếp tục thêm tiện ích thời tiết. | — |

Quay về: bước 18 của luồng chính

**Nhập thành phố thủ công**

Rẽ từ: Từ chối quyền vị trí – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhập tên thành phố vào ô nhập. | 2 | Lưu thành phố cho tiện ích thời tiết và tiếp tục bước Tiện ích. | — |

Quay về: bước 18 của luồng chính

**Bỏ qua tiện ích thời tiết**

Rẽ từ: Từ chối quyền vị trí – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Bỏ qua. | 2 | Tính tiện ích thời tiết là chưa hoàn tất và tiếp tục với các tiện ích khác. | — |

Quay về: bước 18 của luồng chính

**Thử lại từ màn kết quả**

Rẽ từ: luồng chính – bước 22

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Thử lại của thành phần. | 2 | Chạy áp dụng riêng thành phần đó theo UC-006. | — |

**Luồng ngoại lệ**

**Không có thành phần khả dụng**

Rẽ từ: luồng chính – bước 1

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Mở màn Install khi cả ba thành phần đều không khả dụng. | — |
| 3 | — | 4 | Nút Apply all chuyển màu xám kèm dòng lý do. | ![Themes](images/FIG-014.png) |

**Không đủ dung lượng trống**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Phát hiện dung lượng trống không đủ cho tài nguyên của thành phần được chọn. | — |
| 3 | — | 4 | Thông báo lỗi không đủ dung lượng. | ![Themes](images/FIG-014.png) |

Quay về: bước 1 của luồng chính

**Thành phần không khả dụng**

Rẽ từ: luồng chính – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Phát hiện một thành phần không khả dụng khi lập bảng tóm tắt. | — |
| 3 | — | 4 | Ô chọn của thành phần bị khóa, hiển thị lý do. | — |

Quay về: bước 7 của luồng chính

**Mất kết nối khi kiểm tra**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Mất kết nối khi kiểm tra khả dụng và không có tài nguyên trong bộ nhớ đệm. | — |
| 3 | — | 4 | Màn no internet với nút Go setting. | ![no internet](images/FIG-070.png) |
| 5 | Nhấn nút Go setting. | 6 | Mở cài đặt mạng của thiết bị. | (cùng màn hình trên) |

**Mất kết nối khi lấy tài nguyên**

Rẽ từ: luồng chính – bước 12

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Mất kết nối khi đang lấy tài nguyên của thành phần hiện tại. | — |
| 3 | — | 4 | Dừng thành phần hiện tại, tính là Thất bại và chuyển sang thành phần kế tiếp có đủ tài nguyên. | — |

Quay về: bước 14 của luồng chính

**Loading quá lâu**

Rẽ từ: luồng chính – bước 12

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Lấy tài nguyên quá 15 giây chưa phản hồi. | — |
| 3 | — | 4 | Ẩn Loading, tính thành phần là Thất bại do hết thời gian chờ và chuyển sang thành phần kế tiếp. | — |

Quay về: bước 14 của luồng chính

**Từ chối quyền vị trí**

Rẽ từ: Xin quyền vị trí cho thời tiết – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Từ chối. | 2 | Hiển thị lựa chọn nhập thành phố thủ công và Bỏ qua tiện ích thời tiết. | — |

**Từ chối vĩnh viễn quyền vị trí**

Rẽ từ: Xin quyền vị trí cho thời tiết – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Phát hiện quyền vị trí đã bị từ chối vĩnh viễn. | — |
| 3 | — | 4 | Hiển thị hướng dẫn kèm nút Mở cài đặt và ô nhập thành phố thủ công, không mở lại hộp thoại quyền. | — |

**Tất cả thành phần thất bại**

Rẽ từ: luồng chính – bước 22

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Kết thúc luồng mà không có mục nào thành công. | — |
| 3 | — | 4 | Hiển thị thông báo lỗi kèm lý do chính và nút Thử lại, giữ nguyên trạng thái mọi phần, không ghi Của tôi. | — |

**App vào nền do hộp thoại**

Rẽ từ: luồng chính – bước 15

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ứng dụng tạm vào nền do hộp thoại hệ thống hoặc trang cài đặt. | — |
| 3 | — | 4 | Tiếp tục luồng tại bước hiện tại khi người dùng quay lại. | — |

Quay về: bước 15 của luồng chính

**Có cuộc gọi đến**

Rẽ từ: luồng chính – bước 14

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Có cuộc gọi đến khi luồng đang chạy. | — |
| 3 | — | 4 | Giữ tiến độ, tiếp tục tại bước hiện tại khi người dùng quay lại ứng dụng. | — |

Quay về: bước 14 của luồng chính

**Ứng dụng bị dừng giữa luồng**

Rẽ từ: luồng chính – bước 14

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Người dùng đóng ứng dụng hoặc hệ thống dừng ứng dụng khi luồng đang chạy. | — |
| 3 | — | 4 | Giữ mục đã được xác nhận, tính mục chưa nhận xác nhận là chưa hoàn tất, xóa tài nguyên tải dở và không tự tiếp tục. | — |
| 5 | Mở Chủ đề từ danh sách. | 6 | Nút từng phần phản ánh kết quả thực tế, thông báo lần áp dụng trước chưa hoàn tất kèm gợi ý áp dụng phần còn lại. | ![Themes](images/FIG-014.png) |

**Quy tắc nghiệp vụ**

- Ô chọn thành phần trong bảng tóm tắt mặc định ở trạng thái đã chọn với mọi thành phần khả dụng.
- Đích hình nền mặc định là Both khi thiết bị hỗ trợ cả hai màn, nếu không thì là Home screen.
- Nếu không còn thành phần nào được chọn thì nút Bắt đầu ở trạng thái khóa; khi chọn lại ít nhất một thành phần thì nút Bắt đầu hoạt động.
- Khi nhấn Bắt đầu thì thành phần chạy tuần tự Hình nền → Biểu tượng → Tiện ích, thành phần bỏ chọn bị bỏ qua.
- Khi ở bước Biểu tượng thì chỉ tạo lối tắt cho ứng dụng đã cài khớp tự động với bộ Biểu tượng.
- Khi ở bước Tiện ích thì mỗi tiện ích dùng kích thước mặc định do Chủ đề khai báo.
- Khi cần quyền cho một mục thì chỉ xin quyền ngay trước bước đó, không xin gộp ở đầu luồng.
- Nếu mọi mục được chọn đều thành công thì kết quả là Thành công, các phần đã chọn chuyển Applied và gợi ý ra màn hình chính để xem.
- Nếu có ít nhất một mục thành công và có mục thất bại hoặc chưa hoàn tất thì kết quả là Thành công một phần, kèm số mục thành công trên tổng số.
- Nếu không có mục nào thành công thì kết quả là Thất bại, mọi phần giữ trạng thái trước và hình nền hiện tại không đổi.
- Nếu thành phần bị bỏ chọn, bị Bỏ qua hoặc chưa xử lý khi Dừng thì gắn nhãn Đã bỏ qua và không tính là thất bại.
- Nếu mọi thành phần đều bị bỏ qua thì không có thay đổi nào và quay về màn Install.
- Nếu người dùng hủy hộp thoại xác nhận của hệ thống cho một mục thì chỉ mục đó tính là chưa hoàn tất, luồng tiếp tục với mục sau.
- Khi mất mạng lúc lấy tài nguyên thì thành phần hiện tại tính là Thất bại và luồng chuyển sang thành phần kế tiếp có đủ tài nguyên.
- Khi hệ thống xác nhận một mục thành công thì ghi ngay mục đó vào Của tôi kèm tên Chủ đề, cách áp dụng tất cả, thời điểm áp dụng và đích hình nền.
- Nếu nội dung bị gỡ khỏi máy chủ, thiết bị không hỗ trợ thao tác, không có ứng dụng khớp bộ Biểu tượng, hoặc ngoại tuyến mà thiếu tài nguyên trong bộ nhớ đệm thì thành phần là Không khả dụng.
- Khi cả ba thành phần đều không khả dụng thì nút Apply all bị vô hiệu hóa kèm lý do.
- Khi mở màn Install và khi nhấn Bắt đầu thì trạng thái khả dụng được kiểm tra lại.
- Trạng thái của ba phần độc lập; kết quả của phần này không làm đổi trạng thái phần khác.

**Yêu cầu phi chức năng**

- Kiểm tra khả dụng và dung lượng hoàn tất trong 2 giây, nút Apply all hiển thị Loading trong thời gian kiểm tra.
- Mỗi lần lấy tài nguyên có Loading; quá 15 giây chưa phản hồi thì coi là hết thời gian chờ và tính thành phần thất bại.
- Không hiển thị quảng cáo trong suốt luồng Áp dụng tất cả, kể cả giữa các bước, và không che hộp thoại xác nhận của hệ thống.
- Tiến độ luồng được giữ khi ứng dụng tạm vào nền, có cuộc gọi đến hoặc xoay màn hình.
- Chỉ tải tài nguyên của thành phần được chọn; tài nguyên tải dở bị xóa khi luồng dừng bất thường.
- Ghi sự kiện phân tích bắt đầu và kết thúc luồng kèm loại kết quả, việc dừng giữa chừng và số mục thành công, thất bại, bỏ qua.

**Kiểm tra dữ liệu (Validation)**

- Phải chọn ít nhất một thành phần khả dụng thì mới bắt đầu được luồng.
- Đích hình nền phải thuộc tập đích thiết bị hỗ trợ; Lock screen bị ẩn khi không hỗ trợ, Both chỉ hiển thị khi hỗ trợ cả hai.
- Dung lượng trống phải đủ cho tổng tài nguyên của các thành phần được chọn.
- Tên hiển thị của mỗi lối tắt không rỗng sau khi bỏ khoảng trắng hai đầu, mặc định là tên ứng dụng đích.
- Ứng dụng đích của lối tắt phải đang được cài và mở được từ trình khởi chạy.
- Tiện ích thời tiết phải có vị trí gần đúng hoặc tên thành phố thì mới được thêm.

**API/Dữ liệu**

| Tên | Đầu vào | Đầu ra | Tích hợp |
|---|---|---|---|
| Kiểm tra khả dụng Chủ đề | Mã Chủ đề. | Trạng thái khả dụng của Hình nền, Biểu tượng, Tiện ích kèm lý do; danh sách biểu tượng và tiện ích; kích thước tài nguyên; kích thước mặc định của tiện ích. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Lấy tài nguyên thành phần | Mã Chủ đề, loại thành phần, danh sách mã mục được chọn. | Ảnh hình nền đầy đủ, ảnh biểu tượng, tài nguyên mẫu tiện ích. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Ghi mục vào Của tôi | Loại mục, mã mục, tên Chủ đề, cách áp dụng tất cả, thời điểm áp dụng, đích hình nền. | Mục mới hoặc mục được cập nhật thời điểm trong Của tôi. | Lưu trên máy |

**Sơ đồ luồng người dùng**

FIG-075 — Sơ đồ luồng người dùng (hệ thống tự vẽ từ use case)

![Sơ đồ luồng người dùng (hệ thống tự vẽ từ use case)](images/FIG-075.png)

```mermaid
flowchart TD
  N_START(("Bắt đầu"))
  S1(["Nhấn Apply all"])
  S2["Kiểm tra khả dụng và dung lượng"]
  S3["Hiển thị bảng tóm tắt"]
  S4(["Chọn thành phần và đích"])
  S5(["Nhấn Bắt đầu"])
  S6["Đặt hình nền"]
  S7["Tạo lối tắt biểu tượng"]
  S8(["Xác nhận từng lối tắt"])
  S9["Thêm tiện ích"]
  S10(["Xác nhận từng tiện ích"])
  S11["Hiển thị màn hình kết quả"]
  S12(["Đóng màn hình kết quả"])
  S13["Về màn Install"]
  N_END(("Kết thúc"))
  F1S1(["Nhấn Apply all liên tiếp"])
  F1S2["Mở một bảng tóm tắt"]
  F2S1(["Đóng bảng tóm tắt"])
  F2S2["Hủy, giữ màn Install"]
  F3S1(["Bỏ chọn thành phần"])
  F3S2["Cập nhật số mục dự kiến"]
  F4S1(["Nhấn Bỏ qua"])
  F4S2["Chuyển sang bước Biểu tượng"]
  F5S1(["Nhấn Bỏ qua"])
  F5S2["Chuyển sang bước Tiện ích"]
  F6S1(["Nhấn Bỏ qua"])
  F6S2["Chuyển sang màn kết quả"]
  F7S1(["Nhấn Dừng"])
  F7S2["Hiện hộp thoại xác nhận dừng"]
  F8S1(["Xác nhận dừng"])
  F8S2["Chuyển sang màn kết quả"]
  F9S1(["Nhấn Tiếp tục"])
  F9S2["Chạy tiếp bước hiện tại"]
  F10S1(["Nhấn Back"])
  F10S2["Hiện hộp thoại xác nhận dừng"]
  F11S1(["Xác nhận dừng"])
  F11S2["Chuyển sang màn kết quả"]
  F12S1(["Nhấn Tiếp tục"])
  F12S2["Chạy tiếp bước hiện tại"]
  F13S1(["Hủy một lối tắt"])
  F13S2["Chuyển sang lối tắt kế tiếp"]
  F14S1(["Hủy một tiện ích"])
  F14S2["Chuyển sang tiện ích kế tiếp"]
  F15S1["Đến lượt tiện ích thời tiết"]
  F15S2["Hiển thị giải thích quyền"]
  F15S3(["Nhấn Tiếp tục"])
  F16S1(["Cho phép quyền vị trí"])
  F16S2["Tiếp tục thêm tiện ích"]
  F19S1(["Nhấn Thử lại"])
  F19S2["Chuyển sang thử lại"]
  F20S1["Phát hiện không có thành phần"]
  F20S2["Khóa Apply all"]
  F21S1["Phát hiện thiếu dung lượng"]
  F21S2["Báo lỗi dung lượng"]
  F22S1["Phát hiện thành phần không khả dụng"]
  F22S2["Làm mờ kèm lý do"]
  F23S1["Mất kết nối khi kiểm tra"]
  F23S2["Hiển thị màn no internet"]
  F23S3(["Nhấn Go setting"])
  F24S1["Mất kết nối khi lấy tài nguyên"]
  F24S2["Tính thất bại, chuyển tiếp"]
  F25S1["Hết thời gian chờ"]
  F25S2["Tính thất bại, chuyển tiếp"]
  F26S1(["Từ chối quyền vị trí"])
  F26S2["Hiện lựa chọn thay thế"]
  F17S1(["Nhập thành phố"])
  F17S2["Tiếp tục thêm tiện ích"]
  F18S1(["Bỏ qua tiện ích thời tiết"])
  F18S2["Tiếp tục tiện ích khác"]
  F27S1["Phát hiện từ chối vĩnh viễn"]
  F27S2["Hiện hướng dẫn cấp quyền"]
  F28S1["Không có mục thành công"]
  F28S2["Hiển thị lỗi kèm Thử lại"]
  F29S1["App vào nền"]
  F29S2["Tiếp tục bước hiện tại"]
  F30S1["Có cuộc gọi đến"]
  F30S2["Tiếp tục bước hiện tại"]
  F31S1["Ứng dụng bị dừng"]
  F31S2["Giữ mục đã xác nhận"]
  F31S3(["Mở lại màn Install"])
  N_START --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> S6
  S6 --> S7
  S7 --> S8
  S8 --> S9
  S9 --> S10
  S10 --> S11
  S11 --> S12
  S12 --> S13
  S13 --> N_END
  S1 -->|"Thay thế: Nhấn Apply all liên tiếp"| F1S1
  F1S1 --> F1S2
  F1S2 -.->|"Quay lại"| S3
  S3 -->|"Thay thế: Đóng bảng tóm tắt"| F2S1
  F2S1 --> F2S2
  F2S2 -.->|"Quay lại"| S1
  S4 -->|"Thay thế: Bỏ chọn thành phần"| F3S1
  F3S1 --> F3S2
  F3S2 -.->|"Quay lại"| S5
  S6 -->|"Thay thế: Bỏ qua bước Hình nền"| F4S1
  F4S1 --> F4S2
  F4S2 -.->|"Quay lại"| S7
  S7 -->|"Thay thế: Bỏ qua bước Biểu tượng"| F5S1
  F5S1 --> F5S2
  F5S2 -.->|"Quay lại"| S9
  S9 -->|"Thay thế: Bỏ qua bước Tiện ích"| F6S1
  F6S1 --> F6S2
  F6S2 -.->|"Quay lại"| S11
  S7 -->|"Thay thế: Nhấn Dừng giữa luồng"| F7S1
  F7S1 --> F7S2
  F7S2 -->|"Thay thế: Xác nhận dừng"| F8S1
  F8S1 --> F8S2
  F8S2 -.->|"Quay lại"| S11
  F7S2 -->|"Thay thế: Tiếp tục sau Dừng"| F9S1
  F9S1 --> F9S2
  F9S2 -.->|"Quay lại"| S7
  S7 -->|"Thay thế: Nhấn Back khi đang chạy"| F10S1
  F10S1 --> F10S2
  F10S2 -->|"Thay thế: Xác nhận dừng sau Back"| F11S1
  F11S1 --> F11S2
  F11S2 -.->|"Quay lại"| S11
  F10S2 -->|"Thay thế: Ở lại sau Back"| F12S1
  F12S1 --> F12S2
  F12S2 -.->|"Quay lại"| S7
  S8 -->|"Thay thế: Hủy xác nhận một lối tắt"| F13S1
  F13S1 --> F13S2
  F13S2 -.->|"Quay lại"| S7
  S10 -->|"Thay thế: Hủy xác nhận một tiện ích"| F14S1
  F14S1 --> F14S2
  F14S2 -.->|"Quay lại"| S9
  S9 -->|"Thay thế: Xin quyền vị trí cho thời tiết"| F15S1
  F15S1 --> F15S2
  F15S2 --> F15S3
  F15S3 -->|"Thay thế: Cho phép quyền vị trí"| F16S1
  F16S1 --> F16S2
  F16S2 -.->|"Quay lại"| S9
  S11 -->|"Thay thế: Thử lại từ màn kết quả"| F19S1
  F19S1 --> F19S2
  F19S2 --> N_END
  S1 -->|"Ngoại lệ: Không có thành phần khả dụng"| F20S1
  F20S1 --> F20S2
  F20S2 --> N_END
  S2 -->|"Ngoại lệ: Không đủ dung lượng trống"| F21S1
  F21S1 --> F21S2
  F21S2 -.->|"Quay lại"| S1
  S3 -->|"Ngoại lệ: Thành phần không khả dụng"| F22S1
  F22S1 --> F22S2
  F22S2 -.->|"Quay lại"| S4
  S2 -->|"Ngoại lệ: Mất kết nối khi kiểm tra"| F23S1
  F23S1 --> F23S2
  F23S2 --> F23S3
  F23S3 --> N_END
  S6 -->|"Ngoại lệ: Mất kết nối khi lấy tài nguyên"| F24S1
  F24S1 --> F24S2
  F24S2 -.->|"Quay lại"| S7
  S6 -->|"Ngoại lệ: Loading quá lâu"| F25S1
  F25S1 --> F25S2
  F25S2 -.->|"Quay lại"| S7
  F15S3 -->|"Ngoại lệ: Từ chối quyền vị trí"| F26S1
  F26S1 --> F26S2
  F26S2 -->|"Thay thế: Nhập thành phố thủ công"| F17S1
  F17S1 --> F17S2
  F17S2 -.->|"Quay lại"| S9
  F26S2 -->|"Thay thế: Bỏ qua tiện ích thời tiết"| F18S1
  F18S1 --> F18S2
  F18S2 -.->|"Quay lại"| S9
  F15S1 -->|"Ngoại lệ: Từ chối vĩnh viễn quyền vị trí"| F27S1
  F27S1 --> F27S2
  F27S2 --> N_END
  S11 -->|"Ngoại lệ: Tất cả thành phần thất bại"| F28S1
  F28S1 --> F28S2
  F28S2 --> N_END
  S8 -->|"Ngoại lệ: App vào nền do hộp thoại"| F29S1
  F29S1 --> F29S2
  F29S2 -.->|"Quay lại"| S8
  S7 -->|"Ngoại lệ: Có cuộc gọi đến"| F30S1
  F30S1 --> F30S2
  F30S2 -.->|"Quay lại"| S7
  S7 -->|"Ngoại lệ: Ứng dụng bị dừng giữa luồng"| F31S1
  F31S1 --> F31S2
  F31S2 --> F31S3
  F31S3 --> N_END
```

**Screen Description**

| Màn | Mô tả màn hình | Giao diện |
|---|---|---|
| Themes | - Màn Install của Chủ đề, tab Icons, sau khi người dùng đã chọn biểu tượng; là điểm bắt đầu luồng Áp dụng tất cả.<br>- Nội dung chính: nút Back, tiêu đề Install, biểu tượng ? mở How to install?, tab Wallpapers, Icons, Widget, Select All, danh sách dòng biểu tượng (ô chọn, biểu tượng mới, mũi tên, biểu tượng gốc, nút Apply/Applied), toast "Shortcut added on home screen.", nút Apply all.<br><br>Apply all:<br>- User nhấn Apply all → hệ thống kiểm tra khả dụng, dung lượng rồi hiển thị bảng tóm tắt [⚠ Vấn đề #20](#issue-iss-020).<br>- Có ít nhất một thành phần khả dụng → nút hoạt động; cả ba không khả dụng → nút bị khóa kèm lý do.<br><br>Loading:<br>- Trong thời gian kiểm tra → hiển thị Loading trên nút Apply all, khóa nút.<br>- Thành công → mở bảng tóm tắt.<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm Retry; Retry → kiểm tra lại.<br><br>Back:<br>- User nhấn Back → quay về màn danh sách Chủ đề, giữ trạng thái nút từng phần. | ![Themes - biểu tượng đã áp dụng, thông báo Shortcut added on home screen.](images/FIG-014.png) |
| no internet | - Màn báo không có kết nối mạng khi cần tải dữ liệu mà bộ nhớ đệm không có.<br>- Nội dung chính: hình minh họa, tiêu đề Whoops!, dòng "No internet connection was found. Check you connection of try again", nút Go setting.<br><br>Go setting:<br>- User nhấn Go setting → hệ thống mở cài đặt mạng của thiết bị.<br>- Có mạng trở lại và người dùng quay lại ứng dụng → hệ thống tải lại dữ liệu đang chờ.<br><br>Back:<br>- User nhấn Back → quay về màn Install. | ![no internet - Whoops! không có kết nối mạng](images/FIG-070.png) |

### 4.5 UC-005 — Áp dụng từng thành phần của Chủ đề

**Mục tiêu**

Áp dụng riêng Hình nền, Biểu tượng hoặc Tiện ích của một Chủ đề theo thứ tự bất kỳ.

**Mô tả**

Cho phép người dùng chỉ lấy một hoặc vài thành phần của Chủ đề. Mỗi lần áp dụng chỉ lấy tài nguyên của thành phần đó, dùng chung luồng xử lý với thư viện Hình nền, Biểu tượng, Tiện ích và ghi kết quả giống luồng Áp dụng tất cả.
- Tab Wallpapers: khung xem trước hình nền, nút Apply, bảng Set As với Home screen, Lock screen, Both.
- Tab Icons: Select All, mỗi dòng gồm ô chọn, biểu tượng mới (có biểu tượng bút để chỉnh), ứng dụng đích, nút Apply/Applied, nhãn Unlock trên mục bị khóa; nút đáy hiển thị Apply all khi chưa tích dòng nào và đổi thành Install selected icons khi tích ít nhất một dòng.
- Tab Widget: lưới mẫu tiện ích; bảng Choose Size Widget với Small 2x2, Medium 4x2, Large 4x4 và nút Add Widget.
- Biểu tượng ? mở hướng dẫn How to install?.
Ví dụ: người dùng chỉ đặt hình nền của Chủ đề cho Lock screen, giữ nguyên biểu tượng và tiện ích hiện có.

**Tác nhân**

- Người dùng
- Hệ thống

**Điều kiện kích hoạt**

Người dùng nhấn nút áp dụng của một thành phần ở màn Install của Chủ đề.

**Điều kiện trước**

- Người dùng đang ở màn Install của một Chủ đề, mở từ danh sách Chủ đề (UC-003).
- Thông tin Chủ đề đã tải xong.

**Điều kiện sau**

- Thành công: thành phần được áp dụng chuyển sang Applied, mỗi mục thành công được ghi vào Của tôi với cách áp dụng riêng lẻ.
- Thất bại: thành phần giữ trạng thái trước, màn hình chính không đổi, Của tôi không ghi gì, không lưu tài nguyên dở dang.

**Luồng chính**

FIG-089 — Minh hoạ luồng Áp dụng từng thành phần của Chủ đề

![Minh hoạ luồng Áp dụng từng thành phần của Chủ đề](images/FIG-089.png)

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn một trong ba tab Wallpapers, Icons, Widget. | 2 | Tab được chọn chuyển màu hồng, nội dung tab hiển thị. | ![Themes](images/FIG-019.png) |
| 3 | — | 4 | Thành phần không khả dụng có nút bị khóa kèm lý do. | — |
| 5 | Thao tác theo biến thể của tab đang mở. | 6 | Lựa chọn được ghi nhận trên màn. | ![Themes](images/FIG-019.png) |
| 7 | — | 8 | Phần tương ứng hiển thị Loading, không nhận thao tác lặp. | — |
| 9 | — | 10 | Hộp thoại xác nhận của hệ thống hiển thị với lối tắt và tiện ích khi trình khởi chạy yêu cầu. | — |
| 11 | Nhấn nút thêm trong hộp thoại hệ thống. | 12 | Hộp thoại đóng, phần đang áp dụng tiếp tục hiển thị Loading. | ![Themes](images/FIG-019.png) |
| 13 | — | 14 | Toast "Shortcut added on home screen." với biểu tượng, "Wallpaper has been set successfully!" với hình nền. | ![Themes](images/FIG-014.png) |

**Luồng thay thế**

**Biến thể Hình nền: chọn đích**

Rẽ từ: luồng chính – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Apply. | 2 | Bảng Set As trượt lên. | ![Themes](images/FIG-019.png) |
| 3 | — | 4 | Hiển thị Home screen, Lock screen, Both. | ![Themes](images/FIG-020.png) |

**Chọn Home screen**

Rẽ từ: Biến thể Hình nền: chọn đích – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Home screen. | 2 | Bảng Set As đóng, bắt đầu đặt hình nền cho màn hình chính. | ![Themes](images/FIG-020.png) |

Quay về: bước 8 của luồng chính

**Chọn Lock screen**

Rẽ từ: Biến thể Hình nền: chọn đích – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Lock screen. | 2 | Bảng Set As đóng, bắt đầu đặt hình nền cho màn hình khóa. | ![Themes](images/FIG-020.png) |

Quay về: bước 8 của luồng chính

**Chọn Both**

Rẽ từ: Biến thể Hình nền: chọn đích – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Both. | 2 | Bảng Set As đóng, bắt đầu đặt hình nền cho cả màn hình chính và màn hình khóa. | ![Themes](images/FIG-020.png) |

Quay về: bước 8 của luồng chính

**Biến thể Biểu tượng: chọn biểu tượng**

Rẽ từ: luồng chính – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Tích ô từng dòng, nhấn Select All để chọn toàn bộ. | 2 | Ô được tích, nút đáy đổi từ Apply all thành Install selected icons ở trạng thái hoạt động. | ![Themes](images/FIG-013.png) |
| 3 | Nhấn nút Install selected icons ở đáy tab Icons. | 4 | Nút hiển thị Loading, hệ thống tạo lần lượt lối tắt cho các dòng đã tích. | (cùng màn hình trên) |

Quay về: bước 8 của luồng chính

**Áp dụng một dòng biểu tượng**

Rẽ từ: luồng chính – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Apply cuối dòng biểu tượng. | 2 | Nút Apply của dòng hiển thị Loading, chỉ tạo lối tắt cho dòng đó. | ![Themes](images/FIG-013.png) |

Quay về: bước 8 của luồng chính

**Nhấn Apply all ở tab Icons**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Apply all ở đáy tab Icons. | 2 | Chuyển sang luồng Áp dụng tất cả Chủ đề (UC-004). | ![Themes](images/FIG-014.png) |

**Biến thể Tiện ích: chọn kích thước**

Rẽ từ: luồng chính – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn vào mẫu tiện ích. | 2 | Bảng Choose Size Widget trượt lên. | ![Themes](images/FIG-015.png) |
| 3 | — | 4 | Mặc định hiển thị Small 2x2, kích thước không hỗ trợ bị vô hiệu hóa. | ![Themes](images/FIG-016.png) |
| 5 | Vuốt trái phải chọn Small 2x2, Medium 4x2, Large 4x4; nhấn Add Widget. | 6 | Nút Add Widget hiển thị Loading. | (cùng màn hình trên) |

Quay về: bước 8 của luồng chính

**Xem hướng dẫn cài đặt**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn biểu tượng ? góc phải. | 2 | Mở màn How to install?. | ![Themes](images/FIG-019.png) |
| 3 | — | 4 | Hiển thị tab Icons, Widget và 4 bước hướng dẫn. | ![How to install?](images/FIG-012.png) |
| 5 | Nhấn Back. | 6 | Quay về màn Install, giữ tab đang mở. | (cùng màn hình trên) |

Quay về: bước 4 của luồng chính

**Đóng bảng Set As**

Rẽ từ: Biến thể Hình nền: chọn đích – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút X. | 2 | Bảng đóng, hình nền hiện tại giữ nguyên. | ![Themes](images/FIG-020.png) |

Quay về: bước 4 của luồng chính

**Đóng Choose Size Widget**

Rẽ từ: Biến thể Tiện ích: chọn kích thước – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút X. | 2 | Bảng đóng, quay về tab Widget, không thêm tiện ích. | ![Themes](images/FIG-016.png) |

Quay về: bước 4 của luồng chính

**Bỏ chọn toàn bộ biểu tượng**

Rẽ từ: Biến thể Biểu tượng: chọn biểu tượng – bước 1

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Bỏ tích Select All. | 2 | Nút đáy trở về Apply all, Install selected icons không còn hiển thị. | ![Themes](images/FIG-013.png) |

Quay về: bước 5 của luồng chính

**Nhấn Back tại màn Install**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Màn Install đóng, không hiển thị popup. | ![Themes](images/FIG-019.png) |
| 3 | — | 4 | Kết thúc use case, chuyển sang danh sách Chủ đề của UC-003 và bỏ các lựa chọn chưa áp dụng. | — |

**Nhấn Back tại màn no internet**

Rẽ từ: Ngoại tuyến thiếu tài nguyên – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Quay về màn Install, giữ tab đang mở. | ![no internet](images/FIG-070.png) |

Quay về: bước 1 của luồng chính

**Nhấn Apply liên tiếp**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn liên tiếp nút Apply. | 2 | Nút đang khóa, không tạo yêu cầu trùng. | ![Themes](images/FIG-019.png) |

Quay về: bước 8 của luồng chính

**Luồng ngoại lệ**

**Thành phần không khả dụng**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Mở tab của thành phần không khả dụng. | — |
| 3 | — | 4 | Nút Apply màu xám kèm dòng lý do. | ![Themes](images/FIG-019.png) |

**Không có ứng dụng khớp**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn tab Icons. | 2 | Tab Icons mở. | ![Themes](images/FIG-019.png) |
| 3 | — | 4 | Các dòng biểu tượng hiển thị ô ứng dụng đích trống kèm biểu tượng bút. | ![Themes](images/FIG-013.png) |

**Thiết bị chặn đặt hình nền**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Mở tab Wallpapers khi thiết bị hoặc chính sách quản trị chặn đặt hình nền. | — |
| 3 | — | 4 | Nút Apply màu xám kèm dòng lý do thiết bị không cho phép đặt hình nền. | ![Themes](images/FIG-019.png) |

**Ngoại tuyến thiếu tài nguyên**

Rẽ từ: luồng chính – bước 1

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Mất kết nối khi mở tab và tài nguyên không có trong bộ nhớ đệm. | — |
| 3 | — | 4 | Hiển thị hình minh họa, tiêu đề Whoops! và nút Go setting. | ![no internet](images/FIG-070.png) |
| 5 | Nhấn nút Go setting. | 6 | Mở cài đặt mạng của thiết bị. | (cùng màn hình trên) |

**Mất kết nối khi lấy tài nguyên**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Mất kết nối khi đang lấy tài nguyên của thành phần. | — |
| 3 | — | 4 | Thông báo mất kết nối kèm nút Retry hiển thị trên màn Install. | ![Themes](images/FIG-019.png) |
| 5 | Nhấn nút Retry. | 6 | Hiển thị Loading, lấy lại tài nguyên. | (cùng màn hình trên) |

Quay về: bước 8 của luồng chính

**Loading quá lâu**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Lấy tài nguyên quá 15 giây chưa phản hồi. | — |
| 3 | — | 4 | Thông báo hết thời gian chờ kèm nút Retry hiển thị trên màn Install. | ![Themes](images/FIG-019.png) |
| 5 | Nhấn nút Retry. | 6 | Hiển thị Loading, lấy lại tài nguyên. | (cùng màn hình trên) |

Quay về: bước 8 của luồng chính

**Không đủ bộ nhớ**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Lưu tài nguyên của thành phần thất bại vì bộ nhớ thiết bị đầy. | — |
| 3 | — | 4 | Thông báo không đủ dung lượng, nút Apply giữ trạng thái trước. | ![Themes](images/FIG-019.png) |

**Chỉ đặt được một đích**

Rẽ từ: luồng chính – bước 10

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Chọn Both nhưng hệ thống chỉ xác nhận đặt được một màn. | — |
| 3 | — | 4 | Thông báo nêu màn đã đặt và màn thất bại kèm nút Retry. | ![Themes](images/FIG-019.png) |

**Đặt hình nền thất bại**

Rẽ từ: luồng chính – bước 10

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Hệ thống không xác nhận đặt được hình nền cho đích nào. | — |
| 3 | — | 4 | Thông báo lỗi kèm nút Retry, nút Apply giữ trạng thái trước. | ![Themes](images/FIG-019.png) |
| 5 | Nhấn nút Retry. | 6 | Hiển thị Loading, gửi lại yêu cầu đặt hình nền. | (cùng màn hình trên) |

Quay về: bước 10 của luồng chính

**Không hỗ trợ ghim lối tắt**

Rẽ từ: luồng chính – bước 10

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ghim lối tắt thất bại vì trình khởi chạy không hỗ trợ. | — |
| 3 | — | 4 | Thông báo trình khởi chạy không hỗ trợ ghim lối tắt, dòng giữ nút Apply. | ![Themes](images/FIG-013.png) |

**Không hỗ trợ thêm tiện ích**

Rẽ từ: luồng chính – bước 10

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ghim tiện ích thất bại vì trình khởi chạy không hỗ trợ thêm trực tiếp. | — |
| 3 | — | 4 | Hiển thị hướng dẫn thêm tiện ích từ danh sách tiện ích của hệ thống. | ![Themes](images/FIG-015.png) |

**Hủy hộp thoại xác nhận**

Rẽ từ: luồng chính – bước 11

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Hủy. | 2 | Hộp thoại đóng, mục không được thêm. | ![Themes](images/FIG-013.png) |
| 3 | — | 4 | Thông báo số mục thành công và số mục chưa hoàn tất, mục chưa hoàn tất giữ nút Apply. | (cùng màn hình trên) |

**Màn hình chính hết chỗ**

Rẽ từ: luồng chính – bước 11

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ghim tiện ích thất bại vì màn hình chính không đủ chỗ cho kích thước đã chọn. | — |
| 3 | — | 4 | Thông báo màn hình chính hết chỗ, gợi ý dọn chỗ và chọn kích thước nhỏ hơn. | ![Themes](images/FIG-016.png) |

**Từ chối quyền vị trí**

Rẽ từ: Biến thể Tiện ích: chọn kích thước – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Add Widget. | 2 | Hiển thị giải thích lý do rồi mở hộp thoại quyền vị trí gần đúng. | ![Themes](images/FIG-016.png) |
| 3 | Nhấn Từ chối. | 4 | Hộp thoại quyền đóng. | (cùng màn hình trên) |
| 5 | — | 6 | Chuyển sang ô nhập thành phố thủ công cho tiện ích thời tiết. | — |

**Từ chối vĩnh viễn quyền vị trí**

Rẽ từ: Biến thể Tiện ích: chọn kích thước – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Add Widget. | 2 | Hiển thị hướng dẫn kèm nút Mở cài đặt và ô nhập thành phố, không mở lại hộp thoại quyền. | ![Themes](images/FIG-016.png) |

**App vào nền do hộp thoại**

Rẽ từ: luồng chính – bước 11

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ứng dụng tạm vào nền do hộp thoại hệ thống hoặc trang cài đặt. | — |
| 3 | — | 4 | Tiếp tục tại bước hiện tại khi người dùng quay lại. | — |

Quay về: bước 11 của luồng chính

**Có cuộc gọi đến**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Có cuộc gọi đến khi đang lấy tài nguyên. | — |
| 3 | — | 4 | Giữ lựa chọn và trạng thái chờ, tiếp tục xử lý khi người dùng quay lại. | — |

Quay về: bước 8 của luồng chính

**Rời ứng dụng khi đang xử lý**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Vuốt đóng ứng dụng khỏi danh sách ứng dụng gần đây. | 2 | Ứng dụng đóng. | ![Themes](images/FIG-019.png) |
| 3 | — | 4 | Tính mục chưa nhận xác nhận là chưa hoàn tất, xóa tài nguyên tải dở; lần mở lại nút phản ánh kết quả thực tế. | — |

**Quy tắc nghiệp vụ**

- Nút áp dụng của mỗi phần mặc định ở trạng thái Apply; khi có lần áp dụng thành công gần nhất trên thiết bị thì hiển thị Applied.
- Khi nhấn áp dụng một phần thì chỉ lấy tài nguyên của phần đó, không tải toàn bộ Chủ đề.
- Nút đáy tab Icons khi chưa tích biểu tượng nào hiển thị Apply all và mở luồng Áp dụng tất cả Chủ đề (UC-004); khi tích ít nhất một biểu tượng thì nút đổi thành Install selected icons ở trạng thái hoạt động và chỉ tạo lối tắt cho các dòng đã tích.
- Nút Apply trên mỗi dòng biểu tượng chỉ tạo lối tắt cho riêng dòng đó, độc lập với các ô đã tích.
- Khi hệ thống xác nhận đã đặt cho ít nhất một đích thì Hình nền chuyển Applied.
- Khi có ít nhất một lối tắt hoặc một tiện ích được thêm thành công thì Biểu tượng hoặc Tiện ích chuyển Applied.
- Nếu thành phần thất bại hoàn toàn thì báo lỗi và giữ nguyên trạng thái trước khi thao tác.
- Nếu thành phần không khả dụng thì nút áp dụng bị vô hiệu hóa kèm lý do; riêng Biểu tượng không có ứng dụng khớp thì người dùng vẫn áp dụng được bằng cách tự chọn ứng dụng đích.
- Nếu áp dụng lại biểu tượng cho ứng dụng đích đã có lối tắt do ứng dụng tạo thì cập nhật biểu tượng và tên của lối tắt hiện có khi hệ thống cho phép, nếu không thì tạo lối tắt mới.
- Khi áp dụng tiện ích thì mỗi tiện ích lưu cấu hình và ảnh riêng, độc lập với mục trong Của tôi và với tiện ích khác.
- Khi một mục được hệ thống xác nhận thì ghi vào Của tôi kèm tên Chủ đề, cách áp dụng riêng lẻ, thời điểm áp dụng và đích hình nền; áp dụng lại cùng mục thì cập nhật thời điểm, không tạo mục trùng.
- Trạng thái của ba phần độc lập; kết quả của phần này không làm đổi trạng thái phần khác.
- Nếu từ chối quyền vị trí cho tiện ích thời tiết thì chuyển sang nhập thành phố thủ công; từ chối vĩnh viễn -> hiển thị hướng dẫn kèm nút Mở cài đặt.
- Khi thao tác nhiều mục kết thúc thì báo số mục thành công và số mục thất bại hoặc chưa hoàn tất.

**Yêu cầu phi chức năng**

- Đặt hình nền hoàn tất trong 3 giây sau khi có ảnh đầy đủ, hiển thị Loading trong thời gian xử lý.
- Lấy tài nguyên quá 15 giây chưa phản hồi thì coi là hết thời gian chờ, ẩn Loading, hiển thị lỗi kèm Retry.
- Ảnh hình nền được cắt theo tỷ lệ màn hình, không bị méo.
- Lựa chọn trên màn Install (tab đang mở, biểu tượng đã tích) được giữ khi ứng dụng vào nền, có cuộc gọi đến hoặc xoay màn hình.
- Ảnh biểu tượng của lối tắt, cấu hình và ảnh của tiện ích được lưu riêng, không nằm trong bộ nhớ đệm.
- Quảng cáo không chặn, không làm chậm thao tác áp dụng và không che hộp thoại xác nhận của hệ thống.

**Kiểm tra dữ liệu (Validation)**

- Đích hình nền phải thuộc tập thiết bị hỗ trợ; Lock screen bị ẩn khi không hỗ trợ, Both chỉ hiển thị khi hỗ trợ cả hai.
- Phải chọn ít nhất một biểu tượng thì mới cài được bộ biểu tượng.
- Tên hiển thị của lối tắt không rỗng sau khi bỏ khoảng trắng hai đầu, mặc định là tên ứng dụng đích.
- Ứng dụng đích phải đang được cài và mở được từ trình khởi chạy.
- Ảnh biểu tượng phải lấy được và chuyển được về kích thước biểu tượng chuẩn.
- Kích thước tiện ích phải thuộc tập kích thước mẫu khai báo hỗ trợ.
- Tiện ích thời tiết phải có vị trí gần đúng hoặc tên thành phố thì mới được thêm.

**API/Dữ liệu**

| Tên | Đầu vào | Đầu ra | Tích hợp |
|---|---|---|---|
| Lấy tài nguyên thành phần | Mã Chủ đề, loại thành phần, mã các mục được chọn, kích thước tiện ích. | Ảnh hình nền đầy đủ, ảnh biểu tượng, tài nguyên mẫu tiện ích, trạng thái khả dụng. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Lấy dữ liệu thời tiết | Vị trí gần đúng hoặc tên thành phố, đơn vị độ C hoặc độ F. | Địa điểm, nhiệt độ, tình trạng thời tiết, thời điểm cập nhật. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Lưu cấu hình tiện ích và ghi Của tôi | Mã tiện ích, kích thước, cấu hình, ảnh; loại mục, tên Chủ đề, cách áp dụng riêng lẻ, thời điểm, đích hình nền. | Cấu hình riêng của tiện ích; mục mới hoặc mục được cập nhật thời điểm trong Của tôi. | Lưu trên máy |

**Sơ đồ luồng người dùng**

FIG-076 — Sơ đồ luồng người dùng (hệ thống tự vẽ từ use case)

![Sơ đồ luồng người dùng (hệ thống tự vẽ từ use case)](images/FIG-076.png)

```mermaid
flowchart TD
  N_START(("Bắt đầu"))
  S1(["Chọn tab thành phần"])
  S2["Hiển thị nội dung tab"]
  S3(["Chọn mục và cấu hình"])
  S4["Lấy tài nguyên thành phần"]
  S5["Gửi yêu cầu tới hệ thống"]
  S6(["Xác nhận hộp thoại hệ thống"])
  S7["Cập nhật Applied"]
  N_END(("Kết thúc"))
  F1S1(["Nhấn Apply hình nền"])
  F1S2["Hiển thị bảng Set As"]
  F2S1(["Nhấn Home screen"])
  F3S1(["Nhấn Lock screen"])
  F4S1(["Nhấn Both"])
  F5S1(["Chọn biểu tượng"])
  F5S2(["Nhấn Install selected icons"])
  F6S1(["Nhấn Apply một dòng"])
  F7S1(["Nhấn Apply all"])
  F8S1(["Chọn mẫu tiện ích"])
  F8S2["Hiển thị Choose Size Widget"]
  F8S3(["Chọn kích thước, nhấn Add Widget"])
  F9S1(["Nhấn biểu tượng hướng dẫn"])
  F9S2["Hiển thị How to install?"]
  F9S3(["Về màn Install"])
  F10S1(["Đóng bảng Set As"])
  F11S1(["Đóng Choose Size Widget"])
  F12S1(["Bỏ chọn toàn bộ"])
  F13S1(["Nhấn Back"])
  F13S2["Kết thúc, sang danh sách Chủ đề"]
  F15S1(["Nhấn Apply liên tiếp"])
  F16S1["Phát hiện không khả dụng"]
  F16S2["Khóa nút kèm lý do"]
  F17S1(["Nhấn tab Icons"])
  F17S2["Cho tự chọn ứng dụng đích"]
  F18S1["Phát hiện bị chặn"]
  F18S2["Khóa Apply kèm lý do"]
  F19S1["Ngoại tuyến thiếu tài nguyên"]
  F19S2["Hiển thị màn no internet"]
  F19S3(["Nhấn Go setting"])
  F14S1(["Nhấn Back"])
  F20S1["Mất kết nối khi tải"]
  F20S2["Hiển thị lỗi kèm Retry"]
  F20S3(["Nhấn Retry"])
  F21S1["Hết thời gian chờ"]
  F21S2["Hiển thị lỗi kèm Retry"]
  F21S3(["Nhấn Retry"])
  F22S1["Lưu thất bại do đầy bộ nhớ"]
  F22S2["Báo lỗi dung lượng"]
  F23S1["Một đích thất bại"]
  F23S2["Báo kết quả từng đích"]
  F24S1["Đặt hình nền thất bại"]
  F24S2["Hiển thị lỗi kèm Retry"]
  F24S3(["Nhấn Retry"])
  F25S1["Ghim lối tắt thất bại"]
  F25S2["Báo không hỗ trợ"]
  F26S1["Ghim tiện ích thất bại"]
  F26S2["Hiển thị hướng dẫn thêm"]
  F27S1(["Nhấn Hủy"])
  F27S2["Báo mục chưa hoàn tất"]
  F28S1["Ghim thất bại do hết chỗ"]
  F28S2["Gợi ý dọn chỗ"]
  F29S1(["Thêm tiện ích thời tiết"])
  F29S2["Giải thích và xin quyền"]
  F29S3(["Từ chối quyền"])
  F29S4["Chuyển nhập thành phố"]
  F30S1(["Thêm tiện ích thời tiết"])
  F30S2["Hiện hướng dẫn cấp quyền"]
  F31S1["App vào nền"]
  F31S2["Tiếp tục bước hiện tại"]
  F32S1["Có cuộc gọi đến"]
  F32S2["Tiếp tục xử lý"]
  F33S1(["Vuốt đóng ứng dụng"])
  F33S2["Xóa tài nguyên dở dang"]
  N_START --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> S6
  S6 --> S7
  S7 --> N_END
  S3 -->|"Thay thế: Biến thể Hình nền: chọn đích"| F1S1
  F1S1 --> F1S2
  F1S2 -->|"Thay thế: Chọn Home screen"| F2S1
  F2S1 -.->|"Quay lại"| S4
  F1S2 -->|"Thay thế: Chọn Lock screen"| F3S1
  F3S1 -.->|"Quay lại"| S4
  F1S2 -->|"Thay thế: Chọn Both"| F4S1
  F4S1 -.->|"Quay lại"| S4
  S3 -->|"Thay thế: Biến thể Biểu tượng: chọn biểu tượng"| F5S1
  F5S1 --> F5S2
  F5S2 -.->|"Quay lại"| S4
  S3 -->|"Thay thế: Áp dụng một dòng biểu tượng"| F6S1
  F6S1 -.->|"Quay lại"| S4
  S2 -->|"Thay thế: Nhấn Apply all ở tab Icons"| F7S1
  F7S1 --> N_END
  S3 -->|"Thay thế: Biến thể Tiện ích: chọn kích thước"| F8S1
  F8S1 --> F8S2
  F8S2 --> F8S3
  F8S3 -.->|"Quay lại"| S4
  S2 -->|"Thay thế: Xem hướng dẫn cài đặt"| F9S1
  F9S1 --> F9S2
  F9S2 --> F9S3
  F9S3 -.->|"Quay lại"| S2
  F1S2 -->|"Thay thế: Đóng bảng Set As"| F10S1
  F10S1 -.->|"Quay lại"| S2
  F8S2 -->|"Thay thế: Đóng Choose Size Widget"| F11S1
  F11S1 -.->|"Quay lại"| S2
  F5S1 -->|"Thay thế: Bỏ chọn toàn bộ biểu tượng"| F12S1
  F12S1 -.->|"Quay lại"| S3
  S2 -->|"Thay thế: Nhấn Back tại màn Install"| F13S1
  F13S1 --> F13S2
  F13S2 --> N_END
  S4 -->|"Thay thế: Nhấn Apply liên tiếp"| F15S1
  F15S1 -.->|"Quay lại"| S4
  S2 -->|"Ngoại lệ: Thành phần không khả dụng"| F16S1
  F16S1 --> F16S2
  F16S2 --> N_END
  S2 -->|"Ngoại lệ: Không có ứng dụng khớp"| F17S1
  F17S1 --> F17S2
  F17S2 --> N_END
  S2 -->|"Ngoại lệ: Thiết bị chặn đặt hình nền"| F18S1
  F18S1 --> F18S2
  F18S2 --> N_END
  S1 -->|"Ngoại lệ: Ngoại tuyến thiếu tài nguyên"| F19S1
  F19S1 --> F19S2
  F19S2 --> F19S3
  F19S3 --> N_END
  F19S2 -->|"Thay thế: Nhấn Back tại màn no internet"| F14S1
  F14S1 -.->|"Quay lại"| S1
  S4 -->|"Ngoại lệ: Mất kết nối khi lấy tài nguyên"| F20S1
  F20S1 --> F20S2
  F20S2 --> F20S3
  F20S3 -.->|"Quay lại"| S4
  S4 -->|"Ngoại lệ: Loading quá lâu"| F21S1
  F21S1 --> F21S2
  F21S2 --> F21S3
  F21S3 -.->|"Quay lại"| S4
  S4 -->|"Ngoại lệ: Không đủ bộ nhớ"| F22S1
  F22S1 --> F22S2
  F22S2 --> N_END
  S5 -->|"Ngoại lệ: Chỉ đặt được một đích"| F23S1
  F23S1 --> F23S2
  F23S2 --> N_END
  S5 -->|"Ngoại lệ: Đặt hình nền thất bại"| F24S1
  F24S1 --> F24S2
  F24S2 --> F24S3
  F24S3 -.->|"Quay lại"| S5
  S5 -->|"Ngoại lệ: Không hỗ trợ ghim lối tắt"| F25S1
  F25S1 --> F25S2
  F25S2 --> N_END
  S5 -->|"Ngoại lệ: Không hỗ trợ thêm tiện ích"| F26S1
  F26S1 --> F26S2
  F26S2 --> N_END
  S6 -->|"Ngoại lệ: Hủy hộp thoại xác nhận"| F27S1
  F27S1 --> F27S2
  F27S2 --> N_END
  S6 -->|"Ngoại lệ: Màn hình chính hết chỗ"| F28S1
  F28S1 --> F28S2
  F28S2 --> N_END
  F8S3 -->|"Ngoại lệ: Từ chối quyền vị trí"| F29S1
  F29S1 --> F29S2
  F29S2 --> F29S3
  F29S3 --> F29S4
  F29S4 --> N_END
  F8S3 -->|"Ngoại lệ: Từ chối vĩnh viễn quyền vị trí"| F30S1
  F30S1 --> F30S2
  F30S2 --> N_END
  S6 -->|"Ngoại lệ: App vào nền do hộp thoại"| F31S1
  F31S1 --> F31S2
  F31S2 -.->|"Quay lại"| S6
  S4 -->|"Ngoại lệ: Có cuộc gọi đến"| F32S1
  F32S1 --> F32S2
  F32S2 -.->|"Quay lại"| S4
  S4 -->|"Ngoại lệ: Rời ứng dụng khi đang xử lý"| F33S1
  F33S1 --> F33S2
  F33S2 --> N_END
```

**Screen Description**

| Màn | Mô tả màn hình | Giao diện |
|---|---|---|
| Themes | - Màn Install, tab Wallpapers, để xem trước và đặt hình nền của Chủ đề.<br>- Nội dung chính: nút Back, tiêu đề Install, biểu tượng ?, tab Wallpapers, Icons, Widget, khung xem trước hình nền, nút Apply.<br><br>Apply:<br>- User nhấn Apply → hệ thống hiển thị bảng Set As.<br>- Apply → chưa áp dụng; Applied → đã đặt thành công lần gần nhất.<br>- Không khả dụng → nút bị khóa kèm lý do.<br><br>Loading:<br>- Trong thời gian lấy ảnh → hiển thị Loading trong khung xem trước, khóa nút Apply.<br>- Thành công → hiển thị toast "Wallpaper has been set successfully!".<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm Retry; Retry → lấy lại ảnh hình nền.<br><br>Back:<br>- User nhấn Back → quay về màn danh sách Chủ đề. | ![Themes - xem trước Chủ đề với nút Install và Apply](images/FIG-019.png) |
| Themes | - Bảng Set As chọn đích đặt hình nền của Chủ đề.<br>- Nội dung chính: tiêu đề Set As, nút X, danh sách lựa chọn.<br>+ Home screen<br>+ Lock screen<br>+ Both<br><br>Chọn đích:<br>- User nhấn một đích → hệ thống đóng bảng và đặt hình nền lần lượt cho từng màn.<br>- Lock screen bị ẩn khi hệ thống không hỗ trợ; Both chỉ hiển thị khi hỗ trợ cả hai.<br><br>Loading:<br>- Trong thời gian đặt hình nền → hiển thị Loading trên màn Install.<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm Retry; Retry → đặt lại cho đích thất bại.<br><br>Back:<br>- User nhấn X → đóng bảng, giữ hình nền hiện tại. | ![Themes - bảng Set As chọn Home screen, Lock screen, Both](images/FIG-020.png) |
| Themes | - Màn Install, tab Icons, để chọn biểu tượng của Chủ đề và tạo lối tắt.<br>- Nội dung chính: Select All, danh sách dòng biểu tượng, nút đáy.<br>+ Ô chọn<br>+ Biểu tượng mới có biểu tượng bút để chỉnh<br>+ Biểu tượng ứng dụng đích<br>+ Button Apply<br>+ Unlock trên mục bị khóa<br><br>Nút đáy:<br>- Chưa tích biểu tượng nào → nút đáy hiển thị Apply all; User nhấn Apply all → hệ thống mở luồng Áp dụng tất cả Chủ đề (UC-004).<br>- Tích ít nhất một biểu tượng → nút đáy đổi thành Install selected icons ở trạng thái hoạt động.<br>- User nhấn Install selected icons → hệ thống tạo lần lượt lối tắt cho các biểu tượng đã tích.<br>- Bỏ tích toàn bộ → nút đáy trở về Apply all.<br><br>Apply:<br>- User nhấn Apply ở một dòng → hệ thống tạo lối tắt cho riêng dòng đó.<br><br>Loading:<br>- Trong thời gian xử lý → hiển thị Loading, khóa nút.<br>- Thành công → dòng chuyển Applied, hiển thị toast "Shortcut added on home screen.".<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm Retry; Retry → tạo lại lối tắt thất bại.<br><br>Back:<br>- User nhấn Back → quay về màn danh sách Chủ đề. | ![Themes - chi tiết Chủ đề, danh sách biểu tượng với Install selected icons](images/FIG-013.png) |
| Themes | - Màn Install, tab Icons, sau khi áp dụng biểu tượng.<br>- Nội dung chính: toast "Shortcut added on home screen.", dòng đã áp dụng hiển thị Applied, các dòng khác hiển thị Apply, nút Apply all ở đáy khi chưa tích dòng nào.<br><br>Applied:<br>- Dòng Applied → lối tắt đã thêm thành công lần gần nhất.<br>- User nhấn Apply ở dòng khác → hệ thống tạo lối tắt cho dòng đó.<br><br>Apply all:<br>- User nhấn Apply all → hệ thống mở luồng Áp dụng tất cả Chủ đề (UC-004).<br>- Tích ít nhất một dòng → nút đáy đổi thành Install selected icons.<br><br>Back:<br>- User nhấn Back → quay về màn danh sách Chủ đề. | ![Themes - biểu tượng đã áp dụng, thông báo Shortcut added on home screen.](images/FIG-014.png) |
| Themes | - Màn Install, tab Widget, hiển thị các mẫu tiện ích của Chủ đề.<br>- Nội dung chính: lưới ảnh xem trước mẫu tiện ích theo kích thước.<br><br>Chọn mẫu:<br>- User nhấn một mẫu → hệ thống hiển thị bảng Choose Size Widget.<br>- Mẫu không khả dụng → bị làm mờ kèm lý do.<br><br>Loading:<br>- Trong thời gian tải ảnh xem trước → hiển thị khung chờ.<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm Retry; Retry → tải lại danh sách mẫu.<br><br>Back:<br>- User nhấn Back → quay về màn danh sách Chủ đề. | ![Themes - chi tiết Chủ đề với các tab Wallpapers, Icons, Widget](images/FIG-015.png) |
| Themes | - Bảng Choose Size Widget chọn kích thước tiện ích của Chủ đề.<br>- Nội dung chính: tiêu đề Choose Size Widget, nút X, carousel xem trước, nhãn kích thước, chỉ báo trang, nút Add Widget.<br>+ Small 2x2<br>+ Medium 4x2<br>+ Large 4x4<br><br>Add Widget:<br>- User nhấn Add Widget → hệ thống chuẩn bị cấu hình và yêu cầu hệ thống ghim tiện ích.<br>- Kích thước mẫu không hỗ trợ → bị vô hiệu hóa.<br><br>Loading:<br>- Trong thời gian xử lý → hiển thị Loading, khóa nút Add Widget.<br>- Thành công → đóng bảng, hiển thị thông báo thêm tiện ích thành công.<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm Retry; Retry → thêm lại tiện ích.<br><br>Back:<br>- User nhấn X → đóng bảng, không thêm tiện ích. | ![Themes - Choose Size Widget trong chi tiết Chủ đề](images/FIG-016.png) |
| How to install? | - Màn hướng dẫn cài bộ biểu tượng và tiện ích.<br>- Nội dung chính: tab Icons, Widget và 4 bước:<br>+ Choose favorite icon pack.<br>+ Click the "Edit" button to choose the app you want to customize.<br>+ Pick the app you’d like to change the icon for.<br>+ Click "Apply" to install the icon pack.<br><br>Tab:<br>- User nhấn tab Widget → hệ thống hiển thị hướng dẫn thêm tiện ích.<br><br>Back:<br>- User nhấn Back → quay về màn Install, giữ tab đang mở. | ![How to install? - hướng dẫn cài bộ biểu tượng](images/FIG-012.png) |
| no internet | - Màn báo không có kết nối mạng khi tài nguyên cần dùng chưa có trên thiết bị.<br>- Nội dung chính: hình minh họa, tiêu đề Whoops!, dòng thông báo không có kết nối, nút Go setting.<br><br>Go setting:<br>- User nhấn Go setting → hệ thống mở cài đặt mạng của thiết bị.<br>- Có mạng trở lại và người dùng quay lại ứng dụng → hệ thống tải lại tài nguyên.<br><br>Back:<br>- User nhấn Back → quay về màn Install. | ![no internet - Whoops! không có kết nối mạng](images/FIG-070.png) |

### 4.6 UC-006 — Thử lại thành phần chưa hoàn tất

**Mục tiêu**

Áp dụng lại riêng thành phần thất bại, thành công một phần hoặc bị bỏ qua sau luồng Áp dụng tất cả.

**Mô tả**

Cho phép người dùng hoàn tất phần còn lại của Chủ đề mà không chạy lại toàn bộ luồng UC-004.
- Lối vào: nút Thử lại trên màn hình kết quả cạnh thành phần có nhãn Thất bại, Thành công một phần hoặc Đã bỏ qua; gợi ý áp dụng phần còn lại trên màn Install khi lần áp dụng trước chưa hoàn tất.
- Thử lại chạy theo luồng áp dụng từng thành phần (UC-005), chỉ lấy tài nguyên của thành phần đó và chỉ xử lý các mục chưa thành công.
- Sau khi thử lại, nhãn của thành phần trên màn hình kết quả và nút trên màn Install cập nhật theo kết quả mới.

**Tác nhân**

- Người dùng
- Hệ thống

**Điều kiện kích hoạt**

Người dùng nhấn Thử lại ở một thành phần trên màn hình kết quả của luồng Áp dụng tất cả.

**Điều kiện trước**

- Luồng Áp dụng tất cả (UC-004) đã kết thúc với ít nhất một thành phần Thất bại, Thành công một phần hoặc Đã bỏ qua.

**Điều kiện sau**

- Thành công: thành phần chuyển nhãn Thành công, nút trên màn Install chuyển Applied, mục thành công được ghi vào Của tôi.
- Thất bại: nhãn giữ Thất bại kèm lý do, nút Thử lại vẫn hiển thị, trạng thái trước được giữ nguyên.

**Luồng chính**

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Thử lại cạnh thành phần. | 2 | Nút Thử lại hiển thị Loading và bị khóa. | — |
| 3 | — | 4 | Hiển thị Loading cạnh thành phần. | — |
| 5 | — | 6 | Hiển thị bước xác nhận theo loại thành phần. | — |
| 7 | — | 8 | Nhãn chuyển Thành công hoặc Thành công một phần kèm số mục. | — |
| 9 | Nhấn nút đóng. | 10 | Phần vừa thử lại thành công hiển thị Applied. | ![Themes](images/FIG-014.png) |

**Luồng thay thế**

**Biến thể Hình nền: đặt lại**

Rẽ từ: luồng chính – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Hiển thị bảng Set As chỉ với đích chưa đặt thành công. | ![Themes](images/FIG-020.png) |
| 3 | Nhấn đích trong bảng Set As. | 4 | Bảng đóng, hiển thị Loading. | (cùng màn hình trên) |

Quay về: bước 8 của luồng chính

**Biến thể Biểu tượng: xác nhận lối tắt**

Rẽ từ: luồng chính – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Mở lần lượt hộp thoại ghim cho các lối tắt chưa thành công. | — |
| 3 | Nhấn nút thêm trong hộp thoại. | 4 | — | — |

Quay về: bước 8 của luồng chính

**Biến thể Tiện ích: xác nhận tiện ích**

Rẽ từ: luồng chính – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Mở lần lượt hộp thoại ghim cho các tiện ích chưa thành công. | — |
| 3 | Nhấn nút thêm trong hộp thoại. | 4 | — | — |

Quay về: bước 8 của luồng chính

**Xin quyền vị trí thời tiết**

Rẽ từ: Biến thể Tiện ích: xác nhận tiện ích – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Màn giải thích lý do cần vị trí gần đúng kèm nút Tiếp tục và Để sau. | — |
| 3 | Nhấn nút Tiếp tục. | 4 | Màn giải thích đóng. | — |
| 5 | — | 6 | Hộp thoại quyền vị trí hiển thị. | — |

**Cấp quyền vị trí**

Rẽ từ: Xin quyền vị trí thời tiết – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Cho phép. | 2 | Hộp thoại quyền đóng. | — |
| 3 | — | 4 | Lấy vị trí gần đúng và mở hộp thoại ghim tiện ích thời tiết. | — |

Quay về: bước 6 của luồng chính

**Chọn Để sau**

Rẽ từ: Xin quyền vị trí thời tiết – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Để sau. | 2 | Hiển thị ô nhập thành phố thủ công, không mở hộp thoại quyền. | — |
| 3 | Nhập tên thành phố, nhấn Lưu. | 4 | Ô nhập đóng, mở hộp thoại ghim tiện ích thời tiết. | — |

Quay về: bước 6 của luồng chính

**Áp dụng phần còn lại**

Rẽ từ: luồng chính – bước 1

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn thông báo gợi ý. | 2 | Hiển thị Loading cạnh phần chưa hoàn tất. | ![Themes](images/FIG-014.png) |

Quay về: bước 4 của luồng chính

**Đóng bảng Set As**

Rẽ từ: Biến thể Hình nền: đặt lại – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút X. | 2 | Bảng đóng, nhãn Hình nền giữ nguyên, nút Thử lại hoạt động lại. | ![Themes](images/FIG-020.png) |

Quay về: bước 1 của luồng chính

**Nhấn Back tại màn kết quả**

Rẽ từ: luồng chính – bước 1

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Back của thiết bị. | 2 | Đóng màn hình kết quả không hiển thị popup. | — |

Quay về: bước 10 của luồng chính

**Nhấn Thử lại liên tiếp**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn liên tiếp nút Thử lại. | 2 | Nút đang khóa, không tạo yêu cầu trùng. | — |

Quay về: bước 4 của luồng chính

**Luồng ngoại lệ**

**Thành phần không còn khả dụng**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Phát hiện thành phần không còn khả dụng khi kiểm tra lại. | — |
| 3 | — | 4 | Gắn nhãn Không khả dụng kèm lý do và vô hiệu hóa nút Thử lại. | — |

**Mất kết nối khi thử lại**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Mất kết nối khi đang lấy tài nguyên của thành phần. | — |
| 3 | — | 4 | Ẩn Loading, hiển thị thông báo lỗi kèm Retry, giữ nhãn cũ. | — |
| 5 | Nhấn nút Retry. | 6 | Hiển thị Loading, lấy lại tài nguyên. | — |

Quay về: bước 4 của luồng chính

**Loading quá lâu**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Lấy tài nguyên quá 15 giây chưa phản hồi. | — |
| 3 | — | 4 | Ẩn Loading, hiển thị thông báo hết thời gian chờ kèm Retry. | — |
| 5 | Nhấn nút Retry. | 6 | Hiển thị Loading, lấy lại tài nguyên. | — |

Quay về: bước 4 của luồng chính

**Ngoại tuyến thiếu tài nguyên**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Thử lại khi không có mạng và tài nguyên không có trên thiết bị. | — |
| 3 | — | 4 | Hiển thị màn Whoops! báo không có kết nối mạng. | ![no internet](images/FIG-070.png) |
| 5 | Nhấn nút Go setting. | 6 | Mở cài đặt mạng của thiết bị. | (cùng màn hình trên) |

**Hủy hộp thoại xác nhận**

Rẽ từ: luồng chính – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Hủy. | 2 | Tính mục là chưa hoàn tất, giữ các mục đã thêm và giữ nút Thử lại. | — |

Quay về: bước 8 của luồng chính

**Thử lại vẫn thất bại**

Rẽ từ: luồng chính – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Hệ thống không xác nhận thành công mục nào của thành phần. | — |
| 3 | — | 4 | Giữ nhãn Thất bại kèm lý do ngắn, giữ trạng thái trước và nút Thử lại. | — |

Quay về: bước 8 của luồng chính

**Từ chối quyền vị trí**

Rẽ từ: Xin quyền vị trí thời tiết – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Từ chối. | 2 | Hộp thoại đóng, hiển thị ô nhập thành phố thủ công. | — |
| 3 | Nhập tên thành phố, nhấn Lưu. | 4 | Ô nhập đóng, mở hộp thoại ghim tiện ích thời tiết. | — |

Quay về: bước 6 của luồng chính

**Từ chối vĩnh viễn quyền vị trí**

Rẽ từ: Biến thể Tiện ích: xác nhận tiện ích – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Đến lượt tiện ích thời tiết khi quyền vị trí đã bị từ chối vĩnh viễn và chưa có thành phố. | — |
| 3 | — | 4 | Hướng dẫn, nút Mở cài đặt và ô nhập thành phố. | — |
| 5 | Nhập tên thành phố, nhấn Lưu. | 6 | Ô nhập đóng, mở hộp thoại ghim tiện ích thời tiết. | — |

Quay về: bước 6 của luồng chính

**App vào nền khi thử lại**

Rẽ từ: luồng chính – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ứng dụng vào nền do hộp thoại hệ thống hoặc cuộc gọi đến. | — |
| 3 | — | 4 | Tiếp tục tại bước hiện tại khi người dùng quay lại. | — |

Quay về: bước 6 của luồng chính

**Rời ứng dụng khi thử lại**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Người dùng đóng ứng dụng khi đang thử lại. | — |
| 3 | — | 4 | Giữ mục đã được xác nhận, xóa tài nguyên tải dở; lần mở lại màn Install hiển thị gợi ý áp dụng phần còn lại. | — |

**Quy tắc nghiệp vụ**

- Nút Thử lại chỉ hiển thị với thành phần có nhãn Thất bại, Thành công một phần hoặc Đã bỏ qua.
- Khi nhấn Thử lại thì chỉ áp dụng riêng thành phần đó theo luồng từng thành phần, không chạy lại toàn bộ Chủ đề.
- Khi thử lại thành phần Thành công một phần thì chỉ xử lý các mục chưa thành công.
- Khi thử lại Hình nền đã đặt được một đích thì chỉ đặt lại cho đích còn lại.
- Nếu thử lại có ít nhất một mục thành công thì phần đó chuyển Applied trên màn Install.
- Nếu thử lại không có mục nào thành công thì giữ nhãn Thất bại và giữ nguyên trạng thái trước.
- Khi một mục thử lại được hệ thống xác nhận thì ghi vào Của tôi; mục đã có thì chỉ cập nhật thời điểm áp dụng, không tạo mục trùng.
- Nếu thành phần không còn khả dụng khi kiểm tra lại thì nút Thử lại bị vô hiệu hóa kèm lý do.
- Quảng cáo không hiển thị trên màn hình kết quả trong khi đang thử lại.
- Tiện ích thời tiết khi chưa có vị trí và thành phố dùng chung màn giải thích quyền vị trí có nút Tiếp tục và Để sau: Tiếp tục mở hộp thoại quyền; Để sau chuyển sang nhập thành phố thủ công.
- Cấp quyền vị trí dùng vị trí gần đúng; Từ chối chuyển sang nhập thành phố thủ công; Từ chối vĩnh viễn hiển thị hướng dẫn kèm nút Mở cài đặt và ô nhập thành phố, không hỏi lại quyền.

**Yêu cầu phi chức năng**

- Thử lại hiển thị Loading cạnh thành phần trong thời gian xử lý và khóa nút Thử lại.
- Lấy tài nguyên quá 15 giây chưa phản hồi thì coi là hết thời gian chờ và hiển thị lỗi kèm Retry.
- Màn hình kết quả giữ nguyên nhãn của các thành phần khác khi một thành phần đang thử lại, kể cả khi ứng dụng vào nền hoặc xoay màn hình.
- Ghi sự kiện phân tích thử lại kèm thành phần, nguồn Chủ đề và kết quả số mục thành công, thất bại.

**Kiểm tra dữ liệu (Validation)**

- Thành phần thử lại phải có nhãn Thất bại, Thành công một phần hoặc Đã bỏ qua.
- Thành phần phải khả dụng tại thời điểm kiểm tra lại.
- Dung lượng trống phải đủ cho tài nguyên của các mục cần thử lại.
- Ứng dụng đích của lối tắt phải còn được cài; tên hiển thị không rỗng sau khi bỏ khoảng trắng.
- Đích hình nền thử lại phải thuộc tập đích thiết bị hỗ trợ.
- Tên thành phố nhập thủ công không rỗng sau khi bỏ khoảng trắng hai đầu.

**API/Dữ liệu**

| Tên | Đầu vào | Đầu ra | Tích hợp |
|---|---|---|---|
| Lấy tài nguyên mục chưa thành công | Mã Chủ đề, loại thành phần, mã các mục chưa thành công. | Tài nguyên của các mục cần thử lại, trạng thái khả dụng. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Cập nhật Của tôi | Loại mục, mã mục, tên Chủ đề, cách áp dụng, thời điểm áp dụng, đích hình nền. | Mục mới hoặc mục được cập nhật thời điểm trong Của tôi. | Lưu trên máy |

**Sơ đồ luồng người dùng**

FIG-077 — Sơ đồ luồng người dùng (hệ thống tự vẽ từ use case)

![Sơ đồ luồng người dùng (hệ thống tự vẽ từ use case)](images/FIG-077.png)

```mermaid
flowchart TD
  N_START(("Bắt đầu"))
  S1(["Nhấn Thử lại"])
  S2["Kiểm tra và lấy tài nguyên"]
  S3["Hiển thị bước xác nhận"]
  S4["Cập nhật nhãn kết quả"]
  S5(["Đóng màn hình kết quả"])
  S6["Về màn Install"]
  N_END(("Kết thúc"))
  F1S1["Hiển thị bảng Set As"]
  F1S2(["Chọn đích hình nền"])
  F2S1["Mở hộp thoại ghim lối tắt"]
  F2S2(["Xác nhận lối tắt"])
  F3S1["Mở hộp thoại ghim tiện ích"]
  F3S2(["Xác nhận tiện ích"])
  F4S1["Hiện màn giải thích quyền"]
  F4S2(["Nhấn Tiếp tục"])
  F4S3["Mở hộp thoại quyền vị trí"]
  F5S1(["Cho phép vị trí"])
  F5S2["Tiếp tục ghim tiện ích"]
  F6S1(["Nhấn Để sau"])
  F6S2(["Nhập thành phố"])
  F7S1(["Nhấn gợi ý phần còn lại"])
  F8S1(["Đóng bảng Set As"])
  F9S1(["Nhấn Back"])
  F9S2["Đóng màn kết quả"]
  F10S1(["Nhấn Thử lại liên tiếp"])
  F11S1["Phát hiện không khả dụng"]
  F11S2["Khóa Thử lại kèm lý do"]
  F12S1["Mất kết nối khi tải"]
  F12S2["Hiển thị lỗi kèm Retry"]
  F12S3(["Nhấn Retry"])
  F13S1["Hết thời gian chờ"]
  F13S2["Hiển thị lỗi kèm Retry"]
  F13S3(["Nhấn Retry"])
  F14S1["Ngoại tuyến thiếu tài nguyên"]
  F14S2["Hiển thị màn no internet"]
  F14S3(["Nhấn Go setting"])
  F15S1(["Nhấn Hủy"])
  F15S2["Giữ mục chưa hoàn tất"]
  F16S1["Thử lại thất bại"]
  F16S2["Giữ nhãn Thất bại"]
  F17S1(["Từ chối quyền"])
  F17S2(["Nhập thành phố"])
  F18S1["Quyền bị từ chối vĩnh viễn"]
  F18S2["Hiện hướng dẫn mở Cài đặt"]
  F18S3(["Nhập thành phố"])
  F19S1["App vào nền"]
  F19S2["Tiếp tục bước hiện tại"]
  F20S1["Rời ứng dụng"]
  F20S2["Giữ mục đã xác nhận"]
  N_START --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> S6
  S6 --> N_END
  S3 -->|"Thay thế: Biến thể Hình nền: đặt lại"| F1S1
  F1S1 --> F1S2
  F1S2 -.->|"Quay lại"| S4
  S3 -->|"Thay thế: Biến thể Biểu tượng: xác nhận lối tắt"| F2S1
  F2S1 --> F2S2
  F2S2 -.->|"Quay lại"| S4
  S3 -->|"Thay thế: Biến thể Tiện ích: xác nhận tiện ích"| F3S1
  F3S1 --> F3S2
  F3S2 -.->|"Quay lại"| S4
  F3S1 -->|"Thay thế: Xin quyền vị trí thời tiết"| F4S1
  F4S1 --> F4S2
  F4S2 --> F4S3
  F4S3 -->|"Thay thế: Cấp quyền vị trí"| F5S1
  F5S1 --> F5S2
  F5S2 -.->|"Quay lại"| S3
  F4S1 -->|"Thay thế: Chọn Để sau"| F6S1
  F6S1 --> F6S2
  F6S2 -.->|"Quay lại"| S3
  S1 -->|"Thay thế: Áp dụng phần còn lại"| F7S1
  F7S1 -.->|"Quay lại"| S2
  F1S1 -->|"Thay thế: Đóng bảng Set As"| F8S1
  F8S1 -.->|"Quay lại"| S1
  S1 -->|"Thay thế: Nhấn Back tại màn kết quả"| F9S1
  F9S1 --> F9S2
  F9S2 -.->|"Quay lại"| S6
  S2 -->|"Thay thế: Nhấn Thử lại liên tiếp"| F10S1
  F10S1 -.->|"Quay lại"| S2
  S2 -->|"Ngoại lệ: Thành phần không còn khả dụng"| F11S1
  F11S1 --> F11S2
  F11S2 --> N_END
  S2 -->|"Ngoại lệ: Mất kết nối khi thử lại"| F12S1
  F12S1 --> F12S2
  F12S2 --> F12S3
  F12S3 -.->|"Quay lại"| S2
  S2 -->|"Ngoại lệ: Loading quá lâu"| F13S1
  F13S1 --> F13S2
  F13S2 --> F13S3
  F13S3 -.->|"Quay lại"| S2
  S2 -->|"Ngoại lệ: Ngoại tuyến thiếu tài nguyên"| F14S1
  F14S1 --> F14S2
  F14S2 --> F14S3
  F14S3 --> N_END
  S3 -->|"Ngoại lệ: Hủy hộp thoại xác nhận"| F15S1
  F15S1 --> F15S2
  F15S2 -.->|"Quay lại"| S4
  S3 -->|"Ngoại lệ: Thử lại vẫn thất bại"| F16S1
  F16S1 --> F16S2
  F16S2 -.->|"Quay lại"| S4
  F4S3 -->|"Ngoại lệ: Từ chối quyền vị trí"| F17S1
  F17S1 --> F17S2
  F17S2 -.->|"Quay lại"| S3
  F3S1 -->|"Ngoại lệ: Từ chối vĩnh viễn quyền vị trí"| F18S1
  F18S1 --> F18S2
  F18S2 --> F18S3
  F18S3 -.->|"Quay lại"| S3
  S3 -->|"Ngoại lệ: App vào nền khi thử lại"| F19S1
  F19S1 --> F19S2
  F19S2 -.->|"Quay lại"| S3
  S2 -->|"Ngoại lệ: Rời ứng dụng khi thử lại"| F20S1
  F20S1 --> F20S2
  F20S2 --> N_END
```

**Screen Description**

| Màn | Mô tả màn hình | Giao diện |
|---|---|---|
| Themes | - Bảng Set As khi thử lại Hình nền, chỉ hiển thị đích chưa đặt thành công.<br>- Nội dung chính: tiêu đề Set As, nút X, danh sách lựa chọn.<br>+ Home screen<br>+ Lock screen<br>+ Both<br><br>Chọn đích:<br>- User nhấn đích → hệ thống đặt lại hình nền cho đích đó.<br><br>Loading:<br>- Trong thời gian xử lý → hiển thị Loading cạnh thành phần Hình nền.<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm Retry; Retry → đặt lại.<br><br>Back:<br>- User nhấn X → đóng bảng, giữ nhãn Hình nền. | ![Themes - bảng Set As chọn Home screen, Lock screen, Both](images/FIG-020.png) |
| Themes | - Màn Install sau khi đóng màn hình kết quả, hiển thị trạng thái thực tế của từng phần.<br>- Nội dung chính: dòng Applied cho mục đã thành công, Apply cho mục chưa áp dụng, toast "Shortcut added on home screen.", nút Apply all.<br><br>Gợi ý phần còn lại:<br>- Lần áp dụng trước chưa hoàn tất → hiển thị thông báo kèm gợi ý áp dụng phần còn lại.<br>- User nhấn gợi ý → hệ thống thử lại các phần chưa hoàn tất.<br><br>Back:<br>- User nhấn Back → quay về màn danh sách Chủ đề. | ![Themes - biểu tượng đã áp dụng, thông báo Shortcut added on home screen.](images/FIG-014.png) |
| no internet | - Màn báo không có kết nối mạng khi thử lại mà tài nguyên chưa có trên thiết bị.<br>- Nội dung chính: tiêu đề Whoops!, dòng thông báo không có kết nối, nút Go setting.<br><br>Go setting:<br>- User nhấn Go setting → hệ thống mở cài đặt mạng của thiết bị.<br><br>Back:<br>- User nhấn Back → quay về màn hình kết quả, giữ nhãn cũ. | ![no internet - Whoops! không có kết nối mạng](images/FIG-070.png) |

### 4.7 UC-007 — Đặt hình nền từ thư viện

**Mục tiêu**

Chọn hình nền từ thư viện độc lập, xem trước và đặt cho Màn hình chính, Màn hình khóa hoặc Cả hai.

**Mô tả**

Cho phép người dùng chọn và đặt hình nền tĩnh riêng lẻ từ thư viện Hình nền độc lập, không phụ thuộc Chủ đề; thư viện có nhiều mẫu hơn các hình nền tuyển chọn trong Chủ đề. Luồng đặt hình nền này dùng chung khi áp dụng phần Hình nền của một Chủ đề (UC-004, UC-005).
Dữ liệu hiển thị:
- Thanh Category: danh mục hình nền do máy chủ cung cấp.
- Lưới hình nền: ảnh thu nhỏ của từng hình nền trong danh mục đang chọn.
- Màn xem trước: ảnh đầy đủ của hình nền đã chọn dạng carousel, xem trước toàn màn hình trên giao diện màn hình khóa.
- Bảng Set As: Home screen, Lock screen, Both (chỉ hiện đích thiết bị hỗ trợ).
- Màn Wallpaper Set!: thông báo thành công, nút Discover more, khối Top Themes For You.
Ví dụ: người dùng chọn một Category, nhấn một hình nền, nhấn Set Wallpaper, chọn Both → hình nền được đặt cho cả Màn hình chính và Màn hình khóa, nhóm Hình nền của Của tôi có mục mới kèm đích Cả hai.

**Tác nhân**

- Người dùng

**Điều kiện kích hoạt**

Người dùng nhấn Wallpaper ở màn Home.

**Điều kiện trước**

- Ứng dụng đã qua Splash và đang ở màn Home.
- Thiết bị chạy Android 8.0 trở lên.

**Điều kiện sau**

- Thành công: hình nền được đặt cho ít nhất một đích, mục được ghi vào nhóm Hình nền của Của tôi kèm đích thực tế và thời điểm áp dụng.
- Thất bại: hình nền hiện tại của thiết bị giữ nguyên, Của tôi không thay đổi, không lưu tài nguyên dở dang.

**Luồng chính**

FIG-090 — Minh hoạ luồng Đặt hình nền từ thư viện

![Minh hoạ luồng Đặt hình nền từ thư viện](images/FIG-090.png)

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn lối vào Wallpaper trên màn Home. | 2 | Chuyển sang màn Wallpaper. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Thanh Category và lưới ảnh thu nhỏ; mỗi ô hiển thị Loading đến khi ảnh tải xong. | ![Wallpaper](images/FIG-024.png) |
| 5 | Nhấn một Category trên thanh cuộn ngang. | 6 | Category được tô hồng, lưới hiển thị hình nền của danh mục đó. | (cùng màn hình trên) |
| 7 | Nhấn một ô hình nền. | 8 | Mở màn xem trước hình nền. | (cùng màn hình trên) |
| 9 | — | 10 | Hình nền đã chọn ở giữa carousel, nút Preview và Set Wallpaper; Set Wallpaper active khi ảnh đầy đủ tải xong. | ![Wallpaper - xem trước](images/FIG-025.png) |
| 11 | Nhấn nút Set Wallpaper. | 12 | Mở bảng Set As. | (cùng màn hình trên) |
| 13 | — | 14 | Bảng Set As với Home screen, Lock screen, Both và nút đóng X. | ![Set As](images/FIG-027.png) |
| 15 | Nhấn Home screen, Lock screen hay Both. | 16 | Bảng Set As đóng, bắt đầu xử lý. | (cùng màn hình trên) |
| 17 | — | 18 | Lớp phủ Processing..., các nút bị khóa. | ![Wallpaper - Processing](images/FIG-028.png) |
| 19 | — | 20 | Thông báo Wallpaper Set!, nút Discover more, khối Top Themes For You. | ![Wallpaper Set!](images/FIG-029.png) |

**Luồng thay thế**

**Xem trước toàn màn hình**

Rẽ từ: luồng chính – bước 10

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Preview góc trên phải. | 2 | Mở xem trước toàn màn hình. | ![Wallpaper - xem trước](images/FIG-025.png) |
| 3 | — | 4 | Hình nền toàn màn hình kèm ngày, giờ mô phỏng và nút X. | ![Wallpaper - xem trước màn hình khóa](images/FIG-026.png) |
| 5 | Nhấn nút X góc trên trái. | 6 | Quay lại màn xem trước, giữ hình nền đang chọn. | (cùng màn hình trên) |

Quay về: bước 10 của luồng chính

**Vuốt sang hình nền khác**

Rẽ từ: luồng chính – bước 10

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Vuốt ngang trên carousel. | 2 | Hình nền liền kề chuyển vào giữa, tải ảnh đầy đủ của hình đó. | ![Wallpaper - xem trước](images/FIG-025.png) |

Quay về: bước 10 của luồng chính

**Đóng bảng Set As**

Rẽ từ: luồng chính – bước 14

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút X của bảng. | 2 | Bảng đóng, giữ màn xem trước, hình nền thiết bị không đổi. | ![Set As](images/FIG-027.png) |

Quay về: bước 10 của luồng chính

**Nhấn Discover more**

Rẽ từ: luồng chính – bước 20

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Discover more. | 2 | Quay về màn Home. | ![Wallpaper Set!](images/FIG-029.png) |

Quay về: bước 1 của luồng chính

**Mở Chủ đề gợi ý**

Rẽ từ: luồng chính – bước 20

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn một thẻ Chủ đề. | 2 | Mở chi tiết Chủ đề theo UC-003. | ![Wallpaper Set!](images/FIG-029.png) |

**Back tại màn Wallpaper**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Quay về màn Home, không hiển thị popup. | ![Wallpaper](images/FIG-024.png) |

Quay về: bước 1 của luồng chính

**Back tại màn xem trước**

Rẽ từ: luồng chính – bước 10

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Quay về màn Wallpaper, giữ Category và vị trí cuộn. | ![Wallpaper - xem trước](images/FIG-025.png) |

Quay về: bước 4 của luồng chính

**Back tại màn Wallpaper Set!**

Rẽ từ: luồng chính – bước 20

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back của thiết bị. | 2 | Quay về màn Wallpaper, giữ Category đang chọn. | ![Wallpaper Set!](images/FIG-029.png) |

Quay về: bước 4 của luồng chính

**Cuộn tải thêm hình nền**

Rẽ từ: luồng chính – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Vuốt lên tới cuối lưới. | 2 | Hiển thị Loading ở cuối lưới rồi nối thêm trang hình nền kế tiếp. | ![Wallpaper](images/FIG-024.png) |

Quay về: bước 5 của luồng chính

**Rời ứng dụng khi đang xử lý**

Rẽ từ: luồng chính – bước 18

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Home của thiết bị. | 2 | Ứng dụng vào nền. | ![Wallpaper - Processing](images/FIG-028.png) |
| 3 | — | 4 | Chỉ ghi Của tôi cho đích đã được hệ thống xác nhận; đích chưa có xác nhận tính là thất bại. | — |
| 5 | Mở ứng dụng từ danh sách gần đây. | 6 | Hiển thị Wallpaper Set! khi có đích thành công, ngược lại hiển thị màn xem trước kèm thông báo lỗi và Retry. | ![Wallpaper Set!](images/FIG-029.png) |

**Có cuộc gọi đến khi xem trước**

Rẽ từ: luồng chính – bước 10

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Kết thúc cuộc gọi và mở lại ứng dụng. | 2 | Màn xem trước giữ nguyên hình nền đang chọn. | ![Wallpaper - xem trước](images/FIG-025.png) |

Quay về: bước 10 của luồng chính

**Nhấn Set Wallpaper liên tiếp**

Rẽ từ: luồng chính – bước 11

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nhanh nhiều lần nút Set Wallpaper. | 2 | Chỉ mở một bảng Set As, các lần nhấn sau bị bỏ qua. | ![Wallpaper - xem trước](images/FIG-025.png) |

Quay về: bước 14 của luồng chính

**Luồng ngoại lệ**

**Mất kết nối khi tải thư viện**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ẩn Loading. | ![Wallpaper](images/FIG-024.png) |
| 3 | — | 4 | Màn Whoops! với thông báo mất kết nối. | ![no internet](images/FIG-070.png) |
| 5 | Nhấn Retry. | 6 | Tải lại thư viện Wallpaper. | (cùng màn hình trên) |

Quay về: bước 4 của luồng chính

**Lỗi API khi tải thư viện**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ẩn Loading, hiển thị thông báo lỗi kèm Retry. | ![Wallpaper](images/FIG-024.png) |
| 3 | Nhấn Retry. | 4 | Gọi lại danh sách, hiển thị Loading. | (cùng màn hình trên) |

Quay về: bước 4 của luồng chính

**Tải thư viện quá lâu**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ẩn Loading, hiển thị thông báo hết thời gian chờ kèm Retry. | ![Wallpaper](images/FIG-024.png) |
| 3 | Nhấn Retry. | 4 | Gọi lại danh sách. | (cùng màn hình trên) |

Quay về: bước 4 của luồng chính

**Danh mục hình nền rỗng**

Rẽ từ: luồng chính – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Category. | 2 | Hiển thị thông báo chưa có nội dung kèm nút xem tất cả. | ![Wallpaper](images/FIG-024.png) |
| 3 | Nhấn nút xem tất cả. | 4 | Hiển thị toàn bộ hình nền không lọc danh mục. | (cùng màn hình trên) |

Quay về: bước 4 của luồng chính

**Lỗi tải ảnh xem trước**

Rẽ từ: luồng chính – bước 7

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ẩn Loading, Set Wallpaper bị khóa, hiển thị thông báo lỗi kèm Retry. | ![Wallpaper - xem trước](images/FIG-025.png) |
| 3 | Nhấn Retry. | 4 | Tải lại ảnh đầy đủ. | (cùng màn hình trên) |

Quay về: bước 10 của luồng chính

**Ảnh chưa có khi ngoại tuyến**

Rẽ từ: luồng chính – bước 7

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn ô hình nền. | 2 | Hiển thị thông báo yêu cầu kết nối mạng, giữ ở màn Wallpaper. | ![Wallpaper](images/FIG-024.png) |

Quay về: bước 4 của luồng chính

**Thiết bị chặn đặt hình nền**

Rẽ từ: luồng chính – bước 10

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Set Wallpaper bị vô hiệu hóa kèm lý do. | ![Wallpaper - xem trước](images/FIG-025.png) |

**Đặt hình nền thất bại**

Rẽ từ: luồng chính – bước 18

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ẩn Processing..., giữ hình nền hiện tại, hiển thị lỗi kèm Retry. | ![Wallpaper - Processing](images/FIG-028.png) |
| 3 | Nhấn Retry. | 4 | Đặt lại hình nền cho đích đã chọn. | ![Wallpaper - xem trước](images/FIG-025.png) |

Quay về: bước 18 của luồng chính

**Chỉ đặt được một màn hình**

Rẽ từ: luồng chính – bước 18

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ẩn Processing... | ![Wallpaper - Processing](images/FIG-028.png) |
| 3 | — | 4 | Thông báo kết quả từng màn hình, nút Retry. | ![Wallpaper - xem trước](images/FIG-025.png) |

**Không đủ bộ nhớ khi đặt**

Rẽ từ: luồng chính – bước 18

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ẩn Processing..., hiển thị lỗi không đủ dung lượng, hình nền hiện tại không đổi. | ![Wallpaper - Processing](images/FIG-028.png) |

Quay về: bước 10 của luồng chính

**Quy tắc nghiệp vụ**

- Category đầu tiên mặc định ở trạng thái được chọn khi mở màn Wallpaper.
- Nút Set Wallpaper mặc định ở trạng thái deactive; khi ảnh đầy đủ của hình nền đang xem tải xong thì chuyển sang active.
- Nếu thiết bị hoặc chính sách quản trị chặn đặt hình nền thì Set Wallpaper bị vô hiệu hóa kèm lý do.
- Nếu hệ thống không hỗ trợ đặt hình nền màn hình khóa riêng thì Lock screen và Both bị ẩn khỏi bảng Set As.
- Khi chọn Both thì hệ thống đặt lần lượt Màn hình chính rồi Màn hình khóa và ghi nhận kết quả riêng cho từng màn hình.
- Khi hệ thống xác nhận đã đặt cho ít nhất một đích thì lượt áp dụng thành công và ghi mục vào nhóm Hình nền của Của tôi kèm đích thực tế, nguồn thư viện và thời điểm áp dụng.
- Nếu áp dụng lại hình nền đã có trong Của tôi thì cập nhật thời điểm áp dụng gần nhất, không tạo mục trùng.
- Nếu không đích nào được đặt thành công thì giữ hình nền hiện tại, không ghi Của tôi và không lưu tài nguyên dở dang.
- Chỉ thay hình nền thiết bị khi người dùng chọn đích trong bảng Set As.
- Ảnh được cắt theo tỷ lệ màn hình thiết bị, không bị méo.
- Danh sách chỉ dùng ảnh thu nhỏ; ảnh đầy đủ chỉ được lấy khi người dùng xem trước hoặc áp dụng.
- Danh mục và hình nền được cập nhật từ máy chủ, chỉ gồm nội dung đã được xác nhận quyền sử dụng.
- Khi ngoại tuyến thì chỉ đặt được hình nền đã có ảnh đầy đủ trong bộ nhớ đệm.

**Yêu cầu phi chức năng**

- Lưới hình nền dùng ảnh thu nhỏ, hiển thị khung chờ Loading đến khi ảnh tải xong.
- Yêu cầu tải thư viện và ảnh đầy đủ quá 15 giây được coi là hết thời gian chờ, hiển thị thông báo kèm Retry.
- Đặt hình nền hiển thị Processing... và khóa nút trong suốt thời gian xử lý để chặn thao tác lặp.
- Mất mạng khi tải dữ liệu: hiển thị màn no internet kèm Retry và Go setting; ngoại tuyến có bộ nhớ đệm thì hiển thị dữ liệu bộ nhớ đệm gần nhất.
- Quay lại từ màn xem trước giữ Category đang chọn và vị trí cuộn; ứng dụng vào nền rồi mở lại giữ nguyên hình nền đang xem.
- Mọi kết nối tới máy chủ dùng HTTPS.
- Nút và vùng chạm tối thiểu 48 x 48 dp, có nhãn cho trình đọc màn hình.
- Kiểm thử luồng đặt hình nền trên trình khởi chạy mặc định của Google Pixel, Samsung, Xiaomi, OPPO; trường hợp hãng ghi đè hình nền màn hình khóa được giải thích trong phần trợ giúp.
- Ghi nhận phân tích sử dụng khi xem trước và khi áp dụng hình nền kèm nguồn thư viện, đích và kết quả.

**Kiểm tra dữ liệu (Validation)**

- Ảnh đầy đủ phải tải xong và đọc được trước khi cho phép nhấn Set Wallpaper.
- Đích được chọn phải thuộc tập đích thiết bị hỗ trợ.
- Dung lượng trống của thiết bị phải đủ cho ảnh đã cắt trước khi đặt hình nền.
- Hình nền phải còn trên máy chủ và còn quyền sử dụng tại thời điểm áp dụng.

**API/Dữ liệu**

| Tên | Đầu vào | Đầu ra | Tích hợp |
|---|---|---|---|
| Lấy danh mục Hình nền | Ngôn ngữ giao diện. | Danh sách Category: mã, tên, thứ tự. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Lấy danh sách hình nền theo danh mục | Mã Category, số trang, kích thước trang. | Danh sách hình nền: mã, đường dẫn ảnh thu nhỏ, cờ còn trang kế tiếp. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Lấy ảnh đầy đủ của hình nền | Mã hình nền, độ phân giải màn hình thiết bị. | Đường dẫn ảnh đầy đủ, trạng thái khả dụng của hình nền. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Đặt hình nền thiết bị | Ảnh đã cắt theo tỷ lệ màn hình, đích Home screen, Lock screen, Both. | Kết quả thành công hay thất bại của từng đích. | Lưu trên máy |
| Ghi mục Của tôi | Mã hình nền, nguồn thư viện, đích thực tế đã đặt, thời điểm áp dụng. | Mục mới hay mục được cập nhật thời điểm trong nhóm Hình nền. | Lưu trên máy |

**Sơ đồ luồng người dùng**

FIG-005 — Luồng Hình nền: duyệt thư viện, xem trước và đặt hình nền

![Luồng Hình nền: duyệt thư viện, xem trước và đặt hình nền](images/FIG-005.png)

```mermaid
flowchart TD
  N_START(("Bắt đầu"))
  S1(["Nhấn Wallpaper ở Home"])
  S2["Hiển thị thư viện Wallpaper"]
  S3(["Chọn Category"])
  S4(["Chọn hình nền"])
  S5["Hiển thị xem trước hình nền"]
  S6(["Nhấn Set Wallpaper"])
  S7["Hiển thị bảng Set As"]
  S8(["Chọn đích đặt hình nền"])
  S9["Đặt hình nền cho đích"]
  S10["Hiển thị Wallpaper Set!"]
  N_END(("Kết thúc"))
  F1S1(["Nhấn Preview"])
  F1S2["Hiển thị xem trước màn khóa"]
  F1S3(["Đóng xem trước"])
  F2S1(["Vuốt carousel"])
  F3S1(["Đóng bảng Set As"])
  F4S1(["Nhấn Discover more"])
  F5S1(["Chọn Chủ đề gợi ý"])
  F6S1(["Nhấn Back"])
  F7S1(["Nhấn Back"])
  F8S1(["Nhấn Back"])
  F9S1(["Cuộn tới cuối lưới"])
  F10S1(["Rời ứng dụng giữa chừng"])
  F10S2["Ghi nhận đích đã xác nhận"]
  F10S3(["Mở lại ứng dụng"])
  F11S1(["Quay lại sau cuộc gọi"])
  F12S1(["Nhấn nút liên tiếp"])
  F13S1["Mất kết nối khi tải"]
  F13S2["Hiển thị màn no internet"]
  F13S3(["Nhấn Retry"])
  F14S1["API trả lỗi"]
  F14S2(["Nhấn Retry"])
  F15S1["Hết thời gian chờ"]
  F15S2(["Nhấn Retry"])
  F16S1(["Chọn Category rỗng"])
  F16S2(["Nhấn xem tất cả"])
  F17S1["Mất kết nối khi tải ảnh"]
  F17S2(["Nhấn Retry"])
  F18S1(["Chọn hình nền khi ngoại tuyến"])
  F19S1["Phát hiện bị chặn"]
  F20S1["Đặt hình nền thất bại"]
  F20S2(["Nhấn Retry"])
  F21S1["Thành công một phần"]
  F21S2["Báo kết quả từng màn"]
  F22S1["Không đủ bộ nhớ"]
  N_START --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> S6
  S6 --> S7
  S7 --> S8
  S8 --> S9
  S9 --> S10
  S10 --> N_END
  S5 -->|"Thay thế: Xem trước toàn màn hình"| F1S1
  F1S1 --> F1S2
  F1S2 --> F1S3
  F1S3 -.->|"Quay lại"| S5
  S5 -->|"Thay thế: Vuốt sang hình nền khác"| F2S1
  F2S1 -.->|"Quay lại"| S5
  S7 -->|"Thay thế: Đóng bảng Set As"| F3S1
  F3S1 -.->|"Quay lại"| S5
  S10 -->|"Thay thế: Nhấn Discover more"| F4S1
  F4S1 -.->|"Quay lại"| S1
  S10 -->|"Thay thế: Mở Chủ đề gợi ý"| F5S1
  F5S1 --> N_END
  S2 -->|"Thay thế: Back tại màn Wallpaper"| F6S1
  F6S1 -.->|"Quay lại"| S1
  S5 -->|"Thay thế: Back tại màn xem trước"| F7S1
  F7S1 -.->|"Quay lại"| S2
  S10 -->|"Thay thế: Back tại màn Wallpaper Set!"| F8S1
  F8S1 -.->|"Quay lại"| S2
  S3 -->|"Thay thế: Cuộn tải thêm hình nền"| F9S1
  F9S1 -.->|"Quay lại"| S3
  S9 -->|"Thay thế: Rời ứng dụng khi đang xử lý"| F10S1
  F10S1 --> F10S2
  F10S2 --> F10S3
  F10S3 --> N_END
  S5 -->|"Thay thế: Có cuộc gọi đến khi xem trước"| F11S1
  F11S1 -.->|"Quay lại"| S5
  S6 -->|"Thay thế: Nhấn Set Wallpaper liên tiếp"| F12S1
  F12S1 -.->|"Quay lại"| S7
  S2 -->|"Ngoại lệ: Mất kết nối khi tải thư viện"| F13S1
  F13S1 --> F13S2
  F13S2 --> F13S3
  F13S3 -.->|"Quay lại"| S2
  S2 -->|"Ngoại lệ: Lỗi API khi tải thư viện"| F14S1
  F14S1 --> F14S2
  F14S2 -.->|"Quay lại"| S2
  S2 -->|"Ngoại lệ: Tải thư viện quá lâu"| F15S1
  F15S1 --> F15S2
  F15S2 -.->|"Quay lại"| S2
  S3 -->|"Ngoại lệ: Danh mục hình nền rỗng"| F16S1
  F16S1 --> F16S2
  F16S2 -.->|"Quay lại"| S2
  S4 -->|"Ngoại lệ: Lỗi tải ảnh xem trước"| F17S1
  F17S1 --> F17S2
  F17S2 -.->|"Quay lại"| S5
  S4 -->|"Ngoại lệ: Ảnh chưa có khi ngoại tuyến"| F18S1
  F18S1 -.->|"Quay lại"| S2
  S5 -->|"Ngoại lệ: Thiết bị chặn đặt hình nền"| F19S1
  F19S1 --> N_END
  S9 -->|"Ngoại lệ: Đặt hình nền thất bại"| F20S1
  F20S1 --> F20S2
  F20S2 -.->|"Quay lại"| S9
  S9 -->|"Ngoại lệ: Chỉ đặt được một màn hình"| F21S1
  F21S1 --> F21S2
  F21S2 --> N_END
  S9 -->|"Ngoại lệ: Không đủ bộ nhớ khi đặt"| F22S1
  F22S1 -.->|"Quay lại"| S5
```

**Screen Description**

| Màn | Mô tả màn hình | Giao diện |
|---|---|---|
| Home | - Màn Home là điểm vào các thư viện của ứng dụng.<br>- Nội dung liên quan: lối vào Wallpaper cùng Get Theme, Icons Set, DIY Icons, Widgets.<br><br>Wallpaper:<br>- User nhấn Wallpaper → hệ thống mở màn Wallpaper. | ![Home - màn hình chính với Get Theme, Icons Set, DIY Icons, Widgets, Wallpaper](images/FIG-044.png) |
| Wallpaper | - Màn Wallpaper hiển thị thư viện Hình nền độc lập theo danh mục để người dùng chọn hình nền.<br>- Nội dung chính: tiêu đề Wallpaper, nút Back, thanh Category cuộn ngang (Category đang chọn tô hồng), lưới 3 cột ảnh thu nhỏ hình nền.<br><br>Category:<br>- User nhấn một Category → hệ thống tải và hiển thị hình nền của danh mục đó.<br>- Category đầu tiên mặc định được chọn.<br><br>Hình nền:<br>- User nhấn một ô hình nền → mở màn xem trước.<br>- Cuộn tới cuối lưới → tải thêm trang kế tiếp.<br><br>Loading:<br>- Trong thời gian tải → mỗi ô hiển thị biểu tượng Loading.<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm Retry; Retry → gọi lại danh sách.<br>- Mất kết nối và chưa có bộ nhớ đệm → chuyển màn no internet.<br>- Danh mục rỗng → thông báo chưa có nội dung kèm nút xem tất cả.<br><br>Back:<br>- User nhấn Back → quay về màn Home. | ![Wallpaper - thư viện Hình nền theo Category](images/FIG-024.png) |
| Wallpaper - xem trước | - Màn xem trước hiển thị hình nền đã chọn ở giữa, hình nền liền kề hai bên dạng carousel.<br>- Nội dung chính: tiêu đề Wallpaper, nút Back, nút Preview, nút Set Wallpaper.<br><br>Preview:<br>- User nhấn Preview → hiển thị xem trước toàn màn hình trên giao diện màn hình khóa.<br><br>Vuốt:<br>- User vuốt trái/phải → chuyển sang hình nền liền kề và tải ảnh đầy đủ của hình đó.<br><br>Set Wallpaper:<br>- User nhấn Set Wallpaper → hệ thống mở bảng Set As.<br>- Ảnh đầy đủ đang tải → nút deactive. Tải xong → nút active.<br>- Thiết bị chặn đặt hình nền → nút vô hiệu hóa kèm lý do.<br><br>Loading:<br>- Trong thời gian tải ảnh đầy đủ → hiển thị Loading ở thẻ giữa.<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm Retry; Retry → tải lại ảnh đầy đủ.<br><br>Back:<br>- User nhấn Back → quay về màn Wallpaper, giữ Category và vị trí cuộn. | ![Wallpaper - Preview với nút Set Wallpaper](images/FIG-025.png) |
| Wallpaper - xem trước màn hình khóa | - Xem trước toàn màn hình hình nền trên giao diện màn hình khóa mô phỏng.<br>- Nội dung chính: ảnh hình nền toàn màn hình, ngày Wed 09 December, giờ 11:11, nút X.<br><br>X:<br>- User nhấn X → quay lại màn xem trước.<br><br>Back:<br>- User nhấn Back của thiết bị → quay lại màn xem trước. | ![Wallpaper - xem trước trên màn hình khóa](images/FIG-026.png) |
| Set As | - Bảng Set As cho người dùng chọn đích đặt hình nền.<br>- Danh sách đích:<br>+ List<br>> Home screen<br>> Lock screen<br>> Both<br><br>Chọn đích:<br>- User nhấn một đích → bảng đóng, hệ thống bắt đầu đặt hình nền.<br>- Hệ thống không hỗ trợ màn hình khóa riêng → ẩn Lock screen và Both.<br><br>X:<br>- User nhấn X → đóng bảng, giữ màn xem trước, hình nền thiết bị không đổi. | ![Wallpaper - bảng Set As chọn đích đặt hình nền](images/FIG-027.png) |
| Wallpaper - Processing | - Lớp phủ Processing... hiển thị trong lúc cắt ảnh và đặt hình nền.<br>- Nút bên dưới hiển thị Save Wallpaper ở trạng thái khóa [⚠ Vấn đề #10](#issue-iss-010).<br><br>Loading:<br>- Trong thời gian xử lý → hiển thị Processing..., khóa mọi nút.<br>- Thành công → chuyển màn Wallpaper Set!.<br><br>Error:<br>- Thất bại → ẩn Processing..., giữ hình nền hiện tại, hiển thị thông báo lỗi kèm Retry; Retry → đặt lại hình nền. | ![Wallpaper - đang xử lý (Processing...)](images/FIG-028.png) |
| Wallpaper Set! | - Màn thông báo đặt hình nền thành công.<br>- Nội dung chính: hình minh họa, tiêu đề Wallpaper Set!, dòng Your wallpaper is now applied to your device., nút Discover more, khối Top Themes For You.<br><br>Discover more:<br>- User nhấn Discover more → quay về màn Home.<br><br>Top Themes For You:<br>- User nhấn một Chủ đề → mở chi tiết Chủ đề.<br><br>Loading:<br>- Trong thời gian tải Chủ đề gợi ý → mỗi thẻ hiển thị Loading.<br><br>Error:<br>- Tải Chủ đề gợi ý thất bại → ẩn khối Top Themes For You.<br><br>Back:<br>- User nhấn Back → quay về màn Wallpaper. | ![Wallpaper Set! - đặt hình nền thành công](images/FIG-029.png) |
| no internet | - Màn báo mất kết nối mạng khi tải thư viện mà chưa có dữ liệu bộ nhớ đệm.<br>- Nội dung chính: hình minh họa, tiêu đề Whoops!, dòng No internet connection was found. Check you connection of try again.<br><br>Go setting:<br>- User nhấn Go setting → mở cài đặt mạng của thiết bị.<br><br>Retry:<br>- User nhấn Retry → gọi lại yêu cầu vừa thất bại. Thành công → hiển thị màn Wallpaper.<br><br>Back:<br>- User nhấn Back → quay về màn Home. | ![no internet - Whoops! không có kết nối mạng](images/FIG-070.png) |

### 4.8 UC-008 — Đổi biểu tượng bằng lối tắt

**Mục tiêu**

Chọn bộ biểu tượng, chỉnh ứng dụng đích và tạo lối tắt có biểu tượng mới trên màn hình chính.

**Mô tả**

Đổi biểu tượng ứng dụng bằng lối tắt: tạo trên màn hình chính một lối tắt có biểu tượng và tên mới, khi nhấn mở đúng ứng dụng đã cài. Thư viện Biểu tượng độc lập với Chủ đề và có nhiều bộ hơn các bộ tuyển chọn trong Chủ đề. Luồng tạo lối tắt này dùng chung khi áp dụng phần Biểu tượng của Chủ đề (UC-004, UC-005) và biểu tượng từ Tự thiết kế.
Dữ liệu hiển thị:
- Icons Set: thanh Category, lưới bộ biểu tượng (ảnh 6 biểu tượng mẫu, Name of set).
- Selected Icons: mỗi dòng gồm ô chọn, biểu tượng mới có nút sửa, mũi tên, biểu tượng ứng dụng đích, nút Apply/Applied; ô Select All; nút Install selected icons/Apply all; nút ? mở How to install?.
- Popup Icon Set: lưới biểu tượng của bộ để thay biểu tượng cho một dòng.
- Select App: biểu tượng đang ghép, ô tìm App name, danh sách ứng dụng đã cài mở được từ trình khởi chạy.
- How to install?: hướng dẫn 4 bước cài bộ biểu tượng.
Ví dụ: người dùng chọn bộ biểu tượng, nhấn Select All, nhấn Apply all, xác nhận từng lối tắt trong hộp thoại hệ thống → các dòng chuyển Applied, toast Shortcut added on home screen., nhóm Biểu tượng của Của tôi có một mục cho mỗi lối tắt thành công.

**Tác nhân**

- Người dùng

**Điều kiện kích hoạt**

Người dùng nhấn Icons Set ở màn Home.

**Điều kiện trước**

- Ứng dụng đã qua Splash và đang ở màn Home.
- Thiết bị có ít nhất một ứng dụng mở được từ trình khởi chạy.

**Điều kiện sau**

- Thành công: ít nhất một lối tắt được hệ thống xác nhận đã ghim, mỗi lối tắt thành công được ghi vào nhóm Biểu tượng của Của tôi.
- Thất bại: không lối tắt nào được thêm, các dòng giữ trạng thái trước, Của tôi không thay đổi.

**Luồng chính**

FIG-091 — Minh hoạ luồng Đổi biểu tượng bằng lối tắt

![Minh hoạ luồng Đổi biểu tượng bằng lối tắt](images/FIG-091.png)

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn lối vào Icons Set. | 2 | Chuyển sang màn Icons Set. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Thanh Category và lưới bộ biểu tượng kèm Name of set. | ![Icons Set](images/FIG-030.png) |
| 5 | Nhấn một Category. | 6 | Lưới hiển thị bộ biểu tượng của danh mục đó. | (cùng màn hình trên) |
| 7 | Nhấn thẻ bộ biểu tượng. | 8 | Mở màn Selected Icons. | (cùng màn hình trên) |
| 9 | — | 10 | Mỗi dòng: ô chọn, biểu tượng mới, ứng dụng đích, nút Apply; nút Install selected icons ở trạng thái deactive. | ![Selected Icons - Install selected icons](images/FIG-031.png) |
| 11 | Nhấn ô chọn từng dòng hay nhấn Select All. | 12 | Ô chọn được tích hồng. | (cùng màn hình trên) |
| 13 | — | 14 | Nút Apply all màu gradient, có thể nhấn. | ![Selected Icons - Apply all](images/FIG-032.png) |
| 15 | Nhấn nút Apply all. | 16 | Nút khóa, hiển thị Loading. | (cùng màn hình trên) |
| 17 | — | 18 | Hiển thị Loading và tiến độ lối tắt x/y. | (cùng màn hình trên) |
| 19 | — | 20 | Hộp thoại xác nhận thêm lối tắt của hệ thống. | (cùng màn hình trên) |
| 21 | Nhấn nút thêm trong hộp thoại hệ thống. | 22 | Hộp thoại đóng, chuyển sang lối tắt kế tiếp. | (cùng màn hình trên) |
| 23 | — | 24 | Nút Applied màu xám, toast Shortcut added on home screen. | ![Selected Icons - Applied](images/FIG-033.png) |
| 25 | — | 26 | Thông báo tổng kết số lối tắt thành công và chưa hoàn tất. | (cùng màn hình trên) |

**Luồng thay thế**

**Áp dụng một biểu tượng lẻ**

Rẽ từ: luồng chính – bước 10

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Apply của dòng. | 2 | Nút dòng hiển thị Loading. | ![Selected Icons - Install selected icons](images/FIG-031.png) |
| 3 | — | 4 | Gửi yêu cầu ghim lối tắt của dòng đó. | — |
| 5 | — | 6 | Nút Applied, toast Shortcut added on home screen. | ![Selected Icons - Applied](images/FIG-033.png) |

Quay về: bước 10 của luồng chính

**Nhấn nút Applied**

Rẽ từ: luồng chính – bước 24

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Applied màu xám của dòng. | 2 | Nút Applied ở trạng thái tắt, không có thao tác nào được thực hiện. | ![Selected Icons - Applied](images/FIG-033.png) |

Quay về: bước 24 của luồng chính

**Đổi biểu tượng một dòng**

Rẽ từ: luồng chính – bước 10

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn biểu tượng bút trên biểu tượng mới. | 2 | Mở popup Icon Set. | ![Selected Icons - Install selected icons](images/FIG-031.png) |
| 3 | — | 4 | Lưới biểu tượng của bộ, nút Cancel và Save. | ![Popup Icon Set](images/FIG-034.png) |
| 5 | Nhấn một biểu tượng. | 6 | Biểu tượng được viền hồng kèm dấu tích. | (cùng màn hình trên) |

**Lưu ở popup Icon Set**

Rẽ từ: Đổi biểu tượng một dòng – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Save. | 2 | Popup đóng, dòng hiển thị biểu tượng mới vừa chọn. | ![Popup Icon Set](images/FIG-034.png) |

Quay về: bước 10 của luồng chính

**Hủy ở popup Icon Set**

Rẽ từ: Đổi biểu tượng một dòng – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Cancel. | 2 | Popup đóng, dòng giữ biểu tượng cũ. | ![Popup Icon Set](images/FIG-034.png) |

Quay về: bước 10 của luồng chính

**Đổi ứng dụng đích**

Rẽ từ: luồng chính – bước 10

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn biểu tượng ứng dụng bên phải mũi tên. | 2 | Mở màn Select App. | ![Selected Icons - Install selected icons](images/FIG-031.png) |
| 3 | — | 4 | Biểu tượng mới ở trên, ô tìm App name, danh sách ứng dụng đã cài. | ![Select App](images/FIG-035.png) |
| 5 | Gõ tên ứng dụng, ví dụ Facebook. | 6 | Danh sách lọc còn các ứng dụng khớp tên, nút X xóa từ khóa. | ![Select App - tìm kiếm](images/FIG-036.png) |

**Lưu ứng dụng đích**

Rẽ từ: Đổi ứng dụng đích – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn một ứng dụng, nhấn Save. | 2 | Quay về Selected Icons, dòng hiển thị ứng dụng đích mới. | ![Select App - tìm kiếm](images/FIG-036.png) |

Quay về: bước 10 của luồng chính

**Back tại màn Select App**

Rẽ từ: Đổi ứng dụng đích – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Quay về Selected Icons, dòng giữ ứng dụng đích cũ. | ![Select App](images/FIG-035.png) |

Quay về: bước 10 của luồng chính

**Xem hướng dẫn cài đặt**

Rẽ từ: luồng chính – bước 10

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn biểu tượng ? góc trên phải. | 2 | Mở màn How to install?. | ![Selected Icons - Install selected icons](images/FIG-031.png) |
| 3 | — | 4 | Các bước 1-4 kèm hình minh họa. | ![How to install?](images/FIG-012.png) |
| 5 | Nhấn nút Back. | 6 | Quay về Selected Icons, giữ lựa chọn. | (cùng màn hình trên) |

Quay về: bước 10 của luồng chính

**Bỏ chọn tất cả**

Rẽ từ: luồng chính – bước 14

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn ô Select All. | 2 | Mọi ô chọn bỏ tích, nút trở về Install selected icons deactive. | ![Selected Icons - Apply all](images/FIG-032.png) |

Quay về: bước 10 của luồng chính

**Ghép thủ công khi không khớp**

Rẽ từ: luồng chính – bước 7

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn thẻ bộ biểu tượng. | 2 | Mở Selected Icons. | ![Icons Set](images/FIG-030.png) |
| 3 | — | 4 | Ô ứng dụng đích trống, ô chọn khóa. | ![Selected Icons - Install selected icons](images/FIG-031.png) |
| 5 | Chọn ứng dụng, nhấn Save. | 6 | Dòng được ghép, ô chọn mở khóa. | ![Select App](images/FIG-035.png) |

Quay về: bước 11 của luồng chính

**Hủy xác nhận một lối tắt**

Rẽ từ: luồng chính – bước 20

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút hủy của hộp thoại. | 2 | Hộp thoại đóng. | ![Selected Icons - Apply all](images/FIG-032.png) |
| 3 | — | 4 | Tính lối tắt đó là chưa hoàn tất, giữ các lối tắt đã thêm và chuyển sang lối tắt kế tiếp. | — |

Quay về: bước 20 của luồng chính

**Back tại Selected Icons**

Rẽ từ: luồng chính – bước 10

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Quay về Icons Set, giữ Category và vị trí cuộn. | ![Selected Icons - Install selected icons](images/FIG-031.png) |

Quay về: bước 4 của luồng chính

**Back khi có thay đổi**

Rẽ từ: luồng chính – bước 11

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Mở popup xác nhận. | ![Selected Icons - Install selected icons](images/FIG-031.png) |
| 3 | — | 4 | Popup You have unsaved changes. Are you sure you want to leave?. | (cùng màn hình trên) |

**Leave ở popup**

Rẽ từ: Back khi có thay đổi – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Leave. | 2 | Bỏ thay đổi, quay về Icons Set. | ![Selected Icons - Install selected icons](images/FIG-031.png) |

Quay về: bước 4 của luồng chính

**Discard ở popup**

Rẽ từ: Back khi có thay đổi – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Discard. | 2 | Popup đóng, ở lại Selected Icons với ghép mặc định. | ![Selected Icons - Install selected icons](images/FIG-031.png) |

Quay về: bước 10 của luồng chính

**Back tại màn Icons Set**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Quay về màn Home, không hiển thị popup. | ![Icons Set](images/FIG-030.png) |

Quay về: bước 1 của luồng chính

**Rời ứng dụng khi đang tạo**

Rẽ từ: luồng chính – bước 20

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Home của thiết bị. | 2 | Ứng dụng vào nền. | ![Selected Icons - Apply all](images/FIG-032.png) |
| 3 | — | 4 | Giữ các lối tắt đã được xác nhận và đã ghi Của tôi; lối tắt chưa xử lý không tự tiếp tục, tài nguyên tải dở bị xóa. | — |
| 5 | Mở ứng dụng từ danh sách gần đây. | 6 | Selected Icons phản ánh kết quả thực tế, thông báo lượt trước chưa hoàn tất. | ![Selected Icons - Applied](images/FIG-033.png) |

**Có cuộc gọi đến khi đang chọn**

Rẽ từ: luồng chính – bước 11

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Kết thúc cuộc gọi và mở lại ứng dụng. | 2 | Selected Icons giữ nguyên các dòng đã chọn và ghép đã đổi. | ![Selected Icons - Install selected icons](images/FIG-031.png) |

Quay về: bước 11 của luồng chính

**Nhấn Apply all liên tiếp**

Rẽ từ: luồng chính – bước 15

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nhanh nhiều lần Apply all. | 2 | Chỉ lần nhấn đầu được xử lý, nút bị khóa đến khi kết thúc lượt. | ![Selected Icons - Apply all](images/FIG-032.png) |

Quay về: bước 18 của luồng chính

**Áp dụng lại cho ứng dụng có lối tắt**

Rẽ từ: luồng chính – bước 15

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Apply all. | 2 | Hiển thị Loading. | ![Selected Icons - Apply all](images/FIG-032.png) |
| 3 | — | 4 | Cập nhật biểu tượng và tên của lối tắt hiện có khi hệ thống cho phép, ngược lại tạo lối tắt mới. | — |

Quay về: bước 24 của luồng chính

**Luồng ngoại lệ**

**Mất kết nối khi tải Icons Set**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ẩn Loading. | ![Icons Set](images/FIG-030.png) |
| 3 | — | 4 | Màn Whoops! với thông báo mất kết nối. | ![no internet](images/FIG-070.png) |
| 5 | Nhấn Retry. | 6 | Tải lại Icons Set. | (cùng màn hình trên) |

Quay về: bước 4 của luồng chính

**Tải Icons Set quá lâu**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ẩn Loading, hiển thị thông báo hết thời gian chờ kèm Retry. | ![Icons Set](images/FIG-030.png) |
| 3 | Nhấn Retry. | 4 | Gọi lại danh sách bộ biểu tượng. | (cùng màn hình trên) |

Quay về: bước 4 của luồng chính

**Danh mục biểu tượng rỗng**

Rẽ từ: luồng chính – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Category. | 2 | Hiển thị thông báo chưa có nội dung kèm nút xem tất cả. | ![Icons Set](images/FIG-030.png) |

Quay về: bước 4 của luồng chính

**Lỗi API khi mở bộ biểu tượng**

Rẽ từ: luồng chính – bước 7

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ẩn Loading, hiển thị thông báo lỗi kèm Retry. | ![Icons Set](images/FIG-030.png) |
| 3 | Nhấn Retry. | 4 | Gọi lại chi tiết bộ biểu tượng. | (cùng màn hình trên) |

Quay về: bước 10 của luồng chính

**Trình khởi chạy không hỗ trợ ghim**

Rẽ từ: luồng chính – bước 18

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ẩn Loading, thông báo thiết bị không hỗ trợ thêm lối tắt, không hiển thị kết quả thành công. | ![Selected Icons - Apply all](images/FIG-032.png) |

**Mất kết nối khi lấy ảnh biểu tượng**

Rẽ từ: luồng chính – bước 18

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ẩn Loading. | ![Selected Icons - Apply all](images/FIG-032.png) |
| 3 | — | 4 | Thông báo lỗi kèm Retry. | (cùng màn hình trên) |

Quay về: bước 26 của luồng chính

**Không đủ bộ nhớ khi tạo lối tắt**

Rẽ từ: luồng chính – bước 18

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ẩn Loading, hiển thị lỗi không đủ dung lượng, các dòng giữ trạng thái trước. | ![Selected Icons - Apply all](images/FIG-032.png) |

Quay về: bước 10 của luồng chính

**Ứng dụng đích đã bị gỡ**

Rẽ từ: luồng chính – bước 20

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Dòng đó tính là thất bại, chuyển sang dòng kế tiếp. | ![Selected Icons - Apply all](images/FIG-032.png) |

Quay về: bước 20 của luồng chính

**Không nhận được xác nhận hệ thống**

Rẽ từ: luồng chính – bước 21

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Lối tắt tính là chưa hoàn tất, không ghi Của tôi, chuyển sang dòng kế tiếp. | ![Selected Icons - Apply all](images/FIG-032.png) |

Quay về: bước 20 của luồng chính

**Không lối tắt nào thành công**

Rẽ từ: luồng chính – bước 26

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Thông báo lỗi kèm lý do chính và Retry, các dòng giữ nút Apply. | ![Selected Icons - Apply all](images/FIG-032.png) |
| 3 | Nhấn Retry. | 4 | Chạy lại lượt cho các dòng đang chọn. | (cùng màn hình trên) |

Quay về: bước 10 của luồng chính

**Không tìm thấy ứng dụng**

Rẽ từ: Đổi ứng dụng đích – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Gõ từ khóa không khớp. | 2 | Danh sách rỗng kèm thông báo không có kết quả, nút Save khóa. | ![Select App - tìm kiếm](images/FIG-036.png) |

**Quy tắc nghiệp vụ**

- Khi mở Selected Icons thì hệ thống tự ghép mỗi biểu tượng với ứng dụng phổ biến đã cài có biểu tượng tương ứng.
- Ô chọn từng dòng và Select All mặc định ở trạng thái chưa chọn.
- Nút Install selected icons mặc định ở trạng thái deactive; khi có ít nhất một dòng được chọn thì chuyển thành Apply all ở trạng thái active.
- Khi nhấn Select All thì mọi dòng đã có ứng dụng đích được chọn; nhấn lại thì bỏ chọn tất cả.
- Nếu không có ứng dụng đã cài nào khớp với bộ biểu tượng thì người dùng tự chọn ứng dụng đích cho từng dòng qua màn Select App.
- Một lối tắt chỉ được tạo khi trình khởi chạy hỗ trợ ghim lối tắt, ứng dụng đích còn cài và mở được, ảnh biểu tượng đã lấy được và tên hiển thị không rỗng.
- Tên hiển thị của lối tắt mặc định là tên ứng dụng đích.
- Khi hệ thống xác nhận đã ghim thì lối tắt thành công, dòng chuyển sang Applied và mục được ghi vào nhóm Biểu tượng của Của tôi.
- Nút Applied trên dòng biểu tượng ở trạng thái tắt; nhấn Applied không thực hiện thao tác nào, muốn áp dụng lại thì tích dòng đó và nhấn Apply all.
- Nếu người dùng hủy hộp thoại xác nhận, không nhận được xác nhận, ứng dụng đích bị gỡ, lấy ảnh thất bại hay thiếu bộ nhớ thì lối tắt đó tính là thất bại hay chưa hoàn tất.
- Khi có ít nhất một lối tắt thành công thì lượt áp dụng thành công; không có lối tắt nào thành công thì báo lỗi và giữ trạng thái trước.
- Nếu áp dụng lại biểu tượng cho cùng ứng dụng đích đã có lối tắt thì cập nhật biểu tượng và tên của lối tắt hiện có khi hệ thống cho phép, ngược lại tạo lối tắt mới.
- Chỉ lấy tài nguyên của các biểu tượng được chọn để áp dụng.
- Màn Select App chỉ liệt kê ứng dụng mở được từ trình khởi chạy.
- Ứng dụng không sửa, ẩn hay gỡ ứng dụng gốc; giải thích rằng biểu tượng gốc vẫn tồn tại kèm hướng dẫn tự gỡ khỏi màn hình chính mà không gỡ cài đặt.
- Khi lượt đầu tiên thành công thì hiển thị cảnh báo gỡ cài đặt ứng dụng này làm mất các lối tắt đã tạo.
- Khi người dùng nhấn lối tắt mà ứng dụng đích đã bị gỡ thì hiển thị thông báo không tìm thấy ứng dụng.
- Nhãn Unlock trên một số dòng chưa áp dụng cơ chế mở khóa.

**Yêu cầu phi chức năng**

- Trong lúc lấy ảnh và tạo lối tắt hiển thị Loading cùng tiến độ lối tắt x/y, khóa nút để chặn thao tác lặp.
- Yêu cầu tải Icons Set và chi tiết bộ quá 15 giây được coi là hết thời gian chờ, hiển thị thông báo kèm Retry.
- Mất mạng khi tải: hiển thị màn no internet kèm Retry và Go setting; ngoại tuyến chỉ áp dụng được biểu tượng đã có trong bộ nhớ đệm.
- Lọc danh sách Select App phản hồi trong 300 mili giây sau mỗi ký tự nhập.
- Quay lại từ popup Icon Set, Select App, How to install? và khi ứng dụng vào nền rồi mở lại giữ nguyên các dòng đã chọn và ghép đã đổi.
- Ảnh biểu tượng của lối tắt được lưu riêng trên thiết bị, không nằm trong bộ nhớ đệm.
- Danh sách ứng dụng đã cài không được gửi ra khỏi thiết bị và không được ghi vào dữ liệu phân tích.
- Kiểm thử luồng lối tắt trên trình khởi chạy mặc định của Google Pixel, Samsung, Xiaomi, OPPO; trường hợp trình khởi chạy gắn huy hiệu lên biểu tượng được giải thích là giới hạn của thiết bị.
- Nút và vùng chạm tối thiểu 48 x 48 dp, có nhãn cho trình đọc màn hình.

**Kiểm tra dữ liệu (Validation)**

- Mỗi dòng phải có ứng dụng đích trước khi ô chọn được mở khóa.
- Phải có ít nhất một dòng được chọn trước khi nhấn Apply all.
- Tên hiển thị không được rỗng sau khi bỏ khoảng trắng hai đầu.
- Ứng dụng đích phải đang được cài và mở được từ trình khởi chạy tại thời điểm tạo lối tắt.
- Ảnh biểu tượng phải đọc được và được chuyển về kích thước biểu tượng chuẩn.
- Từ khóa ô App name được so khớp không phân biệt hoa thường, bỏ khoảng trắng hai đầu.

**API/Dữ liệu**

| Tên | Đầu vào | Đầu ra | Tích hợp |
|---|---|---|---|
| Lấy danh mục và bộ biểu tượng | Ngôn ngữ giao diện, mã Category, số trang. | Danh sách Category; danh sách bộ biểu tượng: mã, tên, ảnh xem trước. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Lấy chi tiết bộ biểu tượng | Mã bộ biểu tượng. | Danh sách biểu tượng: mã, ảnh thu nhỏ, mã gói ứng dụng gợi ý ghép. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Lấy ảnh biểu tượng để tạo lối tắt | Mã các biểu tượng được chọn. | Ảnh biểu tượng đầy đủ của từng biểu tượng. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Đọc danh sách ứng dụng đã cài | Không có. | Danh sách ứng dụng mở được từ trình khởi chạy: tên, mã gói, biểu tượng gốc. | Lưu trên máy |
| Tạo lối tắt trên màn hình chính | Ảnh biểu tượng kích thước chuẩn, tên hiển thị, mã gói ứng dụng đích. | Xác nhận đã ghim hay chưa hoàn tất của từng lối tắt. | Lưu trên máy |
| Ghi mục Của tôi | Mã biểu tượng, ứng dụng đích, nguồn thư viện, thời điểm áp dụng. | Mục mới hay mục được cập nhật thời điểm trong nhóm Biểu tượng. | Lưu trên máy |

**Sơ đồ luồng người dùng**

FIG-006 — Luồng Biểu tượng: chọn bộ biểu tượng và tạo lối tắt

![Luồng Biểu tượng: chọn bộ biểu tượng và tạo lối tắt](images/FIG-006.png)

```mermaid
flowchart TD
  N_START(("Bắt đầu"))
  S1(["Nhấn Icons Set ở Home"])
  S2["Hiển thị Icons Set"]
  S3(["Chọn Category"])
  S4(["Chọn bộ biểu tượng"])
  S5["Hiển thị danh sách ghép"]
  S6(["Chọn biểu tượng cần áp dụng"])
  S7["Bật nút Apply all"]
  S8(["Nhấn Apply all"])
  S9["Chuẩn bị ảnh biểu tượng"]
  S10["Gửi yêu cầu ghim lối tắt"]
  S11(["Xác nhận thêm lối tắt"])
  S12["Cập nhật Applied"]
  S13["Báo kết quả lượt áp dụng"]
  N_END(("Kết thúc"))
  F1S1(["Nhấn Apply một dòng"])
  F1S2["Gửi yêu cầu ghim"]
  F1S3["Hiển thị Applied"]
  F2S1(["Nhấn nút Applied"])
  F3S1(["Nhấn sửa biểu tượng"])
  F3S2["Hiển thị popup Icon Set"]
  F3S3(["Chọn biểu tượng khác"])
  F4S1(["Nhấn Save"])
  F5S1(["Nhấn Cancel"])
  F6S1(["Nhấn ứng dụng đích"])
  F6S2["Hiển thị Select App"]
  F6S3(["Tìm ứng dụng đích"])
  F7S1(["Chọn ứng dụng và lưu"])
  F8S1(["Nhấn Back"])
  F9S1(["Mở hướng dẫn"])
  F9S2["Hiển thị How to install?"]
  F9S3(["Nhấn Back"])
  F10S1(["Bỏ chọn tất cả"])
  F11S1(["Chọn bộ không khớp"])
  F11S2["Hiển thị dòng chưa ghép"]
  F11S3(["Chọn ứng dụng đích"])
  F12S1(["Hủy hộp thoại hệ thống"])
  F12S2["Chuyển lối tắt kế tiếp"]
  F13S1(["Nhấn Back"])
  F14S1(["Nhấn Back khi có thay đổi"])
  F14S2["Hiển thị popup Discard Changes"]
  F15S1(["Nhấn Leave"])
  F16S1(["Nhấn Discard"])
  F17S1(["Nhấn Back"])
  F18S1(["Rời ứng dụng giữa chừng"])
  F18S2["Dừng lượt áp dụng"]
  F18S3(["Mở lại ứng dụng"])
  F19S1(["Quay lại sau cuộc gọi"])
  F20S1(["Nhấn nút liên tiếp"])
  F21S1(["Áp dụng lại biểu tượng"])
  F21S2["Cập nhật lối tắt hiện có"]
  F22S1["Mất kết nối khi tải"]
  F22S2["Hiển thị màn no internet"]
  F22S3(["Nhấn Retry"])
  F23S1["Hết thời gian chờ"]
  F23S2(["Nhấn Retry"])
  F24S1(["Chọn Category rỗng"])
  F25S1["API trả lỗi"]
  F25S2(["Nhấn Retry"])
  F26S1["Phát hiện không hỗ trợ"]
  F27S1["Mất kết nối khi lấy ảnh"]
  F27S2["Báo lỗi kèm Retry"]
  F28S1["Không đủ bộ nhớ"]
  F29S1["Ứng dụng đích đã gỡ"]
  F30S1["Thiếu xác nhận ghim"]
  F31S1["Lượt áp dụng thất bại"]
  F31S2(["Nhấn Retry"])
  F32S1(["Nhập tên không khớp"])
  N_START --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> S6
  S6 --> S7
  S7 --> S8
  S8 --> S9
  S9 --> S10
  S10 --> S11
  S11 --> S12
  S12 --> S13
  S13 --> N_END
  S5 -->|"Thay thế: Áp dụng một biểu tượng lẻ"| F1S1
  F1S1 --> F1S2
  F1S2 --> F1S3
  F1S3 -.->|"Quay lại"| S5
  S12 -->|"Thay thế: Nhấn nút Applied"| F2S1
  F2S1 -.->|"Quay lại"| S12
  S5 -->|"Thay thế: Đổi biểu tượng một dòng"| F3S1
  F3S1 --> F3S2
  F3S2 --> F3S3
  F3S3 -->|"Thay thế: Lưu ở popup Icon Set"| F4S1
  F4S1 -.->|"Quay lại"| S5
  F3S2 -->|"Thay thế: Hủy ở popup Icon Set"| F5S1
  F5S1 -.->|"Quay lại"| S5
  S5 -->|"Thay thế: Đổi ứng dụng đích"| F6S1
  F6S1 --> F6S2
  F6S2 --> F6S3
  F6S3 -->|"Thay thế: Lưu ứng dụng đích"| F7S1
  F7S1 -.->|"Quay lại"| S5
  F6S2 -->|"Thay thế: Back tại màn Select App"| F8S1
  F8S1 -.->|"Quay lại"| S5
  S5 -->|"Thay thế: Xem hướng dẫn cài đặt"| F9S1
  F9S1 --> F9S2
  F9S2 --> F9S3
  F9S3 -.->|"Quay lại"| S5
  S7 -->|"Thay thế: Bỏ chọn tất cả"| F10S1
  F10S1 -.->|"Quay lại"| S5
  S4 -->|"Thay thế: Ghép thủ công khi không khớp"| F11S1
  F11S1 --> F11S2
  F11S2 --> F11S3
  F11S3 -.->|"Quay lại"| S6
  S10 -->|"Thay thế: Hủy xác nhận một lối tắt"| F12S1
  F12S1 --> F12S2
  F12S2 -.->|"Quay lại"| S10
  S5 -->|"Thay thế: Back tại Selected Icons"| F13S1
  F13S1 -.->|"Quay lại"| S2
  S6 -->|"Thay thế: Back khi có thay đổi"| F14S1
  F14S1 --> F14S2
  F14S2 -->|"Thay thế: Leave ở popup"| F15S1
  F15S1 -.->|"Quay lại"| S2
  F14S2 -->|"Thay thế: Discard ở popup"| F16S1
  F16S1 -.->|"Quay lại"| S5
  S2 -->|"Thay thế: Back tại màn Icons Set"| F17S1
  F17S1 -.->|"Quay lại"| S1
  S10 -->|"Thay thế: Rời ứng dụng khi đang tạo"| F18S1
  F18S1 --> F18S2
  F18S2 --> F18S3
  F18S3 --> N_END
  S6 -->|"Thay thế: Có cuộc gọi đến khi đang chọn"| F19S1
  F19S1 -.->|"Quay lại"| S6
  S8 -->|"Thay thế: Nhấn Apply all liên tiếp"| F20S1
  F20S1 -.->|"Quay lại"| S9
  S8 -->|"Thay thế: Áp dụng lại cho ứng dụng có lối tắt"| F21S1
  F21S1 --> F21S2
  F21S2 -.->|"Quay lại"| S12
  S2 -->|"Ngoại lệ: Mất kết nối khi tải Icons Set"| F22S1
  F22S1 --> F22S2
  F22S2 --> F22S3
  F22S3 -.->|"Quay lại"| S2
  S2 -->|"Ngoại lệ: Tải Icons Set quá lâu"| F23S1
  F23S1 --> F23S2
  F23S2 -.->|"Quay lại"| S2
  S3 -->|"Ngoại lệ: Danh mục biểu tượng rỗng"| F24S1
  F24S1 -.->|"Quay lại"| S2
  S4 -->|"Ngoại lệ: Lỗi API khi mở bộ biểu tượng"| F25S1
  F25S1 --> F25S2
  F25S2 -.->|"Quay lại"| S5
  S9 -->|"Ngoại lệ: Trình khởi chạy không hỗ trợ ghim"| F26S1
  F26S1 --> N_END
  S9 -->|"Ngoại lệ: Mất kết nối khi lấy ảnh biểu tượng"| F27S1
  F27S1 --> F27S2
  F27S2 -.->|"Quay lại"| S13
  S9 -->|"Ngoại lệ: Không đủ bộ nhớ khi tạo lối tắt"| F28S1
  F28S1 -.->|"Quay lại"| S5
  S10 -->|"Ngoại lệ: Ứng dụng đích đã bị gỡ"| F29S1
  F29S1 -.->|"Quay lại"| S10
  S11 -->|"Ngoại lệ: Không nhận được xác nhận hệ thống"| F30S1
  F30S1 -.->|"Quay lại"| S10
  S13 -->|"Ngoại lệ: Không lối tắt nào thành công"| F31S1
  F31S1 --> F31S2
  F31S2 -.->|"Quay lại"| S5
  F6S3 -->|"Ngoại lệ: Không tìm thấy ứng dụng"| F32S1
  F32S1 --> N_END
```

**Screen Description**

| Màn | Mô tả màn hình | Giao diện |
|---|---|---|
| Home | - Màn Home là điểm vào các thư viện của ứng dụng.<br>- Nội dung liên quan: lối vào Icons Set cùng Get Theme, DIY Icons, Widgets, Wallpaper.<br><br>Icons Set:<br>- User nhấn Icons Set → hệ thống mở màn Icons Set. | ![Home - màn hình chính với Get Theme, Icons Set, DIY Icons, Widgets, Wallpaper](images/FIG-044.png) |
| Icons Set | - Màn Icons Set hiển thị thư viện bộ biểu tượng theo danh mục.<br>- Nội dung chính: tiêu đề Icons Set, nút Back, thanh Category cuộn ngang, lưới 2 cột thẻ bộ biểu tượng (6 biểu tượng mẫu, Name of set).<br><br>Category:<br>- User nhấn một Category → hệ thống tải bộ biểu tượng của danh mục đó.<br>- Category đầu tiên mặc định được chọn.<br><br>Bộ biểu tượng:<br>- User nhấn một thẻ → mở màn Selected Icons.<br>- Cuộn tới cuối lưới → tải thêm trang kế tiếp.<br><br>Loading:<br>- Trong thời gian tải → hiển thị khung chờ ở các thẻ.<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm Retry; Retry → gọi lại danh sách.<br>- Mất kết nối và chưa có bộ nhớ đệm → chuyển màn no internet.<br>- Danh mục rỗng → thông báo chưa có nội dung kèm nút xem tất cả.<br><br>Back:<br>- User nhấn Back → quay về màn Home. | ![Icons Set - thư viện bộ biểu tượng theo Category](images/FIG-030.png) |
| Selected Icons - Install selected icons | - Màn Selected Icons hiển thị danh sách ghép biểu tượng mới với ứng dụng đã cài để tạo lối tắt.<br>- Nội dung chính: tiêu đề Selected Icons, nút Back, nút ?, ô Select All, danh sách dòng.<br>+ Dòng: ô chọn, biểu tượng mới có nút sửa, mũi tên, biểu tượng ứng dụng đích, nút Apply.<br>+ Một số dòng có nhãn Unlock.<br><br>Ở chọn / Select All:<br>- Chưa chọn dòng nào → nút Install selected icons deactive.<br>- Chọn ít nhất 1 dòng → nút đổi thành Apply all active.<br><br>Nút sửa:<br>- User nhấn nút sửa → mở popup Icon Set.<br><br>Ứng dụng đích:<br>- User nhấn biểu tượng ứng dụng đích → mở màn Select App.<br><br>Apply:<br>- User nhấn Apply → hệ thống tạo lối tắt cho riêng dòng đó.<br><br>?:<br>- User nhấn ? → mở màn How to install?.<br><br>Loading:<br>- Trong thời gian tải chi tiết bộ → hiển thị khung chờ các dòng.<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm Retry; Retry → gọi lại chi tiết bộ.<br><br>Back:<br>- Chưa đổi ghép → User nhấn Back → quay về Icons Set.<br>- Đã đổi ghép chưa áp dụng → hiển thị popup Discard Changes? với Leave, Discard. | ![Selected Icons - danh sách biểu tượng với Install selected icons](images/FIG-031.png) |
| Selected Icons - Apply all | - Trạng thái Selected Icons khi đã chọn ít nhất một dòng.<br>- Nội dung chính: ô chọn đã tích hồng, nút Apply all active.<br><br>Apply all:<br>- User nhấn Apply all → hệ thống tạo lần lượt lối tắt cho các dòng được chọn, hiển thị tiến độ lối tắt x/y.<br>- Hệ thống Android hiển thị hộp thoại xác nhận từng lối tắt khi trình khởi chạy yêu cầu.<br><br>Loading:<br>- Trong thời gian xử lý → hiển thị Loading, khóa Apply all và các nút Apply.<br>- Thành công → dòng chuyển Applied, hiển thị toast.<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm số lối tắt thất bại và Retry; Retry → tạo lại các lối tắt thất bại.<br><br>Back:<br>- User nhấn Back khi đang xử lý → dừng lượt, giữ lối tắt đã xác nhận. | ![Selected Icons - danh sách biểu tượng với Apply all](images/FIG-032.png) |
| Selected Icons - Applied | - Trạng thái Selected Icons sau khi lối tắt được thêm thành công.<br>- Nội dung chính: nút dòng thành công đổi thành Applied (xám), toast Shortcut added on home screen.<br><br>Applied:<br>- Nút Applied ở trạng thái tắt; User nhấn Applied → hệ thống không thực hiện thao tác nào.<br>- Muốn áp dụng lại → User tích dòng đó và nhấn Apply all.<br><br>Toast:<br>- Toast tự ẩn sau vài giây.<br><br>Back:<br>- User nhấn Back → quay về Icons Set. | ![Selected Icons - biểu tượng đã áp dụng (Applied), thông báo Shortcut added on home screen.](images/FIG-033.png) |
| Popup Icon Set | - Popup chọn biểu tượng khác trong bộ để thay cho một dòng.<br>- Nội dung chính: tiêu đề Icon Set, nút X, lưới biểu tượng của bộ (biểu tượng đang dùng viền hồng kèm dấu tích), nút Cancel và Save.<br><br>Chọn biểu tượng:<br>- User nhấn một biểu tượng → biểu tượng được đánh dấu chọn.<br><br>Save:<br>- User nhấn Save → đóng popup, cập nhật biểu tượng mới cho dòng.<br><br>Cancel:<br>- User nhấn Cancel → đóng popup, giữ biểu tượng cũ.<br><br>X:<br>- User nhấn X → đóng popup, giữ biểu tượng cũ. | ![Selected Icons - popup Icon Set (Cancel, Save)](images/FIG-034.png) |
| Select App | - Màn chọn ứng dụng đích cho biểu tượng đang sửa.<br>- Nội dung chính: nút Back, tiêu đề Select App, nút Save, biểu tượng mới ở trên, ô tìm App name, danh sách ứng dụng đã cài (ứng dụng đang ghép có dấu tích).<br><br>Chọn ứng dụng:<br>- User nhấn một ứng dụng → ứng dụng có dấu tích.<br><br>Save:<br>- User nhấn Save → quay về Selected Icons, dòng cập nhật ứng dụng đích.<br>- Chưa có ứng dụng được chọn → Save deactive.<br><br>Back:<br>- User nhấn Back → quay về Selected Icons, giữ ứng dụng đích cũ. | ![Select App - danh sách ứng dụng đích và App name](images/FIG-035.png) |
| Select App - tìm kiếm | - Trạng thái Select App khi đang nhập từ khóa tìm ứng dụng.<br>- Nội dung chính: ô App name chứa từ khóa kèm nút X, danh sách ứng dụng khớp.<br><br>App name:<br>- User nhập từ khóa → danh sách lọc ngay theo tên.<br>- Không có ứng dụng khớp → hiển thị thông báo không có kết quả.<br><br>X:<br>- User nhấn X → xóa từ khóa, hiển thị lại toàn bộ danh sách.<br><br>Save:<br>- User nhấn Save → quay về Selected Icons với ứng dụng đích đã chọn. | ![Select App - đã chọn ứng dụng đích Facebook](images/FIG-036.png) |
| How to install? | - Màn hướng dẫn cài bộ biểu tượng.<br>- Tab: Icons, Widget (Icons mặc định được chọn).<br>- Nội dung tab Icons:<br>+ 1. Choose favorite icon pack.<br>+ 2. Click the "Edit" button to choose the app you want to customize.<br>+ 3. Pick the app you’d like to change the icon for.<br>+ 4. Click "Apply" to install the icon pack.<br><br>Widget:<br>- User nhấn tab Widget → hiển thị hướng dẫn thêm tiện ích.<br><br>Back:<br>- User nhấn Back → quay về Selected Icons, giữ lựa chọn. | ![How to install? - hướng dẫn cài bộ biểu tượng](images/FIG-012.png) |
| no internet | - Màn báo mất kết nối mạng khi tải Icons Set mà chưa có dữ liệu bộ nhớ đệm.<br>- Nội dung chính: hình minh họa, tiêu đề Whoops!, dòng No internet connection was found. Check you connection of try again.<br><br>Go setting:<br>- User nhấn Go setting → mở cài đặt mạng của thiết bị.<br><br>Retry:<br>- User nhấn Retry → gọi lại yêu cầu vừa thất bại. Thành công → hiển thị Icons Set.<br><br>Back:<br>- User nhấn Back → quay về màn Home. | ![no internet - Whoops! không có kết nối mạng](images/FIG-070.png) |

### 4.9 UC-009 — Thêm tiện ích từ mẫu có sẵn

**Mục tiêu**

Thêm một tiện ích từ mẫu có sẵn trong thư viện Tiện ích vào màn hình chính với kích thước đã chọn.

**Mô tả**

Người dùng chọn một mẫu trong thư viện Tiện ích độc lập (không phụ thuộc Chủ đề), chọn kích thước, xem trước rồi thêm vào màn hình chính. Luồng này cũng được dùng khi áp dụng phần Tiện ích của Chủ đề và tiện ích từ Tự thiết kế.
Loại tiện ích và nội dung hiển thị:
- Đồng hồ: giờ theo múi giờ và định dạng 12 hoặc 24 giờ của thiết bị.
- Lịch: ngày, thứ, tháng hiện tại; không đọc sự kiện cá nhân.
- Thời tiết: địa điểm, nhiệt độ, tình trạng thời tiết, thời điểm cập nhật; đơn vị độ C hoặc độ F.
- Pin: phần trăm pin và trạng thái sạc.
- Ảnh: một ảnh do người dùng chọn (đặc tả ở UC-010).
Kích thước: Small 2x2, Medium 4x2, Large 4x4. Ví dụ bản xem trước đồng hồ: 21:30 AM, 28 May, 2025.

**Tác nhân**

- Người dùng

**Điều kiện kích hoạt**

Người dùng nhấn Widgets ở màn Home.

**Điều kiện trước**

- Ứng dụng đã qua bước khởi đầu và đang ở màn Home.
- Có kết nối mạng hoặc mẫu tiện ích đã có trong bộ nhớ đệm.

**Điều kiện sau**

- Thành công: tiện ích hiển thị trên màn hình chính, cấu hình riêng được lưu và một mục được ghi vào nhóm Tiện ích của Của tôi.
- Thất bại hoặc chưa hoàn tất: màn hình chính không đổi, cấu hình đã chuẩn bị bị xóa, không ghi Của tôi.

**Luồng chính**

FIG-092 — Minh hoạ luồng Thêm tiện ích từ mẫu có sẵn

![Minh hoạ luồng Thêm tiện ích từ mẫu có sẵn](images/FIG-092.png)

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn lối vào Widgets. | 2 | Chuyển sang màn Widget. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Hiển thị khung chờ rồi lưới mẫu của tab Category đầu tiên. | ![Widget](images/FIG-054.png) |
| 5 | Nhấn một tab Category. | 6 | Tab được tô màu hồng, lưới mẫu lọc theo danh mục. | (cùng màn hình trên) |
| 7 | Nhấn ảnh xem trước của mẫu. | 8 | Hiển thị Loading trong lúc lấy tài nguyên mẫu. | (cùng màn hình trên) |
| 9 | — | 10 | Hiển thị bản xem trước Small 2x2 và nút Add Widget. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 11 | Vuốt ngang dãy bản xem trước. | 12 | Bản xem trước, nhãn kích thước và chỉ báo trang đổi theo kích thước đang chọn. | (cùng màn hình trên) |
| 13 | Nhấn nút Add Widget. | 14 | Nút Add Widget bị khóa, hiển thị Loading. | (cùng màn hình trên) |
| 15 | — | 16 | Hộp thoại xác nhận thêm tiện ích của hệ thống hiển thị trên màn Choose Size Widget. | (cùng màn hình trên) |
| 17 | Nhấn nút thêm trong hộp thoại hệ thống. | 18 | Hộp thoại đóng, tiện ích được đặt lên màn hình chính. | (cùng màn hình trên) |
| 19 | — | 20 | Hiển thị Set up Successfully!, nút Discover more và khối Top Themes For You. | ![Set up Successfully!](images/FIG-058.png) |

**Luồng thay thế**

**Back tại màn Widget**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Đóng màn Widget. | ![Widget](images/FIG-054.png) |
| 3 | — | 4 | Hiển thị màn Home. | ![Home](images/FIG-044.png) |

Quay về: bước 1 của luồng chính

**Back tại màn Choose Size Widget**

Rẽ từ: luồng chính – bước 11

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Đóng màn Choose Size Widget. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 3 | — | 4 | Hiển thị lưới mẫu của Category đang chọn. | ![Widget](images/FIG-054.png) |

Quay về: bước 4 của luồng chính

**Back tại màn Set up Successfully!**

Rẽ từ: luồng chính – bước 20

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Đóng màn Set up Successfully!. | ![Set up Successfully!](images/FIG-058.png) |
| 3 | — | 4 | Hiển thị thư viện Widget. | ![Widget](images/FIG-054.png) |

Quay về: bước 4 của luồng chính

**Nhấn Discover more**

Rẽ từ: luồng chính – bước 20

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Discover more. | 2 | Đóng màn thành công. | ![Set up Successfully!](images/FIG-058.png) |
| 3 | — | 4 | Mở danh sách Chủ đề theo UC-003. | — |

**Xem hướng dẫn thêm tiện ích**

Rẽ từ: luồng chính – bước 11

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn biểu tượng ? ở góc phải. | 2 | Hiển thị hướng dẫn thêm tiện ích vào màn hình chính. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 3 | Nhấn đóng hướng dẫn. | 4 | Quay lại màn Choose Size Widget với kích thước đang chọn. | (cùng màn hình trên) |

Quay về: bước 11 của luồng chính

**Thêm tiện ích thời tiết**

Rẽ từ: luồng chính – bước 13

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Add Widget. | 2 | Hiển thị màn giải thích lý do cần vị trí gần đúng kèm nút Tiếp tục và Để sau. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 3 | Nhấn nút Tiếp tục. | 4 | Màn giải thích đóng. | (cùng màn hình trên) |
| 5 | — | 6 | Hộp thoại quyền vị trí hiển thị. | (cùng màn hình trên) |

**Cấp quyền vị trí**

Rẽ từ: Thêm tiện ích thời tiết – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn cho phép. | 2 | Hộp thoại quyền đóng. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 3 | — | 4 | Lấy vị trí gần đúng và tiếp tục thêm tiện ích. | — |

Quay về: bước 16 của luồng chính

**Chọn Để sau**

Rẽ từ: Thêm tiện ích thời tiết – bước 1

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Để sau. | 2 | Hiển thị ô nhập thành phố thủ công, không mở hộp thoại quyền. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 3 | Nhập tên thành phố, nhấn Lưu. | 4 | Ô nhập đóng, tiếp tục thêm tiện ích. | (cùng màn hình trên) |

Quay về: bước 16 của luồng chính

**Rời ứng dụng khi chọn kích thước**

Rẽ từ: luồng chính – bước 11

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Home của thiết bị. | 2 | Ứng dụng vào nền. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 3 | — | 4 | Màn Choose Size Widget giữ nguyên trạng thái. | (cùng màn hình trên) |

Quay về: bước 11 của luồng chính

**Có cuộc gọi đến khi đang thêm**

Rẽ từ: luồng chính – bước 16

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Có cuộc gọi đến khi hộp thoại xác nhận đang hiển thị. | — |
| 3 | — | 4 | Hộp thoại xác nhận của hệ thống hiển thị lại. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |

Quay về: bước 16 của luồng chính

**Luồng ngoại lệ**

**Mất kết nối khi tải thư viện**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Mất kết nối khi tải danh sách mẫu và không có bộ nhớ đệm. | — |
| 3 | — | 4 | Hiển thị Whoops!, nút Go setting và Retry. | ![no internet](images/FIG-070.png) |
| 5 | Nhấn Retry. | 6 | Hệ thống tải lại danh sách mẫu. | (cùng màn hình trên) |

Quay về: bước 4 của luồng chính

**Tải thư viện quá lâu**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Yêu cầu tải danh sách mẫu quá 15 giây chưa phản hồi. | — |
| 3 | — | 4 | Thông báo lỗi và nút Retry trên màn Widget. | ![Widget](images/FIG-054.png) |

Quay về: bước 4 của luồng chính

**Danh mục chưa có mẫu**

Rẽ từ: luồng chính – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn tab Category. | 2 | Hiển thị thông báo chưa có nội dung kèm nút xem tất cả. | ![Widget](images/FIG-054.png) |
| 3 | Nhấn xem tất cả. | 4 | Hiển thị toàn bộ mẫu. | (cùng màn hình trên) |

Quay về: bước 4 của luồng chính

**Lỗi khi lấy tài nguyên mẫu**

Rẽ từ: luồng chính – bước 7

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | API trả lỗi hoặc mất mạng khi lấy tài nguyên mẫu chưa có trong bộ nhớ đệm. | — |
| 3 | — | 4 | Thông báo lỗi kèm Retry, lưới mẫu giữ nguyên. | ![Widget](images/FIG-054.png) |

Quay về: bước 7 của luồng chính

**Nhấn Add Widget liên tiếp**

Rẽ từ: luồng chính – bước 13

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nhanh nhiều lần nút Add Widget. | 2 | Nút Add Widget đã bị khóa sau lần nhấn đầu. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 3 | — | 4 | Chỉ xử lý lần nhấn đầu tiên. | — |

Quay về: bước 16 của luồng chính

**Trình khởi chạy không hỗ trợ**

Rẽ từ: luồng chính – bước 16

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Trình khởi chạy không hỗ trợ thêm tiện ích trực tiếp. | — |
| 3 | — | 4 | Hướng dẫn hiển thị trên màn Choose Size Widget. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |

**Không đủ bộ nhớ khi tạo**

Rẽ từ: luồng chính – bước 16

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Bộ nhớ trống không đủ để lưu cấu hình và tài nguyên tiện ích. | — |
| 3 | — | 4 | Thông báo lỗi, mẫu và kích thước giữ nguyên. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |

Quay về: bước 11 của luồng chính

**Hủy hộp thoại xác nhận**

Rẽ từ: luồng chính – bước 17

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn hủy trong hộp thoại. | 2 | Hộp thoại đóng. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 3 | — | 4 | Thông báo chưa thêm tiện ích, nút Add Widget bật lại. | (cùng màn hình trên) |

Quay về: bước 11 của luồng chính

**Màn hình chính không đủ chỗ**

Rẽ từ: luồng chính – bước 17

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Trình khởi chạy báo màn hình chính không đủ chỗ cho kích thước đã chọn. | — |
| 3 | — | 4 | Thông báo gợi ý, kích thước đang chọn giữ nguyên. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |

Quay về: bước 11 của luồng chính

**Không nhận được xác nhận**

Rẽ từ: luồng chính – bước 17

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Không nhận được xác nhận đã thêm từ hệ thống. | — |
| 3 | — | 4 | Thông báo lỗi kèm Retry. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |

Quay về: bước 11 của luồng chính

**Từ chối quyền vị trí**

Rẽ từ: Thêm tiện ích thời tiết – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn từ chối. | 2 | Hiển thị ô nhập thành phố thủ công. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 3 | Nhập tên thành phố, nhấn Lưu. | 4 | Ô nhập đóng, tiếp tục thêm tiện ích. | (cùng màn hình trên) |

Quay về: bước 16 của luồng chính

**Quyền vị trí bị từ chối vĩnh viễn**

Rẽ từ: Thêm tiện ích thời tiết – bước 1

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Quyền vị trí đã bị từ chối vĩnh viễn. | — |
| 3 | — | 4 | Hướng dẫn, nút mở Cài đặt và ô nhập thành phố. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 5 | Nhập tên thành phố, nhấn Lưu. | 6 | Tiếp tục thêm tiện ích. | (cùng màn hình trên) |

Quay về: bước 16 của luồng chính

**Quy tắc nghiệp vụ**

- Khi mở màn Choose Size Widget thì kích thước nhỏ nhất mà mẫu hỗ trợ mặc định ở trạng thái đã chọn.
- Nếu mẫu không khai báo hỗ trợ một kích thước thì kích thước đó bị vô hiệu hóa và không chọn được.
- Kích thước tiện ích theo ô lưới màn hình chính: Small 2x2, Medium 4x2, Large 4x4.
- Khi kích thước là Small thì tiện ích chỉ hiển thị thông tin cốt lõi; Medium hiển thị đầy đủ thông tin chính; Large hiển thị thêm thông tin bổ sung nếu mẫu có.
- Khi người dùng nhấn một mẫu thì chỉ lấy tài nguyên của mẫu đó.
- Nếu mẫu chưa lấy đủ tài nguyên hoặc thiếu cấu hình bắt buộc thì không tạo tiện ích.
- Nếu tiện ích là thời tiết thì phải có vị trí gần đúng hoặc thành phố nhập thủ công trước khi thêm.
- Khi hệ thống xác nhận đã thêm thì tiện ích được tính là thành công, cấu hình riêng được lưu và một mục được ghi vào nhóm Tiện ích của Của tôi.
- Nếu người dùng hủy hộp thoại xác nhận hoặc không nhận được xác nhận thì tiện ích chưa hoàn tất, cấu hình đã chuẩn bị bị xóa và không ghi Của tôi.
- Khi một tiện ích được thêm thì cấu hình của nó độc lập với mẫu trong thư viện, mục trong Của tôi và các tiện ích khác.
- Khi người dùng gỡ tiện ích khỏi màn hình chính thì cấu hình riêng của tiện ích đó bị xóa.
- Tiện ích thời tiết khi chưa có vị trí và thành phố dùng chung màn giải thích quyền vị trí như UC-002, có nút Tiếp tục và Để sau: Tiếp tục mở hộp thoại quyền của hệ thống; Để sau chuyển sang nhập thành phố thủ công, không hỏi quyền.
- Cấp quyền vị trí -> dùng vị trí gần đúng để lấy thời tiết; Từ chối -> chuyển sang nhập thành phố thủ công; Từ chối vĩnh viễn -> hiển thị hướng dẫn kèm nút mở Cài đặt, không hỏi lại.
- Danh sách mẫu gọi lấy dữ liệu lần đầu, lưu bộ nhớ đệm; khi ngoại tuyến chỉ hiển thị và cho thêm mẫu đã có trong bộ nhớ đệm.
- Thư viện chỉ hiển thị mẫu đã được xác nhận quyền sử dụng, cập nhật từ máy chủ không cần cập nhật ứng dụng.

**Yêu cầu phi chức năng**

- Tải danh sách mẫu hiển thị khung chờ; quá 15 giây chưa phản hồi thì coi là hết thời gian chờ và hiển thị lỗi kèm Retry.
- Lưới mẫu dùng ảnh thu nhỏ; ảnh đầy đủ và tài nguyên mẫu chỉ được lấy khi người dùng nhấn mẫu.
- Nút Add Widget bị khóa và hiển thị Loading trong suốt thời gian xử lý để chặn thao tác lặp.
- Mẫu và kích thước đã chọn được giữ khi xoay màn hình, ứng dụng vào nền rồi mở lại.
- Tiện ích tiếp tục hiển thị sau khi khởi động lại thiết bị; dữ liệu thời tiết và pin cập nhật theo lịch của hệ thống, không dùng dịch vụ nền thường trực.
- Vị trí gần đúng chỉ dùng để lấy thời tiết, không gửi cho công cụ phân tích hay quảng cáo; mọi kết nối máy chủ dùng HTTPS.
- Nút và tab có nhãn cho trình đọc màn hình, vùng chạm tối thiểu 48 x 48 dp.
- Quảng cáo không che hộp thoại xác nhận của hệ thống và không làm chậm việc thêm tiện ích.

**Kiểm tra dữ liệu (Validation)**

- Kích thước được chọn phải thuộc danh sách kích thước mà mẫu khai báo hỗ trợ.
- Tài nguyên mẫu phải được lấy đầy đủ trước khi gửi yêu cầu thêm tiện ích.
- Tiện ích thời tiết phải có vị trí gần đúng hoặc tên thành phố không rỗng sau khi bỏ khoảng trắng hai đầu.
- Bộ nhớ trống của thiết bị phải đủ để lưu cấu hình và tài nguyên của tiện ích.

**API/Dữ liệu**

| Tên | Đầu vào | Đầu ra | Tích hợp |
|---|---|---|---|
| Lấy danh mục và danh sách mẫu tiện ích | Mã Category, trang dữ liệu, ngôn ngữ giao diện. | Danh sách Category; danh sách mẫu gồm mã mẫu, tên, ảnh thu nhỏ, loại tiện ích, các kích thước hỗ trợ. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Lấy tài nguyên mẫu tiện ích | Mã mẫu được chọn. | Tài nguyên hiển thị của mẫu: ảnh nền, phông chữ, bố cục theo từng kích thước hỗ trợ. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Lấy dữ liệu thời tiết | Vị trí gần đúng hoặc tên thành phố, đơn vị độ C hoặc độ F. | Tên địa điểm, nhiệt độ, tình trạng thời tiết, thời điểm cập nhật. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Lưu cấu hình tiện ích và ghi Của tôi | Mã mẫu, kích thước, cấu hình bắt buộc, kết quả xác nhận của hệ thống. | Cấu hình riêng của tiện ích; mục mới trong nhóm Tiện ích của Của tôi kèm nguồn và thời điểm áp dụng. | Lưu trên máy |

**Sơ đồ luồng người dùng**

FIG-007 — Luồng Tiện ích: chọn mẫu, chọn kích thước và thêm tiện ích

![Luồng Tiện ích: chọn mẫu, chọn kích thước và thêm tiện ích](images/FIG-007.png)

```mermaid
flowchart TD
  N_START(("Bắt đầu"))
  S1(["Nhấn Widgets"])
  S2["Hiển thị thư viện Widget"]
  S3(["Chọn Category"])
  S4(["Chọn mẫu tiện ích"])
  S5["Hiển thị Choose Size Widget"]
  S6(["Chọn kích thước"])
  S7(["Nhấn Add Widget"])
  S8["Hiện hộp thoại xác nhận hệ thống"]
  S9(["Xác nhận thêm tiện ích"])
  S10["Hiển thị Set up Successfully!"]
  N_END(("Kết thúc"))
  F1S1(["Nhấn Back"])
  F1S2["Về màn Home"]
  F2S1(["Nhấn Back"])
  F2S2["Về màn Widget"]
  F3S1(["Nhấn Back"])
  F3S2["Về màn Widget"]
  F4S1(["Nhấn Discover more"])
  F4S2["Mở danh sách Chủ đề"]
  F5S1(["Nhấn nút hướng dẫn"])
  F5S2(["Đóng hướng dẫn"])
  F6S1(["Nhấn Add Widget mẫu thời tiết"])
  F6S2(["Nhấn Tiếp tục"])
  F6S3["Hiện hộp thoại quyền vị trí"]
  F7S1(["Cho phép vị trí"])
  F7S2["Tiếp tục thêm tiện ích"]
  F8S1(["Nhấn Để sau"])
  F8S2(["Nhập thành phố"])
  F9S1(["Rời ứng dụng"])
  F9S2["Giữ mẫu và kích thước"]
  F10S1["Có cuộc gọi đến"]
  F10S2["Tiếp tục bước xác nhận"]
  F11S1["Mất kết nối"]
  F11S2["Hiện màn no internet"]
  F11S3(["Nhấn Retry"])
  F12S1["Hết thời gian chờ"]
  F12S2["Hiện lỗi kèm Retry"]
  F13S1(["Chọn Category rỗng"])
  F13S2(["Nhấn xem tất cả"])
  F14S1["Lấy tài nguyên thất bại"]
  F14S2["Hiện lỗi kèm Retry"]
  F15S1(["Nhấn liên tiếp"])
  F15S2["Chặn thao tác trùng"]
  F16S1["Không hỗ trợ thêm trực tiếp"]
  F16S2["Hiện hướng dẫn thêm thủ công"]
  F17S1["Không đủ bộ nhớ"]
  F17S2["Hiện lỗi dung lượng"]
  F18S1(["Hủy xác nhận"])
  F18S2["Xóa cấu hình chuẩn bị"]
  F19S1["Không đủ chỗ"]
  F19S2["Hiện gợi ý dọn chỗ"]
  F20S1["Thiếu xác nhận hệ thống"]
  F20S2["Hiện lỗi kèm Retry"]
  F21S1(["Từ chối quyền vị trí"])
  F21S2(["Nhập thành phố"])
  F22S1["Quyền bị từ chối vĩnh viễn"]
  F22S2["Hiện hướng dẫn mở Cài đặt"]
  F22S3(["Nhập thành phố"])
  N_START --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> S6
  S6 --> S7
  S7 --> S8
  S8 --> S9
  S9 --> S10
  S10 --> N_END
  S2 -->|"Thay thế: Back tại màn Widget"| F1S1
  F1S1 --> F1S2
  F1S2 -.->|"Quay lại"| S1
  S6 -->|"Thay thế: Back tại màn Choose Size Widget"| F2S1
  F2S1 --> F2S2
  F2S2 -.->|"Quay lại"| S2
  S10 -->|"Thay thế: Back tại màn Set up Successfully!"| F3S1
  F3S1 --> F3S2
  F3S2 -.->|"Quay lại"| S2
  S10 -->|"Thay thế: Nhấn Discover more"| F4S1
  F4S1 --> F4S2
  F4S2 --> N_END
  S6 -->|"Thay thế: Xem hướng dẫn thêm tiện ích"| F5S1
  F5S1 --> F5S2
  F5S2 -.->|"Quay lại"| S6
  S7 -->|"Thay thế: Thêm tiện ích thời tiết"| F6S1
  F6S1 --> F6S2
  F6S2 --> F6S3
  F6S3 -->|"Thay thế: Cấp quyền vị trí"| F7S1
  F7S1 --> F7S2
  F7S2 -.->|"Quay lại"| S8
  F6S1 -->|"Thay thế: Chọn Để sau"| F8S1
  F8S1 --> F8S2
  F8S2 -.->|"Quay lại"| S8
  S6 -->|"Thay thế: Rời ứng dụng khi chọn kích thước"| F9S1
  F9S1 --> F9S2
  F9S2 -.->|"Quay lại"| S6
  S8 -->|"Thay thế: Có cuộc gọi đến khi đang thêm"| F10S1
  F10S1 --> F10S2
  F10S2 -.->|"Quay lại"| S8
  S2 -->|"Ngoại lệ: Mất kết nối khi tải thư viện"| F11S1
  F11S1 --> F11S2
  F11S2 --> F11S3
  F11S3 -.->|"Quay lại"| S2
  S2 -->|"Ngoại lệ: Tải thư viện quá lâu"| F12S1
  F12S1 --> F12S2
  F12S2 -.->|"Quay lại"| S2
  S3 -->|"Ngoại lệ: Danh mục chưa có mẫu"| F13S1
  F13S1 --> F13S2
  F13S2 -.->|"Quay lại"| S2
  S4 -->|"Ngoại lệ: Lỗi khi lấy tài nguyên mẫu"| F14S1
  F14S1 --> F14S2
  F14S2 -.->|"Quay lại"| S4
  S7 -->|"Ngoại lệ: Nhấn Add Widget liên tiếp"| F15S1
  F15S1 --> F15S2
  F15S2 -.->|"Quay lại"| S8
  S8 -->|"Ngoại lệ: Trình khởi chạy không hỗ trợ"| F16S1
  F16S1 --> F16S2
  F16S2 --> N_END
  S8 -->|"Ngoại lệ: Không đủ bộ nhớ khi tạo"| F17S1
  F17S1 --> F17S2
  F17S2 -.->|"Quay lại"| S6
  S9 -->|"Ngoại lệ: Hủy hộp thoại xác nhận"| F18S1
  F18S1 --> F18S2
  F18S2 -.->|"Quay lại"| S6
  S9 -->|"Ngoại lệ: Màn hình chính không đủ chỗ"| F19S1
  F19S1 --> F19S2
  F19S2 -.->|"Quay lại"| S6
  S9 -->|"Ngoại lệ: Không nhận được xác nhận"| F20S1
  F20S1 --> F20S2
  F20S2 -.->|"Quay lại"| S6
  F6S3 -->|"Ngoại lệ: Từ chối quyền vị trí"| F21S1
  F21S1 --> F21S2
  F21S2 -.->|"Quay lại"| S8
  F6S1 -->|"Ngoại lệ: Quyền vị trí bị từ chối vĩnh viễn"| F22S1
  F22S1 --> F22S2
  F22S2 --> F22S3
  F22S3 -.->|"Quay lại"| S8
```

**Screen Description**

| Màn | Mô tả màn hình | Giao diện |
|---|---|---|
| Home | - Màn Home là màn chính của ứng dụng, chứa lối vào các thư viện.<br>- Nội dung chính: tiêu đề Themes Pack, Get Theme, lối vào Icons Set, DIY Icons, Widgets, Wallpaper, các tab Category.<br><br>Widgets:<br>- User nhấn Widgets → hệ thống mở màn Widget.<br>- Nút Widgets luôn ở trạng thái bật.<br><br>Back:<br>- User nhấn Back → hiển thị hộp thoại Quit App. | ![Home - màn hình chính với Get Theme, Icons Set, DIY Icons, Widgets, Wallpaper](images/FIG-044.png) |
| Widget | - Màn Widget là thư viện Tiện ích độc lập để chọn mẫu tiện ích.<br>- Nội dung chính: tiêu đề Widget, thanh tab Category (tab đang chọn tô màu hồng), lưới ảnh xem trước mẫu theo dạng ô vuông và ô ngang.<br><br>Category:<br>- User nhấn một tab Category → hệ thống lọc lưới mẫu theo danh mục đó.<br>- Tab Category đầu tiên mặc định ở trạng thái đã chọn.<br><br>Mẫu tiện ích:<br>- User nhấn một mẫu → hệ thống lấy tài nguyên của riêng mẫu đó và mở màn Choose Size Widget.<br><br>Loading:<br>- Trong thời gian tải danh sách → hiển thị khung chờ.<br>- Trong thời gian lấy tài nguyên mẫu → hiển thị Loading, khóa thao tác nhấn mẫu khác.<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm Retry; Retry → gọi lại yêu cầu vừa thất bại.<br>- Danh mục rỗng → hiển thị thông báo chưa có nội dung kèm nút xem tất cả.<br><br>Back:<br>- User nhấn Back → quay về màn Home. | ![Widget - thư viện Tiện ích theo Category](images/FIG-054.png) |
| Choose Size Widget - Small 2x2 | - Màn Choose Size Widget cho chọn kích thước và xem trước tiện ích trước khi thêm.<br>- Nội dung chính: tiêu đề Choose Size Widget, nút ?, dãy bản xem trước vuốt ngang (ví dụ 21:30 AM, 28 May, 2025), nhãn kích thước, chỉ báo trang 3 chấm.<br>+ Small 2x2<br>+ Medium 4x2<br>+ Large 4x4<br><br>Chọn kích thước:<br>- User vuốt ngang → bản xem trước, nhãn kích thước và chỉ báo trang đổi theo kích thước.<br>- Kích thước mẫu không hỗ trợ → hiển thị mờ, không chọn được.<br><br>Add Widget:<br>- User nhấn Add Widget → hệ thống kiểm tra điều kiện tạo rồi gửi yêu cầu thêm tiện ích tới trình khởi chạy.<br>- Mẫu thời tiết chưa có vị trí và thành phố → hiển thị màn giải thích quyền vị trí kèm nút Tiếp tục và Để sau.<br>- Trong thời gian xử lý → hiển thị Loading, khóa nút Add Widget. Thành công → mở màn Set up Successfully!. Thất bại → hiển thị lỗi kèm Retry.<br><br>Tiếp tục:<br>- User nhấn Tiếp tục trên màn giải thích → hệ thống mở hộp thoại xin quyền vị trí gần đúng.<br><br>Để sau:<br>- User nhấn Để sau trên màn giải thích → hệ thống hiển thị ô nhập thành phố thủ công.<br><br>?:<br>- User nhấn ? → hiển thị hướng dẫn thêm tiện ích vào màn hình chính.<br><br>Back:<br>- User nhấn Back → quay về màn Widget, bỏ kích thước đã chọn. | ![Choose Size Widget - kích thước Small 2x2](images/FIG-055.png) |
| Choose Size Widget - Medium 4x2 | - Trạng thái màn Choose Size Widget khi đang chọn kích thước Medium 4x2.<br>- Nội dung chính: bản xem trước dạng ngang 4x2, nhãn Medium 4x2, chấm giữa của chỉ báo trang được tô màu.<br><br>Add Widget:<br>- User nhấn Add Widget → thêm tiện ích kích thước Medium 4x2, xử lý như trạng thái Small 2x2.<br><br>Back:<br>- User nhấn Back → quay về màn Widget. | ![Choose Size Widget - kích thước Medium 4x2](images/FIG-056.png) |
| Choose Size Widget - Large 4x4 | - Trạng thái màn Choose Size Widget khi đang chọn kích thước Large 4x4.<br>- Nội dung chính: bản xem trước dạng vuông lớn 4x4, nhãn Large 4x4, chấm cuối của chỉ báo trang được tô màu.<br><br>Add Widget:<br>- User nhấn Add Widget → thêm tiện ích kích thước Large 4x4, xử lý như trạng thái Small 2x2.<br><br>Back:<br>- User nhấn Back → quay về màn Widget. | ![Choose Size Widget - kích thước Large 4x4](images/FIG-057.png) |
| Set up Successfully! | - Màn Set up Successfully! xác nhận tiện ích đã được thêm vào màn hình chính.<br>- Nội dung chính: hình minh họa dấu tích, tiêu đề Set up Successfully!, dòng phụ Shortcut added on home screen., nút Discover more, khối Top Themes For You gồm các thẻ Chủ đề gợi ý cuộn ngang.<br><br>Discover more:<br>- User nhấn Discover more → mở danh sách Chủ đề.<br><br>Top Themes For You:<br>- User nhấn một thẻ Chủ đề → mở chi tiết Chủ đề đó.<br><br>Loading:<br>- Trong thời gian tải Top Themes For You → hiển thị biểu tượng Loading trên từng thẻ.<br><br>Error:<br>- Tải Top Themes For You thất bại → ẩn khối Top Themes For You, thông báo thành công giữ nguyên.<br><br>Back:<br>- User nhấn Back → quay về màn Widget. | ![Set up Successfully! - thêm tiện ích thành công](images/FIG-058.png) |
| no internet | - Màn no internet báo không có kết nối mạng khi tải dữ liệu.<br>- Nội dung chính: hình minh họa Wi-Fi lỗi, tiêu đề Whoops!, dòng No internet connection was found. Check you connection of try again, nút Go setting.<br><br>Go setting:<br>- User nhấn Go setting → mở cài đặt mạng của thiết bị.<br><br>Retry:<br>- User nhấn Retry → gọi lại yêu cầu vừa thất bại; thành công → quay lại màn đang thao tác.<br><br>Back:<br>- User nhấn Back → quay về màn trước đó. | ![no internet - Whoops! không có kết nối mạng](images/FIG-070.png) |

### 4.10 UC-010 — Thêm tiện ích bằng ảnh tải lên

**Mục tiêu**

Tạo tiện ích Ảnh hoặc tiện ích có nền ảnh từ ảnh người dùng chọn trên thiết bị và thêm vào màn hình chính.

**Mô tả**

Người dùng chọn một ảnh trên thiết bị qua trình chọn ảnh của hệ thống để làm nội dung tiện ích Ảnh hoặc làm nền cho mẫu hỗ trợ nền ảnh, chọn kích thước, cắt ảnh theo tỷ lệ kích thước rồi thêm vào màn hình chính.
Dữ liệu sử dụng:
- Ảnh tĩnh định dạng JPEG, PNG, WebP do người dùng chọn.
- Kích thước: Small 2x2, Medium 4x2, Large 4x4.
- Vùng cắt ảnh theo tỷ lệ kích thước đã chọn.
Ảnh được sao chép và thu nhỏ vào vùng lưu trữ riêng của ứng dụng, không tải lên máy chủ.

**Tác nhân**

- Người dùng

**Điều kiện kích hoạt**

Người dùng nhấn Tải ảnh lên ở màn Widget.

**Điều kiện trước**

- Người dùng đang ở màn Widget.
- Thiết bị có trình chọn ảnh của hệ thống.

**Điều kiện sau**

- Thành công: tiện ích dùng ảnh hiển thị trên màn hình chính, bản sao ảnh và cấu hình riêng được lưu, một mục được ghi vào nhóm Tiện ích của Của tôi.
- Thất bại hoặc chưa hoàn tất: màn hình chính không đổi, cấu hình và bản sao ảnh đã chuẩn bị bị xóa, không ghi Của tôi.

**Luồng chính**

FIG-093 — Minh hoạ luồng Thêm tiện ích bằng ảnh tải lên

![Minh hoạ luồng Thêm tiện ích bằng ảnh tải lên](images/FIG-093.png)

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn lối vào Widgets. | 2 | Chuyển sang màn Widget. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Hiển thị khung chờ rồi lưới mẫu. | ![Widget](images/FIG-054.png) |
| 5 | Nhấn nút Tải ảnh lên. | 6 | Mở trình chọn ảnh của hệ thống. | (cùng màn hình trên) |
| 7 | — | 8 | Mở trình chọn ảnh của hệ thống. | — |
| 9 | Nhấn một ảnh trong trình chọn ảnh. | 10 | Trình chọn ảnh đóng, hiển thị Loading trong lúc kiểm tra ảnh. | ![Widget](images/FIG-054.png) |
| 11 | — | 12 | Hiển thị các kích thước Small 2x2, Medium 4x2, Large 4x4 với Small 2x2 được chọn sẵn. | — |
| 13 | Nhấn một kích thước. | 14 | Kích thước vừa chọn được tô sáng. | ![Widget](images/FIG-054.png) |
| 15 | — | 16 | Khung cắt căn giữa ảnh, phủ kín khung. | — |
| 17 | Thao tác kéo, chụm tay trên ảnh; nhấn Add Widget. | 18 | Nút Add Widget bị khóa, hiển thị Loading. | ![Widget](images/FIG-054.png) |
| 19 | — | 20 | Loading rồi hộp thoại xác nhận của hệ thống. | — |
| 21 | Nhấn nút thêm trong hộp thoại hệ thống. | 22 | Hộp thoại đóng, hiển thị Loading. | ![Widget](images/FIG-054.png) |
| 23 | — | 24 | Hiển thị Set up Successfully!, nút Discover more và Top Themes For You. | ![Set up Successfully!](images/FIG-058.png) |

**Luồng thay thế**

**Biến thể nền ảnh cho mẫu**

Rẽ từ: luồng chính – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn mẫu có hỗ trợ nền ảnh. | 2 | Hiển thị lựa chọn đổi nền bằng ảnh. | ![Widget](images/FIG-054.png) |
| 3 | Nhấn đổi nền bằng ảnh. | 4 | Mở trình chọn ảnh, ảnh được chọn dùng làm nền cho mẫu. | (cùng màn hình trên) |

Quay về: bước 8 của luồng chính

**Đóng trình chọn ảnh**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Back trong trình chọn ảnh. | 2 | Trình chọn ảnh đóng. | ![Widget](images/FIG-054.png) |
| 3 | — | 4 | Màn Widget giữ nguyên trạng thái. | (cùng màn hình trên) |

Quay về: bước 4 của luồng chính

**Đổi kích thước sau khi cắt**

Rẽ từ: luồng chính – bước 17

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn kích thước khác. | 2 | Kích thước mới được tô sáng. | ![Widget](images/FIG-054.png) |
| 3 | — | 4 | Khung cắt mới theo tỷ lệ kích thước vừa chọn. | — |

Quay về: bước 16 của luồng chính

**Back tại bước cắt ảnh**

Rẽ từ: luồng chính – bước 17

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Khung cắt ảnh đóng. | ![Widget](images/FIG-054.png) |
| 3 | — | 4 | Hiển thị lại các kích thước. | — |

Quay về: bước 12 của luồng chính

**Back tại màn Widget**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Đóng màn Widget. | ![Widget](images/FIG-054.png) |
| 3 | — | 4 | Hiển thị màn Home. | ![Home](images/FIG-044.png) |

Quay về: bước 1 của luồng chính

**Back tại màn Set up Successfully!**

Rẽ từ: luồng chính – bước 24

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Đóng màn thành công. | ![Set up Successfully!](images/FIG-058.png) |
| 3 | — | 4 | Hiển thị thư viện Widget. | ![Widget](images/FIG-054.png) |

Quay về: bước 4 của luồng chính

**Nhấn Discover more**

Rẽ từ: luồng chính – bước 24

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Discover more. | 2 | Đóng màn thành công. | ![Set up Successfully!](images/FIG-058.png) |
| 3 | — | 4 | Mở danh sách Chủ đề theo UC-003. | — |

**Rời ứng dụng khi đang cắt ảnh**

Rẽ từ: luồng chính – bước 17

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Home của thiết bị. | 2 | Ứng dụng vào nền. | ![Widget](images/FIG-054.png) |
| 3 | — | 4 | Bước cắt ảnh giữ nguyên trạng thái. | — |

Quay về: bước 16 của luồng chính

**Có cuộc gọi đến khi đang thêm**

Rẽ từ: luồng chính – bước 20

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Có cuộc gọi đến khi hộp thoại xác nhận đang hiển thị. | — |
| 3 | — | 4 | Hộp thoại xác nhận hiển thị lại. | — |

Quay về: bước 20 của luồng chính

**Luồng ngoại lệ**

**Ảnh hỏng hoặc không hỗ trợ**

Rẽ từ: luồng chính – bước 9

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn một ảnh trong trình chọn ảnh. | 2 | Trình chọn ảnh đóng, hiển thị Loading trong lúc kiểm tra ảnh. | ![Widget](images/FIG-054.png) |
| 3 | — | 4 | Thông báo lỗi trên màn Widget kèm nút chọn ảnh khác. | (cùng màn hình trên) |

Quay về: bước 8 của luồng chính

**Không truy cập được ảnh**

Rẽ từ: luồng chính – bước 9

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn ảnh lưu trên dịch vụ lưu trữ trực tuyến. | 2 | Trình chọn ảnh đóng, hiển thị Loading. | ![Widget](images/FIG-054.png) |
| 3 | — | 4 | Thông báo lỗi kèm nút chọn ảnh khác. | (cùng màn hình trên) |

Quay về: bước 8 của luồng chính

**Thiết bị chưa có ảnh**

Rẽ từ: luồng chính – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Tải ảnh lên. | 2 | Trình chọn ảnh mở với danh sách trống. | ![Widget](images/FIG-054.png) |
| 3 | — | 4 | Thông báo chưa có ảnh trên màn Widget. | (cùng màn hình trên) |

Quay về: bước 4 của luồng chính

**Không đủ bộ nhớ khi sao chép ảnh**

Rẽ từ: luồng chính – bước 12

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Sao chép ảnh thất bại khi bộ nhớ trống của thiết bị không đủ. | — |
| 3 | — | 4 | Thông báo lỗi trên màn Widget. | ![Widget](images/FIG-054.png) |

Quay về: bước 4 của luồng chính

**Mất kết nối khi tải thư viện**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Mất kết nối khi tải màn Widget và không có bộ nhớ đệm. | — |
| 3 | — | 4 | Hiển thị Whoops!, Go setting và Retry. | ![no internet](images/FIG-070.png) |
| 5 | Nhấn Retry. | 6 | Tải lại màn Widget. | (cùng màn hình trên) |

Quay về: bước 4 của luồng chính

**Tải thư viện quá lâu**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Yêu cầu tải màn Widget quá 15 giây chưa phản hồi. | — |
| 3 | — | 4 | Thông báo lỗi kèm Retry. | ![Widget](images/FIG-054.png) |
| 5 | Nhấn nút Retry. | 6 | Hiển thị khung chờ, tải lại lưới mẫu. | (cùng màn hình trên) |

Quay về: bước 4 của luồng chính

**Nhấn Add Widget liên tiếp**

Rẽ từ: luồng chính – bước 17

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nhanh nhiều lần nút Add Widget. | 2 | Nút Add Widget bị khóa sau lần nhấn đầu. | ![Widget](images/FIG-054.png) |
| 3 | — | 4 | Khóa nút sau lần nhấn đầu và chỉ xử lý một yêu cầu. | — |

Quay về: bước 20 của luồng chính

**Trình khởi chạy không hỗ trợ**

Rẽ từ: luồng chính – bước 20

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Nhận phản hồi không hỗ trợ thêm tiện ích trực tiếp từ trình khởi chạy khi gửi yêu cầu thêm. | — |
| 3 | — | 4 | Hiển thị hướng dẫn thêm từ danh sách tiện ích của hệ thống, không ghi Của tôi. | — |

**Hủy hộp thoại xác nhận**

Rẽ từ: luồng chính – bước 21

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn hủy trong hộp thoại. | 2 | Hộp thoại đóng. | ![Widget](images/FIG-054.png) |
| 3 | — | 4 | Thông báo chưa thêm tiện ích, nút Add Widget bật lại. | — |

Quay về: bước 16 của luồng chính

**Màn hình chính không đủ chỗ**

Rẽ từ: luồng chính – bước 21

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Nhận báo lỗi không đủ chỗ trên màn hình chính từ trình khởi chạy sau khi người dùng xác nhận thêm. | — |
| 3 | — | 4 | Thông báo gợi ý, quay về bước chọn kích thước. | — |

Quay về: bước 12 của luồng chính

**Quy tắc nghiệp vụ**

- Ảnh chỉ được chọn qua trình chọn ảnh của hệ thống; ứng dụng không yêu cầu quyền đọc toàn bộ thư viện ảnh.
- Nếu ảnh không phải ảnh tĩnh JPEG, PNG hoặc WebP thì không tạo tiện ích.
- Khi ảnh hợp lệ thì ảnh được sao chép và thu nhỏ vào vùng lưu trữ riêng, chỉ dùng cho tiện ích đó, không tải lên máy chủ và không đưa vào dữ liệu phân tích.
- Khi chọn kích thước thì ảnh được cắt theo tỷ lệ kích thước đó; nếu đổi kích thước thì phải cắt lại.
- Kích thước mặc định ở trạng thái Small 2x2 khi vừa chọn xong ảnh.
- Nút Add Widget mặc định ở trạng thái tắt và chỉ bật khi đã có ảnh hợp lệ và vùng cắt.
- Khi hệ thống xác nhận đã thêm thì tiện ích thành công, bản sao ảnh và cấu hình riêng được lưu và một mục được ghi vào nhóm Tiện ích của Của tôi.
- Nếu tiện ích chưa hoàn tất thì cấu hình và bản sao ảnh đã chuẩn bị bị xóa, không ghi Của tôi.
- Nếu ảnh gốc trên thiết bị bị xóa thì tiện ích vẫn dùng bản sao riêng đã lưu trong ứng dụng.
- Khi người dùng gỡ tiện ích khỏi màn hình chính thì bản sao ảnh và cấu hình riêng của tiện ích đó bị xóa.

**Yêu cầu phi chức năng**

- Sao chép, thu nhỏ ảnh và lưu tiện ích hiển thị Loading, nút Add Widget bị khóa trong thời gian xử lý.
- Khung cắt phản hồi thao tác kéo và phóng to không giật, ảnh sau khi cắt không bị méo.
- Bản sao ảnh lưu trong vùng lưu trữ riêng, không xuất hiện trong thư viện ảnh của thiết bị và bị xóa khi gỡ cài đặt ứng dụng.
- Ảnh, kích thước và vùng cắt được giữ khi xoay màn hình, ứng dụng vào nền rồi mở lại.
- Tạo tiện ích từ ảnh trên thiết bị dùng được khi ngoại tuyến.
- Nút và khung cắt có nhãn cho trình đọc màn hình, vùng chạm tối thiểu 48 x 48 dp.

**Kiểm tra dữ liệu (Validation)**

- Ảnh phải là ảnh tĩnh định dạng JPEG, PNG hoặc WebP và đọc được.
- Kích thước phải là Small 2x2, Medium 4x2 hoặc Large 4x4 và được mẫu hỗ trợ khi dùng làm nền mẫu.
- Vùng cắt phải phủ kín khung theo đúng tỷ lệ kích thước đã chọn.
- Bộ nhớ trống phải đủ để lưu bản sao ảnh và cấu hình tiện ích.

**API/Dữ liệu**

| Tên | Đầu vào | Đầu ra | Tích hợp |
|---|---|---|---|
| Lấy danh sách mẫu hỗ trợ nền ảnh | Mã Category, ngôn ngữ giao diện. | Danh sách mẫu kèm cờ hỗ trợ nền ảnh và các kích thước hỗ trợ. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Lưu bản sao ảnh và cấu hình tiện ích | Ảnh đã chọn, kích thước, vùng cắt, mã mẫu khi dùng làm nền. | Bản sao ảnh đã thu nhỏ trong vùng lưu trữ riêng, cấu hình riêng của tiện ích, mục mới trong nhóm Tiện ích của Của tôi. | Lưu trên máy |

**Sơ đồ luồng người dùng**

FIG-078 — Sơ đồ luồng người dùng (hệ thống tự vẽ từ use case)

![Sơ đồ luồng người dùng (hệ thống tự vẽ từ use case)](images/FIG-078.png)

```mermaid
flowchart TD
  N_START(("Bắt đầu"))
  S1(["Nhấn Widgets"])
  S2["Hiển thị thư viện Widget"]
  S3(["Nhấn Tải ảnh lên"])
  S4["Mở trình chọn ảnh"]
  S5(["Chọn ảnh"])
  S6["Hiển thị chọn kích thước"]
  S7(["Chọn kích thước"])
  S8["Hiển thị khung cắt ảnh"]
  S9(["Cắt ảnh và nhấn Add Widget"])
  S10["Hiện hộp thoại xác nhận hệ thống"]
  S11(["Xác nhận thêm tiện ích"])
  S12["Hiển thị Set up Successfully!"]
  N_END(("Kết thúc"))
  F1S1(["Chọn mẫu hỗ trợ nền ảnh"])
  F1S2(["Nhấn đổi nền bằng ảnh"])
  F2S1(["Đóng trình chọn ảnh"])
  F2S2["Về màn Widget"]
  F3S1(["Đổi kích thước"])
  F3S2["Yêu cầu cắt lại"]
  F4S1(["Nhấn Back"])
  F4S2["Về bước chọn kích thước"]
  F5S1(["Nhấn Back"])
  F5S2["Về màn Home"]
  F6S1(["Nhấn Back"])
  F6S2["Về màn Widget"]
  F7S1(["Nhấn Discover more"])
  F7S2["Mở danh sách Chủ đề"]
  F8S1(["Rời ứng dụng"])
  F8S2["Giữ trạng thái cắt ảnh"]
  F9S1["Có cuộc gọi đến"]
  F9S2["Tiếp tục bước xác nhận"]
  F10S1(["Chọn ảnh không hợp lệ"])
  F10S2["Hiện lỗi định dạng"]
  F11S1(["Chọn ảnh không đọc được"])
  F11S2["Hiện lỗi truy cập ảnh"]
  F12S1(["Nhấn Tải ảnh lên"])
  F12S2["Hiện thông báo chưa có ảnh"]
  F13S1["Sao chép ảnh thất bại"]
  F13S2["Hiện lỗi dung lượng"]
  F14S1["Mất kết nối"]
  F14S2["Hiện màn no internet"]
  F14S3(["Nhấn Retry"])
  F15S1["Hết thời gian chờ"]
  F15S2["Hiện lỗi kèm Retry"]
  F15S3(["Nhấn Retry"])
  F16S1(["Nhấn liên tiếp"])
  F16S2["Chặn thao tác trùng"]
  F17S1["Không hỗ trợ thêm trực tiếp"]
  F17S2["Hiện hướng dẫn thêm thủ công"]
  F18S1(["Hủy xác nhận"])
  F18S2["Xóa dữ liệu chuẩn bị"]
  F19S1["Không đủ chỗ"]
  F19S2["Hiện gợi ý dọn chỗ"]
  N_START --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> S6
  S6 --> S7
  S7 --> S8
  S8 --> S9
  S9 --> S10
  S10 --> S11
  S11 --> S12
  S12 --> N_END
  S3 -->|"Thay thế: Biến thể nền ảnh cho mẫu"| F1S1
  F1S1 --> F1S2
  F1S2 -.->|"Quay lại"| S4
  S4 -->|"Thay thế: Đóng trình chọn ảnh"| F2S1
  F2S1 --> F2S2
  F2S2 -.->|"Quay lại"| S2
  S9 -->|"Thay thế: Đổi kích thước sau khi cắt"| F3S1
  F3S1 --> F3S2
  F3S2 -.->|"Quay lại"| S8
  S9 -->|"Thay thế: Back tại bước cắt ảnh"| F4S1
  F4S1 --> F4S2
  F4S2 -.->|"Quay lại"| S6
  S2 -->|"Thay thế: Back tại màn Widget"| F5S1
  F5S1 --> F5S2
  F5S2 -.->|"Quay lại"| S1
  S12 -->|"Thay thế: Back tại màn Set up Successfully!"| F6S1
  F6S1 --> F6S2
  F6S2 -.->|"Quay lại"| S2
  S12 -->|"Thay thế: Nhấn Discover more"| F7S1
  F7S1 --> F7S2
  F7S2 --> N_END
  S9 -->|"Thay thế: Rời ứng dụng khi đang cắt ảnh"| F8S1
  F8S1 --> F8S2
  F8S2 -.->|"Quay lại"| S8
  S10 -->|"Thay thế: Có cuộc gọi đến khi đang thêm"| F9S1
  F9S1 --> F9S2
  F9S2 -.->|"Quay lại"| S10
  S5 -->|"Ngoại lệ: Ảnh hỏng hoặc không hỗ trợ"| F10S1
  F10S1 --> F10S2
  F10S2 -.->|"Quay lại"| S4
  S5 -->|"Ngoại lệ: Không truy cập được ảnh"| F11S1
  F11S1 --> F11S2
  F11S2 -.->|"Quay lại"| S4
  S3 -->|"Ngoại lệ: Thiết bị chưa có ảnh"| F12S1
  F12S1 --> F12S2
  F12S2 -.->|"Quay lại"| S2
  S6 -->|"Ngoại lệ: Không đủ bộ nhớ khi sao chép ảnh"| F13S1
  F13S1 --> F13S2
  F13S2 -.->|"Quay lại"| S2
  S2 -->|"Ngoại lệ: Mất kết nối khi tải thư viện"| F14S1
  F14S1 --> F14S2
  F14S2 --> F14S3
  F14S3 -.->|"Quay lại"| S2
  S2 -->|"Ngoại lệ: Tải thư viện quá lâu"| F15S1
  F15S1 --> F15S2
  F15S2 --> F15S3
  F15S3 -.->|"Quay lại"| S2
  S9 -->|"Ngoại lệ: Nhấn Add Widget liên tiếp"| F16S1
  F16S1 --> F16S2
  F16S2 -.->|"Quay lại"| S10
  S10 -->|"Ngoại lệ: Trình khởi chạy không hỗ trợ"| F17S1
  F17S1 --> F17S2
  F17S2 --> N_END
  S11 -->|"Ngoại lệ: Hủy hộp thoại xác nhận"| F18S1
  F18S1 --> F18S2
  F18S2 -.->|"Quay lại"| S8
  S11 -->|"Ngoại lệ: Màn hình chính không đủ chỗ"| F19S1
  F19S1 --> F19S2
  F19S2 -.->|"Quay lại"| S6
```

**Screen Description**

| Màn | Mô tả màn hình | Giao diện |
|---|---|---|
| Home | - Màn Home là màn chính của ứng dụng, chứa lối vào các thư viện.<br>- Nội dung chính: tiêu đề Themes Pack, Get Theme, lối vào Icons Set, DIY Icons, Widgets, Wallpaper, các tab Category.<br><br>Widgets:<br>- User nhấn Widgets → hệ thống mở màn Widget.<br><br>Back:<br>- User nhấn Back → hiển thị hộp thoại Quit App. | ![Home - màn hình chính với Get Theme, Icons Set, DIY Icons, Widgets, Wallpaper](images/FIG-044.png) |
| Widget | - Màn Widget là thư viện mẫu tiện ích và là lối vào tạo tiện ích từ ảnh tải lên.<br>- Nội dung chính: tiêu đề Widget, tab Category, lưới mẫu tiện ích, lối vào Tải ảnh lên.<br>- Sau khi chọn ảnh: bước chọn kích thước Small 2x2, Medium 4x2, Large 4x4, khung cắt ảnh theo tỷ lệ kích thước và nút Add Widget.<br><br>Tải ảnh lên:<br>- User nhấn Tải ảnh lên → hệ thống mở trình chọn ảnh của hệ thống.<br>- Ảnh không hợp lệ → hiển thị lỗi kèm nút chọn ảnh khác.<br><br>Chọn kích thước:<br>- User nhấn một kích thước → hệ thống hiển thị khung cắt theo tỷ lệ kích thước đó.<br>- Small 2x2 được chọn sẵn khi vừa chọn xong ảnh.<br><br>Add Widget:<br>- User nhấn Add Widget → hệ thống lưu ảnh đã cắt và gửi yêu cầu thêm tiện ích tới trình khởi chạy.<br>- Nút Add Widget chỉ bật khi đã có ảnh hợp lệ và vùng cắt, bị khóa sau lần nhấn đầu.<br>- Trong thời gian xử lý → hiển thị Loading. Thành công → mở màn Set up Successfully!. Thất bại → hiển thị lỗi kèm Retry.<br><br>Loading:<br>- Trong thời gian tải danh sách → hiển thị khung chờ.<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm Retry; Retry → gọi lại yêu cầu tải.<br><br>Back:<br>- User nhấn Back tại bước cắt ảnh → quay về bước chọn kích thước, giữ ảnh đã chọn.<br>- User nhấn Back tại màn Widget → quay về màn Home. | ![Widget - thư viện Tiện ích theo Category](images/FIG-054.png) |
| Set up Successfully! | - Màn Set up Successfully! xác nhận tiện ích ảnh đã được thêm vào màn hình chính.<br>- Nội dung chính: hình minh họa dấu tích, tiêu đề Set up Successfully!, dòng phụ Shortcut added on home screen., nút Discover more, khối Top Themes For You.<br><br>Discover more:<br>- User nhấn Discover more → mở danh sách Chủ đề.<br><br>Back:<br>- User nhấn Back → quay về màn Widget. | ![Set up Successfully! - thêm tiện ích thành công](images/FIG-058.png) |
| no internet | - Màn no internet báo không có kết nối mạng khi tải màn Widget.<br>- Nội dung chính: tiêu đề Whoops!, dòng No internet connection was found. Check you connection of try again, nút Go setting.<br><br>Go setting:<br>- User nhấn Go setting → mở cài đặt mạng của thiết bị.<br><br>Retry:<br>- User nhấn Retry → tải lại màn Widget.<br><br>Back:<br>- User nhấn Back → quay về màn Home. | ![no internet - Whoops! không có kết nối mạng](images/FIG-070.png) |

### 4.11 UC-011 — Chỉnh sửa tiện ích đã thêm

**Mục tiêu**

Cho phép người dùng sửa cấu hình của một tiện ích đang hiển thị trên màn hình chính mà không ảnh hưởng tiện ích khác.

**Mô tả**

Người dùng nhấn vào tiện ích đã thêm trên màn hình chính để mở màn chỉnh sửa tiện ích đó. Nội dung chỉnh sửa theo loại tiện ích:
- Ảnh: đổi ảnh, cắt lại theo tỷ lệ kích thước hiện tại.
- Thời tiết: đổi thành phố, chọn đơn vị độ C hoặc độ F.
- Đồng hồ, Lịch, Pin: xem bản xem trước theo cấu hình hiện tại.
Thay đổi chỉ áp dụng cho chính tiện ích được nhấn; mục trong Của tôi, mẫu trong thư viện và thiết kế gốc không đổi.

**Tác nhân**

- Người dùng

**Điều kiện kích hoạt**

Người dùng nhấn vào một tiện ích của ứng dụng trên màn hình chính thiết bị.

**Điều kiện trước**

- Tiện ích đã được thêm thành công và đang hiển thị trên màn hình chính.
- Cấu hình riêng của tiện ích còn trên thiết bị.

**Điều kiện sau**

- Thành công: cấu hình riêng của tiện ích được cập nhật, tiện ích trên màn hình chính hiển thị theo cấu hình mới.
- Thất bại hoặc bỏ thay đổi: tiện ích giữ nguyên cấu hình trước đó.

**Luồng chính**

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn vào tiện ích. | 2 | Hiển thị bản xem trước và các trường cấu hình theo loại tiện ích. | — |
| 3 | Chỉnh trường cấu hình theo loại tiện ích. | 4 | Bản xem trước đổi theo cấu hình mới, nút Lưu bật. | — |
| 5 | Nhấn nút Lưu. | 6 | Loading, nút Lưu bị khóa. | — |
| 7 | — | 8 | Tiện ích trên màn hình chính hiển thị cấu hình mới. | — |

**Luồng thay thế**

**Biến thể tiện ích Ảnh**

Rẽ từ: luồng chính – bước 3

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn đổi ảnh. | 2 | Mở trình chọn ảnh của hệ thống. | — |
| 3 | Chọn ảnh, kéo và phóng to trong khung cắt. | 4 | — | — |

Quay về: bước 4 của luồng chính

**Biến thể tiện ích thời tiết**

Rẽ từ: luồng chính – bước 3

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhập tên thành phố, chọn độ C hoặc độ F. | 2 | Bản xem trước hiển thị địa điểm và nhiệt độ mới. | — |

Quay về: bước 4 của luồng chính

**Back khi có thay đổi chưa lưu**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Popup xác nhận bỏ thay đổi. | — |

**Bỏ thay đổi**

Rẽ từ: Back khi có thay đổi chưa lưu – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút bỏ thay đổi. | 2 | Đóng màn chỉnh sửa, tiện ích giữ cấu hình cũ. | — |

**Tiếp tục chỉnh sửa**

Rẽ từ: Back khi có thay đổi chưa lưu – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút tiếp tục chỉnh sửa. | 2 | Đóng popup, giữ nguyên các thay đổi. | — |

Quay về: bước 3 của luồng chính

**Back khi chưa thay đổi**

Rẽ từ: luồng chính – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Đóng màn chỉnh sửa, không hiển thị popup. | — |

**Đóng trình chọn ảnh**

Rẽ từ: Biến thể tiện ích Ảnh – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Back trong trình chọn ảnh. | 2 | Quay lại màn chỉnh sửa, giữ ảnh cũ, không báo lỗi. | — |

Quay về: bước 3 của luồng chính

**App vào nền rồi mở lại**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Home của thiết bị. | 2 | Khi mở lại, hiển thị màn chỉnh sửa với các thay đổi chưa lưu. | — |

Quay về: bước 4 của luồng chính

**Có cuộc gọi đến khi đang lưu**

Rẽ từ: luồng chính – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Có cuộc gọi đến khi đang lưu cấu hình. | — |
| 3 | — | 4 | Tiếp tục lưu và hiển thị kết quả khi người dùng quay lại. | — |

Quay về: bước 8 của luồng chính

**Nhấn Back tại màn no internet**

Rẽ từ: Mất kết nối khi đổi thành phố – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Quay lại màn chỉnh sửa, giữ thay đổi chưa lưu và cấu hình thời tiết cũ. | ![no internet](images/FIG-070.png) |

Quay về: bước 3 của luồng chính

**Luồng ngoại lệ**

**Không đọc được cấu hình tiện ích**

Rẽ từ: luồng chính – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Xảy ra lỗi đọc dữ liệu khi nạp cấu hình riêng của tiện ích. | — |
| 3 | — | 4 | Hiển thị thông báo không mở được tiện ích và hướng dẫn gỡ rồi thêm lại tiện ích. | — |

**Ảnh mới hỏng hoặc không hỗ trợ**

Rẽ từ: Biến thể tiện ích Ảnh – bước 3

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Xảy ra lỗi khi nạp ảnh mới không đọc được, không thuộc định dạng JPEG, PNG, WebP. | — |
| 3 | — | 4 | Hiển thị lỗi kèm nút chọn ảnh khác, giữ ảnh cũ. | — |

Quay về: bước 3 của luồng chính

**Mất kết nối khi đổi thành phố**

Rẽ từ: Biến thể tiện ích thời tiết – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Mất kết nối khi lấy dữ liệu thời tiết cho thành phố mới. | — |
| 3 | — | 4 | Hiển thị Whoops!, Go setting và Retry. | ![no internet](images/FIG-070.png) |
| 5 | Nhấn Retry. | 6 | Lấy lại dữ liệu thời tiết. | (cùng màn hình trên) |

Quay về: bước 3 của luồng chính

**Lấy thời tiết quá lâu**

Rẽ từ: Biến thể tiện ích thời tiết – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Yêu cầu lấy dữ liệu thời tiết quá 15 giây chưa phản hồi. | — |
| 3 | — | 4 | Ẩn Loading, hiển thị lỗi kèm Retry, giữ thành phố đã nhập. | — |

Quay về: bước 3 của luồng chính

**Không tìm thấy thành phố**

Rẽ từ: Biến thể tiện ích thời tiết – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Không có dữ liệu thời tiết cho tên thành phố đã nhập. | — |
| 3 | — | 4 | Hiển thị lỗi không tìm thấy thành phố, giữ cấu hình cũ. | — |

Quay về: bước 3 của luồng chính

**Không đủ bộ nhớ khi lưu**

Rẽ từ: luồng chính – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Lưu cấu hình mới thất bại vì bộ nhớ trống không đủ. | — |
| 3 | — | 4 | Hiển thị lỗi, không ghi đè cấu hình đã lưu, giữ thay đổi trên màn. | — |

Quay về: bước 4 của luồng chính

**Nhấn Lưu liên tiếp**

Rẽ từ: luồng chính – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nhanh nhiều lần nút Lưu. | 2 | Khóa nút Lưu sau lần nhấn đầu và chỉ xử lý một yêu cầu. | — |

Quay về: bước 6 của luồng chính

**Quyền vị trí bị thu hồi**

Rẽ từ: luồng chính – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Quyền vị trí bị thu hồi trong Cài đặt trước khi mở màn chỉnh sửa tiện ích thời tiết. | — |
| 3 | — | 4 | Hiển thị hướng dẫn kèm nút mở Cài đặt và ô nhập thành phố thủ công. | — |

Quay về: bước 3 của luồng chính

**Quy tắc nghiệp vụ**

- Khi lưu chỉnh sửa thì chỉ cấu hình của tiện ích được nhấn thay đổi; các tiện ích khác không đổi.
- Khi sửa tiện ích thì mục trong Của tôi, mẫu trong thư viện và thiết kế gốc trong Tự thiết kế không đổi.
- Nút Lưu mặc định ở trạng thái tắt và chỉ bật khi có ít nhất một thay đổi so với cấu hình đang lưu.
- Nếu đổi ảnh thì ảnh mới được cắt theo tỷ lệ kích thước hiện tại của tiện ích; bản sao ảnh cũ bị xóa sau khi lưu thành công.
- Nếu lưu thất bại thì cấu hình đã lưu trước đó không bị ghi đè.
- Nếu người dùng rời màn khi có thay đổi chưa lưu thì hỏi bỏ thay đổi hay tiếp tục chỉnh sửa.
- Nếu tiện ích thời tiết không cập nhật được thì giữ dữ liệu cuối kèm thời điểm cập nhật; chưa có dữ liệu thì hiển thị Chưa có dữ liệu.
- Cấp quyền vị trí -> dùng vị trí gần đúng; Thu hồi quyền -> chuyển sang thành phố nhập thủ công.

**Yêu cầu phi chức năng**

- Bản xem trước cập nhật trong 300 mili giây sau mỗi thay đổi cấu hình.
- Lưu cấu hình hiển thị Loading và khóa nút Lưu trong thời gian xử lý.
- Lấy dữ liệu thời tiết quá 15 giây chưa phản hồi thì coi là hết thời gian chờ và hiển thị lỗi kèm Retry.
- Thay đổi chưa lưu được giữ khi xoay màn hình, ứng dụng vào nền rồi mở lại.
- Chỉnh sửa tiện ích Ảnh, Đồng hồ, Lịch, Pin dùng được khi ngoại tuyến.
- Nút và trường nhập có nhãn cho trình đọc màn hình, vùng chạm tối thiểu 48 x 48 dp.

**Kiểm tra dữ liệu (Validation)**

- Ảnh mới phải là ảnh tĩnh JPEG, PNG hoặc WebP và đọc được.
- Tên thành phố không được rỗng sau khi bỏ khoảng trắng hai đầu.
- Đơn vị nhiệt độ chỉ nhận độ C hoặc độ F.
- Bộ nhớ trống phải đủ để lưu cấu hình và bản sao ảnh mới.

**API/Dữ liệu**

| Tên | Đầu vào | Đầu ra | Tích hợp |
|---|---|---|---|
| Lấy dữ liệu thời tiết theo thành phố | Tên thành phố hoặc vị trí gần đúng, đơn vị độ C hoặc độ F. | Tên địa điểm, nhiệt độ, tình trạng thời tiết, thời điểm cập nhật. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Đọc và lưu cấu hình riêng của tiện ích | Mã tiện ích trên màn hình chính, cấu hình mới, bản sao ảnh mới. | Cấu hình riêng đã cập nhật, tiện ích được vẽ lại trên màn hình chính. | Lưu trên máy |

**Sơ đồ luồng người dùng**

FIG-079 — Sơ đồ luồng người dùng (hệ thống tự vẽ từ use case)

![Sơ đồ luồng người dùng (hệ thống tự vẽ từ use case)](images/FIG-079.png)

```mermaid
flowchart TD
  N_START(("Bắt đầu"))
  S1(["Nhấn tiện ích"])
  S2["Mở màn chỉnh sửa tiện ích"]
  S3(["Thay đổi cấu hình"])
  S4["Cập nhật bản xem trước"]
  S5(["Nhấn Lưu"])
  S6["Lưu cấu hình tiện ích"]
  S7["Về màn hình chính thiết bị"]
  N_END(("Kết thúc"))
  F1S1(["Nhấn đổi ảnh"])
  F1S2["Mở trình chọn ảnh"]
  F1S3(["Chọn và cắt ảnh mới"])
  F2S1(["Đổi thành phố và đơn vị"])
  F2S2["Lấy dữ liệu thời tiết"]
  F3S1(["Nhấn Back"])
  F3S2["Hiện popup xác nhận"]
  F4S1(["Nhấn bỏ thay đổi"])
  F4S2["Đóng màn chỉnh sửa"]
  F5S1(["Nhấn tiếp tục chỉnh sửa"])
  F5S2["Về màn chỉnh sửa"]
  F6S1(["Nhấn Back"])
  F6S2["Đóng màn chỉnh sửa"]
  F7S1(["Đóng trình chọn ảnh"])
  F7S2["Giữ ảnh cũ"]
  F8S1(["Chuyển ứng dụng khác"])
  F8S2["Giữ thay đổi chưa lưu"]
  F9S1["Có cuộc gọi đến"]
  F9S2["Tiếp tục lưu"]
  F11S1["Lỗi đọc cấu hình"]
  F11S2["Hiện thông báo lỗi"]
  F12S1["Lỗi nạp ảnh mới"]
  F12S2["Hiện lỗi ảnh"]
  F13S1["Mất kết nối"]
  F13S2["Hiện màn no internet"]
  F13S3(["Nhấn Retry"])
  F10S1(["Nhấn Back"])
  F14S1["Hết thời gian chờ"]
  F14S2["Hiện lỗi kèm Retry"]
  F15S1["Không tìm thấy thành phố"]
  F15S2["Hiện lỗi thành phố"]
  F16S1["Lưu thất bại do đầy bộ nhớ"]
  F16S2["Hiện lỗi dung lượng"]
  F17S1(["Nhấn liên tiếp"])
  F17S2["Chặn thao tác trùng"]
  F18S1["Quyền vị trí bị thu hồi"]
  F18S2["Hiện hướng dẫn và ô thành phố"]
  N_HOME(["Trang chủ"])
  N_START --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> S6
  S6 --> S7
  S7 -->|"Về trang chủ"| N_HOME
  S3 -->|"Thay thế: Biến thể tiện ích Ảnh"| F1S1
  F1S1 --> F1S2
  F1S2 --> F1S3
  F1S3 -.->|"Quay lại"| S4
  S3 -->|"Thay thế: Biến thể tiện ích thời tiết"| F2S1
  F2S1 --> F2S2
  F2S2 -.->|"Quay lại"| S4
  S4 -->|"Thay thế: Back khi có thay đổi chưa lưu"| F3S1
  F3S1 --> F3S2
  F3S2 -->|"Thay thế: Bỏ thay đổi"| F4S1
  F4S1 --> F4S2
  F4S2 --> N_END
  F3S2 -->|"Thay thế: Tiếp tục chỉnh sửa"| F5S1
  F5S1 --> F5S2
  F5S2 -.->|"Quay lại"| S3
  S2 -->|"Thay thế: Back khi chưa thay đổi"| F6S1
  F6S1 --> F6S2
  F6S2 --> N_END
  F1S2 -->|"Thay thế: Đóng trình chọn ảnh"| F7S1
  F7S1 --> F7S2
  F7S2 -.->|"Quay lại"| S3
  S4 -->|"Thay thế: App vào nền rồi mở lại"| F8S1
  F8S1 --> F8S2
  F8S2 -.->|"Quay lại"| S4
  S6 -->|"Thay thế: Có cuộc gọi đến khi đang lưu"| F9S1
  F9S1 --> F9S2
  F9S2 -.->|"Quay lại"| S7
  S2 -->|"Ngoại lệ: Không đọc được cấu hình tiện ích"| F11S1
  F11S1 --> F11S2
  F11S2 --> N_END
  F1S3 -->|"Ngoại lệ: Ảnh mới hỏng hoặc không hỗ trợ"| F12S1
  F12S1 --> F12S2
  F12S2 -.->|"Quay lại"| S3
  F2S2 -->|"Ngoại lệ: Mất kết nối khi đổi thành phố"| F13S1
  F13S1 --> F13S2
  F13S2 --> F13S3
  F13S3 -.->|"Quay lại"| S3
  F13S2 -->|"Thay thế: Nhấn Back tại màn no internet"| F10S1
  F10S1 -.->|"Quay lại"| S3
  F2S2 -->|"Ngoại lệ: Lấy thời tiết quá lâu"| F14S1
  F14S1 --> F14S2
  F14S2 -.->|"Quay lại"| S3
  F2S2 -->|"Ngoại lệ: Không tìm thấy thành phố"| F15S1
  F15S1 --> F15S2
  F15S2 -.->|"Quay lại"| S3
  S6 -->|"Ngoại lệ: Không đủ bộ nhớ khi lưu"| F16S1
  F16S1 --> F16S2
  F16S2 -.->|"Quay lại"| S4
  S5 -->|"Ngoại lệ: Nhấn Lưu liên tiếp"| F17S1
  F17S1 --> F17S2
  F17S2 -.->|"Quay lại"| S6
  S2 -->|"Ngoại lệ: Quyền vị trí bị thu hồi"| F18S1
  F18S1 --> F18S2
  F18S2 -.->|"Quay lại"| S3
  N_HOME --> N_END
```

**Screen Description**

| Màn | Mô tả màn hình | Giao diện |
|---|---|---|
| no internet | - Màn no internet báo không có kết nối mạng khi lấy dữ liệu thời tiết lúc chỉnh sửa tiện ích.<br>- Nội dung chính: hình minh họa, tiêu đề Whoops!, dòng No internet connection was found. Check you connection of try again, nút Go setting, nút Retry.<br><br>Go setting:<br>- User nhấn Go setting → hệ thống mở cài đặt mạng của thiết bị.<br><br>Retry:<br>- User nhấn Retry → hệ thống lấy lại dữ liệu thời tiết cho thành phố đã nhập.<br>- Nút Retry bị khóa trong thời gian xử lý.<br><br>Loading:<br>- Trong thời gian xử lý → hiển thị Loading, khóa nút Retry.<br>- Thành công → quay lại màn chỉnh sửa, bản xem trước hiển thị địa điểm và nhiệt độ mới.<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm Retry; Retry → gọi lại yêu cầu lấy dữ liệu thời tiết.<br><br>Back:<br>- User nhấn Back → quay lại màn chỉnh sửa, giữ thay đổi chưa lưu. | ![no internet - Whoops! không có kết nối mạng](images/FIG-070.png) |

### 4.12 UC-012 — Tự thiết kế Biểu tượng

**Mục tiêu**

Cho phép người dùng tự tạo biểu tượng cá nhân từ kiểu, màu, kích thước, nền ảnh hoặc màu rồi xuất thành lối tắt trên màn hình chính.

**Mô tả**

Người dùng tự thiết kế biểu tượng ứng dụng mang dấu ấn riêng mà không cần công cụ thiết kế, sau đó xuất thành lối tắt mở ứng dụng đích.
Nội dung màn DIY Icons:
- Khối xem trước: 4 biểu tượng mẫu Youtube, Instagram, Facebook, Tiktok cập nhật sau mỗi thay đổi.
- Icon Style: dãy kiểu ký hiệu, ô gạch chéo là không dùng kiểu.
- Icon Color: bánh xe màu tùy chỉnh và các ô màu có sẵn.
- Icon Size: thanh trượt Small, Medium, Large.
- Background: bánh xe màu, ô ảnh đã thêm, các ô màu nền có sẵn, nút Add photo.
- Viền (bật/tắt, màu, độ dày), chữ, phông chữ, màu chữ, cỡ chữ.
Nội dung màn Selected Icons: mỗi dòng gồm ô chọn, biểu tượng đã thiết kế, mũi tên, biểu tượng ứng dụng đích, nút Apply/Applied; nút Select All; nút dưới cùng là Install selected icons khi chưa chọn dòng nào và đổi thành Apply all khi có ít nhất một dòng được chọn.
Màn Select App: ô tìm App name và danh sách ứng dụng để đổi ứng dụng đích; tên hiển thị lối tắt là tên ứng dụng đích.
Ví dụ: chọn nền ảnh cá nhân, Icon Style dạng bong bóng chat, màu trắng, cỡ Large → Continue → Select All → Apply all → lối tắt mới xuất hiện trên màn hình chính.

**Tác nhân**

- Người dùng
- Hệ thống

**Điều kiện kích hoạt**

Người dùng nhấn DIY Icons ở màn Home.

**Điều kiện trước**

- Ứng dụng đã qua bước khởi đầu và đang ở màn Home.
- Thiết bị có ít nhất một ứng dụng mở được từ trình khởi chạy.

**Điều kiện sau**

- Thành công: thiết kế được lưu trong danh sách thiết kế; mỗi lối tắt được hệ thống xác nhận ghim xuất hiện trên màn hình chính và được ghi vào nhóm Biểu tượng của Của tôi.
- Thất bại: thiết kế đã lưu giữ nguyên; màn hình chính và Của tôi không thay đổi.

**Luồng chính**

FIG-094 — Minh hoạ luồng Tự thiết kế Biểu tượng

![Minh hoạ luồng Tự thiết kế Biểu tượng](images/FIG-094.png)

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn ô DIY Icons. | 2 | Mở màn DIY Icons. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Khối xem trước 4 biểu tượng; mục Icon Style, Icon Color, Icon Size, Background; nút Continue đang bật. | ![DIY Icons - mặc định](images/FIG-048.png) |
| 5 | Nhấn một ô kiểu; ô gạch chéo là không dùng kiểu. | 6 | Ô được viền hồng, xem trước cập nhật kiểu. | ![DIY Icons - cỡ Small](images/FIG-050.png) |
| 7 | Nhấn một ô màu có sẵn. | 8 | Ô màu có dấu tích, xem trước đổi màu ký hiệu. | ![DIY Icons - mặc định](images/FIG-048.png) |
| 9 | Kéo nút trên thanh tới một mốc Small, Medium, Large. | 10 | Mốc được tô hồng, cỡ ký hiệu trong xem trước đổi theo. | ![DIY Icons - cỡ Small](images/FIG-050.png) |
| 11 | Nhấn nút Add photo. | 12 | Mở trình chọn ảnh của hệ thống. | ![DIY Icons - nền ảnh, cỡ Large](images/FIG-049.png) |
| 13 | — | 14 | Mở trình chọn ảnh của hệ thống, không xin quyền đọc thư viện ảnh. | — |
| 15 | Chọn ảnh JPEG, PNG, WebP; phóng to, thu nhỏ, kéo để cắt. | 16 | Hiển thị khung cắt vuông trên ảnh đã chọn, nút xác nhận cắt đang bật. | ![DIY Icons - nền ảnh, cỡ Large](images/FIG-049.png) |
| 17 | — | 18 | Ô ảnh xuất hiện trong dãy Background và được chọn; xem trước dùng nền ảnh. | (cùng màn hình trên) |
| 19 | Nhấn nút Continue. | 20 | Hiển thị Loading trên nút Continue. | (cùng màn hình trên) |
| 21 | — | 22 | Danh sách biểu tượng đã thiết kế ghép với ứng dụng đích; chưa có dòng nào được chọn, nút Install selected icons đang tắt. | ![Selected Icons - Install selected icons](images/FIG-045.png) |
| 23 | Nhấn ô Select All. | 24 | Mọi ô chọn được tích; nút dưới cùng là Apply all đang bật. | ![Selected Icons - Apply all](images/FIG-047.png) |
| 25 | Nhấn nút Apply all. | 26 | Hiển thị Loading, khóa nút Apply all. | (cùng màn hình trên) |
| 27 | — | 28 | Tạo lần lượt từng lối tắt theo luồng của UC-008, hiển thị hộp thoại xác nhận của hệ thống cho từng lối tắt. | — |
| 29 | — | 30 | Toast "Shortcut added on home screen."; mục đã ghim hiện Applied; báo số lối tắt thành công và chưa hoàn tất. | ![Selected Icons - đã áp dụng](images/FIG-046.png) |

**Luồng thay thế**

**Biến thể nền màu**

Rẽ từ: luồng chính – bước 11

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn một ô màu nền. | 2 | Ô màu được viền, xem trước dùng nền màu. | ![DIY Icons - mặc định](images/FIG-048.png) |

Quay về: bước 19 của luồng chính

**Mở bảng màu Icon Color**

Rẽ từ: luồng chính – bước 7

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn ô bánh xe màu. | 2 | Vòng màu, thanh Brightness, thanh Opacity, nút Cancel, Save. | ![Popup Choose Icon Color](images/FIG-052.png) |

**Lưu màu Icon Color**

Rẽ từ: Mở bảng màu Icon Color – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Kéo điểm chọn trên vòng màu, kéo hai thanh trượt, nhấn Save. | 2 | Bánh xe màu được tích, xem trước đổi màu. | ![DIY Icons - mặc định](images/FIG-048.png) |

Quay về: bước 9 của luồng chính

**Hủy chọn Icon Color**

Rẽ từ: Mở bảng màu Icon Color – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Cancel. | 2 | Xem trước không đổi. | ![DIY Icons - mặc định](images/FIG-048.png) |

Quay về: bước 9 của luồng chính

**Mở bảng màu Background**

Rẽ từ: luồng chính – bước 11

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn ô bánh xe màu ở Background. | 2 | Vòng màu, thanh Brightness, thanh Opacity, nút Cancel, Save. | ![Popup Choose Background Color](images/FIG-053.png) |

**Lưu màu Background**

Rẽ từ: Mở bảng màu Background – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Kéo điểm chọn trên vòng màu, kéo hai thanh trượt, nhấn Save. | 2 | Xem trước dùng màu nền mới. | ![DIY Icons - mặc định](images/FIG-048.png) |

Quay về: bước 19 của luồng chính

**Hủy chọn Background**

Rẽ từ: Mở bảng màu Background – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Cancel. | 2 | Xem trước không đổi. | ![DIY Icons - mặc định](images/FIG-048.png) |

Quay về: bước 11 của luồng chính

**Thêm viền và chữ**

Rẽ từ: luồng chính – bước 9

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Bật công tắc viền, nhấn một ô màu viền, chọn một mức độ dày. | 2 | Xem trước hiển thị viền theo màu và độ dày đã chọn. | ![DIY Icons - mặc định](images/FIG-048.png) |
| 3 | Nhập chữ, nhấn một phông chữ, một ô màu chữ, chọn cỡ chữ. | 4 | Chữ hiển thị trong xem trước theo phông, màu, cỡ đã chọn. | (cùng màn hình trên) |
| 5 | — | 6 | Bốn biểu tượng xem trước hiển thị đủ viền và chữ. | (cùng màn hình trên) |

Quay về: bước 11 của luồng chính

**Đổi ứng dụng đích**

Rẽ từ: luồng chính – bước 22

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn biểu tượng bút. | 2 | Ô tìm App name, danh sách ứng dụng mở được từ trình khởi chạy, nút Save đang tắt. | ![Select App](images/FIG-035.png) |
| 3 | Nhập tên ứng dụng vào ô tìm App name, nhấn một ứng dụng trong danh sách, nhấn Save. | 4 | Ứng dụng được chọn có dấu tích, nút Save chuyển sang active. | (cùng màn hình trên) |
| 5 | — | 6 | Dòng hiển thị biểu tượng ứng dụng đích mới; tên hiển thị lối tắt là tên ứng dụng đích mới. | ![Selected Icons - Install selected icons](images/FIG-045.png) |

Quay về: bước 23 của luồng chính

**Back tại màn Select App**

Rẽ từ: Đổi ứng dụng đích – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Dòng giữ nguyên ứng dụng đích cũ. | ![Selected Icons - Install selected icons](images/FIG-045.png) |

Quay về: bước 22 của luồng chính

**Áp dụng một biểu tượng**

Rẽ từ: luồng chính – bước 22

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Apply của dòng. | 2 | Nút dòng đó hiển thị Loading. | ![Selected Icons - Install selected icons](images/FIG-045.png) |
| 3 | — | 4 | Toast "Shortcut added on home screen.". | ![Selected Icons - đã áp dụng](images/FIG-046.png) |

**Để áp dụng sau**

Rẽ từ: luồng chính – bước 22

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Màn DIY Icons hiển thị thiết kế vừa lưu, không hiện hộp thoại xác nhận. | ![DIY Icons - mặc định](images/FIG-048.png) |

Quay về: bước 4 của luồng chính

**Back khi chưa lưu**

Rẽ từ: luồng chính – bước 9

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Hộp thoại "Discard Changes?" với nút Leave và nút ở lại. | ![DIY Icons - mặc định](images/FIG-048.png) |

**Leave ở hộp thoại**

Rẽ từ: Back khi chưa lưu – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Leave trên hộp thoại "Discard Changes?". | 2 | Đóng hộp thoại, hiển thị màn Home; lần mở DIY Icons sau dùng thiết lập mặc định. | ![Home](images/FIG-044.png) |

Quay về: bước 1 của luồng chính

**Tiếp tục chỉnh sửa**

Rẽ từ: Back khi chưa lưu – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút ở lại trên hộp thoại "Discard Changes?". | 2 | Màn DIY Icons hiển thị đúng các lựa chọn đang chỉnh. | ![DIY Icons - mặc định](images/FIG-048.png) |

Quay về: bước 9 của luồng chính

**Back khi chưa thay đổi**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Hiển thị màn Home. | ![Home](images/FIG-044.png) |

Quay về: bước 1 của luồng chính

**Đóng trình chọn ảnh**

Rẽ từ: luồng chính – bước 14

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút đóng của trình chọn ảnh. | 2 | Màn DIY Icons hiển thị lại, nền đang chọn không đổi. | ![DIY Icons - mặc định](images/FIG-048.png) |

Quay về: bước 11 của luồng chính

**Hủy xác nhận lối tắt**

Rẽ từ: luồng chính – bước 28

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Hủy trên hộp thoại xác nhận thêm lối tắt. | 2 | Đóng hộp thoại, dòng đó giữ nút Apply. | ![Selected Icons - Apply all](images/FIG-047.png) |
| 3 | — | 4 | Tính lối tắt đó là chưa hoàn tất và tiếp tục lối tắt kế tiếp. | — |

Quay về: bước 30 của luồng chính

**Rời ứng dụng giữa chừng**

Rẽ từ: luồng chính – bước 9

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Home của thiết bị. | 2 | Ứng dụng vào nền, màn hình chính thiết bị hiển thị. | ![DIY Icons - mặc định](images/FIG-048.png) |
| 3 | — | 4 | Mở lại ứng dụng hiển thị màn DIY Icons với các lựa chọn đang chỉnh. | (cùng màn hình trên) |

Quay về: bước 9 của luồng chính

**Luồng ngoại lệ**

**Mất kết nối khi tải mẫu**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Mất kết nối khi tải mẫu Icon Style chưa có trên máy. | — |
| 3 | — | 4 | Dãy Icon Style hiện mẫu có sẵn; vị trí mẫu thiếu hiện thông báo cần kết nối mạng và nút Retry. | ![DIY Icons - mặc định](images/FIG-048.png) |
| 5 | Nhấn Retry. | 6 | Hiển thị Loading rồi hiện đủ mẫu. | (cùng màn hình trên) |

Quay về: bước 5 của luồng chính

**Tải mẫu quá lâu**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Tải mẫu Icon Style quá 15 giây chưa phản hồi. | — |
| 3 | — | 4 | Thông báo tải mẫu quá thời gian kèm nút Retry; mẫu đã có vẫn chọn được. | ![DIY Icons - mặc định](images/FIG-048.png) |
| 5 | Nhấn Retry. | 6 | Hiển thị Loading và tải lại mẫu. | (cùng màn hình trên) |

Quay về: bước 5 của luồng chính

**Ảnh không đọc được**

Rẽ từ: luồng chính – bước 15

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Chọn ảnh trong trình chọn ảnh. | 2 | Trình chọn ảnh đóng, hệ thống kiểm tra ảnh. | ![DIY Icons - nền ảnh, cỡ Large](images/FIG-049.png) |
| 3 | — | 4 | Thông báo không đọc được ảnh, gợi ý chọn ảnh khác và dùng màu nền; nền đang chọn không đổi. | ![DIY Icons - mặc định](images/FIG-048.png) |

Quay về: bước 11 của luồng chính

**Trình chọn ảnh không mở được**

Rẽ từ: luồng chính – bước 11

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Add photo. | 2 | Trình chọn ảnh không xuất hiện. | ![DIY Icons - mặc định](images/FIG-048.png) |
| 3 | — | 4 | Thông báo không mở được trình chọn ảnh, gợi ý dùng màu nền; chỉnh sửa giữ nguyên. | ![DIY Icons - nền ảnh, cỡ Large](images/FIG-049.png) |

Quay về: bước 11 của luồng chính

**Thiết bị chưa có ảnh**

Rẽ từ: luồng chính – bước 11

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Add photo. | 2 | Trình chọn ảnh mở với danh sách trống. | ![DIY Icons - mặc định](images/FIG-048.png) |
| 3 | — | 4 | Thông báo thiết bị chưa có ảnh, gợi ý dùng màu nền và ký hiệu có sẵn. | (cùng màn hình trên) |

Quay về: bước 11 của luồng chính

**Không đủ bộ nhớ khi lưu**

Rẽ từ: luồng chính – bước 19

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Continue. | 2 | Ẩn Loading, thông báo không đủ dung lượng; màn DIY Icons giữ nguyên chỉnh sửa. | ![DIY Icons - nền ảnh, cỡ Large](images/FIG-049.png) |

Quay về: bước 19 của luồng chính

**Trình khởi chạy không hỗ trợ ghim**

Rẽ từ: luồng chính – bước 25

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Apply all. | 2 | Ẩn Loading, thông báo trình khởi chạy không hỗ trợ ghim lối tắt; các dòng giữ nút Apply. | ![Selected Icons - Apply all](images/FIG-047.png) |

**Ứng dụng đích đã bị gỡ**

Rẽ từ: luồng chính – bước 25

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Apply all. | 2 | Hiển thị Loading, khóa nút Apply all. | ![Selected Icons - Apply all](images/FIG-047.png) |
| 3 | — | 4 | Tính dòng đó là thất bại và tiếp tục dòng kế tiếp. | — |

Quay về: bước 28 của luồng chính

**Tất cả lối tắt thất bại**

Rẽ từ: luồng chính – bước 28

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Không lối tắt nào được hệ thống xác nhận đã ghim. | — |
| 3 | — | 4 | Thông báo chưa tạo được lối tắt nào kèm nút Retry; các dòng giữ nút Apply. | ![Selected Icons - Apply all](images/FIG-047.png) |
| 5 | Nhấn Retry. | 6 | Hiển thị Loading, chạy lại tạo lối tắt cho các dòng đã chọn. | (cùng màn hình trên) |

Quay về: bước 28 của luồng chính

**Cuộc gọi đến khi chỉnh sửa**

Rẽ từ: luồng chính – bước 9

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Có cuộc gọi đến khi đang ở màn DIY Icons. | — |
| 3 | — | 4 | Sau cuộc gọi, màn DIY Icons hiển thị đúng các lựa chọn đang chỉnh. | ![DIY Icons - mặc định](images/FIG-048.png) |

Quay về: bước 9 của luồng chính

**App vào nền khi tạo lối tắt**

Rẽ từ: luồng chính – bước 28

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ứng dụng vào nền khi đang chờ xác nhận lối tắt. | — |
| 3 | — | 4 | Tiếp tục tại lối tắt đang xử lý khi người dùng quay lại. | — |

Quay về: bước 28 của luồng chính

**Bấm Apply all liên tiếp**

Rẽ từ: luồng chính – bước 25

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Apply all nhiều lần. | 2 | Chỉ nhận lần nhấn đầu, khóa nút đến khi xử lý xong. | ![Selected Icons - Apply all](images/FIG-047.png) |

Quay về: bước 28 của luồng chính

**Quy tắc nghiệp vụ**

- Nút Continue mặc định ở trạng thái active vì màn DIY Icons luôn có kiểu, màu, kích thước và nền mặc định.
- Nút dưới cùng màn Selected Icons là Install selected icons ở trạng thái tắt khi chưa có dòng nào được chọn; khi có ít nhất một dòng được chọn (tích lẻ hoặc Select All) thì nút đổi thành Apply all ở trạng thái active; khi bỏ chọn hết thì nút quay lại Install selected icons ở trạng thái tắt.
- Khi người dùng nhấn Apply all thì hệ thống tạo lối tắt cho đúng các dòng đang được chọn.
- Màn Select App chỉ cho đổi ứng dụng đích; tên hiển thị của lối tắt là tên ứng dụng đích, ô App name dùng để tìm ứng dụng.
- Khi người dùng nhấn Continue thì thiết kế được lưu vào danh sách thiết kế của Tự thiết kế trước khi áp dụng.
- Khi thiết kế chưa được áp dụng thành công thì không có mục tương ứng trong Của tôi.
- Khi hệ thống xác nhận đã ghim một lối tắt thì lối tắt đó được tính thành công và ghi vào nhóm Biểu tượng của Của tôi; lượt áp dụng thành công khi có ít nhất 1 lối tắt thành công.
- Nếu không lối tắt nào thành công thì lượt áp dụng thất bại, nút giữ trạng thái Apply và Của tôi không thay đổi.
- Nếu áp dụng lại cho ứng dụng đích đã có lối tắt do ứng dụng tạo thì cập nhật biểu tượng và tên của lối tắt hiện có khi hệ thống cho phép, nếu không thì tạo lối tắt mới.
- Khi người dùng sửa thiết kế gốc thì các lối tắt đã tạo trước đó không thay đổi.
- Chọn ảnh qua trình chọn ảnh của hệ thống -> không xin quyền đọc thư viện ảnh; đóng trình chọn ảnh -> giữ nguyên thiết kế, không hỏi lại.
- Khi người dùng chọn ảnh thì ảnh chỉ dùng cho thiết kế đó, không tải lên máy chủ, không đưa vào dữ liệu phân tích.
- Phông chữ cung cấp phải có giấy phép phù hợp và hiển thị đủ dấu tiếng Việt.

**Yêu cầu phi chức năng**

- Bản xem trước cập nhật trong 300 mili giây sau mỗi lần đổi kiểu, màu, cỡ, viền, phông chữ.
- Ảnh cá nhân được sao chép và thu nhỏ vào vùng lưu trữ riêng của ứng dụng, không lưu vào bộ nhớ dùng chung, không gửi cho bộ công cụ quảng cáo và phân tích.
- Trình chỉnh sửa dùng được khi ngoại tuyến với ảnh trên thiết bị và mẫu đã có trên máy.
- Ảnh biểu tượng của lối tắt được lưu riêng, không nằm trong bộ nhớ đệm.
- Trạng thái chỉnh sửa được giữ khi xoay màn hình, khi ứng dụng vào nền rồi mở lại.
- Tạo lối tắt hiển thị Loading và khóa nút trong suốt thời gian xử lý.
- Nút và trường nhập có nhãn cho trình đọc màn hình, vùng chạm tối thiểu 48 x 48 dp.

**Kiểm tra dữ liệu (Validation)**

- Ảnh nền chỉ chấp nhận ảnh tĩnh định dạng JPEG, PNG, WebP; định dạng khác bị từ chối kèm thông báo lỗi.
- Mã màu nhập tay phải đúng dạng mã hex 6 ký tự (#RRGGBB); sai dạng thì không áp màu và báo lỗi tại trường nhập.
- Tên hiển thị lối tắt là tên ứng dụng đích và không rỗng sau khi bỏ khoảng trắng hai đầu.
- Nút Save ở màn Select App chỉ bật khi đã chọn một ứng dụng trong danh sách.
- Ứng dụng đích phải đang được cài và mở được từ trình khởi chạy.
- Độ dày viền chỉ chọn trong các mức có sẵn của trình chỉnh sửa.
- Ảnh biểu tượng được chuyển về kích thước biểu tượng chuẩn trước khi tạo lối tắt.

**API/Dữ liệu**

| Tên | Đầu vào | Đầu ra | Tích hợp |
|---|---|---|---|
| Lấy mẫu Icon Style | Yêu cầu danh sách mẫu kiểu biểu tượng chưa có trên máy. | Danh sách mẫu kiểu, ảnh mẫu; lưu vào bộ nhớ đệm. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Lưu thiết kế biểu tượng | Kiểu, màu ký hiệu, cỡ, nền màu hoặc bản sao ảnh, viền, chữ, phông chữ. | Thiết kế mới trong danh sách thiết kế. | Lưu trên máy |
| Tạo lối tắt biểu tượng | Ảnh biểu tượng đã kết xuất, ứng dụng đích, tên hiển thị là tên ứng dụng đích. | Kết quả ghim từng lối tắt; mục mới trong nhóm Biểu tượng của Của tôi. | Lưu trên máy |

**Sơ đồ luồng người dùng**

FIG-008 — Luồng Tự thiết kế Biểu tượng và Tiện ích

![Luồng Tự thiết kế Biểu tượng và Tiện ích](images/FIG-008.png)

```mermaid
flowchart TD
  N_START(("Bắt đầu"))
  S1(["Mở DIY Icons"])
  S2["Hiển thị màn DIY Icons"]
  S3(["Chọn Icon Style"])
  S4(["Chọn Icon Color"])
  S5(["Chọn Icon Size"])
  S6(["Nhấn Add photo"])
  S7["Mở trình chọn ảnh"]
  S8(["Chọn và cắt ảnh"])
  S9["Đặt ảnh làm nền"]
  S10(["Nhấn Continue"])
  S11["Lưu và hiển thị Selected Icons"]
  S12(["Chọn tất cả biểu tượng"])
  S13(["Nhấn Apply all"])
  S14["Tạo từng lối tắt"]
  S15["Hiển thị Applied và thông báo"]
  N_END(("Kết thúc"))
  F1S1(["Chọn màu nền"])
  F2S1(["Nhấn bánh xe màu"])
  F2S2["Hiện popup Choose Icon Color"]
  F3S1(["Nhấn Save"])
  F3S2["Áp màu ký hiệu"]
  F4S1(["Nhấn Cancel"])
  F4S2["Giữ màu cũ"]
  F5S1(["Nhấn bánh xe màu nền"])
  F5S2["Hiện popup Choose Background Color"]
  F6S1(["Nhấn Save"])
  F6S2["Áp màu nền"]
  F7S1(["Nhấn Cancel"])
  F7S2["Giữ nền cũ"]
  F8S1(["Bật viền"])
  F8S2(["Thêm chữ và phông chữ"])
  F8S3["Cập nhật xem trước"]
  F9S1(["Nhấn biểu tượng bút"])
  F9S2["Hiển thị Select App"]
  F9S3(["Chọn ứng dụng và lưu"])
  F9S4["Cập nhật dòng ghép"]
  F10S1(["Nhấn Back"])
  F10S2["Về Selected Icons"]
  F11S1(["Nhấn Apply một dòng"])
  F11S2["Hiển thị Applied"]
  F12S1(["Nhấn Back"])
  F12S2["Về màn DIY Icons"]
  F13S1(["Nhấn Back"])
  F13S2["Hiện hộp thoại Discard Changes"]
  F14S1(["Nhấn Leave"])
  F14S2["Về màn Home"]
  F15S1(["Ở lại chỉnh sửa"])
  F15S2["Giữ chỉnh sửa"]
  F16S1(["Nhấn Back"])
  F16S2["Về màn Home"]
  F17S1(["Đóng trình chọn ảnh"])
  F17S2["Giữ nguyên thiết kế"]
  F18S1(["Hủy một lối tắt"])
  F18S2["Tiếp tục lối tắt sau"]
  F19S1(["Rời ứng dụng"])
  F19S2["Giữ chỉnh sửa"]
  F20S1["Mất kết nối"]
  F20S2["Hiện thông báo kèm Retry"]
  F20S3(["Nhấn Retry"])
  F21S1["Hết thời gian chờ"]
  F21S2["Hiện lỗi kèm Retry"]
  F21S3(["Nhấn Retry"])
  F22S1(["Chọn ảnh không hợp lệ"])
  F22S2["Báo lỗi ảnh"]
  F23S1(["Nhấn Add photo"])
  F23S2["Báo lỗi"]
  F24S1(["Nhấn Add photo"])
  F24S2["Gợi ý dùng màu nền"]
  F25S1(["Nhấn Continue"])
  F25S2["Báo lỗi dung lượng"]
  F26S1(["Nhấn Apply all"])
  F26S2["Báo không hỗ trợ"]
  F27S1(["Nhấn Apply all"])
  F27S2["Bỏ qua dòng lỗi"]
  F28S1["Tất cả thất bại"]
  F28S2["Hiện lỗi kèm Retry"]
  F28S3(["Nhấn Retry"])
  F29S1["Có cuộc gọi đến"]
  F29S2["Giữ chỉnh sửa"]
  F30S1["App vào nền"]
  F30S2["Tiếp tục lối tắt dở"]
  F31S1(["Nhấn liên tiếp"])
  F31S2["Chặn thao tác trùng"]
  N_START --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> S6
  S6 --> S7
  S7 --> S8
  S8 --> S9
  S9 --> S10
  S10 --> S11
  S11 --> S12
  S12 --> S13
  S13 --> S14
  S14 --> S15
  S15 --> N_END
  S6 -->|"Thay thế: Biến thể nền màu"| F1S1
  F1S1 -.->|"Quay lại"| S10
  S4 -->|"Thay thế: Mở bảng màu Icon Color"| F2S1
  F2S1 --> F2S2
  F2S2 -->|"Thay thế: Lưu màu Icon Color"| F3S1
  F3S1 --> F3S2
  F3S2 -.->|"Quay lại"| S5
  F2S2 -->|"Thay thế: Hủy chọn Icon Color"| F4S1
  F4S1 --> F4S2
  F4S2 -.->|"Quay lại"| S5
  S6 -->|"Thay thế: Mở bảng màu Background"| F5S1
  F5S1 --> F5S2
  F5S2 -->|"Thay thế: Lưu màu Background"| F6S1
  F6S1 --> F6S2
  F6S2 -.->|"Quay lại"| S10
  F5S2 -->|"Thay thế: Hủy chọn Background"| F7S1
  F7S1 --> F7S2
  F7S2 -.->|"Quay lại"| S6
  S5 -->|"Thay thế: Thêm viền và chữ"| F8S1
  F8S1 --> F8S2
  F8S2 --> F8S3
  F8S3 -.->|"Quay lại"| S6
  S11 -->|"Thay thế: Đổi ứng dụng đích"| F9S1
  F9S1 --> F9S2
  F9S2 --> F9S3
  F9S3 --> F9S4
  F9S4 -.->|"Quay lại"| S12
  F9S2 -->|"Thay thế: Back tại màn Select App"| F10S1
  F10S1 --> F10S2
  F10S2 -.->|"Quay lại"| S11
  S11 -->|"Thay thế: Áp dụng một biểu tượng"| F11S1
  F11S1 --> F11S2
  F11S2 --> N_END
  S11 -->|"Thay thế: Để áp dụng sau"| F12S1
  F12S1 --> F12S2
  F12S2 -.->|"Quay lại"| S2
  S5 -->|"Thay thế: Back khi chưa lưu"| F13S1
  F13S1 --> F13S2
  F13S2 -->|"Thay thế: Leave ở hộp thoại"| F14S1
  F14S1 --> F14S2
  F14S2 -.->|"Quay lại"| S1
  F13S2 -->|"Thay thế: Tiếp tục chỉnh sửa"| F15S1
  F15S1 --> F15S2
  F15S2 -.->|"Quay lại"| S5
  S2 -->|"Thay thế: Back khi chưa thay đổi"| F16S1
  F16S1 --> F16S2
  F16S2 -.->|"Quay lại"| S1
  S7 -->|"Thay thế: Đóng trình chọn ảnh"| F17S1
  F17S1 --> F17S2
  F17S2 -.->|"Quay lại"| S6
  S14 -->|"Thay thế: Hủy xác nhận lối tắt"| F18S1
  F18S1 --> F18S2
  F18S2 -.->|"Quay lại"| S15
  S5 -->|"Thay thế: Rời ứng dụng giữa chừng"| F19S1
  F19S1 --> F19S2
  F19S2 -.->|"Quay lại"| S5
  S2 -->|"Ngoại lệ: Mất kết nối khi tải mẫu"| F20S1
  F20S1 --> F20S2
  F20S2 --> F20S3
  F20S3 -.->|"Quay lại"| S3
  S2 -->|"Ngoại lệ: Tải mẫu quá lâu"| F21S1
  F21S1 --> F21S2
  F21S2 --> F21S3
  F21S3 -.->|"Quay lại"| S3
  S8 -->|"Ngoại lệ: Ảnh không đọc được"| F22S1
  F22S1 --> F22S2
  F22S2 -.->|"Quay lại"| S6
  S6 -->|"Ngoại lệ: Trình chọn ảnh không mở được"| F23S1
  F23S1 --> F23S2
  F23S2 -.->|"Quay lại"| S6
  S6 -->|"Ngoại lệ: Thiết bị chưa có ảnh"| F24S1
  F24S1 --> F24S2
  F24S2 -.->|"Quay lại"| S6
  S10 -->|"Ngoại lệ: Không đủ bộ nhớ khi lưu"| F25S1
  F25S1 --> F25S2
  F25S2 -.->|"Quay lại"| S10
  S13 -->|"Ngoại lệ: Trình khởi chạy không hỗ trợ ghim"| F26S1
  F26S1 --> F26S2
  F26S2 --> N_END
  S13 -->|"Ngoại lệ: Ứng dụng đích đã bị gỡ"| F27S1
  F27S1 --> F27S2
  F27S2 -.->|"Quay lại"| S14
  S14 -->|"Ngoại lệ: Tất cả lối tắt thất bại"| F28S1
  F28S1 --> F28S2
  F28S2 --> F28S3
  F28S3 -.->|"Quay lại"| S14
  S5 -->|"Ngoại lệ: Cuộc gọi đến khi chỉnh sửa"| F29S1
  F29S1 --> F29S2
  F29S2 -.->|"Quay lại"| S5
  S14 -->|"Ngoại lệ: App vào nền khi tạo lối tắt"| F30S1
  F30S1 --> F30S2
  F30S2 -.->|"Quay lại"| S14
  S13 -->|"Ngoại lệ: Bấm Apply all liên tiếp"| F31S1
  F31S1 --> F31S2
  F31S2 -.->|"Quay lại"| S14
```

**Screen Description**

| Màn | Mô tả màn hình | Giao diện |
|---|---|---|
| Home | - Màn Home là điểm vào các nhóm tính năng của ứng dụng.<br>- Nội dung chính: Get Theme, lối vào Icons Set, DIY Icons, Widgets, Wallpaper, các tab Category.<br><br>DIY Icons:<br>- User nhấn DIY Icons → hệ thống mở màn DIY Icons. | ![Home - màn hình chính với Get Theme, Icons Set, DIY Icons, Widgets, Wallpaper](images/FIG-044.png) |
| DIY Icons - mặc định | - Màn DIY Icons để người dùng tự thiết kế biểu tượng.<br>- Khối xem trước: Youtube, Instagram, Facebook, Tiktok.<br>- Icon Style: List kiểu, nhấn → chọn kiểu.<br>- Icon Color: bánh xe màu → popup Choose Icon Color; ô màu → chọn màu.<br>- Icon Size: thanh trượt Small, Medium, Large.<br>- Background: bánh xe màu → popup Choose Background Color; ô màu → chọn nền; Add photo → trình chọn ảnh.<br><br>Continue:<br>- User nhấn Continue → hệ thống lưu thiết kế và mở màn Selected Icons.<br>- Nút luôn active.<br>- Trong thời gian xử lý → hiển thị Loading. Thành công → mở Selected Icons. Thất bại → báo lỗi không đủ dung lượng, giữ chỉnh sửa.<br><br>Back:<br>- User nhấn Back khi đã thay đổi → hiển thị hộp thoại Discard Changes?.<br>- User nhấn Back khi chưa thay đổi → về màn Home.<br><br>Nút ?:<br>- User nhấn ? → mở hướng dẫn How to install?. | ![DIY Icons - trình tự thiết kế biểu tượng (khung 1)](images/FIG-048.png) |
| DIY Icons - nền ảnh, cỡ Large | - Trạng thái DIY Icons khi đã thêm ảnh làm nền và chọn cỡ Large.<br>- Background: ô ảnh vừa thêm đứng đầu dãy, được chọn.<br><br>Add photo:<br>- User nhấn Add photo → hệ thống mở trình chọn ảnh, chọn xong → cắt theo khung vuông → đặt làm nền.<br>- Ảnh lỗi → báo lỗi, giữ chỉnh sửa, gợi ý chọn ảnh khác và dùng màu nền.<br><br>Continue:<br>- User nhấn Continue → hệ thống lưu thiết kế, mở Selected Icons. | ![DIY Icons - trình tự thiết kế biểu tượng (khung 2)](images/FIG-049.png) |
| DIY Icons - cỡ Small | - Trạng thái DIY Icons khi chọn kiểu ký hiệu khác và cỡ Small.<br><br>Icon Style:<br>- User nhấn một ô kiểu → ô viền hồng, xem trước đổi kiểu.<br><br>Icon Size:<br>- User kéo thanh tới Small → ký hiệu trong xem trước thu nhỏ. | ![DIY Icons - trình tự thiết kế biểu tượng (khung 3)](images/FIG-050.png) |
| DIY Icons - không dùng kiểu | - Trạng thái DIY Icons khi chọn ô gạch chéo ở Icon Style.<br><br>Icon Style:<br>- User nhấn ô gạch chéo → xem trước chỉ còn nền, không có ký hiệu. | ![DIY Icons - trình tự thiết kế biểu tượng (khung 4)](images/FIG-051.png) |
| Popup Choose Icon Color | - Popup chọn màu tùy chỉnh cho ký hiệu.<br>- Vòng màu, thanh Brightness, thanh Opacity.<br><br>Save:<br>- User nhấn Save → hệ thống đóng popup, áp màu cho ký hiệu.<br><br>Cancel:<br>- User nhấn Cancel → đóng popup, giữ màu cũ. | ![DIY Icons - popup Choose Icon Color](images/FIG-052.png) |
| Popup Choose Background Color | - Popup chọn màu nền tùy chỉnh.<br>- Vòng màu, thanh Brightness, thanh Opacity.<br><br>Save:<br>- User nhấn Save → hệ thống đóng popup, áp màu nền mới.<br><br>Cancel:<br>- User nhấn Cancel → đóng popup, giữ nền cũ. | ![DIY Icons - popup Choose Background Color](images/FIG-053.png) |
| Selected Icons - Install selected icons | - Màn Selected Icons liệt kê biểu tượng đã thiết kế ghép với ứng dụng đích; trạng thái khi chưa có dòng nào được chọn.<br>- Mỗi dòng: ô chọn, biểu tượng thiết kế có nút bút, mũi tên, biểu tượng ứng dụng đích, nút Apply.<br>- Select All: ô chọn tất cả.<br><br>Apply:<br>- User nhấn Apply ở một dòng → hệ thống tạo lối tắt cho dòng đó.<br>- Trong thời gian xử lý → hiển thị Loading trên nút. Thành công → nút đổi Applied, hiện toast. Thất bại → hiển thị lỗi kèm Retry.<br><br>Install selected icons:<br>- Chưa chọn dòng nào → nút Install selected icons ở trạng thái tắt.<br>- User tích ít nhất 1 dòng → nút đổi thành Apply all ở trạng thái active; nhấn → tạo lần lượt lối tắt cho các dòng đã chọn.<br><br>Bút:<br>- User nhấn bút → mở màn Select App.<br><br>Back:<br>- User nhấn Back → về màn DIY Icons, thiết kế đã lưu được giữ. | ![Custom icons - Selected Icons với Install selected icons](images/FIG-045.png) |
| Selected Icons - đã áp dụng | - Trạng thái màn Selected Icons sau khi một lối tắt được ghim thành công.<br>- Toast "Shortcut added on home screen." hiển thị trên đầu danh sách.<br>- Dòng thành công hiển thị nút Applied; dòng chưa áp dụng giữ nút Apply.<br><br>Applied:<br>- Nút Applied ở trạng thái tắt; user nhấn Applied → hệ thống không thực hiện thao tác nào.<br><br>Apply:<br>- User nhấn Apply ở dòng chưa áp dụng → hệ thống tạo lối tắt cho dòng đó.<br>- Trong thời gian xử lý → hiển thị Loading trên nút. Thành công → nút đổi Applied, hiện toast. Thất bại → hiển thị lỗi kèm Retry.<br><br>Back:<br>- User nhấn Back → về màn DIY Icons, thiết kế đã lưu được giữ. | ![Custom icons - Selected Icons đã áp dụng, thông báo Shortcut added on home screen.](images/FIG-046.png) |
| Selected Icons - Apply all | - Trạng thái khi có ít nhất một dòng được chọn, ví dụ đã tích Select All.<br>- Các ô chọn được tích; dòng đã áp dụng hiện Applied; nút dưới cùng là Apply all.<br><br>Apply all:<br>- User nhấn Apply all → hệ thống tạo lần lượt lối tắt cho các dòng đã chọn, hiển thị hộp thoại xác nhận hệ thống cho từng lối tắt.<br>- Bỏ chọn hết các dòng → nút quay lại Install selected icons ở trạng thái tắt.<br><br>Loading:<br>- Trong thời gian xử lý → hiển thị Loading, khóa nút Apply all.<br>- Thành công → hiện toast, báo số lối tắt thành công và chưa hoàn tất.<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm Retry; Retry → chạy lại cho các dòng đã chọn.<br>- Trình khởi chạy không hỗ trợ ghim → báo không hỗ trợ. | ![Custom icons - Selected Icons với Apply all](images/FIG-047.png) |
| Select App | - Màn chọn ứng dụng đích cho biểu tượng đã thiết kế.<br>- App name: ô tìm kiếm lọc danh sách ứng dụng theo tên; màn không có trường sửa tên hiển thị, tên lối tắt là tên ứng dụng đích.<br>- List ứng dụng mở được từ trình khởi chạy.<br><br>Save:<br>- User nhấn Save → hệ thống lưu ứng dụng đích, quay lại Selected Icons.<br>- Chưa có ứng dụng được chọn → nút Save tắt; đã chọn một ứng dụng → nút Save active.<br><br>Back:<br>- User nhấn Back → quay lại Selected Icons, không đổi ghép. | ![Select App - danh sách ứng dụng đích và App name](images/FIG-035.png) |

### 4.13 UC-013 — Tự thiết kế Tiện ích

**Mục tiêu**

Cho phép người dùng tự tạo tiện ích cá nhân từ loại, mẫu, nền, phông chữ và kích thước rồi lưu và thêm lên màn hình chính.

**Mô tả**

Người dùng tự thiết kế tiện ích mang phong cách riêng, lưu vào danh sách thiết kế và thêm lên màn hình chính theo luồng thêm tiện ích của ứng dụng.
Thành phần chỉnh sửa:
- Loại tiện ích: Đồng hồ, Lịch, Thời tiết, Pin, Ảnh.
- Mẫu của loại đã chọn.
- Nền: màu nền hoặc ảnh cá nhân.
- Phông chữ và màu chữ.
- Kích thước: Small 2x2, Medium 4x2, Large 4x4 theo mẫu hỗ trợ.
Dữ liệu hiển thị theo loại: Đồng hồ hiển thị giờ theo múi giờ và định dạng 12/24 giờ của thiết bị; Lịch hiển thị ngày, thứ, tháng; Thời tiết hiển thị địa điểm, nhiệt độ, tình trạng, thời điểm cập nhật, đơn vị độ C/độ F; Pin hiển thị phần trăm pin và trạng thái sạc; Ảnh hiển thị ảnh người dùng chọn.
Ví dụ: chọn Đồng hồ, nền màu hồng, phông chữ tròn, kích thước Small 2x2 → xem trước "21:30 AM", "28 May, 2025" → Add Widget → Set up Successfully!.

**Tác nhân**

- Người dùng
- Hệ thống

**Điều kiện kích hoạt**

Người dùng nhấn lối vào Tự thiết kế ở màn Home rồi chọn tạo Tiện ích.

**Điều kiện trước**

- Ứng dụng đã qua bước khởi đầu và đang ở màn Home.

**Điều kiện sau**

- Thành công: thiết kế được lưu trong danh sách thiết kế; tiện ích được hệ thống xác nhận đã thêm, có cấu hình riêng và được ghi vào nhóm Tiện ích của Của tôi.
- Thất bại: thiết kế đã lưu giữ nguyên; cấu hình chuẩn bị cho tiện ích chưa thêm bị xóa; Của tôi không thay đổi.

**Luồng chính**

FIG-095 — Minh hoạ luồng Tự thiết kế Tiện ích

![Minh hoạ luồng Tự thiết kế Tiện ích](images/FIG-095.png)

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn lối vào Tự thiết kế. | 2 | Mở màn Tự thiết kế. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Hiển thị màn Tự thiết kế với hai lựa chọn tạo Biểu tượng, tạo Tiện ích. | — |
| 5 | Nhấn lựa chọn Tiện ích. | 6 | Mở trình chỉnh sửa tiện ích. | ![Home](images/FIG-044.png) |
| 7 | — | 8 | Hiển thị loại Đồng hồ, Lịch, Thời tiết, Pin, Ảnh cùng mẫu của từng loại. | — |
| 9 | Nhấn một loại, nhấn một mẫu. | 10 | Loại và mẫu được tô sáng, xem trước hiển thị mẫu đã chọn. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 11 | Nhấn một ô màu nền. | 12 | Ô màu được đánh dấu, xem trước đổi màu nền. | (cùng màn hình trên) |
| 13 | Nhấn một phông chữ, nhấn một ô màu chữ. | 14 | Xem trước hiển thị chữ theo phông và màu đã chọn. | (cùng màn hình trên) |
| 15 | Chọn một kích thước Small 2x2, Medium 4x2, Large 4x4 mà mẫu hỗ trợ. | 16 | Kích thước được chọn hiển thị dưới bản xem trước. | (cùng màn hình trên) |
| 17 | — | 18 | Xem trước hiển thị đúng nền, phông chữ, kích thước. | (cùng màn hình trên) |
| 19 | Nhấn nút Lưu. | 20 | Hiển thị Loading. | (cùng màn hình trên) |
| 21 | — | 22 | Nút Add Widget đang bật. | (cùng màn hình trên) |
| 23 | Nhấn nút Add Widget. | 24 | Hiển thị Loading, khóa nút Add Widget. | (cùng màn hình trên) |
| 25 | — | 26 | Mở hộp thoại xác nhận thêm tiện ích của hệ thống. | — |
| 27 | — | 28 | Màn "Set up Successfully!" kèm Discover more, Top Themes For You. | ![Set up Successfully!](images/FIG-058.png) |

**Luồng thay thế**

**Biến thể nền ảnh**

Rẽ từ: luồng chính – bước 11

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn lựa chọn nền ảnh. | 2 | Mở trình chọn ảnh của hệ thống. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 3 | — | 4 | Mở trình chọn ảnh của hệ thống. | — |
| 5 | Chọn ảnh JPEG, PNG, WebP; kéo, phóng to để cắt. | 6 | Xem trước dùng ảnh đã cắt làm nền. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |

Quay về: bước 13 của luồng chính

**Đổi kích thước khi nền ảnh**

Rẽ từ: luồng chính – bước 15

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Chọn kích thước khác. | 2 | Yêu cầu cắt lại ảnh theo tỷ lệ kích thước mới. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |

Quay về: bước 18 của luồng chính

**Xin quyền vị trí thời tiết**

Rẽ từ: luồng chính – bước 9

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn loại Thời tiết. | 2 | Hiển thị giải thích lý do cần vị trí. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 3 | — | 4 | Hiển thị giải thích lý do cần vị trí gần đúng. | — |
| 5 | — | 6 | Mở hộp thoại quyền vị trí gần đúng của hệ thống. | — |

**Cấp quyền vị trí**

Rẽ từ: Xin quyền vị trí thời tiết – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Cho phép. | 2 | Đóng hộp thoại quyền, xem trước hiển thị thời tiết tại vị trí hiện tại. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 3 | — | 4 | Dùng vị trí gần đúng cho tiện ích thời tiết. | — |

Quay về: bước 11 của luồng chính

**Từ chối quyền vị trí**

Rẽ từ: Xin quyền vị trí thời tiết – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Từ chối. | 2 | Đóng hộp thoại quyền. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 3 | — | 4 | Hiển thị ô nhập thành phố thủ công. | — |
| 5 | Nhập tên thành phố. | 6 | Xem trước hiển thị thời tiết của thành phố đã nhập. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |

Quay về: bước 11 của luồng chính

**Đóng trình chọn ảnh**

Rẽ từ: Biến thể nền ảnh – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút đóng của trình chọn ảnh. | 2 | Quay lại trình chỉnh sửa, nền không đổi. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 3 | — | 4 | Giữ nguyên thiết kế, không báo lỗi. | — |

Quay về: bước 11 của luồng chính

**Để áp dụng sau**

Rẽ từ: luồng chính – bước 22

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Về màn Tự thiết kế, thiết kế giữ trong danh sách thiết kế. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |

Quay về: bước 4 của luồng chính

**Back khi chưa lưu**

Rẽ từ: luồng chính – bước 13

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Hiển thị hộp thoại "Discard Changes?". | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 3 | — | 4 | Hiển thị hộp thoại "Discard Changes?". | — |

**Leave ở hộp thoại**

Rẽ từ: Back khi chưa lưu – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Leave trên hộp thoại "Discard Changes?". | 2 | Bỏ thay đổi chưa lưu, về màn Tự thiết kế. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |

Quay về: bước 4 của luồng chính

**Tiếp tục chỉnh sửa**

Rẽ từ: Back khi chưa lưu – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút ở lại trên hộp thoại "Discard Changes?". | 2 | Đóng hộp thoại, trình chỉnh sửa giữ nguyên lựa chọn. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 3 | — | 4 | Đóng hộp thoại, giữ nguyên chỉnh sửa. | — |

Quay về: bước 13 của luồng chính

**Back khi chưa thay đổi**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Về màn Tự thiết kế, không hiện hộp thoại. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 3 | — | 4 | Về màn Tự thiết kế, không hiển thị hộp thoại. | — |

Quay về: bước 4 của luồng chính

**Hủy xác nhận thêm tiện ích**

Rẽ từ: luồng chính – bước 26

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Hủy trên hộp thoại thêm tiện ích. | 2 | Ẩn Loading, nút Add Widget bật lại; thiết kế giữ nguyên. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |

Quay về: bước 22 của luồng chính

**Rời ứng dụng giữa chừng**

Rẽ từ: luồng chính – bước 13

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Home của thiết bị. | 2 | Ứng dụng vào nền. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 3 | — | 4 | Giữ chỉnh sửa chưa lưu khi người dùng mở lại trong cùng phiên. | — |

Quay về: bước 13 của luồng chính

**Back tại màn Set up Successfully**

Rẽ từ: luồng chính – bước 28

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Về màn Tự thiết kế, không hiển thị hộp thoại. | ![Set up Successfully!](images/FIG-058.png) |

Quay về: bước 4 của luồng chính

**Khám phá thêm Chủ đề**

Rẽ từ: luồng chính – bước 28

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Discover more. | 2 | Mở danh sách Chủ đề. | ![Set up Successfully!](images/FIG-058.png) |

**Luồng ngoại lệ**

**Mất kết nối khi tải mẫu**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Mất kết nối khi tải mẫu tiện ích chưa có trên máy. | — |
| 3 | — | 4 | Hiển thị mẫu đã có trên máy, mẫu thiếu hiện thông báo cần kết nối mạng kèm Retry. | — |
| 5 | Nhấn Retry. | 6 | Hiển thị Loading rồi hiện đủ mẫu. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |

Quay về: bước 9 của luồng chính

**Tải mẫu quá lâu**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Tải mẫu tiện ích quá 15 giây chưa phản hồi. | — |
| 3 | — | 4 | Ẩn Loading, hiển thị lỗi kèm Retry. | — |
| 5 | Nhấn Retry. | 6 | Hiển thị Loading và tải lại mẫu. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |

Quay về: bước 9 của luồng chính

**Từ chối vĩnh viễn quyền vị trí**

Rẽ từ: Xin quyền vị trí thời tiết – bước 1

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Quyền vị trí đã bị từ chối vĩnh viễn khi chọn loại Thời tiết. | — |
| 3 | — | 4 | Hiển thị hướng dẫn kèm nút mở Cài đặt hệ thống và ô nhập thành phố, không hỏi lặp lại. | — |

Quay về: bước 11 của luồng chính

**Ảnh không hợp lệ**

Rẽ từ: Biến thể nền ảnh – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Chọn ảnh trong trình chọn ảnh. | 2 | Trình chọn ảnh đóng, hệ thống kiểm tra ảnh. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 3 | — | 4 | Thông báo không đọc được ảnh, gợi ý chọn ảnh khác và dùng màu nền; nền đang chọn không đổi. | (cùng màn hình trên) |

Quay về: bước 11 của luồng chính

**Không đủ bộ nhớ khi lưu**

Rẽ từ: luồng chính – bước 19

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Lưu. | 2 | Hiển thị Loading. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 3 | — | 4 | Ẩn Loading, thông báo không đủ dung lượng; chỉnh sửa giữ nguyên. | (cùng màn hình trên) |

Quay về: bước 19 của luồng chính

**Không thêm trực tiếp được**

Rẽ từ: luồng chính – bước 23

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Add Widget. | 2 | Hiển thị Loading. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 3 | — | 4 | Ẩn Loading, hiển thị hướng dẫn các bước thêm tiện ích từ danh sách tiện ích của hệ thống. | (cùng màn hình trên) |

**Màn hình chính không đủ chỗ**

Rẽ từ: luồng chính – bước 26

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút thêm trên hộp thoại xác nhận của hệ thống. | 2 | Ẩn Loading, thông báo màn hình chính không đủ chỗ, gợi ý dọn chỗ và chọn kích thước nhỏ hơn. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |

Quay về: bước 15 của luồng chính

**Lỗi khi thêm tiện ích**

Rẽ từ: luồng chính – bước 26

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Thêm tiện ích thất bại do lỗi hệ thống sau khi xác nhận. | — |
| 3 | — | 4 | Thông báo chưa thêm được tiện ích kèm nút Retry. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |
| 5 | Nhấn Retry. | 6 | Hiển thị Loading, gọi lại thêm tiện ích. | (cùng màn hình trên) |

Quay về: bước 26 của luồng chính

**Thời tiết chưa có dữ liệu**

Rẽ từ: luồng chính – bước 28

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Lấy dữ liệu thời tiết thất bại sau khi thêm tiện ích. | — |
| 3 | — | 4 | Tiện ích giữ dữ liệu cuối kèm thời điểm cập nhật; chưa có dữ liệu thì hiển thị "Chưa có dữ liệu". | — |

**Cuộc gọi đến khi chỉnh sửa**

Rẽ từ: luồng chính – bước 13

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Có cuộc gọi đến khi đang chỉnh sửa tiện ích. | — |
| 3 | — | 4 | Giữ nguyên chỉnh sửa khi người dùng quay lại. | — |

Quay về: bước 13 của luồng chính

**App vào nền khi chờ xác nhận**

Rẽ từ: luồng chính – bước 26

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ứng dụng vào nền khi đang chờ xác nhận thêm tiện ích. | — |
| 3 | — | 4 | Tiếp tục tại bước chờ xác nhận khi người dùng quay lại. | — |

Quay về: bước 26 của luồng chính

**Bấm Add Widget liên tiếp**

Rẽ từ: luồng chính – bước 23

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Add Widget nhiều lần. | 2 | Chỉ nhận lần nhấn đầu, khóa nút đến khi xử lý xong. | ![Choose Size Widget - Small 2x2](images/FIG-055.png) |

Quay về: bước 26 của luồng chính

**Quy tắc nghiệp vụ**

- Khi người dùng chọn mẫu thì kích thước mẫu không hỗ trợ bị vô hiệu hóa.
- Nút Add Widget mặc định ở trạng thái tắt; khi thiết kế đã lưu và cấu hình bắt buộc đã đủ (tiện ích thời tiết có vị trí hoặc thành phố) thì nút chuyển sang active.
- Nếu chọn Small thì tiện ích chỉ hiển thị thông tin cốt lõi; nếu chọn Medium thì hiển thị đầy đủ thông tin chính; nếu chọn Large thì hiển thị thêm thông tin bổ sung mẫu có.
- Khi đổi kích thước trong lúc dùng nền ảnh thì người dùng phải cắt lại ảnh theo tỷ lệ mới.
- Khi thiết kế chưa được áp dụng thành công thì không có mục tương ứng trong Của tôi.
- Khi hệ thống xác nhận đã thêm tiện ích thì tiện ích có cấu hình và ảnh lưu riêng, được ghi vào nhóm Tiện ích của Của tôi.
- Khi người dùng sửa thiết kế gốc thì tiện ích đã thêm trước đó không thay đổi.
- Từ chối quyền vị trí -> chuyển sang nhập thành phố thủ công; từ chối vĩnh viễn -> hiển thị hướng dẫn kèm nút mở Cài đặt, không hỏi lặp lại.
- Nếu người dùng hủy xác nhận hoặc màn hình chính không đủ chỗ thì xóa cấu hình và ảnh đã chuẩn bị cho tiện ích chưa thêm.
- Tiện ích Lịch không đọc sự kiện cá nhân của người dùng.

**Yêu cầu phi chức năng**

- Bản xem trước cập nhật trong 300 mili giây sau mỗi lần đổi nền, phông chữ, màu chữ, kích thước.
- Trình chỉnh sửa và tiện ích không phụ thuộc mạng (Đồng hồ, Lịch, Pin, Ảnh) dùng được khi ngoại tuyến.
- Tiện ích tiếp tục hiển thị sau khi khởi động lại thiết bị; ứng dụng không chạy dịch vụ nền thường trực.
- Vị trí gần đúng chỉ dùng để lấy thời tiết, không dùng để phân tích hành vi hay quảng cáo.
- Ảnh cá nhân được sao chép, thu nhỏ vào vùng lưu trữ riêng, không tải lên máy chủ.
- Trạng thái chỉnh sửa được giữ khi xoay màn hình, khi ứng dụng vào nền rồi mở lại.
- Thêm tiện ích hiển thị Loading và khóa nút trong suốt thời gian xử lý.

**Kiểm tra dữ liệu (Validation)**

- Ảnh nền chỉ chấp nhận ảnh tĩnh định dạng JPEG, PNG, WebP.
- Kích thước chọn phải thuộc tập kích thước mẫu khai báo hỗ trợ.
- Tiện ích Thời tiết phải có vị trí gần đúng hoặc tên thành phố không rỗng trước khi thêm.
- Đơn vị nhiệt độ chỉ nhận độ C hoặc độ F.
- Ảnh nền phải được cắt đúng tỷ lệ của kích thước đang chọn.

**API/Dữ liệu**

| Tên | Đầu vào | Đầu ra | Tích hợp |
|---|---|---|---|
| Lấy mẫu tiện ích | Loại tiện ích cần tải mẫu chưa có trên máy. | Danh sách mẫu, kích thước hỗ trợ, tài nguyên mẫu; lưu vào bộ nhớ đệm. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Lấy dữ liệu thời tiết | Vị trí gần đúng hoặc tên thành phố, đơn vị độ C/độ F. | Địa điểm, nhiệt độ, tình trạng thời tiết, thời điểm cập nhật. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Lưu thiết kế tiện ích | Loại, mẫu, nền màu hoặc bản sao ảnh, phông chữ, màu chữ, kích thước. | Thiết kế mới trong danh sách thiết kế. | Lưu trên máy |
| Thêm tiện ích | Cấu hình tiện ích, ảnh nền đã cắt, kích thước. | Kết quả xác nhận thêm; cấu hình riêng của tiện ích; mục mới trong nhóm Tiện ích của Của tôi. | Lưu trên máy |

**Sơ đồ luồng người dùng**

FIG-080 — Sơ đồ luồng người dùng (hệ thống tự vẽ từ use case)

![Sơ đồ luồng người dùng (hệ thống tự vẽ từ use case)](images/FIG-080.png)

```mermaid
flowchart TD
  N_START(("Bắt đầu"))
  S1(["Mở Tự thiết kế"])
  S2["Hiển thị lựa chọn tạo"]
  S3(["Chọn tạo Tiện ích"])
  S4["Hiển thị loại và mẫu"]
  S5(["Chọn loại và mẫu"])
  S6(["Chọn màu nền"])
  S7(["Chọn phông chữ, màu chữ"])
  S8(["Chọn kích thước"])
  S9["Cập nhật xem trước"]
  S10(["Nhấn Lưu"])
  S11["Lưu thiết kế"]
  S12(["Nhấn Add Widget"])
  S13["Mở hộp thoại hệ thống"]
  S14["Hiển thị Set up Successfully"]
  N_END(("Kết thúc"))
  F1S1(["Chọn nền ảnh"])
  F1S2["Mở trình chọn ảnh"]
  F1S3(["Chọn và cắt ảnh"])
  F2S1(["Đổi kích thước"])
  F2S2["Yêu cầu cắt lại ảnh"]
  F3S1(["Chọn loại Thời tiết"])
  F3S2["Giải thích quyền vị trí"]
  F3S3["Mở hộp thoại quyền"]
  F4S1(["Nhấn Cho phép"])
  F4S2["Dùng vị trí gần đúng"]
  F5S1(["Nhấn Từ chối"])
  F5S2["Hiện ô nhập thành phố"]
  F5S3(["Nhập thành phố"])
  F6S1(["Đóng trình chọn ảnh"])
  F6S2["Giữ nguyên thiết kế"]
  F7S1(["Nhấn Back"])
  F7S2["Về màn Tự thiết kế"]
  F8S1(["Nhấn Back"])
  F8S2["Hiện hộp thoại Discard Changes"]
  F9S1(["Nhấn Leave"])
  F9S2["Về màn Tự thiết kế"]
  F10S1(["Ở lại chỉnh sửa"])
  F10S2["Giữ chỉnh sửa"]
  F11S1(["Nhấn Back"])
  F11S2["Về màn Tự thiết kế"]
  F12S1(["Hủy thêm tiện ích"])
  F12S2["Giữ thiết kế"]
  F13S1(["Rời ứng dụng"])
  F13S2["Giữ chỉnh sửa"]
  F14S1(["Nhấn Back"])
  F14S2["Về màn Tự thiết kế"]
  F15S1(["Nhấn Discover more"])
  F16S1["Mất kết nối"]
  F16S2["Hiện thông báo kèm Retry"]
  F16S3(["Nhấn Retry"])
  F17S1["Hết thời gian chờ"]
  F17S2["Hiện lỗi kèm Retry"]
  F17S3(["Nhấn Retry"])
  F18S1["Quyền bị từ chối vĩnh viễn"]
  F18S2["Hiện hướng dẫn và nhập thành phố"]
  F19S1(["Chọn ảnh không hợp lệ"])
  F19S2["Báo lỗi ảnh"]
  F20S1(["Nhấn Lưu"])
  F20S2["Báo lỗi dung lượng"]
  F21S1(["Nhấn Add Widget"])
  F21S2["Hiện hướng dẫn thêm"]
  F22S1(["Xác nhận khi thiếu chỗ"])
  F22S2["Gợi ý kích thước nhỏ hơn"]
  F23S1["Thêm tiện ích thất bại"]
  F23S2["Hiện lỗi kèm Retry"]
  F23S3(["Nhấn Retry"])
  F24S1["Lỗi lấy thời tiết"]
  F24S2["Giữ dữ liệu cuối"]
  F25S1["Có cuộc gọi đến"]
  F25S2["Giữ chỉnh sửa"]
  F26S1["App vào nền"]
  F26S2["Tiếp tục bước dở"]
  F27S1(["Nhấn liên tiếp"])
  F27S2["Chặn thao tác trùng"]
  N_START --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> S6
  S6 --> S7
  S7 --> S8
  S8 --> S9
  S9 --> S10
  S10 --> S11
  S11 --> S12
  S12 --> S13
  S13 --> S14
  S14 --> N_END
  S6 -->|"Thay thế: Biến thể nền ảnh"| F1S1
  F1S1 --> F1S2
  F1S2 --> F1S3
  F1S3 -.->|"Quay lại"| S7
  S8 -->|"Thay thế: Đổi kích thước khi nền ảnh"| F2S1
  F2S1 --> F2S2
  F2S2 -.->|"Quay lại"| S9
  S5 -->|"Thay thế: Xin quyền vị trí thời tiết"| F3S1
  F3S1 --> F3S2
  F3S2 --> F3S3
  F3S3 -->|"Thay thế: Cấp quyền vị trí"| F4S1
  F4S1 --> F4S2
  F4S2 -.->|"Quay lại"| S6
  F3S3 -->|"Thay thế: Từ chối quyền vị trí"| F5S1
  F5S1 --> F5S2
  F5S2 --> F5S3
  F5S3 -.->|"Quay lại"| S6
  F1S2 -->|"Thay thế: Đóng trình chọn ảnh"| F6S1
  F6S1 --> F6S2
  F6S2 -.->|"Quay lại"| S6
  S11 -->|"Thay thế: Để áp dụng sau"| F7S1
  F7S1 --> F7S2
  F7S2 -.->|"Quay lại"| S2
  S7 -->|"Thay thế: Back khi chưa lưu"| F8S1
  F8S1 --> F8S2
  F8S2 -->|"Thay thế: Leave ở hộp thoại"| F9S1
  F9S1 --> F9S2
  F9S2 -.->|"Quay lại"| S2
  F8S2 -->|"Thay thế: Tiếp tục chỉnh sửa"| F10S1
  F10S1 --> F10S2
  F10S2 -.->|"Quay lại"| S7
  S4 -->|"Thay thế: Back khi chưa thay đổi"| F11S1
  F11S1 --> F11S2
  F11S2 -.->|"Quay lại"| S2
  S13 -->|"Thay thế: Hủy xác nhận thêm tiện ích"| F12S1
  F12S1 --> F12S2
  F12S2 -.->|"Quay lại"| S11
  S7 -->|"Thay thế: Rời ứng dụng giữa chừng"| F13S1
  F13S1 --> F13S2
  F13S2 -.->|"Quay lại"| S7
  S14 -->|"Thay thế: Back tại màn Set up Successfully"| F14S1
  F14S1 --> F14S2
  F14S2 -.->|"Quay lại"| S2
  S14 -->|"Thay thế: Khám phá thêm Chủ đề"| F15S1
  F15S1 --> N_END
  S4 -->|"Ngoại lệ: Mất kết nối khi tải mẫu"| F16S1
  F16S1 --> F16S2
  F16S2 --> F16S3
  F16S3 -.->|"Quay lại"| S5
  S4 -->|"Ngoại lệ: Tải mẫu quá lâu"| F17S1
  F17S1 --> F17S2
  F17S2 --> F17S3
  F17S3 -.->|"Quay lại"| S5
  F3S1 -->|"Ngoại lệ: Từ chối vĩnh viễn quyền vị trí"| F18S1
  F18S1 --> F18S2
  F18S2 -.->|"Quay lại"| S6
  F1S3 -->|"Ngoại lệ: Ảnh không hợp lệ"| F19S1
  F19S1 --> F19S2
  F19S2 -.->|"Quay lại"| S6
  S10 -->|"Ngoại lệ: Không đủ bộ nhớ khi lưu"| F20S1
  F20S1 --> F20S2
  F20S2 -.->|"Quay lại"| S10
  S12 -->|"Ngoại lệ: Không thêm trực tiếp được"| F21S1
  F21S1 --> F21S2
  F21S2 --> N_END
  S13 -->|"Ngoại lệ: Màn hình chính không đủ chỗ"| F22S1
  F22S1 --> F22S2
  F22S2 -.->|"Quay lại"| S8
  S13 -->|"Ngoại lệ: Lỗi khi thêm tiện ích"| F23S1
  F23S1 --> F23S2
  F23S2 --> F23S3
  F23S3 -.->|"Quay lại"| S13
  S14 -->|"Ngoại lệ: Thời tiết chưa có dữ liệu"| F24S1
  F24S1 --> F24S2
  F24S2 --> N_END
  S7 -->|"Ngoại lệ: Cuộc gọi đến khi chỉnh sửa"| F25S1
  F25S1 --> F25S2
  F25S2 -.->|"Quay lại"| S7
  S13 -->|"Ngoại lệ: App vào nền khi chờ xác nhận"| F26S1
  F26S1 --> F26S2
  F26S2 -.->|"Quay lại"| S13
  S12 -->|"Ngoại lệ: Bấm Add Widget liên tiếp"| F27S1
  F27S1 --> F27S2
  F27S2 -.->|"Quay lại"| S13
```

**Screen Description**

| Màn | Mô tả màn hình | Giao diện |
|---|---|---|
| Home | - Màn Home là điểm vào các nhóm tính năng.<br>- Nội dung chính: Get Theme, Icons Set, DIY Icons, Widgets, Wallpaper, tab Category.<br><br>Tự thiết kế:<br>- User nhấn lối vào Tự thiết kế → hệ thống mở màn Tự thiết kế. | ![Home - màn hình chính với Get Theme, Icons Set, DIY Icons, Widgets, Wallpaper](images/FIG-044.png) |
| Choose Size Widget - Small 2x2 | - Màn chọn kích thước và xem trước tiện ích.<br>- Xem trước: "21:30 AM", "28 May, 2025" theo 3 kích thước.<br>- Nhãn kích thước: Small 2x2.<br><br>Lưu:<br>- User nhấn Lưu → hệ thống lưu thiết kế vào danh sách thiết kế và bật nút Add Widget.<br>- Trong thời gian xử lý → hiển thị Loading. Thành công → bật nút Add Widget. Thất bại → báo lỗi không đủ dung lượng, giữ chỉnh sửa.<br><br>Add Widget:<br>- User nhấn Add Widget → hệ thống mở hộp thoại xác nhận thêm tiện ích.<br>- Thiếu cấu hình bắt buộc → nút tắt; đủ cấu hình → nút active.<br><br>Loading:<br>- Trong thời gian xử lý → hiển thị Loading, khóa nút Add Widget.<br>- Thành công → mở màn Set up Successfully!.<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm Retry; Retry → gọi lại thêm tiện ích.<br>- Không đủ chỗ → gợi ý dọn chỗ, chọn kích thước nhỏ hơn.<br><br>Back:<br>- User nhấn Back khi có thay đổi chưa lưu → hiển thị hộp thoại Discard Changes?.<br>- User nhấn Back sau khi đã lưu → về màn Tự thiết kế, thiết kế đã lưu được giữ. | ![Choose Size Widget - kích thước Small 2x2](images/FIG-055.png) |
| Choose Size Widget - Medium 4x2 | - Trạng thái màn Choose Size Widget khi chọn kích thước Medium 4x2.<br>- Xem trước hiển thị đầy đủ thông tin chính của loại tiện ích; nhãn kích thước Medium 4x2.<br><br>Chọn kích thước:<br>- User nhấn một kích thước khác → hệ thống cập nhật xem trước theo kích thước mới.<br>- Kích thước mẫu không hỗ trợ bị vô hiệu hóa.<br><br>Add Widget:<br>- User nhấn Add Widget → hệ thống mở hộp thoại xác nhận thêm tiện ích kích thước Medium 4x2.<br>- Trong thời gian xử lý → hiển thị Loading, khóa nút. Thành công → mở màn Set up Successfully!. Thất bại → hiển thị lỗi kèm Retry.<br><br>Back:<br>- User nhấn Back → về màn Tự thiết kế, thiết kế đã lưu được giữ. | ![Choose Size Widget - kích thước Medium 4x2](images/FIG-056.png) |
| Choose Size Widget - Large 4x4 | - Trạng thái màn Choose Size Widget khi chọn kích thước Large 4x4.<br>- Xem trước hiển thị đầy đủ thông tin và thông tin bổ sung của mẫu; nhãn kích thước Large 4x4.<br><br>Chọn kích thước:<br>- User nhấn một kích thước khác → hệ thống cập nhật xem trước theo kích thước mới.<br>- Kích thước mẫu không hỗ trợ bị vô hiệu hóa.<br><br>Add Widget:<br>- User nhấn Add Widget → hệ thống mở hộp thoại xác nhận thêm tiện ích kích thước Large 4x4.<br>- Trong thời gian xử lý → hiển thị Loading, khóa nút. Thành công → mở màn Set up Successfully!. Thất bại → hiển thị lỗi kèm Retry.<br>- Màn hình chính không đủ chỗ → gợi ý dọn chỗ, chọn kích thước nhỏ hơn.<br><br>Back:<br>- User nhấn Back → về màn Tự thiết kế, thiết kế đã lưu được giữ. | ![Choose Size Widget - kích thước Large 4x4](images/FIG-057.png) |
| Set up Successfully! | - Màn báo thêm tiện ích thành công.<br>- Nội dung: "Set up Successfully!", Discover more, Top Themes For You.<br><br>Discover more:<br>- User nhấn Discover more → mở danh sách Chủ đề.<br><br>Back:<br>- User nhấn Back → về màn Tự thiết kế. | ![Set up Successfully! - thêm tiện ích thành công](images/FIG-058.png) |

### 4.14 UC-014 — Quản lý danh sách thiết kế trong My Theme

**Mục tiêu**

Cho phép người dùng xem trong My Theme các thiết kế Biểu tượng và Tiện ích đã tự tạo, mở lại để sửa, áp dụng hoặc xóa.

**Mô tả**

Danh sách thiết kế tự tạo được lưu và hiển thị trong My Theme, gồm mọi thiết kế đã lưu, kể cả thiết kế chưa áp dụng.
Mỗi mục trong danh sách hiển thị:
- Ảnh xem trước thiết kế.
- Loại: Biểu tượng, Tiện ích.
- Thời điểm lưu gần nhất.
Thao tác trên mỗi mục: Sửa (mở trình chỉnh sửa với cấu hình đã lưu), Áp dụng (theo luồng tạo lối tắt của UC-012 hoặc thêm tiện ích của UC-013), Xóa (có xác nhận).
Khi My Theme chưa có thiết kế tự tạo nào, màn hiển thị gợi ý bắt đầu tạo Biểu tượng, Tiện ích.

**Tác nhân**

- Người dùng
- Hệ thống

**Điều kiện kích hoạt**

Người dùng nhấn My Theme ở màn Home.

**Điều kiện trước**

- Ứng dụng đã qua bước khởi đầu và đang ở màn Home.

**Điều kiện sau**

- Thành công: thiết kế trong My Theme được cập nhật, áp dụng hoặc xóa theo thao tác của người dùng.
- Thất bại: thiết kế trong My Theme giữ nguyên như trước thao tác.

**Luồng chính**

FIG-102 — Minh hoạ luồng Quản lý danh sách thiết kế trong My Theme

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn lối vào My Theme. | 2 | Mở màn My Theme. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Mỗi mục hiện ảnh xem trước, loại, thời điểm lưu gần nhất. | — |
| 5 | Nhấn một mục trong danh sách. | 6 | Hiển thị thao tác Sửa, Áp dụng, Xóa của thiết kế. | — |
| 7 | Nhấn Sửa. | 8 | Các mục Icon Style, Icon Color, Icon Size, Background hiện lựa chọn đã lưu. | ![DIY Icons - sửa thiết kế](images/FIG-048.png) |
| 9 | Đổi kiểu, màu, cỡ, nền; nhấn Continue. | 10 | Hiển thị Loading trên nút Continue, khóa nút. | (cùng màn hình trên) |
| 11 | — | 12 | Danh sách biểu tượng theo thiết kế mới, nút Apply từng dòng. | ![Selected Icons - áp dụng thiết kế](images/FIG-045.png) |

**Luồng thay thế**

**Áp dụng thiết kế Biểu tượng**

Rẽ từ: luồng chính – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Áp dụng. | 2 | Hiển thị màn Selected Icons của thiết kế. | ![Selected Icons - áp dụng thiết kế](images/FIG-045.png) |
| 3 | Tích dòng, nhấn Install selected icons. | 4 | Hiển thị Loading, sau đó dòng thành công hiện Applied. | (cùng màn hình trên) |

**Áp dụng thiết kế Tiện ích**

Rẽ từ: luồng chính – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Áp dụng. | 2 | Chạy luồng thêm tiện ích của UC-013 từ bước Add Widget. | — |

**Sửa thiết kế Tiện ích**

Rẽ từ: luồng chính – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Sửa. | 2 | Mở trình chỉnh sửa tiện ích với cấu hình đã lưu. | — |
| 3 | Đổi nền, phông chữ, kích thước; nhấn Lưu. | 4 | — | — |

Quay về: bước 4 của luồng chính

**Xóa thiết kế**

Rẽ từ: luồng chính – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Xóa. | 2 | Hiển thị hộp thoại xác nhận xóa với nút Cancel, Delete. | — |

**Xác nhận xóa**

Rẽ từ: Xóa thiết kế – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Delete. | 2 | Xóa thiết kế khỏi My Theme cùng bản sao ảnh không còn được lối tắt, tiện ích nào dùng, cập nhật danh sách. | — |

Quay về: bước 4 của luồng chính

**Hủy xóa**

Rẽ từ: Xóa thiết kế – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Cancel. | 2 | Đóng hộp thoại, giữ thiết kế trong My Theme. | — |

Quay về: bước 4 của luồng chính

**Chưa có thiết kế**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Mở My Theme khi chưa lưu thiết kế tự tạo nào. | 2 | Hiển thị gợi ý bắt đầu tạo Biểu tượng, Tiện ích. | — |
| 3 | Nhấn gợi ý tạo Biểu tượng. | 4 | — | — |

**Back khi sửa chưa lưu**

Rẽ từ: luồng chính – bước 9

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Hiển thị hộp thoại Discard Changes?. | ![DIY Icons - sửa thiết kế](images/FIG-048.png) |
| 3 | — | 4 | Hiển thị hộp thoại "Discard Changes?". | — |

**Leave khi sửa**

Rẽ từ: Back khi sửa chưa lưu – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Leave. | 2 | Bỏ thay đổi, giữ bản đã lưu, về danh sách thiết kế trong My Theme. | — |

Quay về: bước 4 của luồng chính

**Ở lại khi sửa**

Rẽ từ: Back khi sửa chưa lưu – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút ở lại. | 2 | Màn DIY Icons giữ các lựa chọn đang sửa. | ![DIY Icons - sửa thiết kế](images/FIG-048.png) |

Quay về: bước 9 của luồng chính

**Back khi chưa sửa**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Đóng màn DIY Icons. | ![DIY Icons - sửa thiết kế](images/FIG-048.png) |
| 3 | — | 4 | Về danh sách thiết kế trong My Theme, không hiển thị hộp thoại. | — |

Quay về: bước 4 của luồng chính

**Back tại Selected Icons**

Rẽ từ: luồng chính – bước 12

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Đóng màn Selected Icons. | ![Selected Icons - áp dụng thiết kế](images/FIG-045.png) |
| 3 | — | 4 | Về danh sách thiết kế trong My Theme, thiết kế đã lưu đè giữ nguyên. | — |

Quay về: bước 4 của luồng chính

**Back tại My Theme**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Back. | 2 | Màn Home hiển thị. | ![Home](images/FIG-044.png) |

Quay về: bước 1 của luồng chính

**Rời ứng dụng giữa chừng**

Rẽ từ: luồng chính – bước 9

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Home của thiết bị. | 2 | Ứng dụng vào nền. | ![DIY Icons - sửa thiết kế](images/FIG-048.png) |
| 3 | — | 4 | Giữ chỉnh sửa chưa lưu khi mở lại trong cùng phiên. | — |

Quay về: bước 9 của luồng chính

**Luồng ngoại lệ**

**Không đủ bộ nhớ khi lưu đè**

Rẽ từ: luồng chính – bước 9

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Continue. | 2 | Hiển thị Loading trên nút Continue. | ![DIY Icons - sửa thiết kế](images/FIG-048.png) |
| 3 | — | 4 | Ẩn Loading, hiện thông báo không đủ dung lượng. | (cùng màn hình trên) |

Quay về: bước 9 của luồng chính

**Bấm Continue liên tiếp**

Rẽ từ: luồng chính – bước 9

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Continue nhiều lần. | 2 | Nút Continue bị khóa sau lần nhấn đầu. | ![DIY Icons - sửa thiết kế](images/FIG-048.png) |
| 3 | — | 4 | Chỉ lưu đè một lần, mở màn Selected Icons khi xong. | — |

Quay về: bước 12 của luồng chính

**Ảnh của thiết kế bị hỏng**

Rẽ từ: luồng chính – bước 7

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Bản sao ảnh của thiết kế không đọc được khi mở để sửa. | — |
| 3 | — | 4 | Màn DIY Icons hiện nền màu mặc định kèm thông báo chọn ảnh khác. | ![DIY Icons - sửa thiết kế](images/FIG-048.png) |

Quay về: bước 9 của luồng chính

**Mất kết nối khi mở thiết kế**

Rẽ từ: luồng chính – bước 7

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Mất kết nối khi tải mẫu của thiết kế chưa có trên máy. | — |
| 3 | — | 4 | Hiển thị thông báo cần kết nối mạng kèm Retry, giữ danh sách My Theme. | — |
| 5 | Nhấn Retry. | 6 | Hiển thị Loading rồi mở trình chỉnh sửa. | — |

Quay về: bước 7 của luồng chính

**Tải mẫu quá lâu**

Rẽ từ: luồng chính – bước 7

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Tải mẫu của thiết kế quá 15 giây chưa phản hồi. | — |
| 3 | — | 4 | Ẩn Loading, hiển thị lỗi kèm Retry. | — |

Quay về: bước 7 của luồng chính

**Đọc danh sách My Theme thất bại**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Lỗi đọc bộ nhớ khi tải danh sách thiết kế trong My Theme. | — |
| 3 | — | 4 | Hiển thị thông báo lỗi kèm Retry; Retry đọc lại danh sách. | — |

Quay về: bước 4 của luồng chính

**Xóa thất bại**

Rẽ từ: Xác nhận xóa – bước 1

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Lỗi ghi bộ nhớ khi xóa thiết kế. | — |
| 3 | — | 4 | Báo lỗi kèm Retry, giữ thiết kế trong My Theme. | — |

Quay về: bước 4 của luồng chính

**Bấm Delete liên tiếp**

Rẽ từ: Xóa thiết kế – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Delete nhiều lần. | 2 | Chỉ xử lý lần nhấn đầu, khóa nút đến khi xóa xong. | — |

Quay về: bước 4 của luồng chính

**Cuộc gọi đến khi sửa**

Rẽ từ: luồng chính – bước 9

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Có cuộc gọi đến khi đang sửa thiết kế. | — |
| 3 | — | 4 | Màn DIY Icons giữ các lựa chọn đang sửa. | ![DIY Icons - sửa thiết kế](images/FIG-048.png) |

Quay về: bước 9 của luồng chính

**Quy tắc nghiệp vụ**

- Mọi thiết kế tự tạo đã lưu được lưu trong My Theme, kể cả thiết kế chưa áp dụng, sắp xếp theo thời điểm lưu gần nhất trước.
- Nếu My Theme chưa có thiết kế tự tạo nào thì hiển thị gợi ý bắt đầu tạo Biểu tượng, Tiện ích.
- Khi người dùng lưu một thiết kế mới ở UC-012 hoặc UC-013 thì thiết kế được thêm vào đầu danh sách My Theme.
- Khi người dùng lưu thay đổi thì thiết kế trong My Theme được ghi đè và cập nhật thời điểm lưu; lối tắt, tiện ích đã áp dụng trước đó không thay đổi.
- Khi xóa một thiết kế thì phải xác nhận trước; sau xác nhận thì xóa thiết kế khỏi My Theme cùng bản sao ảnh, trừ bản sao đang được lối tắt hoặc tiện ích trên màn hình chính sử dụng.
- Khi xóa thiết kế thì thành phần đang hiển thị trên màn hình chính không thay đổi.
- Thiết kế trong My Theme chỉ lưu trên thiết bị, không tải lên máy chủ; gỡ ứng dụng thì thiết kế bị xóa.

**Yêu cầu phi chức năng**

- Danh sách My Theme hiển thị trong 1 giây, dùng ảnh thu nhỏ.
- Danh sách My Theme, sửa, xóa thiết kế dùng được khi ngoại tuyến.
- Nâng cấp ứng dụng không làm mất thiết kế đã lưu trong My Theme.
- Thao tác xóa và lưu đè hiển thị Loading, khóa nút trong thời gian xử lý.
- Vị trí cuộn danh sách My Theme được giữ khi quay lại từ trình chỉnh sửa.

**Kiểm tra dữ liệu (Validation)**

- Thiết kế chỉ mở để sửa khi dữ liệu cấu hình đọc được.
- Lưu đè chỉ thực hiện khi thiết bị đủ dung lượng trống.
- Thao tác Xóa chỉ thực hiện khi người dùng nhấn Delete trên hộp thoại xác nhận.
- Nút Install selected icons chỉ bật khi đã chọn ít nhất 1 dòng.

**API/Dữ liệu**

| Tên | Đầu vào | Đầu ra | Tích hợp |
|---|---|---|---|
| Đọc danh sách My Theme | Yêu cầu mở My Theme. | Danh sách thiết kế tự tạo: ảnh xem trước, loại, thời điểm lưu. | Lưu trên máy |
| Lưu đè thiết kế | Cấu hình thiết kế đã sửa. | Thiết kế trong My Theme cập nhật kèm thời điểm lưu mới. | Lưu trên máy |
| Xóa thiết kế | Mã thiết kế cần xóa. | Thiết kế và bản sao ảnh không còn dùng bị xóa; danh sách My Theme cập nhật. | Lưu trên máy |

**Sơ đồ luồng người dùng**

FIG-081 — Sơ đồ luồng người dùng (hệ thống tự vẽ từ use case)

![Sơ đồ luồng người dùng (hệ thống tự vẽ từ use case)](images/FIG-081.png)

```mermaid
flowchart TD
  N_START(("Bắt đầu"))
  S1(["Mở My Theme"])
  S2["Hiển thị danh sách thiết kế"]
  S3(["Chọn thiết kế"])
  S4["Hiển thị thao tác"]
  S5(["Nhấn Sửa"])
  S6["Mở DIY Icons"]
  S7(["Sửa và nhấn Continue"])
  S8["Lưu đè thiết kế"]
  N_END(("Kết thúc"))
  F1S1(["Nhấn Áp dụng"])
  F1S2["Hiển thị Selected Icons"]
  F1S3(["Tạo lối tắt"])
  F2S1(["Nhấn Áp dụng tiện ích"])
  F2S2["Thêm tiện ích"]
  F3S1(["Nhấn Sửa tiện ích"])
  F3S2["Mở trình chỉnh sửa tiện ích"]
  F3S3(["Lưu thay đổi"])
  F4S1(["Nhấn Xóa"])
  F4S2["Hiện hộp thoại xác nhận"]
  F5S1(["Nhấn Delete"])
  F5S2["Xóa và cập nhật danh sách"]
  F6S1(["Nhấn Cancel"])
  F6S2["Giữ thiết kế"]
  F7S1(["Mở danh sách rỗng"])
  F7S2["Hiện gợi ý tạo"]
  F7S3(["Bắt đầu tạo Biểu tượng"])
  F8S1(["Nhấn Back"])
  F8S2["Hiện hộp thoại Discard Changes"]
  F9S1(["Nhấn Leave"])
  F9S2["Về My Theme"]
  F10S1(["Ở lại chỉnh sửa"])
  F10S2["Giữ chỉnh sửa"]
  F11S1(["Nhấn Back"])
  F11S2["Về My Theme"]
  F12S1(["Nhấn Back"])
  F12S2["Về My Theme"]
  F13S1(["Nhấn Back"])
  F13S2["Về màn Home"]
  F14S1(["Rời ứng dụng"])
  F14S2["Giữ chỉnh sửa"]
  F15S1(["Nhấn Continue"])
  F15S2["Báo lỗi dung lượng"]
  F16S1(["Nhấn liên tiếp"])
  F16S2["Chặn thao tác trùng"]
  F17S1["Ảnh không đọc được"]
  F17S2["Báo lỗi ảnh"]
  F18S1["Mất kết nối"]
  F18S2["Hiện thông báo kèm Retry"]
  F18S3(["Nhấn Retry"])
  F19S1["Hết thời gian chờ"]
  F19S2["Hiện lỗi kèm Retry"]
  F20S1["Lỗi đọc danh sách"]
  F20S2["Hiện lỗi kèm Retry"]
  F21S1["Lỗi khi xóa"]
  F21S2["Hiện lỗi kèm Retry"]
  F22S1(["Nhấn liên tiếp"])
  F22S2["Chặn thao tác trùng"]
  F23S1["Có cuộc gọi đến"]
  F23S2["Giữ chỉnh sửa"]
  N_START --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> S6
  S6 --> S7
  S7 --> S8
  S8 --> N_END
  S4 -->|"Thay thế: Áp dụng thiết kế Biểu tượng"| F1S1
  F1S1 --> F1S2
  F1S2 --> F1S3
  F1S3 --> N_END
  S4 -->|"Thay thế: Áp dụng thiết kế Tiện ích"| F2S1
  F2S1 --> F2S2
  F2S2 --> N_END
  S4 -->|"Thay thế: Sửa thiết kế Tiện ích"| F3S1
  F3S1 --> F3S2
  F3S2 --> F3S3
  F3S3 -.->|"Quay lại"| S2
  S4 -->|"Thay thế: Xóa thiết kế"| F4S1
  F4S1 --> F4S2
  F4S2 -->|"Thay thế: Xác nhận xóa"| F5S1
  F5S1 --> F5S2
  F5S2 -.->|"Quay lại"| S2
  F4S2 -->|"Thay thế: Hủy xóa"| F6S1
  F6S1 --> F6S2
  F6S2 -.->|"Quay lại"| S2
  S2 -->|"Thay thế: Chưa có thiết kế"| F7S1
  F7S1 --> F7S2
  F7S2 --> F7S3
  F7S3 --> N_END
  S7 -->|"Thay thế: Back khi sửa chưa lưu"| F8S1
  F8S1 --> F8S2
  F8S2 -->|"Thay thế: Leave khi sửa"| F9S1
  F9S1 --> F9S2
  F9S2 -.->|"Quay lại"| S2
  F8S2 -->|"Thay thế: Ở lại khi sửa"| F10S1
  F10S1 --> F10S2
  F10S2 -.->|"Quay lại"| S7
  S6 -->|"Thay thế: Back khi chưa sửa"| F11S1
  F11S1 --> F11S2
  F11S2 -.->|"Quay lại"| S2
  S8 -->|"Thay thế: Back tại Selected Icons"| F12S1
  F12S1 --> F12S2
  F12S2 -.->|"Quay lại"| S2
  S2 -->|"Thay thế: Back tại My Theme"| F13S1
  F13S1 --> F13S2
  F13S2 -.->|"Quay lại"| S1
  S7 -->|"Thay thế: Rời ứng dụng giữa chừng"| F14S1
  F14S1 --> F14S2
  F14S2 -.->|"Quay lại"| S7
  S7 -->|"Ngoại lệ: Không đủ bộ nhớ khi lưu đè"| F15S1
  F15S1 --> F15S2
  F15S2 -.->|"Quay lại"| S7
  S7 -->|"Ngoại lệ: Bấm Continue liên tiếp"| F16S1
  F16S1 --> F16S2
  F16S2 -.->|"Quay lại"| S8
  S5 -->|"Ngoại lệ: Ảnh của thiết kế bị hỏng"| F17S1
  F17S1 --> F17S2
  F17S2 -.->|"Quay lại"| S7
  S5 -->|"Ngoại lệ: Mất kết nối khi mở thiết kế"| F18S1
  F18S1 --> F18S2
  F18S2 --> F18S3
  F18S3 -.->|"Quay lại"| S5
  S5 -->|"Ngoại lệ: Tải mẫu quá lâu"| F19S1
  F19S1 --> F19S2
  F19S2 -.->|"Quay lại"| S5
  S2 -->|"Ngoại lệ: Đọc danh sách My Theme thất bại"| F20S1
  F20S1 --> F20S2
  F20S2 -.->|"Quay lại"| S2
  F5S1 -->|"Ngoại lệ: Xóa thất bại"| F21S1
  F21S1 --> F21S2
  F21S2 -.->|"Quay lại"| S2
  F4S2 -->|"Ngoại lệ: Bấm Delete liên tiếp"| F22S1
  F22S1 --> F22S2
  F22S2 -.->|"Quay lại"| S2
  S7 -->|"Ngoại lệ: Cuộc gọi đến khi sửa"| F23S1
  F23S1 --> F23S2
  F23S2 -.->|"Quay lại"| S7
```

**Screen Description**

| Màn | Mô tả màn hình | Giao diện |
|---|---|---|
| Home | - Màn Home là điểm vào các nhóm tính năng.<br>- Nội dung chính: Get Theme, Icons Set, DIY Icons, Widgets, Wallpaper, tab Category, lối vào My Theme.<br><br>My Theme:<br>- User nhấn My Theme → hệ thống mở màn My Theme với danh sách thiết kế tự tạo, mới nhất trước.<br>- Trong thời gian đọc danh sách → hiển thị Loading. Thất bại → hiển thị lỗi kèm Retry. | ![Home - màn hình chính với Get Theme, Icons Set, DIY Icons, Widgets, Wallpaper](images/FIG-044.png) |
| DIY Icons - sửa thiết kế | - Màn DIY Icons mở lại với cấu hình đã lưu của thiết kế trong My Theme.<br>- Icon Style, Icon Color, Icon Size, Background hiện lựa chọn đã lưu.<br><br>Continue:<br>- User nhấn Continue → hệ thống ghi đè thiết kế trong My Theme, mở Selected Icons.<br>- Trong thời gian xử lý → hiển thị Loading, khóa nút. Thất bại → báo lỗi không đủ dung lượng, giữ bản cũ.<br><br>Back:<br>- User nhấn Back khi đã sửa → hiển thị hộp thoại Discard Changes?.<br>- User nhấn Back khi chưa sửa → về danh sách thiết kế trong My Theme. | ![DIY Icons - trình tự thiết kế biểu tượng (khung 1)](images/FIG-048.png) |
| Selected Icons - áp dụng thiết kế | - Màn Selected Icons của thiết kế đang mở từ My Theme.<br>- Mỗi dòng: ô chọn, biểu tượng thiết kế, mũi tên, ứng dụng đích, nút Apply.<br><br>Install selected icons:<br>- Chưa chọn dòng nào → nút tắt.<br>- Đã chọn ít nhất 1 dòng → nút active, User nhấn → hệ thống tạo lối tắt.<br><br>Loading:<br>- Trong thời gian xử lý → hiển thị Loading, khóa nút.<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm Retry; Retry → tạo lại lối tắt.<br><br>Back:<br>- User nhấn Back → về danh sách thiết kế trong My Theme. | ![Custom icons - Selected Icons với Install selected icons](images/FIG-045.png) |

### 4.15 UC-015 — Xem và áp dụng lại mục trong Của tôi

**Mục tiêu**

Xem các thành phần đã áp dụng thành công và áp dụng lại riêng từng mục.

**Mô tả**

Của tôi (màn My Theme) chứa mọi thành phần đã áp dụng thành công trên thiết bị, bất kể nguồn từ Chủ đề, thư viện độc lập hay Tự thiết kế, để người dùng xem lại và áp dụng lại riêng từng mục.
- Ba nhóm hiển thị theo tab: Themes (nhóm Hình nền), Icons (nhóm Biểu tượng), Widget (nhóm Tiện ích).
- Mỗi mục là một thành phần: một hình nền, một lối tắt biểu tượng hoặc một tiện ích. Trong nhóm Biểu tượng, mỗi lối tắt là một mục riêng; tab Icons gom các lối tắt có cùng bộ biểu tượng nguồn thành một thẻ bộ mang tên bộ (Name of set), mở thẻ bộ thì thấy danh sách từng lối tắt của bộ [⚠ Vấn đề #34](#issue-iss-034).
- Thông tin mỗi mục: ảnh xem trước, nguồn (tên Chủ đề, thư viện độc lập hoặc Tự thiết kế), cách áp dụng (áp dụng tất cả hoặc riêng lẻ), thời điểm áp dụng gần nhất; riêng hình nền có thêm đích đã đặt (Màn hình chính, Màn hình khóa, Cả hai).
- Nhãn Used đánh dấu mục áp dụng thành công gần nhất trong nhóm; ở tab Icons nhãn Used nằm trên thẻ bộ chứa lối tắt áp dụng gần nhất.
- Áp dụng lại chỉ áp dụng riêng mục đó theo luồng của thành phần: Hình nền theo UC-007, Biểu tượng theo UC-008, Tiện ích theo UC-009.

**Tác nhân**

- Người dùng
- Hệ thống

**Điều kiện kích hoạt**

Người dùng nhấn Mine ở màn Home rồi nhấn thẻ My Theme.

**Điều kiện trước**

- Ứng dụng đã hoàn tất bước khởi đầu và đang ở màn Home.
- Muốn áp dụng lại: Của tôi có ít nhất một mục.

**Điều kiện sau**

- Thành công: Mục được áp dụng lại lên màn hình chính, thời điểm áp dụng gần nhất được cập nhật, không tạo mục trùng.
- Thất bại: Màn hình chính và dữ liệu Của tôi giữ nguyên trạng thái trước.

**Luồng chính**

FIG-097 — Minh hoạ luồng Xem và áp dụng lại mục trong Của tôi

![Minh hoạ luồng Xem và áp dụng lại mục trong Của tôi](images/FIG-097.png)

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn biểu tượng Mine. | 2 | Mở màn Mine. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Thẻ My Theme hiển thị tổng số mục trong Của tôi. | ![Mine](images/FIG-071.png) |
| 5 | Nhấn nút mũi tên trên thẻ My Theme. | 6 | Chuyển sang màn My Theme. | (cùng màn hình trên) |
| 7 | — | 8 | Tab Themes được tô hồng, danh sách mục kèm nhãn Used. | ![My Theme - tab Themes có nội dung](images/FIG-063.png) |
| 9 | Nhấn tab Icons hoặc tab Widget. | 10 | Tab được chọn tô hồng, Your Content đổi theo nhóm; tab Icons hiển thị thẻ theo bộ biểu tượng. | ![My Theme - tab Icons có nội dung](images/FIG-066.png) |
| 11 | Nhấn một thẻ. | 12 | Mở màn chi tiết của thẻ. | ![My Theme - tab Themes có nội dung](images/FIG-063.png) |
| 13 | — | 14 | Hình nền mở màn Install tab Wallpapers; thẻ bộ biểu tượng mở màn Selected Icons liệt kê từng lối tắt của bộ; tiện ích mở màn Choose Size Widget. | ![My Theme - chi tiết hình nền](images/FIG-059.png) |
| 15 | Nhấn Apply. | 16 | Nút chuyển sang trạng thái chờ. | (cùng màn hình trên) |
| 17 | — | 18 | Loading hiển thị, nút Apply bị khóa. | (cùng màn hình trên) |
| 19 | — | 20 | Toast thành công; mục mang nhãn Used, không có mục trùng. | ![My Theme - tab Themes có nội dung](images/FIG-063.png) |

**Luồng thay thế**

**Biến thể Hình nền**

Rẽ từ: luồng chính – bước 15

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Apply. | 2 | Hiển thị bảng chọn đích, đích đã lưu được chọn sẵn. | ![My Theme - chi tiết hình nền](images/FIG-059.png) |
| 3 | — | 4 | Đặt hình nền theo đích đã chọn theo luồng UC-007. | — |

Quay về: bước 20 của luồng chính

**Biến thể Biểu tượng**

Rẽ từ: luồng chính – bước 15

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Chọn lối tắt hoặc nhấn Select All, nhấn Apply all. | 2 | Hiển thị lần lượt hộp thoại xác nhận cho từng lối tắt đã chọn. | ![My Theme - chi tiết bộ biểu tượng](images/FIG-061.png) |
| 3 | Nhấn nút thêm của hộp thoại hệ thống. | 4 | Lối tắt được cập nhật theo luồng UC-008; từng lối tắt thành công đổi Applied và cập nhật thời điểm áp dụng riêng. | (cùng màn hình trên) |

Quay về: bước 20 của luồng chính

**Áp dụng lại một lối tắt**

Rẽ từ: luồng chính – bước 15

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Apply của dòng lối tắt. | 2 | Hiển thị hộp thoại xác nhận lối tắt của hệ thống. | ![My Theme - chi tiết bộ biểu tượng](images/FIG-061.png) |
| 3 | Nhấn nút thêm của hộp thoại hệ thống. | 4 | Dòng lối tắt đổi Applied, các lối tắt khác của bộ giữ nguyên. | (cùng màn hình trên) |

Quay về: bước 20 của luồng chính

**Biến thể Tiện ích**

Rẽ từ: luồng chính – bước 15

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Vuốt chọn kích thước, nhấn Add Widget. | 2 | Hiển thị hộp thoại thêm tiện ích của hệ thống. | ![My Theme - chi tiết tiện ích](images/FIG-060.png) |
| 3 | — | 4 | Thêm tiện ích theo luồng UC-009 sau khi người dùng xác nhận. | — |

Quay về: bước 20 của luồng chính

**Mở lại thiết kế tự tạo**

Rẽ từ: luồng chính – bước 11

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn thẻ mục tự thiết kế. | 2 | Mở trình chỉnh sửa Tự thiết kế. | ![My Theme - tab Themes có nội dung](images/FIG-063.png) |
| 3 | — | 4 | Mở thiết kế gốc trong trình chỉnh sửa theo UC-014. | — |

**Tab nhóm chưa có mục**

Rẽ từ: luồng chính – bước 9

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn tab Themes, Icons hoặc Widget. | 2 | Hiển thị trạng thái rỗng kèm nút Add new. | ![My Theme - tab Themes rỗng](images/FIG-062.png) |
| 3 | Nhấn Add new. | 4 | Chuyển tới thư viện của nhóm đang chọn. | (cùng màn hình trên) |
| 5 | — | 6 | Mở thư viện tương ứng: Themes mở danh sách Chủ đề, Icons mở Icons Set, Widget mở thư viện Tiện ích. | — |

**Back tại màn chi tiết**

Rẽ từ: luồng chính – bước 14

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Back. | 2 | Quay về My Theme, giữ tab và vị trí cuộn. | ![My Theme - chi tiết hình nền](images/FIG-059.png) |

Quay về: bước 8 của luồng chính

**Back tại màn My Theme**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Back. | 2 | Quay về màn Mine, không hiển thị popup. | ![My Theme - tab Themes có nội dung](images/FIG-063.png) |

Quay về: bước 4 của luồng chính

**Back tại màn Mine**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Back. | 2 | Quay về màn Home. | ![Mine](images/FIG-071.png) |

Quay về: bước 1 của luồng chính

**Nhấn áp dụng liên tiếp**

Rẽ từ: luồng chính – bước 15

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Apply nhiều lần. | 2 | Chỉ lần nhấn đầu được xử lý, nút bị khóa. | ![My Theme - chi tiết hình nền](images/FIG-059.png) |

Quay về: bước 18 của luồng chính

**App vào nền rồi mở lại**

Rẽ từ: luồng chính – bước 18

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhận cuộc gọi đến khi đang áp dụng lại. | 2 | Khi mở lại, giữ màn chi tiết và chỉ ghi nhận thành công nếu hệ thống đã xác nhận. | — |

Quay về: bước 14 của luồng chính

**Luồng ngoại lệ**

**Mất kết nối khi áp dụng lại**

Rẽ từ: luồng chính – bước 18

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Mất kết nối khi lấy tài nguyên chưa có trên máy. | — |
| 3 | — | 4 | Hiển thị Whoops! và nút Go setting. | ![no internet](images/FIG-070.png) |
| 5 | Nhấn Go setting. | 6 | Quay lại màn chi tiết mục, giữ lựa chọn. | (cùng màn hình trên) |

Quay về: bước 14 của luồng chính

**Lỗi khi lấy tài nguyên**

Rẽ từ: luồng chính – bước 18

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | API trả lỗi khi lấy tài nguyên của mục. | — |
| 3 | — | 4 | Thông báo lỗi kèm Retry, màn hình chính không đổi. | ![My Theme - chi tiết hình nền](images/FIG-059.png) |
| 5 | Nhấn Retry. | 6 | Gọi lại yêu cầu lấy tài nguyên. | (cùng màn hình trên) |

Quay về: bước 18 của luồng chính

**Loading quá lâu**

Rẽ từ: luồng chính – bước 18

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Yêu cầu lấy tài nguyên quá 15 giây chưa phản hồi. | — |
| 3 | — | 4 | Thông báo lỗi kèm Retry, nút Apply mở khóa. | ![My Theme - chi tiết hình nền](images/FIG-059.png) |

Quay về: bước 15 của luồng chính

**Hủy xác nhận của hệ thống**

Rẽ từ: Biến thể Biểu tượng – bước 3

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn hủy. | 2 | Lối tắt đó tính là chưa hoàn tất, thời điểm áp dụng của lối tắt giữ nguyên; các lối tắt đã xác nhận trước vẫn được ghi nhận. | ![My Theme - chi tiết bộ biểu tượng](images/FIG-061.png) |

Quay về: bước 14 của luồng chính

**Ứng dụng đích đã bị gỡ**

Rẽ từ: Biến thể Biểu tượng – bước 1

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Phát hiện ứng dụng đích của lối tắt đã bị gỡ. | — |
| 3 | — | 4 | Thông báo không tìm thấy ứng dụng đích tại dòng lối tắt. | ![My Theme - chi tiết bộ biểu tượng](images/FIG-061.png) |

**Thiết bị không hỗ trợ thao tác**

Rẽ từ: luồng chính – bước 18

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Thiết bị chặn đặt hình nền hoặc trình khởi chạy không hỗ trợ ghim. | — |
| 3 | — | 4 | Nút Apply bị làm mờ kèm lý do. | ![My Theme - chi tiết hình nền](images/FIG-059.png) |

**Không đủ bộ nhớ**

Rẽ từ: luồng chính – bước 18

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Bộ nhớ thiết bị không đủ cho tài nguyên của mục. | — |
| 3 | — | 4 | Thông báo lỗi không đủ dung lượng. | ![My Theme - chi tiết hình nền](images/FIG-059.png) |

**Đóng ứng dụng khi áp dụng**

Rẽ từ: luồng chính – bước 18

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Vuốt đóng ứng dụng khi đang áp dụng lại. | 2 | Xóa tài nguyên tải dở, chỉ cập nhật mục nếu hệ thống đã xác nhận thành công. | — |

**Lỗi đọc dữ liệu Của tôi**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Đọc dữ liệu Của tôi trên máy thất bại. | — |
| 3 | — | 4 | Thông báo lỗi kèm Retry thay cho danh sách. | ![My Theme - tab Themes có nội dung](images/FIG-063.png) |
| 5 | Nhấn Retry. | 6 | Đọc lại dữ liệu Của tôi. | (cùng màn hình trên) |

Quay về: bước 8 của luồng chính

**Quy tắc nghiệp vụ**

- Khi mở My Theme thì tab Themes mặc định ở trạng thái được chọn.
- Của tôi chỉ chứa thành phần đã áp dụng thành công; không chứa nội dung mới xem trước, tài nguyên bộ nhớ đệm hay thiết kế chưa áp dụng.
- Trong nhóm Biểu tượng, mỗi lối tắt áp dụng thành công là một mục riêng có thời điểm áp dụng riêng [⚠ Vấn đề #34](#issue-iss-034).
- Tab Icons gom các lối tắt có cùng bộ biểu tượng nguồn thành một thẻ bộ mang tên bộ; lối tắt từ Tự thiết kế gom theo thiết kế gốc.
- Khi áp dụng lại một mục từ Của tôi thì chỉ áp dụng riêng mục đó, không chạy lại toàn bộ Chủ đề; Apply all trên màn Selected Icons chỉ áp dụng lại các lối tắt đang được chọn của bộ.
- Nếu áp dụng lại thành công thì cập nhật thời điểm áp dụng gần nhất của mục, không tạo mục trùng lặp.
- Nếu áp dụng lại thất bại hoặc chưa hoàn tất thì giữ nguyên thời điểm áp dụng cũ và trạng thái màn hình chính trước đó.
- Khi áp dụng lại hình nền thì đích đã lưu của mục là đích chọn sẵn.
- Nếu tài nguyên của mục còn trên thiết bị thì áp dụng lại được khi ngoại tuyến; nếu thiếu thì yêu cầu kết nối mạng.
- Khi mục có nguồn Tự thiết kế thì mở lại vào trình chỉnh sửa Tự thiết kế.
- Nhãn Used gắn cho mục áp dụng thành công gần nhất trong mỗi nhóm; ở tab Icons nhãn Used gắn trên thẻ bộ chứa lối tắt áp dụng gần nhất.
- Danh sách mỗi nhóm sắp xếp theo thời điểm áp dụng gần nhất, mục mới nhất ở đầu; thẻ bộ ở tab Icons sắp theo thời điểm áp dụng mới nhất của lối tắt trong bộ.
- Số trên thẻ My Theme ở màn Mine bằng tổng số mục của ba nhóm, trong đó mỗi lối tắt tính là một mục.

**Yêu cầu phi chức năng**

- Danh sách My Theme hiển thị trong 1 giây vì đọc dữ liệu trên máy, có khung chờ khi đang đọc.
- Áp dụng lại có Loading và khóa nút; quá 15 giây chưa phản hồi thì hiển thị lỗi hết thời gian chờ kèm Retry.
- Danh sách dùng ảnh thu nhỏ; chỉ lấy ảnh đầy đủ và tài nguyên khi người dùng áp dụng lại.
- Quay lại từ màn chi tiết giữ nguyên tab và vị trí cuộn.
- Xem danh sách Của tôi dùng được khi ngoại tuyến; nâng cấp ứng dụng không làm mất dữ liệu Của tôi.
- Tab, thẻ mục và nút có nhãn cho trình đọc màn hình, vùng chạm tối thiểu 48 x 48 dp.

**Kiểm tra dữ liệu (Validation)**

- Loại thành phần của mục phải là Hình nền, Biểu tượng hoặc Tiện ích.
- Hình nền: đích áp dụng phải thuộc các đích thiết bị hỗ trợ (Màn hình chính, Màn hình khóa, Cả hai).
- Biểu tượng: ứng dụng đích phải còn cài và mở được từ trình khởi chạy; tên hiển thị không rỗng sau khi bỏ khoảng trắng hai đầu.
- Biểu tượng: mỗi lối tắt phải có mã bộ nguồn để gom vào đúng thẻ bộ trên tab Icons.
- Tiện ích: kích thước phải thuộc danh sách kích thước mẫu hỗ trợ; tiện ích thời tiết phải có vị trí hoặc thành phố.
- Mục phải có mã mục duy nhất để cập nhật, không tạo bản ghi trùng.

**API/Dữ liệu**

| Tên | Đầu vào | Đầu ra | Tích hợp |
|---|---|---|---|
| Đọc danh sách Của tôi | Nhóm đang chọn (Hình nền, Biểu tượng, Tiện ích). | Danh sách mục: ảnh xem trước, nguồn, cách áp dụng, thời điểm áp dụng, đích hình nền, nhãn Used; riêng lối tắt có thêm mã bộ nguồn và tên bộ để gom thẻ. | Lưu trên máy |
| Lấy tài nguyên để áp dụng lại | Mã nội dung của mục, loại thành phần. | Ảnh đầy đủ hình nền, ảnh biểu tượng hoặc tài nguyên mẫu tiện ích. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Áp dụng lên màn hình chính | Tài nguyên, đích hình nền, ứng dụng đích và tên lối tắt, kích thước tiện ích. | Xác nhận thành công hoặc thất bại của hệ thống. | API hệ thống Android (hình nền, lối tắt, tiện ích) |
| Cập nhật mục Của tôi | Mã mục, thời điểm áp dụng mới. | Mục được cập nhật, nhãn Used chuyển sang mục này. | Lưu trên máy |

**Sơ đồ luồng người dùng**

FIG-009 — Luồng Của tôi: xem, áp dụng lại và xóa mục đã áp dụng

![Luồng Của tôi: xem, áp dụng lại và xóa mục đã áp dụng](images/FIG-009.png)

```mermaid
flowchart TD
  N_START(("Bắt đầu"))
  S1(["Mở màn Mine"])
  S2["Hiển thị màn Mine"]
  S3(["Mở My Theme"])
  S4["Hiển thị tab Themes"]
  S5(["Chọn tab nhóm"])
  S6(["Chọn một thẻ"])
  S7["Hiển thị chi tiết mục"]
  S8(["Nhấn áp dụng lại"])
  S9["Áp dụng lại mục"]
  S10["Cập nhật mục, báo thành công"]
  N_END(("Kết thúc"))
  F1S1(["Nhấn Apply hình nền"])
  F1S2["Đặt hình nền theo đích"]
  F2S1(["Nhấn Apply all"])
  F2S2(["Xác nhận lối tắt"])
  F3S1(["Nhấn Apply một lối tắt"])
  F3S2(["Xác nhận lối tắt"])
  F4S1(["Nhấn Add Widget"])
  F4S2["Thêm tiện ích"]
  F5S1(["Chọn mục tự thiết kế"])
  F5S2["Mở trình chỉnh sửa"]
  F6S1(["Chọn tab rỗng"])
  F6S2(["Nhấn Add new"])
  F6S3["Mở thư viện của nhóm"]
  F7S1(["Nhấn Back"])
  F8S1(["Nhấn Back"])
  F9S1(["Nhấn Back"])
  F10S1(["Nhấn Apply liên tiếp"])
  F11S1(["App vào nền"])
  F11S2["Khôi phục màn chi tiết"]
  F12S1["Mất kết nối"]
  F12S2["Hiển thị màn no internet"]
  F12S3(["Mở cài đặt mạng"])
  F13S1["API trả lỗi"]
  F13S2["Hiển thị lỗi kèm Retry"]
  F13S3(["Nhấn Retry"])
  F14S1["Hết thời gian chờ"]
  F14S2["Hiển thị lỗi hết thời gian"]
  F15S1(["Hủy hộp thoại hệ thống"])
  F16S1["Ứng dụng đích không còn"]
  F16S2["Báo không tìm thấy ứng dụng"]
  F17S1["Thiết bị không hỗ trợ"]
  F17S2["Báo không hỗ trợ"]
  F18S1["Không đủ bộ nhớ"]
  F18S2["Báo không đủ dung lượng"]
  F19S1(["Đóng ứng dụng"])
  F19S2["Xóa tài nguyên tải dở"]
  F20S1["Đọc dữ liệu thất bại"]
  F20S2["Hiển thị lỗi kèm Retry"]
  F20S3(["Nhấn Retry"])
  N_START --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> S6
  S6 --> S7
  S7 --> S8
  S8 --> S9
  S9 --> S10
  S10 --> N_END
  S8 -->|"Thay thế: Biến thể Hình nền"| F1S1
  F1S1 --> F1S2
  F1S2 -.->|"Quay lại"| S10
  S8 -->|"Thay thế: Biến thể Biểu tượng"| F2S1
  F2S1 --> F2S2
  F2S2 -.->|"Quay lại"| S10
  S8 -->|"Thay thế: Áp dụng lại một lối tắt"| F3S1
  F3S1 --> F3S2
  F3S2 -.->|"Quay lại"| S10
  S8 -->|"Thay thế: Biến thể Tiện ích"| F4S1
  F4S1 --> F4S2
  F4S2 -.->|"Quay lại"| S10
  S6 -->|"Thay thế: Mở lại thiết kế tự tạo"| F5S1
  F5S1 --> F5S2
  F5S2 --> N_END
  S5 -->|"Thay thế: Tab nhóm chưa có mục"| F6S1
  F6S1 --> F6S2
  F6S2 --> F6S3
  F6S3 --> N_END
  S7 -->|"Thay thế: Back tại màn chi tiết"| F7S1
  F7S1 -.->|"Quay lại"| S4
  S4 -->|"Thay thế: Back tại màn My Theme"| F8S1
  F8S1 -.->|"Quay lại"| S2
  S2 -->|"Thay thế: Back tại màn Mine"| F9S1
  F9S1 -.->|"Quay lại"| S1
  S8 -->|"Thay thế: Nhấn áp dụng liên tiếp"| F10S1
  F10S1 -.->|"Quay lại"| S9
  S9 -->|"Thay thế: App vào nền rồi mở lại"| F11S1
  F11S1 --> F11S2
  F11S2 -.->|"Quay lại"| S7
  S9 -->|"Ngoại lệ: Mất kết nối khi áp dụng lại"| F12S1
  F12S1 --> F12S2
  F12S2 --> F12S3
  F12S3 -.->|"Quay lại"| S7
  S9 -->|"Ngoại lệ: Lỗi khi lấy tài nguyên"| F13S1
  F13S1 --> F13S2
  F13S2 --> F13S3
  F13S3 -.->|"Quay lại"| S9
  S9 -->|"Ngoại lệ: Loading quá lâu"| F14S1
  F14S1 --> F14S2
  F14S2 -.->|"Quay lại"| S8
  F2S2 -->|"Ngoại lệ: Hủy xác nhận của hệ thống"| F15S1
  F15S1 -.->|"Quay lại"| S7
  F2S1 -->|"Ngoại lệ: Ứng dụng đích đã bị gỡ"| F16S1
  F16S1 --> F16S2
  F16S2 --> N_END
  S9 -->|"Ngoại lệ: Thiết bị không hỗ trợ thao tác"| F17S1
  F17S1 --> F17S2
  F17S2 --> N_END
  S9 -->|"Ngoại lệ: Không đủ bộ nhớ"| F18S1
  F18S1 --> F18S2
  F18S2 --> N_END
  S9 -->|"Ngoại lệ: Đóng ứng dụng khi áp dụng"| F19S1
  F19S1 --> F19S2
  F19S2 --> N_END
  S4 -->|"Ngoại lệ: Lỗi đọc dữ liệu Của tôi"| F20S1
  F20S1 --> F20S2
  F20S2 --> F20S3
  F20S3 -.->|"Quay lại"| S4
```

**Screen Description**

| Màn | Mô tả màn hình | Giao diện |
|---|---|---|
| Home | - Màn Home là điểm vào các nhóm tính năng của ứng dụng.<br>- Nội dung chính: Get Theme, Icons Set, DIY Icons, Widgets, Wallpaper, các tab Category.<br><br>Mine:<br>- User nhấn biểu tượng Mine → hệ thống mở màn Mine.<br><br>Back:<br>- User nhấn Back → hiển thị hộp thoại Quit App. | ![Home - màn hình chính với Get Theme, Icons Set, DIY Icons, Widgets, Wallpaper](images/FIG-044.png) |
| Mine | - Màn Mine tập hợp lối vào Của tôi và các mục cài đặt.<br>- Nội dung chính:<br>+ Thẻ My Theme: tổng số mục, Button mũi tên.<br>+ List: Language (ngôn ngữ hiện tại), Rate app, Privacy Plolicy, App version.<br><br>My Theme:<br>- User nhấn thẻ My Theme → hệ thống mở màn My Theme ở tab Themes.<br><br>Back:<br>- User nhấn Back → quay về màn Home. | ![Mine - My Theme, Language, Rate app, Privacy Plolicy, App version](images/FIG-071.png) |
| My Theme - tab Themes có nội dung | - Màn My Theme hiển thị các mục đã áp dụng thành công của nhóm Hình nền.<br>- Nội dung chính:<br>+ Tab: Themes, Icons, Widget.<br>+ Your Content: List thẻ xem trước, biểu tượng xóa, nhãn Used trên mục áp dụng gần nhất.<br><br>Chọn mục:<br>- User nhấn một thẻ → hệ thống mở màn chi tiết mục kèm nguồn và thời điểm áp dụng.<br><br>Loading:<br>- Trong thời gian đọc dữ liệu → hiển thị khung chờ.<br><br>Error:<br>- Đọc dữ liệu thất bại → hiển thị thông báo lỗi kèm Retry; Retry → đọc lại.<br><br>Back:<br>- User nhấn Back → quay về màn Mine. | ![My Theme - tab Themes có nội dung (Your Content, Used)](images/FIG-063.png) |
| My Theme - tab Icons có nội dung | - Tab Icons hiển thị các lối tắt biểu tượng đã áp dụng thành công, gom theo bộ biểu tượng nguồn [⚠ Vấn đề #34](#issue-iss-034).<br>- Nội dung chính: Your Content dạng lưới, mỗi thẻ là một bộ gồm ảnh biểu tượng đại diện, Name of set, số lối tắt đã áp dụng của bộ, biểu tượng xóa, dấu chọn trên thẻ bộ chứa lối tắt Used.<br><br>Chọn bộ:<br>- User nhấn một thẻ bộ → hệ thống mở màn Selected Icons liệt kê từng lối tắt của bộ trong Của tôi.<br><br>Back:<br>- User nhấn Back → quay về màn Mine. | ![My Theme - tab Icons có nội dung (Your Content)](images/FIG-066.png) |
| My Theme - tab Widget có nội dung | - Tab Widget hiển thị các tiện ích đã thêm thành công.<br>- Nội dung chính: Your Content dạng lưới, mỗi thẻ là ảnh xem trước tiện ích theo kích thước.<br><br>Chọn mục:<br>- User nhấn một thẻ → hệ thống mở màn Choose Size Widget của mục.<br><br>Back:<br>- User nhấn Back → quay về màn Mine. | ![My Theme - tab Widget có nội dung (Your Content)](images/FIG-069.png) |
| My Theme - tab Themes rỗng | - Trạng thái rỗng của tab Themes khi chưa có hình nền nào được áp dụng.<br>- Nội dung chính: hình minh họa, No Themes Yet, Create your own theme to personalize your screen.<br><br>Add new:<br>- User nhấn Add new → hệ thống mở danh sách Chủ đề.<br><br>Back:<br>- User nhấn Back → quay về màn Mine. | ![My Theme - tab Themes rỗng (No Themes Yet)](images/FIG-062.png) |
| My Theme - tab Icons rỗng | - Trạng thái rỗng của tab Icons.<br>- Nội dung chính: hình minh họa, No Icons Yet., Customize your app icons with your favorite style.<br><br>Add new:<br>- User nhấn Add new → hệ thống mở thư viện Icons Set.<br><br>Back:<br>- User nhấn Back → quay về màn Mine. | ![My Theme - tab Icons rỗng (No Icons Yet.)](images/FIG-065.png) |
| My Theme - tab Widget rỗng | - Trạng thái rỗng của tab Widget.<br>- Nội dung chính: hình minh họa, No Widgets Yet, Add widgets to make your home screen unique.<br><br>Add new:<br>- User nhấn Add new → hệ thống mở thư viện Tiện ích.<br><br>Back:<br>- User nhấn Back → quay về màn Mine. | ![My Theme - tab Widget rỗng (No Widgets Yet)](images/FIG-068.png) |
| My Theme - chi tiết hình nền | - Màn chi tiết mục Hình nền để xem lại và áp dụng lại.<br>- Nội dung chính:<br>+ Tab: Wallpapers, Icons, Widget.<br>+ Ảnh xem trước hình nền, nguồn, thời điểm áp dụng, đích đã đặt.<br><br>Apply:<br>- User nhấn Apply → hệ thống hiển thị bảng chọn đích, đích đã lưu được chọn sẵn, rồi đặt hình nền.<br>- Thiết bị chặn đặt hình nền → Apply bị làm mờ kèm lý do.<br><br>Loading:<br>- Trong thời gian xử lý → hiển thị Loading, khóa nút Apply.<br>- Thành công → toast thành công, cập nhật thời điểm áp dụng.<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm Retry; Retry → gọi lại.<br><br>Back:<br>- User nhấn Back → quay về My Theme, giữ tab đang chọn. | ![My Theme - mở lại Chủ đề đã dùng](images/FIG-059.png) |
| My Theme - chi tiết bộ biểu tượng | - Màn Selected Icons của một thẻ bộ để áp dụng lại các lối tắt của bộ; mỗi dòng là một mục lối tắt trong Của tôi [⚠ Vấn đề #34](#issue-iss-034).<br>- Nội dung chính: tên bộ, Select All, List lối tắt (ô chọn, biểu tượng mới → biểu tượng gốc, thời điểm áp dụng, Button Apply từng dòng).<br><br>Apply từng dòng:<br>- User nhấn Apply ở một dòng → hệ thống áp dụng lại riêng lối tắt đó, hộp thoại hệ thống xác nhận lối tắt.<br><br>Apply all:<br>- User nhấn Apply all → hệ thống áp dụng lại các lối tắt đang được chọn, hộp thoại hệ thống xác nhận từng lối tắt.<br>- Chưa chọn lối tắt nào → Apply all bị tắt.<br><br>Loading:<br>- Trong thời gian xử lý → hiển thị Loading, khóa nút.<br>- Thành công → dòng lối tắt đổi Applied, cập nhật thời điểm áp dụng của lối tắt đó, toast Shortcut added on home screen.<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm Retry; Retry → gọi lại.<br><br>Back:<br>- User nhấn Back → quay về My Theme. | ![My Theme - mở lại bộ biểu tượng (Selected Icons)](images/FIG-061.png) |
| My Theme - chi tiết tiện ích | - Màn Choose Size Widget của mục Tiện ích để thêm lại tiện ích.<br>- Nội dung chính: Carousel xem trước theo kích thước (Small 2x2, Medium 4x2, Large 4x4), chỉ báo trang.<br><br>Add Widget:<br>- User nhấn Add Widget → hệ thống mở hộp thoại thêm tiện ích của hệ thống.<br><br>Loading:<br>- Trong thời gian xử lý → hiển thị Loading, khóa Add Widget.<br>- Thành công → cập nhật thời điểm áp dụng.<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm Retry; Retry → gọi lại.<br><br>Back:<br>- User nhấn Back → quay về My Theme. | ![My Theme - mở lại tiện ích với Choose Size Widget](images/FIG-060.png) |
| no internet | - Màn hiển thị khi cần lấy tài nguyên từ máy chủ mà thiết bị mất kết nối.<br>- Nội dung chính: hình minh họa, Whoops!, No internet connection was found. Check you connection of try again.<br><br>Go setting:<br>- User nhấn Go setting → hệ thống mở cài đặt mạng của thiết bị.<br>- Quay lại khi đã có mạng → hệ thống tải lại nội dung đang cần.<br><br>Back:<br>- User nhấn Back → quay về màn trước. | ![no internet - Whoops! không có kết nối mạng](images/FIG-070.png) |

### 4.16 UC-016 — Xóa mục trong Của tôi

**Mục tiêu**

Gỡ một mục khỏi Của tôi sau khi xác nhận, màn hình chính không thay đổi.

**Mô tả**

Cho phép người dùng dọn danh sách Của tôi bằng cách xóa từng mục đã áp dụng.
- Xóa thực hiện trên thẻ mục ở các tab Themes, Icons, Widget của màn My Theme [⚠ Vấn đề #6](#issue-iss-006).
- Mọi thao tác xóa đều qua hộp thoại xác nhận Delete với nội dung Are you sure you want to delete it? và hai nút Cancel, Delete.
- Xóa chỉ gỡ mục khỏi Của tôi: hình nền, lối tắt và tiện ích đang hiển thị trên màn hình chính giữ nguyên; tiện ích đang dùng giữ cấu hình và ảnh riêng.
- Xóa mục không ảnh hưởng mục khác và không xóa thiết kế gốc trong Tự thiết kế.

**Tác nhân**

- Người dùng
- Hệ thống

**Điều kiện kích hoạt**

Người dùng nhấn biểu tượng xóa trên một mục ở màn My Theme.

**Điều kiện trước**

- Của tôi có ít nhất một mục trong tab đang chọn.

**Điều kiện sau**

- Thành công: Mục bị gỡ khỏi Của tôi, số mục trên thẻ My Theme giảm tương ứng, màn hình chính không thay đổi.
- Thất bại: Mục vẫn còn trong Của tôi.

**Luồng chính**

FIG-098 — Minh hoạ luồng Xóa mục trong Của tôi

![Minh hoạ luồng Xóa mục trong Của tôi](images/FIG-098.png)

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn biểu tượng Mine. | 2 | Mở màn Mine. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Thẻ My Theme hiển thị tổng số mục. | ![Mine](images/FIG-071.png) |
| 5 | Nhấn nút mũi tên trên thẻ My Theme. | 6 | Chuyển sang màn My Theme. | (cùng màn hình trên) |
| 7 | — | 8 | Danh sách Your Content kèm biểu tượng xóa trên mỗi thẻ. | ![My Theme - tab Themes có nội dung](images/FIG-063.png) |
| 9 | Nhấn tab Icons hoặc tab Widget. | 10 | Your Content đổi theo nhóm. | ![My Theme - tab Icons có nội dung](images/FIG-066.png) |
| 11 | Nhấn biểu tượng thùng rác ở góc thẻ. | 12 | Hiển thị hộp thoại Delete. | ![My Theme - tab Themes có nội dung](images/FIG-063.png) |
| 13 | — | 14 | Hộp thoại Are you sure you want to delete it? trên nền mờ. | ![Hộp thoại xóa ở tab Themes](images/FIG-064.png) |
| 15 | Nhấn Delete. | 16 | Nút Delete bị khóa trong lúc xử lý. | (cùng màn hình trên) |
| 17 | — | 18 | Hộp thoại đóng, mục biến mất khỏi Your Content, toast xóa thành công. | ![My Theme - tab Themes có nội dung](images/FIG-063.png) |

**Luồng thay thế**

**Cancel ở hộp thoại**

Rẽ từ: luồng chính – bước 14

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Cancel. | 2 | Đóng hộp thoại, mục giữ nguyên. | ![Hộp thoại xóa ở tab Themes](images/FIG-064.png) |

Quay về: bước 8 của luồng chính

**Back khi hộp thoại mở**

Rẽ từ: luồng chính – bước 14

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Back. | 2 | Đóng hộp thoại như Cancel, mục giữ nguyên. | ![Hộp thoại xóa ở tab Themes](images/FIG-064.png) |

Quay về: bước 8 của luồng chính

**Xóa mục cuối của nhóm**

Rẽ từ: luồng chính – bước 18

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Xóa mục cuối cùng của tab đang chọn. | — |
| 3 | — | 4 | Tab hiển thị trạng thái rỗng kèm Add new. | ![My Theme - tab Themes có nội dung](images/FIG-063.png) |

**Xóa mục đang Used**

Rẽ từ: luồng chính – bước 15

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Delete. | 2 | Mục bị gỡ, nhãn Used chuyển sang mục áp dụng gần nhất còn lại. | ![Hộp thoại xóa ở tab Themes](images/FIG-064.png) |

Quay về: bước 8 của luồng chính

**Back tại màn My Theme**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Back. | 2 | Quay về màn Mine với số mục đã cập nhật. | ![My Theme - tab Themes có nội dung](images/FIG-063.png) |

Quay về: bước 4 của luồng chính

**Back tại màn Mine**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Back. | 2 | Quay về màn Home. | ![Mine](images/FIG-071.png) |

Quay về: bước 1 của luồng chính

**Xóa khi mất kết nối**

Rẽ từ: luồng chính – bước 15

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Delete. | 2 | Mục được xóa bình thường vì dữ liệu lưu trên máy. | ![Hộp thoại xóa ở tab Themes](images/FIG-064.png) |

Quay về: bước 18 của luồng chính

**Nhấn Delete liên tiếp**

Rẽ từ: luồng chính – bước 15

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Delete nhiều lần. | 2 | Chỉ một lần xóa được thực hiện. | ![Hộp thoại xóa ở tab Themes](images/FIG-064.png) |

Quay về: bước 18 của luồng chính

**App vào nền rồi mở lại**

Rẽ từ: luồng chính – bước 14

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhận cuộc gọi đến khi hộp thoại Delete đang mở. | 2 | Hộp thoại Delete vẫn hiển thị. | ![Hộp thoại xóa ở tab Themes](images/FIG-064.png) |

Quay về: bước 14 của luồng chính

**Luồng ngoại lệ**

**Lưu thay đổi thất bại**

Rẽ từ: luồng chính – bước 18

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ghi dữ liệu Của tôi trên máy thất bại khi xóa. | — |
| 3 | — | 4 | Thông báo lỗi kèm Retry, mục vẫn còn. | ![My Theme - tab Themes có nội dung](images/FIG-063.png) |
| 5 | Nhấn Retry. | 6 | Thực hiện lại thao tác xóa. | (cùng màn hình trên) |

Quay về: bước 14 của luồng chính

**Xóa xử lý quá lâu**

Rẽ từ: luồng chính – bước 18

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Thao tác xóa quá 15 giây chưa hoàn tất. | — |
| 3 | — | 4 | Thông báo lỗi kèm Retry. | ![My Theme - tab Themes có nội dung](images/FIG-063.png) |

Quay về: bước 8 của luồng chính

**Đóng ứng dụng khi đang xóa**

Rẽ từ: luồng chính – bước 18

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Vuốt đóng ứng dụng khi đang xóa. | 2 | Giữ mục nếu thao tác xóa chưa ghi xong, lần mở sau hiển thị đúng dữ liệu đã lưu. | — |

**Quy tắc nghiệp vụ**

- Khi người dùng nhấn biểu tượng xóa thì luôn hiển thị hộp thoại xác nhận trước khi xóa.
- Nếu người dùng nhấn Delete thì chỉ gỡ mục đó khỏi Của tôi; hình nền, lối tắt và tiện ích trên màn hình chính không thay đổi.
- Nếu người dùng nhấn Cancel hoặc Back ở hộp thoại thì mục giữ nguyên.
- Khi xóa một mục thì các mục khác không bị ảnh hưởng.
- Nếu xóa mục tiện ích thì cấu hình và ảnh riêng của tiện ích đang hiển thị vẫn được giữ.
- Nếu xóa mục có nguồn Tự thiết kế thì thiết kế gốc trong danh sách thiết kế không bị xóa.
- Nếu xóa mục đang mang nhãn Used thì nhãn Used chuyển sang mục áp dụng gần nhất còn lại của nhóm.
- Khi xóa mục cuối của nhóm thì tab hiển thị trạng thái rỗng kèm Add new.
- Khi xóa thành công thì số mục trên thẻ My Theme giảm tương ứng.
- Xóa mục dùng được khi ngoại tuyến.

**Yêu cầu phi chức năng**

- Xóa hoàn tất trong 1 giây; quá 15 giây thì hủy thao tác và hiển thị lỗi kèm Retry.
- Khóa nút Delete trong lúc xử lý để chặn xóa trùng.
- Sau khi xóa giữ nguyên tab đang chọn và vị trí cuộn.
- Hộp thoại Delete giữ nguyên khi app vào nền rồi mở lại hoặc khi xoay màn hình.
- Nút xóa có nhãn cho trình đọc màn hình, vùng chạm tối thiểu 48 x 48 dp.

**Kiểm tra dữ liệu (Validation)**

- Mục cần xóa phải tồn tại trong Của tôi tại thời điểm nhấn Delete.
- Thao tác xóa chỉ áp dụng cho đúng một mã mục đã chọn.

**API/Dữ liệu**

| Tên | Đầu vào | Đầu ra | Tích hợp |
|---|---|---|---|
| Xóa mục Của tôi | Mã mục cần xóa. | Danh sách mục sau khi xóa, tổng số mục, mục mang nhãn Used. | Lưu trên máy |

**Sơ đồ luồng người dùng**

FIG-082 — Sơ đồ luồng người dùng (hệ thống tự vẽ từ use case)

![Sơ đồ luồng người dùng (hệ thống tự vẽ từ use case)](images/FIG-082.png)

```mermaid
flowchart TD
  N_START(("Bắt đầu"))
  S1(["Mở màn Mine"])
  S2["Hiển thị màn Mine"]
  S3(["Mở My Theme"])
  S4["Hiển thị tab Themes"]
  S5(["Chọn tab nhóm"])
  S6(["Nhấn biểu tượng xóa"])
  S7["Hiển thị hộp thoại Delete"]
  S8(["Nhấn Delete"])
  S9["Gỡ mục khỏi Của tôi"]
  N_END(("Kết thúc"))
  F1S1(["Nhấn Cancel"])
  F2S1(["Nhấn Back"])
  F3S1["Xóa mục cuối"]
  F3S2["Hiển thị trạng thái rỗng"]
  F4S1(["Xóa mục Used"])
  F5S1(["Nhấn Back"])
  F6S1(["Nhấn Back"])
  F7S1(["Nhấn Delete khi ngoại tuyến"])
  F8S1(["Nhấn Delete liên tiếp"])
  F9S1(["App vào nền"])
  F9S2["Giữ hộp thoại Delete"]
  F10S1["Ghi dữ liệu thất bại"]
  F10S2["Hiển thị lỗi kèm Retry"]
  F10S3(["Nhấn Retry"])
  F11S1["Hết thời gian chờ"]
  F11S2["Hiển thị lỗi hết thời gian"]
  F12S1(["Đóng ứng dụng"])
  F12S2["Giữ dữ liệu đã lưu"]
  N_START --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> S6
  S6 --> S7
  S7 --> S8
  S8 --> S9
  S9 --> N_END
  S7 -->|"Thay thế: Cancel ở hộp thoại"| F1S1
  F1S1 -.->|"Quay lại"| S4
  S7 -->|"Thay thế: Back khi hộp thoại mở"| F2S1
  F2S1 -.->|"Quay lại"| S4
  S9 -->|"Thay thế: Xóa mục cuối của nhóm"| F3S1
  F3S1 --> F3S2
  F3S2 --> N_END
  S8 -->|"Thay thế: Xóa mục đang Used"| F4S1
  F4S1 -.->|"Quay lại"| S4
  S4 -->|"Thay thế: Back tại màn My Theme"| F5S1
  F5S1 -.->|"Quay lại"| S2
  S2 -->|"Thay thế: Back tại màn Mine"| F6S1
  F6S1 -.->|"Quay lại"| S1
  S8 -->|"Thay thế: Xóa khi mất kết nối"| F7S1
  F7S1 -.->|"Quay lại"| S9
  S8 -->|"Thay thế: Nhấn Delete liên tiếp"| F8S1
  F8S1 -.->|"Quay lại"| S9
  S7 -->|"Thay thế: App vào nền rồi mở lại"| F9S1
  F9S1 --> F9S2
  F9S2 -.->|"Quay lại"| S7
  S9 -->|"Ngoại lệ: Lưu thay đổi thất bại"| F10S1
  F10S1 --> F10S2
  F10S2 --> F10S3
  F10S3 -.->|"Quay lại"| S7
  S9 -->|"Ngoại lệ: Xóa xử lý quá lâu"| F11S1
  F11S1 --> F11S2
  F11S2 -.->|"Quay lại"| S4
  S9 -->|"Ngoại lệ: Đóng ứng dụng khi đang xóa"| F12S1
  F12S1 --> F12S2
  F12S2 --> N_END
```

**Screen Description**

| Màn | Mô tả màn hình | Giao diện |
|---|---|---|
| Home | - Màn Home là điểm vào các nhóm tính năng.<br>- Nội dung chính: Get Theme, Icons Set, DIY Icons, Widgets, Wallpaper, các tab Category.<br><br>Mine:<br>- User nhấn biểu tượng Mine → hệ thống mở màn Mine.<br><br>Back:<br>- User nhấn Back → hiển thị hộp thoại Quit App. | ![Home - màn hình chính với Get Theme, Icons Set, DIY Icons, Widgets, Wallpaper](images/FIG-044.png) |
| Mine | - Màn Mine chứa lối vào Của tôi.<br>- Nội dung chính: thẻ My Theme kèm tổng số mục và Button mũi tên.<br><br>My Theme:<br>- User nhấn thẻ My Theme → hệ thống mở màn My Theme.<br><br>Back:<br>- User nhấn Back → quay về màn Home. | ![Mine - My Theme, Language, Rate app, Privacy Plolicy, App version](images/FIG-071.png) |
| My Theme - tab Themes có nội dung | - Tab Themes hiển thị các mục Hình nền đã áp dụng [⚠ Vấn đề #6](#issue-iss-006).<br>- Nội dung chính: Your Content, mỗi thẻ có ảnh xem trước, biểu tượng xóa, nhãn Used.<br><br>Xóa:<br>- User nhấn biểu tượng xóa → hệ thống hiển thị hộp thoại Delete.<br>- Xóa thành công → mục biến mất, toast xóa thành công.<br><br>Error:<br>- Xóa thất bại → hiển thị thông báo lỗi kèm Retry; Retry → xóa lại.<br><br>Back:<br>- User nhấn Back → quay về màn Mine. | ![My Theme - tab Themes có nội dung (Your Content, Used)](images/FIG-063.png) |
| My Theme - tab Icons có nội dung | - Tab Icons hiển thị các mục Biểu tượng đã áp dụng.<br>- Nội dung chính: lưới thẻ Name of set, biểu tượng xóa, dấu chọn trên mục Used.<br><br>Xóa:<br>- User nhấn biểu tượng xóa → hệ thống hiển thị hộp thoại Delete.<br><br>Back:<br>- User nhấn Back → quay về màn Mine. | ![My Theme - tab Icons có nội dung (Your Content)](images/FIG-066.png) |
| My Theme - tab Widget có nội dung | - Tab Widget hiển thị các tiện ích đã thêm.<br>- Nội dung chính: lưới ảnh xem trước tiện ích theo kích thước.<br><br>Xóa:<br>- User nhấn biểu tượng xóa trên thẻ → hệ thống hiển thị hộp thoại Delete.<br><br>Back:<br>- User nhấn Back → quay về màn Mine. | ![My Theme - tab Widget có nội dung (Your Content)](images/FIG-069.png) |
| Hộp thoại xóa ở tab Themes | - Hộp thoại xác nhận xóa mục, phủ nền mờ lên My Theme.<br>- Nội dung chính: hình minh họa thùng rác, Delete, Are you sure you want to delete it?<br><br>Delete:<br>- User nhấn Delete → hệ thống gỡ mục khỏi Của tôi, đóng hộp thoại.<br>- Trong thời gian xử lý → khóa nút Delete.<br><br>Cancel:<br>- User nhấn Cancel → đóng hộp thoại, mục giữ nguyên.<br><br>Back:<br>- User nhấn Back → xử lý như Cancel. | ![My Theme - hộp thoại xác nhận xóa ở tab Themes](images/FIG-064.png) |
| Hộp thoại xóa ở tab Icons | - Hộp thoại xác nhận xóa mục Biểu tượng.<br>- Nội dung chính: Delete, Are you sure you want to delete it?<br><br>Delete:<br>- User nhấn Delete → hệ thống gỡ mục, lối tắt trên màn hình chính giữ nguyên.<br><br>Cancel:<br>- User nhấn Cancel → đóng hộp thoại, mục giữ nguyên.<br><br>Back:<br>- User nhấn Back → xử lý như Cancel. | ![My Theme - hộp thoại xác nhận xóa ở tab Icons](images/FIG-067.png) |

### 4.17 UC-017 — Đổi ngôn ngữ trong Cài đặt

**Mục tiêu**

Đổi ngôn ngữ giao diện ứng dụng, áp dụng ngay không cần khởi động lại.

**Mô tả**

Cho phép người dùng đổi ngôn ngữ giao diện từ màn Mine.
- Màn Languages liệt kê: Language System (theo ngôn ngữ thiết bị) và danh sách 11 ngôn ngữ hỗ trợ [⚠ Vấn đề #2](#issue-iss-002).
- Mỗi dòng gồm cờ, tên ngôn ngữ và nút chọn; ngôn ngữ đang dùng được chọn sẵn.
- Nhấn Save thì giao diện đổi ngay, không cần khởi động lại; ngôn ngữ chọn ở đây thay thế ngôn ngữ chọn lần đầu ở UC-001.
- Mục Language trên màn Mine hiển thị tên ngôn ngữ đang dùng.

**Tác nhân**

- Người dùng
- Hệ thống

**Điều kiện kích hoạt**

Người dùng nhấn Language ở màn Mine.

**Điều kiện trước**

- Ứng dụng đã hoàn tất bước khởi đầu và đang ở màn Home.

**Điều kiện sau**

- Thành công: Giao diện hiển thị theo ngôn ngữ mới, ngôn ngữ được lưu cho các lần mở sau.
- Thất bại: Giao diện giữ ngôn ngữ cũ.

**Luồng chính**

FIG-099 — Minh hoạ luồng Đổi ngôn ngữ trong Cài đặt

![Minh hoạ luồng Đổi ngôn ngữ trong Cài đặt](images/FIG-099.png)

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn biểu tượng Mine. | 2 | Mở màn Mine. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Mục Language hiển thị English. | ![Mine](images/FIG-071.png) |
| 5 | Nhấn dòng Language. | 6 | Chuyển sang màn Languages. | (cùng màn hình trên) |
| 7 | — | 8 | Dòng ngôn ngữ đang dùng được tô viền hồng. | ![Languages](images/FIG-072.png) |
| 9 | Nhấn một dòng ngôn ngữ. | 10 | Dòng vừa chọn được tô viền hồng, dòng cũ bỏ chọn. | (cùng màn hình trên) |
| 11 | Nhấn Save. | 12 | Nút Save bị khóa trong lúc xử lý. | (cùng màn hình trên) |
| 13 | — | 14 | Lưu ngôn ngữ và đổi giao diện ngay, không khởi động lại. | — |
| 15 | — | 16 | Toàn bộ chuỗi hiển thị theo ngôn ngữ mới, mục Language cập nhật. | ![Mine](images/FIG-071.png) |

**Luồng thay thế**

**Chọn Language System**

Rẽ từ: luồng chính – bước 9

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Language System, nhấn Save. | 2 | Giao diện theo ngôn ngữ thiết bị. | ![Languages](images/FIG-072.png) |
| 3 | — | 4 | Dùng ngôn ngữ thiết bị; ngôn ngữ thiết bị không có trong danh sách thì dùng tiếng Anh. | — |

Quay về: bước 14 của luồng chính

**Lưu ngôn ngữ đang dùng**

Rẽ từ: luồng chính – bước 11

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Save. | 2 | Quay về Mine, ngôn ngữ không đổi. | ![Languages](images/FIG-072.png) |

Quay về: bước 4 của luồng chính

**Back khi chưa lưu**

Rẽ từ: luồng chính – bước 9

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Back. | 2 | Bỏ lựa chọn chưa lưu, quay về Mine, không hiển thị popup. | ![Languages](images/FIG-072.png) |

Quay về: bước 4 của luồng chính

**Back tại màn Mine**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Back. | 2 | Quay về màn Home. | ![Mine](images/FIG-071.png) |

Quay về: bước 1 của luồng chính

**Đổi ngôn ngữ khi ngoại tuyến**

Rẽ từ: luồng chính – bước 11

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Save. | 2 | Ngôn ngữ đổi bình thường vì không cần mạng. | ![Languages](images/FIG-072.png) |

Quay về: bước 14 của luồng chính

**Nhấn Save liên tiếp**

Rẽ từ: luồng chính – bước 11

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Save nhiều lần. | 2 | Chỉ lần nhấn đầu được xử lý. | ![Languages](images/FIG-072.png) |

Quay về: bước 14 của luồng chính

**App vào nền rồi mở lại**

Rẽ từ: luồng chính – bước 9

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhận cuộc gọi đến khi đang ở màn Languages. | 2 | Dòng đã chọn vẫn được tô viền. | ![Languages](images/FIG-072.png) |

Quay về: bước 8 của luồng chính

**Luồng ngoại lệ**

**Lưu ngôn ngữ thất bại**

Rẽ từ: luồng chính – bước 14

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ghi ngôn ngữ vào bộ nhớ máy thất bại. | — |
| 3 | — | 4 | Thông báo lỗi kèm Retry, lựa chọn mới vẫn được giữ. | ![Languages](images/FIG-072.png) |
| 5 | Nhấn Retry. | 6 | Lưu lại ngôn ngữ đã chọn. | (cùng màn hình trên) |

Quay về: bước 14 của luồng chính

**Đổi ngôn ngữ quá lâu**

Rẽ từ: luồng chính – bước 14

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Áp dụng ngôn ngữ quá 15 giây chưa hoàn tất. | — |
| 3 | — | 4 | Thông báo lỗi kèm Retry, nút Save mở khóa. | ![Languages](images/FIG-072.png) |

Quay về: bước 8 của luồng chính

**Đóng ứng dụng khi đang lưu**

Rẽ từ: luồng chính – bước 14

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Vuốt đóng ứng dụng khi đang lưu ngôn ngữ. | 2 | Lần mở sau dùng ngôn ngữ đã lưu thành công gần nhất. | — |

**Quy tắc nghiệp vụ**

- Ngôn ngữ đang dùng mặc định ở trạng thái được chọn khi mở màn Languages.
- Tại một thời điểm chỉ một ngôn ngữ được chọn.
- Khi nhấn Save thì ngôn ngữ chọn trong Cài đặt thay thế ngôn ngữ chọn ở bước chọn ngôn ngữ lần đầu (UC-001).
- Nếu chọn Language System thì giao diện theo ngôn ngữ thiết bị; ngôn ngữ thiết bị không có trong danh sách thì dùng tiếng Anh.
- Khi lưu thành công thì giao diện đổi ngay, không cần khởi động lại ứng dụng.
- Nếu nhấn Back trước khi Save thì ngôn ngữ giữ nguyên.
- Danh sách gồm 11 ngôn ngữ hỗ trợ, mỗi ngôn ngữ ghi bằng tên gốc của chính ngôn ngữ đó [⚠ Vấn đề #2](#issue-iss-002).
- Ngôn ngữ đã chọn được giữ khi nâng cấp ứng dụng.

**Yêu cầu phi chức năng**

- Giao diện đổi sang ngôn ngữ mới trong 1 giây sau khi nhấn Save, không khởi động lại ứng dụng.
- Đổi ngôn ngữ không cần kết nối mạng.
- Bố cục chịu được chuỗi dài hơn tiếng Anh mà không cắt chữ; ngôn ngữ viết từ phải sang trái thì bố cục đảo chiều.
- Ngày, giờ và nhiệt độ hiển thị theo khu vực của ngôn ngữ đã chọn.
- Mọi chuỗi giao diện, trợ giúp, thông báo lỗi có bản dịch cho cả 11 ngôn ngữ.

**Kiểm tra dữ liệu (Validation)**

- Phải có đúng một ngôn ngữ được chọn khi nhấn Save.
- Mã ngôn ngữ được lưu phải thuộc danh sách ngôn ngữ hỗ trợ hoặc giá trị Language System.

**API/Dữ liệu**

| Tên | Đầu vào | Đầu ra | Tích hợp |
|---|---|---|---|
| Lưu ngôn ngữ giao diện | Mã ngôn ngữ đã chọn hoặc giá trị Language System. | Ngôn ngữ giao diện đang dùng. | Lưu trên máy |

**Sơ đồ luồng người dùng**

FIG-010 — Luồng Cài đặt và trợ giúp

![Luồng Cài đặt và trợ giúp](images/FIG-010.png)

```mermaid
flowchart TD
  N_START(("Bắt đầu"))
  S1(["Mở màn Mine"])
  S2["Hiển thị màn Mine"]
  S3(["Mở màn Languages"])
  S4["Hiển thị danh sách ngôn ngữ"]
  S5(["Chọn ngôn ngữ"])
  S6(["Nhấn Save"])
  S7["Lưu và đổi ngôn ngữ"]
  S8["Về màn Mine"]
  N_END(("Kết thúc"))
  F1S1(["Chọn Language System"])
  F1S2["Dùng ngôn ngữ thiết bị"]
  F2S1(["Nhấn Save không đổi"])
  F3S1(["Nhấn Back"])
  F4S1(["Nhấn Back"])
  F5S1(["Nhấn Save khi ngoại tuyến"])
  F6S1(["Nhấn Save liên tiếp"])
  F7S1(["App vào nền"])
  F7S2["Giữ lựa chọn chưa lưu"]
  F8S1["Ghi dữ liệu thất bại"]
  F8S2["Hiển thị lỗi kèm Retry"]
  F8S3(["Nhấn Retry"])
  F9S1["Hết thời gian chờ"]
  F9S2["Hiển thị lỗi hết thời gian"]
  F10S1(["Đóng ứng dụng"])
  F10S2["Dùng ngôn ngữ đã lưu"]
  N_START --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> S6
  S6 --> S7
  S7 --> S8
  S8 --> N_END
  S5 -->|"Thay thế: Chọn Language System"| F1S1
  F1S1 --> F1S2
  F1S2 -.->|"Quay lại"| S7
  S6 -->|"Thay thế: Lưu ngôn ngữ đang dùng"| F2S1
  F2S1 -.->|"Quay lại"| S2
  S5 -->|"Thay thế: Back khi chưa lưu"| F3S1
  F3S1 -.->|"Quay lại"| S2
  S2 -->|"Thay thế: Back tại màn Mine"| F4S1
  F4S1 -.->|"Quay lại"| S1
  S6 -->|"Thay thế: Đổi ngôn ngữ khi ngoại tuyến"| F5S1
  F5S1 -.->|"Quay lại"| S7
  S6 -->|"Thay thế: Nhấn Save liên tiếp"| F6S1
  F6S1 -.->|"Quay lại"| S7
  S5 -->|"Thay thế: App vào nền rồi mở lại"| F7S1
  F7S1 --> F7S2
  F7S2 -.->|"Quay lại"| S4
  S7 -->|"Ngoại lệ: Lưu ngôn ngữ thất bại"| F8S1
  F8S1 --> F8S2
  F8S2 --> F8S3
  F8S3 -.->|"Quay lại"| S7
  S7 -->|"Ngoại lệ: Đổi ngôn ngữ quá lâu"| F9S1
  F9S1 --> F9S2
  F9S2 -.->|"Quay lại"| S4
  S7 -->|"Ngoại lệ: Đóng ứng dụng khi đang lưu"| F10S1
  F10S1 --> F10S2
  F10S2 --> N_END
```

**Screen Description**

| Màn | Mô tả màn hình | Giao diện |
|---|---|---|
| Home | - Màn Home là điểm vào các nhóm tính năng.<br>- Nội dung chính: Get Theme, Icons Set, DIY Icons, Widgets, Wallpaper, các tab Category.<br><br>Mine:<br>- User nhấn biểu tượng Mine → hệ thống mở màn Mine.<br><br>Back:<br>- User nhấn Back → hiển thị hộp thoại Quit App. | ![Home - màn hình chính với Get Theme, Icons Set, DIY Icons, Widgets, Wallpaper](images/FIG-044.png) |
| Mine | - Màn Mine chứa mục cài đặt ngôn ngữ.<br>- Nội dung chính: List gồm Language (tên ngôn ngữ đang dùng, mũi tên), Rate app, Privacy Plolicy, App version.<br><br>Language:<br>- User nhấn Language → hệ thống mở màn Languages.<br><br>Back:<br>- User nhấn Back → quay về màn Home. | ![Mine - My Theme, Language, Rate app, Privacy Plolicy, App version](images/FIG-071.png) |
| Languages | - Màn chọn ngôn ngữ giao diện.<br>- Nội dung chính: List lựa chọn đơn, mỗi dòng có cờ, tên ngôn ngữ, Radio:<br>+ Language System - English<br>+ English<br>+ Spanish<br>+ Portugese<br>+ Hindi<br>+ Korean<br>+ Japanese<br>+ Germany<br>+ French<br>+ Italy<br>+ Indonesia<br><br>Save:<br>- User nhấn Save → hệ thống lưu ngôn ngữ, đổi giao diện ngay, quay về Mine.<br>- Trong thời gian xử lý → khóa nút Save.<br><br>Error:<br>- Lưu thất bại → hiển thị thông báo lỗi kèm Retry; Retry → lưu lại.<br><br>Back:<br>- User nhấn Back → bỏ lựa chọn chưa lưu, quay về Mine. | ![Languages - đổi ngôn ngữ trong Mine](images/FIG-072.png) |

### 4.18 UC-018 — Đánh giá và chia sẻ ứng dụng

**Mục tiêu**

Cho người dùng đánh giá ứng dụng trên Google Play và chia sẻ đường dẫn tải ứng dụng.

**Mô tả**

Cung cấp hai lối vào trên màn Mine:
- Rate app: mở hộp thoại đánh giá trong ứng dụng của Google Play; hộp thoại không hiển thị được thì mở trang ứng dụng trên Google Play [⚠ Vấn đề #8](#issue-iss-008).
- Share: mở bảng chia sẻ của hệ thống với nội dung giới thiệu ngắn và đường dẫn tải ứng dụng trên Google Play [⚠ Vấn đề #7](#issue-iss-007).
- Ứng dụng không tự bật hộp thoại đánh giá ngoài thao tác của người dùng.
- Thiết bị không có Google Play thì ẩn Rate app; Share vẫn dùng đường dẫn trang ứng dụng.

**Tác nhân**

- Người dùng
- Hệ thống

**Điều kiện kích hoạt**

Người dùng nhấn Rate app hoặc Share ở màn Mine.

**Điều kiện trước**

- Ứng dụng đã hoàn tất bước khởi đầu và đang ở màn Home.

**Điều kiện sau**

- Thành công: Hộp thoại đánh giá hoặc bảng chia sẻ được mở và đóng lại, người dùng quay về màn Mine.
- Thất bại: Người dùng ở lại màn Mine kèm thông báo lỗi.

**Luồng chính**

FIG-100 — Minh hoạ luồng Đánh giá và chia sẻ ứng dụng

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn biểu tượng Mine. | 2 | Mở màn Mine. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Danh sách hiển thị Rate app và Share. | ![Mine](images/FIG-071.png) |
| 5 | Nhấn Rate app hoặc Share. | 6 | Mở chức năng ứng với mục đã chọn. | (cùng màn hình trên) |
| 7 | — | 8 | Mở chức năng ứng với mục đã chọn. | — |
| 9 | — | 10 | Màn Mine hiển thị như trước. | ![Mine](images/FIG-071.png) |

**Luồng thay thế**

**Biến thể Rate app**

Rẽ từ: luồng chính – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Rate app. | 2 | Mở hộp thoại đánh giá. | ![Mine](images/FIG-071.png) |
| 3 | — | 4 | Mở hộp thoại đánh giá trong ứng dụng của Google Play. | — |
| 5 | Chọn số sao và gửi đánh giá trong hộp thoại. | 6 | — | — |

Quay về: bước 10 của luồng chính

**Biến thể Share**

Rẽ từ: luồng chính – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Share. | 2 | Mở bảng chia sẻ của hệ thống. | ![Mine](images/FIG-071.png) |
| 3 | — | 4 | Mở bảng chia sẻ với nội dung giới thiệu ngắn và đường dẫn Google Play. | — |
| 5 | Chọn ứng dụng nhận và gửi. | 6 | — | — |

Quay về: bước 10 của luồng chính

**Đóng hộp thoại đánh giá**

Rẽ từ: Biến thể Rate app – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn ngoài hộp thoại. | 2 | Quay về màn Mine, không gửi đánh giá. | — |

Quay về: bước 4 của luồng chính

**Đóng bảng chia sẻ**

Rẽ từ: Biến thể Share – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Vuốt xuống bảng chia sẻ. | 2 | Quay về màn Mine. | — |

Quay về: bước 4 của luồng chính

**Back tại màn Mine**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Back. | 2 | Quay về màn Home. | ![Mine](images/FIG-071.png) |

Quay về: bước 1 của luồng chính

**Rời sang ứng dụng nhận**

Rẽ từ: Biến thể Share – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Chuyển sang ứng dụng nhận rồi quay lại ứng dụng. | 2 | Màn Mine giữ nguyên. | ![Mine](images/FIG-071.png) |

Quay về: bước 4 của luồng chính

**Nhấn Rate app liên tiếp**

Rẽ từ: Biến thể Rate app – bước 1

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Rate app nhiều lần. | 2 | Chỉ một hộp thoại đánh giá được mở. | ![Mine](images/FIG-071.png) |

**Luồng ngoại lệ**

**Hộp thoại đánh giá không hiển thị**

Rẽ từ: Biến thể Rate app – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Google Play không trả về hộp thoại đánh giá khi có mạng. | — |
| 3 | — | 4 | Mở trang ứng dụng trên Google Play. | — |

**Mất kết nối khi đánh giá**

Rẽ từ: Biến thể Rate app – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Mất kết nối khi mở đánh giá. | — |
| 3 | — | 4 | Thông báo cần kết nối mạng kèm Retry trên màn Mine. | ![Mine](images/FIG-071.png) |
| 5 | Nhấn Retry. | 6 | Mở lại đánh giá. | (cùng màn hình trên) |

**Mở đánh giá quá lâu**

Rẽ từ: Biến thể Rate app – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Hộp thoại đánh giá quá 15 giây chưa hiển thị. | — |
| 3 | — | 4 | Hủy yêu cầu và mở trang ứng dụng trên Google Play. | — |

**Không mở được bảng chia sẻ**

Rẽ từ: Biến thể Share – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Hệ thống không mở được bảng chia sẻ. | — |
| 3 | — | 4 | Thông báo lỗi kèm Retry trên màn Mine. | ![Mine](images/FIG-071.png) |

Quay về: bước 4 của luồng chính

**Quy tắc nghiệp vụ**

- Nếu thiết bị không có Google Play thì ẩn mục Rate app.
- Khi người dùng nhấn Rate app thì mở hộp thoại đánh giá trong ứng dụng của Google Play; nếu hộp thoại không hiển thị được và có mạng thì mở trang ứng dụng trên Google Play.
- Ứng dụng không tự bật hộp thoại đánh giá khi người dùng không nhấn Rate app [⚠ Vấn đề #8](#issue-iss-008).
- Khi người dùng nhấn Share thì nội dung chia sẻ gồm giới thiệu ngắn và đường dẫn tải ứng dụng trên Google Play.
- Nếu thiết bị không có Google Play thì Share vẫn dùng đường dẫn trang ứng dụng.
- Share dùng được khi ngoại tuyến; Rate app cần kết nối mạng.
- Khi người dùng nhấn Rate app hoặc Share thì ghi nhận sự kiện phân tích theo lựa chọn chia sẻ dữ liệu của người dùng.

**Yêu cầu phi chức năng**

- Hộp thoại đánh giá hoặc bảng chia sẻ mở trong 2 giây sau khi nhấn; quá 15 giây thì mở trang Google Play.
- Khóa mục đang xử lý để chặn mở trùng hộp thoại.
- Quay lại từ Google Play hoặc ứng dụng nhận giữ nguyên màn Mine.
- Sự kiện phân tích không chứa dữ liệu cá nhân và tuân theo lựa chọn chia sẻ dữ liệu.

**Kiểm tra dữ liệu (Validation)**

- Đường dẫn chia sẻ phải là đường dẫn trang ứng dụng trên Google Play.
- Nội dung chia sẻ không rỗng và được dịch theo ngôn ngữ giao diện đang dùng.

**API/Dữ liệu**

| Tên | Đầu vào | Đầu ra | Tích hợp |
|---|---|---|---|
| Mở hộp thoại đánh giá | Yêu cầu đánh giá từ thao tác nhấn Rate app. | Hộp thoại đánh giá hiển thị hoặc kết quả không hiển thị được. | Google Play In-App Review (SDK của Google Play) |
| Mở bảng chia sẻ | Nội dung giới thiệu ngắn, đường dẫn trang ứng dụng trên Google Play. | Bảng chia sẻ của hệ thống. | Bảng chia sẻ của hệ thống Android |
| Ghi sự kiện phân tích | Loại sự kiện: nhấn Rate app, nhấn Share. | Sự kiện được ghi nhận. | Công cụ phân tích |

**Sơ đồ luồng người dùng**

FIG-083 — Sơ đồ luồng người dùng (hệ thống tự vẽ từ use case)

![Sơ đồ luồng người dùng (hệ thống tự vẽ từ use case)](images/FIG-083.png)

```mermaid
flowchart TD
  N_START(("Bắt đầu"))
  S1(["Mở màn Mine"])
  S2["Hiển thị màn Mine"]
  S3(["Chọn mục cần dùng"])
  S4["Mở chức năng đã chọn"]
  S5["Về màn Mine"]
  N_END(("Kết thúc"))
  F1S1(["Nhấn Rate app"])
  F1S2["Mở hộp thoại đánh giá"]
  F1S3(["Gửi đánh giá"])
  F2S1(["Nhấn Share"])
  F2S2["Mở bảng chia sẻ"]
  F2S3(["Chọn ứng dụng nhận"])
  F3S1(["Đóng hộp thoại"])
  F4S1(["Đóng bảng chia sẻ"])
  F5S1(["Nhấn Back"])
  F6S1(["Quay lại ứng dụng"])
  F6S2["Hiển thị lại màn Mine"]
  F7S1(["Nhấn Rate app liên tiếp"])
  F8S1["Hộp thoại không hiển thị"]
  F8S2["Mở trang Google Play"]
  F9S1["Mất kết nối"]
  F9S2["Hiển thị lỗi kèm Retry"]
  F9S3(["Nhấn Retry"])
  F10S1["Hết thời gian chờ"]
  F10S2["Mở trang Google Play"]
  F11S1["Lỗi mở bảng chia sẻ"]
  F11S2["Hiển thị lỗi kèm Retry"]
  N_START --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> N_END
  S3 -->|"Thay thế: Biến thể Rate app"| F1S1
  F1S1 --> F1S2
  F1S2 --> F1S3
  F1S3 -.->|"Quay lại"| S5
  S3 -->|"Thay thế: Biến thể Share"| F2S1
  F2S1 --> F2S2
  F2S2 --> F2S3
  F2S3 -.->|"Quay lại"| S5
  F1S2 -->|"Thay thế: Đóng hộp thoại đánh giá"| F3S1
  F3S1 -.->|"Quay lại"| S2
  F2S2 -->|"Thay thế: Đóng bảng chia sẻ"| F4S1
  F4S1 -.->|"Quay lại"| S2
  S2 -->|"Thay thế: Back tại màn Mine"| F5S1
  F5S1 -.->|"Quay lại"| S1
  F2S3 -->|"Thay thế: Rời sang ứng dụng nhận"| F6S1
  F6S1 --> F6S2
  F6S2 -.->|"Quay lại"| S2
  F1S1 -->|"Thay thế: Nhấn Rate app liên tiếp"| F7S1
  F7S1 --> N_END
  F1S2 -->|"Ngoại lệ: Hộp thoại đánh giá không hiển thị"| F8S1
  F8S1 --> F8S2
  F8S2 --> N_END
  F1S2 -->|"Ngoại lệ: Mất kết nối khi đánh giá"| F9S1
  F9S1 --> F9S2
  F9S2 --> F9S3
  F9S3 --> N_END
  F1S2 -->|"Ngoại lệ: Mở đánh giá quá lâu"| F10S1
  F10S1 --> F10S2
  F10S2 --> N_END
  F2S2 -->|"Ngoại lệ: Không mở được bảng chia sẻ"| F11S1
  F11S1 --> F11S2
  F11S2 -.->|"Quay lại"| S2
```

**Screen Description**

| Màn | Mô tả màn hình | Giao diện |
|---|---|---|
| Home | - Màn Home là điểm vào các nhóm tính năng.<br>- Nội dung chính: Get Theme, Icons Set, DIY Icons, Widgets, Wallpaper, các tab Category.<br><br>Mine:<br>- User nhấn biểu tượng Mine → hệ thống mở màn Mine.<br><br>Back:<br>- User nhấn Back → hiển thị hộp thoại Quit App. | ![Home - màn hình chính với Get Theme, Icons Set, DIY Icons, Widgets, Wallpaper](images/FIG-044.png) |
| Mine | - Màn Mine chứa lối vào đánh giá và chia sẻ ứng dụng.<br>- Nội dung chính: List gồm Rate app, Share [⚠ Vấn đề #7](#issue-iss-007).<br><br>Rate app:<br>- User nhấn Rate app → hệ thống mở hộp thoại đánh giá của Google Play.<br>- Thiết bị không có Google Play → ẩn Rate app.<br><br>Share:<br>- User nhấn Share → hệ thống mở bảng chia sẻ kèm đường dẫn Google Play.<br><br>Loading:<br>- Trong thời gian mở hộp thoại đánh giá → khóa mục Rate app.<br><br>Error:<br>- Mất mạng hoặc lỗi → hiển thị thông báo lỗi kèm Retry; Retry → mở lại.<br><br>Back:<br>- User nhấn Back → quay về màn Home. | ![Mine - My Theme, Language, Rate app, Privacy Plolicy, App version](images/FIG-071.png) |

### 4.19 UC-019 — Quản lý quyền, dữ liệu và xem trợ giúp

**Mục tiêu**

Xem trạng thái quyền, quản lý chia sẻ dữ liệu và đồng ý quảng cáo, đọc chính sách và trợ giúp.

**Mô tả**

Nhóm tùy chọn quyền riêng tư và hỗ trợ trên màn Mine [⚠ Vấn đề #7](#issue-iss-007):
- Quyền: trạng thái các quyền ứng dụng đang dùng (hiện là quyền vị trí gần đúng cho tiện ích thời tiết) và nút mở trang cài đặt hệ thống.
- Dữ liệu và quảng cáo: công tắc chia sẻ dữ liệu phân tích sử dụng; mục quản lý đồng ý quảng cáo cá nhân hóa khi thị trường phát hành yêu cầu.
- Trợ giúp: hướng dẫn về lối tắt, huy hiệu biểu tượng, hình nền màn hình khóa bị ghi đè, tiện ích không cập nhật; có sẵn khi ngoại tuyến.
- Privacy Plolicy: chính sách quyền riêng tư và điều khoản sử dụng.
- App version: số phiên bản ứng dụng đang cài.

**Tác nhân**

- Người dùng
- Hệ thống

**Điều kiện kích hoạt**

Người dùng mở màn Mine và nhấn một mục Quyền, Dữ liệu và quảng cáo, Trợ giúp hoặc Privacy Plolicy.

**Điều kiện trước**

- Ứng dụng đã hoàn tất bước khởi đầu và đang ở màn Home.

**Điều kiện sau**

- Thành công: Người dùng xem được nội dung đã chọn; thay đổi tùy chọn dữ liệu, đồng ý quảng cáo hoặc quyền được áp dụng ngay.
- Thất bại: Tùy chọn giữ nguyên giá trị trước, người dùng nhận thông báo lỗi.

**Luồng chính**

FIG-101 — Minh hoạ luồng Quản lý quyền, dữ liệu và xem trợ giúp

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn biểu tượng Mine. | 2 | Mở màn Mine. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Danh sách mục cài đặt, App version hiển thị số phiên bản. | ![Mine](images/FIG-071.png) |
| 5 | Nhấn Quyền, Dữ liệu và quảng cáo, Trợ giúp hoặc Privacy Plolicy. | 6 | Mở nội dung của mục đã chọn. | (cùng màn hình trên) |
| 7 | — | 8 | Mở nội dung ứng với mục đã chọn. | — |
| 9 | — | 10 | Màn Mine hiển thị trạng thái mới nhất. | ![Mine](images/FIG-071.png) |

**Luồng thay thế**

**Biến thể Quyền**

Rẽ từ: luồng chính – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Quyền. | 2 | Hiển thị trạng thái quyền vị trí gần đúng. | ![Mine](images/FIG-071.png) |
| 3 | — | 4 | Hiển thị trạng thái quyền vị trí gần đúng kèm nút mở cài đặt. | — |
| 5 | Nhấn nút mở cài đặt. | 6 | Mở trang cài đặt ứng dụng của hệ thống. | — |

Quay về: bước 10 của luồng chính

**Biến thể Dữ liệu và quảng cáo**

Rẽ từ: luồng chính – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Dữ liệu và quảng cáo. | 2 | Hiển thị công tắc chia sẻ dữ liệu phân tích. | ![Mine](images/FIG-071.png) |
| 3 | — | 4 | Hiển thị công tắc chia sẻ dữ liệu phân tích và mục đồng ý quảng cáo khi thị trường yêu cầu. | — |
| 5 | Gạt công tắc chia sẻ dữ liệu phân tích. | 6 | Lưu ngay trạng thái công tắc và áp dụng cho việc gửi sự kiện phân tích. | — |

Quay về: bước 10 của luồng chính

**Quản lý đồng ý quảng cáo**

Rẽ từ: Biến thể Dữ liệu và quảng cáo – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn mục quản lý đồng ý quảng cáo. | 2 | Mở biểu mẫu đồng ý của nhà cung cấp quảng cáo. | — |
| 3 | Chọn mức đồng ý và xác nhận. | 4 | — | — |

Quay về: bước 10 của luồng chính

**Biến thể Trợ giúp**

Rẽ từ: luồng chính – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Trợ giúp. | 2 | Mở nội dung trợ giúp. | ![Mine](images/FIG-071.png) |
| 3 | — | 4 | Hiển thị hướng dẫn lối tắt, huy hiệu biểu tượng, hình nền khóa bị ghi đè, tiện ích không cập nhật. | — |

Quay về: bước 10 của luồng chính

**Biến thể Privacy Plolicy**

Rẽ từ: luồng chính – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Privacy Plolicy. | 2 | Hiển thị Loading. | ![Mine](images/FIG-071.png) |
| 3 | — | 4 | Hiển thị Loading, tải chính sách quyền riêng tư và điều khoản sử dụng. | — |
| 5 | — | 6 | Hiển thị nội dung chính sách và điều khoản. | — |

Quay về: bước 10 của luồng chính

**Thu hồi quyền vị trí**

Rẽ từ: Biến thể Quyền – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Tắt quyền vị trí trong cài đặt hệ thống rồi quay lại ứng dụng. | 2 | Cập nhật trạng thái Chưa cấp, tiện ích thời tiết chuyển sang thành phố nhập thủ công. | — |

Quay về: bước 10 của luồng chính

**Back tại màn nội dung**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Back. | 2 | Quay về màn Mine, tùy chọn đã lưu được giữ. | — |

Quay về: bước 10 của luồng chính

**Back tại màn Mine**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Back. | 2 | Quay về màn Home. | ![Mine](images/FIG-071.png) |

Quay về: bước 1 của luồng chính

**Gạt công tắc liên tiếp**

Rẽ từ: Biến thể Dữ liệu và quảng cáo – bước 5

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Gạt công tắc nhiều lần liên tiếp. | 2 | Chỉ lưu trạng thái cuối cùng của công tắc. | — |

**App vào nền rồi mở lại**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhận cuộc gọi đến khi đang xem nội dung. | 2 | Khi mở lại, giữ màn nội dung và kiểm tra lại trạng thái quyền. | — |

Quay về: bước 10 của luồng chính

**Luồng ngoại lệ**

**Mất kết nối khi mở chính sách**

Rẽ từ: Biến thể Privacy Plolicy – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Mất kết nối khi tải chính sách chưa có trên máy. | — |
| 3 | — | 4 | Hiển thị Whoops! và nút Go setting. | ![no internet](images/FIG-070.png) |
| 5 | Nhấn Go setting. | 6 | Quay lại ứng dụng, chính sách được tải lại. | (cùng màn hình trên) |

**Lỗi tải chính sách**

Rẽ từ: Biến thể Privacy Plolicy – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | API trả lỗi khi tải chính sách. | — |
| 3 | — | 4 | Ẩn Loading, hiển thị thông báo lỗi kèm Retry. | — |
| 5 | Nhấn Retry để tải lại chính sách. | 6 | — | — |

**Tải chính sách quá lâu**

Rẽ từ: Biến thể Privacy Plolicy – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Tải chính sách quá 15 giây chưa phản hồi. | — |
| 3 | — | 4 | Ẩn Loading, hiển thị thông báo hết thời gian chờ kèm Retry. | — |

**Lỗi mở biểu mẫu đồng ý**

Rẽ từ: Quản lý đồng ý quảng cáo – bước 2

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Biểu mẫu đồng ý quảng cáo không tải được. | — |
| 3 | — | 4 | Giữ lựa chọn đồng ý trước đó, hiển thị thông báo lỗi kèm Retry. | — |

**Lưu tùy chọn dữ liệu thất bại**

Rẽ từ: Biến thể Dữ liệu và quảng cáo – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Ghi trạng thái công tắc trên máy thất bại. | — |
| 3 | — | 4 | Trả công tắc về trạng thái trước, hiển thị thông báo lỗi kèm Retry. | — |

**Quy tắc nghiệp vụ**

- Khi mở màn Mine hoặc quay về màn Mine thì trạng thái quyền được kiểm tra lại.
- Mục Quyền chỉ liệt kê quyền ứng dụng đang dùng: quyền vị trí gần đúng cho tiện ích thời tiết.
- Thu hồi quyền vị trí -> tiện ích thời tiết chuyển sang dùng thành phố nhập thủ công.
- Quyền bị từ chối vĩnh viễn -> hiển thị hướng dẫn kèm nút mở cài đặt hệ thống, không hỏi lặp lại.
- Công tắc chia sẻ dữ liệu phân tích mặc định ở trạng thái bật; tại thị trường yêu cầu sự đồng ý thì mặc định tắt đến khi người dùng đồng ý.
- Khi tắt chia sẻ dữ liệu phân tích thì ngừng gửi sự kiện phân tích ngay.
- Mục quản lý đồng ý quảng cáo chỉ hiển thị khi thị trường phát hành yêu cầu.
- Chính sách tải lần đầu từ máy chủ và lưu cache, các lần sau lấy từ cache và không gọi lại.
- Nội dung trợ giúp có sẵn trong ứng dụng, xem được khi ngoại tuyến.
- App version hiển thị số phiên bản ứng dụng đang cài.

**Yêu cầu phi chức năng**

- Tải chính sách có Loading; quá 15 giây chưa phản hồi thì hiển thị lỗi hết thời gian chờ kèm Retry.
- Trợ giúp và các tùy chọn dữ liệu mở trong 1 giây và dùng được khi ngoại tuyến.
- Mọi kết nối lấy chính sách dùng HTTPS.
- Dữ liệu phân tích không chứa vị trí, ảnh, chữ người dùng nhập hay tên ứng dụng đã cài.
- Thay đổi công tắc chia sẻ dữ liệu có hiệu lực ngay, giữ nguyên khi nâng cấp ứng dụng.

**Kiểm tra dữ liệu (Validation)**

- Trạng thái quyền nhận một trong ba giá trị: Đã cấp, Chưa cấp, Bị từ chối vĩnh viễn.
- Trạng thái công tắc chia sẻ dữ liệu là bật hoặc tắt, luôn có giá trị sau khi cài đặt.
- Nội dung chính sách hiển thị theo ngôn ngữ giao diện đang dùng; thiếu bản dịch thì dùng tiếng Anh.

**API/Dữ liệu**

| Tên | Đầu vào | Đầu ra | Tích hợp |
|---|---|---|---|
| Kiểm tra trạng thái quyền | Danh sách quyền ứng dụng đang dùng (vị trí gần đúng). | Trạng thái từng quyền: Đã cấp, Chưa cấp, Bị từ chối vĩnh viễn. | Hệ thống quyền Android |
| Lưu tùy chọn chia sẻ dữ liệu | Trạng thái công tắc chia sẻ dữ liệu phân tích. | Tùy chọn đã lưu, áp dụng cho công cụ phân tích. | Lưu trên máy |
| Quản lý đồng ý quảng cáo | Thị trường phát hành, lựa chọn đồng ý của người dùng. | Trạng thái đồng ý quảng cáo cá nhân hóa. | Biểu mẫu đồng ý (SDK của nhà cung cấp quảng cáo) |
| Lấy chính sách và điều khoản | Mã ngôn ngữ giao diện. | Nội dung chính sách quyền riêng tư và điều khoản sử dụng. | API do backend cung cấp (xem mục 'Yêu cầu API gửi backend' trong Tài liệu thiết kế hệ thống) |
| Nội dung trợ giúp | Mã ngôn ngữ giao diện. | Các bài hướng dẫn xử lý vấn đề thường gặp. | Lưu trên máy |

**Sơ đồ luồng người dùng**

FIG-084 — Sơ đồ luồng người dùng (hệ thống tự vẽ từ use case)

![Sơ đồ luồng người dùng (hệ thống tự vẽ từ use case)](images/FIG-084.png)

```mermaid
flowchart TD
  N_START(("Bắt đầu"))
  S1(["Mở màn Mine"])
  S2["Hiển thị màn Mine"]
  S3(["Chọn mục cài đặt"])
  S4["Mở nội dung mục"]
  S5["Về màn Mine"]
  N_END(("Kết thúc"))
  F1S1(["Nhấn Quyền"])
  F1S2["Hiển thị trạng thái quyền"]
  F1S3(["Mở cài đặt hệ thống"])
  F1S4["Mở trang cài đặt ứng dụng"]
  F2S1(["Nhấn Dữ liệu và quảng cáo"])
  F2S2["Hiển thị tùy chọn dữ liệu"]
  F2S3(["Gạt công tắc dữ liệu"])
  F2S4["Lưu tùy chọn dữ liệu"]
  F3S1(["Nhấn đồng ý quảng cáo"])
  F3S2["Mở biểu mẫu đồng ý"]
  F3S3(["Lưu lựa chọn đồng ý"])
  F4S1(["Nhấn Trợ giúp"])
  F4S2["Hiển thị hướng dẫn"]
  F5S1(["Nhấn Privacy Plolicy"])
  F5S2["Tải chính sách"]
  F5S3["Hiển thị chính sách"]
  F6S1(["Thu hồi quyền vị trí"])
  F6S2["Cập nhật trạng thái quyền"]
  F7S1(["Nhấn Back"])
  F8S1(["Nhấn Back"])
  F9S1(["Gạt công tắc liên tiếp"])
  F9S2["Lưu trạng thái cuối"]
  F10S1(["App vào nền"])
  F10S2["Khôi phục màn nội dung"]
  F11S1["Mất kết nối"]
  F11S2["Hiển thị màn no internet"]
  F11S3(["Mở cài đặt mạng"])
  F12S1["API trả lỗi"]
  F12S2["Hiển thị lỗi kèm Retry"]
  F12S3(["Nhấn Retry"])
  F13S1["Hết thời gian chờ"]
  F13S2["Hiển thị lỗi hết thời gian"]
  F14S1["Lỗi biểu mẫu đồng ý"]
  F14S2["Hiển thị lỗi kèm Retry"]
  F15S1["Ghi dữ liệu thất bại"]
  F15S2["Hiển thị lỗi kèm Retry"]
  N_START --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> N_END
  S3 -->|"Thay thế: Biến thể Quyền"| F1S1
  F1S1 --> F1S2
  F1S2 --> F1S3
  F1S3 --> F1S4
  F1S4 -.->|"Quay lại"| S5
  S3 -->|"Thay thế: Biến thể Dữ liệu và quảng cáo"| F2S1
  F2S1 --> F2S2
  F2S2 --> F2S3
  F2S3 --> F2S4
  F2S4 -.->|"Quay lại"| S5
  F2S2 -->|"Thay thế: Quản lý đồng ý quảng cáo"| F3S1
  F3S1 --> F3S2
  F3S2 --> F3S3
  F3S3 -.->|"Quay lại"| S5
  S3 -->|"Thay thế: Biến thể Trợ giúp"| F4S1
  F4S1 --> F4S2
  F4S2 -.->|"Quay lại"| S5
  S3 -->|"Thay thế: Biến thể Privacy Plolicy"| F5S1
  F5S1 --> F5S2
  F5S2 --> F5S3
  F5S3 -.->|"Quay lại"| S5
  F1S4 -->|"Thay thế: Thu hồi quyền vị trí"| F6S1
  F6S1 --> F6S2
  F6S2 -.->|"Quay lại"| S5
  S4 -->|"Thay thế: Back tại màn nội dung"| F7S1
  F7S1 -.->|"Quay lại"| S5
  S2 -->|"Thay thế: Back tại màn Mine"| F8S1
  F8S1 -.->|"Quay lại"| S1
  F2S3 -->|"Thay thế: Gạt công tắc liên tiếp"| F9S1
  F9S1 --> F9S2
  F9S2 --> N_END
  S4 -->|"Thay thế: App vào nền rồi mở lại"| F10S1
  F10S1 --> F10S2
  F10S2 -.->|"Quay lại"| S5
  F5S2 -->|"Ngoại lệ: Mất kết nối khi mở chính sách"| F11S1
  F11S1 --> F11S2
  F11S2 --> F11S3
  F11S3 --> N_END
  F5S2 -->|"Ngoại lệ: Lỗi tải chính sách"| F12S1
  F12S1 --> F12S2
  F12S2 --> F12S3
  F12S3 --> N_END
  F5S2 -->|"Ngoại lệ: Tải chính sách quá lâu"| F13S1
  F13S1 --> F13S2
  F13S2 --> N_END
  F3S2 -->|"Ngoại lệ: Lỗi mở biểu mẫu đồng ý"| F14S1
  F14S1 --> F14S2
  F14S2 --> N_END
  F2S4 -->|"Ngoại lệ: Lưu tùy chọn dữ liệu thất bại"| F15S1
  F15S1 --> F15S2
  F15S2 --> N_END
```

**Screen Description**

| Màn | Mô tả màn hình | Giao diện |
|---|---|---|
| Home | - Màn Home là điểm vào các nhóm tính năng.<br>- Nội dung chính: Get Theme, Icons Set, DIY Icons, Widgets, Wallpaper, các tab Category.<br><br>Mine:<br>- User nhấn biểu tượng Mine → hệ thống mở màn Mine.<br><br>Back:<br>- User nhấn Back → hiển thị hộp thoại Quit App. | ![Home - màn hình chính với Get Theme, Icons Set, DIY Icons, Widgets, Wallpaper](images/FIG-044.png) |
| Mine | - Màn Mine chứa các tùy chọn quyền riêng tư và hỗ trợ [⚠ Vấn đề #7](#issue-iss-007).<br>- Nội dung chính: List gồm Quyền, Dữ liệu và quảng cáo, Trợ giúp, Privacy Plolicy, App version (chỉ hiển thị).<br><br>Quyền:<br>- User nhấn Quyền → hệ thống hiển thị trạng thái quyền vị trí kèm nút mở cài đặt.<br><br>Dữ liệu và quảng cáo:<br>- User nhấn → hệ thống hiển thị công tắc chia sẻ dữ liệu, mục đồng ý quảng cáo khi thị trường yêu cầu.<br><br>Trợ giúp:<br>- User nhấn Trợ giúp → hệ thống hiển thị hướng dẫn, dùng được ngoại tuyến.<br><br>Privacy Plolicy:<br>- User nhấn Privacy Plolicy → hệ thống tải và hiển thị chính sách.<br><br>Loading:<br>- Trong thời gian tải chính sách → hiển thị Loading.<br><br>Error:<br>- Thất bại → hiển thị thông báo lỗi kèm Retry; Retry → tải lại.<br><br>Back:<br>- User nhấn Back → quay về màn Home. | ![Mine - My Theme, Language, Rate app, Privacy Plolicy, App version](images/FIG-071.png) |
| no internet | - Màn hiển thị khi mở chính sách chưa có trên máy mà thiết bị mất kết nối.<br>- Nội dung chính: hình minh họa, Whoops!, No internet connection was found. Check you connection of try again.<br><br>Go setting:<br>- User nhấn Go setting → hệ thống mở cài đặt mạng của thiết bị.<br>- Quay lại khi đã có mạng → hệ thống tải lại chính sách.<br><br>Back:<br>- User nhấn Back → quay về màn Mine. | ![no internet - Whoops! không có kết nối mạng](images/FIG-070.png) |

### 4.20 UC-020 — Hiển thị quảng cáo

**Mục tiêu**

Tải và hiển thị quảng cáo trong giao diện ứng dụng tại vị trí đã chốt, tôn trọng danh sách màn hình loại trừ và lựa chọn đồng ý của người dùng, không ảnh hưởng thao tác áp dụng.

**Mô tả**

Quảng cáo trong giao diện ứng dụng là cơ chế kiếm tiền duy nhất của sản phẩm; không có gói trả phí để gỡ quảng cáo.
- Vị trí hiển thị: chỉ bên trong giao diện ứng dụng, tại các vị trí đã chốt.
- Danh sách màn hình loại trừ: Splash, chọn ngôn ngữ lần đầu, luồng cấp quyền, luồng Áp dụng tất cả, hộp thoại xác nhận của hệ thống.
- Không hiển thị trên màn hình chính, màn hình khóa, trong tiện ích hay lối tắt của thiết bị.
- Sự đồng ý: khi thị trường phát hành yêu cầu, ứng dụng xin sự đồng ý về quảng cáo cá nhân hóa trước khi hiển thị; người dùng đổi lựa chọn trong Cài đặt (UC-019).
- Lỗi tải, ngoại tuyến hoặc không có quảng cáo: ẩn vùng quảng cáo, không để khoảng trống, không ảnh hưởng tính năng.

**Tác nhân**

- Hệ thống
- Người dùng

**Điều kiện kích hoạt**

Người dùng đến một màn hình có vị trí quảng cáo đã chốt.

**Điều kiện trước**

- Ứng dụng đã qua Splash và chọn ngôn ngữ lần đầu.
- Màn hình hiện tại có vị trí quảng cáo đã chốt.

**Điều kiện sau**

- Thành công: Quảng cáo hiển thị trong vùng quảng cáo, người dùng thao tác bình thường.
- Thất bại: Vùng quảng cáo bị ẩn, bố cục không có khoảng trống, tính năng không bị ảnh hưởng.

**Luồng chính**

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Phát hiện người dùng mở màn hình có vị trí quảng cáo đã chốt. | — |
| 3 | — | 4 | Kiểm tra màn hình không thuộc danh sách loại trừ. | — |
| 5 | — | 6 | Kiểm tra lựa chọn đồng ý quảng cáo đã có hoặc thị trường không yêu cầu đồng ý. | — |
| 7 | — | 8 | Tải quảng cáo theo lựa chọn đồng ý, không khóa thao tác trên màn. | — |
| 9 | — | 10 | Hiển thị quảng cáo trong vùng quảng cáo của màn hình. | — |

**Luồng thay thế**

**Mở màn thuộc danh sách loại trừ**

Rẽ từ: luồng chính – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Mở ứng dụng từ trình khởi chạy. | 2 | Màn Splash hiển thị logo Themes Pack, không có vùng quảng cáo. | ![splash1](images/FIG-042.png) |
| 3 | — | 4 | Bỏ qua tải quảng cáo cho màn thuộc danh sách loại trừ. | — |

**Xin đồng ý quảng cáo**

Rẽ từ: luồng chính – bước 6

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Hoàn tất chọn ngôn ngữ lần đầu. | 2 | Màn Home hiển thị, vùng quảng cáo chưa tải. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Hộp thoại đồng ý hiển thị trên màn Home. | (cùng màn hình trên) |

**Đồng ý quảng cáo cá nhân hóa**

Rẽ từ: Xin đồng ý quảng cáo – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút đồng ý. | 2 | Hộp thoại đóng. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Lưu lựa chọn đồng ý, đóng hộp thoại. | — |

Quay về: bước 8 của luồng chính

**Từ chối quảng cáo cá nhân hóa**

Rẽ từ: Xin đồng ý quảng cáo – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút từ chối. | 2 | Hộp thoại đóng. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Lưu lựa chọn từ chối, chỉ tải quảng cáo không cá nhân hóa. | — |

Quay về: bước 8 của luồng chính

**Nhấn vào quảng cáo**

Rẽ từ: luồng chính – bước 10

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn vùng quảng cáo. | 2 | Mở nội dung của nhà quảng cáo. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Mở nội dung của nhà quảng cáo bên ngoài ứng dụng. | — |
| 5 | Nhấn Back của thiết bị trong nội dung quảng cáo. | 6 | Màn hình giữ nguyên trạng thái trước khi nhấn. | ![Home](images/FIG-044.png) |

Quay về: bước 10 của luồng chính

**Back tại màn có quảng cáo**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Back của thiết bị. | 2 | Vùng quảng cáo ngừng tải, hiển thị hộp thoại Quit App. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Hủy tải quảng cáo, điều hướng theo hành vi Back của màn hiện tại. | — |

**Bắt đầu Áp dụng tất cả**

Rẽ từ: luồng chính – bước 10

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn Bắt đầu trong bảng tóm tắt. | 2 | Vùng quảng cáo bị ẩn. | ![Themes](images/FIG-014.png) |
| 3 | — | 4 | Ẩn mọi quảng cáo cho đến khi luồng Áp dụng tất cả kết thúc. | — |

**Rời ứng dụng giữa chừng**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Home của thiết bị. | 2 | Ứng dụng vào nền. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Hủy yêu cầu tải quảng cáo đang dở. | — |

**Luồng ngoại lệ**

**Mất kết nối khi tải quảng cáo**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Mất kết nối mạng khi đang tải quảng cáo. | — |
| 3 | — | 4 | Ẩn vùng quảng cáo, không để khoảng trống, không hiển thị màn No Internet. | — |

**Tải quảng cáo quá lâu**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Yêu cầu tải quảng cáo quá 15 giây chưa phản hồi. | — |
| 3 | — | 4 | Hủy yêu cầu, ẩn vùng quảng cáo, tải lại ở lần mở vị trí quảng cáo kế tiếp. | — |

**Nhà cung cấp trả lỗi**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Nhà cung cấp quảng cáo trả lỗi khi tải. | — |
| 3 | — | 4 | Ẩn vùng quảng cáo, ghi nhận lỗi, tính năng trên màn vẫn hoạt động. | — |

**Không có quảng cáo phù hợp**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Nhận phản hồi không có quảng cáo từ nhà cung cấp khi tải quảng cáo. | — |
| 3 | — | 4 | Ẩn vùng quảng cáo, bố cục co lại không có khoảng trống. | — |

**Hộp thoại đồng ý tải lỗi**

Rẽ từ: Xin đồng ý quảng cáo – bước 4

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Mất kết nối khi tải hộp thoại đồng ý quảng cáo. | — |
| 3 | — | 4 | Chỉ tải quảng cáo không cá nhân hóa, hỏi lại đồng ý ở lần mở ứng dụng sau. | — |

Quay về: bước 8 của luồng chính

**App vào nền rồi mở lại**

Rẽ từ: luồng chính – bước 10

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Home của thiết bị rồi mở lại ứng dụng. | 2 | Màn hình hiển thị lại trạng thái trước khi vào nền. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Giữ quảng cáo đang hiển thị, tải quảng cáo mới khi quảng cáo cũ đã hết hạn. | — |

Quay về: bước 10 của luồng chính

**Có cuộc gọi đến**

Rẽ từ: luồng chính – bước 8

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | — | 2 | Có cuộc gọi đến khi quảng cáo đang tải. | — |
| 3 | — | 4 | Tạm dừng hiển thị, tiếp tục tải khi người dùng quay lại ứng dụng. | — |

Quay về: bước 8 của luồng chính

**Nhấn quảng cáo liên tiếp**

Rẽ từ: luồng chính – bước 10

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nhanh nhiều lần vào vùng quảng cáo. | 2 | Nội dung nhà quảng cáo chỉ mở một lần. | ![Home](images/FIG-044.png) |
| 3 | — | 4 | Chỉ mở nội dung nhà quảng cáo một lần, bỏ qua các lần nhấn trùng. | — |

**Hộp thoại hệ thống xuất hiện**

Rẽ từ: luồng chính – bước 10

| Step | Action | Step | System Response | Màn hình |
|---|---|---|---|---|
| 1 | Nhấn nút Apply. | 2 | Hộp thoại xác nhận của hệ thống xuất hiện. | ![Themes](images/FIG-014.png) |
| 3 | — | 4 | Ẩn quảng cáo, hiển thị lại sau khi hộp thoại đóng. | — |

Quay về: bước 10 của luồng chính

**Quy tắc nghiệp vụ**

- Khi màn hình thuộc danh sách loại trừ (Splash, chọn ngôn ngữ lần đầu, luồng cấp quyền, luồng Áp dụng tất cả, hộp thoại xác nhận của hệ thống) thì không tải và không hiển thị quảng cáo.
- Khi luồng Áp dụng tất cả đang chạy, kể cả giữa các bước, thì không hiển thị quảng cáo.
- Nếu thị trường phát hành yêu cầu đồng ý và người dùng chưa chọn thì phải xin đồng ý trước khi hiển thị quảng cáo cá nhân hóa.
- Nếu người dùng từ chối quảng cáo cá nhân hóa thì chỉ tải quảng cáo không cá nhân hóa.
- Khi người dùng đổi lựa chọn đồng ý trong Cài đặt (UC-019) thì lần tải quảng cáo kế tiếp dùng lựa chọn mới.
- Lựa chọn đồng ý được lưu trên thiết bị sau lần chọn đầu, các lần sau dùng lại và không hỏi lại.
- Khi tải quảng cáo thất bại, ngoại tuyến hoặc không có quảng cáo thì ẩn vùng quảng cáo và không ảnh hưởng tính năng.
- Quảng cáo không được hiển thị trên màn hình chính, màn hình khóa, trong tiện ích hay lối tắt của thiết bị.
- Quảng cáo không được chặn hay làm chậm thao tác áp dụng thành phần.
- Vị trí, loại và tần suất tối đa của quảng cáo theo cấu hình đã chốt.
- Không có gói trả phí để gỡ quảng cáo trong Phiên bản 1.0.

**Yêu cầu phi chức năng**

- Tải quảng cáo chạy bất đồng bộ, không khóa giao diện; quá 15 giây chưa phản hồi thì hủy và ẩn vùng quảng cáo.
- Vùng quảng cáo bị ẩn không để lại khoảng trống, không làm vỡ bố cục màn hình.
- Lỗi từ bộ công cụ quảng cáo không làm dừng ứng dụng và không chặn tính năng khác.
- Vị trí gần đúng, ảnh cá nhân, thiết kế và danh sách ứng dụng đã cài không được gửi cho bộ công cụ quảng cáo.
- Quảng cáo tuân thủ chính sách quảng cáo của Google Play, không hiển thị ngoài giao diện ứng dụng.
- Khai báo thu thập dữ liệu trên Google Play khớp với dữ liệu bộ công cụ quảng cáo thu thập thực tế.
- Quay lại ứng dụng sau khi nhấn quảng cáo giữ nguyên trạng thái màn hình trước đó.

**Kiểm tra dữ liệu (Validation)**

- Lựa chọn đồng ý chỉ nhận một trong hai giá trị: đồng ý hoặc từ chối quảng cáo cá nhân hóa.
- Mã màn hình hiện tại phải được đối chiếu với danh sách loại trừ trước mỗi lần tải quảng cáo.
- Phản hồi quảng cáo rỗng hoặc lỗi được xem là không có quảng cáo và không được hiển thị.

**API/Dữ liệu**

| Tên | Đầu vào | Đầu ra | Tích hợp |
|---|---|---|---|
| Tải quảng cáo | Vị trí quảng cáo, lựa chọn đồng ý (cá nhân hóa hoặc không cá nhân hóa). | Nội dung quảng cáo để hiển thị, hoặc mã lỗi/không có quảng cáo. | SDK của nhà cung cấp quảng cáo |
| Lưu lựa chọn đồng ý quảng cáo | Lựa chọn đồng ý của người dùng. | Lựa chọn đồng ý đã lưu, dùng cho các lần tải quảng cáo sau. | Lưu trên máy |

**Sơ đồ luồng người dùng**

FIG-011 — Luồng Kiếm tiền: hiển thị quảng cáo trong ứng dụng

![Luồng Kiếm tiền: hiển thị quảng cáo trong ứng dụng](images/FIG-011.png)

```mermaid
flowchart TD
  N_START(("Bắt đầu"))
  S1["Phát hiện vị trí quảng cáo"]
  S2["Kiểm tra danh sách loại trừ"]
  S3["Kiểm tra lựa chọn đồng ý"]
  S4["Tải quảng cáo"]
  S5["Hiển thị quảng cáo"]
  N_END(("Kết thúc"))
  F1S1(["Mở ứng dụng ở Splash"])
  F1S2["Không tải quảng cáo"]
  F2S1(["Mở màn Home lần đầu"])
  F2S2["Hiện hộp thoại đồng ý"]
  F3S1(["Nhấn đồng ý"])
  F3S2["Lưu lựa chọn đồng ý"]
  F4S1(["Nhấn từ chối"])
  F4S2["Lưu lựa chọn từ chối"]
  F5S1(["Nhấn quảng cáo"])
  F5S2["Mở nội dung quảng cáo"]
  F5S3(["Quay lại ứng dụng"])
  F6S1(["Nhấn Back"])
  F6S2["Hủy tải, rời màn"]
  F7S1(["Nhấn Bắt đầu"])
  F7S2["Ẩn quảng cáo suốt luồng"]
  F8S1(["Rời ứng dụng"])
  F8S2["Hủy tải quảng cáo"]
  F9S1["Mất kết nối khi tải"]
  F9S2["Ẩn vùng quảng cáo"]
  F10S1["Hết thời gian chờ"]
  F10S2["Hủy và ẩn vùng quảng cáo"]
  F11S1["Nhận lỗi tải quảng cáo"]
  F11S2["Ẩn vùng, ghi nhận lỗi"]
  F12S1["Không có quảng cáo"]
  F12S2["Ẩn vùng quảng cáo"]
  F13S1["Hộp thoại đồng ý lỗi"]
  F13S2["Tải quảng cáo không cá nhân hóa"]
  F14S1(["Vào nền rồi mở lại"])
  F14S2["Giữ hoặc làm mới quảng cáo"]
  F15S1["Có cuộc gọi đến"]
  F15S2["Tạm dừng, tải tiếp khi quay lại"]
  F16S1(["Nhấn liên tiếp"])
  F16S2["Chặn thao tác trùng"]
  F17S1(["Nhấn Apply"])
  F17S2["Ẩn quảng cáo tạm thời"]
  N_START --> S1
  S1 --> S2
  S2 --> S3
  S3 --> S4
  S4 --> S5
  S5 --> N_END
  S2 -->|"Thay thế: Mở màn thuộc danh sách loại trừ"| F1S1
  F1S1 --> F1S2
  F1S2 --> N_END
  S3 -->|"Thay thế: Xin đồng ý quảng cáo"| F2S1
  F2S1 --> F2S2
  F2S2 -->|"Thay thế: Đồng ý quảng cáo cá nhân hóa"| F3S1
  F3S1 --> F3S2
  F3S2 -.->|"Quay lại"| S4
  F2S2 -->|"Thay thế: Từ chối quảng cáo cá nhân hóa"| F4S1
  F4S1 --> F4S2
  F4S2 -.->|"Quay lại"| S4
  S5 -->|"Thay thế: Nhấn vào quảng cáo"| F5S1
  F5S1 --> F5S2
  F5S2 --> F5S3
  F5S3 -.->|"Quay lại"| S5
  S4 -->|"Thay thế: Back tại màn có quảng cáo"| F6S1
  F6S1 --> F6S2
  F6S2 --> N_END
  S5 -->|"Thay thế: Bắt đầu Áp dụng tất cả"| F7S1
  F7S1 --> F7S2
  F7S2 --> N_END
  S4 -->|"Thay thế: Rời ứng dụng giữa chừng"| F8S1
  F8S1 --> F8S2
  F8S2 --> N_END
  S4 -->|"Ngoại lệ: Mất kết nối khi tải quảng cáo"| F9S1
  F9S1 --> F9S2
  F9S2 --> N_END
  S4 -->|"Ngoại lệ: Tải quảng cáo quá lâu"| F10S1
  F10S1 --> F10S2
  F10S2 --> N_END
  S4 -->|"Ngoại lệ: Nhà cung cấp trả lỗi"| F11S1
  F11S1 --> F11S2
  F11S2 --> N_END
  S4 -->|"Ngoại lệ: Không có quảng cáo phù hợp"| F12S1
  F12S1 --> F12S2
  F12S2 --> N_END
  F2S2 -->|"Ngoại lệ: Hộp thoại đồng ý tải lỗi"| F13S1
  F13S1 --> F13S2
  F13S2 -.->|"Quay lại"| S4
  S5 -->|"Ngoại lệ: App vào nền rồi mở lại"| F14S1
  F14S1 --> F14S2
  F14S2 -.->|"Quay lại"| S5
  S4 -->|"Ngoại lệ: Có cuộc gọi đến"| F15S1
  F15S1 --> F15S2
  F15S2 -.->|"Quay lại"| S4
  S5 -->|"Ngoại lệ: Nhấn quảng cáo liên tiếp"| F16S1
  F16S1 --> F16S2
  F16S2 --> N_END
  S5 -->|"Ngoại lệ: Hộp thoại hệ thống xuất hiện"| F17S1
  F17S1 --> F17S2
  F17S2 -.->|"Quay lại"| S5
```

**Screen Description**

| Màn | Mô tả màn hình | Giao diện |
|---|---|---|
| splash1 | - Màn Splash hiển thị logo Themes Pack trong lúc ứng dụng khởi tạo, thuộc danh sách màn hình loại trừ quảng cáo.<br>- Nội dung chính: logo, tên Themes Pack, không có nút, không có vùng quảng cáo.<br><br>Quảng cáo:<br>- Màn mở → hệ thống không tải và không hiển thị quảng cáo.<br>- Khởi tạo xong → chuyển sang bước tiếp theo, quảng cáo chỉ được xét ở màn có vị trí đã chốt. | ![splash1 - màn hình khởi động Themes Pack](images/FIG-042.png) |
| Home | - Màn Home là màn đầu tiên sau Splash và chọn ngôn ngữ lần đầu, nơi hộp thoại đồng ý quảng cáo hiển thị khi thị trường phát hành yêu cầu.<br>- Nội dung chính: tiêu đề Themes Pack, Get Theme, lối vào Icons Set, DIY Icons, Widgets, Wallpaper, các tab Category, vùng quảng cáo tại vị trí đã chốt.<br><br>Hộp thoại đồng ý:<br>- User nhấn đồng ý → hệ thống lưu lựa chọn và tải quảng cáo cá nhân hóa.<br>- User nhấn từ chối → hệ thống lưu lựa chọn và chỉ tải quảng cáo không cá nhân hóa.<br><br>Quảng cáo:<br>- User nhấn quảng cáo → hệ thống mở nội dung nhà quảng cáo bên ngoài ứng dụng, bỏ qua các lần nhấn trùng.<br>- Trong thời gian tải → vùng quảng cáo ẩn, không khóa thao tác trên màn. Thành công → hiển thị quảng cáo. Thất bại → ẩn vùng quảng cáo, không để khoảng trống.<br><br>Back:<br>- User nhấn Back → hủy tải quảng cáo đang dở, hiển thị hộp thoại Quit App. | ![Home - màn hình chính với Get Theme, Icons Set, DIY Icons, Widgets, Wallpaper](images/FIG-044.png) |
| Themes | - Màn Install hiển thị trạng thái áp dụng từng phần của Chủ đề và là điểm bắt đầu luồng Áp dụng tất cả.<br>- Nội dung chính: dòng Applied, nút Apply cho từng phần, nút Apply all, vùng quảng cáo tại vị trí đã chốt.<br><br>Apply all:<br>- User nhấn Bắt đầu trong bảng tóm tắt Áp dụng tất cả → hệ thống ẩn mọi quảng cáo đến khi luồng kết thúc.<br><br>Apply:<br>- User nhấn Apply → hộp thoại xác nhận của hệ thống xuất hiện, quảng cáo ẩn đến khi hộp thoại đóng.<br><br>Back:<br>- User nhấn Back → hủy tải quảng cáo đang dở, quay về màn danh sách Chủ đề. | ![Themes - biểu tượng đã áp dụng, thông báo Shortcut added on home screen.](images/FIG-014.png) |

## 5. Danh sách tính năng

| Nhóm | Tính năng | Mô tả |
|---|---|---|
| Khởi đầu | Khởi động, chọn ngôn ngữ lần đầu, giới thiệu và cấp quyền | Màn hình khởi động có logo chuyển động, chọn ngôn ngữ ở lần mở đầu tiên, giới thiệu 3 màn hình và giải thích trước khi xin quyền theo ngữ cảnh. Use case: UC-001, UC-002 |
| Chủ đề | Danh sách Chủ đề | Duyệt Chủ đề theo danh mục tại Home, cuộn tải thêm, kéo xuống làm mới, dùng bộ nhớ đệm khi ngoại tuyến và mở Chủ đề để xem. Use case: UC-003 |
| Chủ đề | Chi tiết và áp dụng Chủ đề | Xem trước Chủ đề trên màn Install theo các tab Wallpapers, Icons, Widget; áp dụng toàn bộ Chủ đề bằng Apply all (bảng tóm tắt, chạy tuần tự, Bỏ qua, Dừng, màn hình kết quả) hoặc áp dụng riêng từng thành phần; thử lại thành phần chưa hoàn tất. Use case: UC-004, UC-005, UC-006 |
| Hình nền | Thư viện Hình nền | Duyệt thư viện Hình nền theo danh mục, xem trước toàn màn hình, đặt cho Màn hình chính, Màn hình khóa hoặc Cả hai. Use case: UC-007 |
| Biểu tượng | Đổi biểu tượng ứng dụng | Thư viện bộ biểu tượng, tự ghép với ứng dụng đã cài, đổi ứng dụng đích và tạo lối tắt biểu tượng trên màn hình chính. Use case: UC-008 |
| Tiện ích | Tiện ích màn hình chính | Thư viện Tiện ích độc lập gồm đồng hồ, lịch, thời tiết, pin và ảnh; chọn mẫu có sẵn hoặc tải ảnh lên, chọn kích thước Nhỏ, Vừa, Lớn, thêm vào màn hình chính và chỉnh sửa tiện ích đã thêm. Use case: UC-009, UC-010, UC-011 |
| Tự thiết kế | Tự thiết kế Biểu tượng và Tiện ích | Tự tạo biểu tượng (kiểu, màu, cỡ, nền ảnh hoặc màu, viền, chữ, phông chữ) và tiện ích (loại, mẫu, nền, phông chữ, kích thước), lưu thiết kế, xuất thành lối tắt hoặc tiện ích, quản lý danh sách thiết kế. Use case: UC-012, UC-013, UC-014 |
| Của tôi | Quản lý thành phần đã áp dụng | Quản lý các thành phần đã áp dụng thành công theo ba nhóm Hình nền, Biểu tượng, Tiện ích: xem nguồn và thời điểm áp dụng, mở lại, áp dụng lại riêng từng mục, xóa mục có xác nhận. Use case: UC-015, UC-016 |
| Cài đặt | Cài đặt và trợ giúp | Đổi ngôn ngữ, đánh giá và chia sẻ ứng dụng, xem chính sách và phiên bản, quản lý trạng thái quyền, chia sẻ dữ liệu phân tích, đồng ý quảng cáo và xem trợ giúp. Use case: UC-017, UC-018, UC-019 |
| Kiếm tiền | Quảng cáo | Quảng cáo trong giao diện ứng dụng, có danh sách màn hình loại trừ, xin sự đồng ý khi thị trường yêu cầu, ẩn vùng quảng cáo khi lỗi hoặc ngoại tuyến. Use case: UC-020 |

## 6. Chân dung người dùng

| Tên | Mô tả |
|---|---|
| Người yêu thích thẩm mỹ, muốn thay đổi nhanh | Muốn làm mới màn hình chính trong thời gian ngắn mà không tự phối từng thành phần. Chọn một Chủ đề có sẵn, ưu tiên áp dụng tất cả trong một luồng; cần bản xem trước sát thực tế, ít bước thao tác và hướng dẫn cấp quyền dễ hiểu. |
| Người thích chọn lẻ từng thành phần | Đã có màn hình chính ưng ý một phần, chỉ muốn thay một vài thành phần. Tự phối Hình nền, Biểu tượng và Tiện ích từ các thư viện riêng hoặc chỉ lấy một phần của Chủ đề; cần thư viện nhiều mẫu, lọc theo danh mục và áp dụng từng thành phần độc lập. |
| Người thích phong cách iOS trên Android | Dùng thiết bị Android nhưng yêu thích giao diện iOS. Cần Chủ đề, Biểu tượng và Tiện ích có phong cách tương tự iOS, dễ tìm nội dung phong cách iOS (ví dụ qua danh mục riêng) và bản xem trước thể hiện đúng phong cách trước khi áp dụng. |
| Người thích tự sáng tạo | Muốn biểu tượng và tiện ích mang dấu ấn riêng mà không biết dùng công cụ thiết kế. Dùng ảnh cá nhân, phông chữ và màu sắc riêng; cần trình chỉnh sửa đơn giản, xem trước tức thì, lưu lại để dùng hoặc sửa sau và yên tâm ảnh cá nhân không bị tải lên máy chủ. |

## 7. Vấn đề cần xác nhận

Có 31 vấn đề cần xác nhận.

### 7.1 Mâu thuẫn (18)

#### Vấn đề #1 — Dòng cảnh báo quảng cáo trên màn hình Splash

_Phạm vi: Phạm vi, Khởi đầu, Quảng cáo_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| PRD | Mục 7.1 và 7.10 | Màn hình khởi động không có nút, không chứa quảng cáo và không yêu cầu quyền. Không hiển thị quảng cáo trên màn hình khởi động. |
| Figma | Khung splash1 (UC 1: Splash -> LFO -> OBD) | Splash hiển thị dòng "This action may contain advertising". |

**Đang áp dụng:** Tài liệu theo PRD: Splash không chứa quảng cáo; dòng chữ trên Figma chờ xác nhận có giữ làm thông báo hay không.

**Người xác nhận:** PO

#### Vấn đề #2 — Số lượng và danh sách ngôn ngữ hỗ trợ

_Phạm vi: Phạm vi, Khởi đầu, Cài đặt_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| PRD | Mục 7.1, mục 8 Đa ngôn ngữ, mục 9 | Hỗ trợ 11 ngôn ngữ theo tài liệu Feature List, giả định có tiếng Việt và tiếng Anh. Danh sách cụ thể chưa được liệt kê. |
| Figma | Khung LFO và Languages | Chỉ liệt kê 10 ngôn ngữ: English, Spanish, Portugese, Hindi, Korean, Japanese, Germany, French, Italy, Indonesia; không có tiếng Việt. |

**Đang áp dụng:** Tài liệu giữ 11 ngôn ngữ theo PRD, danh sách cụ thể chờ PO chốt.

**Người xác nhận:** PO

#### Vấn đề #3 — Nút Bỏ qua và bước chọn phong cách trong giới thiệu

_Phạm vi: Khởi đầu_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| PRD | Mục 7.1 | Giới thiệu gồm đúng 3 màn hình, có nút Tiếp theo và nút Bỏ qua. |
| Figma | Khung OB 1, OB 2, OB 3 | OB 1, OB 2 chỉ có nút Next; OB 2 có bước chọn phong cách (Christmas, New Year, IOS Style, Anime, Cute, Minimal); OB 3 có Get Theme và Go to Home, không có Skip. |

**Đang áp dụng:** Tài liệu theo bố cục 3 màn của Figma và bổ sung nút Bỏ qua theo PRD trên mỗi màn giới thiệu.

**Người xác nhận:** PO

#### Vấn đề #4 — Tính năng tìm kiếm Chủ đề, Biểu tượng, Tiện ích

_Phạm vi: Danh sách Chủ đề_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| Figma | Section UC 2.1.1: Search Theme | Có màn hình Search với kết quả chia nhóm Themes, Icon, Widget và trạng thái No result. |
| PRD | Mục 3, 4, 7.2 | Không mô tả tính năng tìm kiếm; danh sách Chủ đề chỉ có lọc danh mục, cuộn tải thêm, kéo làm mới. |

**Đang áp dụng:** Tài liệu gắn màn Search vào Danh sách Chủ đề, chờ PO xác nhận tìm kiếm có thuộc Phiên bản 1.0.

**Người xác nhận:** PO

#### Vấn đề #5 — Nhãn Unlock trên nội dung biểu tượng

_Phạm vi: Đổi biểu tượng ứng dụng, Chi tiết và áp dụng Chủ đề, Ngoài phạm vi_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| Figma | Khung Icons, Themes, Icons_custom (Selected Icons) | Một số mục biểu tượng có nhãn Unlock, gợi ý nội dung bị khóa. |
| PRD | Mục 3 Ngoài phạm vi, mục 7.10 | Không có mua trong ứng dụng, gói thuê bao hay gói gỡ quảng cáo; PRD không mô tả cơ chế khóa hoặc mở khóa nội dung. |

**Đang áp dụng:** Tài liệu chưa đặc tả cơ chế mở khóa; chờ PO chốt cách mở khóa (ví dụ xem quảng cáo có thưởng) hoặc bỏ nhãn Unlock.

**Người xác nhận:** PO

#### Vấn đề #6 — Cách nhóm mục trong Của tôi

_Phạm vi: Quản lý thành phần đã áp dụng_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| PRD | Mục 7.8 | Của tôi chia ba nhóm Hình nền, Biểu tượng, Tiện ích theo từng thành phần đã áp dụng thành công, không gom theo Chủ đề. |
| Figma | Section UC 7.1: My Theme | My Theme chia tab Themes, Icons, Widget, trạng thái rỗng ghi "Create your own theme" kèm nút Add new. |

**Đang áp dụng:** Tài liệu theo PRD: ba nhóm theo thành phần, dùng bố cục tab và hộp thoại xóa của Figma.

**Người xác nhận:** PO

#### Vấn đề #7 — Danh sách mục trong Cài đặt

_Phạm vi: Cài đặt và trợ giúp_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| PRD | Mục 7.9 | Cài đặt gồm Ngôn ngữ, Đánh giá ứng dụng, Chia sẻ, Chính sách, phiên bản, quyền, dữ liệu và quảng cáo, trợ giúp. |
| Figma | Khung Mine (UC 7: Mine) | Màn Mine chỉ có My Theme, Language, Rate app, Privacy Plolicy, App version; gộp lối vào Của tôi vào Mine. |

**Đang áp dụng:** Tài liệu giữ đủ các mục theo PRD trong màn Mine; các mục thiếu frame chờ bổ sung thiết kế.

**Người xác nhận:** PO

#### Vấn đề #8 — Giao diện đánh giá ứng dụng

_Phạm vi: Cài đặt và trợ giúp_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| PRD | Mục 7.9 | Đánh giá mở hộp thoại đánh giá trong ứng dụng của Google Play; không tự bật hộp thoại ngoài thao tác của người dùng. |
| Figma | Section UC 8: UI Rate | Hộp thoại đánh giá tùy biến với thông điệp theo mức sao, nút Rate us và Rate on Google Play. |

**Đang áp dụng:** Tài liệu theo PRD: dùng hộp thoại đánh giá của Google Play, chỉ mở khi người dùng nhấn Rate app.

**Người xác nhận:** PO

#### Vấn đề #9 — Thành phần chỉnh sửa của Tự thiết kế

_Phạm vi: Tự thiết kế Biểu tượng và Tiện ích_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| PRD | Mục 7.7 | Tự thiết kế Biểu tượng gồm cắt ảnh, màu nền, viền, chữ và phông chữ; có Tự thiết kế Tiện ích và danh sách thiết kế đã lưu. |
| Figma | Section UC 4: DIY Icons | DIY Icons có Icon Style, Icon Color, Icon Size, Background, Add photo, Brightness, Opacity; không có viền, chữ, phông chữ và không có màn Tự thiết kế Tiện ích. |

**Đang áp dụng:** Tài liệu đặc tả đủ thành phần theo PRD, dùng màn DIY Icons của Figma cho phần đã có thiết kế.

**Người xác nhận:** PO

#### Vấn đề #10 — Nút Save Wallpaper trong thư viện Hình nền

_Phạm vi: Thư viện Hình nền_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| Figma | Khung Icons_custom (UC 6: Home -> Wallpaper) | Màn xem trước hình nền có nút Save Wallpaper bên cạnh Set As. |
| PRD | Mục 7.4 | Chỉ mô tả đặt hình nền cho Màn hình chính, Màn hình khóa hoặc Cả hai; không có thao tác lưu hình nền về thiết bị. |

**Đang áp dụng:** Tài liệu chưa đặc tả lưu hình nền về thiết bị; chờ PO xác nhận có thuộc Phiên bản 1.0.

**Người xác nhận:** PO

#### Vấn đề #11 — Hộp thoại Quit App và màn Welcome Back

_Phạm vi: Phạm vi_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| Figma | Section UC: Quit app, no internet; UC: Welcome Back | Có hộp thoại Quit App (Cancel, Quit) và màn Welcome Back! với nút Explore Now. |
| PRD | Mục 7.1, 7.2 | Không mô tả hộp thoại xác nhận thoát ứng dụng hay màn chào mừng người dùng quay lại. |

**Đang áp dụng:** Tài liệu dùng hộp thoại Quit App khi nhấn Back ở Home; điều kiện hiển thị Welcome Back chờ PO chốt.

**Người xác nhận:** PO

#### Vấn đề #13 — Đánh số use case và use case bị xóa

_Phạm vi: Phạm vi_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| Ghi chú BA | Yêu cầu chỉnh sửa đã chốt | Xóa UC-009 vì trùng tiêu đề với UC-008 (Tự thiết kế Biểu tượng), đánh số lại liên tục các use case phía sau. |
| PRD | Mục 6 List UC | UC-08 là Đổi biểu tượng bằng lối tắt, UC-09 là Thêm tiện ích từ mẫu có sẵn, Tự thiết kế Biểu tượng là UC-12. |
| Figma | Tên section UC 1 đến UC 8 | Figma đánh số UC theo luồng màn hình (UC 1, UC 2, UC 2.1...), khác bảng List UC của PRD. |

**Đang áp dụng:** Tài liệu áp dụng yêu cầu chỉnh sửa theo đánh số của chính tài liệu SRS: xóa UC-009 trùng nội dung và đánh số lại liên tục.

**Người xác nhận:** BA

#### Vấn đề #18 — Thành phần màn No Internet khi chưa có bộ nhớ đệm

_Phạm vi: UC-003_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| PRD | Mục 7.2 Trạng thái đặc biệt | Ngoại tuyến và chưa có bộ nhớ đệm thì hiển thị thông báo yêu cầu kết nối mạng và lối vào Của tôi. |
| Figma | Khung no internet (UC: Quit app, no internet) | Màn Whoops! chỉ có nút Go setting, không có Retry và không có lối vào Của tôi. |

**Đang áp dụng:** Tài liệu dùng màn Whoops! của Figma và bổ sung Retry cùng lối vào Của tôi theo PRD.

**Người xác nhận:** PO

#### Vấn đề #20 — Ý nghĩa và vị trí nút Apply all trên màn Install

_Phạm vi: UC-004_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| PRD | Mục 7.3 Hành vi chính | Nút chính Áp dụng tất cả đặt ở vị trí nổi bật, áp dụng nguyên Chủ đề gồm Hình nền, Biểu tượng, Tiện ích. |
| Figma | Khung Themes 40:30693 (UC 2.1) | Nút Apply all chỉ xuất hiện ở đáy tab Icons sau khi đã tích biểu tượng, thay cho Install selected icons. |

**Đang áp dụng:** Tài liệu coi Apply all là nút Áp dụng tất cả Chủ đề theo PRD, đặt ở đáy màn Install.

**Người xác nhận:** PO

#### Vấn đề #22 — Vị trí sửa tên hiển thị của lối tắt

_Phạm vi: UC-008_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| PRD | Mục 7.5 Hành vi chính | Người dùng có thể đổi ứng dụng đích, đổi biểu tượng và sửa tên hiển thị của từng mục. |
| Figma | Khung Select App (UC 3: Home -> Icon Set -> Applied success) | Ô App name là ô tìm kiếm ứng dụng; không có trường nào để sửa tên hiển thị của lối tắt. |

**Đang áp dụng:** Tài liệu dùng tên ứng dụng đích làm tên hiển thị mặc định, chờ chốt vị trí sửa tên.

**Người xác nhận:** PO

#### Vấn đề #26 — Dòng phụ trên màn Set up Successfully! của tiện ích

_Phạm vi: UC-009, UC-010_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| Figma | Khung Set up Successfully! (47:49296) | Dòng phụ ghi "Shortcut added on home screen." sau khi thêm tiện ích. |
| PRD | Mục 7.5, 7.6 | Lối tắt là kết quả của đổi biểu tượng; tiện ích thành công khi hệ thống xác nhận đã thêm tiện ích vào màn hình chính. |

**Đang áp dụng:** Tài liệu giữ tiêu đề Set up Successfully!; nội dung dòng phụ cho tiện ích chờ PO chốt.

**Người xác nhận:** PO

#### Vấn đề #31 — Phạm vi một thiết kế biểu tượng: một biểu tượng hay cả bộ

_Phạm vi: UC-012_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| PRD | Mục 7.7 | Tự thiết kế Biểu tượng cắt ảnh theo khung vuông của một biểu tượng, sau khi lưu chọn ứng dụng đích và tên rồi xuất thành lối tắt. |
| Figma | Khung DIY Icons và Selected Icons (UC 4: Home -> Custom icons -> template -> Applied success) | DIY Icons áp cùng kiểu, màu, nền cho nhiều ứng dụng (Youtube, Instagram, Facebook, Tiktok); Continue dẫn tới danh sách nhiều ứng dụng với Select All và Apply all. |

**Đang áp dụng:** Tài liệu theo Figma: một thiết kế áp cho nhiều ứng dụng đích, từng ứng dụng đổi được ứng dụng đích và tên theo PRD.

**Người xác nhận:** PO

#### Vấn đề #34 — Độ hạt của mục Biểu tượng trong Của tôi: từng lối tắt hay cả bộ

_Phạm vi: UC-015_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| PRD | PRD mục 7.8 | Mỗi lối tắt áp dụng thành công được ghi vào nhóm Biểu tượng của Của tôi. |
| Figma | My Theme - tab Icons có nội dung | Mỗi thẻ hiển thị ảnh biểu tượng và Name of set, tức là thẻ theo bộ biểu tượng. |
| Figma | My Theme - chi tiết bộ biểu tượng (Selected Icons) | Màn chi tiết có Select All, danh sách biểu tượng và Apply all cho cả bộ. |

**Đang áp dụng:** Mỗi lối tắt là một mục riêng có thời điểm áp dụng riêng; tab Icons gom các lối tắt cùng bộ nguồn thành một thẻ bộ, mở thẻ thấy danh sách từng lối tắt để áp dụng lại riêng hoặc theo nhóm đã chọn.

**Người xác nhận:** PO

### 7.2 Chưa có căn cứ (6)

#### Vấn đề #12 — Thiết kế bảng tóm tắt và màn kết quả Áp dụng tất cả

_Phạm vi: Chi tiết và áp dụng Chủ đề_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| PRD | Mục 7.3 | Áp dụng tất cả có bảng tóm tắt, nút Bắt đầu, Bỏ qua, Dừng có xác nhận, màn hình kết quả theo từng thành phần và nút Thử lại. |
| Figma | Section UC 2.1: Home -> Select themes -> Applied success | Chỉ có nút Apply all và thông báo Shortcut added on home screen; không có khung bảng tóm tắt, tiến độ từng bước hay màn kết quả. |

**Đang áp dụng:** Tài liệu đặc tả luồng theo PRD; thiết kế giao diện các bước chờ bổ sung.

**Người xác nhận:** PO

#### Vấn đề #15 — Vị trí và tần suất hiển thị quảng cáo

_Phạm vi: Quảng cáo_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| PRD | Mục 7.10, mục 9 Câu hỏi mở 5 | Vị trí, loại quảng cáo (biểu ngữ, toàn màn hình, có thưởng), tần suất tối đa và việc hiển thị trong lần mở đầu tiên chưa có thông tin. |

**Đang áp dụng:** Tài liệu chỉ đặc tả danh sách màn hình loại trừ và xử lý lỗi tải quảng cáo; vị trí, tần suất chờ PO chốt.

**Người xác nhận:** PO

#### Vấn đề #16 — Nhà cung cấp dữ liệu thời tiết cho tiện ích

_Phạm vi: Tiện ích màn hình chính_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| PRD | Mục 9 Câu hỏi mở 10 | Chưa chọn nhà cung cấp dữ liệu thời tiết, chưa rõ giới hạn sử dụng. |

**Đang áp dụng:** Tài liệu đặc tả tiện ích thời tiết qua API do backend cung cấp; nguồn dữ liệu và giới hạn chờ PO chốt.

**Người xác nhận:** PO

#### Vấn đề #29 — Giới hạn dung lượng và độ phân giải ảnh cá nhân tải lên

_Phạm vi: UC-012, UC-013_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| PRD | Mục 9 Câu hỏi mở 12 | Chưa rõ có giới hạn dung lượng hoặc độ phân giải ảnh cá nhân tải lên hay không. |

**Đang áp dụng:** Tài liệu chỉ ràng buộc định dạng JPEG, PNG, WebP và thu nhỏ ảnh; giới hạn dung lượng, độ phân giải chờ PO chốt.

**Người xác nhận:** PO

#### Vấn đề #33 — Giao diện màn chỉnh sửa tiện ích đã thêm

_Phạm vi: UC-011_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| Figma | Các khung màn hình gắn với UC-011 | Chỉ có khung màn no internet; không có khung màn chỉnh sửa tiện ích theo từng loại Ảnh, Thời tiết, Đồng hồ, Lịch, Pin. |

**Đang áp dụng:** Các bước người dùng trên màn chỉnh sửa tạm chưa gắn màn hình, chờ PO cung cấp thiết kế màn chỉnh sửa tiện ích.

**Người xác nhận:** PO

#### Vấn đề #24 — Lối vào Tải ảnh lên và màn cắt ảnh của tiện ích

_Phạm vi: UC-010_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| PRD | Mục 7.6 | Người dùng tải ảnh lên qua trình chọn ảnh của hệ thống để làm tiện ích Ảnh hoặc nền mẫu, cắt theo tỷ lệ kích thước đã chọn. |
| Figma | Section UC 5: Home -> Widget -> Applied success | Màn Widget chỉ có tab Category và lưới mẫu; không có nút Tải ảnh lên hay khung cắt ảnh. |

**Đang áp dụng:** Tài liệu đặc tả luồng theo PRD với lối vào Tải ảnh lên trên màn Widget; vị trí nút và giao diện cắt ảnh chờ bổ sung thiết kế.

**Người xác nhận:** PO

### 7.3 Cần xác nhận (7)

#### Vấn đề #14 — Cách quảng bá Áp dụng tất cả

_Phạm vi: Chi tiết và áp dụng Chủ đề_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| PRD | Mục 9 Khác biệt giữa các nguồn | Bản PRD trước không quảng bá áp dụng toàn bộ bằng một chạm; bản này giữ Áp dụng tất cả là một lần bắt đầu nhưng có thể cần xác nhận nhiều lần. |
| PRD | Mục 9 Câu hỏi mở 19 | Chưa chốt cách dung hòa này thành quyết định chính thức. |

**Đang áp dụng:** Tài liệu mô tả Áp dụng tất cả là một lần bắt đầu, có thể cần xác nhận nhiều lần, không dùng cách nói một chạm.

**Người xác nhận:** PO

#### Vấn đề #17 — Cách dùng phong cách chọn ở OB 2 để gợi ý Chủ đề

_Phạm vi: UC-001_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| Figma | Khung OB 2, OB 3 (UC 1: Splash -> LFO -> OBD) | OB 2 cho chọn phong cách Christmas, New Year, IOS Style, Anime, Cute, Minimal; OB 3 Recomened for you hiển thị Themes that match your style. |
| PRD | Mục 7.1 | Giới thiệu gồm 3 màn hình với Tiếp theo và Bỏ qua; không mô tả bước chọn phong cách hay cách gợi ý Chủ đề. |

**Đang áp dụng:** Tài liệu cho chọn 1 phong cách và gợi ý Chủ đề theo phong cách đó; quy tắc gợi ý và việc dùng lại phong cách ở Home chờ PO chốt.

**Người xác nhận:** PO

#### Vấn đề #21 — Áp dụng lại biểu tượng cho cùng ứng dụng đích

_Phạm vi: UC-008_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| PRD | Mục 7.5 Quy tắc nghiệp vụ | Áp dụng lại cho cùng ứng dụng đích thì cập nhật biểu tượng và tên của lối tắt hiện có nếu hệ thống cho phép; nếu không, tạo lối tắt mới. |
| PRD | Mục 9 Câu hỏi mở 16 | Chưa chốt cập nhật lối tắt cũ có đúng ý hay người dùng muốn tạo thêm lối tắt mới. |

**Đang áp dụng:** Tài liệu cập nhật lối tắt hiện có khi hệ thống cho phép, ngược lại tạo lối tắt mới.

**Người xác nhận:** PO

#### Vấn đề #23 — Hành vi nút Leave và Discard của popup Discard Changes?

_Phạm vi: UC-008_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| Figma | Section UC 3: Home -> Icon Set -> Applied success | Popup Discard Changes? ghi You have unsaved changes. Are you sure you want to leave? với hai nút Leave và Discard, không có nút ở lại. |
| PRD | Mục 7.5 | Không mô tả xác nhận khi rời màn danh sách ghép có thay đổi chưa áp dụng. |

**Đang áp dụng:** Tài liệu áp dụng Leave bỏ thay đổi và về Icons Set, Discard bỏ thay đổi và ở lại Selected Icons với ghép mặc định.

**Người xác nhận:** PO

#### Vấn đề #27 — Số ô của kích thước tiện ích Nhỏ, Vừa, Lớn

_Phạm vi: UC-009, UC-010_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| PRD | Mục 7.6, mục 9 câu hỏi 15 | Nhỏ 2 x 2, Vừa 4 x 2, Lớn 4 x 4 ô là đề xuất, cần người duyệt xác nhận; số ô thực tế phụ thuộc lưới trình khởi chạy. |
| Figma | Khung Choose Size Widget | Hiển thị Small 2x2, Medium 4x2, Large 4x4. |

**Đang áp dụng:** Tài liệu dùng Small 2x2, Medium 4x2, Large 4x4 như Figma, chờ PO xác nhận.

**Người xác nhận:** PO

#### Vấn đề #30 — Nơi quản lý thiết kế đã lưu nhưng chưa áp dụng

_Phạm vi: UC-012, UC-013, UC-014_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| PRD | Mục 9 Giả định và Câu hỏi mở 13 | Giả định thiết kế chưa áp dụng được quản lý trong danh sách thiết kế của Tự thiết kế; cần xác nhận có đúng ý không. |

**Đang áp dụng:** Tài liệu lưu thiết kế chưa áp dụng trong danh sách thiết kế của Tự thiết kế, không đưa vào Của tôi.

**Người xác nhận:** PO

#### Vấn đề #32 — Thị trường phát hành và độ tuổi mục tiêu cho quy định quảng cáo

_Phạm vi: UC-020_

| Nguồn | Vị trí | Nội dung |
|---|---|---|
| PRD | Mục 7.10 Quy tắc nghiệp vụ | Nếu thị trường phát hành yêu cầu, ứng dụng xin sự đồng ý trước khi hiển thị quảng cáo cá nhân hóa. |
| PRD | Mục 9 Câu hỏi mở 6 | Thị trường và độ tuổi mục tiêu chưa xác định; nếu có người dùng dưới 13 tuổi cần áp dụng quy định riêng về quảng cáo và dữ liệu. |

**Đang áp dụng:** Tài liệu xin đồng ý khi thị trường yêu cầu; danh sách thị trường và quy định cho người dùng dưới 13 tuổi chờ PO chốt.

**Người xác nhận:** PO
