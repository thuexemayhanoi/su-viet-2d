# Hướng dẫn cho Claude khi làm việc trong repo này

- Nguồn dữ liệu gốc là `bible/Su_Viet_2D_Series_Bible.xlsx`. Sửa Excel trước, rồi chạy `python tools/excel_to_json.py`; không sửa tay `data/*.json`.
- Giữ nguyên các mã ID (P01–P50, NV…, T01–T81, K01–K29, V…, CV…, BC…) vì engine và kịch bản trận nối dữ liệu bằng ID.
- Trước khi render cả trận, xuất vài khung bằng `--stills` và xem ảnh; render cả trận chỉ khi khung hình đã ổn.
- Không đưa máu me vào phim. Chi tiết truyền thuyết phải giữ nhãn "truyền thuyết" trong lời dẫn.
- Không commit video hay thư mục `out/` (đã có trong .gitignore).
- Chỉ dùng công cụ miễn phí, chạy trên CPU. Ngoại lệ duy nhất: được gọi Claude API (Anthropic, khóa trong `CLAUDE_API_KEY`). Không gọi API trả phí nào khác.
- Giọng dẫn chuyện của series là VieNeu-TTS giọng nữ "Ngọc Linh"; giữ nguyên cho mọi phim trừ khi người dùng đổi. Khi chỉ đổi giọng: chạy lại `engine.audio voice` rồi `mix`, không cần render lại hình nếu phụ đề không đổi thời điểm.
- Âm thanh giao phải đạt −14 LUFS, đỉnh ≤ −1,5 dBTP đo trên file cuối (lệnh `mix` tự kiểm).
- Tài sản (nhân vật, đạo cụ, con vật, bối cảnh) nằm ở engine/assets/<loại>/<ID>.py; kiểm tra bằng tools/asset_check.py, lệnh làm hàng loạt ở docs/PROMPT_DUNG_TAI_SAN.md.

## Quy định bắt buộc — Giọng TTS nội bộ và thương hiệu Sử Việt

- **QA thương hiệu (22/12/2026):** không được đọc tên “Ngọc Linh” trong lời thuyết minh công khai, kể cả intro, outro hoặc chuyển cảnh; dùng **“Sử Việt”**. Giữ nguyên preset, nhãn vai chọn giọng và provenance kỹ thuật nội bộ. Quét toàn bộ cue TTS và phụ đề, nghe kiểm trên MP4 cuối; còn tên cũ hoặc chưa xác minh thì không duyệt/giao phim hoàn chỉnh (lỗi `BRAND_TTS`). Đọc và làm theo mục 5 trong `docs/MC_VOICE_GUIDE.md` khi tạo mới hoặc sửa 50 phim; chỉ sửa câu bị ảnh hưởng, không render lại cả phim.
- Công cụ: `tools/name_patch.py` vá phim đã dựng theo đúng quy định này (chỉ thu lại câu đổi bằng cùng preset/seed, trộn lại đoạn tiếng bị ảnh hưởng, ghép hình stream copy, QA md5 luồng hình/LUFS/ASR/SRT, giữ bản gốc tới khi đạt); `film_build plan` từ chối kịch bản còn câu đọc tên preset; bảng câu cũ → mới: `screenplay/name_patch_sv.json`.

- Preset giọng TTS nội bộ duy nhất của MC: **Ngọc Linh**, giọng nữ Việt Nam, dùng VieNeu-TTS v3 Turbo offline với đúng preset/voice reference đã được cấp quyền trong bộ VieNeu-TTS hoặc repo `video-youtube`. Không tự ý thay bằng MiniMax, Edge TTS, gTTS, giọng mặc định của hệ điều hành hay một giọng AI khác. Không gọi API TTS trả phí.
- Phải đọc và thực hiện `docs/MC_VOICE_GUIDE.md` trước mọi tác vụ sinh giọng, phối âm hoặc xuất bản. Thiếu model, preset, tệp reference hợp lệ, QA hoặc bằng chứng nguồn giọng: **BLOCKED_VOICE**, dừng xuất bản phim hoàn chỉnh; báo lỗi và khắc phục. Không trộn giọng thay thế và không đổi tên file/metadata để giả danh Ngọc Linh.
- Chỉ dựng hàng loạt sau khi mẫu 20–30 giây bằng đúng Ngọc Linh đạt QA giọng ≥ 8/10. Giữ nguyên một giọng TTS cho 81 kịch bản; nhận diện công khai là Sử Việt; nhân vật/tiếng hô riêng không thay MC. Chỉ đổi preset giọng khi chủ dự án yêu cầu rõ ràng.
