# Hướng dẫn giọng đọc MC — Sử Việt 2D

Quy định sản xuất bắt buộc, cập nhật 20/12/2026 theo yêu cầu chủ dự án.

## 1. Danh tính giọng MC

- Tên hiển thị và cấu hình `narrator`: `Ngọc Linh` (preset giọng).
- Chữ được đọc (lời dẫn, phụ đề) không nhắc tên `Ngọc Linh`; MC tự xưng / nhắc người kể là `Sử Việt` (chủ dự án 22/12).
  `film_build plan` chặn câu đọc tên preset; phim đã dựng vá bằng `tools/name_patch.py`.
- Engine: VieNeu-TTS v3 Turbo, chạy offline trên CPU. Dùng đúng preset hoặc bản tham chiếu Ngọc Linh của bộ VieNeu-TTS/repo `video-youtube` đã được phép sử dụng; kiểm tra thực tế preset có tồn tại, không tự đặt tên giả.
- Phong cách nữ thuyết minh lịch sử: tự nhiên, trang nghiêm nhưng gần gũi, có nhịp ngắt, nhấn đúng trọng âm, không đọc đều như robot. Giữ cùng giọng, tông và nhịp qua toàn series; tốc độ mặc định 1.0, chỉnh nhẹ theo câu, không ép tốc độ làm méo phát âm.
- Tiếng hô/nhân vật và hiệu ứng âm thanh có thể dùng giọng riêng theo kịch bản, nhưng không thay MC. Không dùng MiniMax/Edge TTS/gTTS/giọng hệ điều hành hoặc fallback giọng mặc định. Không TTS trả phí.

## 2. Quy trình trước khi sinh video

1. Đọc cấu hình `engine/audio.py` và kiểm tra Python venv `VIENEU_PY`, script `VIENEU_SCRIPT`, model, danh sách giọng và đúng voice reference hợp lệ. Không tự tạo/cloning giọng không được phép. Không commit model, reference, stem, video hay thư mục out/.
2. Tất cả cue thuyết minh cần một `vid` duy nhất và cấu hình narrator đúng `Ngọc Linh`. Nếu dữ liệu sản xuất cần chỉnh, tuân theo Excel nguồn và quy tắc ID của repo, không sửa tay `data/*.json`.
3. Chạy `python -m engine.audio voice <kịch-bản.json>`; kiểm tra exit code, báo cáo QA và file WAV thật cho từng cue. Tạo mẫu 20–30 giây, nghe trực tiếp hoặc gửi chủ dự án nghe; kiểm tra đúng giọng theo mẫu tham chiếu, không chấm điểm tự động khi chưa nghe được.
4. Kiểm tra lại timing phụ đề sau sinh giọng. Nếu thời điểm/hình không thay, chạy `python -m engine.audio mix <kịch-bản.json> --video <video.mp4>` không cần render hình lại. Nếu timing đổi, render lại phần cần thiết.
5. Lưu checkpoint/provenance vào báo cáo QA: script ID, commit, engine/version, preset/reference ID và fingerprint nếu có, danh sách cue và WAV/hash, trạng thái QA, ngày sinh. Không tái sử dụng WAV cũ không chứng minh nguồn đúng Ngọc Linh; tên file và metadata không đủ chứng minh giọng.

## 3. QA giọng và phối âm

| Tiêu chí | Trọng số |
|---|---:|
| Đúng danh tính giọng và nhất quán với mẫu Ngọc Linh | 30% |
| Phát âm tiếng Việt, tên vua, tướng, địa danh, năm lịch sử | 25% |
| Ngữ điệu, nhịp kể, cảm xúc, không máy móc | 25% |
| Độ rõ, ngắt câu, đồng bộ phụ đề và không bị nhạc lấn | 20% |

Mỗi tiêu chí 0–10; tổng có trọng số ≥ 8/10. Danh tính giọng sai, thiếu cue, mất tiếng hoặc không xác nhận được nguồn là lỗi chặn dù tổng điểm cao. Nghe lại trên điện thoại, giảm nhạc/SFX khi MC nói; giữ chuẩn file cuối −14 LUFS, true peak ≤ −1,5 dBTP. Giữ nhãn truyền thuyết và phát âm lịch sử đúng kịch bản.

## 4. Fail closed

Nếu VieNeu-TTS lỗi, thiếu model/preset/reference, WAV không xác định nguồn, không nghe được mẫu hoặc QA chưa đạt: ghi `BLOCKED_VOICE`, mô tả lỗi và khắc phục bằng nguồn nội bộ được cấp quyền. Có thể xuất preview hình không tiếng, ghi rõ chưa có giọng MC; **không xuất bản như video hoàn chỉnh**, không duyệt sản xuất 81 phim, không thay bằng giọng máy khác. Chỉ thay chính sách MC khi chủ dự án chấp thuận rõ ràng.
