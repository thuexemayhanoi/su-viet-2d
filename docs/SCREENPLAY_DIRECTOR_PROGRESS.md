# Checkpoint phụ • chỉ đạo phim, 20/12/2026
Gốc cố định: screenplay-production @ f98ae799c4512a3fa7c87834afa09efc3bf57709 (P01–P15).
Tổng Thống yêu cầu hoàn thiện đồng thời kịch bản, đạo diễn, phân cảnh, camera, ánh sáng, diễn xuất/chuyển động, lời thoại và MC Ngọc Linh, nhạc và SFX. Chủ dự án duyệt merge main **chỉ sau khi đủ 50 phim và QA đạt**; chưa render hàng loạt. Nhánh này bổ sung kế hoạch đạo diễn và cổng QA. Lô 04–10 bổ sung P16–P50 chưa có trên nhánh gốc; không sửa bản văn học P01–P15 hoặc T01–T81 của phiên khác.

## Đã triển khai
- 81/81 bản kế hoạch trận, 881 phút; 559 cảnh; 2.036 nhịp, 5.242 đề xuất cú máy và 1.383 cue lời.
- 50/50 bản kế hoạch phim, 2.500/2.500 phút; 582 mục cảnh (501 cảnh riêng + 81 battle_ref), 2.847 nhịp, 8.932 đề xuất cú máy, 2.000 cue lời riêng. Các trận tham chiếu không sao lại lời/camera hoặc cộng thêm thời lượng.
- Mỗi cảnh giữ bối cảnh, nhãn sử liệu, ánh sáng và âm thanh gốc. Nhịp gốc có hướng camera, thời điểm cắt, đề xuất khung hình, hành động và ứng viên nhân vật nói; giữ nguyên nội dung, diễn xuất và động tác có điều kiện theo cue. Hồ sơ dùng lại 4 bộ profile để tránh lặp. Cue thoại có mã vid nhất quán, nguồn Ngọc Linh cần xác minh, khoảng không thoại được tính theo timeline.
- Mỗi tài liệu có SHA-256 của JSON nguồn (canonical), khóa QA và bảng kế hoạch riêng. Không sửa data, Bible, engine hay 96 bản kịch bản của phiên viết; lô 04–10 cập nhật 35 hàng master_matrix.csv; lô 08–10 thêm nguồn S94–S97 (không đổi các nguồn cũ).
- MASTER_DIRECTOR_MATRIX gồm 131 hàng; kế hoạch cho đủ 131 ID. 67 trận + 4 phim DIRECTION_DRAFT, 14 trận + 46 phim BLOCKED_SOURCE_REVIEW. 0 hồ sơ có nghiệm thu độc lập hoặc sẵn sàng sản xuất.

## Kết quả kiểm thử thật
Trên snapshot JSON tải từ GitHub (không dựng video):
```
python tools/screenplay_director.py
python tools/screenplay_director.py --check
python -m unittest discover -s tests -p test_screenplay_director.py -v
python tools/screenplay_director.py --merge-gate
```
Chạy cả 131 kế hoạch, xác minh phạm vi/không lặp trận, bảo toàn cue, mốc và ID; 11/11 unit test PASS (thêm kiểm tra vai hư cấu và inventory).
Merge gate trả exit 2 theo thiết kế do chưa có TEXT_QA_PASS và thiếu 131 bài review độc lập. Không chạy full engine unittest/adapter, không TTS, không nghe giọng, không dựng khung hay phim, không đo âm thanh file cuối. Không đưa các điểm QA sơ bộ thành điểm nghiệm thu.
 
## Bàn giao
1. Đã đủ 50 bản nháp văn học. Phiên tiếp đọc docs/SCREENPLAY_FINAL_QA.md và screenplay/QA_INVENTORY.csv, sửa các blocker theo lô, không tự đặt TEXT_QA_PASS.
2. Khi hợp nhất phụ trợ vào nhánh screenplay-production (khuyến nghị chờ phiên đang viết bàn giao), chạy lại validator và công cụ đạo diễn ở mỗi lô để cập nhật MASTER_DIRECTOR_MATRIX, SUMMARY và SHA. Bổ sung báo cáo số lượng theo lô. JSON kế hoạch được tạo tất định theo bản văn học, không phải bản dựng đạo diễn đã duyệt.
3. Sửa toàn bộ sai lệch nguồn/kit/timeline và các đoạn thiếu diễn xuất; duyệt riêng từng cảnh, góc máy, ánh sáng, hành động, nhạc/SFX. Các đề xuất shot là nhịp biên tập, chưa có tọa độ máy/rig; không xem hướng cắt tự động là chất lượng đã đạt. Không thêm lời/lịch sử giả chỉ để lấp phút.
4. Đọc screenplay/director/README.md; lưu chứng cứ đánh giá độc lập trong REVIEW_LEDGER. Đánh giá kèm hash phiên bản nguồn/kế hoạch. Chỉ merge main khi validator và merge gate đều PASS, đủ 131 ID (81 trận, 50 phim), không còn blocker. Merge cho phép tích hợp văn bản/kế hoạch; chưa cho phép sản xuất hàng loạt.
5. Sau duyệt văn bản mới triển khai adapter/rig và preview có kiểm soát khi được phép; tuân thủ MC_VOICE_GUIDE, giữ Ngọc Linh; chưa sinh giọng và chưa render trong chặng này.

## Checkpoint lô 04 • P16–P20
- Thêm 5 kịch bản/255 phút, 61 mục cảnh, 310 nhịp, 933 đề xuất cú máy và 203 cue lời mới. Giữ nguyên 81 kế hoạch trận. Tổng 8.528 đề xuất cú máy; 2.395 cue lời (trận + lời riêng phim).
- Hàm check() của validator gốc kiểm tra 101 JSON với sự hiện diện đường dẫn asset được đối chiếu cây GitHub; không chạy full validator main() vì đây là snapshot. Director --check và 9/9 test PASS, merge gate exit 2 đúng thiết kế. Tất cả 5 bản mới REVISION_REQUIRED; chưa có duyệt lịch sử/nghệ thuật độc lập, giọng thật và phim thực tế.
- Lời MC loại mã kỹ thuật; cần biên tập giảm lặp và tăng diễn xuất/nhịp hình, đặc biệt cảnh không thoại còn dài. Nhịp hình tự động chỉ là đề xuất. Tiếp P21–P25; kiểm tra head nhánh screenplay-production trước khi tích hợp. Không ghi đè nhánh đó.

## Checkpoint lô 05 • P21–P25 • 21/12/2026
- 5 bản nháp/250 phút; 54 mục cảnh, 282 nhịp, 1.022 đề xuất cú máy, 161 cue lời riêng mới. Tổng 9.550 đề xuất cú máy và 2.556 cue lời trận + phim. Các bản trận giữ nguyên.
- Check() validator kiểm 106 JSON, tài sản đối chiếu danh sách đường dẫn GitHub lô 04 (engine không thay đổi trên nhánh này); director --check, 9/9 unit test qua. Gate trả 2 theo thiết kế, chưa đạt nghiệm thu văn học/đạo diễn.
- Cần biên tập nhịp hình và thoại 24,8% trên cảnh riêng mới (chỉ số cue ước tính), voice/cast A/B, K15/K16 đúng 1258, niên biểu P23 và hồi cố P25. Kế hoạch chưa phải blocking/rig hay footage. Tiếp P26–P30, không render/TTS/merge main.

## Checkpoint lô 06 • P26–P30 • 21/12/2026
- 5 bản nháp/255 phút; 54 mục cảnh, 276 nhịp, 888 đề xuất cú máy và 161 cue lời riêng mới. Tổng 10.438 đề xuất cú máy, 2.717 cue lời trận + phim. Không sửa bản trận.
- Check() validator kiểm 111 JSON, đường dẫn tài sản đối chiếu GitHub lô 04; director --check và 9/9 unit test PASS. Gate exit 2 còn thiếu kịch bản và duyệt độc lập.
- Blocker: nhịp thoại mới 27,5% thời lượng cảnh riêng (ước lượng), cần cast A/B, K13 lưu vong, BC43 variant phi chiến đấu, thẻ nhìn trước P27 và hồi cố P29, nguồn T45/Chiêu Lăng. Đề xuất shot chưa phải camera/animation đã nghiệm thu. Tiếp P31–P35; chưa render/TTS/merge main.

## Checkpoint lô 07 • P31–P35 • 21/12/2026
- 5 bản nháp/265 phút; 52 mục cảnh, 264 nhịp cảnh riêng, 928 đề xuất cú máy và 151 cue lời riêng mới. Tổng 11.366 đề xuất cú máy và 2.868 cue lời trận + phim; không sửa bản trận.
- Validator gốc check() kiểm 116 JSON với đường dẫn asset đối chiếu cây GitHub lô 04; phát hiện P32 thiếu góc cận, sửa cảnh khảo cổ và kiểm lại PASS. Director --check và 9/9 test PASS; gate exit 2 còn thiếu 15 kịch bản và đánh giá độc lập.
- Blocker: cue lời riêng mới chỉ 25,2% timeline cảnh riêng (ước lượng); cần tăng chiều sâu diễn xuất, đo giọng, binder A/B và adapter, variant BC22/BC42/BC51/BC52, nguồn về Bạch Đằng, lịch âm Đa Bang/Bô Cô, tên bài thơ Cảm hoài và địa danh T55. Không coi đề xuất cú máy là cảnh đã quay. Tiếp P36–P40. Chưa render/TTS/merge main.

## Checkpoint lô 08 • P36–P40 • 21/12/2026
- 5 bản nháp/230 phút; 58 mục cảnh (50 cảnh riêng + 8 ref), 300 nhịp, 892 đề xuất cú máy và 178 cue lời riêng mới. Tổng 12.258 đề xuất cú máy và 3.046 cue lời trận + phim. Không sửa bản trận.
- Hàm check() của validator gốc kiểm 121 JSON với đường dẫn asset đối chiếu cây GitHub lô 04; director --check và 9/9 unit test PASS. Gate exit 2 còn thiếu 10 kịch bản và duyệt độc lập.
- Blocker: cue lời riêng mới 30,0% timeline cảnh riêng (ước lượng), cần biên tập diễn xuất, binder A/B, rig đạo cụ, variant dân sự BC53/54/55/51/58 và Tây Đô năm 1425, K21/K22, mốc Nguyễn Trãi, Lê Lai 1418/1427, địa danh Đa Căng/Trà Lân và dạng tên Lê/Lý/Lưu/Bùi. S94 ghi giả thuyết về Nguyễn Trãi, không xác quyết. Kế hoạch chưa render hoặc nghiệm thu thẩm mỹ; chưa TTS/merge main. Tiếp P41–P45.

## Checkpoint lô 09 • P41–P45 • 21/12/2026
- 5 bản nháp/275 phút; 63 mục (54 cảnh riêng + 9 ref), 321 nhịp, 926 đề xuất cú máy và 192 cue lời riêng mới. Tổng 13.184 đề xuất cú máy và 3.238 cue lời trận + phim. Không sửa bản trận.
- Check() validator gốc kiểm 126 JSON với danh sách đường dẫn asset GitHub lô 04; director --check và 9/9 unit test PASS. Gate exit 2 còn thiếu 5 phim và 131 review độc lập.
- Blocker: cue lời riêng mới chỉ 28,2% timeline cảnh riêng (ước lượng), cần biên tập thoại, diễn xuất/nhịp hình, cast A/B, rig, adapter và variant BC59–65. P43 phân biệt thành Xương Giang/T73, P44 T70 là đoạn bổ sung, nhánh Lê Hoa nhìn trước; P45 rewind mạch phía đông, giữ mốc Hội thề 1427 và Đại cáo 1428 (S95/S96). Chưa nghiệm thu lịch sử/nghệ thuật, chưa render/TTS/merge main. Tiếp P46–P50.


## Checkpoint lô 10 • P46–P50 • 21/12/2026
- 5 bản nháp/270 phút, 58 mục timeline (50 cảnh riêng + 8 ref), 300 nhịp, 990 đề xuất cú máy và 145 cue lời riêng mới. Tổng **14.174 đề xuất cú máy**, 4.883 nhịp, 3.383 cue lời trận + phim; chưa có tọa độ quay/animation thực. Đủ 50 kế hoạch phim/2.500 phút, 81 kế hoạch trận/881 phút đã nằm trong phim.
- Khắc phục nhập nhằng speaker fallback: P46–P50 có 6 ID vai hư cấu (ba cặp; cha/con dùng lại P48–P50), cast_role được bảo toàn từ văn bản đến voice cue và ứng viên xuất hiện trong shot. Chưa bind diễn viên hoặc preset giọng; các tài liệu cũ vẫn cần phân vai. 11/11 unit test PASS.
- Hàm check() validator gốc kiểm 131 JSON, đường dẫn NV/BC đối chiếu cây GitHub lô 04; director --check và inventory PASS. Merge gate exit 2: 0/131 được duyệt độc lập. Không thay đổi kết quả/điểm nguồn, không nghiệm thu hình/âm thanh. Tiếp giai đoạn sửa kịch bản/đạo diễn theo inventory, checkpoint mỗi lô; không render/TTS/merge main khi gate chưa đạt.
