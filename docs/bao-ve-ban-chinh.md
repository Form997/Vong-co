# Bảo vệ mã nguồn và bản chính HAI ĐẤT

**Mục tiêu:** chỉ chủ kho Form997 quyết định thay đổi website chính; người ngoài đọc, sao chép và đề xuất qua Pull Request. Bản sao không phải bản chính thức. Dự án công khai không thể ngăn người khác sửa bản sao bằng mã hóa hay làm rối JavaScript; trình duyệt phải nhận mã để hiển thị.

## Cài đặt chủ kho (chưa xác nhận đã bật)

API công khai ngày 28/12/2026 báo main chưa có quy tắc bảo vệ. CODEOWNERS chỉ định chủ kho, không tự cấp hoặc khóa quyền.

1. Vào [Settings → Collaborators](https://github.com/Form997/Vong-co/settings/access), kiểm tra người có quyền ghi, token và GitHub Apps; giữ quyền ghi chỉ cho chủ kho và tích hợp được chủ kho chủ động ủy quyền. Không thu hồi hàng loạt khi chưa kiểm tra hậu quả.
2. Vào [Settings → Rules → Rulesets](https://github.com/Form997/Vong-co/settings/rules), tạo branch ruleset **Active** cho `main`. Bật chặn xóa, chặn ghi đè lịch sử (force push). Dùng **Restrict updates** với ngoại lệ chỉ quản trị viên của kho cá nhân, chế độ **For pull requests only** nếu khả dụng. Không thêm vai trò Write hoặc ứng dụng khác vào ngoại lệ. Kết hợp quy tắc yêu cầu PR và các kiểm thử bắt buộc phù hợp. Không yêu cầu chủ kho tự duyệt PR của chính mình bằng review bắt buộc; điều GitHub không hỗ trợ.
3. Chủ kho xem CI và quyết định gộp. Nếu khóa khiến tích hợp AI không gộp được, AI chỉ chuẩn bị PR; chủ kho tự gộp. Không nới quyền chỉ để AI vượt kiểm thử.
4. Kiểm tra lại từ màn hình Rulesets và API công khai `/repos/Form997/Vong-co/rules/branches/main`. Không tuyên bố đã khóa nếu chưa thấy quy tắc có hiệu lực. Xem lại quyền môi trường `github-pages` và 2FA.

Tham khảo: [Quyền trong kho cá nhân](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/permission-levels-for-a-personal-account-repository), [Tạo ruleset](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository), [Các quy tắc](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets).

## Bản lưu trữ và thu hồi

Nút quay về bản trước trên website là **mở phiên bản chỉ đọc**, không có quyền GitHub. Thu hồi bản chính thực sự phải do chủ kho quyết định qua PR hoàn tác, CI và xuất bản; không đưa token vào giao diện web. Mã băm dùng đối chiếu nội dung, không thay thế chữ ký số hoặc quyền quản trị.
