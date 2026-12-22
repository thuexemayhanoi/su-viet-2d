# Sử Việt 2D • Tiếp tục Cinematic V3

- Đọc CLAUDE.md, README.md, docs/CINEMATIC_V2.md và docs/CINEMATIC_V3.md. Chủ dự án đã duyệt hợp nhất Cinematic V3 vào main ngày 20/12/2026. Sau khi hợp nhất, tiếp tục từ main mới nhất. V3 đã chứa commit 9e9e0d843329b7addfca8e89fcf300737f68f63a của PR #15.
- Thử nghiệm 2.5D bằng CPU, không gọi dịch vụ trả phí. V3 chỉ bật khi yêu cầu. Không render hàng loạt 81 trận. Giữ nguyên ID và tài sản. Dữ liệu gốc là Excel, không sửa tay JSON trong data/.
- Trước khi xuất clip, kiểm tra ảnh tĩnh, thời điểm cắt, hướng sáng và phụ đề ở kích thước điện thoại. Chạy python -m unittest discover -s tests -v. Không đưa video, stem, mô hình hay thư mục out/ vào Git.
- Giữ giọng nữ Ngọc Linh, nhạc và âm thanh theo sự kiện. Đo AAC cuối ở −14 LUFS, đỉnh ≤ −1,5 dBTP. Ghi rõ nếu thiếu giọng. Không tự cộng điểm để qua ngưỡng camera và ánh sáng 8/10.
- Sau mỗi chặng cập nhật docs/CINEMATIC_V3.md với lệnh, bằng chứng, hạn chế và bước tiếp theo. Dùng nhánh riêng cho thay đổi tiếp theo.

## Quy định bắt buộc — Giọng TTS nội bộ và thương hiệu Sử Việt

- **QA thương hiệu (22/12/2026):** không được đọc tên “Ngọc Linh” trong lời thuyết minh công khai, kể cả intro, outro hoặc chuyển cảnh; dùng **“Sử Việt”**. Giữ nguyên preset, nhãn vai chọn giọng và provenance kỹ thuật nội bộ. Quét toàn bộ cue TTS và phụ đề, nghe kiểm trên MP4 cuối; còn tên cũ hoặc chưa xác minh thì không duyệt/giao phim hoàn chỉnh (lỗi `BRAND_TTS`). Đọc và làm theo mục 5 trong `docs/MC_VOICE_GUIDE.md` khi tạo mới hoặc sửa 50 phim; chỉ sửa câu bị ảnh hưởng, không render lại cả phim.
- Công cụ: `tools/name_patch.py` vá phim đã dựng theo đúng quy định này (chỉ thu lại câu đổi bằng cùng preset/seed, trộn lại đoạn tiếng bị ảnh hưởng, ghép hình stream copy, QA md5 luồng hình/LUFS/ASR/SRT, giữ bản gốc tới khi đạt); `film_build plan` từ chối kịch bản còn câu đọc tên preset; bảng câu cũ → mới: `screenplay/name_patch_sv.json`.

- Preset giọng TTS nội bộ duy nhất của MC: **Ngọc Linh**, giọng nữ Việt Nam, dùng VieNeu-TTS v3 Turbo offline với đúng preset/voice reference đã được cấp quyền trong bộ VieNeu-TTS hoặc repo `video-youtube`. Không tự ý thay bằng MiniMax, Edge TTS, gTTS, giọng mặc định của hệ điều hành hay một giọng AI khác. Không gọi API TTS trả phí.
- Phải đọc và thực hiện `docs/MC_VOICE_GUIDE.md` trước mọi tác vụ sinh giọng, phối âm hoặc xuất bản. Thiếu model, preset, tệp reference hợp lệ, QA hoặc bằng chứng nguồn giọng: **BLOCKED_VOICE**, dừng xuất bản phim hoàn chỉnh; báo lỗi và khắc phục. Không trộn giọng thay thế và không đổi tên file/metadata để giả danh Ngọc Linh.
- Chỉ dựng hàng loạt sau khi mẫu 20–30 giây bằng đúng Ngọc Linh đạt QA giọng ≥ 8/10. Giữ nguyên một giọng TTS cho 81 kịch bản; nhận diện công khai là Sử Việt; nhân vật/tiếng hô riêng không thay MC. Chỉ đổi preset giọng khi chủ dự án yêu cầu rõ ràng.

## Bàn giao sau QA T21 • 20/12/2026

- Đọc docs/QA_CINEMATIC_V3.md để lấy điểm, dấu vân tay và giới hạn kiểm thử. Xem mục 06 trong docs/CINEMATIC_V3.md để tái lập trên máy mới. Mẫu đối chiếu dùng examples/T21_v3.json. Cờ --cinematic-v3 không kèm profile dùng máy tự chọn góc, cần kiểm riêng.
- Giữ V3 ở chế độ tùy chọn. Đã kiểm khởi tạo và lập kế hoạch cho 81 kịch bản. Không mở sản xuất hàng loạt hay merge từ kết quả của một clip. Cần duyệt trên điện thoại thật, chú ý độ rõ lời đầu câu hai và lính ở xa.
- Việc còn lại về hình là đa dạng dáng chiến binh, cụm lửa và độ nổi vật liệu ở góc ngang. Khi chỉnh, so lại các mốc 4,5 / 10,5 / 13 / 15,5 giây, cả sáu bối cảnh và góc tự động. Giữ kết quả đo riêng cho từng lượt.
- tools/v3_narrator.py và chốt kiểm nguồn engine/audio_v3.py chỉ dành cho T21 thử nghiệm. Không dùng chúng để thay quy trình kiểm duyệt giọng cho 81 phim. Chưa kiểm chứng lại sinh tiếng sau thay đổi tắt telemetry. Không thử gửi dữ liệu đo sử dụng ra ngoài.

## Giai đoạn văn bản • screenplay-production

Chỉ nghiên cứu, sáng tác và QA trên nhánh screenplay-production. Đọc docs/SCREENPLAY_PROGRESS.md và screenplay/README.md. Không render, không TTS, không sản xuất video, không merge. Giữ dữ liệu Excel và JSON engine gốc. Mỗi lô 5 văn bản chạy tools/screenplay_matrix.py, cập nhật checkpoint, commit/push nhánh. Chỉ chấm QA đạt khi có bằng chứng. Không biến số sprite thành quân số. Giữ nguồn lịch sử kiểm được, nhãn truyền thuyết và hư cấu nghệ thuật.
