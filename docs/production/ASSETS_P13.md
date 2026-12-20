# Tài sản cho pilot P13 – Ngô Quyền III, Bạch Đằng 938 (kèm trận T21)

Cập nhật: 2026-12-20. Nguồn danh sách: `docs/production/ASSET_GAP.csv` (dòng `film_id = P13`, gồm cả cảnh T21),
tạo bằng `nice -n 10 python3 tools/asset_inventory.py`. Kết quả: **31/31 tài sản hình cần cho P13 + T21 đã có
và qua kiểm tra dựng thử; 0 thiếu.** Âm thanh xem mục 6.

Mọi tài sản mới đều **vẽ bằng code trong repo** (Python stdlib + cairo, theo nét cắt giấy của `engine/rig.py`),
không dùng ảnh ngoài, không gọi API (chi phí Claude API cho việc này: **0 USD**; `bible/api_spend.json` trước và sau
đều là 146,2825).

## 1. Bảng trạng thái

| Mã | Loại | Tên | Cảnh cần | Trạng thái |
|---|---|---|---|---|
| NV053 | nhân vật | Lưu Cung | P13 (asset_ids) | có, đạt |
| NV054 | nhân vật | Ngô Quyền | P13-S03, S08, S09; T21-S04, S10 | có, đạt |
| NV055 | nhân vật | Dương hậu | P13-S03, S09 | có, đạt — **đã sửa màu áo về "áo lam nhạt" #5499C7 theo Excel** |
| NV056 | nhân vật | Lưu Hoằng Tháo | P13 (asset_ids) | có, đạt |
| NV057 | nhân vật | Lão ngư Bạch Đằng | P13-S02, S07; T21-S02, S04, S08, S11 | có, đạt — **hư cấu** |
| NV058 | nhân vật | Trinh sát Bạch Đằng | P13-S02, S07; T21-S02, S06, S08, S11 | có, đạt — **hư cấu**; Excel ghi phim gốc P12 |
| QC01 | vai quần chúng | Quân lính theo kit | T21-S06, S10 | **mới (mã tạm)** |
| K10 / K11 | kit | Quân Ngô / quân Nam Hán | T21 | có — **ước lệ** (kịch bản) |
| K28 | kit | Dân Việt, văn quan | P13 | có |
| BC21 | bối cảnh | Bờ sông Bạch Đằng, bãi cọc | P13-S02, S07 | có, đạt — **thêm `variant="lau"`** |
| BC22 | bối cảnh | Cửa sông Bạch Đằng | P13-S01, S03–S06; T21-S01…S16 | có, đạt — **thêm `variant="calm"`, `"lang"`**; ước lệ |
| BC23 | bối cảnh | Cổ Loa thời Ngô | P13-S08–S11 | có, đạt — **thêm `variant="noi_that"`**; minh họa |
| CV15 | phương tiện | Thuyền nhẹ Việt | P13, T21 | có, đạt (engine cũng dùng làm thuyền nhẹ Nam Hán) |
| CV16 | phương tiện | Thuyền độc mộc | P13-S01, S07 (thuyền dân xa) | có, đạt — Excel ghi phim gốc P07 |
| CV17 | phương tiện | Lâu thuyền phương Bắc | P13-S02, T21-S09 | có, đạt |
| V07, V25, V38 | vũ khí/đạo cụ | Cung tre, cọc gỗ bịt sắt, cờ lệnh | T21, P13 | có, đạt |
| V27 | đạo cụ | Lũy đất | P13-S08 | có, đạt — xem ghi chú niên đại |
| DC01 | đạo cụ | Bát nước gốm | P13-S01, S02, S07, S09; T21-S04, S10 | **mới (mã tạm)** |
| DC02 | đạo cụ | Giỏ tre đan hai quai | P13-S02, S07; T21-S02, S06, S08, S11, S14 | **mới (mã tạm)** |
| DC03 | đạo cụ | Mái chèo gỗ | P13-S06 | **mới (mã tạm)** |
| DC04 | đạo cụ | Tay nải / khăn vải | P13-S02, S06, S07; T21-S02 | **mới (mã tạm)** |
| DC05 | đạo cụ | Văn thư để trắng | P13-S03, S09 | **mới (mã tạm)** |
| DC06 | đạo cụ | Hốt / thẻ quan để trắng | P13-S08 | **mới (mã tạm)** |
| DC07 | đạo cụ | Đèn dầu đĩa gốm | P13-S09 | **mới (mã tạm)** |
| DC08 | đạo cụ | Lưới đánh cá | P13-S07 | **mới (mã tạm)** |
| MAP_P13 | bản đồ | Cửa sông ước lệ; khái quát thế kỷ X | P13-S04, S10 | **mới (mã tạm)** |
| MAP_T21 | bản đồ | Bản đồ trận của engine | T21-S05, S07, S09, S12 | có trong `battles/T21_bach_dang_938.json` — xem mục 5 |
| GFX_TL_P13 | đồ họa | Trục năm | P13-S01, S03, S10, S11 | **mới (mã tạm)** |

Mã tạm (DC01–DC08, QC01, MAP_P13, GFX_TL_P13) ghi ở `engine/assets/provisional.json`. Chủ dự án cần cấp mã chính
thức trong `bible/Su_Viet_2D_Series_Bible.xlsx`, chạy `tools/excel_to_json.py`, rồi đổi tên file.

## 2. Tài sản mới và cách kiểm

Kiểm bằng: (a) hàm dựng bảng xem trước của `tools/asset_check.py` (`claude_build_assets.preview`; chính
`asset_check.py preview` chỉ nhận mã có trong Excel nên mã tạm được chạy qua cùng hàm này); (b) bảng xem trước lớn
nhiều trạng thái/biến thể, đã mở xem từng ảnh; (c) đo thời gian một lần vẽ (giới hạn 50 ms).

| Mã | File | Cách dùng | Xem trước (`out/asset_previews/`) | ms/lần vẽ |
|---|---|---|---|---:|
| DC01 | `engine/assets/props/DC01.py` | `state=normal\|broken`; idle gợn nước | `DC01_big.png`, `DC01.png` | 0,1 |
| DC02 | `engine/assets/props/DC02.py` | `quai_moi=True` (quai tre mới nối); broken = quai đứt | `DC02_big.png`, `DC02.png` | 0,6 |
| DC03 | `engine/assets/props/DC03.py` | gốc ở tay cầm; walk/run = nhịp chèo; `wet=True` nhỏ giọt | `DC03_big.png` | 0,1 |
| DC04 | `engine/assets/props/DC04.py` | `form="tay_nai"\|"khan"`, `uot=True`, `color="#hex"` | `DC04_big.png` | 0,1 |
| DC05 | `engine/assets/props/DC05.py` | `form="so"\|"so_mo"\|"cuon"`; **không chữ** | `DC05_big.png` | <0,1 |
| DC06 | `engine/assets/props/DC06.py` | `form="hot"\|"the"`; **không chữ**, hình dáng ước lệ | `DC06_big.png` | <0,1 |
| DC07 | `engine/assets/props/DC07.py` | lửa chập chờn theo `ph`; `glow=False` tắt quầng | `DC07_big.png` | 0,1 |
| DC08 | `engine/assets/props/DC08.py` | `form="phoi"` (vắt sào) \| `"dong"`; broken = rách | `DC08_big.png`, `DC08.png` | 2,6 |
| QC01 | `engine/assets/characters/QC01.py` | `unit=spear\|archer\|flag\|halberd\|sword_shield\|civilian\|general`, `variant=0..5`; bust có 7 biểu cảm, 7 khẩu hình | `QC01_K10.png`, `QC01_K11.png`, `QC01_variants.png` | 1,3–1,5 |
| MAP_P13 | `engine/assets/maps/MAP_P13.py` | `draw(ctx,W,H,t,preset="cua_song"\|"thoi_ky",a)`; hoặc `spec(preset)` cho `hud.tactical_map` | `MAP_P13_cua_song.png`, `MAP_P13_thoi_ky.png`, `*_doc.png` (9:16), `*_hudspec.png` | 13–22 (1080p) |
| GFX_TL_P13 | `engine/assets/graphics/GFX_TL_P13.py` | `draw(ctx,W,H,t,preset="S03"\|"S10"\|"S11",a)` hoặc `events=[("938","Bạch Đằng")]` | `GFX_TL_P13_S03.png`, `_S10.png`, `_S11.png`, `*_phone.png`, `GFX_TL_P13_S10_anim.png` | 9–16 (1080p) |

Ghi chú riêng:
- QC01 bỏ chữ trên cờ khi gọi `rig.draw_human` (máy dựng không có font "Noto Serif CJK SC" nên rig in chữ
  "NOGLYPH"); cờ quần chúng để trơn.
- MAP_P13 lưu nền giấy cũ trong bộ nhớ theo cỡ khung (lần vẽ đầu ~60 ms, các lần sau 13–22 ms ở 1920×1080);
  khung hẹp hơn 3:2 thì đặt bản đồ 16:9 vào giữa.
- GFX_TL_P13: dải băng ở 10–50% chiều cao (chừa chỗ phụ đề), mốc cách đều có vạch ngắt trục "//", hiện dần theo `t`;
  cỡ chữ đã kiểm ở khung thu nhỏ 640×360.

## 3. Biến thể bối cảnh (không đổi hình mặc định)

Ba file bối cảnh chỉ được **thêm** tham số tùy chọn; gọi không có tham số mới thì hình như cũ. Đã kiểm bằng dấu
vân tay SHA-1 của 200 khung mặc định (BC21/BC22/BC23 × 5 giờ × 5 lớp × 2 vị trí camera, BC22 thêm `cinematic=True`):
**200/200 giống hệt trước khi sửa.**

| Bối cảnh | Tham số | Hình | Xem trước | ms/lần vẽ (1280×720) |
|---|---|---|---|---:|
| BC21 | `variant="lau"` | bờ bãi lau, không cọc/bóng cọc, khóm lau bông trắng, bờ đất khô, giữa khung trống | `BC21_lau.png` (so với `BC21_none.png`) | ~30 |
| BC22 | `variant="calm"` | sông rộng yên, núi đá vôi, không cọc, không cờ, không chòi | `BC22_calm.png` | ~31 |
| BC22 | `variant="lang"` | như calm + làng ven sông ước lệ (nhà sàn mái lá, bụi tre, cầu gỗ), tiền cảnh tre và hiên mái lá | `BC22_lang.png` | ~34–41 |
| BC23 | `variant="noi_that"`, `den=True\|False\|None` | nội thất nhà gỗ ước lệ: vách khung gỗ, cửa sổ song gỗ có mành tre, cửa lớn mở ra sân và lũy, chiếu và án thư thấp bên trái, vệt nắng theo giờ; `den` bật đèn dầu + quầng ấm (None: tự bật lúc dusk/night) | `BC23_noi_that.png` | ~12 |

`engine/film_stage.py` đang gọi `mod.draw(ctx, W, H, t=, cam_x=, layer=, tod=)`; muốn dùng biến thể chỉ cần thêm
`variant=...` (và `den=` cho BC23). Gợi ý theo cảnh (người dựng phim quyết):

| Cảnh | Bối cảnh | Gợi ý |
|---|---|---|
| P13-S01 | BC22 | `variant="lang"` (thuyền dân xa, gương mặt người dân) |
| P13-S03, S04, S06 | BC22 | `variant="calm"` (không diễn vị trí cọc; S06 "hình sông trống") |
| P13-S05 / T21 | BC22 | mặc định hoặc `cinematic=True` như engine trận |
| P13-S02, S07 | BC21 | `variant="lau"` (beats "nắng qua lau", "mặt đất khô ráo") |
| P13-S08, S10 | BC23 | mặc định (ngoài thành) |
| P13-S09 | BC23 | `variant="noi_that", den=True` ("đèn trong phòng nhẹ") |
| P13-S11 | BC23 → nên cân nhắc BC24 | beat "Núi và đồng tượng trưng cho Hoa Lư": BC24 "Kinh đô Hoa Lư" đã có sẵn (việc của người viết kịch bản) |

Bộ đạo cụ dựng sẵn trong `engine/film_props.py` (bowl/cloth/oar/basket/scroll) có thể thay bằng module DC để thống
nhất nét vẽ: bowl→DC01, basket→DC02, oar→DC03, cloth→DC04, scroll→DC05/DC06, thêm DC07 (đèn), DC08 (lưới).

## 4. Ghi chú niên đại và ước lệ

- **BC22, K10, K11 chỉ là ước lệ** (theo issues của kịch bản P13): không phục dựng chính xác thuyền, quân phục,
  mũ, khiên thế kỷ X; không suy diễn thêm. Biến thể "lang" của BC22 là làng ven sông minh họa, không phải một làng
  cụ thể năm 938.
- **BC23 là Cổ Loa minh họa**, không khẳng định kiến trúc nguyên trạng; biến thể nội thất cũng là nhà gỗ ước lệ.
  Tiền cảnh mặc định của BC23 có trống đồng và chum: hiện vật kiểu Đông Sơn đặt trong cảnh 939 là ước lệ.
- **DC05/DC06 để trắng, không chữ** (kịch bản cấm văn bản/chiếu thư giả). DC06 (hốt/thẻ) là hình dáng ước lệ.
- **DC08**: chì lưới đất nung là loại hiện vật gặp ở nhiều di chỉ miền Bắc; tấm lưới vẽ minh họa, không theo
  hiện vật cụ thể.
- **NV057, NV058 hư cấu** (nhân vật đại diện sáng tác), không phải nhân chứng đã xác minh.
- **MAP_P13 "cua_song"**: ký hiệu bãi cọc ghi rõ "ước lệ", không tọa độ, không mũi tên, không quân số; không gắn với
  khu bãi cọc khảo cổ 1288. **"thoi_ky"**: không ranh giới hiện đại; bờ biển vẽ theo địa hình ngày nay (chú thích
  ngay trên bản đồ) vì bờ biển thế kỷ X, nhất là vùng châu thổ, khác.
- **GFX_TL_P13** chỉ ghi năm + nhãn trung tính có trong kịch bản/chính sử: S03 (931 Dương Đình Nghệ làm Tiết độ sứ;
  937 Dương Đình Nghệ bị giết; 938 Trận Bạch Đằng), S10 (40 Hai Bà Trưng; 544 Vạn Xuân; 905 Khúc Thừa Dụ;
  931 Dương Đình Nghệ; 938 Bạch Đằng; 939 Cổ Loa; dải "Bắc thuộc kéo dài, có những lần gián đoạn"), S11 (939 Ngô
  Quyền xưng vương; 944 Ngô Quyền mất; 968 Đinh Bộ Lĩnh – Đại Cồ Việt; 979 Đinh Tiên Hoàng mất). Không ghi cách
  Lưu Hoằng Tháo chết.
- **V27 "Lũy đất"**: Excel ghi thời kỳ "1077" nên công cụ cảnh báo "SAI NIÊN ĐẠI?". Ở P13-S08 "đồi lũy" là lũy Cổ
  Loa đã vẽ trong BC23, không cần V27. Đề nghị chủ dự án mở rộng cột thời kỳ của V27 trong Excel (lũy đất dùng ở
  nhiều thời kỳ).
- **CV15 "Thuyền nhẹ Việt"** đang được engine dùng cho cả thuyền nhẹ Nam Hán (chỉ có một tài sản `boat_light`);
  phân biệt phe chủ yếu bằng màu kit.

## 5. Việc còn mở (ngoài phạm vi file được sửa)

1. **Mã Excel cho mã tạm** DC01–DC08, QC01, MAP_P13, GFX_TL_P13 — cần chủ dự án.
2. **Font chữ trên cờ**: `engine/rig.py` vẽ `chu_tren_co` bằng "Noto Serif CJK SC", máy dựng không có font này nên
   cờ K10 ("吳") và K11 ("南漢") hiện chữ "NOGLYPH" trong các cảnh trận T21 (nhóm cờ). Cách sửa: cài font CJK miễn
   phí (Noto CJK, giấy phép OFL) hoặc bỏ chữ khi thiếu glyph. QC01 đã tự tránh.
3. **Bản đồ trận T21 của engine** (`battles/T21_bach_dang_938.json`) có nhãn "Bãi cọc ngầm" và mũi tên; kịch bản P13
   dặn không tái hiện dàn trận chi tiết. Người ráp trận nên đối chiếu, hoặc dùng `MAP_P13` preset "cua_song".
4. **NV055** đã sửa màu áo; chạy lại `tools/asset_check.py done NV055 ...` nếu cần ghi điểm mới vào tiến độ
   (việc này ghi `bible/assets_progress.json`, không làm ở đây).

## 6. Âm thanh cho P13 + T21 (theo `audio_direction`/`audio_layers`)

| Có sẵn trong `engine/audio.py` | Gần đúng | Chưa có |
|---|---|---|
| gió (wind), nước (water), nhạc nền ngũ cung (pentatonic_pad), trống (s_drum), binh khí (s_clash), va đập (s_thud), lặng nhạc | lá xào xạc (lọc nhiễu), đàn dây (pad, chưa có giai điệu), sáo chủ đề (chưa có giai điệu viết sẵn), mái chèo (splash nhỏ lặp), trống lễ/trống đồng (s_drum trầm) | chim, bát/gốm, bút/giấy, tre/đan giỏ, vải |

Thiếu âm nào thì viết synth CPU mới hoặc dùng mẫu CC0 có ghi nguồn; không gọi API.
