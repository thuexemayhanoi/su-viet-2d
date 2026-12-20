# Sửa kịch bản trước sản xuất — P13/T21 (pilot) và 14 trận REVISION_REQUIRED

Ngày làm: 20/12/2026. Nhánh: `claude/exciting-faraday-oofhm1`. Chưa commit.

Phạm vi: chỉ sửa chữ trong `screenplay/battles/Txx.json` và `screenplay/films/Pxx.json`
(lời thoại, nhãn, `beats`, `historical_limits`, `pronunciation`, `issues`). Không đổi ID, mã cảnh,
mốc giờ, số phút, `status`, điểm `qa`; không sửa Excel, `data/*.json`, tài sản hay engine.
Mọi câu mới đều phải đếm được ≤ 3,25 từ/giây trên đúng khung giờ cũ.

Quy tắc đã giữ: không bịa nguồn, số liệu, lời nguyên văn hay địa danh; chi tiết truyền thuyết có chữ
"truyền thuyết" trong lời MC; không máu me; không biến sự kiện không giao chiến thành trận đánh.

## 1. Nguồn đã đối chiếu trong lượt này

Không thêm mã nguồn mới: mọi URL dưới đây đã có trong `screenplay/sources.json`. Truy cập lại ngày 20/12/2026.

| Mã | Văn bản | Dùng cho | Điều đã đối chiếu |
|---|---|---|---|
| S14 | Toàn thư, Tập II, Cuốn thứ năm, Đời Nam Bắc phân tranh (vi.wikisource.org) | T21, P13 | Năm 938: Kiểu Công Tiễn cầu Nam Hán; Lưu Cung sai Hoằng Tháo theo đường Bạch Đằng, tự đóng ở Hải Môn; Tiêu Ích can; Ngô Quyền đã giết Công Tiễn; lời Ngô Quyền với các tướng; cọc lớn vót nhọn bịt sắt cắm ngầm ở cửa biển; thuyền nhẹ khiêu chiến lúc triều lên, giả thua; triều xuống, cọc nhô, thuyền mắc cọc; "chết đuối quá nửa"; bắt và giết Hoằng Tháo (chú thích: Cương mục chép chết đuối); vua Hán thu quân về |
| S49 | Toàn thư, chương 19 (thuvien.vnthuquan.net) | T45 | Mục 1285: Hưng Đạo Vương đánh Thoát Hoan và Lý Hằng ở Vạn Kiếp; Lý Hằng hộ vệ Thoát Hoan chạy về Tư Minh, trúng tên rồi chết; Lý Quán giấu Thoát Hoan trong một đồ đồng chạy về Bắc, bị Hưng Vũ Vương đuổi kịp ở Tư Minh. Không có chữ "sông Cầu" |
| S58 | Toàn thư, chương 20 (thuvien.vnthuquan.net) | T51 | Mục 1288 không có "Nội Bàng" (chỉ chú thích 833: ải Nội Bàng là bản doanh Hưng Đạo Vương ở lần trước) và không có Phạm Ngũ Lão (tên ông xuất hiện ở mục 1290); Nguyễn Khoái ở Bạch Đằng bắt Áo Lỗ Xích (chú thích 899: thực ra Áo Lỗ Xích thoát); Thoát Hoan trốn về Tư Minh (chú thích 902: theo đường bộ, đã thoát) |
| S64 | Toàn thư, chương 26 (thuvien.vnthuquan.net) | T65, T70, T59 | Ninh Kiều: "bọn Lê Triện, Lê Khả, Lê Bí dốc sức quyết chiến"; Mã Yên: chém Liễu Thăng ở núi Mã Yên, chém Lương Minh khi tiếp viện "ải núi Mã Yên", chú thích 1525 ghi trận này ở Cần Trạm; núi Chí Linh là nơi Lê Lợi nương náu (mục 1418) |
| S12, S13 | Toàn thư Đời Tiền Lý; Việt Nam sử lược (vi.wikisource.org) | T10 | Năm 543 vua Lâm Ấp cướp Nhật Nam, Phạm Tu đánh phá ở Cửu Đức |
| S89 | Lương thư, quyển 3 (zh.wikisource.org) | T10, P06 | "林邑王破德州…范脩又破林邑王於九德": cụm "Đức Châu" trong P06-S07 có căn cứ, không sửa |

## 2. Thay đổi đã làm

### 2.1. T21 Bạch Đằng 938 (trận của pilot P13) — vẫn `DRAFT_REVIEW`

- `T21-S05` lời MC @365: kể theo Toàn thư Lưu Cung sai Hoằng Tháo theo đường Bạch Đằng, tự đóng ở Hải Môn; Tiêu Ích can không được nghe; Ngô Quyền đã giết Kiều Công Tiễn nên quân Nam Hán mất nội ứng. Beat 4: mũi tên thủy quân từ biển vào cửa sông, Hải Môn chỉ là nhãn chữ.
- `T21-S07` lời MC @545: lời Ngô Quyền với các tướng và kế cọc theo Toàn thư (cọc lớn vót nhọn bịt sắt, cắm ngầm ở cửa biển); nói rõ sử không ghi vị trí, số lượng cọc; bãi cọc khảo cổ Cao Quỳ gắn với năm 1288, không phải 938 (S59). Beats và `audio_direction` đổi theo: Ngô Quyền bên sơ đồ vẽ tay, cận tay vót cọc, ký hiệu cọc không tọa độ, nước triều phủ ký hiệu.
- `T21-S09` lời MC @725: diễn biến theo Toàn thư (nhử lúc triều lên, triều rút cọc nhô, thuyền mắc cọc, "sử chép quân Nam Hán chết đuối quá nửa", Hoằng Tháo bị bắt và giết, Cương mục chép chết đuối, vua Nam Hán rút quân). Hình: khung rộng thuyền nghiêng, mắc cọc, không cận thương tích.
- `sources` thêm S59; viết lại `historical_limits`; `pronunciation` thêm Lưu Cung, Hải Môn, Tiêu Ích, Cương mục, Cao Quỳ, năm 1288 đọc thành chữ; thêm một mục `issues` ghi lần sửa. Giữ ba issue cũ (adapter 52 giây ↔ 22 phút, v.v.).

### 2.2. P13 Ngô Quyền III – Bạch Đằng 938 (pilot) — vẫn `DRAFT_REVIEW`

- `P13-S01` @58: lời mở gọn hơn, bớt câu giải thích kỹ thuật.
- `P13-S04` @771: Toàn thư chép kế cọc, nhử lúc triều lên, đánh khi triều xuống; nói rõ bản đồ là sơ đồ ước lệ. Beat 2: sơ đồ cửa sông có nhãn Bạch Đằng, biển và ký hiệu cọc, không tọa độ.
- `P13-S06` @2295: kế của Nam Hán đổ vỡ, vua Nam Hán ở Hải Môn rút quân; không dựng lại cái chết hay số thương vong.
- Viết lại `historical_limits`; `pronunciation` thêm Hải Môn, Cương mục; `issues` còn 3 mục (bỏ ý "không tái dựng dàn trận chi tiết" vì nay kể theo Toàn thư bằng sơ đồ ước lệ).

### 2.3. T51 Phục kích Nội Bàng 1288 — vẫn `REVISION_REQUIRED`

- `T51-S03` lời MC @290: các mục năm 1288 của Toàn thư không nhắc Nội Bàng và Phạm Ngũ Lão, nên phim không dựng hai tướng cùng chỉ huy ở đây.
- `T51-S04` lời MC @375: Toàn thư chép Thoát Hoan dẫn quân trốn về Tư Minh; chú thích bản dịch cho biết ông theo đường bộ và đã thoát.
- Viết lại `historical_limits`; `pronunciation` thêm Tư Minh; `issues` thêm 2 mục (một mục ghi lần sửa, một mục ghi phần còn chặn).

### 2.4. T45 Truy kích sông Cầu — vẫn `REVISION_REQUIRED`

- `T45-S03` lời MC @255: theo Toàn thư mục 1285, trận cuối ở Vạn Kiếp; Lý Hằng hộ vệ Thoát Hoan về Tư Minh, trúng tên và chết trên đường rút; sử chép Thoát Hoan được giấu trong một đồ đồng. Chỉ kể bằng lời, không dựng thành cảnh.
- `T45-S03` lời MC @288: sử không ghi khúc sông Cầu nào, nên "Truy kích sông Cầu" là tên chương của phim, không phải địa điểm đã xác định.
- Viết lại `historical_limits`; `pronunciation` thêm Tư Minh; `issues` thêm 2 mục (một mục ghi lần sửa, một mục ghi phần còn chặn).

### 2.5. T70 Núi Mã Yên — vẫn `REVISION_REQUIRED`

- `T70-S02` là cảnh `tradition` nhưng lời MC chỉ dùng chữ "truyền tích". Đã sửa @135 ("một truyền thuyết, người dân quen gọi là truyền tích…") và @164 ("Truyền thuyết ấy…") theo CLAUDE.md; beat 2 đổi thành nhãn "truyền thuyết". Thêm một mục `issues`.

### 2.6. Tệp sinh lại bằng công cụ (không sửa tay)

`screenplay/master_matrix.csv`, `screenplay/QA_INVENTORY.csv`, `screenplay/director/MASTER_DIRECTOR_MATRIX.csv`,
`screenplay/director/SUMMARY.json`, `screenplay/director/battles/{T21,T45,T51,T70}.json`,
`screenplay/director/films/{P13,P28,P32,P44}.json`, `docs/production/MANIFEST.csv`.

## 3. Bảng 16 mục

"Đã sửa chữ" nghĩa là phần lời có thể sửa bằng nguồn thì đã sửa. Không mục nào được nâng `status`:
chưa có review độc lập (`--merge-gate` vẫn BLOCKED, 0/131 review), và tự chấm lại điểm `qa` là tự duyệt bài của mình.

| Mục | Kết quả | Lý do còn chặn / cần ai quyết |
|---|---|---|
| P13 | Đã sửa chữ, `DRAFT_REVIEW` | Cần review độc lập. Năm lời MC báo phần sáng tác (S02 @336, S03 @580, S07 @2605, S08 @2851, S09 @3077) là chủ ý của bản nháp; có nên thay bằng thẻ chữ hay không thì quyết khi duyệt nhịp pilot |
| T21 | Đã sửa chữ, `DRAFT_REVIEW` | Cần adapter: demo engine 52 giây so với 22 phút văn học; cần review độc lập |
| T51 | Đã sửa chữ | Excel `Tran_danh` T51 gán NV098 Phạm Ngũ Lão và NV101 Nguyễn Khoái làm tướng (`tuong_A_*`), nên engine sẽ dựng họ chỉ huy tại Nội Bàng, trong khi Toàn thư không ghi. Chủ dự án cần quyết trong Excel; history 7,5 |
| T45 | Đã sửa chữ | Tên trận và preset truy kích trong Bible đặt một trận độc lập ở sông Cầu, sử liệu đã kiểm không xác nhận. Chủ dự án cần quyết tên hoặc chức năng; history 7,5 |
| T70 | Đã sửa nhãn truyền thuyết | Trùng sự kiện với T69; preset trận độc lập trong Bible. Chủ dự án quyết chức năng (đoạn tưởng niệm) |
| T10 | Kiểm, không cần sửa chữ (lời đã đúng S12/S13/S89) | Excel ghi đối phương là "Lương", phải đổi thành Lâm Ấp; thiếu kit Lâm Ấp và bối cảnh Cửu Đức (BC14 chỉ là lớp trung tính) |
| T14 | Kiểm, không sửa | Thiếu NV cho Dương Sàn (không tự tạo ID); preset công thành cần đổi thành chuyển quyền; chưa có adapter lời thoại |
| T24 | Kiểm, không sửa | Tên "Chi Lăng 981" và BC26 còn tranh luận (S32 với S33/S34); có nguy cơ lặp với T23. Chủ dự án quyết sau khi nghiên cứu |
| T29 | Kiểm, không sửa | Excel gán BC40 (Ải Nội Bàng – Lạng Sơn) cho Quyết Lý; cần mã bối cảnh đúng |
| T30 | Kiểm, không sửa | Excel gán BC27 (Khâm Châu – bến biển) cho Đông Kênh; cần mã bối cảnh đúng |
| T34 | Kiểm, không sửa | K16 có chữ 元 (nhà Nguyên lập năm 1271), K15 có họa tiết Sát Thát; phải tắt khi dựng năm 1258. Cần sửa tài sản hoặc adapter, không thuộc phần chữ |
| T35 | Kiểm, không sửa | Cùng vấn đề K16/K15 với T34; cần adapter cảnh đời sống |
| T59 | Kiểm, không sửa | Bible gộp nhiều nơi (1418–1422) thành "trận trên núi Chí Linh"; lời đã kể theo chặng tổng hợp. Cần quyết chức năng và adapter montage |
| T65 | Kiểm, lời đã đúng S64 | Excel gán Đinh Lễ (NV144) và Nguyễn Xí (NV143), còn Toàn thư ghi Lê Triện, Lê Khả, Lê Bí. Cần sửa Excel và NV |
| T80 | Kiểm, không sửa | Danh tính Đô đốc Long (Đặng Tiến Đông hay Đặng Văn Long) còn tranh luận; cần chuyên gia duyệt NV172. Cảnh `tradition` T80-S06 nói về ký ức tưởng niệm, không có chi tiết truyền thuyết |
| T81 | Kiểm, không sửa | Preset `bridge_collapse` giả định truy kích, còn S77 (văn học) kể hậu quả rút lui; cần đổi chức năng trong Bible hoặc engine |

## 4. Ngoài phạm vi, chuyển cho người làm tiếp

Có 16 cảnh `tradition` khác mà lời MC chưa có chữ "truyền thuyết" (chỉ dùng "truyện kể", "ký ức dân gian", "tích truyện"…).
Chưa sửa vì nằm ngoài 16 mục được giao:
T01-S06, T02-S07, T02-S08, T07-S04, T08-S08, T74-S03, P01-S07 (không có lời MC), P01-S12 (không có lời MC),
P03-S04, P04-S08, P05-S03, P05-S08, P08-S12, P23-S04, P27-S02, P37-S11.

## 5. Lệnh kiểm và kết quả (chạy sau lần sửa cuối)

| Lệnh | Mã thoát | Ghi chú |
|---|---|---|
| `python tools/screenplay_matrix.py` | 0 | Trận: 81 mục, 881 phút, DRAFT_REVIEW 67 / REVISION_REQUIRED 14. Phim: 50 mục, 2.500 phút, REVISION_REQUIRED 46 / DRAFT_REVIEW 4 |
| `python tools/screenplay_director.py` | 0 | Sinh lại plan đạo diễn |
| `python tools/screenplay_director.py --check` | 0 | |
| `python tools/screenplay_director.py --merge-gate` | 2 | Đúng dự kiến: BLOCKED vì chưa có review độc lập |
| `python tools/screenplay_inventory.py --write screenplay/QA_INVENTORY.csv` | 0 | |
| `python -m unittest discover -s tests -v` | 0 | 30 test OK |
| `python tools/production_manifest.py` / `--check` / `--diff` | 0 / 0 / 0 | 50 phim, 2.500 phút, 1.060 cảnh mở rộng, 0 lệch cấu trúc, 10 ghi nhận |
