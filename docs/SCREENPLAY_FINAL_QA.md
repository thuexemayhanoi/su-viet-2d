# QA 131 bản nháp — checkpoint 21/12/2026

## Phạm vi và kết quả kỹ thuật

- 50 phim P01–P50 có văn bản và kế hoạch, 81 mục T01–T81 có văn bản và kế hoạch. 2.500 phút timeline (41 giờ 40 phút) gồm 1.619 phút cảnh riêng và 881 phút tham chiếu; xác nhận từng Txx xuất hiện đúng một lần, đúng phim, đúng thời lượng.
- 501 cảnh riêng phim + 559 cảnh trận = 1.060 cảnh khi mở rộng. 14.174 đề xuất cú máy, 3.383 cue lời dẫn/thoại, 115.108 đơn vị từ tách bằng khoảng trắng, 96 nguồn trong registry. Đây là số lượng tài liệu, không phải khung hình hoặc âm thanh đã dựng.
- Kiểm struct: gọi hàm check() của validator gốc cho cả 131 JSON, với kiểm đường dẫn NV/BC theo danh sách cây GitHub lô 04, không chạy engine; generator kiểm tài liệu và source hash; 11/11 test unit PASS. Inventory kiểm cả hai matrix, tổng thời lượng, words, ref, số cue; 0 cue vượt ngưỡng 3,25 đơn vị từ/giây theo thời lượng dự kiến. Không đo tốc độ TTS thực.
- P46–P50 đã gắn cast_role cho tất cả lời nhân vật hư cấu và bảo toàn trong plan; thử trường hợp vai không hợp lệ và thiếu vai đều bị từ chối. Engine chưa biết bind vai; không khẳng định cast hoặc diễn xuất đã xong.

## Không đạt cổng nghiệm thu

| Hạng mục | Kết quả |
|---|---:|
| TEXT_QA_PASS | 0/131 |
| DRAFT_REVIEW | 71 |
| REVISION_REQUIRED | 60 |
| Review độc lập có hash | 0/131 |
| Kế hoạch sẵn sàng sản xuất | 0/131 |
| Merge gate | BLOCKED, exit 2 |

Cổng yêu cầu đánh giá riêng lịch sử, mạch truyện, đạo diễn, camera, ánh sáng, diễn xuất/chuyển động, thoại/MC, âm thanh, timing, tích hợp. Không thay điểm bằng kết quả unit test. Không chạy render/TTS/mix thật. Chưa đủ điều kiện merge main theo chỉ thị.

## Thứ tự QA tiếp theo (không phải điểm tự chấm)

1. Khóa các sai lệch nguồn hoặc preset/kit: 14 mục T10, T14, T24, T29, T30, T34, T35, T45, T51, T59, T65, T70, T80, T81 đều REVISION_REQUIRED. Đọc issues cụ thể và tài liệu nguồn từng bản. Không tự động biến mục không giao chiến hoặc hậu quả thành cảnh chiến đấu. Xử lý Bible/asset/adapter có kiểm soát, giữ ID và ghi nguồn thay đổi.
2. Rà pacing 12 phim (tỷ lệ cue lời dưới 25% **cảnh riêng**, chỉ là tín hiệu yêu cầu biên tập, không phải chuẩn chấm điểm): P48 13,62%, P49 15,08%, P50 16,67%, P47 17,43%, P46 20,24%, P34 23,03%, P24 23,71%, P31 24,17%, P21 24,21%, P22 24,47%, P29 24,62%, P30 24,90%. Khoảng không lời dài nhất trong một cảnh là 160 giây ở P48. Các khoảng không lời vẫn có mô tả hình/nhạc/SFX dự kiến, nhưng phải duyệt liệu nội dung đủ giữ người xem; không thêm thoại vô ích để đạt tỷ lệ.
3. Rà các câu thoại hư cấu, tính liên tục vai và đạo cụ, đặc biệt P46–P50; chuẩn hóa cast_role cho các phim trước, bind đúng asset và tuổi/thời đại. Mỗi cảnh duyệt cụ thể vị trí diễn viên, hướng nhìn, vùng hoạt động, nhịp cắt, không dùng vòng lặp vô mục đích.
4. Duyệt nguồn và văn học từng ID, kiểm tra continuity cả bộ; lưu người duyệt, ngày, điểm từng tiêu chí, minh chứng và hai hash sau mỗi vòng. Sửa tài liệu sẽ làm review cũ hết hiệu lực; chạy lại validator, director, inventory; cập nhật matrix và checkpoint mỗi lô. Chỉ cho merge main khi toàn bộ qua gate.
5. Chưa bắt đầu kiểm thử engine/adapter hay sản xuất; TTS và preview chỉ khi được phép. Các tham số camera/ánh sáng/âm thanh hiện là định hướng, không phải setup engine đã chạy.

## Tái lập (không gọi API/renderer)

```sh
python tools/screenplay_director.py --check
python tools/screenplay_inventory.py --write screenplay/QA_INVENTORY.csv
python -m unittest discover -s tests -p test_screenplay_director.py -v
python tools/screenplay_director.py --merge-gate
```

QA_INVENTORY.csv liệt kê đủ 131 ID, hash, trạng thái, số cue, độ phủ lời, khoảng không lời dài nhất, số issue và cờ cần duyệt. Tỷ lệ cue toàn bộ phim 32,28% (48.425/150.000 giây), gồm 31,46% cảnh riêng và 33,80% phần trận; không phải tỷ lệ âm thanh thực tế. Không có review độc lập được tự tạo.
