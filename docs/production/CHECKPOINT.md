# Checkpoint sản xuất — nối tiếp phiên sau

Cập nhật: 21/12/2026 (tối). Nhánh: `claude/exciting-faraday-oofhm1`.

## Trạng thái chung

| Hạng mục | Trạng thái |
|---|---|
| MP4 đạt trong 50 phim | **0/50**. Lô P01→P50 đang chạy (`tools/film_batch.py`, bắt đầu 21/12 03:23), trạng thái ở `out/films/batch_state.json` và `out/films/batch.log`. |
| Pilot P13 (2–3 phút, không tính vào 50) | **PASS** bản v3 2,83 phút (film_scene-12, battle-3, film_audio/2): −14,2 LUFS, −2,8 dBTP, 38 khối SRT; nghe lại bằng ASR CER 0,23, lệch đầu khối trung vị 0,17 s. Điểm xem: camera 8, ánh sáng 8 (hội thoại 7,5, trận 8,5), giọng 8, tiếng 8. Đã gửi chủ dự án. |
| Cổng giọng Ngọc Linh | **PASS** 21/12/2026 theo chấp thuận của chủ dự án ("tương đối ổn… cứ dùng vậy được"); không có điểm số. Xem `VOICE_GATE.md`. |
| Độ phủ lời thoại | **131/131 kịch bản đạt ngưỡng** (phim 55%, trận 45%; `DENSIFY_SPEC.md`), làm dày qua Claude API. |
| Matrix ↔ kịch bản | Khớp 50 phim / 2.500 phút (`MATRIX_DIFF.md`). |
| Trận còn chặn | T10, T14, T24, T29, T30, T34, T35, T59, T65, T80, T81 (cần quyết định Excel/tài sản; `SCREENPLAY_FIXES.md`). |
| Claude API lượt này | Đã chi 46,92 USD; trần duyệt 100 USD, dừng gọi ở 95 USD, mốc tính từ sổ 146,2825 USD (`bible/api_budget_turn.json`). Chỉ gọi qua `tools/api_budget.py build` hoặc `densify-submit`. |

## Lưu trữ thành phẩm

- Chủ dự án (21/12/2026): **không lưu phim vào Google Drive.** Bản pilot 360p đã lỡ tải lên được chuyển vào thùng rác (khôi phục được trong 30 ngày).
- Mỗi phim xong và qua QA thì gửi thẳng cho chủ dự án trong cuộc trò chuyện (MP4 + SRT). Container bị thu hồi thì mất `out/`, nên việc gửi này là bản giao chính.
- Sau khi đủ 50 phim: làm gói SEO cho từng phim gồm SRT (phụ đề đồng bộ lời), JPG (thumbnail), JSON (tiêu đề, mô tả, từ khóa, hashtag, metadata SEO). Nơi lưu gói này hỏi lại chủ dự án khi tới bước đó.
- Trên Drive (thư mục "Su_Viet_2D_ThanhPham (riêng tư)") còn: mẫu giọng `MAU_NGOC_LINH_P13_29s.mp3` và `PILOT_P13_BachDang938_nhap_2026-12-21.srt`.

## Dựng lại môi trường (container mới)

1. `sudo apt install ffmpeg fonts-dejavu fonts-noto-cjk`. Thiếu font CJK thì cờ hiện chữ "NOGLYPH".
2. VieNeu-TTS: chạy skill `vieneu-tts`, lệnh `scripts/install.sh --with-asr`, rồi `doctor --verify`. Model khóa commit theo `VOICE_GATE.md`.
3. `pip install anthropic` (cho `tools/claude_densify.py`).
4. `python3 -m unittest discover -s tests`: phải đạt toàn bộ.

## Làm dày kịch bản bằng Claude API

```bash
python3 tools/api_budget.py status                          # đã chi / còn lại / đang giữ chỗ
python3 tools/claude_densify.py status                      # lô đang chạy, mục đã áp, mục lỗi
python3 tools/claude_densify.py collect --wait              # thu lô, ghi sổ chi phí, áp kết quả
python3 tools/api_budget.py densify-submit -- --pending     # gửi các mục chưa đạt ngưỡng
python3 tools/speech_coverage.py --check <ID…>              # kiểm ngưỡng phủ lời
```

Sau mỗi lần áp: sinh lại `screenplay_director.py`, `screenplay_matrix.py`, `screenplay_inventory.py --write screenplay/QA_INVENTORY.csv`, `production_manifest.py`, chạy test rồi commit.

## Lệnh dựng lô (nối tiếp)

Chia 5 máy (21/12/2026, theo yêu cầu tăng tốc của chủ dự án): phiên chính dựng P01–P10; 4 phiên cloud riêng dựng P11–P20, P21–P30, P31–P40, P41–P50, mỗi phiên gửi phim cho chủ dự án và báo phiên chính. Mã phiên: chính `session_015g9T627gwBPsPLCZ3D6rS4` (P01–P10); `session_015g9T5xsNsh6cjtnYnoQYDp` (P11–P20); `session_015g9T5xoo5vq8dGnoseLvqW` (P21–P30); `session_015g9T61sJWFUbZQe33YJiPU` (P31–P40); `session_015g9T5xy1y2KKLiXySbAwQx` (P41–P50). Các phiên máy dựng không sửa engine/tài sản/kịch bản và không push lên nhánh chung. Thu giọng dùng `--no-asr` (P01: 73 câu kiểm từng câu, 0 lần phải thu lại, mà tốn ~2/3 thời gian giọng); thông số giọng không đổi; mỗi phim vẫn được nghe lại cả phim bằng `tools/asr_sync_check.py`.

```bash
setsid nohup nice -n 5 python3 tools/film_batch.py --from P01 --to P10 --jobs 3 --no-asr > out/films/batch_stdout.log 2>&1 < /dev/null &
python3 tools/film_batch.py --status          # phim nào xong / lỗi ở bước nào
tail -f out/films/batch.log
```

Mỗi phim: plan → voice (VieNeu-TTS + nhận dạng kiểm) → render (checkpoint theo đoạn) → mix → qa (`--phone-video`) → nghe lại bằng ASR (`tools/asr_sync_check.py`). Phim đã QA tự động đạt thì lô bỏ qua. Phim lỗi được ghi lại rồi lô làm phim sau; chạy lại lô là thử lại.

Sau khi phim xong: xem khung đầu/giữa/cuối, điểm cắt, khung điện thoại (`out/films/<P>/qa/`), đọc `qa/asr_sync.json`, ghi điểm bằng `film_build.py review <P> --camera … --light … --voice … --audio …`, gửi MP4 + SRT cho chủ dự án, cập nhật `MANIFEST.csv` và file này.

Đoạn nào đã có `out/films/<phim>/seg/<id>.done.json` với băm khớp (gồm `RENDERER_VERSION`) thì được giữ. Đổi cách dựng hoặc sửa tài sản thì tăng `RENDERER_VERSION` trong `engine/film_scene.py` hoặc `engine/battle_adapter.py` (băm không theo dõi file tài sản).

## Ước lượng máy

Trên container 4 nhân này: giọng (TTS fp32 + nhận dạng kiểm) khoảng 2,8 giây máy cho mỗi giây lời; cảnh trận khoảng 12 giây CPU cho mỗi giây phim 720p. Cả 50 phim cần khoảng 100 giờ máy, nên phải chia nhiều phiên.

## Việc tiếp theo, theo thứ tự

1. Theo dõi lô P01→P50; xem và chấm từng phim xong, gửi chủ dự án, cập nhật MANIFEST.
2. Cải thiện còn mở (không chặn lô): ánh sáng cảnh hội thoại ban ngày; hai biến thể khung đôi còn giống nhau; phụ đề viết số bằng chữ ("năm chín trăm ba mươi tám") nên đổi sang chữ số; tên "Hoằng" đọc gần "Hoàng".
3. 11 trận còn chặn vì dữ liệu Excel (xem trên): cần chủ dự án quyết; lô vẫn dựng theo kịch bản hiện có.
4. Sau 50/50: gói SEO (SRT, JPG thumbnail, JSON metadata) cho từng phim; hỏi nơi lưu.
