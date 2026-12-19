# su-viet-2d

Phim lịch sử Việt Nam: 50 phim hoạt hình 2D về các cuộc chiến chống phương Bắc, mỗi phim 20–60 phút, có chiến trận đông quân (bộ binh, kỵ binh, voi chiến, thủy chiến). Toàn bộ chạy trên CPU bằng công cụ miễn phí, không cần GPU hay API trả phí.

## Cấu trúc

```
bible/Su_Viet_2D_Series_Bible.xlsx   Series bible: 50 phim, 187 nhân vật, 81 trận, quân phục, vũ khí, con vật, bối cảnh
data/*.json                          Xuất từ Excel, engine đọc phần này
battles/T??_*.json                   Kịch bản từng trận (81 file; T21 và T79 đã viết chi tiết, còn lại là khung)
engine/                              Engine 2D (Python + cairo + ffmpeg)
  core.py         camera phối cảnh 2.5D, nội suy keyframe
  rig.py          vẽ người, voi, ngựa, thuyền theo kiểu cắt giấy; tư thế đi, chạy, đâm, chém, bắn, ngã
  sprites.py      cache sprite để mỗi khung nghìn lính vẫn nhanh
  background.py   trời, núi thị sai, mặt đất, sông có thủy triều và bãi bùn, cỏ, lau sậy
  world.py        mô phỏng trận: đội hình, cận chiến, tên/súng, thuyền mắc cọc, cháy, chìm
  hud.py          tiêu đề, phụ đề lời dẫn, bản đồ chiến thuật có mũi tên chạy
  render.py       đọc kịch bản trận -> MP4
tools/
  build_bible.py   dựng lại Excel từ dữ liệu gốc (chỉ dùng lần đầu)
  excel_to_json.py Excel -> data/*.json (chạy mỗi khi sửa Excel)
  new_battle.py    tạo khung kịch bản trận từ một dòng sheet Tran_danh
```

## Cài đặt

```bash
sudo apt install ffmpeg fonts-dejavu fonts-noto-cjk
pip install -r requirements.txt
```

## Quy trình làm một trận

```bash
# 1. sửa Excel (bible/...xlsx) rồi xuất dữ liệu
python tools/excel_to_json.py

# 2. tạo khung kịch bản cho trận (nếu chưa có)
python tools/new_battle.py T44

# 3. xem nhanh vài khung hình trước khi render cả trận
python -m engine.render battles/T44_tay_ket.json --stills 10,30,60

# 4. render
python -m engine.render battles/T44_tay_ket.json --out out/T44.mp4 --res 1920x1080 --fps 24
```

Tốc độ đo được trên máy 2 nhân CPU ở 1280x720: khoảng 25–45 ms/khung với 300–3000 lính, tức 1 phút trận mất khoảng 1 phút render.

## Âm thanh và lồng tiếng

```bash
python -m engine.audio voice battles/T21_bach_dang_938.json   # sinh giọng, tự căn thời lượng phụ đề theo giọng
python -m engine.render battles/T21_bach_dang_938.json        # render hình (ghi kèm nhật ký sự kiện cho âm thanh)
python -m engine.audio mix   battles/T21_bach_dang_938.json   # trộn tiếng -> out/T21_bach_dang_938_final.mp4
```

- **Giọng dẫn chuyện:** VieNeu-TTS v3 Turbo, giọng nữ **Ngọc Linh** (miền Bắc, kể chuyện), chạy offline, cùng bộ giọng với repo `video-youtube`. Cài một lần bằng skill `vieneu-tts` (`scripts/install.sh`).
- **Lời trong trận** (`shouts` trong kịch bản): tướng hô lệnh bằng giọng riêng (`voice`, `pitch`, `pan`), quân reo hò `crowd: "A"` ghép 5–6 giọng nam lệch nhịp và vang. Có phụ đề tên người nói phía trên lời dẫn.
- **Tiếng trận** tổng hợp bằng code từ nhật ký trận: gươm chạm, khiên, tên bay, súng hỏa mai, đại bác, nước bắn, lửa cháy, voi rống, vó ngựa, bước chân, tù và, tiếng gầm đám đông, sóng nước, gió; âm đặt trái/phải theo vị trí trên màn.
- **Nhạc:** trống trận theo cường độ giao chiến + nền ngũ cung (thang Bắc), dâng lên ở tiêu đề cuối.
- **Trộn:** tiếng trận tự hạ khoảng 14 dB khi có lời dẫn; master −14 LUFS, đỉnh ≤ −1,5 dBTP đo trên file AAC cuối. Các stem riêng nằm trong `out/<id>_audio/` để chỉnh sau.
- Theo Luật Trí tuệ nhân tạo 134/2025/QH15, giọng AI phát hành cần được đánh dấu: file đã ghi nhãn trong metadata, khi đăng nhớ ghi thêm "Giọng đọc tạo bằng AI (VieNeu-TTS)" trong mô tả video.

## Kịch bản trận (battles/*.json)

| Khóa | Ý nghĩa |
|---|---|
| `preset`, `time_of_day` | kiểu nền (`river_estuary`, `plain`, `fort_small`, `mountain_pass`, `swamp`, `sea_islands`…) và giờ (`dawn`, `morning`, `noon`, `dusk`, `night`) |
| `cam_h` | độ cao máy quay (m); thủy chiến nên 20–25 để thấy rộng mặt sông |
| `water`, `tide`, `stakes` | dải sông theo chiều sâu z, đường thủy triều theo thời gian, bãi cọc (vùng x, z, số cọc, độ cao đỉnh cọc) |
| `stake_safe_teams` | phe biết luồng, không mắc cọc (mặc định `["A"]`, phía Việt) |
| `groups` | các khối quân: `team` A/B, `kit` (mã sheet Quan_phuc), `unit`, `count`, `area` [x0, x1, z0, z1], `facing`, `appear` |
| `props` | tường đồn `palisade` (có `breach` [giây, từ, đến]), `flagpole`, `tent`, `rock` |
| `camera` | `[[giây, [x, z, zoom]], …]` máy quay lướt mượt giữa các mốc |
| `events` | `order` (move, charge, fight, hold, advance, flee), `volley` (loạt tên, có thể là tên lửa), `ignite`, `kill`, `cannon` |
| `shouts` | lời tướng và quân trong trận: `t`, `who`, `text`, `voice` hoặc `crowd`, `pitch`, `pan`, `sub` |
| `maps`, `captions`, `subs`, `titles`, `fade`, `shake`, `smoke_sky` | bản đồ chiến thuật, chú thích địa danh, phụ đề lời dẫn, tiêu đề, mờ dần, rung, khói trời |

Loại `unit`: `spear`, `sword_shield`, `halberd`, `archer`, `crossbow`, `musket`, `firelance`, `straw_shield`, `flag`, `general`, `cav_spear`, `cav_archer`, `cav_saber`, `general_horse`, `elephant`, `elephant_white`, `boat_light`, `boat_tower`, `boat_cargo`, `boat_fire`, `boat_cannon`, `boat_thai`, `boat_dugout`.

## Dựng 330 nhân vật, đạo cụ, bối cảnh bằng Claude API

Xem `docs/CLAUDE_API.md`: một lệnh chạy hàng loạt, có vòng chấm–sửa theo bảng mục tiêu chất lượng và lưu tiến độ.

## Độ chính xác lịch sử

- Cột **Nguồn** (Chính sử / Truyền thuyết / Thần tích / Hư cấu) và **Cần kiểm chứng** trong Excel cho biết chỗ nào cần đối chiếu Đại Việt sử ký toàn thư, Việt sử lược, Lam Sơn thực lục, Hoàng Lê nhất thống chí trước khi viết thoại.
- Quân số trong sheet Tran_danh là con số sử chép, nhiều con số còn tranh luận. Số lính trên màn (sprite) là con số dựng hình, không phải quân số thật.
- Không có máu me: người trúng đòn ngã xuống, thuyền cháy và chìm, hợp chuẩn YouTube.

## Lộ trình

- [x] Series bible 50 phim + xuất JSON
- [x] Engine trận đánh 2D: đông quân, voi, ngựa, thủy chiến, cọc và thủy triều, hỏa công, đồn lũy, bản đồ
- [x] Demo T21 Bạch Đằng 938, T79 Ngọc Hồi 1789; khung kịch bản cho 79 trận còn lại
- [ ] Cảnh hội thoại (triều đình, doanh trại) với khẩu hình và biểu cảm cho nhân vật hạng A
- [ ] Ráp phim: nối cảnh hội thoại + bản đồ + trận đánh theo hồi 1–3 trong sheet Phim, ra phim 20–60 phút
- [x] Lồng tiếng Việt offline (VieNeu-TTS, giọng nữ Ngọc Linh), lời tướng và quân, tiếng trận, nhạc, mix −14 LUFS
- [ ] Phụ đề SRT, thumbnail, Shorts cắt từ phim dài
