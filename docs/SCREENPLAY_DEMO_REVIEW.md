# Rà soát 2 kịch bản engine hiện có • 20/12/2026

Đọc JSON gốc T21 và T79, đối chiếu Series Bible, lời dẫn/cue, metadata, mã nhân vật và nguồn S14–S15, S26–S28 trong screenplay/sources.json. Không render, không chạy TTS, không nghe thử âm thanh; đây là QA văn bản và dữ liệu, không phải đánh giá hình ảnh/âm thanh thành phẩm.

| Kiểm tra | T21 Bạch Đằng 938 | T79 Ngọc Hồi |
|---|---:|---:|
| Thời lượng Bible | 1320s | 1320s |
| Thời lượng JSON | 52s | 51s |
| Chênh lệch | 1268s | 1269s |
| Cue MC | 6 | 7 |
| Cue thoại/hô | 5 | 5 |
| Từ tách bằng khoảng trắng trong cue MC | 86 | 83 |
| Từ tách bằng khoảng trắng trong cue thoại | 17 | 12 |
| Cue MC > 3,25 đơn vị từ/giây | 5/6 | 5/7 |
| Mã nhóm | 10 | 13 |
| Bản đồ/caption | 1/1 | 1/1 |
| ID cue trùng trong từng kịch bản | 0 | 0 |
| Nhãn lời tái dựng | 0/5 | 0/5 |
| MC | Ngọc Linh | Ngọc Linh |

**T21:** S14 (Toàn thư, Nam Bắc phân tranh) và S15 (Bảo tàng LSQG) hỗ trợ sự kiện 938, bối cảnh quyền tự chủ và thắng lợi Ngô Quyền. Nguồn không đồng nhất chi tiết kết cục Hoằng Tháo; không chuyển các mô phỏng và số liệu minh họa thành dữ kiện xác định. Engine có NV054; NV056 có trong thư viện nhưng chưa thấy nhóm riêng unit=NV056 trong T21. Bản đồ là hình diễn giải, không phải bản đồ khảo cổ đã kiểm định. Kịch bản văn học cần 22 phút thực sự, mạch dẫn từ P12/T20 và không kể lặp hai trận.

**T79:** S26 và S27 xác nhận chiến thắng Ngọc Hồi–Đống Đa năm 1789; S28 là bài tổng hợp có nhắc Hứa Thế Hanh. Cần đối chiếu chính sử và tư liệu quân phục trước khi xác quyết mọi chi tiết. NV164 và NV180 đã gắn nhóm đúng; không mặc nhiên coi trang phục/đạo cụ minh họa là bằng chứng sử liệu. Cần phân biệt phần Ngọc Hồi với phần Đống Đa và giải phóng Thăng Long, đối chiếu timeline toàn P49 và P50.

## Điểm sơ bộ của 2 demo, so với yêu cầu kịch bản đầy đủ

| Tiêu chí | T21 | T79 | Căn cứ |
|---|---:|---:|---|
| Lịch sử | 7 | 7 | Kết quả đúng theo nguồn, chi tiết chưa dẫn nguồn, chưa tách giả định. |
| Câu chuyện | 5 | 5 | Chỉ khoảng 1 phút, chưa có đủ mở đầu và hệ quả. |
| Lời MC | 6 | 6 | Đúng MC, lời quá dồn; số cue thưa so với 22 phút. |
| Hội thoại | 4 | 4 | Chủ yếu câu hô, thiếu hội thoại phát triển nhân vật, chưa gắn nhãn hư cấu. |
| Phân cảnh điện ảnh (văn bản) | 7 | 7 | Có camera và các lớp cue; chưa có triển khai đủ 22 phút. |
| Nhất quán nhân vật | 6.5 | 7 | Có tên chính và kit, T21 thiếu nhóm NV056; cần kiểm khớp lịch sử. |
| Tích hợp engine (tĩnh) | 7.5 | 7.5 | JSON hiện hữu có groups/events/camera, ID cue không trùng; chưa kiểm chạy trong giai đoạn này. |
| Thời lượng | 2 | 2 | 52/1320 và 51/1320 giây; không thể xem như bản phim đầy đủ. |

Kết luận: cả hai là TECH_DEMO_REVIEWED, không đạt QA văn học; bảo toàn file engine gốc. Sau khi viết bản 22 phút, dùng source links, phân biệt lời MC và lời sáng tác, chỉnh tốc độ dự kiến và đánh giá lại. Không lấy điểm Cinematic V3 hoặc số điểm trên làm chứng nhận chất lượng phim.
