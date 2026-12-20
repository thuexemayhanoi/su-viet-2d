# Đối chiếu Master Matrix ↔ bản nháp kịch bản — P01–P50 / T01–T81

Ngày lập: 20/12/2026. Nhánh: `claude/exciting-faraday-oofhm1` (engine V3 từ main + bản nháp từ `screenplay-director-qa`, HEAD 693b9cf).

**Nguồn chuẩn:** `bible/Su_Viet_2D_Series_Bible.xlsx`, sheet `Phim` (50 dòng) và `Tran_danh` (81 dòng), đọc trực tiếp bằng openpyxl (`data_only=True`). Không sửa Excel, không sửa `data/*.json`, **không đổi bất kỳ số phút nào** để dễ render.

**Tái lập:**

```sh
python tools/production_manifest.py --diff     # in toàn bộ chênh lệch (LECH = lệch cấu trúc, INFO = ghi nhận)
python tools/production_manifest.py            # sinh docs/production/MANIFEST.csv
python tools/screenplay_director.py --check    # kế hoạch đạo diễn khớp nguồn
python tools/screenplay_matrix.py              # validator văn bản + sinh lại screenplay/master_matrix.csv
```

## 1. Tóm tắt theo loại

| Loại | Số | Kết luận |
|---|---:|---|
| Lệch cấu trúc (ID, tiêu đề, phút, thứ tự, Txx↔Pxx, phút trận trong phim, timeline, kế hoạch đạo diễn) | **0** | Không lệch ở cả 9 nhóm kiểm (mục 2) |
| Ghi nhận bối cảnh trong chính Excel (trận dùng BC không nằm trong "Bối cảnh chính" của phim) | 6 | Thông tin; không phải lỗi phút/ID |
| Ghi nhận bối cảnh kịch bản ↔ Excel ("Bối cảnh chính" không có cảnh nào dùng) | 2 | P03 (BC06), P29 (BC40) |
| Ghi nhận engine gốc `battles/` | 2 | Tiêu đề T79; 81/81 khung demo ngắn hơn Matrix |
| Ghi nhận cột "Trạng thái sản xuất" Excel | 1 | 50/50 vẫn "Chưa làm" |
| Lệch thứ tự hồi giữa văn bản hồi trong Excel và vị trí battle_ref | 2 | P23 (T36), P25 (T40) |
| Lệch **nội dung** Bible ↔ sử liệu / tài sản / preset đã được bản nháp ghi trong `issues` | 40 mã (36 trận, 4 phim) | Mục 5; cần chủ dự án quyết định sửa Excel/tài sản |

**Tổng thời lượng:** 50 phim = **2.500 phút** (2×35, 5×40, 12×45, 12×50, 10×55, 9×60), trong đó 881 phút là 81 trận được tham chiếu bên trong phim và 1.619 phút là cảnh riêng của phim. Phút trận **không** cộng thêm. Mở rộng: 501 cảnh riêng phim + 559 cảnh trận = 1.060 cảnh dựng.

## 2. Các phép kiểm cấu trúc (mỗi dòng là một phép kiểm)

| # | Phép kiểm | Kết quả |
|---|---|---|
| 2.1 | Excel: ID phim P01–P50 liên tục, thứ tự dòng = thứ tự số | không lệch |
| 2.2 | Excel: ID trận T01–T81 liên tục, thứ tự dòng = thứ tự số | không lệch |
| 2.3 | Excel: tổng phút phim = 2.500; tổng phút trận = 881; mỗi phim có phút trận < phút phim | không lệch |
| 2.4 | Excel: cột "Trận trong phim" (sheet Phim) ↔ cột "Phim" (sheet Tran_danh), cả thứ tự; "Số trận" = số mã | không lệch |
| 2.5 | Excel: "Phần" của trận = "Phần" của phim chứa trận; sheet Tong_hop (7 phần) khớp số phim/phút/trận/sprite | không lệch |
| 2.6 | `data/films.json`, `data/battles.json` (bản xuất) ↔ Excel, toàn bộ trường | không lệch (bản xuất đang mới) |
| 2.7 | `screenplay/master_matrix.csv` (131 dòng): thứ tự ID, tiêu đề, phút | không lệch; chạy lại `screenplay_matrix.py` không tạo diff |
| 2.8 | `screenplay/director/MASTER_DIRECTOR_MATRIX.csv`: thứ tự, tiêu đề, phút, số battle_refs | không lệch; `screenplay_director.py --check` exit 0 |
| 2.9 | `screenplay/films/Pxx.json` (50): tiêu đề, phút, timeline kết thúc đúng phút×60, mã/thứ tự battle_ref đúng Excel, mỗi battle_ref chiếm đúng phút trận×60, mã cảnh Pxx-Sxx liên tục, hồi 1→2→3 tăng dần | không lệch |
| 2.10 | `screenplay/battles/Txx.json` (81): tiêu đề, phút, phim chứa trận, timeline = phút×60, mã cảnh liên tục, BC theo Excel có trong asset_ids và được ít nhất một cảnh dùng | không lệch |
| 2.11 | `screenplay/director/films|battles/*.json` (131): tiêu đề, duration_ms, battle_ref đúng thứ tự, đúng thời lượng, `timeline_offset_ms` = điểm bắt đầu cảnh | không lệch |
| 2.12 | `battles/Txx_*.json` (engine gốc): film và setting ↔ Excel | không lệch (81/81) |

## 3. Ghi nhận bối cảnh (không đổi ID/phút)

Trong chính Excel, 6 trận dùng mã bối cảnh không có trong cột "Bối cảnh chính" của phim chứa nó:

| Trận | BC trận | Phim | Bối cảnh chính của phim | Ghi chú bản nháp |
|---|---|---|---|---|
| T14 | BC13 | P07 | BC14, BC15, BC16 | — |
| T18 | BC18 | P10 | BC19, BC20 | — |
| T29 | BC40 | P18 | BC31, BC32 | BC40 là Ải Nội Bàng – Lạng Sơn, bản nháp ghi BLOCK sai bối cảnh Quyết Lý |
| T30 | BC27 | P18 | BC31, BC32 | BC27 là Khâm Châu – bến biển, bản nháp ghi BLOCK sai bối cảnh Đông Kênh |
| T47 | BC41 | P29 | BC45, BC40 | — |
| T77 | BC69 | P49 | BC70, BC71 | bản nháp xin variant Gián Khẩu |

Kịch bản ↔ Excel: P03 không dùng BC06 (Thành Luy Lâu) mà đặt cảnh triều Trưng Vương ở BC04 Làng Mê Linh và BC09 Đồng Lãng Bạc; P29 không có cảnh nào dùng BC40. Ngoài ra 20 phim dùng thêm BC ngoài danh sách "Bối cảnh chính" (P03, P04, P07, P10, P11, P13, P15, P21, P24, P26, P28, P29, P32, P34, P37, P39, P41, P42, P45, P49) — đều là mã có sẵn trong thư viện, hợp lệ với validator; Excel chỉ liệt kê bối cảnh chính.

## 4. Ghi nhận khác

- **Engine gốc `battles/`:** 81 file, tổng 8.491 giây ≈ 141,5 phút so với 881 phút Matrix; 81/81 ngắn hơn Matrix (T21 = 52 giây so với 22 phút). Đây là khung demo/kiểm thử, không phải nguồn thời lượng. Trường `preset` của file engine là preset nền (trùng preset của BC, 81/81 khớp), khác ý nghĩa với cột "Preset engine" (kiểu trận) trong Excel — không so trực tiếp.
- **Tiêu đề engine T79:** `T79_ngoc_hoi_1789.json` ghi "Ngọc Hồi 1789", Excel ghi "Ngọc Hồi". Kịch bản theo Excel.
- **Cột "Trạng thái sản xuất" (sheet Phim):** 50/50 "Chưa làm" trong khi 50 bản nháp văn học đã có; Tong_hop đếm "Kịch bản = 0". Cập nhật trạng thái phải sửa Excel rồi chạy `tools/excel_to_json.py` — ngoài phạm vi lượt này.
- **Thứ tự hồi:** P23 — Excel mô tả duyệt binh Đông Bộ Đầu (T36) ở Hồi 3, bản nháp đặt cảnh T36 ở hồi 2 (P23-S08) trước các cảnh hồi 3 theo trật tự S49. P25 — Excel đặt "Thăng Long bỏ trống" ở Hồi 1 nhưng thứ tự mã trận là T39 rồi T40; bản nháp giữ thứ tự mã và trình bày T40 như hồi cố. Cả hai không đổi mã, phút hay thứ tự Txx.

## 5. Lệch nội dung Bible ↔ sử liệu đã ghi trong bản nháp (cần quyết định của chủ dự án)

Bản nháp **không** sửa Excel. Các mục sau giữ nguyên ID và số phút, chỉ chặn hoặc điều chỉnh cách kể:

| Nhóm | Mục | Tóm tắt |
|---|---|---|
| Đối phương / địa điểm / chỉ huy trong Bible khác nguồn | T10 (P06) | Bible: Phạm Tu đánh quân Lương; S12/S13: năm 543 Phạm Tu đánh Lâm Ấp ở Cửu Đức, trước quốc hiệu Vạn Xuân 544 |
| | T24 (P15) | Bible coi là trận ải Chi Lăng (Lạng Sơn) 981; nguồn chỉ cho phép trình bày tranh luận địa danh |
| | T29, T30 (P18) | BC40/BC27 không phải địa điểm Quyết Lý/Đông Kênh |
| | T42 | Bible ghi Phạm Ngũ Lão, chưa có đối chứng tại trận |
| | T45 (P28) | Toàn thư (S49, mục 1285) chép Lý Hằng chết và Thoát Hoan được giấu trong đồ đồng trên đường Vạn Kiếp → Tư Minh, không nhắc sông Cầu; tên/preset "Truy kích sông Cầu" chưa quy được về một trận độc lập |
| | T51 (P32) | Bible gán Phạm Ngũ Lão + Nguyễn Khoái chỉ huy Nội Bàng 1288; Toàn thư (S58) mục 1288 không nhắc Nội Bàng lẫn Phạm Ngũ Lão, chỉ ghi Nguyễn Khoái ở Bạch Đằng |
| | T59 (P38) | Bible gộp nhiều lần lui về Chí Linh 1420–1422 thành một trận |
| | T65 (P41) | Toàn thư (S64) ghi Lê Triện, Lê Khả, Lê Bí quyết chiến ở Ninh Kiều; Bible gán Đinh Lễ (NV144)/Nguyễn Xí (NV143) |
| | T70 (P44) | Trùng sự kiện T69 (Liễu Thăng tử trận); Toàn thư (S64) chép chém Lương Minh khi tiếp viện ải núi Mã Yên nhưng chú thích 1525 ghi trận ấy ở Cần Trạm — Bible gộp Lương Minh vào Mã Yên |
| | T80, T81 (P50) | Danh tính Đô đốc Long còn tranh luận; T81 preset "bridge_collapse" giả định truy kích |
| Thiếu ID nhân vật (không tự tạo) | T14 Dương Sàn; T52 Nguyễn Tông Đỗ, Hồ Xạ; T55 Nguyễn Súy; T60 Lương Nhữ Hốt, Nguyễn Suất Anh; T61 Cầm Bành; P43 Kim Dận, Lý Nhậm | |
| Tài sản sai niên đại | T34, T35 (K16 chữ 元 trước 1271, K15 họa tiết Sát Thát 1258); P05 (K03 cờ chữ Trưng năm 248); P09 (K10 cờ chữ Ngô cho họ Khúc) | |
| Khung engine trái kết cục | T02, T05, T06, T08 (lệnh rút/bỏ chạy sai phe), T19, T26, T36, T63, T76, T81 (preset không hợp nội dung) | |
| Mục Bible là chuyển đoạn, không phải trận độc lập | T04, T20, T36, T47, T48, T49 | |
| Niên đại / dị bản cần chú thích | T13, T17, T52 (Bính Tuất 1406 âm lịch → đầu 1407 dương lịch), T58, P08 (chuyện cống vải cho Dương Quý Phi không hợp niên đại) | |

Danh sách đầy đủ, nguyên văn: trường `issues` của từng `screenplay/battles/Txx.json`, `screenplay/films/Pxx.json`, và cột `issues` của `docs/production/MANIFEST.csv`. Các sửa văn bản trong lượt này ghi ở `docs/production/SCREENPLAY_FIXES.md`.

## 6. Manifest sản xuất

`docs/production/MANIFEST.csv` — 50 dòng, sinh bởi `tools/production_manifest.py`:

- `film_id, title, order, matrix_minutes, battle_refs` lấy nguyên Excel; `battle_refs` dạng `T21:22;…`.
- `scene_count` = cảnh riêng của Pxx + toàn bộ cảnh của các Txx tham chiếu (đơn vị dựng/checkpoint).
- `screenplay_status` = trạng thái Pxx.json; `issues` = `MATRIX:` (lệch cấu trúc nếu có) `|| TRẬN:` (trạng thái từng Txx) `|| KỊCH BẢN:` (issues của Pxx).
- `mp4_minutes, export_path, qa_status, next_step` để trống cho khâu sản xuất; chạy lại công cụ **giữ nguyên** giá trị đã điền và giữ các đoạn `issues` bắt đầu bằng `PROD:`.
- `--check` không ghi, exit 1 nếu file cũ; exit 3 nếu Excel sai cấu trúc (thứ tự ID hoặc tổng ≠ 2.500).
