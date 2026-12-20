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
