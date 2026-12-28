# HAI ĐẤT · App độc lập 0.1.0

**Ứng dụng Flutter/Dart dành riêng cho Android, Windows, Linux, macOS, iOS/iPadOS.**
Không WebView, không mở website để hiển thị thư viện, không phụ thuộc PWA. Website vẫn tồn tại riêng.

## Nội dung

- 20 bản Tổ, 72 vị trí danh mục bài bản, 308 mục lý: tra cứu ngoại tuyến, tìm không dấu, lọc nhóm, hồ sơ và tình trạng kiểm chứng.
- Dấu trang lưu trên máy, không tài khoản; nguồn và video chỉ mở ra ứng dụng ngoài theo yêu cầu.
- Dữ liệu metadata đóng gói từ bốn JSON công khai; không lời ca, không ký âm, không bản thu.
- Dữ liệu nghiên cứu chưa phải nghiệm thu âm nhạc. Các lần cập nhật app là bản cài mới, không tự thay đổi dữ liệu hoặc tự cập nhật.

## Chạy thử

Cài [Flutter SDK 3.38.10](https://docs.flutter.dev/install/archive) và công cụ đích theo [hướng dẫn Flutter](https://docs.flutter.dev/platform-integration).
Từ gốc kho, ví dụ Linux:

```bash
python app/tools/bootstrap.py linux
cd app
flutter pub get --enforce-lockfile
flutter analyze
flutter test
flutter run -d linux
```

Thay `linux` bằng `android`, `windows`, `macos`, `ios` ở bước tạo runner. Runner tạo từ SDK, không tạo web. Chỉ tạo nền tảng trên máy có bộ công cụ phù hợp.

## Gói cài / thử nghiệm

| Hệ | Gói CI | Giới hạn |
|---|---|---|
| Android | APK preview | Khóa phát triển của máy build; không phải chữ ký phân phối chính thức, không đảm bảo cập nhật đè bản trước. |
| Windows x64 | ZIP chứa EXE và DLL/data | Giải nén cả thư mục mới mở EXE. Chưa Authenticode. |
| Linux x64 | tar.gz | Giải nén chạy tệp `hai_dat`; cần GTK 3 tương thích. |
| macOS | tar.gz chứa .app | Bản thử, chưa Developer ID/notarization. |
| iOS/iPadOS | tar.gz chứa .app chưa ký | Chỉ xác minh biên dịch; không thể cài lên iPhone/iPad khi chưa có chứng chỉ Apple. |

[Quy trình tạo app](https://github.com/Form997/Vong-co/actions/workflows/native-app.yml) · [Các bản phát hành](https://github.com/Form997/Vong-co/releases). Gộp vào main sẽ tạo bản preview mới nếu cả năm gói đạt và phiên bản chưa phát hành; không ghi đè bản đã phát hành. Chỉ tuyên bố gói nào đã được kiểm thử/biên dịch thành công sau khi kiểm tra kết quả. Không giả định có App Store/Google Play hoặc chứng chỉ chủ sở hữu.

## Kỹ thuật

`lib/catalog.dart` đọc dữ liệu cài sẵn; `lib/main.dart` giao diện; `tools/prepare.py` tạo gói metadata kèm SHA-256 và mã commit; `tools/bootstrap.py` tạo runner native; `tools/package.py` so khớp byte trong gói thực. Dùng SharedPreferences cho dấu trang; URL Launcher chỉ mở nguồn do người dùng chọn. Không có mạng nền hoặc trình cập nhật tự động.
