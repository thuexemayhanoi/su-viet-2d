# Checkpoint sản xuất — nối tiếp phiên sau

Cập nhật: 21/12/2026 (chiều). Nhánh: `claude/exciting-faraday-oofhm1`.

## Trạng thái chung

| Hạng mục | Trạng thái |
|---|---|
| MP4 đạt trong 50 phim | **0/50**. Chưa dựng hàng loạt. |
| Pilot P13 (2–3 phút, không tính vào 50) | Bản nháp 2,79 phút đã ráp: QA tự động đạt (−14,3 LUFS, đỉnh −2,9 dBTP, 37 khối SRT, giải mã sạch). Điểm người xem chưa đạt: ánh sáng cảnh hội thoại X1 khoảng 7–7,5/10. Đang chờ bản `film_scene` tổng quát có chỉnh ánh sáng để dựng lại X1. |
| Cổng giọng Ngọc Linh | **PASS** 21/12/2026 theo chấp thuận của chủ dự án ("tương đối ổn… cứ dùng vậy được"); không có điểm số. Xem `VOICE_GATE.md`. |
| Độ phủ lời thoại | Cả series khoảng 21%. Ngưỡng: phim 55%, trận 45% (`DENSIFY_SPEC.md`). Đã đạt: P13 (một phần), T11–T15. P10 đạt 54%. Phần còn lại làm dày qua Claude API. |
| Matrix ↔ kịch bản | Khớp 50 phim / 2.500 phút (`MATRIX_DIFF.md`). |
| Trận còn chặn | T10, T14, T24, T29, T30, T34, T35, T59, T65, T80, T81 (cần quyết định Excel/tài sản; `SCREENPLAY_FIXES.md`). |
| Claude API lượt này | Trần duyệt 100 USD, dừng gọi ở 95 USD, mốc tính từ sổ 146,2825 USD (`bible/api_budget_turn.json`). Chỉ gọi qua `tools/api_budget.py build` hoặc `densify-submit`. |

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

## Lệnh nối tiếp pilot

```bash
python3 tools/film_build.py plan PILOT_P13
python3 tools/film_build.py voice PILOT_P13 --allow-pending-gate   # đã có, cache theo chữ
python3 tools/film_build.py render PILOT_P13 --jobs 2              # chỉ dựng đoạn chưa có .done.json
python3 tools/film_build.py mix PILOT_P13 --allow-pending-gate     # cổng giọng còn PENDING_LISTEN
python3 tools/film_build.py qa PILOT_P13
```

Đoạn nào đã có `out/films/<phim>/seg/<id>.done.json` với băm khớp (gồm `RENDERER_VERSION`) thì được giữ. Đổi cách dựng thì tăng `RENDERER_VERSION` trong `engine/film_scene.py` hoặc `engine/battle_adapter.py`.

## Ước lượng máy

Trên container 4 nhân này: giọng (TTS fp32 + nhận dạng kiểm) khoảng 2,8 giây máy cho mỗi giây lời; cảnh trận khoảng 12 giây CPU cho mỗi giây phim 720p. Cả 50 phim cần khoảng 100 giờ máy, nên phải chia nhiều phiên.

## Việc tiếp theo, theo thứ tự

1. Gộp kết quả các tác nhân: `film_scene` tổng quát + ánh sáng; bản đồ MAP_P/MAP_T và trục thời gian GFX_TL; đạo cụ, vai hư cấu, sửa 5 tài sản lỗi; âm thanh còn thiếu.
2. Dựng lại X1 của pilot, xem lại; đạt ≥8 thì ghi `film_build.py review`.
3. Làm dày kịch bản P01–P50, T01–T81 tới ngưỡng phủ lời.
4. Dựng P01→P50 theo Matrix, mỗi lô 1–3 phim, cập nhật `MANIFEST.csv` và file này sau mỗi lô.
5. Sau 50/50: gói SEO (SRT, JPG thumbnail, JSON metadata) cho từng phim.
