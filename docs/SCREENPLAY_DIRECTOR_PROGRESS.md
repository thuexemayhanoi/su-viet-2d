# Checkpoint phụ • chỉ đạo phim, 20/12/2026
Gốc cố định: screenplay-production @ f98ae799c4512a3fa7c87834afa09efc3bf57709 (P01–P15).
Tổng Thống yêu cầu hoàn thiện đồng thời kịch bản, đạo diễn, phân cảnh, camera, ánh sáng, diễn xuất/chuyển động, lời thoại và MC Ngọc Linh, nhạc và SFX. Chủ dự án duyệt merge main **chỉ sau khi đủ 50 phim và QA đạt**; chưa render hàng loạt. Nhánh này bổ sung kế hoạch đạo diễn và cổng QA, không thay nội dung văn học đang được phiên khác viết.

## Đã triển khai
- 81/81 bản kế hoạch trận, 881 phút; 559 cảnh; 2.036 nhịp, 5.242 đề xuất cú máy và 1.383 cue lời.
- 15/50 bản kế hoạch phim, 700/2.500 phút; 182 mục cảnh (158 cảnh riêng + 24 battle_ref), 794 nhịp, 2.353 đề xuất cú máy, 809 cue lời riêng. Các trận tham chiếu không sao lại lời/camera hoặc cộng thêm thời lượng.
- Mỗi cảnh giữ bối cảnh, nhãn sử liệu, ánh sáng và âm thanh gốc. Nhịp gốc có hướng camera, thời điểm cắt, đề xuất khung hình, hành động và ứng viên nhân vật nói; giữ nguyên nội dung, diễn xuất và động tác có điều kiện theo cue. Hồ sơ dùng lại 4 bộ profile để tránh lặp. Cue thoại có mã vid nhất quán, nguồn Ngọc Linh cần xác minh, khoảng không thoại được tính theo timeline.
- Mỗi tài liệu có SHA-256 của JSON nguồn (canonical), khóa QA và bảng kế hoạch riêng. Không sửa data, Bible, engine, master_matrix.csv hay các bản kịch bản của phiên viết.
- MASTER_DIRECTOR_MATRIX gồm 131 hàng; kế hoạch cho 96 ID đã có văn bản, 35 phim chưa viết ở mốc này. 67 trận + 4 phim DIRECTION_DRAFT, 14 trận + 11 phim BLOCKED_SOURCE_REVIEW. 0 hồ sơ có nghiệm thu độc lập hoặc sẵn sàng sản xuất.

## Kết quả kiểm thử thật
Trên snapshot JSON tải từ GitHub (không dựng video):
```
python tools/screenplay_director.py
python tools/screenplay_director.py --check
python -m unittest discover -s tests -p test_screenplay_director.py -v
python tools/screenplay_director.py --merge-gate
```
Chạy cả 96 kế hoạch, xác minh phạm vi/không lặp trận, bảo toàn cue, mốc và ID; 9/9 unit test PASS.
Merge gate trả exit 2 theo thiết kế do thiếu 35 kịch bản và 131 bài review độc lập. Không chạy full engine unittest/adapter, không TTS, không nghe giọng, không dựng khung hay phim, không đo âm thanh file cuối. Không đưa các điểm QA sơ bộ thành điểm nghiệm thu.
 
## Bàn giao
1. Phiên viết tiếp P16–P50 theo Bible, mỗi 5 phim cập nhật master_matrix.csv, docs/SCREENPLAY_PROGRESS.md và push.
2. Khi hợp nhất phụ trợ vào nhánh screenplay-production (khuyến nghị chờ phiên đang viết bàn giao), chạy lại validator và công cụ đạo diễn ở mỗi lô để cập nhật MASTER_DIRECTOR_MATRIX, SUMMARY và SHA. Bổ sung báo cáo số lượng theo lô. JSON kế hoạch được tạo tất định theo bản văn học, không phải bản dựng đạo diễn đã duyệt.
3. Sửa toàn bộ sai lệch nguồn/kit/timeline và các đoạn thiếu diễn xuất; duyệt riêng từng cảnh, góc máy, ánh sáng, hành động, nhạc/SFX. Các đề xuất shot là nhịp biên tập, chưa có tọa độ máy/rig; không xem hướng cắt tự động là chất lượng đã đạt. Không thêm lời/lịch sử giả chỉ để lấp phút.
4. Đọc screenplay/director/README.md; lưu chứng cứ đánh giá độc lập trong REVIEW_LEDGER. Đánh giá kèm hash phiên bản nguồn/kế hoạch. Chỉ merge main khi validator và merge gate đều PASS, đủ 131 ID (81 trận, 50 phim), không còn blocker. Merge cho phép tích hợp văn bản/kế hoạch; chưa cho phép sản xuất hàng loạt.
5. Sau duyệt văn bản mới triển khai adapter/rig và preview có kiểm soát khi được phép; tuân thủ MC_VOICE_GUIDE, giữ Ngọc Linh; chưa sinh giọng và chưa render trong chặng này.
