# Cinematic V3 • Sổ tiến độ

## 01 • Đối chiếu V2, 20/12/2026

PR #15 vẫn là draft. Đã đọc ba tài liệu của commit 9e9e0d8 và kiểm tra cây Git không có AGENTS.md. Tạo hướng dẫn bàn giao trên nhánh riêng. Bảy test V2 đạt. Dữ liệu đối chiếu là examples/T21_cinematic20.json, 20 giây, seed 938, 1280×720, 24 fps.

- 2 s đến 6 s có quân mai phục trước mốc appear. Thân thuyền có bóng chữ nhật, dải đất xa trống, bụi cây lặp.
- 12,5 s có thuyền xuyên bờ, giáo chắn mạn và khói tròn. Tỷ lệ sprite nhảy theo nấc 6%. Cần bám chủ thể và cắt thân theo mặt nước.
- Không có giọng trong Git. Câu dẫn thứ hai của ví dụ thiếu vid. Dùng bản sao trong out/ cho kiểm thử âm thanh.
- Chặng tiếp theo là camera, ánh sáng, kiểm thử đa cảnh rồi đo MP4. Giữ khóa sản xuất.

## 02 • Quy định giọng MC, 20/12/2026

Chủ dự án yêu cầu cố định giọng nữ Ngọc Linh (VieNeu-TTS offline). Thêm docs/MC_VOICE_GUIDE.md và quy định bắt buộc trong AGENTS.md/CLAUDE.md: cấm fallback, kiểm nguồn WAV, QA nghe mẫu ≥ 8/10 và chặn xuất bản khi thiếu giọng. Đây là thay đổi tài liệu; chưa sinh hay xác minh giọng Ngọc Linh trong checkpoint này.
