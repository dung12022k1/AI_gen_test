# Tài liệu đặc tả yêu cầu phần mềm - Ứng dụng tùy biến màn hình chính Android

## 1. Giới thiệu

### Mục đích

Tài liệu thiết kế hệ thống (bản nháp pha 1) cho ứng dụng Android Themes Pack, giúp đội Dev hiện thực SRS Phiên bản 1.0.
- Định nghĩa kiến trúc app (Compose → ViewModel → Repository → nguồn dữ liệu) và backend NestJS cung cấp nội dung.
- Chốt danh mục tên thành phần, thực thể Room, bảng MySQL/Prisma làm chuẩn cho các pha sau (API, trình tự, kiểm thử).
- Ghi rõ phần suy luận cần người review xác nhận.

### Phạm vi

Trong phạm vi:
- App Android 8.0+ (chỉ điện thoại): khởi đầu, chọn ngôn ngữ, giới thiệu, Chủ đề, Áp dụng tất cả và từng thành phần, thư viện Hình nền, Biểu tượng (lối tắt), Tiện ích (chỉ Đồng hồ, Lịch), Tự thiết kế, Của tôi, My Theme, Cài đặt, quảng cáo, màn phụ dùng chung.
- Tiện ích màn hình chính vẽ bằng RemoteViews + TextClock (XML layout) qua `AppWidgetProvider`; AlarmManager + BroadcastReceiver chỉ dùng để vẽ lại tiện ích Lịch/Ngày khi sang ngày.
- Dọn cấu hình và ảnh của tiện ích bị gỡ do `AppWidgetProvider.onDeleted` gọi `WidgetConfigStore.delete`, không liên quan AlarmManager.
- Backend NestJS + MySQL + Prisma: phát hành danh mục, Chủ đề, hình nền, bộ biểu tượng, mẫu tiện ích Đồng hồ và Lịch, mẫu Icon Style, tìm kiếm, chính sách; giao tiếp qua REST /api/v1, xem mục API.
Ngoài phạm vi:
- Tiện ích Thời tiết và Pin: theo quyết định điều chỉnh của dự án, chưa phát triển trong Phiên bản 1.0 dù SRS có liệt kê; kéo theo không có proxy thời tiết, không xin quyền vị trí gần đúng (UC-002 và các nhánh thời tiết của UC-004, UC-005, UC-006, UC-009, UC-011, UC-013, UC-019 không áp dụng).
- [Cần xác nhận] Tiện ích loại Ảnh riêng: không thuộc danh sách loại tiện ích; ảnh tải lên (UC-010) chỉ dùng làm nền cho mẫu Đồng hồ, Lịch hỗ trợ nền ảnh.
- Không dùng WorkManager và Jetpack Glance.
- Tài khoản, đồng bộ đám mây, mua trong ứng dụng, trình khởi chạy thay thế, root, hình nền động.
- Công cụ quản trị nội dung phía máy chủ (nội dung nạp thủ công hoặc bằng script).
- Dịch vụ nền thường trực, quyền hiển thị trên ứng dụng khác.

Tham chiếu: SRS phiên bản 11.

### Thuật ngữ

| Thuật ngữ | Định nghĩa |
| --- | --- |
| Chủ đề | Gói phối sẵn gồm Hình nền, bộ Biểu tượng và Tiện ích cùng phong cách, phát hành từ máy chủ. |
| Áp dụng tất cả | Luồng chạy tuần tự Hình nền → Biểu tượng → Tiện ích của một Chủ đề sau một lần nhấn Bắt đầu (UC-004). |
| Lối tắt | Shortcut ghim trên màn hình chính có biểu tượng và tên mới, mở ứng dụng đích đã cài; tạo qua `ShortcutManagerCompat.requestPinShortcut`. |
| Tiện ích | App widget của ứng dụng chỉ gồm hai loại Đồng hồ và Lịch (không có Thời tiết, Pin), kích thước Small 2x2, Medium 4x2, Large 4x4, ghim qua `AppWidgetManager.requestPinAppWidget`, vẽ bằng RemoteViews + TextClock (XML layout); nền có thể là màu hoặc ảnh người dùng chọn. |
| RemoteViews + TextClock (XML layout) | Cách vẽ tiện ích bằng layout XML truyền qua `RemoteViews` từ `AppWidgetProvider`; `TextClock` tự cập nhật giờ và ngày theo múi giờ, định dạng 12/24 giờ của thiết bị mà không cần tiến trình nền; ảnh nền chỉ gắn bằng `setImageViewBitmap` từ tệp trong filesDir. |
| AlarmManager + BroadcastReceiver | Hẹn giờ không chính xác của hệ thống gửi tới `CalendarRefreshReceiver` (BroadcastReceiver riêng) chỉ để vẽ lại tiện ích Lịch/Ngày khi sang ngày; thay cho WorkManager, không cần dịch vụ nền thường trực. Không dùng để dọn tài nguyên hay cấu hình. |
| WidgetConfigStore | Nơi lưu cấu hình và ảnh riêng của từng tiện ích; `AppWidgetProvider.onDeleted` gọi `WidgetConfigStore.delete` để dọn khi tiện ích bị gỡ khỏi màn hình chính. |
| Của tôi | Danh sách thành phần đã áp dụng thành công trên thiết bị, chia ba nhóm Hình nền, Biểu tượng, Tiện ích (bảng `AppliedItem`). |
| My Theme / danh sách thiết kế | Danh sách thiết kế Biểu tượng và Tiện ích tự tạo đã lưu, kể cả chưa áp dụng (bảng `DiyDesign`). |
| Tự thiết kế (DIY) | Trình chỉnh sửa cho người dùng tự tạo biểu tượng hoặc tiện ích (Đồng hồ, Lịch) từ kiểu, màu, nền ảnh, phông chữ. |
| Đích hình nền | Home screen, Lock screen hoặc Both (Cả hai), chỉ hiển thị đích thiết bị hỗ trợ. |
| Nhãn kết quả | Thành công, Thành công một phần, Thất bại, Đã bỏ qua, Không khả dụng cho từng thành phần trong luồng Áp dụng tất cả. |
| Nhãn Used | Đánh dấu mục áp dụng thành công gần nhất trong mỗi nhóm của Của tôi. |
| Bộ nhớ đệm | Bản sao danh sách và tài nguyên tải gần nhất (Room + cacheDir) để hiển thị khi ngoại tuyến; khác với ảnh lưu riêng của lối tắt và tiện ích. |
| Vùng lưu trữ riêng | Thư mục `filesDir` của ứng dụng chứa bản sao ảnh cá nhân, ảnh biểu tượng lối tắt, ảnh nền tiện ích; không xuất hiện trong thư viện ảnh. |
| Danh sách màn hình loại trừ | Các màn không tải quảng cáo: Splash, chọn ngôn ngữ lần đầu, luồng cấp quyền, luồng Áp dụng tất cả, hộp thoại hệ thống. |
| Koin | Thư viện DI duy nhất của app, khai báo module cho ViewModel, Repository, nguồn dữ liệu. |
| Ktor Client | Thư viện HTTP của app (engine OkHttp) dùng kotlinx.serialization; mọi *RemoteDataSource dùng `HttpClient`. |

_Phiên bản này được chỉnh sửa từ phiên bản 7 theo yêu cầu chỉnh sửa._

## 2. Ngữ cảnh hệ thống

Themes Pack là ứng dụng Android không cần tài khoản, kiếm tiền bằng quảng cáo trong giao diện.
- Người dùng duyệt nội dung do backend NestJS phát hành và áp dụng lên màn hình chính qua API hệ thống Android (hình nền, lối tắt, tiện ích Đồng hồ và Lịch).
- Backend đọc nội dung từ MySQL, ảnh và tài nguyên nằm trên kho lưu trữ đối tượng qua CDN; không có proxy thời tiết vì tiện ích Thời tiết chưa phát triển.
- App giao tiếp backend qua REST /api/v1, xem mục API.
- Tiện ích Đồng hồ, Lịch vẽ bằng RemoteViews + TextClock (XML layout), chạy hoàn toàn trên thiết bị, không cần mạng, không xin quyền vị trí; Lịch không đọc sự kiện cá nhân.
- AlarmManager + BroadcastReceiver (`CalendarRefreshReceiver`) chỉ dùng để vẽ lại tiện ích Lịch/Ngày khi sang ngày, không dùng WorkManager.
- Dọn cấu hình và ảnh của tiện ích bị gỡ do `AppWidgetProvider.onDeleted` gọi `WidgetConfigStore.delete`, không liên quan AlarmManager.
- Dữ liệu cá nhân (ảnh, thiết kế, Của tôi, danh sách ứng dụng đã cài) chỉ nằm trên thiết bị.
- Dịch vụ bên ngoài: Google Play (đánh giá, trang ứng dụng), SDK quảng cáo và biểu mẫu đồng ý, công cụ phân tích.

*Ngữ cảnh hệ thống (C4 mức 1)*

```mermaid
flowchart LR
  User["Người dùng"] --> App["Ứng dụng Android Themes Pack"]
  App -->|"HTTPS/JSON"| Api["Backend NestJS"]
  App -->|"HTTPS"| Cdn["CDN ảnh và tài nguyên"]
  Api --> Db[("MySQL")]
  App --> Os["Dịch vụ hệ thống Android"]
  Os --> Launcher["Trình khởi chạy"]
  Os --> Alarm["AlarmManager"]
  App --> Play["Google Play In-App Review"]
  App --> Ads["SDK quảng cáo và đồng ý"]
  App --> Analytics["Công cụ phân tích"]
```

| Hệ thống ngoài | Loại | Mục đích | Use case |
| --- | --- | --- | --- |
| Backend Themes Pack | INTERNAL_BACKEND | Cung cấp danh mục, Chủ đề, hình nền, bộ biểu tượng, mẫu tiện ích Đồng hồ và Lịch, mẫu Icon Style, tìm kiếm, gợi ý OB 3, chính sách. | UC-001, UC-003, UC-004, UC-005, UC-006, UC-007, UC-008, UC-009, UC-010, UC-012, UC-013, UC-015, UC-019 |
| CDN ảnh và tài nguyên | CDN | [Cần xác nhận] Phát ảnh thu nhỏ, ảnh đầy đủ, gói tài nguyên mẫu tiện ích qua HTTPS; app tải trực tiếp theo URL do backend trả. | UC-003, UC-004, UC-005, UC-007, UC-008, UC-009, UC-012, UC-013, UC-015 |
| WallpaperManager | OS_SERVICE | Đặt hình nền cho Home screen, Lock screen, Both; kiểm tra `isSetWallpaperAllowed`. | UC-004, UC-005, UC-006, UC-007, UC-015 |
| ShortcutManager | OS_SERVICE | Ghim và cập nhật lối tắt có biểu tượng mới, kiểm tra `isRequestPinShortcutSupported`. | UC-004, UC-005, UC-006, UC-008, UC-012, UC-014, UC-015 |
| AppWidgetManager | OS_SERVICE | Ghim tiện ích Đồng hồ, Lịch, nhận `appWidgetId` qua callback, cập nhật tiện ích đã thêm bằng `updateAppWidget` với RemoteViews; khi tiện ích bị gỡ, `AppWidgetProvider.onDeleted` gọi `WidgetConfigStore.delete` để dọn cấu hình và ảnh. | UC-004, UC-005, UC-006, UC-009, UC-010, UC-011, UC-013, UC-014, UC-015 |
| AlarmManager | OS_SERVICE | Hẹn giờ không chính xác (setWindow, không cần quyền SCHEDULE_EXACT_ALARM) gửi tới CalendarRefreshReceiver để vẽ lại tiện ích Lịch/Ngày khi sang ngày; đăng ký lại trong AppWidgetProvider.onUpdate và khi ghim tiện ích thành công. | UC-004, UC-009, UC-010, UC-011, UC-013 |
| PackageManager | OS_SERVICE | Liệt kê ứng dụng mở được từ trình khởi chạy để tự ghép và chọn ứng dụng đích. | UC-004, UC-008, UC-012, UC-015 |
| Trình chọn ảnh hệ thống | OS_SERVICE | Photo Picker chọn ảnh làm nền tiện ích hoặc nền biểu tượng mà không xin quyền đọc thư viện ảnh. | UC-010, UC-011, UC-012, UC-013 |
| Bảng chia sẻ Android | OS_SERVICE | Chia sẻ giới thiệu ngắn và đường dẫn Google Play. | UC-018 |
| Google Play In-App Review | THIRD_PARTY_SDK | Hộp thoại đánh giá trong ứng dụng, dự phòng mở trang ứng dụng trên Google Play. | UC-018 |
| SDK quảng cáo | AD_NETWORK | [Cần xác nhận] SRS chưa nêu nhà cung cấp (giả định Google Mobile Ads); tải và hiển thị quảng cáo trong giao diện. | UC-020 |
| Biểu mẫu đồng ý quảng cáo | CONSENT_SDK | [Cần xác nhận] Giả định Google UMP; xin và quản lý đồng ý quảng cáo cá nhân hóa theo thị trường. | UC-019, UC-020 |
| Công cụ phân tích | ANALYTICS | [Cần xác nhận] SRS chưa nêu công cụ (giả định Firebase Analytics); ghi sự kiện theo công tắc chia sẻ dữ liệu. | UC-001, UC-003, UC-004, UC-006, UC-007, UC-018, UC-019 |

## 3. Công nghệ

### App

| Công nghệ | Phiên bản | Mục đích |
| --- | --- | --- |
| Kotlin |  | Ngôn ngữ chính của ứng dụng Android, dùng Coroutines và Flow. |
| Jetpack Compose + Material 3 |  | Xây dựng toàn bộ màn hình, bảng trượt, hộp thoại theo design system của dự án. |
| Navigation Compose |  | Điều hướng Splash → Languages → OB → Home và các màn con, giữ back stack. |
| ViewModel + StateFlow + SavedStateHandle |  | Giữ trạng thái màn khi xoay, vào nền, có cuộc gọi đến. |
| Koin |  | Dependency injection duy nhất cho ViewModel, Repository, nguồn dữ liệu. |
| Ktor Client (engine OkHttp) + kotlinx.serialization |  | Gọi REST /api/v1 của backend từ các *RemoteDataSource qua `HttpClient`, timeout 15 giây. |
| Room |  | CSDL cục bộ `ThemesPackDatabase`: Của tôi, thiết kế, cấu hình tiện ích, phiên Áp dụng tất cả, bộ nhớ đệm danh sách. |
| DataStore Preferences |  | Ngôn ngữ, cờ giới thiệu, phong cách OB 2, đồng ý quảng cáo, công tắc phân tích, thời điểm mở gần nhất. |
| AlarmManager + BroadcastReceiver |  | Thay WorkManager, chỉ dùng để vẽ lại tiện ích Lịch/Ngày khi sang ngày: hẹn giờ không chính xác (setWindow) gửi tới `CalendarRefreshReceiver` (BroadcastReceiver riêng, không phải AppWidgetProvider); `CalendarRefreshReceiver` cũng nhận broadcast hệ thống TIME_SET, TIMEZONE_CHANGED, LOCALE_CHANGED để vẽ lại; báo thức đăng ký lại trong `AppWidgetProvider.onUpdate` và khi ghim tiện ích thành công. [Cần xác nhận] Chưa kiểm chứng báo thức được đặt lại sau khi khởi động lại thiết bị. Không xin RECEIVE_BOOT_COMPLETED, không dùng dịch vụ nền thường trực. Không dùng để dọn tài nguyên hay cấu hình. |
| RemoteViews + TextClock (XML layout) |  | Thay Jetpack Glance: vẽ tiện ích Đồng hồ, Lịch bằng layout XML qua `AppWidgetProvider` và `AppWidgetManager.updateAppWidget`; `TextClock` tự cập nhật giờ và ngày theo múi giờ, định dạng 12/24 giờ của thiết bị; nền màu hoặc ảnh, ảnh nền chỉ gắn bằng `setImageViewBitmap` từ tệp trong filesDir. `AppWidgetProvider.onDeleted` gọi `WidgetConfigStore.delete` để dọn cấu hình và ảnh của tiện ích bị gỡ. |
| Paging 3 |  | Cuộn tải thêm lưới Chủ đề, hình nền, bộ biểu tượng, mẫu tiện ích, kết quả tìm kiếm. |
| Coil |  | [Cần xác nhận] Tải và lưu đệm ảnh thu nhỏ, ảnh xem trước. |
| AppCompat per-app language |  | Đổi ngôn ngữ ngay không khởi động lại bằng `AppCompatDelegate.setApplicationLocales`, hỗ trợ Android 8. |
| Activity Result API (PickVisualMedia) |  | Mở trình chọn ảnh hệ thống để chọn ảnh nền, không xin quyền đọc thư viện ảnh. |
| Google Play In-App Review |  | Hộp thoại đánh giá ứng dụng. |
| SDK quảng cáo + biểu mẫu đồng ý |  | [Cần xác nhận] Hiển thị quảng cáo trong giao diện và quản lý đồng ý. |
| Công cụ phân tích và báo lỗi |  | [Cần xác nhận] Ghi sự kiện sử dụng và lỗi, tôn trọng công tắc chia sẻ dữ liệu. |

### Backend

| Công nghệ | Phiên bản | Mục đích |
| --- | --- | --- |
| NestJS (TypeScript) |  | Khung backend theo module: Catalog, Theme, Wallpaper, IconSet, WidgetTemplate, Search, Policy. |
| MySQL 8 |  | Lưu nội dung đã phát hành, bản dịch tên, từ khóa gợi ý, chính sách. |
| Prisma ORM |  | Schema, migration và truy vấn MySQL qua `PrismaService`. |
| class-validator + class-transformer |  | Kiểm tra tham số truy vấn (mã ngôn ngữ, mã danh mục, trang, từ khóa). |
| @nestjs/throttler |  | [Cần xác nhận] Giới hạn tần suất theo IP để chống cào nội dung vì API không có xác thực. |
| @nestjs/swagger |  | Sinh tài liệu OpenAPI cho REST /api/v1. |
| Pino (nestjs-pino) |  | [Cần xác nhận] Log JSON có mã yêu cầu, không ghi dữ liệu cá nhân. |
| Kho lưu trữ đối tượng + CDN |  | [Cần xác nhận] Lưu và phát ảnh, gói tài nguyên; backend chỉ trả URL. |

### Ràng buộc

- Android 8.0 (minSdk 26) trở lên, chỉ điện thoại, phát hành trên Google Play.
- DI duy nhất là Koin; mạng duy nhất là Ktor Client + kotlinx.serialization, OkHttp chỉ là engine của Ktor.
- AndroidManifest khai báo đủ 5 thẻ `<uses-feature android:required="false" />`: android.hardware.screen.portrait, android.hardware.screen.landscape, android.hardware.wifi, android.hardware.camera, android.hardware.camera.autofocus.
- Quyền khai báo: INTERNET, ACCESS_NETWORK_STATE, SET_WALLPAPER; không xin quyền vị trí (ACCESS_COARSE_LOCATION, ACCESS_FINE_LOCATION) vì không có tiện ích Thời tiết, không xin quyền đọc thư viện ảnh, không xin quyền đọc lịch.
- Loại tiện ích trong Phiên bản 1.0 chỉ gồm Đồng hồ và Lịch; không làm tiện ích Thời tiết và Pin (áp dụng cho thư viện mẫu, Chủ đề và Tự thiết kế Tiện ích).
- Tiện ích vẽ bằng RemoteViews + TextClock (XML layout), không dùng Jetpack Glance; chỉ dùng các view RemoteViews hỗ trợ; ảnh nền chỉ gắn bằng `setImageViewBitmap` từ tệp trong filesDir.
- Việc nền dùng AlarmManager + BroadcastReceiver, không dùng WorkManager; AlarmManager chỉ dùng báo thức không chính xác để vẽ lại tiện ích Lịch/Ngày khi sang ngày nên không cần quyền SCHEDULE_EXACT_ALARM, không xin RECEIVE_BOOT_COMPLETED.
- Dọn cấu hình và ảnh của tiện ích bị gỡ do `AppWidgetProvider.onDeleted` gọi `WidgetConfigStore.delete`, không liên quan AlarmManager.
- Tiện ích Đồng hồ, Lịch hoạt động ngoại tuyến, dùng múi giờ và định dạng 12/24 giờ của thiết bị; Lịch không đọc sự kiện cá nhân.
- Không dùng dịch vụ nền thường trực, quyền hiển thị trên ứng dụng khác, thay đổi cài đặt hệ thống, hiển thị thông báo.
- Xử lý cuộc gọi đến chỉ dựa vào vòng đời Activity (onPause/onResume) và SavedStateHandle; không dùng TelephonyManager hay PhoneStateListener nên không cần quyền READ_PHONE_STATE.
- Danh sách ứng dụng đã cài đọc qua thẻ `<queries>` với intent MAIN/LAUNCHER, không dùng QUERY_ALL_PACKAGES.
- Mọi kết nối máy chủ dùng HTTPS; mỗi yêu cầu mạng quá 15 giây coi là hết thời gian chờ.
- Ảnh cá nhân, thiết kế và danh sách ứng dụng đã cài không rời thiết bị, không gửi cho quảng cáo hay phân tích.
- Backend không có tài khoản người dùng; mọi API phía app là đọc nội dung công khai.
- Không có công cụ quản trị nội dung trong Phiên bản 1.0.

### Giả định

- [Cần xác nhận] Nhà cung cấp quảng cáo là Google Mobile Ads và biểu mẫu đồng ý là Google UMP.
- [Cần xác nhận] Công cụ phân tích là Firebase Analytics, báo lỗi là Firebase Crashlytics.
- [Cần xác nhận] Ảnh và tài nguyên lưu trên kho lưu trữ đối tượng tương thích S3 phía sau CDN.
- [Cần xác nhận] Nội dung được nạp vào MySQL bằng script seed của đội dự án vì không có công cụ quản trị.
- [Cần xác nhận] Ngưỡng hiển thị màn Welcome Back! là 7 ngày không mở ứng dụng (ISS-011 chưa chốt).
- [Cần xác nhận] Danh sách 11 ngôn ngữ, cách đánh số vị trí quảng cáo và tần suất theo các ISS mở trong SRS.
- [Cần xác nhận] `TextClock` trong RemoteViews hiển thị cả giờ và ngày nên tiện ích Đồng hồ, Lịch tự cập nhật mà không cần báo thức từng phút; AlarmManager chỉ dùng để vẽ lại tiện ích Lịch/Ngày khi sang ngày, độ trễ vài phút của báo thức không chính xác là chấp nhận được.
- [Cần xác nhận] Chưa kiểm chứng báo thức được đặt lại sau khi khởi động lại thiết bị.
- [Cần xác nhận] Bỏ tiện ích Thời tiết và Pin khác với SRS hiện tại (UC-002, UC-009, UC-011, UC-013 và nhánh thời tiết của UC-004, UC-005, UC-006, UC-019); PO cần cập nhật SRS, nội dung Chủ đề chỉ khai báo mẫu tiện ích Đồng hồ hoặc Lịch, và mục Quyền ở UC-019 hiển thị trạng thái không dùng quyền nào.
- [Cần xác nhận] Ảnh tải lên ở UC-010 và UC-011 chỉ dùng làm nền cho mẫu Đồng hồ, Lịch hỗ trợ nền ảnh, không có tiện ích loại Ảnh riêng.

## 4. Kiến trúc container

- Ứng dụng Android (Kotlin, Compose, Koin): giao diện, điều phối áp dụng, gọi Backend qua REST /api/v1 (xem mục API) bằng Ktor, tải ảnh từ CDN.
- CSDL cục bộ (Room + DataStore + filesDir): Của tôi, thiết kế, cấu hình tiện ích, bộ nhớ đệm, cài đặt; chỉ app truy cập.
- Tiện ích màn hình chính (RemoteViews + TextClock qua AppWidgetProvider): đọc cấu hình từ Room và filesDir; AlarmManager + BroadcastReceiver vẽ lại Lịch khi sang ngày.
- Backend NestJS: đọc MySQL qua Prisma.
- MySQL: nội dung phát hành, bản dịch, chính sách.
- CDN/kho đối tượng: ảnh và tài nguyên mẫu.

*Kiến trúc container (C4 mức 2)*

```mermaid
flowchart LR
  User["Người dùng"] --> App["Ứng dụng Android Compose"]
  App --> LocalDb[("Room ThemesPackDatabase")]
  App --> Prefs[("DataStore cài đặt")]
  App --> Files[("Vùng lưu trữ riêng filesDir")]
  Widget["Tiện ích RemoteViews AppWidgetProvider"] --> LocalDb
  Widget --> Files
  App -->|"Ghim tiện ích"| Widget
  Alarm["AlarmManager và BroadcastReceiver"] -->|"Vẽ lại Lịch khi sang ngày"| Widget
  App -->|"HTTPS/JSON Ktor"| Api["Backend NestJS"]
  App -->|"HTTPS ảnh"| Cdn["CDN ảnh và tài nguyên"]
  Api -->|"Prisma"| Db[("MySQL")]
  Cdn --> ObjStore[("Kho lưu trữ đối tượng")]
  App --> Os["Dịch vụ hệ thống Android"]
```

## 5. Thành phần

| Thành phần | Phía | Tầng | Trách nhiệm | Công nghệ | Use case |
| --- | --- | --- | --- | --- | --- |
| SplashScreen | APP | UI | Hiển thị logo chuyển động hoặc tĩnh khi tắt hiệu ứng, thanh tiến trình; điều hướng tới Languages, OB, Welcome Back hoặc Home; không quảng cáo, không xin quyền. | Jetpack Compose | UC-001, UC-020 |
| LanguageScreen | APP | UI | Danh sách 11 ngôn ngữ và Language System, nút Save khóa khi lưu; dùng cho lần đầu và trong Cài đặt. | Jetpack Compose | UC-001, UC-017 |
| OnboardingScreen | APP | UI | Ba màn OB 1, OB 2 (chọn phong cách), OB 3 (carousel Chủ đề gợi ý, Get Theme, Go to Home), nút Bỏ qua. | Jetpack Compose, HorizontalPager | UC-001 |
| WelcomeBackScreen | APP | UI | Màn chào người dùng quay lại với nút Explore Now. | Jetpack Compose | UC-001 |
| HomeScreen | APP | UI | Banner, lối vào thư viện, tab Category dính đầu, lưới Chủ đề 3 cột, kéo làm mới, mũi tên lên đầu trang, hộp thoại Quit App, vùng quảng cáo. | Jetpack Compose, Paging 3 | UC-003, UC-020 |
| SearchScreen | APP | UI | Ô tìm kiếm, chip gợi ý, ba nhóm kết quả Themes, Icon, Widget, danh sách đầy đủ theo nhóm. | Jetpack Compose, Paging 3 | UC-003 |
| ThemeCategoryScreen | APP | UI | Màn Name of category dạng thẻ vuốt, lớp hướng dẫn vuốt lần đầu, nút Get Theme. | Jetpack Compose, HorizontalPager | UC-003 |
| ThemeInstallScreen | APP | UI | Màn Install với tab Wallpapers, Icons, Widget, bảng Set As, Choose Size Widget, nút Apply/Applied, Apply all, Install selected icons, gợi ý áp dụng phần còn lại. | Jetpack Compose, ModalBottomSheet | UC-004, UC-005, UC-006, UC-020 |
| ApplyAllScreen | APP | UI | Bảng tóm tắt Áp dụng tất cả, màn tiến độ (Bỏ qua, Dừng, hộp thoại xác nhận dừng), màn kết quả với nhãn và nút Thử lại. | Jetpack Compose | UC-004, UC-006 |
| WallpaperLibraryScreen | APP | UI | Thư viện hình nền theo Category, màn xem trước carousel, xem trước màn hình khóa, bảng Set As, lớp Processing, màn Wallpaper Set!. | Jetpack Compose, Paging 3 | UC-007, UC-015 |
| IconSetLibraryScreen | APP | UI | Thư viện bộ biểu tượng theo Category, lưới 2 cột thẻ bộ. | Jetpack Compose, Paging 3 | UC-008 |
| SelectedIconsScreen | APP | UI | Danh sách dòng ghép biểu tượng với ứng dụng đích, Select All, Apply từng dòng, Apply all/Install selected icons, popup Icon Set, Discard Changes?, tiến độ x/y. | Jetpack Compose | UC-008, UC-012, UC-014, UC-015 |
| SelectAppScreen | APP | UI | Chọn ứng dụng đích, ô tìm App name lọc trong 300 mili giây, nút Save. | Jetpack Compose | UC-008, UC-012 |
| HowToInstallScreen | APP | UI | Hướng dẫn 4 bước cài bộ biểu tượng và hướng dẫn thêm tiện ích. | Jetpack Compose | UC-005, UC-008, UC-009 |
| WidgetLibraryScreen | APP | UI | Thư viện mẫu tiện ích theo Category, lối vào Tải ảnh lên, màn Set up Successfully!. | Jetpack Compose, Paging 3 | UC-009, UC-010 |
| ChooseSizeWidgetScreen | APP | UI | Carousel kích thước Small 2x2, Medium 4x2, Large 4x4, kích thước không hỗ trợ bị vô hiệu hóa, nút Add Widget. | Jetpack Compose | UC-005, UC-009, UC-013, UC-015 |
| PhotoCropScreen | APP | UI | Khung cắt ảnh theo tỷ lệ kích thước hoặc khung vuông, kéo và chụm phóng to. | Jetpack Compose (transformable) | UC-010, UC-011, UC-012, UC-013 |
| WidgetEditScreen | APP | UI | Sửa cấu hình một tiện ích đã thêm (đổi ảnh, thành phố, đơn vị nhiệt độ), xác nhận bỏ thay đổi. | Jetpack Compose | UC-011 |
| DiyHubScreen | APP | UI | Màn Tự thiết kế với hai lựa chọn tạo Biểu tượng, tạo Tiện ích. | Jetpack Compose | UC-012, UC-013 |
| DiyIconEditorScreen | APP | UI | Trình chỉnh sửa DIY Icons: xem trước 4 biểu tượng, Icon Style, Icon Color, Icon Size, Background, viền, chữ, popup chọn màu, nút Continue. | Jetpack Compose, Canvas | UC-012, UC-014 |
| DiyWidgetEditorScreen | APP | UI | Trình chỉnh sửa tiện ích: loại, mẫu, nền màu hoặc ảnh, phông chữ, màu chữ, kích thước, Lưu, Add Widget. | Jetpack Compose | UC-013, UC-014 |
| MyDesignsScreen | APP | UI | Danh sách thiết kế tự tạo mới nhất trước, thao tác Sửa, Áp dụng, Xóa có xác nhận, trạng thái rỗng. | Jetpack Compose | UC-014 |
| MineScreen | APP | UI | Thẻ My Theme kèm tổng số mục, Language, Rate app, Share, Quyền, Dữ liệu và quảng cáo, Trợ giúp, Privacy Plolicy, App version. | Jetpack Compose | UC-015, UC-016, UC-017, UC-018, UC-019 |
| MyThemeScreen | APP | UI | Tab Themes, Icons (gom theo bộ), Widget của Của tôi, nhãn Used, màn chi tiết để áp dụng lại, hộp thoại Delete, trạng thái rỗng với Add new. | Jetpack Compose | UC-015, UC-016 |
| PrivacyHelpScreen | APP | UI | Trạng thái quyền, công tắc chia sẻ dữ liệu phân tích, mục đồng ý quảng cáo, Trợ giúp ngoại tuyến, chính sách. | Jetpack Compose | UC-019 |
| PermissionRationaleSheet | APP | UI | [Cần xác nhận] ngoài phạm vi 1.0 (gắn với tiện ích Thời tiết). Màn giải thích quyền vị trí gần đúng (Tiếp tục, Để sau), hướng dẫn Mở cài đặt, ô nhập thành phố thủ công. | Jetpack Compose, Activity Result API | UC-002, UC-004, UC-005, UC-006, UC-009, UC-011, UC-013 |
| NoInternetScreen | APP | UI | Màn Whoops! dùng chung với Go setting, Retry, lối vào Của tôi; tự tải lại khi có mạng. | Jetpack Compose | UC-003, UC-004, UC-005, UC-006, UC-007, UC-008, UC-009, UC-010, UC-011, UC-015, UC-019 |
| AdBannerSlot | APP | UI | Vùng quảng cáo tự ẩn khi lỗi, ngoại tuyến hoặc màn thuộc danh sách loại trừ, không để khoảng trống. | Jetpack Compose AndroidView | UC-020 |
| BaseThemeWidgetProvider | APP | UI | AppWidgetProvider vẽ tiện ích Đồng hồ, Lịch bằng RemoteViews theo `WidgetInstance` (nền màu hoặc ảnh từ filesDir gắn bằng `setImageViewBitmap`); nhấn mở WidgetEditScreen; `onUpdate` vẽ lại và đăng ký báo thức của CalendarRefreshReceiver; `onDeleted` gọi `WidgetConfigStore.delete` để xóa cấu hình và ảnh của tiện ích bị gỡ. | AppWidgetProvider, RemoteViews + TextClock (XML layout) | UC-009, UC-010, UC-011, UC-013 |
| StartupViewModel | APP | VIEWMODEL | Khởi tạo, quyết định điều hướng Splash theo cờ trong DataStore, ngưỡng 2 giây. | ViewModel, StateFlow | UC-001 |
| LanguageViewModel | APP | VIEWMODEL | Chọn sẵn ngôn ngữ, lưu và áp dụng ngôn ngữ ngay, chặn nhấn lặp Save. | ViewModel, StateFlow | UC-001, UC-017 |
| OnboardingViewModel | APP | VIEWMODEL | Giữ trang và phong cách đã chọn, tải gợi ý OB 3, đánh dấu hoàn tất hoặc bỏ qua. | ViewModel, StateFlow, SavedStateHandle | UC-001 |
| HomeViewModel | APP | VIEWMODEL | Tải banner, danh mục, phân trang Chủ đề theo tab, hủy yêu cầu cũ khi đổi tab, dùng bộ nhớ đệm khi ngoại tuyến. | ViewModel, StateFlow, Paging 3 | UC-003 |
| SearchViewModel | APP | VIEWMODEL | Chuẩn hóa từ khóa, gọi tìm kiếm, giữ từ khóa khi lỗi. | ViewModel, StateFlow | UC-003 |
| ThemeInstallViewModel | APP | VIEWMODEL | Trạng thái Apply/Applied từng phần, lựa chọn biểu tượng đã tích, áp dụng từng thành phần, thử lại phần còn lại. | ViewModel, StateFlow, SavedStateHandle | UC-005, UC-006 |
| ApplyAllViewModel | APP | VIEWMODEL | Lập bảng tóm tắt, theo dõi tiến độ, Bỏ qua, Dừng, kết quả và Thử lại; khôi phục phiên sau khi vào nền. | ViewModel, StateFlow | UC-004, UC-006 |
| WallpaperViewModel | APP | VIEWMODEL | Thư viện, xem trước, đích hỗ trợ, đặt hình nền và kết quả từng đích. | ViewModel, StateFlow, Paging 3 | UC-007, UC-015 |
| IconSetViewModel | APP | VIEWMODEL | Thư viện bộ biểu tượng, chi tiết bộ, tự ghép ứng dụng, đổi biểu tượng, đổi ứng dụng đích, tạo lối tắt hàng loạt. | ViewModel, StateFlow, SavedStateHandle | UC-008, UC-012, UC-015 |
| WidgetViewModel | APP | VIEWMODEL | Thư viện mẫu, chọn kích thước, ảnh tải lên và vùng cắt, ghim tiện ích, điều kiện thời tiết. | ViewModel, StateFlow, SavedStateHandle | UC-009, UC-010, UC-015 |
| WidgetEditViewModel | APP | VIEWMODEL | Nạp và lưu cấu hình một tiện ích, phát hiện thay đổi chưa lưu, xem trước trong 300 mili giây. | ViewModel, StateFlow | UC-011 |
| DiyIconViewModel | APP | VIEWMODEL | Trạng thái trình chỉnh sửa biểu tượng, lưu hoặc ghi đè thiết kế, chuyển sang Selected Icons. | ViewModel, StateFlow, SavedStateHandle | UC-012, UC-014 |
| DiyWidgetViewModel | APP | VIEWMODEL | Trạng thái trình chỉnh sửa tiện ích, lưu thiết kế, bật Add Widget khi đủ cấu hình. | ViewModel, StateFlow, SavedStateHandle | UC-013, UC-014 |
| MyDesignsViewModel | APP | VIEWMODEL | Đọc danh sách thiết kế, xóa có xác nhận, dọn ảnh không còn dùng. | ViewModel, StateFlow | UC-014 |
| MyThemeViewModel | APP | VIEWMODEL | Đọc Của tôi theo nhóm, gom lối tắt theo bộ, nhãn Used, áp dụng lại, xóa mục. | ViewModel, StateFlow | UC-015, UC-016 |
| MineViewModel | APP | VIEWMODEL | Tổng số mục, ngôn ngữ hiện tại, trạng thái quyền đọc lại khi trở lại tiền cảnh, đánh giá, chia sẻ, công tắc dữ liệu, đồng ý quảng cáo, chính sách. | ViewModel, StateFlow | UC-015, UC-017, UC-018, UC-019 |
| LocationPermissionViewModel | APP | VIEWMODEL | [Cần xác nhận] ngoài phạm vi 1.0 (gắn với tiện ích Thời tiết). Xác định Đã cấp, Chưa cấp, Bị từ chối vĩnh viễn; điều khiển giải thích, hộp thoại, nhập thành phố. | ViewModel, StateFlow | UC-002, UC-004, UC-005, UC-006, UC-009, UC-011, UC-013, UC-019 |
| AdViewModel | APP | VIEWMODEL | Quyết định tải quảng cáo theo màn hiện tại, cờ luồng Áp dụng tất cả, đồng ý; timeout 15 giây. | ViewModel, StateFlow | UC-020 |
| ApplyAllOrchestrator | APP | DOMAIN | Chạy tuần tự Hình nền → Biểu tượng → Tiện ích, tính nhãn kết quả, ghi `ApplySession`, xóa tài nguyên tải dở khi dừng bất thường. | Kotlin Coroutines | UC-004, UC-006 |
| CheckAvailabilityUseCase | APP | DOMAIN | Kiểm tra khả dụng từng thành phần (nội dung bị gỡ, thiết bị chặn, không có ứng dụng khớp, ngoại tuyến thiếu tài nguyên) và dung lượng trống. | Kotlin | UC-004, UC-005, UC-006 |
| SetWallpaperUseCase | APP | DOMAIN | Cắt ảnh theo tỷ lệ màn hình, đặt lần lượt Home rồi Lock, trả kết quả từng đích. | Kotlin, Bitmap | UC-004, UC-005, UC-006, UC-007, UC-015 |
| PinShortcutUseCase | APP | DOMAIN | Chuẩn hóa ảnh biểu tượng, kiểm tra ứng dụng đích và tên, ghim mới hoặc cập nhật lối tắt có sẵn, chờ xác nhận qua callback. | Kotlin, ShortcutManagerCompat | UC-004, UC-005, UC-006, UC-008, UC-012, UC-014, UC-015 |
| PinWidgetUseCase | APP | DOMAIN | Chuẩn bị `WidgetInstance` ở trạng thái chờ, yêu cầu ghim, kích hoạt khi nhận `appWidgetId`, xóa khi hủy hoặc hết chỗ. | Kotlin, AppWidgetManager | UC-004, UC-005, UC-006, UC-009, UC-010, UC-013, UC-014, UC-015 |
| RecordAppliedItemUseCase | APP | DOMAIN | Ghi hoặc cập nhật thời điểm mục Của tôi theo khóa chống trùng ngay khi hệ thống xác nhận. | Kotlin | UC-004, UC-005, UC-006, UC-007, UC-008, UC-009, UC-010, UC-012, UC-013, UC-015 |
| MatchInstalledAppsUseCase | APP | DOMAIN | Tự ghép biểu tượng với ứng dụng đã cài theo mã gói gợi ý, lọc theo tên không phân biệt hoa thường. | Kotlin | UC-004, UC-008, UC-012 |
| RenderDiyIconUseCase | APP | DOMAIN | Kết xuất biểu tượng DIY (nền, ký hiệu, màu, cỡ, viền, chữ) thành bitmap kích thước chuẩn. | Kotlin, Android Canvas | UC-012, UC-014 |
| ImportPhotoUseCase | APP | DOMAIN | Kiểm tra JPEG, PNG, WebP, sao chép và thu nhỏ vào vùng lưu trữ riêng, cắt theo tỷ lệ. | Kotlin, ImageDecoder/BitmapFactory | UC-010, UC-011, UC-012, UC-013 |
| AdEligibilityPolicy | APP | DOMAIN | Đối chiếu mã màn với danh sách loại trừ và trạng thái luồng áp dụng trước mỗi lần tải quảng cáo. | Kotlin | UC-020 |
| StartupPrefsRepository | APP | REPOSITORY | Ngôn ngữ, cờ giới thiệu, phong cách OB 2, thời điểm mở gần nhất. | Kotlin, DataStore | UC-001, UC-017 |
| CatalogRepository | APP | REPOSITORY | Danh mục, banner, Chủ đề theo trang, gợi ý OB 3, tìm kiếm, chi tiết và khả dụng Chủ đề; ghi bộ nhớ đệm. | Kotlin, Flow, Paging 3 | UC-001, UC-003, UC-004, UC-005, UC-006, UC-007, UC-009 |
| WallpaperRepository | APP | REPOSITORY | Danh mục và hình nền theo trang, ảnh đầy đủ theo độ phân giải. | Kotlin, Paging 3 | UC-004, UC-005, UC-007, UC-015 |
| IconSetRepository | APP | REPOSITORY | Bộ biểu tượng, chi tiết bộ, ảnh biểu tượng đầy đủ, mẫu Icon Style DIY. | Kotlin, Paging 3 | UC-004, UC-005, UC-008, UC-012, UC-015 |
| WidgetTemplateRepository | APP | REPOSITORY | Mẫu tiện ích theo danh mục và loại, tài nguyên mẫu theo kích thước. | Kotlin, Paging 3 | UC-004, UC-005, UC-009, UC-010, UC-013, UC-015 |
| WeatherRepository | APP | REPOSITORY | [Cần xác nhận] ngoài phạm vi 1.0. Lấy thời tiết theo vị trí gần đúng hoặc thành phố, giữ dữ liệu cuối kèm thời điểm cập nhật. | Kotlin | UC-005, UC-009, UC-011, UC-013 |
| AppliedItemRepository | APP | REPOSITORY | CRUD Của tôi, nhãn Used, gom theo bộ, tổng số mục. | Kotlin, Room | UC-004, UC-005, UC-006, UC-007, UC-008, UC-009, UC-010, UC-012, UC-013, UC-015, UC-016 |
| DesignRepository | APP | REPOSITORY | Lưu, ghi đè, xóa thiết kế tự tạo và dọn bản sao ảnh không còn dùng. | Kotlin, Room | UC-012, UC-013, UC-014 |
| WidgetInstanceRepository | APP | REPOSITORY | Cấu hình riêng từng tiện ích theo `appWidgetId` qua WidgetConfigStore, xóa khi chưa hoàn tất; khi tiện ích bị gỡ thì việc xóa do `AppWidgetProvider.onDeleted` gọi `WidgetConfigStore.delete`. | Kotlin, Room | UC-009, UC-010, UC-011, UC-013 |
| ApplySessionRepository | APP | REPOSITORY | Lưu tiến độ và kết quả phiên Áp dụng tất cả, phát hiện phiên chưa hoàn tất khi mở lại màn Install. | Kotlin, Room | UC-004, UC-006 |
| ResourceFileRepository | APP | REPOSITORY | Quản lý tệp tài nguyên đã tải (đệm hoặc lưu riêng), kiểm tra dung lượng, xóa tệp tải dở. | Kotlin, Room, File API | UC-004, UC-005, UC-006, UC-007, UC-008, UC-015 |
| SettingsRepository | APP | REPOSITORY | Công tắc chia sẻ dữ liệu phân tích, lựa chọn đồng ý quảng cáo, chính sách đã lưu đệm, nội dung trợ giúp. | Kotlin, DataStore, Room | UC-018, UC-019, UC-020 |
| CatalogRemoteDataSource | APP | DATA_SOURCE | Gọi REST /api/v1 cho danh mục, Chủ đề, hình nền, bộ biểu tượng, mẫu tiện ích, Icon Style, tìm kiếm; xem mục API. | Ktor Client HttpClient, kotlinx.serialization | UC-001, UC-003, UC-004, UC-005, UC-006, UC-007, UC-008, UC-009, UC-010, UC-012, UC-013, UC-015 |
| WeatherRemoteDataSource | APP | DATA_SOURCE | [Cần xác nhận] ngoài phạm vi 1.0. Gọi backend lấy dữ liệu thời tiết. | Ktor Client HttpClient, kotlinx.serialization | UC-005, UC-009, UC-011, UC-013 |
| PolicyRemoteDataSource | APP | DATA_SOURCE | Lấy chính sách quyền riêng tư và điều khoản theo ngôn ngữ. | Ktor Client HttpClient, kotlinx.serialization | UC-019 |
| ThemesPackDatabase | APP | DATA_SOURCE | Room database và các DAO: `AppliedItemDao`, `DiyDesignDao`, `WidgetInstanceDao`, `ApplySessionDao`, `CacheDao`, `ResourceFileDao`, `PolicyDocumentCacheDao`. | Room | UC-003, UC-004, UC-006, UC-009, UC-011, UC-014, UC-015, UC-016, UC-019 |
| PreferencesDataStore | APP | DATA_SOURCE | Lưu khóa cài đặt nhỏ, giữ qua nâng cấp ứng dụng. | DataStore Preferences | UC-001, UC-017, UC-019, UC-020 |
| LocalFileStore | APP | DATA_SOURCE | Đọc ghi tệp trong `filesDir` (lưu riêng) và `cacheDir` (đệm), ghi tạm rồi đổi tên nguyên tử. | Kotlin File API | UC-004, UC-007, UC-008, UC-010, UC-012, UC-013, UC-014 |
| WidgetConfigStore | APP | DATA_SOURCE | [Cần xác nhận] Đọc, ghi cấu hình `WidgetInstance` và ảnh nền tiện ích trong filesDir; `delete(appWidgetId)` được `AppWidgetProvider.onDeleted` gọi để xóa cấu hình và ảnh của tiện ích bị gỡ. | Room `WidgetInstanceDao`, Kotlin File API | UC-009, UC-010, UC-011, UC-013 |
| WallpaperSystemDataSource | APP | DATA_SOURCE | Bọc `WallpaperManager`: đích hỗ trợ, `isSetWallpaperAllowed`, đặt theo cờ FLAG_SYSTEM, FLAG_LOCK. | Android WallpaperManager | UC-004, UC-005, UC-006, UC-007, UC-015 |
| ShortcutSystemDataSource | APP | DATA_SOURCE | Bọc `ShortcutManagerCompat`: kiểm tra hỗ trợ, ghim, cập nhật lối tắt, nhận xác nhận qua PendingIntent callback. | ShortcutManagerCompat, BroadcastReceiver | UC-004, UC-005, UC-006, UC-008, UC-012, UC-015 |
| WidgetSystemDataSource | APP | DATA_SOURCE | Bọc `AppWidgetManager.requestPinAppWidget`, nhận `appWidgetId`, cập nhật tiện ích bằng `AppWidgetManager.updateAppWidget`. | AppWidgetManager, RemoteViews | UC-004, UC-005, UC-009, UC-010, UC-011, UC-013, UC-015 |
| CalendarRefreshReceiver | APP | DATA_SOURCE | BroadcastReceiver riêng (không phải AppWidgetProvider) vẽ lại tiện ích Lịch/Ngày khi sang ngày qua báo thức không chính xác `setWindow` và khi nhận TIME_SET, TIMEZONE_CHANGED, LOCALE_CHANGED; không dọn tài nguyên hay cấu hình. | BroadcastReceiver, AlarmManager.setWindow | UC-009, UC-010, UC-011, UC-013 |
| InstalledAppsDataSource | APP | DATA_SOURCE | Liệt kê ứng dụng mở được từ trình khởi chạy qua `<queries>`, kiểm tra ứng dụng còn cài. | PackageManager | UC-004, UC-008, UC-012, UC-015 |
| LocationDataSource | APP | DATA_SOURCE | [Cần xác nhận] ngoài phạm vi 1.0. Đọc trạng thái quyền mỗi lần trở lại tiền cảnh và lấy vị trí gần đúng. | LocationManager hoặc Play Services Location (cần xác nhận) | UC-002, UC-009, UC-011, UC-013, UC-019 |
| AdsDataSource | APP | DATA_SOURCE | Khởi tạo SDK quảng cáo sau khi có đồng ý, tải quảng cáo cá nhân hóa hoặc không, mở biểu mẫu đồng ý. | SDK quảng cáo, biểu mẫu đồng ý (cần xác nhận) | UC-019, UC-020 |
| AnalyticsDataSource | APP | DATA_SOURCE | Ghi sự kiện đã lọc dữ liệu cá nhân, dừng gửi ngay khi tắt công tắc. | Công cụ phân tích (cần xác nhận) | UC-001, UC-003, UC-004, UC-006, UC-007, UC-018, UC-019 |
| InAppReviewDataSource | APP | DATA_SOURCE | Mở hộp thoại đánh giá, dự phòng mở trang Google Play, mở bảng chia sẻ. | Play In-App Review, Intent ACTION_SEND | UC-018 |
| KoinAppModule | APP | DATA_SOURCE | Khai báo module Koin cho `HttpClient`, Room, DataStore, Repository, ViewModel. | Koin | UC-001 |
| CatalogController | BACKEND | CONTROLLER | Danh mục theo loại nội dung, banner Chủ đề nổi bật, từ khóa gợi ý. | NestJS Controller | UC-003, UC-007, UC-008, UC-009 |
| ThemeController | BACKEND | CONTROLLER | Danh sách Chủ đề theo danh mục, gợi ý theo phong cách, chi tiết và khả dụng, tài nguyên thành phần. | NestJS Controller | UC-001, UC-003, UC-004, UC-005, UC-006, UC-015 |
| WallpaperController | BACKEND | CONTROLLER | Danh sách hình nền theo danh mục, ảnh đầy đủ theo độ phân giải. | NestJS Controller | UC-007, UC-015 |
| IconSetController | BACKEND | CONTROLLER | Bộ biểu tượng, chi tiết bộ, ảnh biểu tượng, mẫu Icon Style. | NestJS Controller | UC-008, UC-012, UC-015 |
| WidgetTemplateController | BACKEND | CONTROLLER | Mẫu tiện ích theo danh mục hoặc loại, tài nguyên mẫu. | NestJS Controller | UC-009, UC-010, UC-013, UC-015 |
| SearchController | BACKEND | CONTROLLER | Tìm kiếm chia nhóm Themes, Icon, Widget và danh sách đầy đủ theo nhóm. | NestJS Controller | UC-003 |
| WeatherController | BACKEND | CONTROLLER | [Cần xác nhận] ngoài phạm vi 1.0. Trả thời tiết theo tọa độ gần đúng hoặc thành phố, đơn vị C hoặc F. | NestJS Controller | UC-005, UC-009, UC-011, UC-013 |
| PolicyController | BACKEND | CONTROLLER | Trả chính sách quyền riêng tư và điều khoản theo ngôn ngữ. | NestJS Controller | UC-019 |
| CatalogService | BACKEND | SERVICE | Lọc nội dung đã xuất bản, đã xác nhận quyền, bản dịch theo ngôn ngữ, dự phòng tiếng Anh. | NestJS Service | UC-003, UC-007, UC-008, UC-009 |
| ThemeService | BACKEND | SERVICE | Chỉ trả Chủ đề có ít nhất 1 hình nền, 1 bộ biểu tượng, 1 tiện ích; tính khả dụng và kích thước tài nguyên. | NestJS Service | UC-001, UC-003, UC-004, UC-005, UC-006 |
| ContentService | BACKEND | SERVICE | Hình nền, bộ biểu tượng, mẫu tiện ích, Icon Style; phân trang và URL CDN. | NestJS Service | UC-007, UC-008, UC-009, UC-010, UC-012, UC-013, UC-015 |
| SearchService | BACKEND | SERVICE | Tìm theo tên đã dịch bằng chỉ mục FULLTEXT MySQL, trả từ khóa gợi ý. | NestJS Service, MySQL FULLTEXT | UC-003 |
| WeatherService | BACKEND | SERVICE | [Cần xác nhận] ngoài phạm vi 1.0. Làm tròn tọa độ, đọc `WeatherCache`, gọi nhà cung cấp khi hết hạn, báo không tìm thấy thành phố. | NestJS Service, HttpModule | UC-005, UC-009, UC-011, UC-013 |
| PolicyService | BACKEND | SERVICE | Chọn bản chính sách theo ngôn ngữ, thiếu thì dùng tiếng Anh. | NestJS Service | UC-019 |
| CatalogModule | BACKEND | MODULE | Gom CatalogController, ThemeController, WallpaperController, IconSetController, WidgetTemplateController, SearchController và service liên quan. | NestJS Module | UC-001, UC-003, UC-004, UC-005, UC-007, UC-008, UC-009, UC-012, UC-013 |
| WeatherModule | BACKEND | MODULE | [Cần xác nhận] ngoài phạm vi 1.0. Gom WeatherController, WeatherService, cấu hình khóa nhà cung cấp. | NestJS Module | UC-009, UC-011, UC-013 |
| PolicyModule | BACKEND | MODULE | Gom PolicyController, PolicyService. | NestJS Module | UC-019 |
| PrismaModule | BACKEND | MODULE | Cung cấp `PrismaService` dùng chung, quản lý kết nối MySQL. | NestJS Module, Prisma | UC-003, UC-019 |
| PrismaService | BACKEND | REPOSITORY | Truy vấn các model Prisma: Category, Theme, ThemeComponent, Wallpaper, IconSet, Icon, WidgetTemplate, IconStyle, ContentTranslation, SearchKeyword, PolicyDocument, WeatherCache. | Prisma Client | UC-001, UC-003, UC-004, UC-007, UC-008, UC-009, UC-013, UC-019 |
| AppThrottlerGuard | BACKEND | GUARD | [Cần xác nhận] Giới hạn tần suất theo IP, đặc biệt cho thời tiết và tìm kiếm. | @nestjs/throttler | UC-003, UC-009 |

## 6. Dữ liệu

### Dữ liệu App

Lưu trữ: Room (SQLite) `ThemesPackDatabase` trên thiết bị, migration có kiểm thử để nâng cấp không mất dữ liệu. - DataStore Preferences (không phải bảng Room): `languageCode`, `onboardingState`, `selectedStyle`, `lastOpenedAt`, `adConsent`, `analyticsEnabled`, `swipeHintShown`. - Tệp: `filesDir` cho ảnh lưu

*ERD ứng dụng (Room)*

```mermaid
erDiagram
  ApplySession ||--o{ ApplySessionItem : contains
  DiyDesign ||--o{ WidgetInstance : sources
  DiyDesign ||--o{ AppliedItem : origin
  WidgetInstance ||--o{ AppliedItem : records
  CachedCategory ||--o{ CachedContent : groups
  AppliedItem {
    string id PK
    string itemType
    string contentId
    string dedupeKey
    string sourceType
    string sourceName
    string applyMode
    string wallpaperTarget
    string iconSetId
    string iconSetName
    string targetPackage
    string shortcutId
    string designId FK
    int widgetInstanceId FK
    string previewPath
    string localImagePath
    datetime appliedAt
  }
  DiyDesign {
    string id PK
    string designType
    string configJson
    string photoPath
    string previewPath
    datetime createdAt
    datetime savedAt
  }
  WidgetInstance {
    int appWidgetId PK
    string status
    string templateId
    string widgetType
    string sizeCode
    string designId FK
    string configJson
    string photoPath
    string city
    boolean useCoarseLocation
    string tempUnit
    string lastWeatherJson
    datetime weatherUpdatedAt
    datetime updatedAt
  }
  ApplySession {
    string id PK
    string themeId
    string themeName
    string wallpaperTarget
    string status
    string currentStep
    datetime startedAt
    datetime finishedAt
  }
  ApplySessionItem {
    string id PK
    string sessionId FK
    string componentType
    string contentId
    string targetPackage
    string status
    string failureReason
    datetime updatedAt
  }
  CachedCategory {
    string categoryKey PK
    string categoryId
    string contentType
    string languageCode
    string name
    int sortOrder
    datetime cachedAt
  }
  CachedContent {
    string contentKey PK
    string categoryKey FK
    string contentId
    string contentType
    string name
    string thumbnailUrl
    boolean isFeatured
    int page
    int position
    datetime cachedAt
  }
  ResourceFile {
    string id PK
    string contentType
    string contentId
    string variant
    string localPath
    int sizeBytes
    boolean isPersistent
    boolean isComplete
    datetime createdAt
  }
  PolicyDocumentCache {
    string id PK
    string docType
    string languageCode
    string version
    string content
    datetime fetchedAt
  }
```

#### AppliedItem

Mục Của tôi: một hình nền, một lối tắt hoặc một tiện ích đã áp dụng thành công.

| Tên | Kiểu | Bắt buộc | Khóa | Tham chiếu | Mô tả |
| --- | --- | --- | --- | --- | --- |
| id | string | Có | PK |  | Mã mục duy nhất trong Của tôi. |
| itemType | string | Có |  |  | WALLPAPER, ICON hoặc WIDGET. |
| contentId | string | Có |  |  | Mã nội dung (hình nền, biểu tượng, mẫu tiện ích hoặc thiết kế) để áp dụng lại. |
| dedupeKey | string | Có |  |  | [Cần xác nhận] Khóa UNIQUE chống trùng: loại + mã nội dung + đích (đích hình nền, gói ứng dụng đích hoặc appWidgetId). [Cần xác nhận] |
| sourceType | string | Có |  |  | Nguồn: THEME, LIBRARY hoặc DIY. |
| sourceName | string | Không |  |  | Tên Chủ đề hoặc tên thư viện hiển thị trong chi tiết mục. |
| applyMode | string | Có |  |  | Cách áp dụng: APPLY_ALL hoặc SINGLE. |
| wallpaperTarget | string | Không |  |  | Đích hình nền thực tế: HOME, LOCK, BOTH; chỉ cho itemType WALLPAPER. |
| iconSetId | string | Không |  |  | Mã bộ biểu tượng nguồn để gom thẻ bộ ở tab Icons; với DIY là mã thiết kế. |
| iconSetName | string | Không |  |  | Tên bộ (Name of set) hiển thị trên thẻ bộ. |
| targetPackage | string | Không |  |  | Mã gói ứng dụng đích của lối tắt. |
| shortcutId | string | Không |  |  | [Cần xác nhận] Mã lối tắt đã ghim để cập nhật biểu tượng và tên khi áp dụng lại. [Cần xác nhận] |
| designId | string | Không | FK | DiyDesign.id | Thiết kế gốc khi nguồn là Tự thiết kế; xóa mục không xóa thiết kế. |
| widgetInstanceId | int | Không | FK | WidgetInstance.appWidgetId | [Cần xác nhận] Tiện ích cụ thể đã thêm; xóa mục không xóa cấu hình tiện ích. [Cần xác nhận] |
| previewPath | string | Không |  |  | Ảnh thu nhỏ để hiển thị danh sách Của tôi. |
| localImagePath | string | Không |  |  | Ảnh biểu tượng lưu riêng trong filesDir, không nằm trong bộ nhớ đệm. |
| appliedAt | datetime | Có |  |  | Thời điểm áp dụng gần nhất; dùng sắp xếp và tính nhãn Used. |

#### DiyDesign

Thiết kế Biểu tượng hoặc Tiện ích tự tạo trong My Theme, kể cả chưa áp dụng.

| Tên | Kiểu | Bắt buộc | Khóa | Tham chiếu | Mô tả |
| --- | --- | --- | --- | --- | --- |
| id | string | Có | PK |  | Mã thiết kế. |
| designType | string | Có |  |  | ICON hoặc WIDGET. |
| configJson | string | Có |  |  | Cấu hình đã lưu: kiểu, màu ký hiệu, cỡ, nền màu, viền, chữ, phông chữ; với tiện ích là loại, mẫu, nền, phông, màu chữ, kích thước. |
| photoPath | string | Không |  |  | Bản sao ảnh nền đã thu nhỏ trong vùng lưu trữ riêng. |
| previewPath | string | Có |  |  | Ảnh xem trước thu nhỏ cho danh sách My Theme. |
| createdAt | datetime | Có |  |  | [Cần xác nhận] Thời điểm tạo lần đầu. [Cần xác nhận] |
| savedAt | datetime | Có |  |  | Thời điểm lưu gần nhất, sắp xếp mới nhất trước. |

#### WidgetInstance

Cấu hình riêng của một tiện ích trên màn hình chính, độc lập với mẫu, thiết kế và Của tôi.

| Tên | Kiểu | Bắt buộc | Khóa | Tham chiếu | Mô tả |
| --- | --- | --- | --- | --- | --- |
| appWidgetId | int | Có | PK |  | [Cần xác nhận] Mã tiện ích hệ thống cấp; bản ghi chờ dùng mã tạm âm đến khi nhận xác nhận. [Cần xác nhận] |
| status | string | Có |  |  | [Cần xác nhận] PENDING (đã chuẩn bị, chờ xác nhận) hoặc ACTIVE. [Cần xác nhận] |
| templateId | string | Không |  |  | Mã mẫu tiện ích nguồn; rỗng với tiện ích Ảnh tải lên. |
| widgetType | string | Có |  |  | CLOCK, CALENDAR, WEATHER, BATTERY, PHOTO. |
| sizeCode | string | Có |  |  | SMALL_2X2, MEDIUM_4X2, LARGE_4X4. |
| designId | string | Không | FK | DiyDesign.id | Thiết kế gốc nếu tạo từ Tự thiết kế; sửa thiết kế không đổi tiện ích. |
| configJson | string | Có |  |  | Nền, phông chữ, màu chữ, vùng cắt, tài nguyên mẫu đã chép. |
| photoPath | string | Không |  |  | Bản sao ảnh riêng của tiện ích; vẫn dùng khi ảnh gốc bị xóa. |
| city | string | Không |  |  | Thành phố nhập thủ công cho tiện ích thời tiết. |
| useCoarseLocation | boolean | Có |  |  | Dùng vị trí gần đúng thay vì thành phố. |
| tempUnit | string | Không |  |  | C hoặc F. |
| lastWeatherJson | string | Không |  |  | Dữ liệu thời tiết cuối (địa điểm, nhiệt độ, tình trạng) để hiển thị khi không cập nhật được. |
| weatherUpdatedAt | datetime | Không |  |  | Thời điểm cập nhật thời tiết hiển thị trên tiện ích. |
| updatedAt | datetime | Có |  |  | [Cần xác nhận] Thời điểm sửa cấu hình gần nhất. [Cần xác nhận] |

#### ApplySession

Phiên Áp dụng tất cả của một Chủ đề, giữ tiến độ khi vào nền và phát hiện lần áp dụng chưa hoàn tất.

| Tên | Kiểu | Bắt buộc | Khóa | Tham chiếu | Mô tả |
| --- | --- | --- | --- | --- | --- |
| id | string | Có | PK |  | [Cần xác nhận] Mã phiên. [Cần xác nhận] |
| themeId | string | Có |  |  | Mã Chủ đề đang áp dụng. |
| themeName | string | Có |  |  | Tên Chủ đề để ghi vào Của tôi. |
| wallpaperTarget | string | Không |  |  | Đích hình nền chọn ở bảng tóm tắt. |
| status | string | Có |  |  | RUNNING, STOPPED, INTERRUPTED, SUCCESS, PARTIAL, FAILED, ALL_SKIPPED. |
| currentStep | string | Không |  |  | Bước đang chạy: WALLPAPER, ICON, WIDGET. |
| startedAt | datetime | Có |  |  | Thời điểm nhấn Bắt đầu, dùng cho sự kiện phân tích. |
| finishedAt | datetime | Không |  |  | Thời điểm kết thúc. |

#### ApplySessionItem

Từng mục trong phiên (hình nền theo đích, từng lối tắt, từng tiện ích) và kết quả của mục.

| Tên | Kiểu | Bắt buộc | Khóa | Tham chiếu | Mô tả |
| --- | --- | --- | --- | --- | --- |
| id | string | Có | PK |  | [Cần xác nhận] Mã mục phiên. [Cần xác nhận] |
| sessionId | string | Có | FK | ApplySession.id | Phiên chứa mục. |
| componentType | string | Có |  |  | WALLPAPER, ICON, WIDGET. |
| contentId | string | Có |  |  | Mã hình nền, biểu tượng hoặc mẫu tiện ích. |
| targetPackage | string | Không |  |  | Ứng dụng đích của lối tắt hoặc đích hình nền. |
| status | string | Có |  |  | PENDING, AWAITING_CONFIRM, SUCCEEDED, FAILED, INCOMPLETE, SKIPPED, UNAVAILABLE. |
| failureReason | string | Không |  |  | Lý do ngắn: hết thời gian chờ, mất mạng, không đủ dung lượng, không hỗ trợ, ứng dụng bị gỡ. |
| updatedAt | datetime | Có |  |  | [Cần xác nhận] Thời điểm đổi trạng thái gần nhất. [Cần xác nhận] |

#### CachedCategory

Bộ nhớ đệm danh mục của Chủ đề, Hình nền, Biểu tượng, Tiện ích theo ngôn ngữ.

| Tên | Kiểu | Bắt buộc | Khóa | Tham chiếu | Mô tả |
| --- | --- | --- | --- | --- | --- |
| categoryKey | string | Có | PK |  | [Cần xác nhận] Khóa ghép loại nội dung + mã danh mục + ngôn ngữ. [Cần xác nhận] |
| categoryId | string | Có |  |  | Mã danh mục máy chủ trả. |
| contentType | string | Có |  |  | THEME, WALLPAPER, ICON_SET, WIDGET. |
| languageCode | string | Có |  |  | Ngôn ngữ giao diện của bản dịch tên. |
| name | string | Có |  |  | Tên danh mục. |
| sortOrder | int | Có |  |  | Thứ tự hiển thị tab. |
| cachedAt | datetime | Có |  |  | [Cần xác nhận] Thời điểm lưu đệm. [Cần xác nhận] |

#### CachedContent

Bộ nhớ đệm danh sách gần nhất (Chủ đề, banner, hình nền, bộ biểu tượng, mẫu tiện ích) để hiển thị khi ngoại tuyến.

| Tên | Kiểu | Bắt buộc | Khóa | Tham chiếu | Mô tả |
| --- | --- | --- | --- | --- | --- |
| contentKey | string | Có | PK |  | [Cần xác nhận] Khóa ghép categoryKey + mã nội dung. [Cần xác nhận] |
| categoryKey | string | Có | FK | CachedCategory.categoryKey | Danh mục chứa nội dung; làm mới thì thay bản đệm của danh mục. |
| contentId | string | Có |  |  | Mã nội dung. |
| contentType | string | Có |  |  | THEME, WALLPAPER, ICON_SET, WIDGET. |
| name | string | Có |  |  | Tên hiển thị. |
| thumbnailUrl | string | Có |  |  | Ảnh thu nhỏ; lưới chỉ dùng ảnh này. |
| isFeatured | boolean | Có |  |  | Chủ đề nổi bật cho banner. |
| page | int | Có |  |  | Trang đã tải. |
| position | int | Có |  |  | [Cần xác nhận] Thứ tự trong danh mục. [Cần xác nhận] |
| cachedAt | datetime | Có |  |  | [Cần xác nhận] Thời điểm lưu đệm. [Cần xác nhận] |

#### ResourceFile

Tệp tài nguyên đã tải: ảnh đầy đủ, ảnh biểu tượng, gói mẫu tiện ích; phân biệt đệm và lưu riêng.

| Tên | Kiểu | Bắt buộc | Khóa | Tham chiếu | Mô tả |
| --- | --- | --- | --- | --- | --- |
| id | string | Có | PK |  | [Cần xác nhận] Mã tệp. [Cần xác nhận] |
| contentType | string | Có |  |  | WALLPAPER, ICON, WIDGET_TEMPLATE, ICON_STYLE. |
| contentId | string | Có |  |  | Mã nội dung của tài nguyên. |
| variant | string | Có |  |  | [Cần xác nhận] Biến thể: FULL, độ phân giải, kích thước tiện ích. [Cần xác nhận] |
| localPath | string | Có |  |  | Đường dẫn trong cacheDir hoặc filesDir. |
| sizeBytes | int | Có |  |  | Dung lượng để kiểm tra bộ nhớ trống. |
| isPersistent | boolean | Có |  |  | Đúng với ảnh lưu riêng cho lối tắt và tiện ích, không bị dọn đệm. |
| isComplete | boolean | Có |  |  | Sai khi tải dở; bị xóa khi luồng dừng bất thường. |
| createdAt | datetime | Có |  |  | [Cần xác nhận] Thời điểm tải. [Cần xác nhận] |

#### PolicyDocumentCache

Bản chính sách quyền riêng tư và điều khoản đã tải lần đầu, các lần sau đọc từ đây.

| Tên | Kiểu | Bắt buộc | Khóa | Tham chiếu | Mô tả |
| --- | --- | --- | --- | --- | --- |
| id | string | Có | PK |  | [Cần xác nhận] Khóa ghép docType + languageCode. [Cần xác nhận] |
| docType | string | Có |  |  | PRIVACY hoặc TERMS. |
| languageCode | string | Có |  |  | Ngôn ngữ bản chính sách. |
| version | string | Có |  |  | [Cần xác nhận] Phiên bản chính sách. [Cần xác nhận] |
| content | string | Có |  |  | Nội dung chính sách. |
| fetchedAt | datetime | Có |  |  | [Cần xác nhận] Thời điểm tải. [Cần xác nhận] |

### Dữ liệu Backend

Lưu trữ: MySQL 8 (InnoDB, utf8mb4) quản lý bằng Prisma schema và migration. - Ảnh và gói tài nguyên nằm trên kho lưu trữ đối tượng, bảng chỉ lưu URL CDN và dung lượng. - Nội dung nạp bằng script seed (không có công cụ quản trị trong Phiên bản 1.0).

*ERD backend (MySQL)*

```mermaid
erDiagram
  Category ||--o{ Theme : groups
  Category ||--o{ Wallpaper : groups
  Category ||--o{ IconSet : groups
  Category ||--o{ WidgetTemplate : groups
  Theme ||--o{ ThemeComponent : includes
  Wallpaper ||--o{ ThemeComponent : used_in
  IconSet ||--o{ ThemeComponent : used_in
  WidgetTemplate ||--o{ ThemeComponent : used_in
  IconSet ||--o{ Icon : contains
  Category {
    string id PK
    string contentType
    string slug
    int sortOrder
    boolean isActive
    datetime updatedAt
  }
  Theme {
    string id PK
    string categoryId FK
    string styleTag
    string defaultName
    string thumbnailUrl
    string previewUrl
    boolean isFeatured
    boolean licenseConfirmed
    string status
    datetime publishedAt
    datetime updatedAt
  }
  ThemeComponent {
    string id PK
    string themeId FK
    string componentType
    string wallpaperId FK
    string iconSetId FK
    string widgetTemplateId FK
    string defaultWidgetSize
    int sortOrder
  }
  Wallpaper {
    string id PK
    string categoryId FK
    string thumbnailUrl
    string fullImageUrl
    int width
    int height
    int fileSizeBytes
    boolean licenseConfirmed
    string status
    int sortOrder
  }
  IconSet {
    string id PK
    string categoryId FK
    string defaultName
    string previewUrl
    boolean licenseConfirmed
    string status
    int sortOrder
  }
  Icon {
    string id PK
    string iconSetId FK
    string thumbnailUrl
    string fullImageUrl
    string suggestedPackage
    int fileSizeBytes
    int sortOrder
  }
  WidgetTemplate {
    string id PK
    string categoryId FK
    string widgetType
    string defaultName
    string thumbnailUrl
    string supportedSizes
    boolean supportsPhotoBackground
    boolean isDiyBase
    string resourceBundleUrl
    int resourceSizeBytes
    boolean licenseConfirmed
    string status
  }
  IconStyle {
    string id PK
    string imageUrl
    int sortOrder
    string status
  }
  ContentTranslation {
    string id PK
    string contentType
    string contentId
    string languageCode
    string name
  }
  SearchKeyword {
    string id PK
    string languageCode
    string keyword
    int sortOrder
  }
  PolicyDocument {
    string id PK
    string docType
    string languageCode
    string version
    string content
    datetime updatedAt
  }
  WeatherCache {
    string id PK
    string locationKey
    string unit
    string payload
    datetime fetchedAt
    datetime expiresAt
  }
```

#### Category

Danh mục cho Chủ đề, Hình nền, Bộ biểu tượng, Mẫu tiện ích; tên dịch trong ContentTranslation.

| Tên | Kiểu | Bắt buộc | Khóa | Tham chiếu | Mô tả |
| --- | --- | --- | --- | --- | --- |
| id | string | Có | PK |  | Mã danh mục. |
| contentType | string | Có |  |  | THEME, WALLPAPER, ICON_SET, WIDGET. |
| slug | string | Có |  |  | [Cần xác nhận] Mã đọc được, dùng cho danh mục tất cả. [Cần xác nhận] |
| sortOrder | int | Có |  |  | Thứ tự tab. |
| isActive | boolean | Có |  |  | Chỉ danh mục bật mới được trả. |
| updatedAt | datetime | Có |  |  | [Cần xác nhận] Thời điểm cập nhật. [Cần xác nhận] |

#### Theme

Chủ đề đã phát hành, chỉ trả khi đủ ba thành phần và đã xác nhận quyền sử dụng.

| Tên | Kiểu | Bắt buộc | Khóa | Tham chiếu | Mô tả |
| --- | --- | --- | --- | --- | --- |
| id | string | Có | PK |  | Mã Chủ đề. |
| categoryId | string | Có | FK | Category.id | Danh mục chứa Chủ đề. |
| styleTag | string | Có |  |  | Phong cách để gợi ý OB 3: CHRISTMAS, NEW_YEAR, IOS_STYLE, ANIME, CUTE, MINIMAL. |
| defaultName | string | Có |  |  | Tên tiếng Anh dự phòng. |
| thumbnailUrl | string | Có |  |  | Ảnh thu nhỏ cho lưới. |
| previewUrl | string | Có |  |  | Ảnh xem trước lớn cho thẻ vuốt và banner. |
| isFeatured | boolean | Có |  |  | Hiển thị trong banner Chủ đề nổi bật và Top Themes For You. |
| licenseConfirmed | boolean | Có |  |  | Chỉ hiển thị nội dung đã xác nhận quyền sử dụng. |
| status | string | Có |  |  | DRAFT, PUBLISHED, REMOVED; REMOVED làm thành phần Không khả dụng. |
| publishedAt | datetime | Không |  |  | [Cần xác nhận] Thời điểm phát hành, dùng sắp xếp. [Cần xác nhận] |
| updatedAt | datetime | Có |  |  | [Cần xác nhận] Thời điểm cập nhật. [Cần xác nhận] |

#### ThemeComponent

Liên kết Chủ đề với hình nền, bộ biểu tượng, mẫu tiện ích và kích thước mặc định của tiện ích.

| Tên | Kiểu | Bắt buộc | Khóa | Tham chiếu | Mô tả |
| --- | --- | --- | --- | --- | --- |
| id | string | Có | PK |  | [Cần xác nhận] Mã liên kết. [Cần xác nhận] |
| themeId | string | Có | FK | Theme.id | Chủ đề chứa thành phần. |
| componentType | string | Có |  |  | WALLPAPER, ICON_SET, WIDGET. |
| wallpaperId | string | Không | FK | Wallpaper.id | Hình nền khi componentType là WALLPAPER. |
| iconSetId | string | Không | FK | IconSet.id | Bộ biểu tượng khi componentType là ICON_SET. |
| widgetTemplateId | string | Không | FK | WidgetTemplate.id | Mẫu tiện ích khi componentType là WIDGET. |
| defaultWidgetSize | string | Không |  |  | Kích thước mặc định do Chủ đề khai báo cho luồng Áp dụng tất cả. |
| sortOrder | int | Có |  |  | [Cần xác nhận] Thứ tự trong tab Install. [Cần xác nhận] |

#### Wallpaper

Hình nền tĩnh trong thư viện độc lập hoặc thuộc Chủ đề.

| Tên | Kiểu | Bắt buộc | Khóa | Tham chiếu | Mô tả |
| --- | --- | --- | --- | --- | --- |
| id | string | Có | PK |  | Mã hình nền. |
| categoryId | string | Không | FK | Category.id | Danh mục thư viện; rỗng nếu chỉ thuộc Chủ đề. |
| thumbnailUrl | string | Có |  |  | Ảnh thu nhỏ cho lưới. |
| fullImageUrl | string | Có |  |  | Ảnh đầy đủ, chỉ lấy khi xem trước hoặc áp dụng. |
| width | int | Có |  |  | [Cần xác nhận] Chiều rộng gốc để chọn biến thể theo độ phân giải. [Cần xác nhận] |
| height | int | Có |  |  | [Cần xác nhận] Chiều cao gốc. [Cần xác nhận] |
| fileSizeBytes | int | Có |  |  | Dung lượng để kiểm tra bộ nhớ trống trước khi tải. |
| licenseConfirmed | boolean | Có |  |  | Đã xác nhận quyền sử dụng. |
| status | string | Có |  |  | PUBLISHED hoặc REMOVED. |
| sortOrder | int | Có |  |  | [Cần xác nhận] Thứ tự trong danh mục. [Cần xác nhận] |

#### IconSet

Bộ biểu tượng trong thư viện hoặc thuộc Chủ đề.

| Tên | Kiểu | Bắt buộc | Khóa | Tham chiếu | Mô tả |
| --- | --- | --- | --- | --- | --- |
| id | string | Có | PK |  | Mã bộ, cũng là mã bộ nguồn để gom thẻ ở Của tôi. |
| categoryId | string | Không | FK | Category.id | Danh mục thư viện. |
| defaultName | string | Có |  |  | Name of set mặc định. |
| previewUrl | string | Có |  |  | Ảnh 6 biểu tượng mẫu. |
| licenseConfirmed | boolean | Có |  |  | Đã xác nhận quyền sử dụng. |
| status | string | Có |  |  | PUBLISHED hoặc REMOVED. |
| sortOrder | int | Có |  |  | [Cần xác nhận] Thứ tự hiển thị. [Cần xác nhận] |

#### Icon

Biểu tượng trong bộ kèm mã gói ứng dụng gợi ý để tự ghép.

| Tên | Kiểu | Bắt buộc | Khóa | Tham chiếu | Mô tả |
| --- | --- | --- | --- | --- | --- |
| id | string | Có | PK |  | Mã biểu tượng. |
| iconSetId | string | Có | FK | IconSet.id | Bộ chứa biểu tượng. |
| thumbnailUrl | string | Có |  |  | Ảnh thu nhỏ trong Selected Icons và popup Icon Set. |
| fullImageUrl | string | Có |  |  | Ảnh đầy đủ để tạo lối tắt. |
| suggestedPackage | string | Không |  |  | Mã gói ứng dụng gợi ý ghép. |
| fileSizeBytes | int | Có |  |  | [Cần xác nhận] Dung lượng ảnh đầy đủ. [Cần xác nhận] |
| sortOrder | int | Có |  |  | [Cần xác nhận] Thứ tự dòng. [Cần xác nhận] |

#### WidgetTemplate

Mẫu tiện ích trong thư viện, Chủ đề hoặc làm mẫu cho Tự thiết kế.

| Tên | Kiểu | Bắt buộc | Khóa | Tham chiếu | Mô tả |
| --- | --- | --- | --- | --- | --- |
| id | string | Có | PK |  | Mã mẫu. |
| categoryId | string | Không | FK | Category.id | Danh mục thư viện. |
| widgetType | string | Có |  |  | CLOCK, CALENDAR, WEATHER, BATTERY, PHOTO. |
| defaultName | string | Có |  |  | Tên mẫu. |
| thumbnailUrl | string | Có |  |  | Ảnh thu nhỏ cho lưới. |
| supportedSizes | string | Có |  |  | Danh sách kích thước hỗ trợ (JSON): SMALL_2X2, MEDIUM_4X2, LARGE_4X4. |
| supportsPhotoBackground | boolean | Có |  |  | Mẫu cho phép đổi nền bằng ảnh. |
| isDiyBase | boolean | Có |  |  | [Cần xác nhận] Mẫu dùng trong trình Tự thiết kế Tiện ích. [Cần xác nhận] |
| resourceBundleUrl | string | Có |  |  | Gói tài nguyên: ảnh nền, phông chữ, bố cục theo kích thước. |
| resourceSizeBytes | int | Có |  |  | Dung lượng tài nguyên để kiểm tra bộ nhớ trống. |
| licenseConfirmed | boolean | Có |  |  | Đã xác nhận quyền sử dụng, kể cả giấy phép phông chữ. |
| status | string | Có |  |  | PUBLISHED hoặc REMOVED. |

#### IconStyle

Mẫu kiểu ký hiệu cho DIY Icons.

| Tên | Kiểu | Bắt buộc | Khóa | Tham chiếu | Mô tả |
| --- | --- | --- | --- | --- | --- |
| id | string | Có | PK |  | Mã kiểu. |
| imageUrl | string | Có |  |  | Ảnh ký hiệu (vector hoặc PNG). |
| sortOrder | int | Có |  |  | [Cần xác nhận] Thứ tự trong dãy Icon Style. [Cần xác nhận] |
| status | string | Có |  |  | [Cần xác nhận] PUBLISHED hoặc REMOVED. [Cần xác nhận] |

#### ContentTranslation

Bản dịch tên cho danh mục, Chủ đề, bộ biểu tượng, mẫu tiện ích theo 11 ngôn ngữ.

| Tên | Kiểu | Bắt buộc | Khóa | Tham chiếu | Mô tả |
| --- | --- | --- | --- | --- | --- |
| id | string | Có | PK |  | [Cần xác nhận] Mã bản dịch. [Cần xác nhận] |
| contentType | string | Có |  |  | [Cần xác nhận] Loại bản ghi được dịch (liên kết đa hình, không có FK). [Cần xác nhận] |
| contentId | string | Có |  |  | Mã bản ghi được dịch. |
| languageCode | string | Có |  |  | Mã ngôn ngữ giao diện; thiếu bản dịch thì dùng tiếng Anh. |
| name | string | Có |  |  | Tên đã dịch, có chỉ mục FULLTEXT cho tìm kiếm. |

#### SearchKeyword

Từ khóa gợi ý trên màn Search.

| Tên | Kiểu | Bắt buộc | Khóa | Tham chiếu | Mô tả |
| --- | --- | --- | --- | --- | --- |
| id | string | Có | PK |  | [Cần xác nhận] Mã từ khóa. [Cần xác nhận] |
| languageCode | string | Có |  |  | Ngôn ngữ của gợi ý. |
| keyword | string | Có |  |  | Từ khóa, ví dụ Cute Blue, Fresh, BTS. |
| sortOrder | int | Có |  |  | [Cần xác nhận] Thứ tự chip. [Cần xác nhận] |

#### PolicyDocument

Chính sách quyền riêng tư và điều khoản sử dụng theo ngôn ngữ.

| Tên | Kiểu | Bắt buộc | Khóa | Tham chiếu | Mô tả |
| --- | --- | --- | --- | --- | --- |
| id | string | Có | PK |  | [Cần xác nhận] Mã tài liệu. [Cần xác nhận] |
| docType | string | Có |  |  | PRIVACY hoặc TERMS. |
| languageCode | string | Có |  |  | Ngôn ngữ; thiếu thì dùng tiếng Anh. |
| version | string | Có |  |  | [Cần xác nhận] Phiên bản tài liệu. [Cần xác nhận] |
| content | string | Có |  |  | Nội dung (Markdown hoặc HTML tĩnh, cần xác nhận định dạng). |
| updatedAt | datetime | Có |  |  | [Cần xác nhận] Thời điểm cập nhật. [Cần xác nhận] |

#### WeatherCache

[Cần xác nhận] ngoài phạm vi 1.0. Bộ nhớ đệm phản hồi thời tiết theo vị trí làm tròn hoặc thành phố để giảm chi phí nhà cung cấp.

| Tên | Kiểu | Bắt buộc | Khóa | Tham chiếu | Mô tả |
| --- | --- | --- | --- | --- | --- |
| id | string | Có | PK |  | [Cần xác nhận] Mã bản ghi. [Cần xác nhận] |
| locationKey | string | Có |  |  | [Cần xác nhận] Tọa độ làm tròn hoặc tên thành phố chuẩn hóa; không lưu định danh thiết bị. [Cần xác nhận] |
| unit | string | Có |  |  | C hoặc F. |
| payload | string | Có |  |  | Địa điểm, nhiệt độ, tình trạng thời tiết, thời điểm cập nhật. |
| fetchedAt | datetime | Có |  |  | Thời điểm cập nhật từ nhà cung cấp. |
| expiresAt | datetime | Có |  |  | [Cần xác nhận] Hết hạn đệm, giả định 30 phút. [Cần xác nhận] |

## 7. API

| Method | Path | operationId | Mô tả | Xác thực | Use case |
| --- | --- | --- | --- | --- | --- |
| GET | `/api/v1/themes/recommendations` | getThemeRecommendations | Lấy danh sách Chủ đề gợi ý theo phong cách đã chọn ở OB 2 để hiển thị carousel tại OB 3. `CatalogRemoteDataSource` gọi qua Ktor Client; `ThemeController` → `ThemeService` → `PrismaService` lọc bảng `Theme` theo `styleTag`, chỉ lấy Chủ đề có `status` đã phát hành và `licenseConfirmed` = true, tên lấy từ `ContentTranslation`. | Không | UC-001, UC-007, UC-009, UC-010 |
| GET | `/api/v1/catalog/home` | getHomeCatalog | Lấy danh sách danh mục (tab Category) và Chủ đề nổi bật cho banner Home. `CatalogController` → `CatalogService` đọc `Category` (`isActive` = true, sắp theo `sortOrder`) và `Theme` có `isFeatured` = true. App lưu kết quả vào `CachedCategory`/`CachedContent` để dùng khi ngoại tuyến. Ghi chú chéo cho phía app: app gọi bằng Ktor Client + kotlinx.serialization qua `CatalogRemoteDataSource`, DI bằng Koin; AndroidManifest khai báo `<uses-feature android:required="false" />` cho android.hardware.screen.portrait, android.hardware.screen.landscape, android.hardware.wifi, android.hardware.camera, android.hardware.camera.autofocus. | Không | UC-003 |
| GET | `/api/v1/themes` | listThemes | Lấy danh sách Chủ đề theo danh mục, phân trang, cho lưới Home và màn Name of category (thẻ vuốt). `ThemeService` chỉ trả Chủ đề đã phát hành, `licenseConfirmed` = true và có đủ ít nhất 1 Hình nền, 1 bộ Biểu tượng, 1 Tiện ích trong `ThemeComponent`; chỉ trả ảnh thu nhỏ. | Không | UC-003 |
| GET | `/api/v1/search/suggestions` | getSearchSuggestions | Lấy gợi ý từ khóa (bảng `SearchKeyword`) và nội dung nổi bật theo ba nhóm Themes, Icon, Widget cho màn Search khi ô nhập trống. `SearchController` → `SearchService`. | Không | UC-003 |
| GET | `/api/v1/search` | searchContent | Tìm kiếm nội dung theo từ khóa, trả kết quả chia ba nhóm Themes, Icon, Widget (mỗi nhóm giới hạn số phần tử, kèm cờ còn thêm). App bỏ khoảng trắng hai đầu và không gửi khi từ khóa rỗng; backend kiểm tra lại. | Không | UC-003 |
| GET | `/api/v1/search/groups/{contentType}` | searchContentByGroup | Lấy danh sách đầy đủ kết quả tìm kiếm của riêng một nhóm (Themes, Icon hoặc Widget) theo từ khóa đang tìm, phân trang để tải thêm khi cuộn tới cuối (mũi tên xem thêm). | Không | UC-003 |
| GET | `/api/v1/themes/{id}` | getThemeDetail | Lấy chi tiết Chủ đề cho màn Install và kiểm tra khả dụng phía máy chủ của Hình nền, Biểu tượng, Tiện ích (gỡ khỏi máy chủ, chưa xác nhận quyền sử dụng), kèm danh sách biểu tượng, mẫu tiện ích, kích thước tài nguyên và kích thước tiện ích mặc định. App gọi khi mở màn Install và khi nhấn Bắt đầu; khả dụng phía thiết bị (trình khởi chạy, ứng dụng khớp, dung lượng) do `CheckAvailabilityUseCase` tự tính. | Không | UC-004, UC-005 |
| GET | `/api/v1/themes/{id}/resources` | getThemeComponentResources | Lấy đường dẫn tải tài nguyên của đúng một thành phần (ảnh hình nền đầy đủ, ảnh biểu tượng, gói tài nguyên mẫu tiện ích) cho các mục được chọn, kèm trạng thái khả dụng từng mục; không trả toàn bộ Chủ đề. App tải tệp qua Ktor Client vào `ResourceFile`, xóa tệp tải dở khi luồng dừng bất thường. | Không | UC-004, UC-005, UC-006 |
| GET | `/api/v1/weather` | getWeather | Lấy dữ liệu thời tiết cho tiện ích thời tiết theo vị trí gần đúng hoặc tên thành phố. `WeatherController` → `WeatherService` đọc `WeatherCache` theo `locationKey` + `unit`, hết hạn thì gọi nhà cung cấp thời tiết. Vị trí chỉ dùng để lấy thời tiết, không ghi nhật ký phân tích. [Cần xác nhận] Tiện ích Thời tiết ngoài phạm vi 1.0 theo quyết định kỹ thuật; API giữ lại để truy vết apiDataMappings của UC-005, không có việc nền định kỳ gọi API này. | Không | UC-005, UC-006, UC-009, UC-011, UC-013 |
| GET | `/api/v1/categories` | listCategories | Lấy danh mục (Category) của thư viện Hình nền, Biểu tượng hoặc Tiện ích theo ngôn ngữ giao diện. | Không | UC-007, UC-008, UC-009, UC-010 |
| GET | `/api/v1/wallpapers` | listWallpapers | Lấy danh sách hình nền (ảnh thu nhỏ) theo danh mục, phân trang cho lưới 3 cột màn Wallpaper. | Không | UC-007 |
| GET | `/api/v1/wallpapers/{id}/full-image` | getWallpaperFullImage | Lấy đường dẫn ảnh đầy đủ của hình nền theo độ phân giải màn hình và trạng thái khả dụng, dùng cho màn xem trước và khi áp dụng. | Không | UC-007, UC-015 |
| GET | `/api/v1/icon-sets` | listIconSets | Lấy danh sách bộ biểu tượng theo danh mục cho lưới 2 cột màn Icons Set. | Không | UC-008 |
| GET | `/api/v1/icon-sets/{id}` | getIconSetDetail | Lấy chi tiết bộ biểu tượng: danh sách biểu tượng kèm mã gói ứng dụng gợi ý ghép cho màn Selected Icons và popup Icon Set. | Không | UC-008 |
| GET | `/api/v1/icon-sets/{id}/icons/full-images` | getIconFullImages | Lấy ảnh biểu tượng đầy đủ chỉ cho các biểu tượng được chọn để tạo lối tắt. | Không | UC-008, UC-015 |
| GET | `/api/v1/widget-templates` | listWidgetTemplates | Lấy danh sách mẫu tiện ích theo danh mục kèm loại, kích thước hỗ trợ và cờ hỗ trợ nền ảnh. | Không | UC-009, UC-010, UC-013, UC-014 |
| GET | `/api/v1/widget-templates/{id}/resources` | getWidgetTemplateResources | Lấy tài nguyên hiển thị của riêng một mẫu tiện ích (ảnh nền, phông chữ, bố cục theo kích thước) khi người dùng nhấn mẫu. | Không | UC-009, UC-010, UC-013, UC-014, UC-015 |
| GET | `/api/v1/icon-styles` | listIconStyles | Lấy danh sách mẫu Icon Style (kiểu ký hiệu) cho màn DIY Icons; app lưu vào bộ nhớ đệm và chỉ tải ảnh mẫu chưa có trên máy. Do `CatalogController` xử lý, đọc bảng `IconStyle` qua `PrismaService`. | Không | UC-012, UC-014 |
| GET | `/api/v1/policies` | listPolicyDocuments | Lấy nội dung chính sách quyền riêng tư và điều khoản sử dụng theo mã ngôn ngữ giao diện; thiếu bản dịch thì trả bản tiếng Anh. App gọi qua `PolicyRemoteDataSource` (Ktor Client `HttpClient`, HTTPS) khi bộ nhớ đệm `PolicyDocumentCache` chưa có dữ liệu; backend xử lý tại `PolicyController` -> `PolicyService` -> `PrismaService` (bảng `PolicyDocument`), có `AppThrottlerGuard` giới hạn tần suất. Các use case UC-016, UC-017, UC-018, UC-020 và phần Trợ giúp, quyền, tùy chọn dữ liệu của UC-019 xử lý hoàn toàn trên máy hoặc qua SDK nên không cần API backend. | Không | UC-019 |

### GET /api/v1/themes/recommendations (getThemeRecommendations)

Lấy danh sách Chủ đề gợi ý theo phong cách đã chọn ở OB 2 để hiển thị carousel tại OB 3. `CatalogRemoteDataSource` gọi qua Ktor Client; `ThemeController` → `ThemeService` → `PrismaService` lọc bảng `Theme` theo `styleTag`, chỉ lấy Chủ đề có `status` đã phát hành và `licenseConfirmed` = true, tên lấy từ `ContentTranslation`.

**Tham số query**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| styleTag | string (enum: CHRISTMAS \| NEW_YEAR \| IOS_STYLE \| ANIME \| CUTE \| MINIMAL) | Có | Phong cách người dùng chọn ở OB 2; chỉ được là 1 trong 6 phong cách hiển thị. |
| languageCode | string | Có | Mã ngôn ngữ giao diện, phải thuộc danh sách ngôn ngữ hỗ trợ; dùng để trả `name` đã dịch. |
| limit | integer | Không | [Cần xác nhận] Số Chủ đề gợi ý tối đa trả về, mặc định 10, tối đa 20; SRS chưa nêu số lượng thẻ trong carousel. [Cần xác nhận] |

**Phản hồi thành công (200)**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| items | array<object> | Có | Danh sách Chủ đề gợi ý; rỗng nếu không có Chủ đề phù hợp. |
| ↳ id | string | Có | Mã Chủ đề (`Theme.id`), dùng để mở chi tiết khi nhấn Get Theme. |
| ↳ name | string | Có | Tên Chủ đề theo `languageCode`; không có bản dịch thì dùng `Theme.defaultName`. |
| ↳ previewUrl | string (URL HTTPS) | Có | Ảnh xem trước hiển thị trên thẻ carousel. |
| ↳ thumbnailUrl | string (URL HTTPS) | Có | [Cần xác nhận] Ảnh thu nhỏ dùng làm ảnh giữ chỗ khi ảnh xem trước chưa tải xong. [Cần xác nhận] |

JSON mẫu:

```json
{
  "items": [
    {
      "id": "thm_1024",
      "name": "Feliz Navidad",
      "previewUrl": "https://cdn.themespack.app/themes/1024/preview.webp",
      "thumbnailUrl": "https://cdn.themespack.app/themes/1024/thumb.webp"
    }
  ]
}
```

**Lỗi**

| HTTP | Mã lỗi | Khi nào |
| --- | --- | --- |
| 400 | INVALID_STYLE_TAG | `styleTag` thiếu hoặc không thuộc 6 phong cách hỗ trợ. |
| 400 | INVALID_LANGUAGE_CODE | `languageCode` thiếu hoặc không thuộc danh sách ngôn ngữ hỗ trợ. |
| 429 | TOO_MANY_REQUESTS | [Cần xác nhận] `AppThrottlerGuard` chặn do vượt ngưỡng số yêu cầu. |
| 500 | INTERNAL_ERROR | Lỗi máy chủ khi truy vấn dữ liệu; app hiển thị thông báo lỗi kèm Retry trong vùng thẻ. |

### GET /api/v1/catalog/home (getHomeCatalog)

Lấy danh sách danh mục (tab Category) và Chủ đề nổi bật cho banner Home. `CatalogController` → `CatalogService` đọc `Category` (`isActive` = true, sắp theo `sortOrder`) và `Theme` có `isFeatured` = true. App lưu kết quả vào `CachedCategory`/`CachedContent` để dùng khi ngoại tuyến. Ghi chú chéo cho phía app: app gọi bằng Ktor Client + kotlinx.serialization qua `CatalogRemoteDataSource`, DI bằng Koin; AndroidManifest khai báo `<uses-feature android:required="false" />` cho android.hardware.screen.portrait, android.hardware.screen.landscape, android.hardware.wifi, android.hardware.camera, android.hardware.camera.autofocus.

**Tham số query**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| languageCode | string | Có | Mã ngôn ngữ giao diện để trả tên danh mục và tên Chủ đề đã dịch. |
| contentType | string (enum: THEME \| WALLPAPER \| ICON_SET \| WIDGET_TEMPLATE) | Không | [Cần xác nhận] Loại nội dung của danh mục (`Category.contentType`), mặc định THEME cho Home; các thư viện khác dùng lại cùng API. [Cần xác nhận] |

**Phản hồi thành công (200)**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| categories | array<object> | Có | Danh sách danh mục theo thứ tự hiển thị; mục đầu tiên được chọn mặc định. |
| ↳ id | string | Có | Mã danh mục (`Category.id`), dùng làm `categoryId` khi lấy danh sách Chủ đề. |
| ↳ slug | string | Có | [Cần xác nhận] Định danh dạng chữ của danh mục, dùng cho sự kiện phân tích. [Cần xác nhận] |
| ↳ name | string | Có | Tên danh mục theo `languageCode` (từ `ContentTranslation`). |
| ↳ sortOrder | integer | Có | Thứ tự hiển thị tab. |
| featuredThemes | array<object> | Có | Chủ đề nổi bật cho banner carousel. |
| ↳ id | string | Có | Mã Chủ đề. |
| ↳ name | string | Có | Tên Chủ đề đã dịch. |
| ↳ previewUrl | string (URL HTTPS) | Có | Ảnh banner của Chủ đề. |
| ↳ categoryId | string | Có | [Cần xác nhận] Danh mục của Chủ đề, dùng để mở màn Name of category khi nhấn Get Theme trên banner. [Cần xác nhận] |

JSON mẫu:

```json
{
  "categories": [
    {
      "id": "cat_cute",
      "slug": "cute",
      "name": "Cute",
      "sortOrder": 1
    }
  ],
  "featuredThemes": [
    {
      "id": "thm_2048",
      "name": "Pink Dream",
      "previewUrl": "https://cdn.themespack.app/themes/2048/preview.webp",
      "categoryId": "cat_cute"
    }
  ]
}
```

**Lỗi**

| HTTP | Mã lỗi | Khi nào |
| --- | --- | --- |
| 400 | INVALID_LANGUAGE_CODE | `languageCode` thiếu hoặc không thuộc danh sách ngôn ngữ hỗ trợ. |
| 400 | INVALID_CONTENT_TYPE | `contentType` không thuộc tập giá trị cho phép. |
| 429 | TOO_MANY_REQUESTS | [Cần xác nhận] `AppThrottlerGuard` chặn do vượt ngưỡng số yêu cầu. |
| 500 | INTERNAL_ERROR | Lỗi máy chủ; app hiển thị bản đệm nếu có, không có thì báo lỗi kèm Retry. |

### GET /api/v1/themes (listThemes)

Lấy danh sách Chủ đề theo danh mục, phân trang, cho lưới Home và màn Name of category (thẻ vuốt). `ThemeService` chỉ trả Chủ đề đã phát hành, `licenseConfirmed` = true và có đủ ít nhất 1 Hình nền, 1 bộ Biểu tượng, 1 Tiện ích trong `ThemeComponent`; chỉ trả ảnh thu nhỏ.

**Tham số query**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| categoryId | string | Không | Mã danh mục, phải thuộc danh sách do `getHomeCatalog` trả về. [Cần xác nhận] Bỏ trống nghĩa là danh mục tất cả (dùng cho nút xem tất cả khi danh mục rỗng). |
| page | integer | Không | Số trang, bắt đầu từ 1; mặc định 1. |
| pageSize | integer | Không | [Cần xác nhận] Số Chủ đề mỗi trang, mặc định 30, tối đa 60 (bội số của lưới 3 cột). [Cần xác nhận] |
| languageCode | string | Có | Mã ngôn ngữ giao diện để trả tên Chủ đề đã dịch. |

**Phản hồi thành công (200)**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| items | array<object> | Có | Chủ đề của trang hiện tại; rỗng khi danh mục chưa có nội dung. |
| ↳ id | string | Có | Mã Chủ đề. |
| ↳ name | string | Có | Tên Chủ đề đã dịch. |
| ↳ thumbnailUrl | string (URL HTTPS) | Có | Ảnh xem trước thu nhỏ cho lưới. |
| ↳ previewUrl | string (URL HTTPS) | Có | [Cần xác nhận] Ảnh xem trước lớn cho thẻ vuốt ở màn Name of category; app chỉ tải khi mở màn đó. [Cần xác nhận] |
| ↳ categoryId | string | Có | Mã danh mục của Chủ đề. |
| page | integer | Có | Số trang vừa trả. |
| pageSize | integer | Có | [Cần xác nhận] Kích thước trang đã áp dụng. [Cần xác nhận] |
| hasNextPage | boolean | Có | Cờ còn trang tiếp để app tải thêm khi cuộn tới cuối lưới. |

JSON mẫu:

```json
{
  "items": [
    {
      "id": "thm_1024",
      "name": "Snow Night",
      "thumbnailUrl": "https://cdn.themespack.app/themes/1024/thumb.webp",
      "previewUrl": "https://cdn.themespack.app/themes/1024/preview.webp",
      "categoryId": "cat_cute"
    }
  ],
  "page": 2,
  "pageSize": 30,
  "hasNextPage": true
}
```

**Lỗi**

| HTTP | Mã lỗi | Khi nào |
| --- | --- | --- |
| 400 | INVALID_CATEGORY_ID | `categoryId` không thuộc danh sách danh mục đang hoạt động. |
| 400 | INVALID_LANGUAGE_CODE | `languageCode` thiếu hoặc không thuộc danh sách ngôn ngữ hỗ trợ. |
| 400 | INVALID_PAGINATION | `page` < 1 hoặc `pageSize` ngoài khoảng 1–60. |
| 429 | TOO_MANY_REQUESTS | [Cần xác nhận] `AppThrottlerGuard` chặn do vượt ngưỡng số yêu cầu. |
| 500 | INTERNAL_ERROR | Lỗi máy chủ; app hiển thị thông báo lỗi kèm Retry (hoặc dòng lỗi cuối lưới khi tải thêm). |

Phân trang: PAGE, mặc định 30, tối đa 60.

### GET /api/v1/search/suggestions (getSearchSuggestions)

Lấy gợi ý từ khóa (bảng `SearchKeyword`) và nội dung nổi bật theo ba nhóm Themes, Icon, Widget cho màn Search khi ô nhập trống. `SearchController` → `SearchService`.

**Tham số query**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| languageCode | string | Có | Mã ngôn ngữ giao diện để lọc `SearchKeyword.languageCode` và dịch tên nội dung. |

**Phản hồi thành công (200)**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| keywords | array<object> | Có | Gợi ý từ khóa hiển thị dạng chip. |
| ↳ keyword | string | Có | Từ khóa gợi ý. |
| ↳ sortOrder | integer | Có | Thứ tự hiển thị chip. |
| themes | array<object> | Có | Chủ đề nổi bật của nhóm Themes; mỗi phần tử gồm `id`, `name`, `thumbnailUrl`, `categoryId`. |
| ↳ id | string | Có | Mã Chủ đề. |
| ↳ name | string | Có | Tên Chủ đề đã dịch. |
| ↳ thumbnailUrl | string (URL HTTPS) | Có | Ảnh xem trước thu nhỏ. |
| ↳ categoryId | string | Có | [Cần xác nhận] Danh mục để mở màn Name of category. [Cần xác nhận] |
| iconSets | array<object> | Có | Bộ biểu tượng nổi bật của nhóm Icon (`IconSet`). |
| ↳ id | string | Có | Mã bộ biểu tượng, dùng để mở màn Selected Icons. |
| ↳ name | string | Có | Tên bộ biểu tượng đã dịch. |
| ↳ previewUrl | string (URL HTTPS) | Có | Ảnh xem trước bộ biểu tượng. |
| widgetTemplates | array<object> | Có | Mẫu tiện ích nổi bật của nhóm Widget (`WidgetTemplate`). |
| ↳ id | string | Có | Mã mẫu tiện ích, dùng để mở bảng Choose Size Widget. |
| ↳ name | string | Có | Tên mẫu tiện ích đã dịch. |
| ↳ thumbnailUrl | string (URL HTTPS) | Có | Ảnh xem trước mẫu tiện ích. |
| ↳ supportedSizes | array<string> | Có | Kích thước mẫu hỗ trợ: SMALL_2X2, MEDIUM_4X2, LARGE_4X4. |

JSON mẫu:

```json
{
  "keywords": [
    {
      "keyword": "Cute Blue",
      "sortOrder": 1
    }
  ],
  "themes": [
    {
      "id": "thm_1024",
      "name": "Fresh Mint",
      "thumbnailUrl": "https://cdn.themespack.app/themes/1024/thumb.webp",
      "categoryId": "cat_cute"
    }
  ],
  "iconSets": [
    {
      "id": "ics_88",
      "name": "Pastel Icons",
      "previewUrl": "https://cdn.themespack.app/iconsets/88/preview.webp"
    }
  ],
  "widgetTemplates": [
    {
      "id": "wgt_12",
      "name": "Pink Clock",
      "thumbnailUrl": "https://cdn.themespack.app/widgets/12/thumb.webp",
      "supportedSizes": [
        "SMALL_2X2",
        "MEDIUM_4X2"
      ]
    }
  ]
}
```

**Lỗi**

| HTTP | Mã lỗi | Khi nào |
| --- | --- | --- |
| 400 | INVALID_LANGUAGE_CODE | `languageCode` thiếu hoặc không thuộc danh sách ngôn ngữ hỗ trợ. |
| 429 | TOO_MANY_REQUESTS | [Cần xác nhận] `AppThrottlerGuard` chặn do vượt ngưỡng số yêu cầu. |
| 500 | INTERNAL_ERROR | Lỗi máy chủ; app hiển thị thông báo lỗi kèm Retry. |

### GET /api/v1/search (searchContent)

Tìm kiếm nội dung theo từ khóa, trả kết quả chia ba nhóm Themes, Icon, Widget (mỗi nhóm giới hạn số phần tử, kèm cờ còn thêm). App bỏ khoảng trắng hai đầu và không gửi khi từ khóa rỗng; backend kiểm tra lại.

**Tham số query**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| keyword | string | Có | Từ khóa đã bỏ khoảng trắng hai đầu, không rỗng. [Cần xác nhận] Độ dài tối đa 50 ký tự. |
| languageCode | string | Có | Mã ngôn ngữ giao diện; tìm theo `ContentTranslation.name` của ngôn ngữ này. |
| limitPerGroup | integer | Không | [Cần xác nhận] Số kết quả tối đa mỗi nhóm cho danh sách ngang, mặc định 10, tối đa 20. [Cần xác nhận] |

**Phản hồi thành công (200)**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| keyword | string | Có | [Cần xác nhận] Từ khóa đã chuẩn hóa mà máy chủ dùng để tìm; app so khớp để bỏ kết quả của yêu cầu cũ. [Cần xác nhận] |
| themes | object | Có | Kết quả nhóm Themes; `items` rỗng thì app hiển thị No result. |
| ↳ items | array<object> | Có | Mỗi phần tử gồm `id`, `name`, `thumbnailUrl`, `categoryId` (cùng cấu trúc với `listThemes`). |
| ↳ ↳ id | string | Có | Mã Chủ đề. |
| ↳ ↳ name | string | Có | Tên Chủ đề đã dịch. |
| ↳ ↳ thumbnailUrl | string (URL HTTPS) | Có | Ảnh xem trước thu nhỏ. |
| ↳ ↳ categoryId | string | Có | [Cần xác nhận] Danh mục để mở màn Name of category. [Cần xác nhận] |
| ↳ hasMore | boolean | Có | [Cần xác nhận] Còn kết quả ngoài giới hạn, dùng để hiển thị mũi tên xem thêm. [Cần xác nhận] |
| iconSets | object | Có | Kết quả nhóm Icon. |
| ↳ items | array<object> | Có | Mỗi phần tử gồm `id`, `name`, `previewUrl` của `IconSet`. |
| ↳ ↳ id | string | Có | Mã bộ biểu tượng. |
| ↳ ↳ name | string | Có | Tên bộ biểu tượng đã dịch. |
| ↳ ↳ previewUrl | string (URL HTTPS) | Có | Ảnh xem trước bộ biểu tượng. |
| ↳ hasMore | boolean | Có | [Cần xác nhận] Còn kết quả ngoài giới hạn. [Cần xác nhận] |
| widgetTemplates | object | Có | Kết quả nhóm Widget. |
| ↳ items | array<object> | Có | Mỗi phần tử gồm `id`, `name`, `thumbnailUrl`, `widgetType`, `supportedSizes` của `WidgetTemplate`. |
| ↳ ↳ id | string | Có | Mã mẫu tiện ích. |
| ↳ ↳ name | string | Có | Tên mẫu tiện ích đã dịch. |
| ↳ ↳ thumbnailUrl | string (URL HTTPS) | Có | Ảnh xem trước mẫu tiện ích. |
| ↳ ↳ widgetType | string | Có | [Cần xác nhận] Loại tiện ích (vd CLOCK, WEATHER, PHOTO). [Cần xác nhận] |
| ↳ ↳ supportedSizes | array<string> | Có | Kích thước hỗ trợ: SMALL_2X2, MEDIUM_4X2, LARGE_4X4. |
| ↳ hasMore | boolean | Có | [Cần xác nhận] Còn kết quả ngoài giới hạn. [Cần xác nhận] |

JSON mẫu:

```json
{
  "keyword": "Pink",
  "themes": {
    "items": [
      {
        "id": "thm_1024",
        "name": "Pink Dream",
        "thumbnailUrl": "https://cdn.themespack.app/themes/1024/thumb.webp",
        "categoryId": "cat_cute"
      }
    ],
    "hasMore": true
  },
  "iconSets": {
    "items": [
      {
        "id": "ics_88",
        "name": "Pink Icons",
        "previewUrl": "https://cdn.themespack.app/iconsets/88/preview.webp"
      }
    ],
    "hasMore": false
  },
  "widgetTemplates": {
    "items": [
      {
        "id": "wgt_12",
        "name": "Pink Clock",
        "thumbnailUrl": "https://cdn.themespack.app/widgets/12/thumb.webp",
        "widgetType": "CLOCK",
        "supportedSizes": [
          "SMALL_2X2"
        ]
      }
    ],
    "hasMore": false
  }
}
```

**Lỗi**

| HTTP | Mã lỗi | Khi nào |
| --- | --- | --- |
| 400 | EMPTY_KEYWORD | `keyword` rỗng sau khi bỏ khoảng trắng hai đầu. |
| 400 | KEYWORD_TOO_LONG | [Cần xác nhận] `keyword` vượt 50 ký tự. |
| 400 | INVALID_LANGUAGE_CODE | `languageCode` thiếu hoặc không thuộc danh sách ngôn ngữ hỗ trợ. |
| 429 | TOO_MANY_REQUESTS | [Cần xác nhận] `AppThrottlerGuard` chặn do vượt ngưỡng số yêu cầu. |
| 500 | INTERNAL_ERROR | Lỗi máy chủ; app hiển thị thông báo lỗi kèm Retry, giữ từ khóa. |

### GET /api/v1/search/groups/{contentType} (searchContentByGroup)

Lấy danh sách đầy đủ kết quả tìm kiếm của riêng một nhóm (Themes, Icon hoặc Widget) theo từ khóa đang tìm, phân trang để tải thêm khi cuộn tới cuối (mũi tên xem thêm).

**Tham số path**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| contentType | string (enum: THEME \| ICON_SET \| WIDGET_TEMPLATE) | Có | Nhóm kết quả cần xem thêm: THEME ứng với Themes, ICON_SET ứng với Icon, WIDGET_TEMPLATE ứng với Widget. |

**Tham số query**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| keyword | string | Có | Từ khóa đang tìm, đã bỏ khoảng trắng hai đầu, không rỗng. |
| languageCode | string | Có | Mã ngôn ngữ giao diện. |
| page | integer | Không | Số trang, bắt đầu từ 1; mặc định 1. |
| pageSize | integer | Không | [Cần xác nhận] Mặc định 30, tối đa 60. [Cần xác nhận] |

**Phản hồi thành công (200)**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| contentType | string | Có | Nhóm của kết quả. |
| items | array<object> | Có | Kết quả của nhóm; trường ảnh là `thumbnailUrl` với THEME/WIDGET_TEMPLATE và `previewUrl` với ICON_SET. |
| ↳ id | string | Có | Mã nội dung. |
| ↳ name | string | Có | Tên nội dung đã dịch. |
| ↳ thumbnailUrl | string (URL HTTPS) | Không | Ảnh thu nhỏ của Chủ đề hoặc mẫu tiện ích. |
| ↳ previewUrl | string (URL HTTPS) | Không | Ảnh xem trước của bộ biểu tượng. |
| ↳ categoryId | string | Không | [Cần xác nhận] Chỉ có với THEME, dùng mở màn Name of category. [Cần xác nhận] |
| ↳ supportedSizes | array<string> | Không | Chỉ có với WIDGET_TEMPLATE. |
| page | integer | Có | Số trang vừa trả. |
| hasNextPage | boolean | Có | Cờ còn trang tiếp. |

JSON mẫu:

```json
{
  "contentType": "THEME",
  "items": [
    {
      "id": "thm_1024",
      "name": "Pink Dream",
      "thumbnailUrl": "https://cdn.themespack.app/themes/1024/thumb.webp",
      "previewUrl": "https://cdn.themespack.app/iconsets/88/preview.webp",
      "categoryId": "cat_cute",
      "supportedSizes": [
        "SMALL_2X2",
        "LARGE_4X4"
      ]
    }
  ],
  "page": 1,
  "hasNextPage": true
}
```

**Lỗi**

| HTTP | Mã lỗi | Khi nào |
| --- | --- | --- |
| 400 | INVALID_CONTENT_TYPE | `contentType` không thuộc THEME, ICON_SET, WIDGET_TEMPLATE. |
| 400 | EMPTY_KEYWORD | `keyword` rỗng sau khi bỏ khoảng trắng hai đầu. |
| 400 | INVALID_LANGUAGE_CODE | `languageCode` không thuộc danh sách ngôn ngữ hỗ trợ. |
| 400 | INVALID_PAGINATION | `page` < 1 hoặc `pageSize` ngoài khoảng 1–60. |
| 429 | TOO_MANY_REQUESTS | [Cần xác nhận] `AppThrottlerGuard` chặn do vượt ngưỡng số yêu cầu. |
| 500 | INTERNAL_ERROR | Lỗi máy chủ; app hiển thị thông báo lỗi kèm Retry. |

Phân trang: PAGE, mặc định 30, tối đa 60.

### GET /api/v1/themes/{id} (getThemeDetail)

Lấy chi tiết Chủ đề cho màn Install và kiểm tra khả dụng phía máy chủ của Hình nền, Biểu tượng, Tiện ích (gỡ khỏi máy chủ, chưa xác nhận quyền sử dụng), kèm danh sách biểu tượng, mẫu tiện ích, kích thước tài nguyên và kích thước tiện ích mặc định. App gọi khi mở màn Install và khi nhấn Bắt đầu; khả dụng phía thiết bị (trình khởi chạy, ứng dụng khớp, dung lượng) do `CheckAvailabilityUseCase` tự tính.

**Tham số path**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| id | string | Có | Mã Chủ đề (`Theme.id`). |

**Tham số query**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| languageCode | string | Có | [Cần xác nhận] Mã ngôn ngữ giao diện để trả tên Chủ đề, bộ biểu tượng, mẫu tiện ích đã dịch. [Cần xác nhận] |

**Phản hồi thành công (200)**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| id | string | Có | Mã Chủ đề. |
| name | string | Có | Tên Chủ đề đã dịch; app ghi vào `AppliedItem.sourceName` khi áp dụng thành công. |
| previewUrl | string (URL HTTPS) | Có | [Cần xác nhận] Ảnh xem trước Chủ đề. [Cần xác nhận] |
| wallpaper | object | Có | Thành phần Hình nền của Chủ đề. |
| ↳ wallpaperId | string | Không | Mã hình nền (`ThemeComponent.wallpaperId`); null khi không có. |
| ↳ available | boolean | Có | Khả dụng phía máy chủ. |
| ↳ unavailableReason | string (enum: CONTENT_REMOVED \| LICENSE_NOT_CONFIRMED \| NOT_INCLUDED) | Không | Lý do không khả dụng để app làm mờ thành phần và hiển thị lý do. |
| ↳ thumbnailUrl | string (URL HTTPS) | Không | Ảnh thu nhỏ cho khung xem trước tab Wallpapers. |
| ↳ width | integer | Không | Chiều rộng ảnh đầy đủ (px), dùng cắt theo tỷ lệ màn hình. |
| ↳ height | integer | Không | Chiều cao ảnh đầy đủ (px). |
| ↳ fileSizeBytes | integer | Không | Kích thước tài nguyên, dùng kiểm tra dung lượng trống. |
| iconSet | object | Có | Thành phần Biểu tượng của Chủ đề. |
| ↳ iconSetId | string | Không | Mã bộ biểu tượng. |
| ↳ name | string | Không | Tên bộ biểu tượng đã dịch, app ghi vào `AppliedItem.iconSetName`. |
| ↳ available | boolean | Có | Khả dụng phía máy chủ. |
| ↳ unavailableReason | string (enum: CONTENT_REMOVED \| LICENSE_NOT_CONFIRMED \| NOT_INCLUDED) | Không | Lý do không khả dụng. |
| ↳ icons | array<object> | Có | Danh sách biểu tượng; mỗi phần tử gồm `id`, `thumbnailUrl`, `suggestedPackage` (gói ứng dụng gợi ý để `MatchInstalledAppsUseCase` khớp), `fileSizeBytes`. |
| ↳ ↳ id | string | Có | Mã biểu tượng (`Icon.id`). |
| ↳ ↳ thumbnailUrl | string (URL HTTPS) | Có | Ảnh thu nhỏ biểu tượng. |
| ↳ ↳ suggestedPackage | string | Không | Tên gói ứng dụng đích gợi ý. |
| ↳ ↳ fileSizeBytes | integer | Có | Kích thước ảnh đầy đủ. |
| widgets | array<object> | Có | Thành phần Tiện ích; mỗi phần tử là một mẫu tiện ích của Chủ đề. |
| ↳ widgetTemplateId | string | Có | Mã mẫu tiện ích. |
| ↳ widgetType | string | Có | Loại tiện ích; WEATHER cần vị trí gần đúng hoặc tên thành phố. |
| ↳ name | string | Có | Tên mẫu tiện ích đã dịch. |
| ↳ thumbnailUrl | string (URL HTTPS) | Có | Ảnh xem trước cho lưới tab Widget. |
| ↳ defaultWidgetSize | string (enum: SMALL_2X2 \| MEDIUM_4X2 \| LARGE_4X4) | Có | Kích thước mặc định dùng trong luồng Áp dụng tất cả. |
| ↳ supportedSizes | array<string> | Có | Kích thước mẫu hỗ trợ; kích thước khác bị vô hiệu hóa ở bảng Choose Size Widget. |
| ↳ resourceSizeBytes | integer | Có | Kích thước tài nguyên mẫu tiện ích. |
| ↳ available | boolean | Có | Khả dụng phía máy chủ. |
| ↳ unavailableReason | string | Không | Lý do không khả dụng. |

JSON mẫu:

```json
{
  "id": "thm_1024",
  "name": "Snow Night",
  "previewUrl": "https://cdn.themespack.app/themes/1024/preview.webp",
  "wallpaper": {
    "wallpaperId": "wp_501",
    "available": true,
    "unavailableReason": "CONTENT_REMOVED",
    "thumbnailUrl": "https://cdn.themespack.app/wallpapers/501/thumb.webp",
    "width": 1440,
    "height": 3200,
    "fileSizeBytes": 2457600
  },
  "iconSet": {
    "iconSetId": "ics_88",
    "name": "Snow Icons",
    "available": true,
    "unavailableReason": "LICENSE_NOT_CONFIRMED",
    "icons": [
      {
        "id": "ico_9001",
        "thumbnailUrl": "https://cdn.themespack.app/icons/9001/thumb.webp",
        "suggestedPackage": "com.android.chrome",
        "fileSizeBytes": 40960
      }
    ]
  },
  "widgets": [
    {
      "widgetTemplateId": "wgt_12",
      "widgetType": "WEATHER",
      "name": "Snow Weather",
      "thumbnailUrl": "https://cdn.themespack.app/widgets/12/thumb.webp",
      "defaultWidgetSize": "MEDIUM_4X2",
      "supportedSizes": [
        "SMALL_2X2",
        "MEDIUM_4X2"
      ],
      "resourceSizeBytes": 512000,
      "available": true,
      "unavailableReason": "CONTENT_REMOVED"
    }
  ]
}
```

**Lỗi**

| HTTP | Mã lỗi | Khi nào |
| --- | --- | --- |
| 400 | INVALID_LANGUAGE_CODE | `languageCode` không thuộc danh sách ngôn ngữ hỗ trợ. |
| 404 | THEME_NOT_FOUND | Chủ đề không tồn tại hoặc đã bị gỡ khỏi máy chủ; app coi cả ba thành phần là Không khả dụng và khóa Apply all kèm lý do. |
| 429 | TOO_MANY_REQUESTS | [Cần xác nhận] `AppThrottlerGuard` chặn do vượt ngưỡng số yêu cầu. |
| 500 | INTERNAL_ERROR | Lỗi máy chủ; app hiển thị thông báo lỗi kèm Retry trên nút Apply all. |

### GET /api/v1/themes/{id}/resources (getThemeComponentResources)

Lấy đường dẫn tải tài nguyên của đúng một thành phần (ảnh hình nền đầy đủ, ảnh biểu tượng, gói tài nguyên mẫu tiện ích) cho các mục được chọn, kèm trạng thái khả dụng từng mục; không trả toàn bộ Chủ đề. App tải tệp qua Ktor Client vào `ResourceFile`, xóa tệp tải dở khi luồng dừng bất thường.

**Tham số path**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| id | string | Có | Mã Chủ đề. |

**Tham số query**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| componentType | string (enum: WALLPAPER \| ICON_SET \| WIDGET) | Có | Loại thành phần cần lấy tài nguyên. |
| itemIds | string (danh sách mã cách nhau bởi dấu phẩy) | Có | Mã các mục được chọn: `wallpaperId`, các `Icon.id` hoặc các `widgetTemplateId`; phải thuộc Chủ đề, không rỗng. [Cần xác nhận] Tối đa 100 mã mỗi yêu cầu. |
| widgetSize | string (enum: SMALL_2X2 \| MEDIUM_4X2 \| LARGE_4X4) | Không | Kích thước tiện ích khi `componentType` = WIDGET; phải thuộc `supportedSizes` của mẫu. |

**Phản hồi thành công (200)**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| themeId | string | Có | Mã Chủ đề. |
| componentType | string | Có | Loại thành phần. |
| items | array<object> | Có | Tài nguyên từng mục được yêu cầu. |
| ↳ itemId | string | Có | Mã mục. |
| ↳ available | boolean | Có | Mục còn khả dụng tại thời điểm lấy. |
| ↳ unavailableReason | string | Không | Lý do không khả dụng (CONTENT_REMOVED, LICENSE_NOT_CONFIRMED, UNSUPPORTED_SIZE). |
| ↳ downloadUrl | string (URL HTTPS) | Không | [Cần xác nhận] Đường dẫn tải tệp trên CDN (`Wallpaper.fullImageUrl`, `Icon.fullImageUrl` hoặc `WidgetTemplate.resourceBundleUrl`); SRS chưa nêu cơ chế ký URL có hạn. [Cần xác nhận] |
| ↳ fileSizeBytes | integer | Không | Kích thước tệp để kiểm tra dung lượng trống và tính toàn vẹn. |
| ↳ width | integer | Không | Chiều rộng ảnh (px) với hình nền và biểu tượng. |
| ↳ height | integer | Không | Chiều cao ảnh (px) với hình nền và biểu tượng. |

JSON mẫu:

```json
{
  "themeId": "thm_1024",
  "componentType": "ICON_SET",
  "items": [
    {
      "itemId": "ico_9001",
      "available": true,
      "unavailableReason": "CONTENT_REMOVED",
      "downloadUrl": "https://cdn.themespack.app/icons/9001/full.png",
      "fileSizeBytes": 40960,
      "width": 1440,
      "height": 3200
    }
  ]
}
```

**Lỗi**

| HTTP | Mã lỗi | Khi nào |
| --- | --- | --- |
| 400 | INVALID_COMPONENT_TYPE | `componentType` không thuộc WALLPAPER, ICON_SET, WIDGET. |
| 400 | EMPTY_ITEM_IDS | `itemIds` rỗng (phải chọn ít nhất một mục). |
| 400 | ITEM_NOT_IN_THEME | Có mã trong `itemIds` không thuộc Chủ đề hoặc không đúng loại thành phần. |
| 400 | UNSUPPORTED_WIDGET_SIZE | `widgetSize` thiếu khi `componentType` = WIDGET hoặc không thuộc `supportedSizes` của mẫu. |
| 404 | THEME_NOT_FOUND | Chủ đề không tồn tại hoặc đã bị gỡ; app tính thành phần là Không khả dụng. |
| 429 | TOO_MANY_REQUESTS | [Cần xác nhận] `AppThrottlerGuard` chặn do vượt ngưỡng số yêu cầu. |
| 500 | INTERNAL_ERROR | Lỗi máy chủ; app tính thành phần là Thất bại (UC-004) hoặc báo lỗi kèm Retry (UC-005). |

### GET /api/v1/weather (getWeather)

Lấy dữ liệu thời tiết cho tiện ích thời tiết theo vị trí gần đúng hoặc tên thành phố. `WeatherController` → `WeatherService` đọc `WeatherCache` theo `locationKey` + `unit`, hết hạn thì gọi nhà cung cấp thời tiết. Vị trí chỉ dùng để lấy thời tiết, không ghi nhật ký phân tích. [Cần xác nhận] Tiện ích Thời tiết ngoài phạm vi 1.0 theo quyết định kỹ thuật; API giữ lại để truy vết apiDataMappings của UC-005, không có việc nền định kỳ gọi API này.

**Tham số query**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| lat | number | Không | Vĩ độ gần đúng (từ quyền `ACCESS_COARSE_LOCATION`); bắt buộc đi cùng `lon` khi không có `city`. [Cần xác nhận] App làm tròn 2 chữ số thập phân trước khi gửi. |
| lon | number | Không | Kinh độ gần đúng, đi cùng `lat`. |
| city | string | Không | Tên thành phố nhập thủ công khi quyền vị trí bị từ chối; bỏ khoảng trắng hai đầu, không rỗng. |
| unit | string (enum: C \| F) | Có | Đơn vị nhiệt độ độ C hoặc độ F. |
| languageCode | string | Không | [Cần xác nhận] Mã ngôn ngữ để dịch tên địa điểm và tình trạng thời tiết. [Cần xác nhận] |

**Phản hồi thành công (200)**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| locationName | string | Có | Tên địa điểm hiển thị trên tiện ích. |
| temperature | number | Có | Nhiệt độ theo `unit`. |
| unit | string | Có | Đơn vị nhiệt độ đã áp dụng. |
| condition | string (enum: CLEAR \| CLOUDY \| RAIN \| SNOW \| STORM \| FOG) | Có | Tình trạng thời tiết. [Cần xác nhận] Tập giá trị chuẩn hóa do backend định nghĩa. |
| updatedAt | string (ISO 8601) | Có | Thời điểm cập nhật dữ liệu (`WeatherCache.fetchedAt`), app lưu vào `WidgetInstance.weatherUpdatedAt`. |

JSON mẫu:

```json
{
  "locationName": "Hà Nội",
  "temperature": 24,
  "unit": "C",
  "condition": "CLOUDY",
  "updatedAt": "2026-12-15T08:30:00Z"
}
```

**Lỗi**

| HTTP | Mã lỗi | Khi nào |
| --- | --- | --- |
| 400 | LOCATION_REQUIRED | Không có cặp `lat`/`lon` hợp lệ và cũng không có `city` không rỗng. |
| 400 | INVALID_COORDINATES | `lat` ngoài khoảng -90..90 hoặc `lon` ngoài khoảng -180..180, hoặc chỉ gửi một trong hai. |
| 400 | INVALID_UNIT | `unit` không phải C hoặc F. |
| 404 | CITY_NOT_FOUND | Không tìm thấy thành phố theo `city`; app yêu cầu nhập lại. |
| 429 | TOO_MANY_REQUESTS | [Cần xác nhận] `AppThrottlerGuard` chặn do vượt ngưỡng số yêu cầu. |
| 502 | WEATHER_PROVIDER_ERROR | [Cần xác nhận] Nhà cung cấp thời tiết lỗi và không có bản đệm còn hạn; tiện ích giữ dữ liệu cuối kèm thời điểm cập nhật. |

### GET /api/v1/categories (listCategories)

Lấy danh mục (Category) của thư viện Hình nền, Biểu tượng hoặc Tiện ích theo ngôn ngữ giao diện.

**Tham số query**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| contentType | string | Có | Loại thư viện, khớp `Category.contentType`: WALLPAPER, ICON_SET hoặc WIDGET_TEMPLATE. |
| languageCode | string | Có | Ngôn ngữ giao diện để trả tên danh mục. |

**Phản hồi thành công (200)**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| items | array<object> | Có | Danh sách Category đang hoạt động, sắp theo `sortOrder`; phần tử đầu là danh mục mặc định được chọn. |
| ↳ id | string | Có | Mã Category. |
| ↳ name | string | Có | Tên danh mục theo ngôn ngữ (từ `ContentTranslation.name`). |
| ↳ sortOrder | integer | Có | Thứ tự hiển thị. |
| ↳ contentType | string | Có | Loại thư viện của danh mục. |

JSON mẫu:

```json
{
  "items": [
    {
      "id": "cat_anime",
      "name": "Anime",
      "sortOrder": 1,
      "contentType": "WALLPAPER"
    }
  ]
}
```

**Lỗi**

| HTTP | Mã lỗi | Khi nào |
| --- | --- | --- |
| 400 | INVALID_CONTENT_TYPE | `contentType` không hợp lệ. |
| 400 | INVALID_LANGUAGE_CODE | [Cần xác nhận] `languageCode` không thuộc danh sách ngôn ngữ hỗ trợ. |
| 429 | RATE_LIMITED | Vượt giới hạn tần suất của `AppThrottlerGuard`. |
| 500 | INTERNAL_ERROR | Lỗi máy chủ không xác định. |

### GET /api/v1/wallpapers (listWallpapers)

Lấy danh sách hình nền (ảnh thu nhỏ) theo danh mục, phân trang cho lưới 3 cột màn Wallpaper.

**Tham số query**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| categoryId | string | Không | Mã Category; bỏ trống khi người dùng nhấn xem tất cả (không lọc danh mục). |
| page | integer | Không | Số trang, bắt đầu từ 1. |
| pageSize | integer | Không | Kích thước trang. |

**Phản hồi thành công (200)**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| items | array<object> | Có | Hình nền đã xác nhận quyền sử dụng (`licenseConfirmed`) và đang phát hành; rỗng khi danh mục chưa có nội dung. |
| ↳ id | string | Có | Mã hình nền (`Wallpaper.id`). |
| ↳ thumbnailUrl | string | Có | Đường dẫn HTTPS ảnh thu nhỏ. |
| ↳ categoryId | string | Có | Mã Category của hình nền. |
| page | integer | Có | Trang hiện tại. |
| pageSize | integer | Có | Kích thước trang đã áp dụng. |
| hasNext | boolean | Có | Cờ còn trang kế tiếp để tải thêm khi cuộn tới cuối lưới. |

JSON mẫu:

```json
{
  "items": [
    {
      "id": "wp_5501",
      "thumbnailUrl": "https://cdn.themespack.app/wp/wp_5501_thumb.webp",
      "categoryId": "cat_anime"
    }
  ],
  "page": 1,
  "pageSize": 30,
  "hasNext": true
}
```

**Lỗi**

| HTTP | Mã lỗi | Khi nào |
| --- | --- | --- |
| 400 | INVALID_PAGINATION | `page` nhỏ hơn 1 hoặc `pageSize` ngoài khoảng 1 đến 60. |
| 404 | CATEGORY_NOT_FOUND | `categoryId` không tồn tại hoặc không thuộc loại WALLPAPER. |
| 429 | RATE_LIMITED | Vượt giới hạn tần suất của `AppThrottlerGuard`. |
| 500 | INTERNAL_ERROR | Lỗi máy chủ; app hiển thị thông báo lỗi kèm Retry. |

Phân trang: PAGE, mặc định 30, tối đa 60.

### GET /api/v1/wallpapers/{id}/full-image (getWallpaperFullImage)

Lấy đường dẫn ảnh đầy đủ của hình nền theo độ phân giải màn hình và trạng thái khả dụng, dùng cho màn xem trước và khi áp dụng.

**Tham số path**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| id | string | Có | Mã hình nền (`Wallpaper.id`). |

**Tham số query**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| screenWidth | integer | Có | Độ rộng màn hình thiết bị (px) để chọn biến thể ảnh phù hợp. [Cần xác nhận] Vì app khai báo `<uses-feature android:required="false" />` cho `android.hardware.screen.portrait`, `android.hardware.screen.landscape`, `android.hardware.wifi`, `android.hardware.camera`, `android.hardware.camera.autofocus`, app luôn gửi kích thước theo chiều dọc tự nhiên của thiết bị. |
| screenHeight | integer | Có | Độ cao màn hình thiết bị (px). |

**Phản hồi thành công (200)**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| id | string | Có | Mã hình nền. |
| fullImageUrl | string | Có | Đường dẫn HTTPS ảnh đầy đủ. |
| width | integer | Có | Độ rộng ảnh trả về (px). |
| height | integer | Có | Độ cao ảnh trả về (px). |
| fileSizeBytes | integer | Có | Dung lượng ảnh để app kiểm tra dung lượng trống. |
| isAvailable | boolean | Có | Hình nền còn trên máy chủ và còn quyền sử dụng. |

JSON mẫu:

```json
{
  "id": "wp_5501",
  "fullImageUrl": "https://cdn.themespack.app/wp/wp_5501_1080x2400.jpg",
  "width": 1080,
  "height": 2400,
  "fileSizeBytes": 812400,
  "isAvailable": true
}
```

**Lỗi**

| HTTP | Mã lỗi | Khi nào |
| --- | --- | --- |
| 400 | INVALID_SCREEN_SIZE | `screenWidth` hoặc `screenHeight` thiếu hoặc không phải số nguyên dương. |
| 404 | WALLPAPER_NOT_FOUND | Không tìm thấy hình nền theo `id`. |
| 410 | WALLPAPER_UNAVAILABLE | Hình nền đã gỡ hoặc hết quyền sử dụng. |
| 429 | RATE_LIMITED | Vượt giới hạn tần suất của `AppThrottlerGuard`. |
| 500 | INTERNAL_ERROR | Lỗi máy chủ; app khóa Set Wallpaper và hiển thị Retry. |

### GET /api/v1/icon-sets (listIconSets)

Lấy danh sách bộ biểu tượng theo danh mục cho lưới 2 cột màn Icons Set.

**Tham số query**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| categoryId | string | Không | Mã Category; bỏ trống khi xem tất cả. |
| languageCode | string | Có | Ngôn ngữ giao diện để trả Name of set. |
| page | integer | Không | Số trang, bắt đầu từ 1. |
| pageSize | integer | Không | [Cần xác nhận] Kích thước trang. [Cần xác nhận] |

**Phản hồi thành công (200)**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| items | array<object> | Có | Bộ biểu tượng đã xác nhận quyền sử dụng; rỗng khi danh mục chưa có nội dung. |
| ↳ id | string | Có | Mã bộ biểu tượng (`IconSet.id`). |
| ↳ name | string | Có | Name of set theo ngôn ngữ. |
| ↳ previewUrl | string | Có | Ảnh xem trước 6 biểu tượng mẫu. |
| ↳ categoryId | string | Có | Mã Category của bộ. |
| page | integer | Có | Trang hiện tại. |
| pageSize | integer | Có | Kích thước trang đã áp dụng. |
| hasNext | boolean | Có | Còn trang kế tiếp hay không. |

JSON mẫu:

```json
{
  "items": [
    {
      "id": "is_301",
      "name": "Soft Pink",
      "previewUrl": "string",
      "categoryId": "string"
    }
  ],
  "page": 1,
  "pageSize": 20,
  "hasNext": false
}
```

**Lỗi**

| HTTP | Mã lỗi | Khi nào |
| --- | --- | --- |
| 400 | INVALID_PAGINATION | `page` nhỏ hơn 1 hoặc `pageSize` ngoài khoảng 1 đến 40. |
| 404 | CATEGORY_NOT_FOUND | `categoryId` không tồn tại hoặc không thuộc loại ICON_SET. |
| 429 | RATE_LIMITED | Vượt giới hạn tần suất của `AppThrottlerGuard`. |
| 500 | INTERNAL_ERROR | Lỗi máy chủ; app hiển thị thông báo lỗi kèm Retry. |

Phân trang: PAGE, mặc định 20, tối đa 40.

### GET /api/v1/icon-sets/{id} (getIconSetDetail)

Lấy chi tiết bộ biểu tượng: danh sách biểu tượng kèm mã gói ứng dụng gợi ý ghép cho màn Selected Icons và popup Icon Set.

**Tham số path**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| id | string | Có | Mã bộ biểu tượng (`IconSet.id`). |

**Tham số query**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| languageCode | string | Không | [Cần xác nhận] Ngôn ngữ để trả tên bộ. [Cần xác nhận] |

**Phản hồi thành công (200)**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| id | string | Có | Mã bộ biểu tượng. |
| name | string | Có | Tên bộ. |
| icons | array<object> | Có | Danh sách biểu tượng sắp theo `sortOrder`; danh sách ứng dụng đã cài KHÔNG được gửi lên, việc ghép thực hiện trên máy bởi `MatchInstalledAppsUseCase`. |
| ↳ id | string | Có | Mã biểu tượng (`Icon.id`). |
| ↳ thumbnailUrl | string | Có | Ảnh thu nhỏ của biểu tượng. |
| ↳ suggestedPackage | string | Không | Mã gói ứng dụng gợi ý ghép; rỗng nếu không có gợi ý. |
| ↳ sortOrder | integer | Có | Thứ tự hiển thị. |

JSON mẫu:

```json
{
  "id": "is_301",
  "name": "Soft Pink",
  "icons": [
    {
      "id": "icn_11",
      "thumbnailUrl": "string",
      "suggestedPackage": "com.instagram.android",
      "sortOrder": 1
    }
  ]
}
```

**Lỗi**

| HTTP | Mã lỗi | Khi nào |
| --- | --- | --- |
| 404 | ICON_SET_NOT_FOUND | Không tìm thấy bộ biểu tượng theo `id`. |
| 410 | ICON_SET_UNAVAILABLE | Bộ biểu tượng đã gỡ hoặc hết quyền sử dụng. |
| 429 | RATE_LIMITED | Vượt giới hạn tần suất của `AppThrottlerGuard`. |
| 500 | INTERNAL_ERROR | Lỗi máy chủ; app hiển thị thông báo lỗi kèm Retry. |

### GET /api/v1/icon-sets/{id}/icons/full-images (getIconFullImages)

Lấy ảnh biểu tượng đầy đủ chỉ cho các biểu tượng được chọn để tạo lối tắt.

**Tham số path**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| id | string | Có | Mã bộ biểu tượng (`IconSet.id`). |

**Tham số query**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| iconIds | string | Có | Mã các biểu tượng được chọn, phân tách bằng dấu phẩy; tối thiểu 1 mã. |

**Phản hồi thành công (200)**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| items | array<object> | Có | Ảnh đầy đủ của từng biểu tượng được yêu cầu. |
| ↳ id | string | Có | Mã biểu tượng (`Icon.id`). |
| ↳ fullImageUrl | string | Có | Đường dẫn HTTPS ảnh biểu tượng đầy đủ. |
| ↳ fileSizeBytes | integer | Có | Dung lượng ảnh để kiểm tra bộ nhớ trống. |

JSON mẫu:

```json
{
  "items": [
    {
      "id": "icn_11",
      "fullImageUrl": "string",
      "fileSizeBytes": 24576
    }
  ]
}
```

**Lỗi**

| HTTP | Mã lỗi | Khi nào |
| --- | --- | --- |
| 400 | ICON_IDS_REQUIRED | `iconIds` rỗng (chưa có dòng nào được chọn). |
| 400 | INVALID_ICON_IDS | `iconIds` chứa mã không thuộc bộ biểu tượng. |
| 404 | ICON_SET_NOT_FOUND | Không tìm thấy bộ biểu tượng theo `id`. |
| 410 | ICON_SET_UNAVAILABLE | Bộ biểu tượng đã gỡ hoặc hết quyền sử dụng. |
| 429 | RATE_LIMITED | Vượt giới hạn tần suất của `AppThrottlerGuard`. |
| 500 | INTERNAL_ERROR | Lỗi máy chủ; dòng thiếu ảnh tính là thất bại, app hiển thị Retry. |

### GET /api/v1/widget-templates (listWidgetTemplates)

Lấy danh sách mẫu tiện ích theo danh mục kèm loại, kích thước hỗ trợ và cờ hỗ trợ nền ảnh.

**Tham số query**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| categoryId | string | Không | Mã Category; bỏ trống khi xem tất cả. |
| languageCode | string | Có | Ngôn ngữ giao diện để trả tên mẫu. |
| supportsPhotoBackground | boolean | Không | Lọc chỉ các mẫu hỗ trợ nền ảnh (UC-010). |
| page | integer | Không | Số trang, bắt đầu từ 1. |
| pageSize | integer | Không | [Cần xác nhận] Kích thước trang. [Cần xác nhận] |

**Phản hồi thành công (200)**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| items | array<object> | Có | Mẫu tiện ích đã xác nhận quyền sử dụng; rỗng khi danh mục chưa có mẫu. |
| ↳ id | string | Có | Mã mẫu (`WidgetTemplate.id`). |
| ↳ name | string | Có | Tên mẫu theo ngôn ngữ. |
| ↳ thumbnailUrl | string | Có | Ảnh thu nhỏ của mẫu. |
| ↳ widgetType | string | Có | Loại tiện ích: CLOCK, CALENDAR, WEATHER, BATTERY, PHOTO. |
| ↳ supportedSizes | array<string> | Có | Kích thước hỗ trợ: SMALL_2X2, MEDIUM_4X2, LARGE_4X4. |
| ↳ supportsPhotoBackground | boolean | Có | Mẫu có hỗ trợ đổi nền bằng ảnh hay không. |
| ↳ categoryId | string | Có | Mã Category của mẫu. |
| page | integer | Có | Trang hiện tại. |
| pageSize | integer | Có | Kích thước trang đã áp dụng. |
| hasNext | boolean | Có | Còn trang kế tiếp hay không. |

JSON mẫu:

```json
{
  "items": [
    {
      "id": "wt_77",
      "name": "Đồng hồ hồng",
      "thumbnailUrl": "string",
      "widgetType": "CLOCK",
      "supportedSizes": [
        "SMALL_2X2",
        "MEDIUM_4X2",
        "LARGE_4X4"
      ],
      "supportsPhotoBackground": false,
      "categoryId": "string"
    }
  ],
  "page": 1,
  "pageSize": 20,
  "hasNext": false
}
```

**Lỗi**

| HTTP | Mã lỗi | Khi nào |
| --- | --- | --- |
| 400 | INVALID_PAGINATION | `page` nhỏ hơn 1 hoặc `pageSize` ngoài khoảng 1 đến 40. |
| 404 | CATEGORY_NOT_FOUND | `categoryId` không tồn tại hoặc không thuộc loại WIDGET_TEMPLATE. |
| 429 | RATE_LIMITED | Vượt giới hạn tần suất của `AppThrottlerGuard`. |
| 500 | INTERNAL_ERROR | Lỗi máy chủ; app hiển thị thông báo lỗi kèm Retry. |

Phân trang: PAGE, mặc định 20, tối đa 40.

### GET /api/v1/widget-templates/{id}/resources (getWidgetTemplateResources)

Lấy tài nguyên hiển thị của riêng một mẫu tiện ích (ảnh nền, phông chữ, bố cục theo kích thước) khi người dùng nhấn mẫu.

**Tham số path**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| id | string | Có | Mã mẫu (`WidgetTemplate.id`). |

**Phản hồi thành công (200)**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| id | string | Có | Mã mẫu. |
| widgetType | string | Có | Loại tiện ích. |
| supportedSizes | array<string> | Có | Kích thước hỗ trợ; kích thước nhỏ nhất được chọn mặc định trên màn Choose Size Widget. |
| supportsPhotoBackground | boolean | Có | Mẫu có hỗ trợ nền ảnh hay không. |
| resourceBundleUrl | string | Có | Đường dẫn HTTPS gói tài nguyên (ảnh nền, phông chữ, tệp bố cục). |
| resourceSizeBytes | integer | Có | Dung lượng gói tài nguyên để kiểm tra bộ nhớ trống. |
| layouts | array<object> | Có | [Cần xác nhận] Mô tả bố cục theo từng kích thước trong gói tài nguyên. [Cần xác nhận] |
| ↳ sizeCode | string | Có | Mã kích thước. |
| ↳ layoutPath | string | Có | [Cần xác nhận] Đường dẫn tệp bố cục trong gói. [Cần xác nhận] |
| ↳ requiredConfig | array<string> | Có | [Cần xác nhận] Cấu hình bắt buộc của kích thước, ví dụ `city` với tiện ích thời tiết (tiện ích Thời tiết ngoài phạm vi 1.0). [Cần xác nhận] |

JSON mẫu:

```json
{
  "id": "wt_77",
  "widgetType": "CLOCK",
  "supportedSizes": [
    "SMALL_2X2",
    "MEDIUM_4X2"
  ],
  "supportsPhotoBackground": false,
  "resourceBundleUrl": "string",
  "resourceSizeBytes": 356000,
  "layouts": [
    {
      "sizeCode": "SMALL_2X2",
      "layoutPath": "layouts/small.json",
      "requiredConfig": [
        "city"
      ]
    }
  ]
}
```

**Lỗi**

| HTTP | Mã lỗi | Khi nào |
| --- | --- | --- |
| 404 | WIDGET_TEMPLATE_NOT_FOUND | Không tìm thấy mẫu theo `id`. |
| 410 | WIDGET_TEMPLATE_UNAVAILABLE | Mẫu đã gỡ hoặc hết quyền sử dụng. |
| 429 | RATE_LIMITED | Vượt giới hạn tần suất của `AppThrottlerGuard`. |
| 500 | INTERNAL_ERROR | Lỗi máy chủ; app giữ màn Widget và hiển thị Retry. |

### GET /api/v1/icon-styles (listIconStyles)

Lấy danh sách mẫu Icon Style (kiểu ký hiệu) cho màn DIY Icons; app lưu vào bộ nhớ đệm và chỉ tải ảnh mẫu chưa có trên máy. Do `CatalogController` xử lý, đọc bảng `IconStyle` qua `PrismaService`.

**Tham số query**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| page | integer | Không | [Cần xác nhận] Số trang, bắt đầu từ 1; mặc định 1. [Cần xác nhận] |
| pageSize | integer | Không | [Cần xác nhận] Số mẫu mỗi trang, mặc định 50, tối đa 100. [Cần xác nhận] |

**Phản hồi thành công (200)**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| items | array<object> | Có | Danh sách mẫu kiểu biểu tượng đang ở trạng thái phát hành, sắp theo `sortOrder` tăng dần. |
| ↳ id | string | Có | Mã mẫu kiểu (`IconStyle.id`); app dùng để so với mẫu đã có trên máy và lưu vào `DiyDesign.configJson`. |
| ↳ imageUrl | string (URL) | Có | Đường dẫn ảnh mẫu kiểu ký hiệu (`IconStyle.imageUrl`). |
| ↳ sortOrder | integer | Có | Thứ tự hiển thị trong dãy Icon Style. |
| page | integer | Có | [Cần xác nhận] Trang hiện tại. [Cần xác nhận] |
| pageSize | integer | Có | [Cần xác nhận] Số mục mỗi trang. [Cần xác nhận] |
| total | integer | Có | [Cần xác nhận] Tổng số mẫu kiểu đang phát hành. [Cần xác nhận] |

JSON mẫu:

```json
{
  "items": [
    {
      "id": "style_chat_bubble",
      "imageUrl": "https://cdn.example.com/icon-styles/style_chat_bubble.png",
      "sortOrder": 3
    }
  ],
  "page": 1,
  "pageSize": 50,
  "total": 24
}
```

**Lỗi**

| HTTP | Mã lỗi | Khi nào |
| --- | --- | --- |
| 400 | INVALID_PAGINATION | `page` nhỏ hơn 1 hoặc `pageSize` ngoài khoảng 1..100. |
| 429 | RATE_LIMITED | [Cần xác nhận] Vượt giới hạn tần suất của `AppThrottlerGuard`. |
| 500 | INTERNAL_ERROR | Lỗi máy chủ khi đọc dữ liệu; app giữ mẫu đã có trên máy, vị trí mẫu thiếu hiển thị thông báo kèm Retry. |

Phân trang: PAGE, mặc định 50, tối đa 100.

### GET /api/v1/policies (listPolicyDocuments)

Lấy nội dung chính sách quyền riêng tư và điều khoản sử dụng theo mã ngôn ngữ giao diện; thiếu bản dịch thì trả bản tiếng Anh. App gọi qua `PolicyRemoteDataSource` (Ktor Client `HttpClient`, HTTPS) khi bộ nhớ đệm `PolicyDocumentCache` chưa có dữ liệu; backend xử lý tại `PolicyController` -> `PolicyService` -> `PrismaService` (bảng `PolicyDocument`), có `AppThrottlerGuard` giới hạn tần suất. Các use case UC-016, UC-017, UC-018, UC-020 và phần Trợ giúp, quyền, tùy chọn dữ liệu của UC-019 xử lý hoàn toàn trên máy hoặc qua SDK nên không cần API backend.

**Tham số query**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| languageCode | string | Có | Mã ngôn ngữ giao diện đang dùng; phải thuộc danh sách 11 ngôn ngữ hỗ trợ. Nếu không có bản dịch thì backend trả bản tiếng Anh. |

**Phản hồi thành công (200)**

| Tên | Kiểu | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| items | array<PolicyDocument> | Có | Danh sách tài liệu gồm chính sách quyền riêng tư và điều khoản sử dụng; app lưu vào `PolicyDocumentCache` và các lần sau đọc từ bộ nhớ đệm, không gọi lại. |
| ↳ id | string | Có | Mã tài liệu trong bảng `PolicyDocument`. |
| ↳ docType | string | Có | [Cần xác nhận] Loại tài liệu, giá trị đề xuất: `PRIVACY_POLICY`, `TERMS_OF_USE`. [Cần xác nhận] |
| ↳ languageCode | string | Có | Mã ngôn ngữ thực tế của nội dung trả về; bằng `en` khi ngôn ngữ yêu cầu thiếu bản dịch. |
| ↳ version | string | Có | [Cần xác nhận] Số phiên bản tài liệu, dùng để app nhận biết nội dung trong bộ nhớ đệm. SRS chưa nêu cơ chế làm mới bộ nhớ đệm khi tài liệu đổi phiên bản. [Cần xác nhận] |
| ↳ content | string | Có | [Cần xác nhận] Nội dung tài liệu; SRS chưa nêu định dạng (văn bản thuần, Markdown hay HTML). [Cần xác nhận] |
| ↳ updatedAt | string(date-time) | Có | [Cần xác nhận] Thời điểm cập nhật tài liệu gần nhất theo chuẩn ISO 8601. [Cần xác nhận] |

JSON mẫu:

```json
{
  "items": [
    {
      "id": "pol_01",
      "docType": "PRIVACY_POLICY",
      "languageCode": "vi",
      "version": 2026.1,
      "content": "Chính sách quyền riêng tư của Themes Pack...",
      "updatedAt": "2026-11-01T00:00:00Z"
    }
  ]
}
```

**Lỗi**

| HTTP | Mã lỗi | Khi nào |
| --- | --- | --- |
| 400 | INVALID_LANGUAGE_CODE | Thiếu `languageCode` hoặc mã không thuộc danh sách ngôn ngữ hỗ trợ. |
| 404 | POLICY_NOT_FOUND | Không có tài liệu chính sách nào, kể cả bản tiếng Anh dự phòng. |
| 429 | TOO_MANY_REQUESTS | [Cần xác nhận] Vượt giới hạn tần suất của `AppThrottlerGuard`; app hiển thị thông báo lỗi kèm Retry. |
| 500 | INTERNAL_SERVER_ERROR | Lỗi máy chủ khi đọc dữ liệu; app ẩn Loading, hiển thị thông báo lỗi kèm Retry. |

## 8. Luồng xử lý theo use case

### UC-001 - Khởi động lần đầu và chọn ngôn ngữ

*UC-001: Khởi động lần đầu và chọn ngôn ngữ*

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant SP as SplashScreen
  participant SVM as StartupViewModel
  participant SPR as StartupPrefsRepository
  participant DS as PreferencesDataStore
  participant WB as WelcomeBackScreen
  participant LS as LanguageScreen
  participant LVM as LanguageViewModel
  participant OB as OnboardingScreen
  participant OVM as OnboardingViewModel
  participant CR as CatalogRepository
  participant CRD as CatalogRemoteDataSource
  participant TC as ThemeController
  participant TS as ThemeService
  participant PS as PrismaService
  participant AN as AnalyticsDataSource
  participant HS as HomeScreen
  participant TIS as ThemeInstallScreen
  U->>SP: Mở ứng dụng
  SP->>SVM: Bắt đầu khởi tạo, chạy logo và tiến trình
  SVM->>SPR: Đọc cấu hình khởi đầu
  SPR->>DS: Đọc mã ngôn ngữ và cờ giới thiệu
  DS-->>SPR: Cấu hình đã lưu
  SPR-->>SVM: Trạng thái khởi đầu
  opt Khởi tạo quá 2 giây
    SP-->>U: Dừng lặp hiệu ứng, chuyển ngay khi xong
  end
  alt Đã lưu ngôn ngữ và hoàn tất giới thiệu
    SVM-->>SP: Điều hướng Home
    opt Quay lại sau thời gian dài
      SP->>WB: Hiển thị Welcome Back!
      U->>WB: Nhấn Explore Now
    end
    SP->>HS: Mở Home
  else Đã lưu ngôn ngữ, chưa xong giới thiệu
    SP->>OB: Mở OB 1
  else Lần mở đầu tiên
    SP->>LS: Mở Languages, chọn sẵn ngôn ngữ thiết bị
    U->>LS: Chọn ngôn ngữ và nhấn Save
    LS->>LVM: Lưu ngôn ngữ, khóa nút Save
    LVM->>SPR: Lưu mã ngôn ngữ hợp lệ
    SPR->>DS: Ghi mã ngôn ngữ
    LVM->>AN: Ghi sự kiện hoàn tất Languages
    LVM-->>LS: Đổi ngôn ngữ giao diện ngay
    LS->>OB: Mở OB 1
  end
  opt Nhấn Bỏ qua tại OB 1 hoặc OB 2
    U->>OB: Nhấn Bỏ qua
    OB->>OVM: Đánh dấu bỏ qua giới thiệu
    OVM->>SPR: Lưu cờ đã bỏ qua
    OVM->>AN: Ghi sự kiện bỏ qua giới thiệu
    OB->>HS: Mở Home
  end
  U->>OB: Nhấn Next tại OB 1
  U->>OB: Chọn một phong cách tại OB 2, nhấn Next
  OB->>OVM: Lưu phong cách đã chọn
  OVM->>SPR: Ghi phong cách đã chọn
  OVM->>CR: Lấy Chủ đề gợi ý
  CR->>CRD: Gọi API gợi ý
  CRD->>TC: GET /api/v1/themes/recommendations
  TC->>TS: Lấy gợi ý theo phong cách và ngôn ngữ
  TS->>PS: Truy vấn Theme theo styleTag
  PS-->>TS: Danh sách Theme
  TS-->>TC: Mã, tên, ảnh xem trước
  alt Thành công
    TC-->>CRD: 200 danh sách gợi ý
    CRD-->>CR: Danh sách Chủ đề gợi ý
    CR-->>OVM: Danh sách Chủ đề gợi ý
    OVM-->>OB: Hiển thị thẻ Chủ đề, bật Get Theme
  else Mất mạng, API lỗi hoặc quá 15 giây
    CRD-->>OVM: Lỗi tải gợi ý
    OVM-->>OB: Hiển thị lỗi kèm Retry, Go to Home vẫn bật
    U->>OB: Nhấn Retry để tải lại
  end
  alt Nhấn Go to Home
    U->>OB: Nhấn Go to Home
    OB->>OVM: Đánh dấu hoàn tất giới thiệu
    OVM->>SPR: Lưu cờ hoàn tất
    OVM->>AN: Ghi sự kiện hoàn tất giới thiệu
    OB->>HS: Mở Home
  else Nhấn Get Theme
    U->>OB: Nhấn Get Theme, khóa nút
    OB->>OVM: Đánh dấu hoàn tất giới thiệu
    OVM->>SPR: Lưu cờ hoàn tất
    OB->>TIS: Mở chi tiết Chủ đề đang ở giữa
  end
```

### UC-002 - Cấp quyền theo ngữ cảnh

*UC-002: Cấp quyền theo ngữ cảnh*

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant CSW as ChooseSizeWidgetScreen
  participant WVM as WidgetViewModel
  participant LPVM as LocationPermissionViewModel
  participant PRS as PermissionRationaleSheet
  participant LDS as LocationDataSource
  U->>CSW: Nhấn Áp dụng ở mẫu tiện ích thời tiết
  CSW->>WVM: Yêu cầu thêm tiện ích thời tiết
  WVM->>LPVM: Kiểm tra quyền vị trí gần đúng
  LPVM->>LDS: Đọc trạng thái ACCESS_COARSE_LOCATION từ hệ thống
  LDS-->>LPVM: Trạng thái quyền hiện tại
  alt Đã cấp quyền
    LPVM-->>WVM: Tiếp tục thêm tiện ích, không hỏi quyền
  else Đã bị từ chối vĩnh viễn
    LPVM->>PRS: Hiển thị hướng dẫn, nút Mở cài đặt và nhập thành phố
    opt Nhấn Mở cài đặt
      U->>PRS: Nhấn Mở cài đặt
      PRS->>LDS: Mở trang cài đặt ứng dụng của hệ thống
      U->>CSW: Quay lại ứng dụng
      CSW->>LPVM: Kiểm tra lại quyền khi về tiền cảnh
      LPVM->>LDS: Đọc lại trạng thái quyền
      alt Đã bật quyền trong cài đặt
        LPVM-->>WVM: Tiếp tục thêm tiện ích
      else Vẫn chưa có quyền
        LPVM-->>CSW: Hiển thị ô nhập thành phố, không hỏi lặp
      end
    end
  else Chưa cấp quyền
    LPVM->>PRS: Hiển thị màn giải thích lý do
    alt Nhấn Tiếp tục
      U->>PRS: Nhấn Tiếp tục
      PRS->>LPVM: Yêu cầu quyền, khóa nút Tiếp tục
      LPVM->>LDS: Mở hộp thoại quyền ACCESS_COARSE_LOCATION
      alt Người dùng cho phép
        LDS-->>LPVM: Đã cấp quyền
        LPVM-->>WVM: Tiếp tục thêm tiện ích tại bước đang dừng
      else Người dùng từ chối
        LDS-->>LPVM: Bị từ chối
        LPVM-->>CSW: Chuyển sang ô nhập thành phố thủ công
      end
    else Nhấn Để sau
      U->>PRS: Nhấn Để sau
      PRS-->>CSW: Đóng giải thích, hiển thị ô nhập thành phố
    else Nhấn Back
      U->>PRS: Nhấn Back
      PRS-->>CSW: Đóng giải thích, giữ mẫu và kích thước
    end
  end
```

### UC-003 - Duyệt danh sách Chủ đề

*UC-003: Duyệt danh sách Chủ đề*

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant HS as HomeScreen
  participant HVM as HomeViewModel
  participant CR as CatalogRepository
  participant DB as ThemesPackDatabase
  participant CRD as CatalogRemoteDataSource
  participant CC as CatalogController
  participant CS as CatalogService
  participant TC as ThemeController
  participant TS as ThemeService
  participant SC as SearchController
  participant SSV as SearchService
  participant PS as PrismaService
  participant NI as NoInternetScreen
  participant SS as SearchScreen
  participant SVM as SearchViewModel
  participant TCS as ThemeCategoryScreen
  participant TIS as ThemeInstallScreen
  participant AN as AnalyticsDataSource
  U->>HS: Vào Home
  HS->>HVM: Tải dữ liệu Home, hiển thị khung chờ
  HVM->>CR: Lấy danh mục, banner và Chủ đề
  CR->>CRD: Gọi API Home
  CRD->>CC: GET /api/v1/catalog/home
  CC->>CS: Lấy danh mục và Chủ đề nổi bật
  CS->>PS: Truy vấn Category và Theme nổi bật
  CC-->>CRD: Danh mục và banner
  CRD->>TC: GET /api/v1/themes
  TC->>TS: Lọc theo danh mục đầu, trang 1
  TS->>PS: Truy vấn Theme đã xác nhận quyền, đủ ThemeComponent
  alt Thành công
    TC-->>CRD: Danh sách Theme và cờ còn trang
    CR->>DB: Lưu CachedCategory và CachedContent
    HVM-->>HS: Hiển thị banner, tab đầu và lưới 3 cột
  else Ngoại tuyến có bộ nhớ đệm
    CR->>DB: Đọc CachedCategory và CachedContent
    HVM-->>HS: Hiển thị bản đệm kèm thông báo ngoại tuyến
  else Ngoại tuyến không có bộ nhớ đệm
    HS->>NI: Hiển thị Whoops!, Go setting, Retry
  else API lỗi hoặc quá 15 giây
    HVM-->>HS: Hiển thị lỗi kèm Retry
  end
  U->>HS: Chọn một tab Category
  HS->>HVM: Đổi danh mục, hủy yêu cầu cũ
  HVM->>CR: Lấy Chủ đề theo mã danh mục
  CR->>CRD: GET /api/v1/themes
  alt Danh mục rỗng
    HVM-->>HS: Thông báo chưa có nội dung, nút xem tất cả
  else Có Chủ đề
    HVM-->>HS: Hiển thị lưới của danh mục
  end
  U->>HS: Cuộn tới cuối lưới
  HVM->>CR: Tải trang kế tiếp qua GET /api/v1/themes
  opt Lỗi khi tải thêm
    HVM-->>HS: Dòng lỗi cuối lưới kèm Retry, giữ dữ liệu cũ
  end
  opt Kéo xuống làm mới
    HVM->>CR: Tải lại danh mục đang chọn
    CR->>DB: Thay bản đệm CachedContent
  end
  opt Tìm kiếm
    U->>SS: Nhấn biểu tượng tìm kiếm
    SS->>SVM: Tải gợi ý từ khóa
    SVM->>CR: Lấy gợi ý
    CR->>CRD: GET /api/v1/search/suggestions
    U->>SS: Nhập từ khóa
    SVM->>CR: Tìm theo từ khóa đã bỏ khoảng trắng
    CR->>CRD: GET /api/v1/search
    CRD->>SC: Gửi từ khóa và mã ngôn ngữ
    SC->>SSV: Tìm theo ba nhóm Themes, Icon, Widget
    SSV->>PS: Truy vấn ContentTranslation và SearchKeyword
    alt Có kết quả
      SVM-->>SS: Hiển thị ba nhóm kết quả
    else Không khớp
      SVM-->>SS: Mỗi nhóm hiển thị No result
    else Mất kết nối
      SVM-->>SS: Thông báo cần mạng kèm Retry, giữ từ khóa
    end
    opt Nhấn mũi tên xem thêm của một nhóm
      SVM->>CR: Lấy danh sách đầy đủ của nhóm
      CR->>CRD: GET /api/v1/search/groups/{contentType}
    end
    U->>SS: Nhấn một Chủ đề nhóm Themes
    SS->>TCS: Mở màn Name of category
  end
  U->>HS: Nhấn một Chủ đề trong lưới
  HS->>TCS: Mở màn Name of category
  TCS-->>U: Lớp hướng dẫn vuốt ở lần đầu
  U->>TCS: Vuốt trái phải rồi nhấn Get Theme
  TCS->>AN: Ghi sự kiện mở chi tiết Chủ đề
  TCS->>TIS: Mở chi tiết Chủ đề đang ở giữa, khóa nút
```

### UC-004 - Áp dụng tất cả một Chủ đề

*UC-004: Áp dụng tất cả một Chủ đề*

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant H as Hệ thống
  participant TIS as ThemeInstallScreen
  participant TIVM as ThemeInstallViewModel
  participant AAS as ApplyAllScreen
  participant AAVM as ApplyAllViewModel
  participant ORC as ApplyAllOrchestrator
  participant CAU as CheckAvailabilityUseCase
  participant CR as CatalogRepository
  participant CRD as CatalogRemoteDataSource
  participant TC as ThemeController
  participant RFR as ResourceFileRepository
  participant ASR as ApplySessionRepository
  participant SWU as SetWallpaperUseCase
  participant PSU as PinShortcutUseCase
  participant PWU as PinWidgetUseCase
  participant RAU as RecordAppliedItemUseCase
  participant NI as NoInternetScreen
  participant AN as AnalyticsDataSource
  U->>TIS: Nhấn Apply all
  TIS->>TIVM: Khóa nút, hiển thị Loading
  TIVM->>CAU: Kiểm tra khả dụng và dung lượng
  CAU->>CR: Lấy thông tin khả dụng Chủ đề
  CR->>CRD: Gọi API chi tiết
  CRD->>TC: GET /api/v1/themes/{id}
  TC-->>CRD: Khả dụng từng thành phần, kích thước tài nguyên
  CAU->>RFR: Kiểm tra dung lượng trống
  alt Không đủ dung lượng
    TIVM-->>TIS: Báo không đủ dung lượng, giữ màn Install
  else Mất kết nối và không có bộ nhớ đệm
    TIS->>NI: Hiển thị Whoops! kèm Go setting
  else Hợp lệ
    TIS->>AAS: Mở bảng tóm tắt, chọn sẵn thành phần khả dụng
  end
  U->>AAS: Chọn thành phần, đích hình nền, nhấn Bắt đầu
  AAS->>AAVM: Bắt đầu luồng
  AAVM->>ORC: Chạy tuần tự Hình nền, Biểu tượng, Tiện ích
  ORC->>ASR: Tạo ApplySession và ApplySessionItem
  ORC->>AN: Ghi sự kiện bắt đầu luồng
  ORC->>CAU: Kiểm tra lại khả dụng
  opt Hình nền được chọn
    ORC->>CR: Lấy ảnh hình nền đầy đủ
    CR->>CRD: GET /api/v1/themes/{id}/resources
    CR->>RFR: Lưu ResourceFile
    ORC->>SWU: Đặt hình nền theo đích đã chọn
    SWU->>H: Yêu cầu đặt hình nền
    H-->>SWU: Kết quả theo từng đích
    ORC->>RAU: Ghi AppliedItem cho đích thành công
  end
  opt Biểu tượng được chọn
    ORC->>CR: Lấy ảnh biểu tượng qua GET /api/v1/themes/{id}/resources
    loop Mỗi ứng dụng đã khớp
      ORC->>PSU: Tạo lối tắt, cập nhật tiến độ
      PSU->>H: Yêu cầu ghim lối tắt
      H->>U: Hộp thoại xác nhận ghim
      alt Người dùng nhấn thêm
        H-->>PSU: Đã ghim
        ORC->>RAU: Ghi AppliedItem ngay
      else Người dùng nhấn Hủy
        ORC->>ASR: Đánh dấu mục chưa hoàn tất
      end
    end
  end
  opt Tiện ích được chọn
    loop Mỗi tiện ích theo kích thước mặc định
      opt Tiện ích thời tiết thiếu quyền và thành phố
        AAS-->>U: Xin quyền theo UC-002 hoặc nhập thành phố
      end
      ORC->>PWU: Chuẩn bị cấu hình và ghim tiện ích
      PWU->>H: Yêu cầu ghim tiện ích
      H->>U: Hộp thoại xác nhận ghim
      alt Người dùng nhấn thêm
        ORC->>RAU: Ghi AppliedItem ngay
      else Người dùng nhấn Hủy
        PWU->>RFR: Xóa cấu hình đã chuẩn bị
        ORC->>ASR: Đánh dấu mục chưa hoàn tất
      end
    end
  end
  opt Mất mạng hoặc quá 15 giây khi lấy tài nguyên
    ORC->>ASR: Thành phần hiện tại Thất bại, chuyển phần kế tiếp
  end
  opt Nhấn Bỏ qua, Dừng hoặc Back
    U->>AAS: Nhấn Dừng và xác nhận trong hộp thoại
    ORC->>ASR: Phần chưa xử lý gắn Đã bỏ qua
  end
  ORC->>ASR: Kết thúc ApplySession
  ORC->>AN: Ghi sự kiện kết thúc kèm loại kết quả
  AAVM-->>AAS: Màn kết quả với nhãn từng thành phần
  opt Nhấn Thử lại một thành phần
    U->>AAS: Nhấn Thử lại, chạy riêng theo UC-006
  end
  U->>AAS: Đóng màn kết quả
  AAS->>TIS: Quay về Install, phần thành công hiển thị Applied
```

### UC-005 - Áp dụng từng thành phần của Chủ đề

*UC-005: Áp dụng từng thành phần của Chủ đề*

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant H as Hệ thống
  participant TIS as ThemeInstallScreen
  participant TIVM as ThemeInstallViewModel
  participant CSW as ChooseSizeWidgetScreen
  participant CR as CatalogRepository
  participant CRD as CatalogRemoteDataSource
  participant TC as ThemeController
  participant RFR as ResourceFileRepository
  participant SWU as SetWallpaperUseCase
  participant PSU as PinShortcutUseCase
  participant PWU as PinWidgetUseCase
  participant WIR as WidgetInstanceRepository
  participant RAU as RecordAppliedItemUseCase
  participant NI as NoInternetScreen
  U->>TIS: Nhấn tab Wallpapers, Icons hoặc Widget
  TIS->>TIVM: Tải nội dung tab
  TIVM->>CR: Lấy trạng thái khả dụng
  alt Ngoại tuyến thiếu tài nguyên
    TIS->>NI: Hiển thị Whoops! kèm Go setting
  else Thành phần không khả dụng
    TIVM-->>TIS: Khóa nút Apply kèm lý do
  else Khả dụng
    TIVM-->>TIS: Hiển thị Apply hoặc Applied
  end
  alt Tab Wallpapers
    U->>TIS: Nhấn Apply, chọn đích trong bảng Set As
    TIVM->>CR: Chỉ lấy ảnh hình nền đầy đủ
    CR->>CRD: GET /api/v1/themes/{id}/resources
    CRD->>TC: Mã Chủ đề và loại thành phần
    CR->>RFR: Lưu ResourceFile
    TIVM->>SWU: Đặt hình nền theo đích
    SWU->>H: Yêu cầu đặt hình nền
    alt Đặt thành công mọi đích
      TIVM->>RAU: Ghi AppliedItem, cập nhật appliedAt nếu trùng
      TIVM-->>TIS: Applied và toast đặt hình nền thành công
    else Chỉ đặt được một đích
      TIVM->>RAU: Ghi AppliedItem cho đích đã đặt
      TIVM-->>TIS: Báo đích thất bại kèm Retry
    else Thất bại
      TIVM-->>TIS: Giữ hình nền hiện tại, lỗi kèm Retry
    end
  else Tab Icons
    U->>TIS: Tích dòng rồi nhấn Install selected icons hoặc Apply một dòng
    TIVM->>CR: Chỉ lấy ảnh biểu tượng đã chọn
    CR->>CRD: GET /api/v1/themes/{id}/resources
    loop Mỗi dòng biểu tượng
      TIVM->>PSU: Tạo hoặc cập nhật lối tắt
      PSU->>H: Yêu cầu ghim lối tắt
      H->>U: Hộp thoại xác nhận
      alt Người dùng nhấn thêm
        TIVM->>RAU: Ghi AppliedItem
        TIVM-->>TIS: Dòng chuyển Applied, toast thêm lối tắt
      else Hủy hoặc không hỗ trợ ghim
        TIVM-->>TIS: Dòng giữ Apply, báo chưa hoàn tất
      end
    end
  else Tab Widget
    U->>TIS: Nhấn một mẫu tiện ích
    TIS->>CSW: Mở Choose Size Widget
    U->>CSW: Chọn kích thước, nhấn Add Widget
    opt Tiện ích thời tiết chưa có quyền vị trí
      CSW-->>U: Xin quyền theo UC-002 hoặc nhập thành phố
    end
    TIVM->>CR: Lấy tài nguyên mẫu tiện ích
    CR->>CRD: GET /api/v1/themes/{id}/resources
    TIVM->>PWU: Chuẩn bị cấu hình và ghim tiện ích
    PWU->>WIR: Lưu WidgetInstance và cấu hình riêng
    PWU->>H: Yêu cầu ghim tiện ích
    alt Ghim thành công
      TIVM->>RAU: Ghi AppliedItem
      TIVM-->>CSW: Đóng bảng, báo thêm thành công
    else Màn hình chính hết chỗ
      PWU->>WIR: Xóa cấu hình đã chuẩn bị
      TIVM-->>CSW: Gợi ý dọn chỗ hoặc chọn cỡ nhỏ hơn
    else Trình khởi chạy không hỗ trợ
      TIVM-->>CSW: Hướng dẫn thêm từ danh sách tiện ích
    end
  end
  opt Mất kết nối, quá 15 giây hoặc thiếu bộ nhớ
    TIVM->>RFR: Xóa tài nguyên tải dở
    TIVM-->>TIS: Ẩn Loading, lỗi kèm Retry, giữ trạng thái trước
  end
```

### UC-006 - Thử lại thành phần chưa hoàn tất

*UC-006: Thử lại thành phần chưa hoàn tất*

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant Scr as ApplyAllScreen
  participant Inst as ThemeInstallScreen
  participant NoNet as NoInternetScreen
  participant Perm as PermissionRationaleSheet
  participant VM as ApplyAllViewModel
  participant Orc as ApplyAllOrchestrator
  participant Chk as CheckAvailabilityUseCase
  participant Cat as CatalogRepository
  participant Rds as CatalogRemoteDataSource
  participant Ctl as ThemeController
  participant Svc as ThemeService
  participant Db as PrismaService
  participant Res as ResourceFileRepository
  participant Wp as SetWallpaperUseCase
  participant Pin as PinShortcutUseCase
  participant PinW as PinWidgetUseCase
  participant Rec as RecordAppliedItemUseCase
  participant Sess as ApplySessionRepository
  U->>Scr: Nhấn Thử lại cạnh thành phần
  Scr->>VM: retryComponent(componentType)
  VM->>VM: Kiểm tra nhãn hợp lệ, khóa nút Thử lại
  VM-->>Scr: Hiển thị Loading cạnh thành phần
  VM->>Orc: retry(sessionId, componentType)
  Orc->>Sess: Đọc ApplySessionItem chưa thành công
  Orc->>Chk: Kiểm tra khả dụng và dung lượng trống
  Chk->>Cat: Lấy tài nguyên các mục chưa thành công
  Cat->>Rds: Gọi API kèm componentType và mã mục
  Rds->>Ctl: GET /api/v1/themes/{id}/resources
  Ctl->>Svc: Lấy tài nguyên theo mục
  Svc->>Db: Truy vấn Theme và ThemeComponent
  Db-->>Svc: Dữ liệu thành phần
  Svc-->>Ctl: Tài nguyên và trạng thái khả dụng
  Ctl-->>Rds: 200 JSON
  Rds-->>Cat: Danh sách tài nguyên
  Cat-->>Chk: Kết quả kiểm tra
  Chk-->>Orc: Kết quả khả dụng
  alt Thành phần không còn khả dụng
    Orc-->>VM: Không khả dụng kèm lý do
    VM-->>Scr: Nhãn Không khả dụng, vô hiệu hóa Thử lại
  else Mất kết nối hoặc quá 15 giây
    Orc-->>VM: Lỗi mạng hoặc hết thời gian chờ
    VM-->>Scr: Ẩn Loading, thông báo lỗi kèm Retry, giữ nhãn cũ
  else Ngoại tuyến và chưa có tài nguyên trên máy
    VM-->>NoNet: Mở màn Whoops!
    U->>NoNet: Nhấn Go setting để mở cài đặt mạng
  else Khả dụng
    Orc->>Res: Lưu ResourceFile của mục cần thử lại
    alt Hình nền
      Orc-->>Scr: Bảng Set As chỉ gồm đích chưa đặt
      U->>Scr: Chọn đích cần đặt lại
      Scr->>Orc: Đích đã chọn
      Orc->>Wp: Đặt hình nền cho đích còn lại
      Wp-->>Orc: Kết quả từng đích
    else Biểu tượng
      Orc->>Pin: Ghim lần lượt lối tắt chưa thành công
      Pin-->>U: Hộp thoại ghim của hệ thống
      U->>Pin: Nhấn thêm hoặc Hủy
      Pin-->>Orc: Xác nhận hoặc chưa hoàn tất
    else Tiện ích
      opt Thời tiết chưa có quyền vị trí và thành phố
        Orc-->>Perm: Hiển thị màn giải thích quyền vị trí
        U->>Perm: Tiếp tục cấp quyền hoặc Để sau nhập thành phố
        Perm-->>Orc: Vị trí gần đúng hoặc tên thành phố
      end
      Orc->>PinW: Ghim lần lượt tiện ích chưa thành công
      PinW-->>U: Hộp thoại ghim của hệ thống
      U->>PinW: Nhấn thêm hoặc Hủy
      PinW-->>Orc: Xác nhận hoặc chưa hoàn tất
    end
    alt Có ít nhất một mục thành công
      Orc->>Rec: Ghi mục thành công vào Của tôi
      Rec->>Rec: Upsert AppliedItem theo dedupeKey
      Orc->>Sess: Cập nhật trạng thái ApplySessionItem
      Orc-->>VM: Số mục thành công và thất bại
      VM-->>Scr: Nhãn Thành công hoặc Thành công một phần
    else Không mục nào thành công
      Orc-->>VM: Thất bại kèm lý do ngắn
      VM-->>Scr: Giữ nhãn Thất bại và nút Thử lại
    end
  end
  U->>Scr: Nhấn nút đóng màn kết quả
  Scr->>Inst: Quay về màn Install
  Inst-->>U: Phần vừa thử lại thành công hiển thị Applied
```

### UC-007 - Đặt hình nền từ thư viện

*UC-007: Đặt hình nền từ thư viện*

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant Home as HomeScreen
  participant Scr as WallpaperLibraryScreen
  participant NoNet as NoInternetScreen
  participant VM as WallpaperViewModel
  participant Repo as WallpaperRepository
  participant Rds as CatalogRemoteDataSource
  participant CCtl as CatalogController
  participant WCtl as WallpaperController
  participant Svc as ContentService
  participant Db as PrismaService
  participant Res as ResourceFileRepository
  participant Set as SetWallpaperUseCase
  participant Sys as WallpaperSystemDataSource
  participant Rec as RecordAppliedItemUseCase
  participant Applied as AppliedItemRepository
  U->>Home: Nhấn Wallpaper
  Home->>Scr: Mở màn Wallpaper
  Scr->>VM: loadLibrary()
  VM->>Repo: Lấy danh mục và trang hình nền đầu
  Repo->>Rds: Gọi danh mục theo ngôn ngữ
  Rds->>CCtl: GET /api/v1/categories
  CCtl-->>Rds: Danh sách Category
  Rds->>WCtl: GET /api/v1/wallpapers
  WCtl->>Svc: Lọc Wallpaper theo danh mục và trang
  Svc->>Db: Truy vấn Wallpaper đã xác nhận quyền
  Db-->>Svc: Danh sách Wallpaper
  Svc-->>WCtl: Mã, ảnh thu nhỏ, cờ trang kế tiếp
  WCtl-->>Rds: 200 JSON
  Rds-->>Repo: Dữ liệu thư viện
  Repo->>Repo: Lưu CachedCategory và CachedContent
  alt Mất kết nối và chưa có bộ nhớ đệm
    VM-->>NoNet: Mở màn Whoops! kèm Retry, Go setting
  else Lỗi API hoặc quá 15 giây
    VM-->>Scr: Thông báo lỗi kèm Retry
  else Thành công
    VM-->>Scr: Category đầu tiên được chọn, lưới ảnh thu nhỏ
  end
  U->>Scr: Chọn Category và nhấn một hình nền
  Scr->>VM: openPreview(wallpaperId)
  VM->>Repo: Lấy ảnh đầy đủ theo độ phân giải
  Repo->>Rds: Gọi ảnh đầy đủ
  Rds->>WCtl: GET /api/v1/wallpapers/{id}/full-image
  WCtl-->>Rds: Đường dẫn ảnh đầy đủ, trạng thái khả dụng
  Repo->>Res: Lưu ResourceFile ảnh đầy đủ
  alt Lỗi tải ảnh hoặc ngoại tuyến chưa có ảnh
    VM-->>Scr: Khóa Set Wallpaper, lỗi kèm Retry
  else Thiết bị chặn đặt hình nền
    VM-->>Scr: Vô hiệu hóa Set Wallpaper kèm lý do
  else Ảnh tải xong
    VM-->>Scr: Set Wallpaper active
  end
  U->>Scr: Nhấn Set Wallpaper
  VM->>Sys: Lấy tập đích thiết bị hỗ trợ
  Sys-->>VM: Home screen, Lock screen, Both
  VM-->>Scr: Bảng Set As chỉ gồm đích hỗ trợ
  alt Nhấn X trên bảng Set As
    Scr-->>U: Đóng bảng, hình nền thiết bị không đổi
  else Chọn đích
    U->>Scr: Chọn Home screen, Lock screen hoặc Both
    Scr->>VM: applyWallpaper(target)
    VM-->>Scr: Lớp phủ Processing..., khóa nút
    VM->>Set: Cắt ảnh theo tỷ lệ màn hình và đặt
    Set->>Set: Kiểm tra dung lượng trống
    Set->>Sys: Đặt Màn hình chính rồi Màn hình khóa
    Sys-->>Set: Kết quả từng đích
    alt Có ít nhất một đích thành công
      Set->>Rec: Ghi mục Hình nền kèm đích thực tế
      Rec->>Applied: Upsert AppliedItem theo dedupeKey
      Set-->>VM: Kết quả từng đích
      VM-->>Scr: Màn Wallpaper Set!, báo đích thất bại nếu có
    else Không đích nào thành công hoặc thiếu bộ nhớ
      Set->>Res: Xóa tài nguyên dở dang
      Set-->>VM: Thất bại
      VM-->>Scr: Ẩn Processing..., lỗi kèm Retry
    end
  end
  opt Nhấn Discover more
    U->>Scr: Nhấn Discover more
    Scr->>Home: Quay về màn Home
  end
```

### UC-008 - Đổi biểu tượng bằng lối tắt

*UC-008: Đổi biểu tượng bằng lối tắt*

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant Home as HomeScreen
  participant Lib as IconSetLibraryScreen
  participant Sel as SelectedIconsScreen
  participant App as SelectAppScreen
  participant NoNet as NoInternetScreen
  participant VM as IconSetViewModel
  participant Repo as IconSetRepository
  participant Rds as CatalogRemoteDataSource
  participant Ctl as IconSetController
  participant Svc as ContentService
  participant Db as PrismaService
  participant Match as MatchInstalledAppsUseCase
  participant Apps as InstalledAppsDataSource
  participant Pin as PinShortcutUseCase
  participant Sys as ShortcutSystemDataSource
  participant Rec as RecordAppliedItemUseCase
  participant Applied as AppliedItemRepository
  U->>Home: Nhấn Icons Set
  Home->>Lib: Mở màn Icons Set
  Lib->>VM: loadIconSets()
  VM->>Repo: Lấy danh mục và bộ biểu tượng
  Repo->>Rds: Gọi danh mục và trang đầu
  Rds->>Ctl: GET /api/v1/icon-sets
  Ctl->>Svc: Lọc IconSet theo danh mục
  Svc->>Db: Truy vấn IconSet đã xác nhận quyền
  Db-->>Svc: Danh sách IconSet
  Ctl-->>Rds: 200 JSON
  Rds-->>Repo: Danh sách bộ biểu tượng
  alt Mất kết nối và chưa có bộ nhớ đệm
    VM-->>NoNet: Mở màn Whoops! kèm Retry, Go setting
  else Quá 15 giây
    VM-->>Lib: Thông báo hết thời gian chờ kèm Retry
  else Thành công
    VM-->>Lib: Category đầu tiên được chọn, lưới bộ biểu tượng
  end
  U->>Lib: Nhấn một bộ biểu tượng
  Lib->>Sel: Mở Selected Icons
  Sel->>VM: openIconSet(iconSetId)
  VM->>Repo: Lấy chi tiết bộ
  Repo->>Rds: Gọi chi tiết bộ
  Rds->>Ctl: GET /api/v1/icon-sets/{id}
  Ctl-->>Rds: Icon kèm suggestedPackage
  VM->>Match: Ghép biểu tượng với ứng dụng đã cài
  Match->>Apps: Đọc ứng dụng mở được từ trình khởi chạy
  Apps-->>Match: Tên, mã gói, biểu tượng gốc
  Match-->>VM: Danh sách dòng đã ghép
  VM-->>Sel: Các dòng, nút Install selected icons deactive
  opt Đổi ứng dụng đích
    U->>App: Chọn ứng dụng rồi nhấn Save
    App-->>Sel: Dòng cập nhật ứng dụng đích
  end
  U->>Sel: Chọn dòng hoặc Select All
  VM-->>Sel: Nút Apply all active
  U->>Sel: Nhấn Apply all
  Sel->>VM: applySelected()
  VM-->>Sel: Khóa nút, Loading và tiến độ x/y
  VM->>Pin: Tạo lối tắt cho các dòng đã chọn
  Pin->>Sys: Kiểm tra hỗ trợ ghim lối tắt
  alt Trình khởi chạy không hỗ trợ
    Pin-->>VM: Không hỗ trợ
    VM-->>Sel: Thông báo thiết bị không hỗ trợ
  else Hỗ trợ
    Pin->>Repo: Lấy ảnh biểu tượng đầy đủ
    Repo->>Rds: Gọi ảnh các biểu tượng được chọn
    Rds->>Ctl: GET /api/v1/icon-sets/{id}/icons/full-images
    Ctl-->>Rds: Ảnh biểu tượng đầy đủ
    loop Mỗi dòng được chọn
      Pin->>Apps: Kiểm tra ứng dụng đích còn cài
      Pin->>Sys: Yêu cầu ghim hoặc cập nhật lối tắt
      Sys-->>U: Hộp thoại xác nhận của hệ thống
      U->>Sys: Nhấn thêm hoặc hủy
      alt Hệ thống xác nhận đã ghim
        Sys-->>Pin: Đã ghim
        Pin->>Rec: Ghi mục Biểu tượng
        Rec->>Applied: Upsert AppliedItem theo dedupeKey
        VM-->>Sel: Dòng chuyển Applied, toast Shortcut added
      else Hủy, không xác nhận hoặc ứng dụng đã gỡ
        Pin-->>VM: Dòng chưa hoàn tất, sang dòng kế tiếp
      end
    end
    alt Không lối tắt nào thành công
      VM-->>Sel: Lỗi kèm lý do chính và Retry
    else Có lối tắt thành công
      VM-->>Sel: Tổng kết số thành công và chưa hoàn tất
    end
  end
```

### UC-009 - Thêm tiện ích từ mẫu có sẵn

*UC-009: Thêm tiện ích từ mẫu có sẵn*

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant Home as HomeScreen
  participant Lib as WidgetLibraryScreen
  participant Size as ChooseSizeWidgetScreen
  participant Perm as PermissionRationaleSheet
  participant NoNet as NoInternetScreen
  participant VM as WidgetViewModel
  participant LocVM as LocationPermissionViewModel
  participant Repo as WidgetTemplateRepository
  participant Rds as CatalogRemoteDataSource
  participant Ctl as WidgetTemplateController
  participant Svc as ContentService
  participant Db as PrismaService
  participant Loc as LocationDataSource
  participant Wx as WeatherRepository
  participant Pin as PinWidgetUseCase
  participant Sys as WidgetSystemDataSource
  participant Inst as WidgetInstanceRepository
  participant Cal as CalendarRefreshReceiver
  participant Rec as RecordAppliedItemUseCase
  U->>Home: Nhấn Widgets
  Home->>Lib: Mở màn Widget
  Lib->>VM: loadTemplates()
  VM->>Repo: Lấy danh mục và mẫu tiện ích
  Repo->>Rds: Gọi danh sách mẫu
  Rds->>Ctl: GET /api/v1/widget-templates
  Ctl->>Svc: Lọc WidgetTemplate theo danh mục
  Svc->>Db: Truy vấn WidgetTemplate đã xác nhận quyền
  Db-->>Svc: Danh sách mẫu
  Ctl-->>Rds: 200 JSON gồm supportedSizes
  Rds-->>Repo: Danh sách mẫu, lưu bộ nhớ đệm
  alt Mất kết nối và không có bộ nhớ đệm
    VM-->>NoNet: Mở màn Whoops! kèm Retry, Go setting
  else Quá 15 giây
    VM-->>Lib: Ẩn khung chờ, lỗi kèm Retry
  else Thành công
    VM-->>Lib: Lưới mẫu của Category đầu tiên
  end
  U->>Lib: Nhấn một mẫu tiện ích
  Lib->>VM: selectTemplate(templateId)
  VM->>Repo: Lấy tài nguyên của riêng mẫu
  Repo->>Rds: Gọi tài nguyên mẫu
  Rds->>Ctl: GET /api/v1/widget-templates/{id}/resources
  Ctl-->>Rds: Ảnh nền, phông chữ, bố cục
  alt Lỗi API hoặc mất mạng
    VM-->>Lib: Giữ lưới mẫu, lỗi kèm Retry
  else Lấy đủ tài nguyên
    VM-->>Size: Mở Choose Size Widget với kích thước nhỏ nhất
  end
  U->>Size: Vuốt chọn kích thước và nhấn Add Widget
  Size->>VM: addWidget(sizeCode)
  VM-->>Size: Khóa Add Widget, hiển thị Loading
  opt Mẫu thời tiết chưa có vị trí và thành phố
    VM->>LocVM: Yêu cầu vị trí hoặc thành phố
    alt Quyền bị từ chối vĩnh viễn
      LocVM-->>Perm: Hướng dẫn, nút Mở cài đặt, ô nhập thành phố
    else Chưa hỏi quyền
      LocVM-->>Perm: Màn giải thích kèm Tiếp tục và Để sau
      U->>Perm: Nhấn Tiếp tục hoặc Để sau
    end
    alt Cho phép quyền vị trí
      LocVM->>Loc: Lấy vị trí gần đúng
    else Để sau hoặc từ chối
      U->>Perm: Nhập tên thành phố, nhấn Lưu
    end
    LocVM->>Wx: Lấy dữ liệu thời tiết qua GET /api/v1/weather
    Wx-->>VM: Địa điểm, nhiệt độ, tình trạng
  end
  VM->>Pin: Thêm tiện ích kèm cấu hình
  Pin->>Pin: Kiểm tra kích thước, tài nguyên, dung lượng
  Pin->>Inst: Lưu WidgetInstance trạng thái chờ
  Pin->>Sys: Yêu cầu ghim tiện ích
  alt Trình khởi chạy không hỗ trợ
    Pin-->>VM: Không hỗ trợ
    VM-->>Size: Hướng dẫn thêm từ danh sách tiện ích
  else Hỗ trợ
    Sys-->>U: Hộp thoại xác nhận của hệ thống
    U->>Sys: Nhấn thêm hoặc hủy
    alt Hệ thống xác nhận đã thêm
      Sys-->>Pin: appWidgetId đã gắn
      Pin->>Inst: Cập nhật WidgetInstance hoạt động
      Pin->>Sys: Vẽ RemoteViews qua AppWidgetManager.updateAppWidget
      opt Mẫu Lịch hoặc Ngày
        Pin->>Cal: Đặt báo thức setWindow vẽ lại khi sang ngày
      end
      Pin->>Rec: Ghi mục Tiện ích vào Của tôi
      Pin-->>VM: Thành công
      VM-->>Size: Mở màn Set up Successfully!
    else Hủy, không đủ chỗ hoặc không xác nhận
      Pin->>Inst: Xóa cấu hình đã chuẩn bị
      Pin-->>VM: Chưa hoàn tất
      VM-->>Size: Thông báo lỗi, bật lại Add Widget
    end
  end
```

### UC-010 - Thêm tiện ích bằng ảnh tải lên

*UC-010: Thêm tiện ích bằng ảnh tải lên*

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant Home as HomeScreen
  participant Lib as WidgetLibraryScreen
  participant Crop as PhotoCropScreen
  participant NoNet as NoInternetScreen
  participant VM as WidgetViewModel
  participant Repo as WidgetTemplateRepository
  participant Rds as CatalogRemoteDataSource
  participant Ctl as WidgetTemplateController
  participant Imp as ImportPhotoUseCase
  participant Files as LocalFileStore
  participant Pin as PinWidgetUseCase
  participant Sys as WidgetSystemDataSource
  participant Inst as WidgetInstanceRepository
  participant Rec as RecordAppliedItemUseCase
  U->>Home: Nhấn Widgets
  Home->>Lib: Mở màn Widget
  Lib->>VM: loadTemplates()
  VM->>Repo: Lấy mẫu kèm cờ hỗ trợ nền ảnh
  Repo->>Rds: Gọi danh sách mẫu
  Rds->>Ctl: GET /api/v1/widget-templates
  Ctl-->>Rds: Mẫu, supportsPhotoBackground, supportedSizes
  alt Mất kết nối và không có bộ nhớ đệm
    VM-->>NoNet: Mở màn Whoops! kèm Retry, Go setting
  else Quá 15 giây
    VM-->>Lib: Ẩn khung chờ, lỗi kèm Retry
  else Thành công
    VM-->>Lib: Lưới mẫu và lối vào Tải ảnh lên
  end
  U->>Lib: Nhấn Tải ảnh lên hoặc đổi nền bằng ảnh
  Lib-->>U: Mở trình chọn ảnh của hệ thống
  alt Đóng trình chọn ảnh
    Lib-->>U: Giữ nguyên màn Widget, không báo lỗi
  else Chọn một ảnh
    U->>Lib: Chọn ảnh
    Lib->>VM: onPhotoPicked(uri)
    VM->>Imp: Kiểm tra và sao chép ảnh
    Imp->>Imp: Kiểm tra JPEG, PNG, WebP đọc được
    alt Ảnh hỏng, sai định dạng hoặc không truy cập được
      Imp-->>VM: Lỗi ảnh
      VM-->>Lib: Lỗi kèm nút chọn ảnh khác
    else Không đủ bộ nhớ
      Imp-->>VM: Lỗi dung lượng
      VM-->>Lib: Lỗi không đủ dung lượng, không lưu dở dang
    else Ảnh hợp lệ
      Imp->>Files: Lưu bản sao đã thu nhỏ vào filesDir
      Imp-->>VM: Đường dẫn bản sao ảnh
      VM-->>Crop: Bước chọn kích thước, Small 2x2 chọn sẵn
      U->>Crop: Chọn kích thước
      Crop-->>U: Khung cắt theo tỷ lệ kích thước
      U->>Crop: Kéo, phóng to ảnh rồi nhấn Add Widget
      Crop->>VM: addPhotoWidget(sizeCode, cropRect)
      VM-->>Crop: Khóa Add Widget, hiển thị Loading
      VM->>Imp: Lưu ảnh đã cắt
      Imp->>Files: Ghi ảnh đã cắt
      VM->>Pin: Thêm tiện ích Ảnh kèm cấu hình
      Pin->>Inst: Lưu WidgetInstance trạng thái chờ
      Pin->>Sys: Yêu cầu ghim tiện ích
      alt Trình khởi chạy không hỗ trợ
        Pin-->>VM: Không hỗ trợ
        VM-->>Crop: Hướng dẫn thêm từ danh sách tiện ích
      else Hỗ trợ
        Sys-->>U: Hộp thoại xác nhận của hệ thống
        U->>Sys: Nhấn thêm hoặc hủy
        alt Hệ thống xác nhận đã thêm
          Sys-->>Pin: appWidgetId đã gắn
          Pin->>Inst: Cập nhật WidgetInstance kèm photoPath
          Pin->>Sys: Gắn ảnh bằng setImageViewBitmap từ filesDir
          Pin->>Rec: Ghi mục Tiện ích vào Của tôi
          Pin-->>VM: Thành công
          VM-->>Lib: Mở màn Set up Successfully!
        else Hủy hoặc màn hình chính không đủ chỗ
          Pin->>Inst: Xóa cấu hình đã chuẩn bị
          Pin->>Files: Xóa bản sao ảnh đã chuẩn bị
          Pin-->>VM: Chưa hoàn tất
          VM-->>Crop: Thông báo chưa thêm, bật lại Add Widget
        end
      end
    end
  end
```

### UC-011 - Chỉnh sửa tiện ích đã thêm

*UC-011: Chỉnh sửa tiện ích đã thêm*

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant G as BaseThemeWidgetProvider
  participant S as WidgetEditScreen
  participant VM as WidgetEditViewModel
  participant IP as ImportPhotoUseCase
  participant WR as WeatherRepository
  participant WRD as WeatherRemoteDataSource
  participant WC as WeatherController
  participant WS as WeatherService
  participant WIR as WidgetInstanceRepository
  participant DB as ThemesPackDatabase
  participant FS as LocalFileStore
  participant NI as NoInternetScreen
  U->>G: Nhấn tiện ích trên màn hình chính
  G->>S: Mở màn chỉnh sửa kèm appWidgetId
  S->>VM: Nạp cấu hình theo appWidgetId
  VM->>WIR: Đọc WidgetInstance
  WIR->>DB: Truy vấn WidgetInstance theo appWidgetId
  alt Lỗi đọc dữ liệu
    WIR-->>VM: Lỗi đọc cấu hình
    VM-->>S: Báo không mở được, hướng dẫn gỡ rồi thêm lại
  else Đọc thành công
    WIR-->>VM: WidgetInstance
    VM-->>S: Xem trước và trường cấu hình theo loại, nút Lưu tắt
  end
  U->>S: Thay đổi cấu hình
  opt Tiện ích Ảnh
    U->>S: Chọn ảnh mới và cắt theo tỷ lệ hiện tại
    S->>VM: Ảnh đã chọn và vùng cắt
    VM->>IP: Kiểm tra JPEG, PNG, WebP và cắt ảnh
    alt Ảnh hỏng hoặc không hỗ trợ
      IP-->>VM: Lỗi ảnh
      VM-->>S: Báo lỗi kèm nút chọn ảnh khác, giữ ảnh cũ
    else Ảnh hợp lệ
      IP-->>VM: Ảnh tạm đã cắt
    end
  end
  opt Tiện ích thời tiết
    S->>VM: Thành phố đã bỏ khoảng trắng, đơn vị C hoặc F
    VM->>WR: Lấy thời tiết cho thành phố mới
    WR->>WRD: Gọi API thời tiết, thời gian chờ 15 giây
    WRD->>WC: GET /api/v1/weather
    WC->>WS: Lấy thời tiết, dùng WeatherCache
    alt Thành công
      WS-->>WC: Địa điểm, nhiệt độ, tình trạng, thời điểm
      WC-->>WRD: 200 JSON
      WRD-->>WR: Dữ liệu thời tiết
      WR-->>VM: Dữ liệu thời tiết
    else Không tìm thấy thành phố
      WC-->>WRD: 404 không tìm thấy
      WR-->>VM: Lỗi thành phố
      VM-->>S: Báo không tìm thấy thành phố, giữ cấu hình cũ
    else Mất kết nối
      WRD-->>WR: Lỗi mạng
      WR-->>VM: Lỗi mạng
      VM-->>NI: Hiển thị Whoops!, Go setting, Retry
      U->>NI: Nhấn Retry hoặc Back
      NI-->>S: Retry gọi lại, Back giữ thay đổi chưa lưu
    else Quá 15 giây
      WR-->>VM: Hết thời gian chờ
      VM-->>S: Báo lỗi kèm Retry, giữ thành phố đã nhập
    end
  end
  VM-->>S: Cập nhật xem trước trong 300 ms, bật nút Lưu
  alt Nhấn Back
    U->>S: Nhấn Back
    S-->>U: Có thay đổi thì hỏi bỏ hay tiếp tục, chưa đổi thì đóng
  else Nhấn Lưu
    U->>S: Nhấn Lưu
    S->>VM: Lưu, khóa nút Lưu, hiển thị Loading
    VM->>FS: Kiểm tra dung lượng, ghi bản sao ảnh mới
    VM->>WIR: Cập nhật WidgetInstance theo appWidgetId
    WIR->>DB: Ghi cấu hình trong một giao dịch
    alt Không đủ bộ nhớ
      WIR-->>VM: Lỗi ghi, không ghi đè cấu hình cũ
      VM-->>S: Báo lỗi, giữ thay đổi trên màn
    else Lưu thành công
      WIR-->>VM: Đã cập nhật
      VM->>FS: Xóa bản sao ảnh cũ
      VM->>G: Vẽ lại tiện ích bằng RemoteViews, ảnh qua setImageViewBitmap
      VM-->>S: Thông báo lưu thành công
      S-->>U: Đóng màn, về màn hình chính
    end
  end
```

### UC-012 - Tự thiết kế Biểu tượng

*UC-012: Tự thiết kế Biểu tượng*

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant H as HomeScreen
  participant E as DiyIconEditorScreen
  participant VM as DiyIconViewModel
  participant CR as CatalogRepository
  participant CRD as CatalogRemoteDataSource
  participant CC as CatalogController
  participant CS as CatalogService
  participant PC as PhotoCropScreen
  participant IP as ImportPhotoUseCase
  participant FS as LocalFileStore
  participant DR as DesignRepository
  participant DB as ThemesPackDatabase
  participant MA as MatchInstalledAppsUseCase
  participant SI as SelectedIconsScreen
  participant RI as RenderDiyIconUseCase
  participant PS as PinShortcutUseCase
  participant SS as ShortcutSystemDataSource
  participant RA as RecordAppliedItemUseCase
  participant AR as AppliedItemRepository
  U->>H: Nhấn DIY Icons
  H->>E: Mở màn DIY Icons
  E->>VM: Khởi tạo kiểu, màu, cỡ, nền mặc định
  VM->>CR: Lấy mẫu Icon Style chưa có trên máy
  CR->>CRD: Gọi API mẫu kiểu, thời gian chờ 15 giây
  CRD->>CC: GET /api/v1/icon-styles
  CC->>CS: Lấy IconStyle đang hoạt động
  alt Thành công
    CS-->>CC: Danh sách IconStyle
    CC-->>CRD: 200 JSON
    CRD-->>CR: Danh sách mẫu
    CR-->>VM: Mẫu, lưu bộ nhớ đệm
  else Mất kết nối hoặc quá 15 giây
    CR-->>VM: Lỗi tải mẫu
    VM-->>E: Hiện mẫu có trên máy, vị trí thiếu kèm Retry
  end
  VM-->>E: Xem trước 4 biểu tượng, nút Continue bật
  U->>E: Chọn kiểu, màu, cỡ, viền, chữ
  E->>VM: Cập nhật cấu hình thiết kế
  VM-->>E: Xem trước cập nhật trong 300 ms
  opt Nền ảnh qua Add photo
    U->>E: Nhấn Add photo
    E-->>U: Mở trình chọn ảnh hệ thống, không xin quyền
    U->>PC: Chọn ảnh và cắt theo khung vuông
    PC->>IP: Kiểm tra JPEG, PNG, WebP
    alt Ảnh không đọc được
      IP-->>VM: Lỗi ảnh
      VM-->>E: Báo lỗi, gợi ý ảnh khác hoặc màu nền
    else Ảnh hợp lệ
      IP->>FS: Sao chép, thu nhỏ vào vùng lưu trữ riêng
      IP-->>VM: Đường dẫn ảnh nền
      VM-->>E: Xem trước dùng nền ảnh
    end
  end
  U->>E: Nhấn Continue
  E->>VM: Lưu thiết kế, hiển thị Loading
  VM->>DR: Lưu DiyDesign loại Biểu tượng
  DR->>DB: Thêm DiyDesign
  alt Không đủ bộ nhớ
    DR-->>VM: Lỗi ghi
    VM-->>E: Báo không đủ dung lượng, giữ chỉnh sửa
  else Đã lưu
    DR-->>VM: designId
    VM->>MA: Ghép biểu tượng với ứng dụng đích
    MA-->>VM: Danh sách ghép ứng dụng mở được
    VM-->>SI: Mở Selected Icons, nút Install selected icons tắt
  end
  opt Đổi ứng dụng đích
    U->>SI: Nhấn bút, chọn ứng dụng ở SelectAppScreen, nhấn Save
    SI->>VM: Cập nhật ứng dụng đích của dòng
  end
  U->>SI: Nhấn Select All rồi Apply all
  SI->>VM: Áp dụng các dòng đã chọn, khóa nút, Loading
  loop Từng dòng đã chọn
    VM->>RI: Kết xuất ảnh biểu tượng kích thước chuẩn
    VM->>PS: Ghim lối tắt, tên là tên ứng dụng đích
    PS->>SS: Yêu cầu ghim lối tắt
    alt Hệ thống xác nhận ghim
      SS-->>PS: Thành công
      PS-->>VM: Thành công
      VM->>RA: Ghi mục nhóm Biểu tượng
      RA->>AR: Lưu AppliedItem
      VM-->>SI: Dòng đổi Applied
    else Hủy hoặc ứng dụng đích đã bị gỡ
      SS-->>PS: Chưa hoàn tất
      PS-->>VM: Tính dòng chưa hoàn tất, sang dòng kế tiếp
    end
  end
  alt Có ít nhất 1 lối tắt thành công
    VM-->>SI: Toast Shortcut added on home screen., báo số thành công
  else Không hỗ trợ ghim hoặc tất cả thất bại
    VM-->>SI: Báo lỗi kèm Retry, giữ nút Apply, không ghi Của tôi
  end
```

### UC-013 - Tự thiết kế Tiện ích

*UC-013: Tự thiết kế Tiện ích*

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant H as HomeScreen
  participant HB as DiyHubScreen
  participant E as DiyWidgetEditorScreen
  participant VM as DiyWidgetViewModel
  participant TR as WidgetTemplateRepository
  participant CRD as CatalogRemoteDataSource
  participant TC as WidgetTemplateController
  participant CS as ContentService
  participant LP as LocationPermissionViewModel
  participant PR as PermissionRationaleSheet
  participant LD as LocationDataSource
  participant WR as WeatherRepository
  participant IP as ImportPhotoUseCase
  participant CZ as ChooseSizeWidgetScreen
  participant DR as DesignRepository
  participant PW as PinWidgetUseCase
  participant WSD as WidgetSystemDataSource
  participant WIR as WidgetInstanceRepository
  participant RA as RecordAppliedItemUseCase
  U->>H: Nhấn lối vào Tự thiết kế
  H->>HB: Mở màn Tự thiết kế
  U->>HB: Chọn tạo Tiện ích
  HB->>E: Mở trình chỉnh sửa tiện ích
  E->>VM: Nạp loại và mẫu
  VM->>TR: Lấy mẫu tiện ích chưa có trên máy
  TR->>CRD: Gọi API mẫu, thời gian chờ 15 giây
  CRD->>TC: GET /api/v1/widget-templates
  TC->>CS: Lấy WidgetTemplate theo loại
  alt Thành công
    CS-->>TC: Mẫu, kích thước hỗ trợ
    TC-->>CRD: 200 JSON
    CRD-->>TR: Danh sách mẫu
    TR-->>VM: Mẫu, lưu bộ nhớ đệm
  else Mất kết nối hoặc quá 15 giây
    TR-->>VM: Lỗi tải mẫu
    VM-->>E: Hiện mẫu có trên máy, mẫu thiếu kèm Retry
  end
  U->>E: Chọn loại, mẫu, nền, phông chữ, màu chữ
  opt Loại Thời tiết chưa có quyền và thành phố
    E->>LP: Kiểm tra quyền vị trí gần đúng
    LP->>PR: Hiển thị lý do cần vị trí
    alt Cho phép
      LP->>LD: Lấy vị trí gần đúng
      LD-->>VM: Vị trí gần đúng
    else Từ chối hoặc từ chối vĩnh viễn
      LP-->>E: Hiện ô nhập thành phố, vĩnh viễn thì kèm nút mở Cài đặt
    end
    VM->>WR: Lấy thời tiết qua GET /api/v1/weather
    WR-->>VM: Địa điểm, nhiệt độ, tình trạng, thời điểm
  end
  opt Nền ảnh
    U->>E: Chọn ảnh và cắt theo tỷ lệ kích thước
    E->>IP: Kiểm tra JPEG, PNG, WebP, sao chép, thu nhỏ
    alt Ảnh không hợp lệ
      IP-->>VM: Lỗi ảnh
      VM-->>E: Báo lỗi, gợi ý ảnh khác hoặc màu nền
    else Hợp lệ
      IP-->>VM: Đường dẫn ảnh nền
    end
  end
  VM-->>E: Xem trước cập nhật trong 300 ms
  E->>CZ: Chuyển sang chọn kích thước
  U->>CZ: Chọn Small 2x2, Medium 4x2 hoặc Large 4x4
  CZ->>VM: Kích thước mẫu hỗ trợ, nền ảnh thì yêu cầu cắt lại
  U->>CZ: Nhấn Lưu
  CZ->>VM: Lưu thiết kế, hiển thị Loading
  VM->>DR: Lưu DiyDesign loại Tiện ích
  alt Không đủ bộ nhớ
    DR-->>VM: Lỗi ghi
    VM-->>CZ: Báo không đủ dung lượng, giữ chỉnh sửa
  else Đã lưu
    DR-->>VM: designId
    VM-->>CZ: Bật nút Add Widget khi đủ cấu hình bắt buộc
  end
  U->>CZ: Nhấn Add Widget
  CZ->>VM: Thêm tiện ích, khóa nút, Loading
  VM->>WIR: Chuẩn bị WidgetInstance trạng thái chờ
  VM->>PW: Yêu cầu thêm tiện ích
  PW->>WSD: Yêu cầu ghim tiện ích của hệ thống
  alt Trình khởi chạy không hỗ trợ
    WSD-->>PW: Không hỗ trợ
    VM-->>CZ: Hướng dẫn thêm từ danh sách tiện ích hệ thống
  else Hủy hoặc không đủ chỗ
    WSD-->>PW: Chưa hoàn tất
    VM->>WIR: Xóa cấu hình và ảnh đã chuẩn bị
    VM-->>CZ: Bật lại Add Widget, gợi ý dọn chỗ hoặc cỡ nhỏ hơn
  else Lỗi hệ thống
    WSD-->>PW: Thất bại
    VM-->>CZ: Báo lỗi kèm Retry, giữ thiết kế
  else Hệ thống xác nhận đã thêm
    WSD-->>PW: appWidgetId
    PW-->>VM: Thành công
    VM->>WIR: Lưu cấu hình riêng WidgetInstance
    VM->>RA: Ghi AppliedItem nhóm Tiện ích
    VM-->>CZ: Hiển thị Set up Successfully!
  end
```

### UC-014 - Quản lý danh sách thiết kế trong My Theme

*UC-014: Quản lý danh sách thiết kế trong My Theme*

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant H as HomeScreen
  participant MD as MyDesignsScreen
  participant MVM as MyDesignsViewModel
  participant DR as DesignRepository
  participant DB as ThemesPackDatabase
  participant FS as LocalFileStore
  participant E as DiyIconEditorScreen
  participant DVM as DiyIconViewModel
  participant CR as CatalogRepository
  participant SI as SelectedIconsScreen
  participant WE as DiyWidgetEditorScreen
  participant CZ as ChooseSizeWidgetScreen
  participant AR as AppliedItemRepository
  participant WIR as WidgetInstanceRepository
  U->>H: Nhấn My Theme
  H->>MD: Mở danh sách thiết kế
  MD->>MVM: Tải danh sách, hiển thị Loading
  MVM->>DR: Đọc DiyDesign theo savedAt giảm dần
  DR->>DB: Truy vấn DiyDesign
  alt Lỗi đọc bộ nhớ
    DR-->>MVM: Lỗi đọc
    MVM-->>MD: Báo lỗi kèm Retry
  else Danh sách rỗng
    DR-->>MVM: Không có thiết kế
    MVM-->>MD: Gợi ý tạo Biểu tượng, Tiện ích
  else Có thiết kế
    DR-->>MVM: Danh sách DiyDesign
    MVM-->>MD: Ảnh thu nhỏ, loại, thời điểm lưu
  end
  U->>MD: Chọn một thiết kế
  MD-->>U: Hiện thao tác Sửa, Áp dụng, Xóa
  alt Sửa thiết kế Biểu tượng
    U->>MD: Nhấn Sửa
    MD->>E: Mở DIY Icons với designId
    E->>DVM: Nạp cấu hình đã lưu
    DVM->>DR: Đọc DiyDesign
    DVM->>FS: Đọc bản sao ảnh nền
    opt Ảnh hỏng
      DVM-->>E: Dùng nền màu mặc định, gợi ý chọn ảnh khác
    end
    opt Mẫu chưa có trên máy
      DVM->>CR: Tải mẫu qua GET /api/v1/icon-styles
      CR-->>DVM: Mẫu hoặc lỗi mạng, quá 15 giây kèm Retry
    end
    U->>E: Thay đổi thiết kế rồi nhấn Continue
    E->>DVM: Lưu đè, khóa nút, Loading
    DVM->>DR: Cập nhật DiyDesign và savedAt
    DR->>DB: Ghi đè trong một giao dịch
    alt Không đủ bộ nhớ
      DR-->>DVM: Lỗi ghi
      DVM-->>E: Báo không đủ dung lượng, giữ bản cũ
    else Thành công
      DR-->>DVM: Đã lưu đè, lối tắt cũ giữ nguyên
      DVM-->>SI: Mở Selected Icons theo thiết kế mới
    end
  else Sửa thiết kế Tiện ích
    U->>MD: Nhấn Sửa
    MD->>WE: Mở trình chỉnh sửa với cấu hình đã lưu
    U->>WE: Thay đổi rồi nhấn Lưu để ghi đè DiyDesign
  else Áp dụng
    U->>MD: Nhấn Áp dụng
    alt Thiết kế Biểu tượng
      MD->>SI: Mở Selected Icons, tạo lối tắt theo UC-012
    else Thiết kế Tiện ích
      MD->>CZ: Chạy thêm tiện ích từ bước Add Widget theo UC-013
    end
  else Xóa
    U->>MD: Nhấn Xóa
    MD-->>U: Hộp thoại xác nhận Cancel, Delete
    alt Nhấn Cancel
      U->>MD: Nhấn Cancel
      MD-->>U: Đóng hộp thoại, giữ thiết kế
    else Nhấn Delete
      U->>MD: Nhấn Delete
      MD->>MVM: Xóa thiết kế, khóa nút, Loading
      MVM->>AR: Kiểm tra ảnh còn được lối tắt dùng
      MVM->>WIR: Kiểm tra ảnh còn được tiện ích dùng
      MVM->>DR: Xóa DiyDesign
      alt Lỗi ghi bộ nhớ
        DR-->>MVM: Lỗi xóa
        MVM-->>MD: Báo lỗi kèm Retry, giữ thiết kế
      else Thành công
        MVM->>FS: Xóa bản sao ảnh không còn dùng
        MVM-->>MD: Cập nhật danh sách
      end
    end
  end
```

### UC-015 - Xem và áp dụng lại mục trong Của tôi

*UC-015: Xem và áp dụng lại mục trong Của tôi*

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant H as HomeScreen
  participant MS as MineScreen
  participant MNV as MineViewModel
  participant MT as MyThemeScreen
  participant MVM as MyThemeViewModel
  participant AR as AppliedItemRepository
  participant DB as ThemesPackDatabase
  participant TI as ThemeInstallScreen
  participant SI as SelectedIconsScreen
  participant CZ as ChooseSizeWidgetScreen
  participant CA as CheckAvailabilityUseCase
  participant RF as ResourceFileRepository
  participant CRD as CatalogRemoteDataSource
  participant WC as WallpaperController
  participant SW as SetWallpaperUseCase
  participant PS as PinShortcutUseCase
  participant PW as PinWidgetUseCase
  participant RA as RecordAppliedItemUseCase
  participant NI as NoInternetScreen
  U->>H: Nhấn biểu tượng Mine
  H->>MS: Mở màn Mine
  MS->>MNV: Đếm tổng số mục Của tôi
  MNV->>AR: Đếm AppliedItem ba nhóm
  MNV-->>MS: Thẻ My Theme kèm tổng số mục
  U->>MS: Nhấn thẻ My Theme
  MS->>MT: Mở My Theme ở tab Themes
  MT->>MVM: Đọc nhóm đang chọn, hiển thị khung chờ
  MVM->>AR: Đọc AppliedItem theo itemType
  AR->>DB: Truy vấn theo appliedAt giảm dần
  alt Lỗi đọc dữ liệu
    AR-->>MVM: Lỗi đọc
    MVM-->>MT: Báo lỗi kèm Retry
  else Nhóm rỗng
    MVM-->>MT: Trạng thái rỗng kèm Add new
  else Có mục
    AR-->>MVM: Danh sách mục, tab Icons gom theo iconSetId
    MVM-->>MT: Your Content kèm nhãn Used
  end
  U->>MT: Chọn tab và nhấn một thẻ
  alt Nguồn Tự thiết kế
    MT-->>U: Mở trình chỉnh sửa Tự thiết kế theo UC-014
  else Hình nền
    MT->>TI: Mở chi tiết tab Wallpapers, đích đã lưu chọn sẵn
  else Bộ biểu tượng
    MT->>SI: Mở danh sách lối tắt của bộ
  else Tiện ích
    MT->>CZ: Mở Choose Size Widget của mục
  end
  U->>MT: Nhấn Apply trên màn chi tiết
  MT->>MVM: Áp dụng lại riêng mục, khóa nút, Loading
  MVM->>CA: Kiểm tra thiết bị hỗ trợ và tài nguyên
  alt Thiết bị không hỗ trợ
    CA-->>MVM: Bị chặn
    MVM-->>MT: Làm mờ Apply kèm lý do
  else Hỗ trợ
    MVM->>RF: Tìm ResourceFile trên máy
    opt Thiếu tài nguyên
      RF->>CRD: Tải tài nguyên, thời gian chờ 15 giây
      CRD->>WC: GET /api/v1/wallpapers/:id/full-image
      alt Mất kết nối
        CRD-->>RF: Lỗi mạng
        MVM-->>NI: Hiển thị Whoops! và Go setting
      else Lỗi API hoặc quá 15 giây
        CRD-->>RF: Lỗi
        MVM-->>MT: Ẩn Loading, báo lỗi kèm Retry
      else Không đủ bộ nhớ
        RF-->>MVM: Lỗi dung lượng, không đổi gì
      else Thành công
        WC-->>CRD: 200 ảnh đầy đủ
        RF-->>MVM: Đường dẫn tài nguyên
      end
    end
    alt Hình nền
      MVM->>SW: Đặt hình nền theo đích theo UC-007
    else Biểu tượng
      MVM->>PS: Ghim lại từng lối tắt đã chọn theo UC-008
    else Tiện ích
      MVM->>PW: Thêm tiện ích theo kích thước theo UC-009
    end
    alt Hệ thống xác nhận thành công
      MVM->>RA: Cập nhật appliedAt theo dedupeKey
      RA->>AR: Cập nhật mục, không tạo bản ghi trùng
      MVM-->>MT: Toast thành công, chuyển nhãn Used
    else Hủy hoặc ứng dụng đích đã bị gỡ
      MVM-->>MT: Giữ appliedAt cũ, báo mục chưa hoàn tất
    end
  end
```

### UC-016 - Xóa mục trong Của tôi

*UC-016: Xóa mục trong Của tôi*

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant H as HomeScreen
  participant M as MineScreen
  participant MV as MineViewModel
  participant S as MyThemeScreen
  participant VM as MyThemeViewModel
  participant R as AppliedItemRepository
  participant DB as ThemesPackDatabase
  U->>H: Nhấn biểu tượng Mine
  H->>M: Mở màn Mine
  M->>MV: Tải tổng số mục Của tôi
  MV->>R: Đếm AppliedItem
  R->>DB: Truy vấn bảng AppliedItem
  DB-->>R: Tổng số mục
  MV-->>M: StateFlow cập nhật số mục
  U->>M: Nhấn thẻ My Theme
  M->>S: Mở màn My Theme, tab Themes
  S->>VM: Quan sát danh sách theo itemType
  VM->>R: Lấy AppliedItem theo tab
  R->>DB: Truy vấn AppliedItem theo itemType
  DB-->>R: Danh sách mục
  VM-->>S: Your Content kèm biểu tượng xóa
  U->>S: Chọn tab Icons hoặc Widget
  S->>VM: Đổi tab, giữ vị trí cuộn
  U->>S: Nhấn biểu tượng thùng rác
  S-->>U: Hộp thoại Delete, Cancel và Delete
  alt Nhấn Cancel hoặc Back
    U->>S: Nhấn Cancel hoặc Back
    S-->>U: Đóng hộp thoại, mục giữ nguyên
  else Nhấn Delete
    U->>S: Nhấn Delete
    S->>VM: deleteItem với mã mục
    VM-->>S: Khóa nút Delete, bỏ qua lần nhấn trùng
    VM->>R: Xóa đúng một AppliedItem theo id
    R->>DB: Kiểm tra mục tồn tại rồi xóa trong giao dịch
    alt Ghi thành công trong 15 giây
      DB-->>R: Đã xóa, không đụng DiyDesign và WidgetInstance
      opt Mục bị xóa đang mang nhãn Used
        R->>DB: Gán Used cho mục appliedAt gần nhất còn lại
      end
      R-->>VM: Danh sách mới, tổng số mục, mục Used
      VM-->>S: Cập nhật danh sách, giữ tab và vị trí cuộn
      S-->>U: Đóng hộp thoại, toast xóa thành công
      opt Xóa mục cuối của tab
        S-->>U: Trạng thái rỗng kèm Add new
      end
    else Ghi thất bại hoặc quá 15 giây
      DB-->>R: Lỗi ghi hoặc hủy do hết thời gian
      R-->>VM: Kết quả lỗi, mục giữ nguyên
      VM-->>S: Mở khóa nút, thông báo lỗi kèm Retry
      U->>S: Nhấn Retry
      S->>VM: Thực hiện lại thao tác xóa
    end
  end
  opt Back tại màn My Theme
    U->>S: Nhấn Back
    S->>M: Quay về Mine với số mục đã cập nhật
  end
```

### UC-017 - Đổi ngôn ngữ trong Cài đặt

*UC-017: Đổi ngôn ngữ trong Cài đặt*

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant H as HomeScreen
  participant M as MineScreen
  participant MV as MineViewModel
  participant L as LanguageScreen
  participant VM as LanguageViewModel
  participant R as SettingsRepository
  participant DS as PreferencesDataStore
  U->>H: Nhấn biểu tượng Mine
  H->>M: Mở màn Mine
  M->>MV: Lấy ngôn ngữ đang dùng
  MV->>R: Đọc mã ngôn ngữ
  R->>DS: Đọc khóa ngôn ngữ giao diện
  DS-->>R: Mã ngôn ngữ hiện tại
  MV-->>M: Mục Language hiển thị tên ngôn ngữ
  U->>M: Nhấn Language
  M->>L: Mở màn Languages
  L->>VM: Tải danh sách 11 ngôn ngữ và Language System
  VM-->>L: Chọn sẵn ngôn ngữ đang dùng
  U->>L: Nhấn một dòng ngôn ngữ
  L->>VM: Cập nhật lựa chọn tạm, giữ khi vào nền
  alt Nhấn Back trước khi Save
    U->>L: Nhấn Back
    L->>M: Bỏ lựa chọn chưa lưu, quay về Mine
  else Nhấn Save
    U->>L: Nhấn Save
    L->>VM: saveLanguage với mã đã chọn
    VM-->>L: Khóa nút Save, bỏ qua lần nhấn trùng
    alt Lựa chọn không đổi
      VM-->>L: Quay về Mine, ngôn ngữ giữ nguyên
    else Lựa chọn mới hợp lệ
      opt Chọn Language System
        VM->>VM: Dùng ngôn ngữ thiết bị, không hỗ trợ thì dùng tiếng Anh
      end
      VM->>R: Lưu mã ngôn ngữ
      R->>DS: Ghi khóa ngôn ngữ, không cần mạng
      alt Ghi thành công trong 15 giây
        DS-->>R: Đã lưu
        R-->>VM: Ngôn ngữ đang dùng
        VM->>VM: Áp dụng locale ứng dụng, không khởi động lại
        VM-->>L: Điều hướng về Mine
        L->>M: Hiển thị Mine theo ngôn ngữ mới
      else Ghi thất bại hoặc quá 15 giây
        DS-->>R: Lỗi ghi
        R-->>VM: Kết quả lỗi
        VM-->>L: Giữ ngôn ngữ cũ, mở khóa Save, lỗi kèm Retry
        U->>L: Nhấn Retry
        L->>VM: Lưu lại ngôn ngữ đã chọn
      end
    end
  end
```

### UC-018 - Đánh giá và chia sẻ ứng dụng

*UC-018: Đánh giá và chia sẻ ứng dụng*

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant H as HomeScreen
  participant M as MineScreen
  participant VM as MineViewModel
  participant SR as SettingsRepository
  participant IR as InAppReviewDataSource
  participant AN as AnalyticsDataSource
  U->>H: Nhấn biểu tượng Mine
  H->>M: Mở màn Mine
  M->>VM: Khởi tạo trạng thái màn
  VM->>IR: Kiểm tra thiết bị có Google Play
  IR-->>VM: Có hoặc không có Google Play
  VM-->>M: Hiển thị Share, ẩn Rate app nếu không có Google Play
  alt Nhấn Rate app
    U->>M: Nhấn Rate app
    M->>VM: requestReview
    VM-->>M: Khóa mục Rate app, bỏ qua lần nhấn trùng
    VM->>SR: Đọc tùy chọn chia sẻ dữ liệu
    opt Người dùng cho phép chia sẻ dữ liệu
      VM->>AN: Ghi sự kiện nhấn Rate app
    end
    VM->>IR: Yêu cầu hộp thoại đánh giá trong ứng dụng
    alt Hiển thị được
      IR-->>U: Hộp thoại đánh giá của Google Play
      U->>IR: Chọn số sao và gửi, hoặc nhấn ngoài để đóng
      IR-->>VM: Hộp thoại đã đóng
      VM-->>M: Mở khóa, giữ nguyên màn Mine
    else Mất kết nối mạng
      IR-->>VM: Lỗi mạng
      VM-->>M: Thông báo cần kết nối mạng kèm Retry
      U->>M: Nhấn Retry
      M->>VM: Mở lại đánh giá
    else Không trả về hộp thoại hoặc quá 15 giây
      IR-->>VM: Không hiển thị được hoặc hết thời gian
      VM-->>M: Mở trang ứng dụng trên Google Play
    end
  else Nhấn Share
    U->>M: Nhấn Share
    M->>VM: shareApp
    VM->>SR: Đọc tùy chọn chia sẻ dữ liệu
    opt Người dùng cho phép chia sẻ dữ liệu
      VM->>AN: Ghi sự kiện nhấn Share
    end
    VM-->>M: Nội dung giới thiệu đã dịch kèm đường dẫn Google Play
    alt Mở được bảng chia sẻ
      M-->>U: Bảng chia sẻ của hệ thống Android
      U->>M: Chọn ứng dụng nhận hoặc vuốt đóng
      M-->>U: Quay về màn Mine như trước
    else Không mở được bảng chia sẻ
      M-->>U: Thông báo lỗi kèm Retry
    end
  end
```

### UC-019 - Quản lý quyền, dữ liệu và xem trợ giúp

*UC-019: Quản lý quyền, dữ liệu và xem trợ giúp*

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant M as MineScreen
  participant VM as MineViewModel
  participant P as PrivacyHelpScreen
  participant LD as LocationDataSource
  participant SR as SettingsRepository
  participant DS as PreferencesDataStore
  participant AN as AnalyticsDataSource
  participant AD as AdsDataSource
  participant DB as ThemesPackDatabase
  participant PR as PolicyRemoteDataSource
  participant NI as NoInternetScreen
  participant PC as PolicyController
  participant PS as PolicyService
  participant PM as PrismaService
  U->>M: Mở màn Mine
  M->>VM: Khởi tạo hoặc quay lại màn
  VM->>LD: Kiểm tra quyền vị trí gần đúng
  LD-->>VM: Đã cấp, Chưa cấp hoặc Bị từ chối vĩnh viễn
  VM-->>M: Danh sách mục kèm App version
  alt Nhấn Quyền
    U->>M: Nhấn Quyền
    M->>P: Hiển thị trạng thái quyền kèm nút mở cài đặt
    U->>P: Nhấn nút mở cài đặt
    P-->>U: Mở trang cài đặt ứng dụng của hệ thống
    opt Quay lại sau khi thu hồi quyền
      VM->>LD: Kiểm tra lại quyền
      VM-->>M: Trạng thái Chưa cấp, thời tiết dùng thành phố thủ công
    end
  else Nhấn Dữ liệu và quảng cáo
    U->>M: Nhấn Dữ liệu và quảng cáo
    M->>P: Hiển thị công tắc chia sẻ dữ liệu
    U->>P: Gạt công tắc, chỉ lấy trạng thái cuối
    P->>VM: setAnalyticsEnabled
    VM->>SR: Lưu tùy chọn chia sẻ dữ liệu
    SR->>DS: Ghi khóa tùy chọn
    alt Ghi thành công
      VM->>AN: Bật hoặc ngừng gửi sự kiện ngay
    else Ghi thất bại
      VM-->>P: Trả công tắc về trạng thái trước, lỗi kèm Retry
    end
    opt Thị trường yêu cầu đồng ý quảng cáo
      U->>P: Nhấn quản lý đồng ý quảng cáo
      P->>AD: Mở biểu mẫu đồng ý của nhà cung cấp
      alt Biểu mẫu tải được
        U->>AD: Chọn mức đồng ý và xác nhận
        AD-->>SR: Lưu lựa chọn đồng ý quảng cáo
      else Biểu mẫu tải lỗi
        AD-->>P: Giữ lựa chọn cũ, lỗi kèm Retry
      end
    end
  else Nhấn Trợ giúp
    U->>M: Nhấn Trợ giúp
    M->>P: Hiển thị hướng dẫn có sẵn, dùng được ngoại tuyến
  else Nhấn Privacy Plolicy
    U->>M: Nhấn Privacy Plolicy
    M->>P: Hiển thị Loading
    P->>VM: loadPolicy theo mã ngôn ngữ
    VM->>SR: Lấy chính sách
    SR->>DB: Đọc PolicyDocumentCache
    alt Đã có trong cache
      DB-->>SR: Nội dung chính sách
    else Chưa có cache
      SR->>PR: Gọi qua HttpClient
      PR->>PC: GET /api/v1/policies
      PC->>PS: Lấy tài liệu theo ngôn ngữ
      PS->>PM: Truy vấn PolicyDocument, thiếu bản dịch dùng tiếng Anh
      PM-->>PS: Bản ghi PolicyDocument
      PS-->>PC: Chính sách và điều khoản
      alt Thành công
        PC-->>PR: 200 nội dung tài liệu
        PR-->>SR: Dữ liệu chính sách
        SR->>DB: Lưu PolicyDocumentCache
      else Mất kết nối
        PR-->>SR: Lỗi mạng
        VM-->>NI: Hiển thị Whoops! kèm Go setting
        U->>NI: Nhấn Go setting, bật mạng rồi quay lại
      else Lỗi API hoặc quá 15 giây
        PC-->>PR: Lỗi hoặc hết thời gian
        VM-->>P: Ẩn Loading, lỗi kèm Retry
      end
    end
    SR-->>VM: Nội dung chính sách
    VM-->>P: Ẩn Loading, hiển thị chính sách và điều khoản
  end
  U->>P: Nhấn Back
  P->>M: Quay về Mine, kiểm tra lại quyền
```

### UC-020 - Hiển thị quảng cáo

*UC-020: Hiển thị quảng cáo*

```mermaid
sequenceDiagram
  participant U as Người dùng
  participant H as HomeScreen
  participant AS as AdBannerSlot
  participant VM as AdViewModel
  participant EP as AdEligibilityPolicy
  participant SR as SettingsRepository
  participant DS as PreferencesDataStore
  participant AD as AdsDataSource
  U->>H: Mở màn có vị trí quảng cáo đã chốt
  H->>AS: Gắn vùng quảng cáo, đang ẩn
  AS->>VM: Yêu cầu quảng cáo với mã màn và vị trí
  VM->>EP: Đối chiếu mã màn với danh sách loại trừ
  alt Màn loại trừ hoặc Áp dụng tất cả đang chạy
    EP-->>VM: Không đủ điều kiện
    VM-->>AS: Không tải, giữ vùng quảng cáo ẩn
  else Đủ điều kiện
    VM->>SR: Đọc lựa chọn đồng ý quảng cáo
    SR->>DS: Đọc khóa đồng ý
    DS-->>SR: Đồng ý, từ chối hoặc chưa chọn
    opt Thị trường yêu cầu và chưa chọn
      VM->>AD: Hiển thị hộp thoại xin đồng ý
      alt Hộp thoại tải được
        U->>AD: Nhấn đồng ý hoặc từ chối
        AD-->>VM: Lựa chọn của người dùng
        VM->>SR: Lưu lựa chọn đồng ý
        SR->>DS: Ghi khóa đồng ý
      else Mất kết nối khi tải hộp thoại
        AD-->>VM: Lỗi, dùng không cá nhân hóa, hỏi lại lần sau
      end
    end
    VM->>AD: Tải quảng cáo bất đồng bộ theo lựa chọn đồng ý
    alt Có quảng cáo trong 15 giây
      AD-->>VM: Nội dung quảng cáo
      VM-->>AS: Hiển thị quảng cáo
      opt Người dùng nhấn quảng cáo
        U->>AS: Nhấn vùng quảng cáo, bỏ qua lần nhấn trùng
        AS->>AD: Mở nội dung nhà quảng cáo bên ngoài một lần
        U->>H: Quay lại, màn giữ nguyên trạng thái
      end
    else Lỗi, ngoại tuyến, không có quảng cáo hoặc quá 15 giây
      AD-->>VM: Mã lỗi hoặc phản hồi rỗng
      VM-->>AS: Ẩn vùng quảng cáo, không để khoảng trống
    end
  end
  opt Back, Home hoặc cuộc gọi đến khi đang tải
    U->>H: Rời màn hoặc ứng dụng vào nền
    H->>VM: Hủy hoặc tạm dừng yêu cầu tải đang dở
  end
  opt Hộp thoại hệ thống hoặc bắt đầu Áp dụng tất cả
    VM-->>AS: Ẩn quảng cáo đến khi hộp thoại đóng hoặc luồng kết thúc
  end
```

## 9. Sơ đồ trạng thái

### ApplySession

Vòng đời phiên Áp dụng tất cả từ bảng tóm tắt đến màn kết quả (UC-004, UC-006).

*Vòng đời: ApplySession*

```mermaid
stateDiagram-v2
  [*] --> Summary
  Summary --> [*] : đóng bảng tóm tắt
  Summary --> WallpaperStep : nhấn Bắt đầu
  WallpaperStep --> IconStep : xong hoặc Bỏ qua
  IconStep --> WidgetStep : xong hoặc Bỏ qua
  WidgetStep --> Result : xong hoặc Bỏ qua
  WallpaperStep --> ConfirmStop : Dừng hoặc Back
  IconStep --> ConfirmStop : Dừng hoặc Back
  WidgetStep --> ConfirmStop : Dừng hoặc Back
  ConfirmStop --> Result : xác nhận Dừng
  IconStep --> Interrupted : ứng dụng bị dừng
  WidgetStep --> Interrupted : ứng dụng bị dừng
  Interrupted --> [*] : gợi ý phần còn lại
  Result --> Retrying : Thử lại
  Retrying --> Result : cập nhật nhãn
  Result --> [*] : đóng màn kết quả
```

### ApplySessionItem

Trạng thái từng mục (đích hình nền, lối tắt, tiện ích) trong luồng áp dụng.

*Vòng đời: ApplySessionItem*

```mermaid
stateDiagram-v2
  [*] --> Pending
  Pending --> Unavailable : kiểm tra khả dụng thất bại
  Pending --> Skipped : bỏ chọn, Bỏ qua, Dừng
  Pending --> Fetching : đến lượt
  Fetching --> Failed : mất mạng hoặc quá 15 giây
  Fetching --> AwaitingConfirm : gửi yêu cầu hệ thống
  AwaitingConfirm --> Succeeded : hệ thống xác nhận
  AwaitingConfirm --> Incomplete : người dùng hủy
  Failed --> Fetching : Thử lại
  Incomplete --> Fetching : Thử lại
  Skipped --> Fetching : Thử lại
  Succeeded --> [*]
```

### WidgetInstance

Cấu hình riêng của tiện ích từ lúc chuẩn bị đến khi bị gỡ; khi gỡ, AppWidgetProvider.onDeleted gọi WidgetConfigStore.delete (UC-009, UC-010, UC-011, UC-013).

*Vòng đời: WidgetInstance*

```mermaid
stateDiagram-v2
  [*] --> Prepared : nhấn Add Widget
  Prepared --> AwaitingConfirm : requestPinAppWidget
  AwaitingConfirm --> Active : nhận appWidgetId
  AwaitingConfirm --> Discarded : hủy, hết chỗ, không xác nhận
  Active --> Active : sửa cấu hình và Lưu
  Active --> Removed : gỡ khỏi màn hình chính
  Discarded --> [*]
  Removed --> [*]
```

### OnboardingState

Trạng thái khởi đầu lưu trong DataStore quyết định điều hướng sau Splash (UC-001).

*Vòng đời: OnboardingState*

```mermaid
stateDiagram-v2
  [*] --> LanguagePending
  LanguagePending --> LanguagePending : Back, không lưu
  LanguagePending --> IntroInProgress : nhấn Save
  IntroInProgress --> Completed : Go to Home hoặc Get Theme
  IntroInProgress --> Skipped : nhấn Bỏ qua
  Completed --> [*]
  Skipped --> [*]
```

### LocationPermission

[Cần xác nhận] ngoài phạm vi 1.0. Xin quyền vị trí gần đúng theo ngữ cảnh tiện ích thời tiết (UC-002).

*Vòng đời: LocationPermission*

```mermaid
stateDiagram-v2
  [*] --> NotGranted
  NotGranted --> Rationale : thêm tiện ích thời tiết
  Rationale --> ManualCity : Để sau hoặc Back
  Rationale --> SystemDialog : Tiếp tục
  SystemDialog --> Granted : Cho phép
  SystemDialog --> Denied : Từ chối
  Denied --> ManualCity : nhập thành phố
  SystemDialog --> PermanentlyDenied : từ chối vĩnh viễn
  PermanentlyDenied --> ManualCity : nhập thành phố
  PermanentlyDenied --> Granted : bật trong Cài đặt
  Granted --> NotGranted : thu hồi trong Cài đặt
  ManualCity --> [*]
  Granted --> [*]
```

### WallpaperApply

Đặt hình nền từ thư viện hoặc Chủ đề (UC-005, UC-007).

*Vòng đời: WallpaperApply*

```mermaid
stateDiagram-v2
  [*] --> LoadingFull
  LoadingFull --> Ready : ảnh đầy đủ tải xong
  LoadingFull --> LoadError : lỗi hoặc quá 15 giây
  LoadError --> LoadingFull : Retry
  Ready --> Blocked : thiết bị chặn đặt hình nền
  Ready --> ChoosingTarget : Set Wallpaper
  ChoosingTarget --> Ready : nhấn X
  ChoosingTarget --> Processing : chọn đích
  Processing --> Success : mọi đích thành công
  Processing --> Partial : chỉ một đích thành công
  Processing --> Failed : không đích nào thành công
  Partial --> Processing : Retry đích còn lại
  Failed --> Processing : Retry
  Success --> [*]
```

### AdSlot

Vòng đời một vùng quảng cáo trong giao diện (UC-020).

*Vòng đời: AdSlot*

```mermaid
stateDiagram-v2
  [*] --> Hidden
  Hidden --> Loading : màn có vị trí, không bị loại trừ
  Loading --> Shown : có quảng cáo
  Loading --> Hidden : lỗi, ngoại tuyến, quá 15 giây
  Shown --> Hidden : hộp thoại hệ thống hoặc Áp dụng tất cả
  Hidden --> Shown : hộp thoại đóng
  Shown --> Loading : quảng cáo hết hạn
  Shown --> [*] : rời màn
```

## 10. Vấn đề xuyên suốt

### Xử lý lỗi

- Mọi *RemoteDataSource dùng `HttpClient` với `HttpTimeout` 15 giây và ánh xạ lỗi về sealed class `AppError` (NoNetwork, Timeout, Server, NotFound, InsufficientStorage, Unsupported, Cancelled).
- ViewModel phát `UiState` gồm Loading, Content, Empty, Error(retry); mọi màn dùng chung thành phần thông báo lỗi kèm Retry và NoInternetScreen khi NoNetwork mà không có bộ nhớ đệm.
- Ngoại tuyến có bộ nhớ đệm: hiển thị dữ liệu từ `CachedContent` kèm nhãn ngoại tuyến thay vì màn Whoops!.
- Mọi nút gây tác vụ (Save, Apply, Apply all, Add Widget, Delete, Continue, Get Theme) khóa ngay lần nhấn đầu bằng cờ `isSubmitting` trong StateFlow để chặn yêu cầu trùng.
- Đổi tab nhanh: hủy Job cũ bằng `flatMapLatest`, chỉ hiển thị dữ liệu tab cuối.
- Ghi tệp theo kiểu tạm rồi đổi tên nguyên tử; kiểm tra `StatFs` trước khi tải, lỗi thiếu bộ nhớ không ghi đè dữ liệu cũ.
- Tài nguyên `ResourceFile` có `isComplete` sai bị `ResourceFileRepository` dọn khi luồng dừng bất thường và ở lần khởi động ứng dụng kế tiếp (không dùng báo thức để dọn).
- Cấu hình và ảnh của tiện ích bị gỡ được dọn do `AppWidgetProvider.onDeleted` gọi `WidgetConfigStore.delete`.
- Chỉ ghi `AppliedItem` khi hệ thống xác nhận (callback ghim lối tắt, appWidgetId, kết quả WallpaperManager); không xác nhận thì tính chưa hoàn tất.
- Ảnh xem trước lỗi hiển thị ảnh giữ chỗ, không làm lỗi cả lưới.
- Lỗi SDK quảng cáo, phân tích, đánh giá được bắt và nuốt, không làm dừng ứng dụng.
- Backend dùng `ExceptionFilter` chung trả mã lỗi ổn định và thông điệp ngắn; 404 khi nội dung bị gỡ để app gắn nhãn Không khả dụng.

### Bảo mật

- Mọi kết nối dùng HTTPS; `network_security_config` cấm cleartext.
- Quyền tối thiểu: INTERNET, ACCESS_NETWORK_STATE, SET_WALLPAPER; không xin quyền vị trí vì tiện ích Thời tiết ngoài phạm vi 1.0, không xin quyền đọc thư viện ảnh (dùng Photo Picker), không cần SCHEDULE_EXACT_ALARM, không xin RECEIVE_BOOT_COMPLETED.
- Không dùng TelephonyManager hay PhoneStateListener; cuộc gọi đến được xử lý qua vòng đời Activity nên không cần quyền READ_PHONE_STATE.
- AndroidManifest khai báo `<uses-feature android:required="false" />` cho android.hardware.screen.portrait, android.hardware.screen.landscape, android.hardware.wifi, android.hardware.camera, android.hardware.camera.autofocus.
- Danh sách ứng dụng đã cài chỉ đọc qua `<queries>` launcher intent, không gửi ra ngoài, không ghi vào phân tích.
- Ảnh cá nhân, thiết kế và cấu hình tiện ích lưu trong `filesDir`, không chia sẻ qua FileProvider, bị xóa khi gỡ ứng dụng; ảnh nền tiện ích chỉ gắn bằng `setImageViewBitmap` từ tệp trong filesDir.
- [Cần xác nhận] ngoài phạm vi 1.0: vị trí gần đúng chỉ gửi tới backend để lấy thời tiết; backend làm tròn tọa độ và không log tọa độ.
- Không truyền vị trí, ảnh, chữ nhập, tên ứng dụng đã cài cho SDK quảng cáo và phân tích.
- [Cần xác nhận] ngoài phạm vi 1.0: khóa API nhà cung cấp thời tiết chỉ nằm ở backend (biến môi trường), không đưa vào app.
- Backend bật CORS tắt, Helmet, ValidationPipe whitelist, giới hạn tần suất theo IP (cần xác nhận ngưỡng).
- Bản phát hành bật R8 rút gọn và làm rối mã, giữ quy tắc cho kotlinx.serialization.

### Offline và đồng bộ

- Không có đồng bộ đám mây; dữ liệu người dùng chỉ ở Room, DataStore, filesDir trên máy.
- Danh sách nội dung lưu đệm lần tải đầu vào `CachedCategory` và `CachedContent`; kéo làm mới thay bản đệm của danh mục đang chọn.
- Ảnh đầy đủ và tài nguyên mẫu lưu trong `ResourceFile` để áp dụng lại khi ngoại tuyến; thiếu thì thành phần Không khả dụng hoặc hiển thị màn no internet.
- Splash, Languages, giới thiệu (trừ gợi ý OB 3), Của tôi, My Theme, đổi ngôn ngữ, Trợ giúp, xóa mục, tiện ích Đồng hồ/Lịch hoạt động ngoại tuyến.
- Chính sách tải một lần rồi lưu `PolicyDocumentCache`, các lần sau không gọi lại.
- Tiện ích Đồng hồ/Lịch không cần mạng: `TextClock` tự cập nhật giờ, `CalendarRefreshReceiver` vẽ lại tiện ích Lịch/Ngày khi sang ngày; cập nhật thời tiết theo lịch thuộc ngoài phạm vi 1.0.
- Theo dõi kết nối bằng `ConnectivityManager.NetworkCallback` để tự tải lại khi quay về từ Go setting.
- Room migration và DataStore giữ ngôn ngữ, trạng thái giới thiệu, Của tôi, thiết kế qua nâng cấp ứng dụng.

### Ghi log

- App dùng Timber (cần xác nhận) chỉ ở bản debug; bản phát hành chỉ gửi lỗi qua công cụ báo lỗi.
- Sự kiện phân tích: hoàn tất Languages kèm ngôn ngữ, hoàn tất và bỏ qua giới thiệu, mở chi tiết Chủ đề, bắt đầu và kết thúc Áp dụng tất cả kèm kết quả và số mục, thử lại, xem trước và áp dụng hình nền, nhấn Rate app, Share.
- `AnalyticsDataSource` kiểm tra công tắc `analyticsEnabled` trước mỗi sự kiện và tắt thu thập ngay khi người dùng tắt.
- Tham số sự kiện chỉ dùng mã nội dung và mã kết quả, không chứa dữ liệu cá nhân.
- Backend log JSON có `requestId`, đường dẫn, mã trạng thái, thời gian xử lý; không log IP đầy đủ và tọa độ.
- [Cần xác nhận] ngoài phạm vi 1.0: backend ghi lỗi gọi nhà cung cấp thời tiết và tỷ lệ trúng bộ nhớ đệm để theo dõi chi phí.

## 11. Ánh xạ yêu cầu phi chức năng

| Yêu cầu | Cách đáp ứng | Thành phần |
| --- | --- | --- |
| Splash không quá 2 giây, khởi động nguội đến Home tương tác được không quá 3 giây (UC-001, UC-003). | Khởi tạo nhẹ trong Application, Koin khởi tạo lười; Home hiển thị bộ nhớ đệm từ Room trước rồi mới làm mới mạng; dùng Baseline Profile. | SplashScreen, StartupViewModel, HomeViewModel, KoinAppModule, CatalogRepository |
| Đổi ngôn ngữ áp dụng ngay không khởi động lại, trong 1 giây, chuỗi có đủ bản dịch 11 ngôn ngữ, giữ qua nâng cấp (UC-001, UC-017). | `AppCompatDelegate.setApplicationLocales` lưu và tái tạo Activity; mã ngôn ngữ đồng thời lưu DataStore; tài nguyên chuỗi cho 11 ngôn ngữ có kiểm tra lint thiếu bản dịch. | LanguageScreen, LanguageViewModel, StartupPrefsRepository, PreferencesDataStore |
| Bố cục chịu chuỗi dài, đảo chiều khi viết từ phải sang trái, ngày giờ nhiệt độ theo khu vực (UC-003, UC-017). | Compose dùng `Modifier.weight` và xuống dòng thay cho cắt chữ; bật `supportsRtl`; định dạng bằng `DateTimeFormatter` theo locale hiện tại; tiện ích dùng `TextClock` theo locale và CalendarRefreshReceiver vẽ lại khi nhận LOCALE_CHANGED. | HomeScreen, BaseThemeWidgetProvider, CalendarRefreshReceiver, MineScreen |
| Mọi yêu cầu mạng có khung chờ, quá 15 giây báo lỗi kèm Retry (UC-001, UC-003 đến UC-016, UC-019, UC-020). | `HttpTimeout` 15 giây trong `HttpClient`; UiState Loading hiển thị khung chờ; Error có hành động Retry gọi lại đúng yêu cầu thất bại. | CatalogRemoteDataSource, WeatherRemoteDataSource, PolicyRemoteDataSource, NoInternetScreen |
| Ngoại tuyến hiển thị bộ nhớ đệm, chưa có thì màn no internet kèm Go setting và Retry (UC-003, UC-007, UC-008, UC-009). | Repository theo mô hình bộ nhớ đệm trước; NetworkCallback tự tải lại khi có mạng. | CatalogRepository, ThemesPackDatabase, NoInternetScreen |
| Lưới chỉ tải ảnh thu nhỏ, ảnh đầy đủ chỉ khi xem trước hoặc áp dụng; mỗi lần áp dụng chỉ lấy tài nguyên thành phần được chọn (UC-003, UC-004, UC-005, UC-007, UC-009, UC-015). | Backend trả tách `thumbnailUrl` và `fullImageUrl`; app chỉ tải `ResourceFile` theo mã mục được chọn. | CatalogRepository, ResourceFileRepository, ContentService |
| Mọi kết nối máy chủ dùng HTTPS (UC-003, UC-007, UC-009, UC-019). | `network_security_config` cấm cleartext; backend chỉ mở HTTPS sau cân bằng tải. | CatalogRemoteDataSource, CatalogModule |
| Giữ màn, lựa chọn, tiến độ khi vào nền, có cuộc gọi đến, xoay màn hình (UC-001, UC-002, UC-004, UC-005, UC-007 đến UC-014, UC-016, UC-017). | SavedStateHandle cho lựa chọn và trang; tiến độ Áp dụng tất cả lưu Room; cuộc gọi xử lý qua vòng đời, không cần READ_PHONE_STATE. | OnboardingViewModel, ThemeInstallViewModel, ApplyAllViewModel, ApplySessionRepository, DiyIconViewModel, WidgetViewModel |
| Quay lại Home hoặc thư viện giữ tab và vị trí cuộn; đổi tab nhanh hủy yêu cầu cũ (UC-003, UC-007, UC-014, UC-015, UC-016). | `rememberLazyGridState` lưu trong ViewModel, `flatMapLatest` cho tab Category, `cachedIn(viewModelScope)` cho Paging. | HomeViewModel, WallpaperViewModel, MyThemeViewModel |
| Nhãn cho trình đọc màn hình, vùng chạm tối thiểu 48 x 48 dp (nhiều UC). | Thành phần dùng chung của design system đặt `contentDescription` và `minimumInteractiveComponentSize`; kiểm thử với Accessibility Scanner. | HomeScreen, ThemeInstallScreen, SelectedIconsScreen, MyThemeScreen, PermissionRationaleSheet |
| Hộp thoại quyền mở trong 1 giây, trạng thái quyền đọc lại khi trở lại tiền cảnh, vị trí không gửi cho quảng cáo hay phân tích (UC-002, UC-019). | [Cần xác nhận] ngoài phạm vi 1.0 vì tiện ích Thời tiết chưa phát triển. Nếu làm: `ActivityResultLauncher` đăng ký sẵn; `LifecycleEventObserver` ON_RESUME đọc `checkSelfPermission` và `shouldShowRequestPermissionRationale`; vị trí chỉ đi qua WeatherRepository. | LocationPermissionViewModel, LocationDataSource, WeatherRepository |
| Kiểm tra khả dụng và dung lượng trong 2 giây; đặt hình nền trong 3 giây sau khi có ảnh, cắt không méo (UC-004, UC-005, UC-007). | Khả dụng lấy từ một lệnh gọi backend kèm kích thước tài nguyên; cắt ảnh trên `Dispatchers.Default` theo tỷ lệ `WindowMetrics` rồi gọi WallpaperManager. | CheckAvailabilityUseCase, SetWallpaperUseCase, WallpaperSystemDataSource |
| Không hiển thị quảng cáo trong luồng Áp dụng tất cả, màn loại trừ, không che hộp thoại hệ thống, không làm chậm áp dụng (UC-001, UC-004, UC-005, UC-006, UC-009, UC-020). | `AdEligibilityPolicy` đọc cờ luồng đang chạy và mã màn; tải quảng cáo bất đồng bộ, timeout 15 giây, ẩn vùng khi lỗi. | AdEligibilityPolicy, AdViewModel, AdBannerSlot, AdsDataSource |
| Tài nguyên tải dở bị xóa khi luồng dừng bất thường; ảnh lối tắt và tiện ích lưu riêng, không nằm trong bộ nhớ đệm (UC-004, UC-005, UC-008, UC-012). | `ResourceFile.isComplete` và `isPersistent`; dọn tệp tải dở khi luồng dừng và ở lần khởi động ứng dụng kế tiếp; ảnh riêng nằm trong filesDir; cấu hình tiện ích bị gỡ do `AppWidgetProvider.onDeleted` gọi `WidgetConfigStore.delete`. | ResourceFileRepository, LocalFileStore, WidgetConfigStore |
| Ghi sự kiện phân tích theo từng UC, không chứa dữ liệu cá nhân, tôn trọng công tắc chia sẻ dữ liệu (UC-001, UC-003, UC-004, UC-006, UC-007, UC-018, UC-019). | Danh mục sự kiện tập trung, kiểm tra `analyticsEnabled` trước khi gửi, tham số chỉ là mã. | AnalyticsDataSource, SettingsRepository |
| Lọc Select App trong 300 mili giây; xem trước DIY và chỉnh sửa tiện ích cập nhật trong 300 mili giây (UC-008, UC-011, UC-012, UC-013). | Danh sách ứng dụng nạp một lần vào bộ nhớ, lọc trên luồng phụ; kết xuất xem trước bằng Canvas với ảnh đã thu nhỏ. | SelectAppScreen, MatchInstalledAppsUseCase, RenderDiyIconUseCase, WidgetEditViewModel |
| Danh sách ứng dụng đã cài không rời thiết bị; ảnh cá nhân không tải lên máy chủ (UC-008, UC-010, UC-012, UC-013). | InstalledAppsDataSource và ImportPhotoUseCase chỉ ghi Room và filesDir; không có API nào nhận các dữ liệu này. | InstalledAppsDataSource, ImportPhotoUseCase, LocalFileStore |
| Tiện ích hiển thị lại sau khởi động thiết bị, thời tiết và pin cập nhật theo lịch hệ thống, không dịch vụ nền thường trực (UC-009, UC-013). | Hệ thống gọi AppWidgetProvider.onUpdate; TextClock tự cập nhật giờ; CalendarRefreshReceiver đặt lại báo thức khi sang ngày. [Cần xác nhận] Chưa kiểm chứng báo thức được đặt lại sau khi khởi động lại thiết bị. Thời tiết và pin ngoài phạm vi 1.0. | BaseThemeWidgetProvider, CalendarRefreshReceiver, WidgetInstanceRepository |
| Kiểm thử hình nền và lối tắt trên trình khởi chạy Google Pixel, Samsung, Xiaomi, OPPO; giải thích giới hạn trong Trợ giúp (UC-007, UC-008). | Ma trận kiểm thử thiết bị; bài Trợ giúp về huy hiệu biểu tượng và màn hình khóa bị ghi đè. | ShortcutSystemDataSource, WallpaperSystemDataSource, PrivacyHelpScreen |
| Danh sách My Theme và Của tôi hiển thị trong 1 giây, dùng ảnh thu nhỏ, ngoại tuyến, giữ qua nâng cấp (UC-014, UC-015). | Truy vấn Room có chỉ mục `appliedAt`, `savedAt`; ảnh `previewPath` thu nhỏ; migration có kiểm thử. | MyDesignsViewModel, MyThemeViewModel, ThemesPackDatabase |
| Xóa hoàn tất trong 1 giây, quá 15 giây hủy và báo lỗi, khóa nút Delete, hộp thoại giữ khi xoay (UC-014, UC-016). | Xóa trong transaction Room với `withTimeout`; trạng thái hộp thoại lưu SavedStateHandle. | MyThemeViewModel, AppliedItemRepository, DesignRepository |
| Hộp thoại đánh giá hoặc bảng chia sẻ mở trong 2 giây, quá 15 giây mở trang Google Play (UC-018). | Gọi `requestReviewFlow` với timeout, dự phòng Intent tới trang ứng dụng. | InAppReviewDataSource, MineViewModel |
| Trợ giúp và tùy chọn dữ liệu mở trong 1 giây, ngoại tuyến; công tắc có hiệu lực ngay và giữ qua nâng cấp (UC-019). | Nội dung trợ giúp là tài nguyên trong app; công tắc lưu DataStore và gọi tắt thu thập ngay. | PrivacyHelpScreen, SettingsRepository, AnalyticsDataSource |
| Quảng cáo tuân thủ chính sách Google Play, khai báo dữ liệu khớp thực tế, quay lại sau khi nhấn giữ nguyên màn (UC-020). | Rà Data safety theo SDK thực dùng; quảng cáo mở ngoài ứng dụng, màn hiện tại không bị hủy. | AdsDataSource, AdBannerSlot |

## 12. Ma trận truy vết

| Use case | Thành phần | API (operationId) | Thực thể |
| --- | --- | --- | --- |
| UC-001 | SplashScreen, LanguageScreen, OnboardingScreen, WelcomeBackScreen, StartupViewModel, LanguageViewModel, OnboardingViewModel, StartupPrefsRepository, CatalogRepository, CatalogRemoteDataSource, PreferencesDataStore, AnalyticsDataSource, KoinAppModule, ThemeController, ThemeService, CatalogModule, PrismaService | getThemeRecommendations | Theme |
| UC-002 | PermissionRationaleSheet, LocationPermissionViewModel, LocationDataSource |  |  |
| UC-003 | HomeScreen, SearchScreen, ThemeCategoryScreen, NoInternetScreen, HomeViewModel, SearchViewModel, CatalogRepository, CatalogRemoteDataSource, ThemesPackDatabase, AnalyticsDataSource, CatalogController, ThemeController, SearchController, CatalogService, ThemeService, SearchService, CatalogModule, PrismaModule, PrismaService, AppThrottlerGuard | getHomeCatalog, listThemes, getSearchSuggestions, searchContent, searchContentByGroup | CachedCategory, CachedContent, Category, Theme, ContentTranslation, SearchKeyword |
| UC-004 | ThemeInstallScreen, ApplyAllScreen, PermissionRationaleSheet, NoInternetScreen, ApplyAllViewModel, LocationPermissionViewModel, ApplyAllOrchestrator, CheckAvailabilityUseCase, SetWallpaperUseCase, PinShortcutUseCase, PinWidgetUseCase, RecordAppliedItemUseCase, MatchInstalledAppsUseCase, CatalogRepository, WallpaperRepository, IconSetRepository, WidgetTemplateRepository, AppliedItemRepository, ApplySessionRepository, ResourceFileRepository, CatalogRemoteDataSource, ThemesPackDatabase, LocalFileStore, WallpaperSystemDataSource, ShortcutSystemDataSource, WidgetSystemDataSource, InstalledAppsDataSource, AnalyticsDataSource, ThemeController, ThemeService, CatalogModule, PrismaService | getThemeDetail, getThemeComponentResources | AppliedItem, ApplySession, ApplySessionItem, ResourceFile, Theme, ThemeComponent, Wallpaper, IconSet, Icon, WidgetTemplate |
| UC-005 | ThemeInstallScreen, HowToInstallScreen, ChooseSizeWidgetScreen, PermissionRationaleSheet, NoInternetScreen, ThemeInstallViewModel, LocationPermissionViewModel, CheckAvailabilityUseCase, SetWallpaperUseCase, PinShortcutUseCase, PinWidgetUseCase, RecordAppliedItemUseCase, CatalogRepository, WallpaperRepository, IconSetRepository, WidgetTemplateRepository, WeatherRepository, AppliedItemRepository, ResourceFileRepository, CatalogRemoteDataSource, WeatherRemoteDataSource, WallpaperSystemDataSource, ShortcutSystemDataSource, WidgetSystemDataSource, ThemeController, WeatherController, ThemeService, WeatherService, CatalogModule | getThemeDetail, getThemeComponentResources, getWeather | AppliedItem, ResourceFile, Theme, ThemeComponent, Wallpaper, IconSet, WidgetTemplate, WeatherCache |
| UC-006 | ThemeInstallScreen, ApplyAllScreen, PermissionRationaleSheet, NoInternetScreen, ThemeInstallViewModel, ApplyAllViewModel, LocationPermissionViewModel, ApplyAllOrchestrator, CheckAvailabilityUseCase, SetWallpaperUseCase, PinShortcutUseCase, PinWidgetUseCase, RecordAppliedItemUseCase, CatalogRepository, AppliedItemRepository, ApplySessionRepository, ResourceFileRepository, CatalogRemoteDataSource, ThemesPackDatabase, WallpaperSystemDataSource, ShortcutSystemDataSource, AnalyticsDataSource, ThemeController, ThemeService | getThemeComponentResources, getWeather | AppliedItem, ApplySession, ApplySessionItem, ResourceFile, Theme, ThemeComponent |
| UC-007 | WallpaperLibraryScreen, NoInternetScreen, WallpaperViewModel, SetWallpaperUseCase, RecordAppliedItemUseCase, CatalogRepository, WallpaperRepository, AppliedItemRepository, ResourceFileRepository, CatalogRemoteDataSource, LocalFileStore, WallpaperSystemDataSource, AnalyticsDataSource, CatalogController, WallpaperController, CatalogService, ContentService, CatalogModule, PrismaService | getThemeRecommendations, listCategories, listWallpapers, getWallpaperFullImage | AppliedItem, CachedCategory, CachedContent, ResourceFile, Category, Theme, Wallpaper, ContentTranslation |
| UC-008 | IconSetLibraryScreen, SelectedIconsScreen, SelectAppScreen, HowToInstallScreen, NoInternetScreen, IconSetViewModel, PinShortcutUseCase, RecordAppliedItemUseCase, MatchInstalledAppsUseCase, IconSetRepository, AppliedItemRepository, ResourceFileRepository, CatalogRemoteDataSource, LocalFileStore, ShortcutSystemDataSource, InstalledAppsDataSource, CatalogController, IconSetController, CatalogService, ContentService, CatalogModule, PrismaService | listCategories, listIconSets, getIconSetDetail, getIconFullImages | AppliedItem, CachedCategory, CachedContent, ResourceFile, Category, IconSet, Icon, ContentTranslation |
| UC-009 | HowToInstallScreen, WidgetLibraryScreen, ChooseSizeWidgetScreen, PermissionRationaleSheet, NoInternetScreen, BaseThemeWidgetProvider, WidgetViewModel, LocationPermissionViewModel, PinWidgetUseCase, RecordAppliedItemUseCase, CatalogRepository, WidgetTemplateRepository, WeatherRepository, AppliedItemRepository, WidgetInstanceRepository, CatalogRemoteDataSource, WeatherRemoteDataSource, ThemesPackDatabase, WidgetConfigStore, WidgetSystemDataSource, CalendarRefreshReceiver, LocationDataSource, CatalogController, WidgetTemplateController, WeatherController, CatalogService, ContentService, WeatherService, CatalogModule, WeatherModule, PrismaService, AppThrottlerGuard | getThemeRecommendations, getWeather, listCategories, listWidgetTemplates, getWidgetTemplateResources | AppliedItem, WidgetInstance, CachedCategory, CachedContent, Category, WidgetTemplate, ContentTranslation, WeatherCache |
| UC-010 | WidgetLibraryScreen, PhotoCropScreen, NoInternetScreen, BaseThemeWidgetProvider, WidgetViewModel, PinWidgetUseCase, RecordAppliedItemUseCase, ImportPhotoUseCase, WidgetTemplateRepository, AppliedItemRepository, WidgetInstanceRepository, CatalogRemoteDataSource, LocalFileStore, WidgetConfigStore, WidgetSystemDataSource, CalendarRefreshReceiver, WidgetTemplateController, ContentService | getThemeRecommendations, listCategories, listWidgetTemplates, getWidgetTemplateResources | AppliedItem, WidgetInstance, WidgetTemplate |
| UC-011 | PhotoCropScreen, WidgetEditScreen, PermissionRationaleSheet, NoInternetScreen, BaseThemeWidgetProvider, WidgetEditViewModel, LocationPermissionViewModel, ImportPhotoUseCase, WeatherRepository, WidgetInstanceRepository, WeatherRemoteDataSource, ThemesPackDatabase, WidgetConfigStore, WidgetSystemDataSource, CalendarRefreshReceiver, LocationDataSource, WeatherController, WeatherService, WeatherModule | getWeather | WidgetInstance, WeatherCache |
| UC-012 | SelectedIconsScreen, SelectAppScreen, PhotoCropScreen, DiyHubScreen, DiyIconEditorScreen, IconSetViewModel, DiyIconViewModel, PinShortcutUseCase, RecordAppliedItemUseCase, MatchInstalledAppsUseCase, RenderDiyIconUseCase, ImportPhotoUseCase, IconSetRepository, AppliedItemRepository, DesignRepository, CatalogRemoteDataSource, LocalFileStore, ShortcutSystemDataSource, InstalledAppsDataSource, IconSetController, ContentService, CatalogModule | listIconStyles | AppliedItem, DiyDesign, IconStyle |
| UC-013 | ChooseSizeWidgetScreen, PhotoCropScreen, DiyHubScreen, DiyWidgetEditorScreen, PermissionRationaleSheet, BaseThemeWidgetProvider, DiyWidgetViewModel, LocationPermissionViewModel, PinWidgetUseCase, RecordAppliedItemUseCase, ImportPhotoUseCase, WidgetTemplateRepository, WeatherRepository, AppliedItemRepository, DesignRepository, WidgetInstanceRepository, CatalogRemoteDataSource, WeatherRemoteDataSource, LocalFileStore, WidgetConfigStore, WidgetSystemDataSource, CalendarRefreshReceiver, LocationDataSource, WidgetTemplateController, WeatherController, ContentService, WeatherService, CatalogModule, WeatherModule, PrismaService | getWeather, listWidgetTemplates, getWidgetTemplateResources | AppliedItem, DiyDesign, WidgetInstance, WidgetTemplate, WeatherCache |
| UC-014 | SelectedIconsScreen, DiyIconEditorScreen, DiyWidgetEditorScreen, MyDesignsScreen, DiyIconViewModel, DiyWidgetViewModel, MyDesignsViewModel, PinShortcutUseCase, PinWidgetUseCase, RenderDiyIconUseCase, DesignRepository, ThemesPackDatabase, LocalFileStore | listWidgetTemplates, getWidgetTemplateResources, listIconStyles | DiyDesign, IconStyle |
| UC-015 | WallpaperLibraryScreen, SelectedIconsScreen, ChooseSizeWidgetScreen, MineScreen, MyThemeScreen, NoInternetScreen, WallpaperViewModel, IconSetViewModel, WidgetViewModel, MyThemeViewModel, MineViewModel, SetWallpaperUseCase, PinShortcutUseCase, PinWidgetUseCase, RecordAppliedItemUseCase, WallpaperRepository, IconSetRepository, WidgetTemplateRepository, AppliedItemRepository, ResourceFileRepository, CatalogRemoteDataSource, ThemesPackDatabase, WallpaperSystemDataSource, ShortcutSystemDataSource, WidgetSystemDataSource, InstalledAppsDataSource, ThemeController, WallpaperController, IconSetController, WidgetTemplateController, ContentService | getWallpaperFullImage, getIconFullImages, getWidgetTemplateResources | AppliedItem, DiyDesign, ResourceFile, Wallpaper, IconSet, Icon |
| UC-016 | MineScreen, MyThemeScreen, MyThemeViewModel, AppliedItemRepository, ThemesPackDatabase |  | AppliedItem, DiyDesign |
| UC-017 | LanguageScreen, MineScreen, LanguageViewModel, MineViewModel, StartupPrefsRepository, PreferencesDataStore |  |  |
| UC-018 | MineScreen, MineViewModel, SettingsRepository, AnalyticsDataSource, InAppReviewDataSource |  |  |
| UC-019 | MineScreen, PrivacyHelpScreen, NoInternetScreen, MineViewModel, LocationPermissionViewModel, SettingsRepository, PolicyRemoteDataSource, ThemesPackDatabase, PreferencesDataStore, LocationDataSource, AdsDataSource, AnalyticsDataSource, PolicyController, PolicyService, PolicyModule, PrismaModule, PrismaService | listPolicyDocuments | PolicyDocumentCache, PolicyDocument |
| UC-020 | SplashScreen, HomeScreen, ThemeInstallScreen, AdBannerSlot, AdViewModel, AdEligibilityPolicy, SettingsRepository, PreferencesDataStore, AdsDataSource |  |  |

## 13. Rủi ro

| Rủi ro | Giảm thiểu |
| --- | --- |
| Hành vi ghim lối tắt và tiện ích khác nhau giữa trình khởi chạy (không hỗ trợ, không trả callback, gắn huy hiệu), làm sai kết quả hoặc ghi thiếu Của tôi. | Kiểm tra `isRequestPinShortcutSupported`/`isRequestPinAppWidgetSupported`, timeout chờ xác nhận tính chưa hoàn tất, kiểm thử trên Pixel, Samsung, Xiaomi, OPPO, bài Trợ giúp giải thích giới hạn. |
| Một số hãng ghi đè hình nền màn hình khóa hoặc không hỗ trợ FLAG_LOCK, làm Both chỉ thành công một phần. | Ghi kết quả riêng từng đích, hiển thị Retry cho đích thất bại, ẩn Lock screen khi phát hiện không hỗ trợ. |
| Đọc danh sách ứng dụng đã cài có thể bị Google Play xem là dữ liệu nhạy cảm. | Chỉ dùng `<queries>` launcher intent, không dùng QUERY_ALL_PACKAGES, khai báo Data safety rằng dữ liệu không rời thiết bị. |
| Đổi ngôn ngữ ngay trên Android 8 đến 12 phụ thuộc AppCompat, có thể không cập nhật tiện ích đã vẽ. | Dùng `AppCompatDelegate.setApplicationLocales`; CalendarRefreshReceiver nhận LOCALE_CHANGED và vẽ lại tiện ích. |
| API backend không xác thực dễ bị cào nội dung hoặc lạm dụng proxy thời tiết làm tăng chi phí. | Giới hạn tần suất theo IP, CDN cho ảnh; proxy thời tiết và `WeatherCache` ngoài phạm vi 1.0; cân nhắc Play Integrity ở bản sau (đưa vào backlog). |
| Nhiều vấn đề mở trong SRS chưa chốt: ISS-001 đến ISS-034 (dòng chữ quảng cáo trên Splash, danh sách 11 ngôn ngữ có tên chưa chuẩn như Germany, Italy, ngưỡng Welcome Back, vị trí quảng cáo, nhãn Unlock, mở tiện ích tại màn chỉnh sửa ISS-033, gom lối tắt theo bộ ISS-034). | Ghi giả định [Cần xác nhận] trong tài liệu, chốt với PO trước pha API; thiết kế cấu hình hóa (ngưỡng ngày, vị trí quảng cáo) để đổi không cần sửa kiến trúc. |
| SRS dùng lẫn tên My Theme cho cả danh sách thiết kế (UC-014) và Của tôi (UC-015, UC-016), dễ gây nhầm điều hướng và dữ liệu. | Tách rõ hai bảng `DiyDesign` và `AppliedItem`, hai màn MyDesignsScreen và MyThemeScreen; cần PO xác nhận lối vào và tên hiển thị. |
| Chưa chốt nhà cung cấp quảng cáo, biểu mẫu đồng ý, phân tích, thời tiết. | Bọc sau `AdsDataSource`, `AnalyticsDataSource`, `WeatherService` để thay nhà cung cấp không ảnh hưởng tầng trên. |
| Không có công cụ quản trị nội dung, nạp nội dung bằng script có thể sai dữ liệu (thiếu thành phần, thiếu bản dịch, chưa xác nhận quyền). | Script seed kiểm tra ràng buộc (đủ ba thành phần, `licenseConfirmed`, đủ bản dịch tiếng Anh) trước khi chuyển PUBLISHED. |
| Tiện ích RemoteViews chỉ dùng được các view RemoteViews hỗ trợ, giới hạn bố cục so với giao diện thiết kế. | Đồng hồ dùng `TextClock` tự cập nhật; chữ ngày và lưới lịch vẽ thành ảnh gắn bằng `setImageViewBitmap`, vẽ lại sau nửa đêm qua CalendarRefreshReceiver; xác nhận trong thử nghiệm sớm (MVP spike). |
| Báo thức không chính xác (`setWindow`) có thể trễ vài phút nên tiện ích Lịch/Ngày đổi ngày chậm; chưa kiểm chứng báo thức còn sau khi khởi động lại thiết bị. | Đặt lại báo thức trong `AppWidgetProvider.onUpdate` và khi ghim tiện ích thành công; cân nhắc BOOT_COMPLETED nếu thử nghiệm cho thấy cần. |
| Bộ nhớ thiết bị đầy hoặc ứng dụng bị hệ thống dừng giữa luồng làm hỏng dữ liệu cục bộ. | Ghi tệp tạm rồi đổi tên nguyên tử, transaction Room, cờ `isComplete` và dọn khi khởi động lại. |
| Phông chữ và nội dung cần giấy phép phù hợp và hiển thị đủ dấu tiếng Việt. | Danh sách phông chữ được pháp lý duyệt, kiểm tra hiển thị 11 ngôn ngữ trước khi phát hành. |

## Các điểm cần xác nhận (144)

| Vị trí | Nội dung |
| --- | --- |
| Giới thiệu › Phạm vi | - Tiện ích loại Ảnh riêng: không thuộc danh sách loại tiện ích; ảnh tải lên (UC-010) chỉ dùng làm nền cho mẫu Đồng hồ, Lịch hỗ trợ nền ảnh. |
| Ngữ cảnh hệ thống (C4 mức 1) › Hệ thống ngoài CDN ảnh và tài nguyên | Phát ảnh thu nhỏ, ảnh đầy đủ, gói tài nguyên mẫu tiện ích qua HTTPS; app tải trực tiếp theo URL do backend trả. |
| Ngữ cảnh hệ thống (C4 mức 1) › Hệ thống ngoài SDK quảng cáo | SRS chưa nêu nhà cung cấp (giả định Google Mobile Ads); tải và hiển thị quảng cáo trong giao diện. |
| Ngữ cảnh hệ thống (C4 mức 1) › Hệ thống ngoài Biểu mẫu đồng ý quảng cáo | Giả định Google UMP; xin và quản lý đồng ý quảng cáo cá nhân hóa theo thị trường. |
| Ngữ cảnh hệ thống (C4 mức 1) › Hệ thống ngoài Công cụ phân tích | SRS chưa nêu công cụ (giả định Firebase Analytics); ghi sự kiện theo công tắc chia sẻ dữ liệu. |
| Công nghệ và ràng buộc › App AlarmManager + BroadcastReceiver | Chưa kiểm chứng báo thức được đặt lại sau khi khởi động lại thiết bị. |
| Công nghệ và ràng buộc › App Coil | Tải và lưu đệm ảnh thu nhỏ, ảnh xem trước. |
| Công nghệ và ràng buộc › App SDK quảng cáo + biểu mẫu đồng ý | Hiển thị quảng cáo trong giao diện và quản lý đồng ý. |
| Công nghệ và ràng buộc › App Công cụ phân tích và báo lỗi | Ghi sự kiện sử dụng và lỗi, tôn trọng công tắc chia sẻ dữ liệu. |
| Công nghệ và ràng buộc › Backend @nestjs/throttler | Giới hạn tần suất theo IP để chống cào nội dung vì API không có xác thực. |
| Công nghệ và ràng buộc › Backend Pino (nestjs-pino) | Log JSON có mã yêu cầu, không ghi dữ liệu cá nhân. |
| Công nghệ và ràng buộc › Backend Kho lưu trữ đối tượng + CDN | Lưu và phát ảnh, gói tài nguyên; backend chỉ trả URL. |
| Công nghệ và ràng buộc › Giả định | Nhà cung cấp quảng cáo là Google Mobile Ads và biểu mẫu đồng ý là Google UMP. |
| Công nghệ và ràng buộc › Giả định | Công cụ phân tích là Firebase Analytics, báo lỗi là Firebase Crashlytics. |
| Công nghệ và ràng buộc › Giả định | Ảnh và tài nguyên lưu trên kho lưu trữ đối tượng tương thích S3 phía sau CDN. |
| Công nghệ và ràng buộc › Giả định | Nội dung được nạp vào MySQL bằng script seed của đội dự án vì không có công cụ quản trị. |
| Công nghệ và ràng buộc › Giả định | Ngưỡng hiển thị màn Welcome Back! là 7 ngày không mở ứng dụng (ISS-011 chưa chốt). |
| Công nghệ và ràng buộc › Giả định | Danh sách 11 ngôn ngữ, cách đánh số vị trí quảng cáo và tần suất theo các ISS mở trong SRS. |
| Công nghệ và ràng buộc › Giả định | `TextClock` trong RemoteViews hiển thị cả giờ và ngày nên tiện ích Đồng hồ, Lịch tự cập nhật mà không cần báo thức từng phút; AlarmManager chỉ dùng để vẽ lại tiện ích Lịch/Ngày khi sang ngày, độ trễ vài phút của báo thức không chính xác là chấp nhận được. |
| Công nghệ và ràng buộc › Giả định | Chưa kiểm chứng báo thức được đặt lại sau khi khởi động lại thiết bị. |
| Công nghệ và ràng buộc › Giả định | Bỏ tiện ích Thời tiết và Pin khác với SRS hiện tại (UC-002, UC-009, UC-011, UC-013 và nhánh thời tiết của UC-004, UC-005, UC-006, UC-019); PO cần cập nhật SRS, nội dung Chủ đề chỉ khai báo mẫu tiện ích Đồng hồ hoặc Lịch, và mục Quyền ở UC-019 hiển thị trạng thái không dùng quyền nào. |
| Công nghệ và ràng buộc › Giả định | Ảnh tải lên ở UC-010 và UC-011 chỉ dùng làm nền cho mẫu Đồng hồ, Lịch hỗ trợ nền ảnh, không có tiện ích loại Ảnh riêng. |
| Thành phần › PermissionRationaleSheet | ngoài phạm vi 1.0 (gắn với tiện ích Thời tiết). Màn giải thích quyền vị trí gần đúng (Tiếp tục, Để sau), hướng dẫn Mở cài đặt, ô nhập thành phố thủ công. |
| Thành phần › LocationPermissionViewModel | ngoài phạm vi 1.0 (gắn với tiện ích Thời tiết). Xác định Đã cấp, Chưa cấp, Bị từ chối vĩnh viễn; điều khiển giải thích, hộp thoại, nhập thành phố. |
| Thành phần › WeatherRepository | ngoài phạm vi 1.0. Lấy thời tiết theo vị trí gần đúng hoặc thành phố, giữ dữ liệu cuối kèm thời điểm cập nhật. |
| Thành phần › WeatherRemoteDataSource | ngoài phạm vi 1.0. Gọi backend lấy dữ liệu thời tiết. |
| Thành phần › WidgetConfigStore | Đọc, ghi cấu hình `WidgetInstance` và ảnh nền tiện ích trong filesDir; `delete(appWidgetId)` được `AppWidgetProvider.onDeleted` gọi để xóa cấu hình và ảnh của tiện ích bị gỡ. |
| Thành phần › LocationDataSource | ngoài phạm vi 1.0. Đọc trạng thái quyền mỗi lần trở lại tiền cảnh và lấy vị trí gần đúng. |
| Thành phần › WeatherController | ngoài phạm vi 1.0. Trả thời tiết theo tọa độ gần đúng hoặc thành phố, đơn vị C hoặc F. |
| Thành phần › WeatherService | ngoài phạm vi 1.0. Làm tròn tọa độ, đọc `WeatherCache`, gọi nhà cung cấp khi hết hạn, báo không tìm thấy thành phố. |
| Thành phần › WeatherModule | ngoài phạm vi 1.0. Gom WeatherController, WeatherService, cấu hình khóa nhà cung cấp. |
| Thành phần › AppThrottlerGuard | Giới hạn tần suất theo IP, đặc biệt cho thời tiết và tìm kiếm. |
| Dữ liệu › App › AppliedItem › dedupeKey | Khóa UNIQUE chống trùng: loại + mã nội dung + đích (đích hình nền, gói ứng dụng đích hoặc appWidgetId). |
| Dữ liệu › App › AppliedItem › shortcutId | Mã lối tắt đã ghim để cập nhật biểu tượng và tên khi áp dụng lại. |
| Dữ liệu › App › AppliedItem › widgetInstanceId | Tiện ích cụ thể đã thêm; xóa mục không xóa cấu hình tiện ích. |
| Dữ liệu › App › DiyDesign › createdAt | Thời điểm tạo lần đầu. |
| Dữ liệu › App › WidgetInstance › appWidgetId | Mã tiện ích hệ thống cấp; bản ghi chờ dùng mã tạm âm đến khi nhận xác nhận. |
| Dữ liệu › App › WidgetInstance › status | PENDING (đã chuẩn bị, chờ xác nhận) hoặc ACTIVE. |
| Dữ liệu › App › WidgetInstance › updatedAt | Thời điểm sửa cấu hình gần nhất. |
| Dữ liệu › App › ApplySession › id | Mã phiên. |
| Dữ liệu › App › ApplySessionItem › id | Mã mục phiên. |
| Dữ liệu › App › ApplySessionItem › updatedAt | Thời điểm đổi trạng thái gần nhất. |
| Dữ liệu › App › CachedCategory › categoryKey | Khóa ghép loại nội dung + mã danh mục + ngôn ngữ. |
| Dữ liệu › App › CachedCategory › cachedAt | Thời điểm lưu đệm. |
| Dữ liệu › App › CachedContent › contentKey | Khóa ghép categoryKey + mã nội dung. |
| Dữ liệu › App › CachedContent › position | Thứ tự trong danh mục. |
| Dữ liệu › App › CachedContent › cachedAt | Thời điểm lưu đệm. |
| Dữ liệu › App › ResourceFile › id | Mã tệp. |
| Dữ liệu › App › ResourceFile › variant | Biến thể: FULL, độ phân giải, kích thước tiện ích. |
| Dữ liệu › App › ResourceFile › createdAt | Thời điểm tải. |
| Dữ liệu › App › PolicyDocumentCache › id | Khóa ghép docType + languageCode. |
| Dữ liệu › App › PolicyDocumentCache › version | Phiên bản chính sách. |
| Dữ liệu › App › PolicyDocumentCache › fetchedAt | Thời điểm tải. |
| Dữ liệu › Backend › Category › slug | Mã đọc được, dùng cho danh mục tất cả. |
| Dữ liệu › Backend › Category › updatedAt | Thời điểm cập nhật. |
| Dữ liệu › Backend › Theme › publishedAt | Thời điểm phát hành, dùng sắp xếp. |
| Dữ liệu › Backend › Theme › updatedAt | Thời điểm cập nhật. |
| Dữ liệu › Backend › ThemeComponent › id | Mã liên kết. |
| Dữ liệu › Backend › ThemeComponent › sortOrder | Thứ tự trong tab Install. |
| Dữ liệu › Backend › Wallpaper › width | Chiều rộng gốc để chọn biến thể theo độ phân giải. |
| Dữ liệu › Backend › Wallpaper › height | Chiều cao gốc. |
| Dữ liệu › Backend › Wallpaper › sortOrder | Thứ tự trong danh mục. |
| Dữ liệu › Backend › IconSet › sortOrder | Thứ tự hiển thị. |
| Dữ liệu › Backend › Icon › fileSizeBytes | Dung lượng ảnh đầy đủ. |
| Dữ liệu › Backend › Icon › sortOrder | Thứ tự dòng. |
| Dữ liệu › Backend › WidgetTemplate › isDiyBase | Mẫu dùng trong trình Tự thiết kế Tiện ích. |
| Dữ liệu › Backend › IconStyle › sortOrder | Thứ tự trong dãy Icon Style. |
| Dữ liệu › Backend › IconStyle › status | PUBLISHED hoặc REMOVED. |
| Dữ liệu › Backend › ContentTranslation › id | Mã bản dịch. |
| Dữ liệu › Backend › ContentTranslation › contentType | Loại bản ghi được dịch (liên kết đa hình, không có FK). |
| Dữ liệu › Backend › SearchKeyword › id | Mã từ khóa. |
| Dữ liệu › Backend › SearchKeyword › sortOrder | Thứ tự chip. |
| Dữ liệu › Backend › PolicyDocument › id | Mã tài liệu. |
| Dữ liệu › Backend › PolicyDocument › version | Phiên bản tài liệu. |
| Dữ liệu › Backend › PolicyDocument › updatedAt | Thời điểm cập nhật. |
| Dữ liệu › Backend › WeatherCache | ngoài phạm vi 1.0. Bộ nhớ đệm phản hồi thời tiết theo vị trí làm tròn hoặc thành phố để giảm chi phí nhà cung cấp. |
| Dữ liệu › Backend › WeatherCache › id | Mã bản ghi. |
| Dữ liệu › Backend › WeatherCache › locationKey | Tọa độ làm tròn hoặc tên thành phố chuẩn hóa; không lưu định danh thiết bị. |
| Dữ liệu › Backend › WeatherCache › expiresAt | Hết hạn đệm, giả định 30 phút. |
| API › GET /api/v1/themes/recommendations › Tham số query › limit | Số Chủ đề gợi ý tối đa trả về, mặc định 10, tối đa 20; SRS chưa nêu số lượng thẻ trong carousel. |
| API › GET /api/v1/themes/recommendations › Lỗi › TOO_MANY_REQUESTS | `AppThrottlerGuard` chặn do vượt ngưỡng số yêu cầu. |
| API › GET /api/v1/themes/recommendations › Phản hồi thành công › items › thumbnailUrl | Ảnh thu nhỏ dùng làm ảnh giữ chỗ khi ảnh xem trước chưa tải xong. |
| API › GET /api/v1/catalog/home › Tham số query › contentType | Loại nội dung của danh mục (`Category.contentType`), mặc định THEME cho Home; các thư viện khác dùng lại cùng API. |
| API › GET /api/v1/catalog/home › Lỗi › TOO_MANY_REQUESTS | `AppThrottlerGuard` chặn do vượt ngưỡng số yêu cầu. |
| API › GET /api/v1/catalog/home › Phản hồi thành công › categories › slug | Định danh dạng chữ của danh mục, dùng cho sự kiện phân tích. |
| API › GET /api/v1/catalog/home › Phản hồi thành công › featuredThemes › categoryId | Danh mục của Chủ đề, dùng để mở màn Name of category khi nhấn Get Theme trên banner. |
| API › GET /api/v1/themes › Tham số query › categoryId | Mã danh mục, phải thuộc danh sách do `getHomeCatalog` trả về. Bỏ trống nghĩa là danh mục tất cả (dùng cho nút xem tất cả khi danh mục rỗng). |
| API › GET /api/v1/themes › Tham số query › pageSize | Số Chủ đề mỗi trang, mặc định 30, tối đa 60 (bội số của lưới 3 cột). |
| API › GET /api/v1/themes › Lỗi › TOO_MANY_REQUESTS | `AppThrottlerGuard` chặn do vượt ngưỡng số yêu cầu. |
| API › GET /api/v1/themes › Phản hồi thành công › items › previewUrl | Ảnh xem trước lớn cho thẻ vuốt ở màn Name of category; app chỉ tải khi mở màn đó. |
| API › GET /api/v1/themes › Phản hồi thành công › pageSize | Kích thước trang đã áp dụng. |
| API › GET /api/v1/search/suggestions › Lỗi › TOO_MANY_REQUESTS | `AppThrottlerGuard` chặn do vượt ngưỡng số yêu cầu. |
| API › GET /api/v1/search/suggestions › Phản hồi thành công › themes › categoryId | Danh mục để mở màn Name of category. |
| API › GET /api/v1/search › Tham số query › keyword | Từ khóa đã bỏ khoảng trắng hai đầu, không rỗng. Độ dài tối đa 50 ký tự. |
| API › GET /api/v1/search › Tham số query › limitPerGroup | Số kết quả tối đa mỗi nhóm cho danh sách ngang, mặc định 10, tối đa 20. |
| API › GET /api/v1/search › Lỗi › KEYWORD_TOO_LONG | `keyword` vượt 50 ký tự. |
| API › GET /api/v1/search › Lỗi › TOO_MANY_REQUESTS | `AppThrottlerGuard` chặn do vượt ngưỡng số yêu cầu. |
| API › GET /api/v1/search › Phản hồi thành công › keyword | Từ khóa đã chuẩn hóa mà máy chủ dùng để tìm; app so khớp để bỏ kết quả của yêu cầu cũ. |
| API › GET /api/v1/search › Phản hồi thành công › themes › items › categoryId | Danh mục để mở màn Name of category. |
| API › GET /api/v1/search › Phản hồi thành công › themes › hasMore | Còn kết quả ngoài giới hạn, dùng để hiển thị mũi tên xem thêm. |
| API › GET /api/v1/search › Phản hồi thành công › iconSets › hasMore | Còn kết quả ngoài giới hạn. |
| API › GET /api/v1/search › Phản hồi thành công › widgetTemplates › items › widgetType | Loại tiện ích (vd CLOCK, WEATHER, PHOTO). |
| API › GET /api/v1/search › Phản hồi thành công › widgetTemplates › hasMore | Còn kết quả ngoài giới hạn. |
| API › GET /api/v1/search/groups/{contentType} › Tham số query › pageSize | Mặc định 30, tối đa 60. |
| API › GET /api/v1/search/groups/{contentType} › Lỗi › TOO_MANY_REQUESTS | `AppThrottlerGuard` chặn do vượt ngưỡng số yêu cầu. |
| API › GET /api/v1/search/groups/{contentType} › Phản hồi thành công › items › categoryId | Chỉ có với THEME, dùng mở màn Name of category. |
| API › GET /api/v1/themes/{id} › Tham số query › languageCode | Mã ngôn ngữ giao diện để trả tên Chủ đề, bộ biểu tượng, mẫu tiện ích đã dịch. |
| API › GET /api/v1/themes/{id} › Lỗi › TOO_MANY_REQUESTS | `AppThrottlerGuard` chặn do vượt ngưỡng số yêu cầu. |
| API › GET /api/v1/themes/{id} › Phản hồi thành công › previewUrl | Ảnh xem trước Chủ đề. |
| API › GET /api/v1/themes/{id}/resources › Tham số query › itemIds | Mã các mục được chọn: `wallpaperId`, các `Icon.id` hoặc các `widgetTemplateId`; phải thuộc Chủ đề, không rỗng. Tối đa 100 mã mỗi yêu cầu. |
| API › GET /api/v1/themes/{id}/resources › Lỗi › TOO_MANY_REQUESTS | `AppThrottlerGuard` chặn do vượt ngưỡng số yêu cầu. |
| API › GET /api/v1/themes/{id}/resources › Phản hồi thành công › items › downloadUrl | Đường dẫn tải tệp trên CDN (`Wallpaper.fullImageUrl`, `Icon.fullImageUrl` hoặc `WidgetTemplate.resourceBundleUrl`); SRS chưa nêu cơ chế ký URL có hạn. |
| API › GET /api/v1/weather › Tham số query › lat | Vĩ độ gần đúng (từ quyền `ACCESS_COARSE_LOCATION`); bắt buộc đi cùng `lon` khi không có `city`. App làm tròn 2 chữ số thập phân trước khi gửi. |
| API › GET /api/v1/weather › Tham số query › languageCode | Mã ngôn ngữ để dịch tên địa điểm và tình trạng thời tiết. |
| API › GET /api/v1/weather › Lỗi › TOO_MANY_REQUESTS | `AppThrottlerGuard` chặn do vượt ngưỡng số yêu cầu. |
| API › GET /api/v1/weather › Lỗi › WEATHER_PROVIDER_ERROR | Nhà cung cấp thời tiết lỗi và không có bản đệm còn hạn; tiện ích giữ dữ liệu cuối kèm thời điểm cập nhật. |
| API › GET /api/v1/weather › Phản hồi thành công › condition | Tình trạng thời tiết. Tập giá trị chuẩn hóa do backend định nghĩa. |
| API › GET /api/v1/weather | Tiện ích Thời tiết ngoài phạm vi 1.0 theo quyết định kỹ thuật; API giữ lại để truy vết apiDataMappings của UC-005, không có việc nền định kỳ gọi API này. |
| API › GET /api/v1/categories › Lỗi › INVALID_LANGUAGE_CODE | `languageCode` không thuộc danh sách ngôn ngữ hỗ trợ. |
| API › GET /api/v1/wallpapers/{id}/full-image › Tham số query › screenWidth | Vì app khai báo `<uses-feature android:required="false" />` cho `android.hardware.screen.portrait`, `android.hardware.screen.landscape`, `android.hardware.wifi`, `android.hardware.camera`, `android.hardware.camera.autofocus`, app luôn gửi kích thước theo chiều dọc tự nhiên của thiết bị. |
| API › GET /api/v1/icon-sets › Tham số query › pageSize | Kích thước trang. |
| API › GET /api/v1/icon-sets/{id} › Tham số query › languageCode | Ngôn ngữ để trả tên bộ. |
| API › GET /api/v1/widget-templates › Tham số query › pageSize | Kích thước trang. |
| API › GET /api/v1/widget-templates/{id}/resources › Phản hồi thành công › layouts › layoutPath | Đường dẫn tệp bố cục trong gói. |
| API › GET /api/v1/widget-templates/{id}/resources › Phản hồi thành công › layouts › requiredConfig | Cấu hình bắt buộc của kích thước, ví dụ `city` với tiện ích thời tiết (tiện ích Thời tiết ngoài phạm vi 1.0). |
| API › GET /api/v1/widget-templates/{id}/resources › Phản hồi thành công › layouts | Mô tả bố cục theo từng kích thước trong gói tài nguyên. |
| API › GET /api/v1/icon-styles › Tham số query › page | Số trang, bắt đầu từ 1; mặc định 1. |
| API › GET /api/v1/icon-styles › Tham số query › pageSize | Số mẫu mỗi trang, mặc định 50, tối đa 100. |
| API › GET /api/v1/icon-styles › Lỗi › RATE_LIMITED | Vượt giới hạn tần suất của `AppThrottlerGuard`. |
| API › GET /api/v1/icon-styles › Phản hồi thành công › page | Trang hiện tại. |
| API › GET /api/v1/icon-styles › Phản hồi thành công › pageSize | Số mục mỗi trang. |
| API › GET /api/v1/icon-styles › Phản hồi thành công › total | Tổng số mẫu kiểu đang phát hành. |
| API › GET /api/v1/policies › Lỗi › TOO_MANY_REQUESTS | Vượt giới hạn tần suất của `AppThrottlerGuard`; app hiển thị thông báo lỗi kèm Retry. |
| API › GET /api/v1/policies › Phản hồi thành công › items › docType | Loại tài liệu, giá trị đề xuất: `PRIVACY_POLICY`, `TERMS_OF_USE`. |
| API › GET /api/v1/policies › Phản hồi thành công › items › version | Số phiên bản tài liệu, dùng để app nhận biết nội dung trong bộ nhớ đệm. SRS chưa nêu cơ chế làm mới bộ nhớ đệm khi tài liệu đổi phiên bản. |
| API › GET /api/v1/policies › Phản hồi thành công › items › content | Nội dung tài liệu; SRS chưa nêu định dạng (văn bản thuần, Markdown hay HTML). |
| API › GET /api/v1/policies › Phản hồi thành công › items › updatedAt | Thời điểm cập nhật tài liệu gần nhất theo chuẩn ISO 8601. |
| Sơ đồ trạng thái › LocationPermission | ngoài phạm vi 1.0. Xin quyền vị trí gần đúng theo ngữ cảnh tiện ích thời tiết (UC-002). |
| Xử lý lỗi, bảo mật, offline › Bảo mật | ngoài phạm vi 1.0: vị trí gần đúng chỉ gửi tới backend để lấy thời tiết; backend làm tròn tọa độ và không log tọa độ. |
| Xử lý lỗi, bảo mật, offline › Bảo mật | ngoài phạm vi 1.0: khóa API nhà cung cấp thời tiết chỉ nằm ở backend (biến môi trường), không đưa vào app. |
| Xử lý lỗi, bảo mật, offline › Ghi log | ngoài phạm vi 1.0: backend ghi lỗi gọi nhà cung cấp thời tiết và tỷ lệ trúng bộ nhớ đệm để theo dõi chi phí. |
| Yêu cầu phi chức năng (NFR) › #11 | ngoài phạm vi 1.0 vì tiện ích Thời tiết chưa phát triển. Nếu làm: `ActivityResultLauncher` đăng ký sẵn; `LifecycleEventObserver` ON_RESUME đọc `checkSelfPermission` và `shouldShowRequestPermissionRationale`; vị trí chỉ đi qua WeatherRepository. |
| Yêu cầu phi chức năng (NFR) › #18 | Hệ thống gọi AppWidgetProvider.onUpdate; TextClock tự cập nhật giờ; CalendarRefreshReceiver đặt lại báo thức khi sang ngày. Chưa kiểm chứng báo thức được đặt lại sau khi khởi động lại thiết bị. Thời tiết và pin ngoài phạm vi 1.0. |
| Rủi ro và vấn đề mở › #6 | Ghi giả định trong tài liệu, chốt với PO trước pha API; thiết kế cấu hình hóa (ngưỡng ngày, vị trí quảng cáo) để đổi không cần sửa kiến trúc. |

## Ghi chú sửa chữa

| Mục | Mã | Nội dung |
| --- | --- | --- |
| srsInput | INPUT_COMPACTED | Đầu vào quá dài: UC này được rút gọn luồng và mô tả màn hình khi sinh. |
| srsInput | INPUT_COMPACTED | Đầu vào quá dài: UC này được rút gọn luồng và mô tả màn hình khi sinh. |
| srsInput | INPUT_COMPACTED | Đầu vào quá dài: UC này được rút gọn luồng và mô tả màn hình khi sinh. |
| srsInput | INPUT_COMPACTED | Đầu vào quá dài: UC này được rút gọn luồng và mô tả màn hình khi sinh. |
| srsInput | INPUT_COMPACTED | Đầu vào quá dài: UC này được rút gọn luồng và mô tả màn hình khi sinh. |
| srsInput | INPUT_COMPACTED | Đầu vào quá dài: UC này được rút gọn luồng và mô tả màn hình khi sinh. |
| srsInput | INPUT_COMPACTED | Đầu vào quá dài: UC này được rút gọn luồng và mô tả màn hình khi sinh. |
| srsInput | INPUT_COMPACTED | Đầu vào quá dài: UC này được rút gọn luồng và mô tả màn hình khi sinh. |
| diagrams | MERMAID_CHECK_SKIPPED | Không kiểm được cú pháp sơ đồ (dịch vụ kiểm tra không sẵn sàng). |
