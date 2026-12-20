# Checkpoint sản xuất — nối tiếp phiên sau

Cập nhật: 20/12/2026. Nhánh: `claude/exciting-faraday-oofhm1`.

## Trạng thái chung

| Hạng mục | Trạng thái |
|---|---|
| MP4 đạt trong 50 phim | **0/50**. Chưa dựng hàng loạt. |
| Pilot P13 (2–3 phút, không tính vào 50) | Đang QA. Đã dựng 3 đoạn: X1 hội thoại 67 s, X2 bản đồ 41 s, X3 trận 60 s. Cả ba còn lỗi khung hình và đang được sửa. |
| Cổng giọng Ngọc Linh | **PENDING_LISTEN**: chờ chủ dự án nghe mẫu 29 s và chấm 4 mục (xem `VOICE_GATE.md`). |
| Matrix ↔ kịch bản | Khớp 50 phim / 2.500 phút (`MATRIX_DIFF.md`). |
| Trận còn chặn | T10, T14, T24, T29, T30, T34, T35, T59, T65, T80, T81 (cần quyết định Excel/tài sản; `SCREENPLAY_FIXES.md`). |
| Claude API lượt này | Đã chi 0 USD. Trần dừng 18 USD, chỉ gọi qua `tools/api_budget.py build`. |

## Dựng lại môi trường (container mới)

1. `sudo apt install ffmpeg fonts-dejavu fonts-noto-cjk`. Thiếu font CJK thì cờ hiện chữ "NOGLYPH".
2. VieNeu-TTS: chạy skill `vieneu-tts`, lệnh `scripts/install.sh --with-asr`, rồi `doctor --verify`. Model khóa commit theo `VOICE_GATE.md`.
3. `python3 -m unittest discover -s tests`: phải đạt toàn bộ.

## Lệnh nối tiếp pilot

```bash
python3 tools/film_build.py plan PILOT_P13
python3 tools/film_build.py voice PILOT_P13 --allow-pending-gate   # đã có, cache theo chữ
python3 tools/film_build.py render PILOT_P13 --jobs 2              # chỉ dựng đoạn chưa có .done.json
python3 tools/film_build.py mix PILOT_P13 --allow-pending-gate   # cổng giọng còn PENDING_LISTEN
python3 tools/film_build.py qa PILOT_P13
```

Đoạn nào đã có `out/films/<phim>/seg/<id>.done.json` với băm khớp (gồm `RENDERER_VERSION`) thì được giữ. Đổi cách dựng thì tăng `RENDERER_VERSION` trong `engine/film_scene.py` hoặc `engine/battle_adapter.py`.

## Lỗi pilot đang sửa

- X1 (P13-S02, 253–320 s): khung cận giữ 15 s; nền BC21 `lau` bị nhòe thành vệt khi zoom sâu.
- X2 (P13-S04, 760–801 s): bản đồ 41 s chỉ đẩy chậm. Cần hoạt cảnh cọc, mũi tên triều, thuyền; chú thích "ước lệ" phải hiện ở mọi khung.
- X3 (T21-S07, 540–600 s): cận lính cắt mặt; mũi giáo chĩa ngang cổ Ngô Quyền; bản đồ thiếu tiêu đề.
- S09 (ngoài pilot): Ngô Quyền cầm kiếm tuốt trần trong nhà.

## Việc tiếp theo, theo thứ tự

1. Pilot đạt QA (camera/ánh sáng ≥8 khi người xem thật, −14 LUFS, SRT khớp), gửi chủ dự án, lưu Drive riêng tư.
2. Chủ dự án chấm giọng ≥8/10 → `VOICE_GATE.md` đổi sang PASS.
3. Dựng P01→P50 theo Matrix, mỗi lô 1–3 phim, cập nhật `MANIFEST.csv` và file này sau mỗi lô.

Lưu thành phẩm: Google Drive thư mục "Su_Viet_2D_ThanhPham (riêng tư)", không chia sẻ công khai.
