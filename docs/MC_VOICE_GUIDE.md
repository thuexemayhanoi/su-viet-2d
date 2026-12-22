# Hướng dẫn giọng đọc MC — Sử Việt 2D

Quy định sản xuất bắt buộc, cập nhật 22/12/2026 theo yêu cầu chủ dự án.

## 1. Danh tính giọng MC

- Tên thương hiệu trong lời thuyết minh công khai: **Sử Việt**. Cấu hình `narrator`, preset/nhãn giọng nội bộ: `Ngọc Linh` (không đưa tên preset vào lời đọc).
- Engine: VieNeu-TTS v3 Turbo, chạy offline trên CPU. Dùng đúng preset hoặc bản tham chiếu Ngọc Linh của bộ VieNeu-TTS/repo `video-youtube` đã được phép sử dụng; kiểm tra thực tế preset có tồn tại, không tự đặt tên giả.
- Phong cách nữ thuyết minh lịch sử: tự nhiên, trang nghiêm nhưng gần gũi, có nhịp ngắt, nhấn đúng trọng âm, không đọc đều như robot. Giữ cùng giọng, tông và nhịp qua toàn series; tốc độ mặc định 1.0, chỉnh nhẹ theo câu, không ép tốc độ làm méo phát âm.
- Tiếng hô/nhân vật và hiệu ứng âm thanh có thể dùng giọng riêng theo kịch bản, nhưng không thay MC. Không dùng MiniMax/Edge TTS/gTTS/giọng hệ điều hành hoặc fallback giọng mặc định. Không TTS trả phí.

## 2. Quy trình trước khi sinh video

1. Đọc cấu hình `engine/audio.py` và kiểm tra Python venv `VIENEU_PY`, script `VIENEU_SCRIPT`, model, danh sách giọng và đúng voice reference hợp lệ. Không tự tạo/cloning giọng không được phép. Không commit model, reference, stem, video hay thư mục out/.
2. Tất cả cue thuyết minh cần một `vid` duy nhất và cấu hình narrator nội bộ đúng `Ngọc Linh`; văn bản thực sự được đọc phải vượt cổng QA thương hiệu mục 5. Nếu dữ liệu sản xuất cần chỉnh, tuân theo Excel nguồn và quy tắc ID của repo, không sửa tay `data/*.json`.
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

## 5. Cổng QA thương hiệu lời TTS — bắt buộc từ 22/12/2026

Chủ dự án yêu cầu toàn bộ phim P01–P50, các kịch bản trận T01–T81 và phim sản xuất tiếp theo **không đọc tên “Ngọc Linh” trong lời thuyết minh công khai**. Khi người dẫn tự giới thiệu, mời xem, chuyển tập hoặc cảm ơn khán giả, dùng **“Sử Việt”**. Tên giọng Ngọc Linh chỉ là định danh kỹ thuật nội bộ của preset VieNeu-TTS đã duyệt; giữ nguyên giọng và nguồn giọng, không đổi model, preset, `--voice`, cấu hình `narrator`, nhãn `speaker`/vai dùng để chọn giọng, hoặc metadata provenance. Không thay mã ID, không tìm-thay thế toàn repo. Đây là yêu cầu về nội dung được đọc, không phải yêu cầu đổi giọng.

### Trước khi sinh TTS
- Quét toàn bộ văn bản thực sự đưa vào TTS (các cue/text/narration, intro, outro, lời dẫn chuyển cảnh và các lời dẫn trận tham chiếu), không chỉ phần đầu. Tìm không phân biệt hoa/thường, kể cả dạng không dấu, Unicode tổ hợp hoặc khoảng trắng khác thường của tên cũ. Không coi nhãn người nói hay tài liệu QA nội bộ là lời đọc.
- Sửa đúng nội dung câu, giữ ý nghĩa, nhịp và phát âm tự nhiên. Ví dụ: “Ngọc Linh mời các bạn…” → “Sử Việt mời các bạn…”; “Cảm ơn các bạn đã đồng hành cùng Ngọc Linh và Sử Việt…” → “Cảm ơn các bạn đã đồng hành cùng Sử Việt…”. Không tạo cụm lặp “Sử Việt và Sử Việt”.
- Kiểm tra lại văn bản đã chuẩn hóa trước khi gửi TTS, các mẫu sinh kịch bản mới và phụ đề hiển thị cho khán giả. Bất kỳ tên MC cũ còn trong lời đọc là lỗi chặn `BRAND_TTS`, kể cả khi các tiêu chí điểm số khác đã đạt.

### Phim đã có MP4: sửa tối thiểu, không dựng lại cả phim
1. Rà P01–P50 theo ID; ưu tiên những phút mở đầu và đoạn kết nhưng rà toàn bộ lời dẫn, SRT và manifest cue; dùng ASR/đối chiếu mốc và nghe để xác nhận vị trí, kể cả khi bản cũ đã PASS theo tiêu chí trước đó. Không kết luận chỉ dựa vào ASR hoặc sửa SRT mà không sửa tiếng.
2. Nếu có tên cũ, sửa đúng cue/câu gốc và chỉ sinh lại câu bị ảnh hưởng bằng cùng preset và thông số giọng đã khóa; dùng cache/các stem cũ hợp lệ cho phần còn lại. Giữ mốc và thời lượng phim; căn vào khoảng lặng có sẵn, không cắt mất lời hoặc ép giọng méo. Nếu thiếu stem, khớp mốc hoặc bằng chứng nguồn giọng, báo chặn, không ghi đè mù lên track đã trộn nhạc.
3. Trộn lại phần âm thanh cần đổi, giữ lời khác, nhạc và SFX; khi hình ảnh và phụ đề không ghi cứng cần đổi, ghép audio mới với video gốc bằng FFmpeg stream copy (`-c:v copy`), không mã hóa lại hình. Cập nhật SRT và manifest/cue timing nhất quán. Nếu có chữ cũ ghi cứng trên hình hoặc timing bắt buộc đổi hình, chỉ dựng đoạn bị ảnh hưởng, không dựng lại toàn bộ phim. Giữ bản gốc đến khi bản sửa đạt QA.
4. Nghe câu mới ở ngữ cảnh trước/sau trong **MP4 cuối**, kiểm tra mở đầu/kết và tất cả mốc phát hiện; đối chiếu toàn bộ lời dẫn/phụ đề với bản sinh thực tế. Đo thời lượng, đồng bộ tiếng/phụ đề, chuẩn master −14 LUFS và true peak ≤ −1,5 dBTP. Nếu stream copy, kiểm chứng stream hình không đổi; nếu có dựng đoạn, ghi rõ ID và lý do. Không đánh PASS nếu chưa kiểm được bản cuối.
5. Ghi báo cáo theo từng phim: ID, commit, mốc/cue cũ và mới, patch hay không cần sửa, kết quả nghe/đối chiếu, hash bản MP4/SRT cuối, trạng thái QA và việc còn thiếu. Phân biệt `BRAND_TTS: PASS`, lỗi cần sửa và chưa kiểm đủ bằng chứng; dùng trạng thái review hiện có trong MANIFEST thay vì tự thêm enum hoặc tự nâng điểm. Lỗi thương hiệu chưa xử lý hoặc chưa xác minh chặn duyệt/giao như bản hoàn chỉnh, kể cả phim đủ điểm khác. Không dùng điểm/QA từ MP4 cũ cho bản mới.
6. Thử một phim có lỗi, QA rồi mới áp dụng lô 5 phim; phối hợp các máy ở ranh giới phim để không phá lô đang chạy. Cập nhật checkpoint sau mỗi lô, không chạy trùng, không tự đăng lại lên YouTube. Quy định này không tự mở khóa render/TTS ở nhánh chỉ làm văn bản.

Ví dụ nguồn lỗi đã đối chiếu ở nhánh sản xuất ngày 22/12: P01 có lời giới thiệu chứa tên MC; P20, P41 và P47 còn có câu chuyển tiếp hoặc kết chứa tên MC. Đây là bằng chứng kịch bản, không phải kết luận đã nghe/đã sửa MP4. Phải rà đủ 50 phim.

Công cụ: `tools/name_patch.py` vá phim đã dựng theo đúng quy định này (chỉ thu lại câu đổi bằng cùng preset/seed, trộn lại đoạn tiếng bị ảnh hưởng, ghép hình stream copy, QA md5 luồng hình/LUFS/ASR/SRT, giữ bản gốc tới khi đạt); `film_build plan` từ chối kịch bản còn câu đọc tên preset; bảng câu cũ → mới: `screenplay/name_patch_sv.json`.
