# HAI ĐẤT · VỌNG CỔ

**Thư viện số nghiên cứu đờn ca tài tử Nam Bộ và bài lý, có nguồn kiểm chứng.**

[🌐 WEBSITE CHÍNH THỨC](https://form997.github.io/Vong-co/) · [Phiên bản & cập nhật](https://form997.github.io/Vong-co/phien-ban/) · [Cài ứng dụng web (PWA)](https://form997.github.io/Vong-co/cai-dat/) · [📁 Mục lục theo chức năng](muc-luc/README.md) · [English](README.en.md) · [Báo lỗi](https://github.com/Form997/Vong-co/issues)

[![Kiểm thử](https://github.com/Form997/Vong-co/actions/workflows/kiem-thu-v3.yml/badge.svg?branch=main)](https://github.com/Form997/Vong-co/actions/workflows/kiem-thu-v3.yml)
[![GitHub Pages](https://github.com/Form997/Vong-co/actions/workflows/pages-v3.yml/badge.svg?branch=main)](https://github.com/Form997/Vong-co/actions/workflows/pages-v3.yml)
[![Kiểm thử trình duyệt](https://github.com/Form997/Vong-co/actions/workflows/kiem-thu-trinh-duyet-v3.yml/badge.svg?branch=main)](https://github.com/Form997/Vong-co/actions/workflows/kiem-thu-trinh-duyet-v3.yml)

**Bản chính thức: V3.6** · 20 bản Tổ, 30 hệ bản/dị bản · V3.7 đang chờ duyệt.

**20/20** hồ sơ V2 có biên bản kiểm nguồn; **0/20** nghiệm thu diễn xướng.

## 1. Chức năng chính

| Chức năng | Cách hoạt động |
|---|---|
| Tra cứu 20 bản Tổ | Tìm, lọc theo nhóm và mở hồ sơ có nguồn. [Video tham khảo](https://form997.github.io/Vong-co/dien-xuong/) (chưa nghiệm thu). |
| 72 bài bản tài tử | [Trang tra cứu](https://form997.github.io/Vong-co/bai-ban/) · [Danh mục đối chiếu nghiên cứu](docs/72-bai-ban.md): 72 vị trí, 8 nguồn đọc được, chưa nghiệm thu. |
| Tra cứu bài lý | [308 mục tra cứu](https://form997.github.io/Vong-co/ly/), 75 nguồn; hai hồ sơ chi tiết. |
| Giáo trình Vọng cổ | [6 quyển, 18 chương](docs/giao-trinh-vong-co/README.md); nền tảng, truyền thống, phương ngữ, giao lưu Đông–Tây và nghiên cứu. |
| Kiểm chứng tư liệu | Ghi nguồn, vị trí tham chiếu, mức xác minh và giới hạn. |
| Ứng dụng độc lập | [App Flutter/Dart](app/README.md) riêng, tra cứu offline, dấu trang trên máy; gói thử theo từng hệ điều hành. App web PWA là kênh riêng. |
| Phiên bản website | Kiểm tra bản mới, ghi chú tính năng, mở bản lưu trữ chỉ đọc. |
| Tùy chọn đọc | Cỡ chữ, đọc gọn; nghe mô tả bằng giọng cục bộ của thiết bị (nếu có), chỉnh tốc độ; VI/EN cho menu và điều khiển. |
| MCP cho AI | Tích hợp thử nghiệm chỉ đọc, truy vấn dữ liệu có nguồn. |

[Danh mục 20 bản Tổ](docs/20-ban-to.md) · [Hồ sơ bài lý](ly/README.md) · [Sổ nguồn](docs/nguon-tham-khao.md)

## 2. Cấu trúc và công nghệ

```text
Vong-co/
├── ban-to/          Hồ sơ 20 bản Tổ
├── ly/              Hồ sơ bài lý
├── data/            Danh mục và chỉ mục JSON
├── app/             App Flutter độc lập
├── web/v3/          Giao diện HTML, CSS, JavaScript
├── scripts/         Python: kiểm định, dựng website
├── tests/           Kiểm thử Python và JavaScript
├── integrations/    MCP Python chỉ đọc
├── docs/            Quy trình, nguồn, tài liệu kỹ thuật
└── .github/         Quy trình kiểm thử và phát hành
```

| Công nghệ | Vai trò |
|---|---|
| Python 3.11 | Xử lý, kiểm định dữ liệu, sinh trang tĩnh, MCP. |
| HTML · CSS · JavaScript | Giao diện và tra cứu trực tiếp trong trình duyệt. |
| JSON + JSON Schema | Dữ liệu có cấu trúc, không cần máy chủ database. |
| Node.js 22 + Playwright | Kiểm thử giao diện Chromium. |
| GitHub Actions + Pages | Kiểm thử, đóng gói, xuất bản; Netlify dùng cho preview. |

`Tư liệu → Hồ sơ → JSON đã kiểm định → Python dựng website → Kiểm thử → Xuất bản`

## 3. Bắt đầu tại đây

Mở [website chính thức](https://form997.github.io/Vong-co/) hoặc chạy tại máy (cần Git và Python 3.11):

```bash
git clone https://github.com/Form997/Vong-co.git
cd Vong-co
python -m unittest discover -s tests -v
python scripts/v3_build_site.py --out _site
python -m http.server 8765 --directory _site --bind 127.0.0.1
```

Mở `http://127.0.0.1:8765/`. Xem [hướng dẫn kỹ thuật](docs/hop-nhat-2026-11-03.md) và [cài đặt MCP](integrations/vong-co-mcp/README.md).

## 4. Lộ trình

- [x] Website tra cứu, hồ sơ 20 bản Tổ, kiểm thử và xuất bản tự động.
- [x] Chỉ mục nguồn, hồ sơ bài lý đầu tiên và MCP thử nghiệm.
- [ ] V3.7: hoàn thiện kiểm toán chỉ mục nguồn, dữ liệu bài lý và MCP ([PR #37](https://github.com/Form997/Vong-co/pull/37)).
- [ ] Mở rộng danh mục bài lý, chuẩn hóa dị bản và chứng cứ.
- [ ] Thẩm định chuyên môn cho [giáo trình Vọng cổ 0.1](docs/giao-trinh-vong-co/README.md), mở rộng nguồn quốc tế và xác minh quyền sử dụng.

## 5. Nguyên tắc và tài liệu

Hồ sơ V2: **20/20** có biên bản kiểm nguồn; diễn xướng **0/20** nghiệm thu. Chỉ mục nguồn không thay thế nghiệm thu âm nhạc. Chưa xác nhận quyền tái bản toàn bộ nhạc, lời, bản ghi hoặc tài liệu bên thứ ba; không tự suy diễn dữ liệu thiếu chứng cứ.

[Nhật ký phiên bản](docs/nhat-ky-phien-ban.md) · [README chi tiết trước đây](https://github.com/Form997/Vong-co/blob/1e9cc41c4daeb50872829ffb9024e40f747071cd/README.md) · [Đóng góp](CONTRIBUTING.md) · [Quyền riêng tư](PRIVACY.md)
