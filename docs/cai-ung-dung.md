# Cài ứng dụng HAI ĐẤT

[Cài từ website chính thức](https://form997.github.io/Vong-co/cai-dat/). Đây là **PWA**, tức ứng dụng cài qua trình duyệt; không cần bộ cài riêng và dùng cùng một phiên bản dữ liệu.

- Windows, macOS, Linux: Chrome/Edge có hỗ trợ → menu → cài trang như ứng dụng.
- Android: Chrome → menu → cài ứng dụng/thêm màn hình chính.
- iPhone/iPad: Safari → chia sẻ → thêm vào màn hình chính. Một số phiên bản có tùy chọn mở như ứng dụng web.
- Trình duyệt khác: dùng website bình thường nếu không hỗ trợ cài. Không tuyên bố đã kiểm thử trên thiết bị vật lý hoặc cửa hàng ứng dụng của từng hệ điều hành.

**Ngoại tuyến:** chủ động chọn Lưu bản để đọc ngoại tuyến tại trang cài đặt, chờ trạng thái đã lưu. Service worker đối chiếu SHA-256 từng tệp thuộc danh sách công khai của bản dựng; lỗi tải hoặc khác phiên bản không kích hoạt bản mới. Chỉ lưu trang, mã giao diện, dữ liệu JSON và icon của bản hiện hành; không lưu video, bản nhạc, nguồn ngoài, bản lưu trữ phiên bản trước, dữ liệu cá nhân, mật khẩu hay mã truy cập. Mã phiên bản trực tuyến không được giả lập khi mất mạng. Trình duyệt có thể dọn bộ nhớ; cần kết nối mạng lưu lại nếu xảy ra. Nút Xóa bản lưu trên máy gỡ bản ngoại tuyến và chỉ xóa cache của HAI ĐẤT.

**Cập nhật:** mở [trung tâm phiên bản](https://form997.github.io/Vong-co/phien-ban/) khi có mạng; lưu lại gói đọc từ trang cài đặt. Chủ kho vẫn kiểm soát phát hành qua PR và CI. Không tự tạo EXE/APK/IPA, không cam kết phân phối qua App Store/Google Play.

Nguồn hướng dẫn: [Google Chrome](https://support.google.com/chrome/answer/9658361), [Apple Safari](https://support.apple.com/guide/iphone/open-as-web-app-iphea86e5236/27/ios/27), [Web app manifest](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Manifest).
