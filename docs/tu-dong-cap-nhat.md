# Tự động cập nhật bản dựng website

**Bắt đầu:** 30/10/2026. Tính năng này tạo mã nhận diện cho mỗi bản dựng website dựa trên nội dung công khai đã qua kiểm tra. Mã thay đổi khi gói website thay đổi; dựng lại cùng nội dung giữ cùng mã. Mã bản dựng không tự thay số phiên bản học liệu hoặc biến dữ liệu chưa kiểm thành bản Tổ đã được nghiệm thu.

Khi có thay đổi hợp lệ đã được chủ kho duyệt và gộp vào `main`, GitHub Actions kiểm dữ liệu, quyền, Python và Chromium; sau khi đạt, Pages chỉ triển khai commit main mới nhất. Các PR không xuất bản production.

Trang đang mở kiểm tra mã mới khi hoạt động và theo chu kỳ. Nếu website có bản mới, trình duyệt tải lại trang, giữ đường dẫn và phần neo; lỗi mạng không ngăn đọc trang đang mở. Cơ chế tránh lặp khi mạng phân phối còn trả bản cũ. Dữ liệu so sánh được lấy từ chính website, không gửi dữ liệu cá nhân tới dịch vụ ngoài. Không dùng service worker để lưu bản nhạc hay âm thanh; tính năng lưu ngoại tuyến chỉ lưu tài liệu công khai khi được chọn.

Chức năng này tự tạo **mã bản dựng và triển khai**, không tự nghiên cứu bài tiếp theo, sao chép lời/ký âm, mở quyền thương mại hoặc tự xác nhận diễn xướng. Việc mở rộng học liệu vẫn cần nguồn, thẩm định và kiểm thử như trước. Ngày, kết quả kiểm thử và kích thước của bản phát hành tính năng này được bổ sung vào nhật ký sau khi xác nhận trên GitHub.

## Trung tâm phiên bản

Mục [Phiên bản](https://form997.github.io/Vong-co/phien-ban/) cho phép kiểm tra và áp dụng bản mới theo yêu cầu, xem ghi chú tính năng, và mở bản lưu trữ. Bản lưu trữ hiện được dựng lại từ commit quản lý phiên bản `8018b7c19602ab14aca2a7407b309da558865bd9` cùng bản video cũ `c34b6de082016320241d0d19dac6df738d4f4a9a`; đối chiếu danh sách 172 tệp và SHA-256 từng tệp. Giữ nguyên đường dẫn bản video cũ; không lồng bản lưu trữ trùng. Chỉ 169 tệp công khai (không sitemap, robots, .nojekyll ở gốc bản trước) được đặt trong đường dẫn lưu trữ. Các trang lưu trữ có nhãn và link trở lại bản mới. Không thay đổi nhánh main, không thu hồi bản phát hành của người khác.

Gói local thông thường không có bản lưu trữ. Để tái tạo gói đầy đủ, dựng bản cũ từ commit cố định ở checkout riêng, sau đó chạy `python scripts/v3_build_site.py --out _site --previous-site /duong-dan/ban-cu`. CI Pages tự dựng và kiểm tra gói này. Khi muốn thêm bản lưu trữ mới, chủ kho duyệt commit và manifest hash mới qua PR; không tự gắn một commit chưa kiểm thử làm bản chính thức.
