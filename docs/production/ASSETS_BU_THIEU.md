# Bù tài sản còn thiếu (không tính bản đồ) cho 50 phim

Cập nhật: 2026-12-21. Nguồn danh sách: `docs/production/ASSET_GAP.csv`. Mọi tài sản đều **vẽ bằng code trong repo**
(Python + cairo, theo nét cắt giấy của `engine/rig.py`), không dùng ảnh ngoài, không gọi API (chi phí: 0 USD).
Mã mới là **mã tạm**, đã ghi ở `engine/assets/provisional.json` (kèm phim/cảnh cần); chủ dự án cấp mã chính thức
trong Excel rồi đổi tên file.

Sau đợt này, chạy thử `asset_inventory` (không ghi file) trên cả 50 phim: phần hình chỉ còn thiếu **bản đồ
(MAP_P…, MAP_T…) và đồ họa dòng thời gian (GFX_TL_…)**, ngoài phạm vi đợt này.

## 1. Đạo cụ mới (DC09–DC13)

Chữ ký chung: `draw(ctx, kit=None, anim="idle", ph=0.0, state="normal", **kw)`; `state="broken"` có ở mọi món.

| Mã | Món | Tham số (kwargs) | Phim cần |
|---|---|---|---|
| DC09 | Nội thất: án thư, sập, bàn, ghế, chiếu | `form` an_thu/sap/ban/ghe/chieu/chieu_cuon; `muc` dan/kha/quy (gỗ mộc → sơn then → sơn son viền vàng); `thoi_ky` co/trung/muon (chân thẳng → chân quỳ → chân dạ cá); `do_tren` None/giay/tra/nen (giấy để trắng); `chieu=True` trải chiếu lên sập | 26 phim (P01…P50) |
| DC10 | Bao lương thực | `form` bao/mo/nam/dong; `vat_lieu` coi/gai/vai; `hat` gao/thoc; `n` số bao cho `dong`; broken = rách vãi hạt; walk/run lắc khi khiêng | P02, P03, P17, P27–P30, P34, P38, P39 |
| DC11 | Bia đá (để trơn, **không chữ**) | `dang` tron/nhon/vuong; `de` khoi/rua/dat; `mau` xanh/xam/nau; `cu=True` rêu, sứt; `hoa_van` viền khắc + mây/mặt trời trán bia; broken = gãy ngang | P01 (T01), P22 (T35) |
| DC12 | Đồ gốm | `form` chum/vo/hu/binh/am/nhom; `men` dat/sanh/nau/ngoc/lam; `nap` None/True/False; broken = vỡ thủng, mảnh vỡ | P02, P27 (T43) |
| DC13 | Nến, đèn nến | `form` nen/chan_nen/doi/cum; `vat_lieu` dong/go/gom; `mau_nen` nga/do; `glow`; broken = tắt, khói; `state="burning"` = lửa lớn | P28 (T44), P34 (T54) |

Danh sách cảnh cụ thể: khóa `phim` trong `provisional.json`. **Engine còn thiếu:** `engine/film_props.py` (DC_MAP)
mới nối từ khóa → DC01–DC08; cần thêm từ khóa → DC09–DC13.

## 2. Vai hư cấu (P46–P50)

Chữ ký như nhân vật NV: `draw(ctx, kit, anim, ph, view="full"|"bust", expr, mouth, cam="mac_dinh", gio=None, non=False)`;
anim idle/walk/run/attack/die/dead; expr neutral/angry/determined/sad/shout/smile/fear; mouth X/A/E/I/O/U/F.
`cam` = vật cầm tay (None để tay không), `gio=True` xách giỏ, `non=True` đội nón lá. Dựng chung bằng
`engine/assets/characters/_dan_thuong.py`.

Trong kịch bản, lời các vai này mang `speaker: "Quân lính"` và `cast_role: <mã>`; mã tạm = đúng `cast_role`:

| cast_role → file | Vai | Thời kỳ, trang phục | Cảnh |
|---|---|---|---|
| `P46_CHI` → `characters/P46_CHI.py` | Chị thợ may | TK XVIII Đàng Trong; nữ ~30, búi tóc khăn vấn, áo dài chàm; `cam="vai"` | P46-S02, S04, S07, S09 |
| `P46_EM` → `characters/P46_EM.py` | Em thợ may | thiếu niên ~16, khăn buộc trán, áo cánh nâu; `cam="tui"`; `gioi="nu"` cho bản nữ | P46-S02, S04, S07, S09 |
| `P47_ME` → `characters/P47_ME.py` | Mẹ ở bến | TK XVIII bến Gia Định; nữ trung niên, áo dài nâu sẫm; `cam="nan"`, `gio=True` | P47-S02, S04, S08, S10 |
| `P47_CON` → `characters/P47_CON.py` | Con ở bến | bé trai ~11, để chỏm, quần lửng; `cam="goi"` | P47-S02, S04, S08, S10 |
| `BAC_HA_CHA` → `characters/BAC_HA_CHA.py` | Cha (nhà dân Bắc Hà) | 1788–1789; ~50, khăn vấn, ria râu, áo giao lĩnh nâu; `cam="giay"` (giấy để trắng) | P48-S02, S04, S09, S11; P49-S02, S08; P50-S02, S09, S12 |
| `BAC_HA_CON` → `characters/BAC_HA_CON.py` | Con (nhà dân Bắc Hà) | bé trai ~12, để chỏm, áo cánh chàm; `cam="but"` | như trên |

Giọng vai: `provisional.json` ghi giọng đề xuất theo CAST_TABLE, nhưng binding vẫn **PENDING**; không dùng giọng MC
Ngọc Linh cho vai. **Engine còn thiếu:** `engine/film_scene.py` chỉ dựng Actor cho người nói mã NV###; cần ánh xạ
`cast_role` → `engine/assets/characters/<cast_role>.py`.

## 3. Sửa tài sản không qua kiểm tra

| Mã | Lỗi | Đã sửa |
|---|---|---|
| NV107 Bô lão Diên Hồng | mặt có vòng nét "vân quả dừa", đầu nhỏ, bust quá to chồng nhau; ngã: gậy rời thân, bóng không theo thân nằm; bust không gật theo khẩu hình | Vẽ lại trên `_dan_thuong`: mặt sạch, đầu to hơn, tóc búi bạc, râu dài trắng, áo giao lĩnh theo kit K28, lưng còng, chống gậy; ngã: gậy đổ dọc thân, bóng kéo dài theo thân nằm; bust gọn, gật theo khẩu hình |
| NV119 Trương Văn Hổ (tướng Nguyên, kit K17) | lông mày vắt qua mũ sắt, mắt và râu quá nhỏ, đầu bust lơ lửng, thân quá to | Mặt mới (mắt to hơn, lông mày ngắn dưới vành mũ, râu cằm rõ, cằm đôi); toàn thân đầu to hơn; bust vẽ lại (cổ ngắn, thân tròn có giáp, đầu gắn liền, gật theo khẩu hình) |
| NV146 Lê Thạch, NV147 Lý Triện (tướng cưỡi ngựa) | người cưỡi lơ lửng, lệch ngựa, cứng; tóc che nửa mặt, mũi mờ, lưỡi lòi, râu nhỏ; giáo xuyên mặt ở bust, thân bust quá to; áo choàng che người; ngã: đè chân ngựa / lơ lửng; ngựa dẹt, bóng phẳng | Dựng chung bằng `_ky_tuong.py`: ngựa có khối và bóng lệch theo hướng sáng, dáng đi/phi, yên cương; người cưỡi ngồi đúng yên, nhún theo nhịp, chân ôm bụng ngựa; mặt dùng `_head` (râu kiểu "tuong" dày, môi tách khỏi râu, mũi có khối); NV146 khăn vấn + đại đao, NV147 nón chóp đồng + giáo + áo choàng ngắn; vũ khí đổi góc theo động tác; bust vũ khí sau vai, thân gọn; ngã: rơi khỏi ngựa xuống đất phía sau, ngựa bước lên, không máu |
| BC69 Đèo Tam Điệp – sông Gián Khẩu | khối tam giác "kim tự tháp" giữa tiền cảnh, đường không nối đèo và sông, bia rối, vẽ 80 ms | Núi tô dải dọc + mặt bóng tam giác; yên núi neo theo tọa độ thế giới; đường dốc ngoằn ngoèo lên yên núi có lũy gỗ; sông rộng hơn, bến đò hai bờ; bia vẽ lại (để trơn); ~20–26 ms/lần vẽ 1280×720 |

Cả 5 mã qua `python3 tools/asset_check.py preview <ID>`. Inventory vẫn ghi "asset_check CHƯA ĐẠT" vì điểm duyệt
cũ trong `bible/assets_progress.json`; cần duyệt lại và chạy `asset_check.py done`.
