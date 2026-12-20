# Cinematic V3 • Sổ tiến độ

## 01 • Đối chiếu V2, 20/12/2026

PR #15 vẫn là draft. Đã đọc ba tài liệu của commit 9e9e0d8 và kiểm tra cây Git không có AGENTS.md. Tạo hướng dẫn bàn giao trên nhánh riêng. Bảy test V2 đạt. Dữ liệu đối chiếu là examples/T21_cinematic20.json, 20 giây, seed 938, 1280×720, 24 fps.

- 2 s đến 6 s có quân mai phục trước mốc appear. Thân thuyền có bóng chữ nhật, dải đất xa trống, bụi cây lặp.
- 12,5 s có thuyền xuyên bờ, giáo chắn mạn và khói tròn. Tỷ lệ sprite nhảy theo nấc 6%. Cần bám chủ thể và cắt thân theo mặt nước.
- Không có giọng trong Git. Câu dẫn thứ hai của ví dụ thiếu vid. Dùng bản sao trong out/ cho kiểm thử âm thanh.
- Chặng tiếp theo là camera, ánh sáng, kiểm thử đa cảnh rồi đo MP4. Giữ khóa sản xuất.

## 02 • Quy định giọng MC, 20/12/2026

Chủ dự án yêu cầu cố định giọng nữ Ngọc Linh (VieNeu-TTS offline). Thêm docs/MC_VOICE_GUIDE.md và quy định bắt buộc trong AGENTS.md/CLAUDE.md: cấm fallback, kiểm nguồn WAV, QA nghe mẫu ≥ 8/10 và chặn xuất bản khi thiếu giọng. Đây là thay đổi tài liệu; chưa sinh hay xác minh giọng Ngọc Linh trong checkpoint này.

## 03 • Máy quay

Dùng --cinematic-v3 để chọn góc theo events. Dùng --cinematic-v3 examples/T21_v3.json cho nhịp cắt đã biên tập, khóa mục tiêu theo group và index. Đã tách khoảng chạy dolly khỏi tiêu cự, bám bằng lọc mũ, tắt rung, giữ chân trời và tôn trọng appear trong V3. T36 và T76 có đội quân rỗng nên máy tự động bỏ qua nhóm đó. Không đổi dữ liệu trận.

V2 đo riêng trên 9e9e0d8 mất 109,17 s cho 480 frame, CPU 142,80 s, RSS đỉnh lấy mẫu cả cây tiến trình 671,7 MiB. Dùng VieNeu v3 Turbo ONNX int8, Ngọc Linh, 48 kHz, hai câu 4,32 và 3,60 s. V2 sau mix đạt −14,03 LUFS, −4,29 dBTP. Chặng tới kiểm tra phối sáng, sprite, mặt nước, phụ đề.

## 04 • Hình, ánh sáng và âm thanh

Đã kiểm tra 7 mốc T21 ở 720p và 6 nền bổ sung. Lượt đầu lộ vệt ngang ở chân núi, nền đất thừa ở BC45, cắt mất thành ở BC01, lửa rời boong và hình chữ nhật dưới CV17. Đã sửa phối cảnh nền theo từng BC, dựng lại địa hình, cắt lớp nước vẽ sẵn khi dùng V3, ghép phản xạ gợn sóng, đặt lửa theo trục boong và chờ tên chạm đích. Phụ đề lớn có viền, tránh lẫn vào lau. Tất cả thay đổi hình ảnh được bật riêng. Không thay file asset.

17 test đạt, gồm khởi tạo 81 Director cũ, lập góc tự động cho 81 kịch bản, khung hình 6 BC, bóng viền alpha và thời điểm bén lửa. Chưa chạy phim sản xuất. Xem tools/v3_scenes.py để tái tạo 6 bài thử lấy từ T01/04/06/46/78/79. Đây là cảnh rút gọn thay quân số, lệnh và giờ trong ngày để kiểm tra hình.

Đã chạy engine.audio voice trên bản sao với tools/v3_narrator.py, VieNeu 3.9.0 CPU ONNX int8, tokenizers 0.22.2. Preset Ngọc Linh có trong danh sách gốc. Hai WAV khớp SHA-256 của bản đã nghe. Báo cáo tự sinh chỉ được ghi PENDING_LISTEN, xem QA nghe riêng. Chặng tiếp theo là đo video đã giải mã, giọng sau phối, kiểm tra bản 480p và chốt điểm.

## 05 • Sửa sau khi xem lại MP4

- Bản đầu thiếu tiếng tên vì thời điểm phóng trùng biên bước mô phỏng. Ghi từng hiệu ứng V3 một lần ngay khi thấy. Chạy lại 480 bước, đối chiếu khớp toàn bộ frames và camera_v3 với bản hình đã dựng, sau đó phối lại. Có 320 sự kiện tên, 45 sự kiện nước và 13 lệnh. Giảm nền gió, tăng trống theo nhịp chèo, thay âm bọt nước bằng tiếng va và nước vỡ.
- Thu bớt nền trống BC08 và vệt chớp BC71, dựng lại sáu cảnh. Đã giải mã đủ 480 khung của từng bản T21 và 360 khung của cuộn kiểm tra. Bản 480p thêm giới hạn 20 giây để loại phần dư 10 ms khi đóng gói.
- Thêm kiểm tra nguồn WAV cho bản phối thử T21 V3. Lượt thử biến thể đọc bị hệ thống duyệt tự động từ chối do thư viện định gửi dữ liệu đo sử dụng đến Microsoft. Dừng lượt này, không đổi MC. Hai WAV đã kiểm tra trước đó được giữ nguyên. Đã bổ sung lệnh tắt telemetry khi khởi chạy, chưa chạy lại sinh giọng để kiểm chứng thay đổi này.
- Dùng tools/v3_measure.py với psutil để đo lại trên Linux. Chi tiết điểm, giới hạn và cách tái lập nằm ở checkpoint QA cuối. Khóa sản xuất vẫn giữ.
