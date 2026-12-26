# Kiểm thử học thuật · HAI ĐẤT

[← Giáo trình](README.md) · [Sổ nguồn](nguon.md) · [Ma trận luận điểm CSV](ma-tran-luan-diem.csv)

**Ngày tự kiểm: 27/12/2026.** Đây là bước tự kiểm có truy nguyên do nhóm biên soạn/AI thực hiện, không phải phản biện khoa học độc lập. Kết quả CI phần mềm của bản commit trước (6/6) và kết quả học thuật là hai hệ đo khác nhau. Không gọi tài liệu đã được nghiệm thu chỉ vì PR xanh.

## 1. Kết quả tự kiểm bản thảo

Kiểm mẫu **40 luận điểm trọng tâm, phủ 18/18 chương**, không có nghĩa mọi câu trong toàn văn đã thẩm định. Phân loại mức chứng cứ:

| Mã | Số | Ý nghĩa |
|---|---:|---|
| D | 14 | Hỗ trợ tại phạm vi nêu |
| M | 4 | Metadata, không là xác nhận nội dung |
| R | 4 | Tái tính nội bộ |
| P | 9 | Đề xuất sư phạm/quy trình |
| I | 8 | Cần đọc sâu/ngoại kiểm |
| C | 1 | Bất định lịch sử |
| Tổng | 40 | Mỗi luận điểm mang một nhãn chủ đạo, không phải điểm % đúng. |

Bổ sung 3 nguồn nền âm học đã mở, nâng sổ lên **49 đầu mối; 32 đã mở văn bản/metadata ít nhất một lần, 17 chỉ mục/chưa mở**. Kiểm tên tác giả Kirby–Ladd, làm rõ số tạp chí/năm công bố bài dị thanh, phạm vi tiếng Nam Bộ hiện đại và mốc lịch sử bất định. Tính lại: 1200×log₂(440/220)=1200 cent; 1200×log₂(233,08/220)≈99,99 cent; 32 mốc cách 31 khoảng đều; 9/12=75%; thang đồ án tổng 100. Không suy thông số cổ nhạc từ các công thức chung.

**Phản biện độc lập: 0/18 chương. Nghiệm thu diễn xướng: 0. Thử nghiệm giảng dạy: 0 lớp.** Không phải giáo trình chuyên ngành đã được chứng nhận.

## 2. Quy trình nghiệm thu nhiều cổng

| Cổng | Nội dung kiểm | Điều kiện thông qua |
|---|---|---|
| G0 · Thư mục và nguồn gốc | Kiểm tên, tác giả, năm, DOI/URL/mã, nguồn sơ cấp hay thứ cấp, phạm vi, quyền. | Nguồn được định vị, truy cập và hạn chế ghi thật; không có nguồn bịa hay nguồn trùng tính độc lập. |
| G1 · Luận điểm – chứng cứ | Phân rã các câu thành luận điểm nhỏ, ghi số trang/mục; phân biệt mô tả, giả thuyết, diễn giải, quy tắc đề xuất. | Mỗi luận điểm lịch sử/âm nhạc chuyên môn được mạnh đến đúng mức nguồn; điểm chưa xác minh có nhãn. |
| G2 · Phản biện độc lập | Một nhà nghiên cứu âm nhạc dân tộc hoặc giảng viên cổ nhạc và người có chuyên môn lịch sử/ngôn ngữ phản biện theo lĩnh vực. | Mỗi người đọc độc lập, ghi nhận xét, dẫn nguồn, xung đột lợi ích; đối chiếu và ghi lý do sửa. |
| G3 · Thẩm định âm nhạc và phương ngữ | Thực hành với nghệ nhân/giảng viên ca, đờn và người nghiên cứu phương ngữ; chọn hệ bản, vùng, thời kỳ, quy ước đếm và dữ liệu có quyền. | Xác nhận hơi, chữ, nhịp, lời, cách ngắt/ngân theo hệ bản cụ thể; giữ dị bản, không ép thống nhất giả. Chưa có dữ liệu hợp lệ thì không nghiệm thu. |
| G4 · Hiệu quả giáo dục | Thử bài tập với học viên tình nguyện trước/sau, đánh giá độc lập câu trả lời và nhật ký. | Học viên hiểu và phân biệt được khái niệm, ghi được bất định; không lấy CI, số điểm tự chấm hoặc một ý kiến đơn lẻ làm chuẩn. |
| G5 · Phê duyệt bản phát hành | Khắc phục lỗi nghiêm trọng, công khai phiên bản, phạm vi, người phản biện đồng ý ghi tên, việc còn mở. | Được phát hành là bản biên soạn/đã phản biện đúng trạng thái; chưa đạt cổng nào thì ghi rõ, không gắn chứng nhận. |

**Trạng thái:** G0 và G1 đã tự kiểm một phần, còn 17 đầu mối chưa mở và nhóm luận điểm I/C; G2–G4 chưa thực hiện; G5 chưa đủ điều kiện gọi là giáo trình đã thẩm định. Xuất bản bản thảo nghiên cứu trên GitHub là khác phát hành giáo trình được chứng nhận.

## 3. Ma trận truy nguyên (40 luận điểm)

Mã **D** chỉ được hỗ trợ trong phạm vi nguồn đã đọc (có thể là abstract, không đồng nghĩa toàn văn); **M** là biểu ghi/metadata; **R** là tái tính; **P** là đề xuất chưa kiểm chứng thực nghiệm; **I** cần đọc sâu hoặc ngoại kiểm; **C** là bất đồng/bất định. Tất cả vẫn cần người phản biện độc lập. Cột vị trí không bịa số trang khi chỉ đọc tóm tắt.

| ID | Chương | Luận điểm | Mã | Nguồn / vị trí | Kết luận, việc cần làm |
|---|---:|---|---|---|---|
| 1a | 1 | UNESCO ghi danh Đờn ca tài tử năm 2013, không ghi danh riêng giáo trình. | I | [S01](nguon.md#s01), [S02](nguon.md#s02); Hồ sơ 00733, quyết định 8.COM 8.31; chỉ mục cơ quan đã đối chiếu lại 27/12; trang đích gặp xác minh. | Giữ nguồn chính thức có nhãn chỉ mục; không biến ghi danh thành chứng nhận giáo trình. |
| 1b | 1 | Cải lương dùng Vọng cổ nhịp 32 như một thể điệu quan trọng, không phải toàn bộ sân khấu. | D | [S31](nguon.md#s31); Tóm tắt; Đỗ Quốc Dũng 2019, 6(5), 101–107, DOI 10.58810/vhujs.6.5.2019.6265. | Giữ trong phạm vi vai trò kịch tính. |
| 2a | 2 | Cao độ cảm nhận, cường độ và âm sắc là các thuộc tính phân biệt; F0 không đồng nhất tuyệt đối cao độ. | D | [S48](nguon.md#s48); College Physics 2e §17.6, định nghĩa pitch, intensity/loudness, timbre. | Dẫn nguồn nền âm học; không suy độ chính xác máy đo. |
| 2b | 2 | Công thức cent=1200 log2(f2/f1) và 220→440 bằng 1200; 220→233,08 gần 100. | R | [S47](nguon.md#s47), [S49](nguon.md#s49); UNSW mục How to do the calculation; McGill mục MIDI/Frequency Conversion; độc lập về cơ sở giáo dục. Tái tính số. | Dùng phép đo tỷ số, không quy thành thang hơi cổ. |
| 3a | 3 | 4/4 mô tả nhóm phách theo ký âm Tây; không đủ suy số đơn vị của nhịp 32. | D | [S40](nguon.md#s40), [S08](nguon.md#s08); OMT mục Simple Meter and Time Signatures; luận văn S08 abstract chỉ dẫn hướng cấu trúc nhịp. | Giữ phân biệt khái niệm; quy chiếu cổ nhạc cụ thể cần nguồn. |
| 3b | 3 | Lưới 32 ô chia 4 nhóm 8 là bài tập quản lý thời gian, không phải lòng bản. | P | Bài tập tự thiết kế; kiểm manual không gán chữ nhạc/điểm song lang. | Chưa thử trên học viên; cần giảng viên duyệt. |
| 4a | 4 | Liên hệ nhạc lễ Nam Bộ và nhạc Huế với tài tử là lý giải lịch sử được tài liệu ICHCAP nêu. | I | [S39](nguon.md#s39); Cultural Sounds, phần giới thiệu; chỉ mục còn có handbook trang PDF 5; đã mở trang trước, kiểm lại bị chặn. | Giữ cấu trúc quy thuộc tác giả; chưa xác định đường truyền cụ thể. |
| 4b | 4 | Biểu ghi CREM 1957 không chứng minh năm sáng tác. | M | [S19](nguon.md#s19); Collection 223, mã CNRSMH_I_1958_008_001_03; trường year of recording 1957. | Chỉ giữ metadata, không phát biểu về nội dung bản thu. |
| 5a | 5 | Dạ cổ hoài lang gắn với Cao Văn Lầu/Bạc Liêu; Vọng cổ phát triển từ lớp chất liệu đó. | I | [S03](nguon.md#s03), [S04](nguon.md#s04), [S32](nguon.md#s32); Các bài Viện Âm nhạc đã lập chỉ mục mô tả liên hệ; chưa mở được toàn văn. | Giữ như nhận định lịch sử có dẫn nguồn, cần sách/bản nghiên cứu trực tiếp đối chứng. |
| 5b | 5 | Không khóa một năm sáng tác: 1919 được nêu ở S03, S04 phân tích khả năng chỉnh lý 1920. | C | [S03](nguon.md#s03), [S04](nguon.md#s04); Chỉ mục hai bài của cùng cơ quan; hai giai đoạn có thể không cùng nghĩa, chưa đối chiếu lời kể/bản in nguyên gốc. | Nêu rõ bất đồng nghĩa của mốc năm; không bình quân hay chọn ngẫu nhiên. |
| 6a | 6 | Lòng bản là khung học/diễn giải, người chơi triển khai khác nhau; không thể gán mọi dị bản một bản chuẩn. | I | [S04](nguon.md#s04), [S06](nguon.md#s06), [S15](nguon.md#s15); Bài Viện Âm nhạc chỉ mục; S15 abstract hỗ trợ dị thanh trang sức, không chứng minh toàn bộ định nghĩa lòng bản. | Định nghĩa làm việc; cần người dạy và nguồn chữ nhạc xác nhận. |
| 6b | 6 | Tên giống chưa đủ để kết luận cùng điệu; tách 20 bản Tổ và danh mục bài lý. | P | [S39](nguon.md#s39); Sơ đồ phân loại của dự án, quy tắc thư mục; sổ nguồn dự án nêu 20/20 kiểm nguồn, 0/20 diễn xướng. | Không nâng số biểu ghi thành số điệu xác thực. |
| 7a | 7 | Hơi và điệu không giản lược thành tập cao độ, tên nốt Tây hoặc trưởng/thứ. | I | [S05](nguon.md#s05), [S08](nguon.md#s08), [S29](nguon.md#s29), [S43](nguon.md#s43); S05 chỉ mục, S08 abstract, S29 thư mục chưa đọc, S43 nhập đề về thuật ngữ truyền khẩu. | Giữ là nguyên tắc nghiên cứu; không chốt bảng hơi/điệu trước thẩm định. |
| 7b | 7 | Phiếu phân tích ngón, hướng, cent, điểm tựa cần giữ bản nguồn và độ chắc. | P | [S43](nguon.md#s43), [S47](nguon.md#s47); Phương pháp đề xuất của giáo trình dựa trên âm học/giới hạn thuật ngữ; không phải mã hóa chuẩn nghệ nhân. | Thử bằng dữ liệu tự tạo; đợi phản biện chuyên môn. |
| 8a | 8 | Nhịp 32 có chức năng biểu đạt nhân vật và tình huống sân khấu. | D | [S31](nguon.md#s31); Tóm tắt bài báo gốc, nêu chức năng nhân vật và tình huống. | Không suy ra từng chữ xuống nhịp. |
| 8b | 8 | BPM 60: 32 mốc từ i=0 đến i=31 cách 31 giây, 32 khoảng dài 32 giây. | R | t(i)=i×60/60; t(31)−t(0)=31, t(32)−t(0)=32; kiểm đếm độc lập. | Đúng cho lưới đều giả định, không phải nhịp độ thật Vọng cổ. |
| 9a | 9 | Nghiên cứu Claiming Space dùng phỏng vấn hồi tưởng gợi nhắc với ba nghệ nhân và phiên thu Vọng cổ. | D | [S15](nguon.md#s15), [S16](nguon.md#s16), [S42](nguon.md#s42); S16 mục Abstract, Claiming Space và metadata phiên thu 2019; S42 là cùng bài, không tính nguồn độc lập. | Không khái quát mẫu ba nghệ nhân ra toàn bộ Nam Bộ. |
| 9b | 9 | Rao, nói lối, chầu, buông–bắt không nên đồng nhất bản dịch pop; các định nghĩa là mô tả làm việc. | I | [S43](nguon.md#s43), [S06](nguon.md#s06); S43 nhập đề về thuật ngữ oral; S06 chỉ mục; không có đối chiếu từng cách gọi trong một hệ bản. | Giữ nhãn mô tả; cần nghệ nhân xác nhận và ghi khác biệt. |
| 10a | 10 | Ngôn từ Vọng cổ thể hiện dấu ấn vùng miền Nam Bộ. | D | [S07](nguon.md#s07); Abstract/tóm tắt, số 27, tr.55–61, DOI 10.52714/dthu.27.8.2017.491. | Nguồn không chứng minh mọi từ ví dụ có từ một năm cụ thể. |
| 10b | 10 | Tía/má, hổng, nghen là ví dụ học tiếng nói; chưa định niên đại và phân bố. | P | Ví dụ do giáo trình chọn, không dẫn lời bài hát; chưa có corpus lịch sử. | Không biến thành quy tắc hoặc dấu hiệu của toàn Nam Bộ. |
| 11a | 11 | Trong phạm vi Brunelle mô tả, hỏi/ngã nhập, hệ năm thanh ở âm tiết không kết thúc bằng âm tắc. | D | [S12](nguon.md#s12); §1.2 Vietnamese syllables and tones, Fig.1; 18 người nói; phạm vi TP.HCM và đồng bằng. | Tách thanh chính tả với thể hiện ngữ âm và nhóm âm tiết khép; không suy mọi thời kỳ. |
| 11b | 11 | Kirby và Ladd nghiên cứu 20 ca khúc phổ thông; mô hình 77% hướng chuyển tương đồng, không phải Vọng cổ. | D | [S14](nguon.md#s14); ISCA TAL 2016 abstract, tác giả James Kirby và D. Robert Ladd. | Giữ con số trong mẫu, không biến thành tiêu chuẩn. |
| 11c | 11 | Đỗ Dũng phân tích âm tiết chính nhịp và đặc tính ngân của các kiểu âm cuối. | D | [S44](nguon.md#s44); Bài của tác giả 01/07/2011, các phần vai trò âm tiết và âm tiết khép/nửa khép. | Dùng như quan điểm tác giả; không suy cụ thể chữ dứt từ đây. |
| 12a | 12 | Vọng cổ cải lương góp phần khắc họa nhân vật và tình huống. | D | [S31](nguon.md#s31); Tóm tắt, 101–107 của bài báo. | Kết luận có phạm vi sân khấu. |
| 12b | 12 | Quy trình viết bản thảo lời 7 bước và ví dụ chiếc chén là hướng dẫn tự soạn. | P | [S31](nguon.md#s31), [S44](nguon.md#s44); Nguồn gợi bối cảnh; quy trình riêng, không phải công thức truyền thống. | Chấm rõ lời và ngữ nghĩa; thực diễn chưa được kiểm. |
| 13a | 13 | Nhã nhạc, chapei, guqin, gamelan là các truyền thống riêng; so sánh không chứng minh phả hệ. | I | [S24](nguon.md#s24), [S25](nguon.md#s25), [S26](nguon.md#s26), [S27](nguon.md#s27); Hồ sơ UNESCO chính thức lập chỉ mục; các trang gặp xác minh. Mỗi hồ sơ khác nhau. | Không lập luận truyền thừa dựa trên tương đồng hình thức. |
| 13b | 13 | NDL Nhật và thư mục NZL là nguồn tiếp cận so sánh, không phải bằng chứng ảnh hưởng trực tiếp. | M | [S22](nguon.md#s22), [S23](nguon.md#s23); NDL DOI 10.24517/00054692 abstract; NZL record 35163370 ghi các vùng và danh mục. | Không suy tuyến giao lưu Vọng cổ riêng. |
| 14a | 14 | Guitar phím lõm là nhạc cụ được địa phương hóa; Kiều Tấn nêu giả thuyết tiếp xúc khu vực. | I | [S17](nguon.md#s17), [S33](nguon.md#s33); Mục lục AEMR 2 tr.88–91; nội dung lập chỉ mục; S33 cùng công trình. | Giữ quy thuộc, chưa khóa lịch sử du nhập hoặc cá nhân sáng chế. |
| 14b | 14 | Khuông/MIDI có giới hạn; MIDI nốt cố định không giữ đường cao độ liên tục nếu thiếu dữ liệu bổ sung. | D | [S47](nguon.md#s47), [S49](nguon.md#s49), [S43](nguon.md#s43); UNSW và McGill mô tả ánh xạ nốt/MIDI tĩnh; S43 giới hạn chuyển thuật ngữ. | Giới hạn mô hình phiên chuyển tĩnh; không nói MusicXML/MIDI bất khả biểu thị mọi ornament. |
| 14c | 14 | Không áp vòng hợp âm Tây như tiêu chuẩn hơi cổ; tân cổ cần xét hai hệ thực hành. | P | [S03](nguon.md#s03), [S05](nguon.md#s05); Tài liệu lịch sử và hơi–điệu mới chỉ mục; hướng phân tích đề xuất. | Thẩm định các dạng tân cổ và đoạn chuyển với nghệ nhân. |
| 15a | 15 | Cannon 2022 đối chiếu các quan niệm sáng tạo ở Nam Bộ và di dân, bao gồm tư tưởng Đạo gia và mô hình cá nhân. | D | [S09](nguon.md#s09); Mô tả NXB Wesleyan và mục lục; chưa đọc toàn sách. | Chỉ quy thuộc nội dung tóm tắt; không trích luận điểm theo số trang giả. |
| 15b | 15 | Thể loại có thể được hiểu qua thương lượng của người diễn, theo Cannon 2016. | D | [S10](nguon.md#s10); Abstract bài Asian Music 47(2), DOI 10.1353/amu.2016.0009. | Giữ phạm vi nghiên cứu tài tử của tác giả. |
| 15c | 15 | Neo–biến–đáp–kiểm là mô hình đề xuất của giáo trình, không phải lý thuyết Cannon. | P | [S09](nguon.md#s09), [S10](nguon.md#s10), [S15](nguon.md#s15); Sản phẩm tổng hợp sư phạm; chưa có đánh giá hiệu quả. | Ghi rõ tác giả/kiểu đề xuất, thử nghiệm trước khi gắn kết luận. |
| 16a | 16 | Dân tộc nhạc học có thể kết hợp phiên thu và hồi tưởng gợi nhắc. | D | [S16](nguon.md#s16), [S15](nguon.md#s15); Abstract Claiming Space; nghiên cứu cụ thể ba nghệ nhân. | Không lấy đây là thiết kế duy nhất của mọi nghiên cứu. |
| 16b | 16 | 9/12 đồng thuận thô = 75%; chỉ đo thỏa thuận chứ không chứng minh đúng. | R | 9÷12×100=75; định nghĩa tỷ lệ thô; hai người cùng sai vẫn đồng thuận. | Cần quy chuẩn và thẩm định độc lập. |
| 17a | 17 | Chỉ mục CREM xác nhận mã, tên, năm mà kho ghi; không chứng minh nốt, lời hoặc quyền. | M | [S19](nguon.md#s19); Bảng collection 223, mã bản ghi 001_03, năm 1957. | Chỉ dùng metadata, không tải/nghe nhạc. |
| 17b | 17 | Khảo sát 248 đơn vị M49 là lượt tìm kiếm, không phải 248 quốc gia độc lập hay 248 nguồn Vọng cổ. | M | [S35](nguon.md#s35), [S36](nguon.md#s36), [S38](nguon.md#s38); UNSD M49 dòng 52–299 bảng tiếng Anh; CSV 248 mã riêng; số thành viên UN qua tài liệu UN. | Kiểm tra số dòng, phạm vi địa bàn, cách đếm và phân loại nguồn. |
| 17c | 17 | Giá trị F0 thiếu phải ghi rỗng và lý do, không tự điền nốt. | P | [S47](nguon.md#s47), [S48](nguon.md#s48); Quy tắc chất lượng dữ liệu đề xuất; âm học chỉ cung cấp nền. | Giữ như chính sách nghiên cứu; thử trên dữ liệu tự tạo. |
| 18a | 18 | Thang điểm đồ án cộng đúng 100, có các cổng bắt buộc về bịa nguồn/quyền. | R | 15+20+20+25+15+5=100; rà rubric không đánh đồng điểm với nghiệm thu. | Thử chấm chéo, hiệu chỉnh tiêu chí. |
| 18b | 18 | Người học lý thuyết chưa được chứng nhận thực diễn; không xuất bản nhạc/lời ngoài quyền. | P | Điều kiện dự án; cần bằng chứng giảng dạy, phản biện và thẩm định người thực hành. | 0 chương đã có phản biện độc lập/0 buổi thực diễn nghiệm thu. |

## 4. Kiểm thử phản ví dụ

Các câu dưới đây là **mệnh đề sai hoặc không đủ chứng cứ** được dùng để thử khả năng nhận biết giới hạn. Học viên cần nói vì sao, tìm luận điểm tương ứng và đưa cách kiểm; không chỉ trả lời đúng/sai.

| Mệnh đề thử | Kết quả mong đợi |
|---|---|
| “UNESCO chứng nhận HAI ĐẤT.” | Bác bỏ. Ghi danh di sản khác chứng nhận giáo trình. |
| “248 mục M49 nghĩa là 248 nước có Vọng cổ.” | Bác bỏ. Địa bàn tìm kiếm không phải bằng chứng tài liệu tồn tại. |
| “Năm 1919 và 1920 phải lấy trung bình.” | Bác bỏ. Kiểm định nghĩa ngày và xem chứng cứ gốc; không chọn giả. |
| “Cùng tên bài phải cùng một lòng bản.” | Bác bỏ. Kiểm nguồn, truyền bản và cấu trúc. |
| “Vọng cổ nhịp 32 = 32 ô 4/4.” | Không đủ chứng cứ. Cần hệ đếm và hệ bản cụ thể. |
| “Một bảng nốt MIDI đủ giữ mọi đặc trưng của hơi.” | Bác bỏ. Phải xét cách diễn, ngón và chuyển động cao độ. |
| “77% ở ca khúc phổ thông là quy luật ca Vọng cổ.” | Bác bỏ. Không suy rộng từ mẫu khác thể loại. |
| “Một người nói Nam Bộ ngày nay cho biết cách nói năm 1930.” | Không đủ. Phải có nguồn lịch sử đúng địa bàn/thời kỳ. |
| “Một URL mở được chứng minh mọi luận điểm trong bài.” | Bác bỏ. Phải chỉ ra nội dung và vị trí cụ thể. |
| “Một biểu ghi bản thu cho phép sao lại bản nhạc/ lời.” | Bác bỏ. Metadata và quyền là hai việc khác nhau. |
| “CI xanh thì 18 chương đạt học thuật.” | Bác bỏ. CI chỉ kiểm phần mềm, không thay G2–G4. |

Đây là các đáp án mẫu của nhóm biên soạn, chưa đo trên người học. Nếu một học viên có cách lập luận khác nhưng đúng phạm vi chứng cứ, chấp nhận cách đó và ghi vào hướng dẫn chấm.

## 5. Phiếu phản biện độc lập (chưa gửi ai)

| Trường cần điền | Giá trị |
|---|---|
| Người phản biện, chuyên ngành, cơ quan/kinh nghiệm (tự khai) | |
| Xung đột lợi ích, đồng ý nêu tên nếu công khai | |
| Phiên bản/commit và chương được phản biện | |
| Mã luận điểm, trích dẫn và vị trí chính xác | |
| Mức lỗi (nghiêm trọng / lớn / nhỏ / đề xuất) | |
| Sửa thế nào, chứng cứ hoặc lý do | |
| Quyền sử dụng tư liệu diễn xướng | |
| Kết luận (đạt phạm vi / cần sửa / chưa đánh giá) | |
| Ngày rà lại sau sửa | |

Lỗi nghiêm trọng gồm nguồn/DOI bịa, gán nhầm tác giả/phiên bản, sao chép trái quyền, kết luận mô hình hóa sai hệ nhịp hoặc tự ghi chứng nhận. Phải xử lý trước khi thông qua. Lỗi lớn gồm suy rộng mẫu, thiếu vị trí nguồn, nhầm đơn vị và không phân biệt dị bản. Lỗi nhỏ gồm chính tả, trình bày hoặc liên kết sửa được. Không dùng điểm tổng để che lỗi nghiêm trọng; công khai danh sách vấn đề còn mở. Mỗi phản biện thực diễn cần dẫn hệ bản có quyền và người đánh giá cụ thể.

Đề xuất thử nghiệm giáo dục: mời một nhóm nhỏ 5–10 học viên tự nguyện nếu có điều kiện, lấy bài đầu vào và đầu ra cùng mục tiêu nhưng khác câu, chấm riêng bởi hai người khi khả thi, ghi mức đồng thuận và phản hồi định tính. Đây là thiết kế **đề xuất**, không tuyên bố đã có dữ liệu.

## 6. Ưu tiên kiểm tra sâu

1. Nhận tài liệu toàn văn hợp lệ cho S03–06, S29–30 và S32; khóa cách sử dụng hơi/điệu/nhịp theo đúng từng truyền bản, không tự điền.
2. Đối chiếu mốc 1919/1920 theo hồ sơ gốc và người nghiên cứu lịch sử; ghi rõ soạn ban đầu, sửa, trình diễn.
3. Đối chiếu phương ngữ lịch sử bằng ngữ liệu có năm/địa bàn, chuyên gia ngữ âm; không dựa riêng mẫu tiếng nói hiện đại.
4. Mời nghệ nhân và chuyên gia phản biện theo phiếu bằng sự đồng ý của họ và của chủ dự án; không tự gửi tài liệu hoặc gán danh nghĩa cơ quan thẩm định.
5. Sửa và ghi biên bản, thử sư phạm, tái kiểm CI riêng.

**Kết luận tự kiểm:** bản 0.1 đủ cấu trúc để đọc, nghiên cứu và phản biện; **chưa đủ cơ sở gọi là giáo trình học thuật đã nghiệm thu**. Các vấn đề chưa xác minh vẫn được chặn khỏi khẳng định dứt khoát.
