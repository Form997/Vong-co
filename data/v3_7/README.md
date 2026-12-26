# V3.7 · Tra cứu theo vị trí sổ nguồn

Bắt đầu ngày 26/12/2026. Chỉ mục gồm 1.005 vị trí trong 21 hệ thuộc 19 bài. Giữ 300 vị trí V3.5 đã qua bộ kiểm lịch sử và thêm 705 hàng từ 14 sổ V2. Không suy ra câu từ tổng số. Chưa nghiệm thu diễn xướng và chưa xác minh quyền tái bản.

| Bài | Hệ được bổ sung | Cách đọc |
|---|---|---|
| 06 | Tây Thi Vắn 26, Trường 52 | Hai hệ có liên kết riêng |
| 07 | Xàng Xê 64 | Nguồn trực tuyến, không gán trang in |
| 08–13 | Ngũ Đối Thượng 61, Ngũ Đối Hạ 38, Long Đăng 40, Long Ngâm 33, Vạn Giá 47, Tiểu Khúc 29 | Giữ ranh giới bài trên các trang chung, loại ánh xạ 60 câu chưa kiểm |
| 14 | Nam Xuân 68 | Giữ bốn câu cuối ở lớp IX |
| 15 | Nam Ai 84 | 4 vị trí chuyển rồi 80 vị trí lòng bản |
| 16 | Đảo Ngũ Cung 67 | Đánh số lại ở vị trí 5 và 53, không thêm câu thứ 68 |
| 17 | Tứ Đại Oán 38 | Bảy lớp theo tập IV |
| 19 | Giang Nam 58 | Lớp theo S1, ghi riêng khác biệt S2 tại vị trí 47. Trang 328 mới kiểm văn bản trích xuất |

## Phụng Hoàng

[Giáo trình trên trang Viện Âm nhạc, PDF 10](https://vienamnhac.vn/Media/Default/Default/Tai%20lieu/doc%20tau%20ghi%20ta%20phim%20lom.pdf#page=10) mô tả 48 câu nhịp tám và bốn lớp dưới tên Phụng Hoàng Lai Nghi. [Nhị Tấn IV, PDF 16](https://www.namkyluctinh.org/eBooks/AmNhac/Nhac%20Tai%20Tu%20Nam%20Bo%204%20-%20Nhi%20Tan.pdf#page=16) có tiêu đề Phụng Hoàng Cầu và số đếm 48 câu nhịp tám. Ngày 26/12/2026 mới đối chiếu mô tả qua chỉ mục tìm kiếm. Cần kiểm trực tiếp tên, lớp và vị trí từng nhãn trước khi liên hệ hai nguồn. [48 ô dự kiến](../../ban-to/18-phung-hoang/v2-ra-soat-48-cau.md) không được xuất thành câu đã định vị.

## Dựng và kiểm tra

Chạy từ thư mục gốc với Python 3.11 trở lên, chọn đích mới hoặc rỗng.

```sh
python -m unittest discover -s tests
node --test tests/auto_update.test.cjs
python scripts/v3_build_site.py --out _site
python -m http.server 8765 --bind 127.0.0.1 --directory _site
```

Mở [trang tra cứu](http://127.0.0.1:8765/web/v3/) hoặc [vị trí 52 Tây Thi Trường](http://127.0.0.1:8765/bai/06-tay-thi-van/#he-tst-52-4-cau-52). Ô mở nhanh dùng số thứ tự sổ. Với Nam Ai, vị trí 05 mang nhãn gốc 01. Tắt JavaScript vẫn đọc được các thẻ câu trên trang bài.

[Danh sách gọn](summary.json) phục vụ bộ lọc. Bản dựng tạo `_site/data/v3_7/phrase_index.json` đầy đủ. Các hàng mới có `source_line` (dòng Markdown, bắt đầu từ 1), `number` (vị trí sổ) và `source_number` (nhãn tại nguồn). Trang in không tự quy đổi thành trang PDF. Các trường không trích xuất để null.

[Bộ tạo chỉ mục](../../scripts/v3_7_index.py) kiểm SHA-256 sau khi chuẩn hóa CRLF thành LF theo [danh sách sổ](registers.json). Khi sửa sổ, rà lại cấu trúc cột, ranh giới lớp, cách đánh số và trang in trước khi cập nhật mã băm. Dựng bị chặn nếu sổ khác phiên bản đã rà hoặc danh sách gọn lệch chỉ mục.

[Xem hướng dẫn MCP](../../integrations/vong-co-mcp/README.md) để tra vị trí và hồ sơ lý tại máy.
