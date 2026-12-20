# Kiểm kê tài sản 50 phim (ASSET_GAP)

Tạo tự động bằng `nice -n 10 python tools/asset_inventory.py`. Bảng đầy đủ: `docs/production/ASSET_GAP.csv`. Không sửa tay file này; sửa kịch bản/Excel/tài sản rồi chạy lại.

Cách đọc: *có* = có file `engine/assets/<loại>/<ID>.py` (kit: có trong `data/kits.json` và rig vẽ được mũ/khiên); *đạt* = `bible/assets_progress.json` ghi đạt **và** dựng thử bảng xem trước không lỗi. Đạo cụ thường ngày được nhận diện bằng từ khóa trong beats/beat_timeline/camera/light (và thoại nếu chỉ được nhắc tới), nên có thể có vài dòng thừa/thiếu: coi cột `needed_by_scenes` để kiểm. Mã `DCxx`, `QCxx`, `MAP_…`, `GFX_TL_…` là **mã tạm** (xem `engine/assets/provisional.json`), cần chủ dự án cấp mã chính thức trong Excel.

## Tổng quan

| Chỉ số | Theo dòng (phim × tài sản) | Theo tài sản duy nhất |
|---|---:|---:|
| Cần (không tính âm thanh) | 1173 | 383 |
| Đã có | 1055 | 306 |
| Đã có và đạt kiểm tra | 1046 | 298 |
| Còn thiếu | 118 | 77 |

| Loại | Cần (duy nhất) | Thiếu |
|---|---:|---:|
| nhân vật | 167 | 0 |
| bối cảnh | 73 | 0 |
| bản đồ | 53 | 50 |
| quân phục/kit | 29 | 0 |
| đồ họa | 18 | 16 |
| đạo cụ chưa có mã | 13 | 5 |
| vũ khí/đạo cụ có mã | 12 | 0 |
| con vật | 7 | 0 |
| vai hư cấu chưa chốt | 6 | 6 |
| phương tiện | 4 | 0 |
| vai quần chúng | 1 | 0 |

Tài sản có file nhưng **chưa đạt** kiểm tra (cần sửa trước khi dùng): BC69, NV107, NV119, NV146, NV147.

### Tài sản thiếu xuất hiện ở nhiều phim

| Mã | Tên | Số phim |
|---|---|---:|
| `?noi_that:đồ nội thất (án thư, sập)` | đồ nội thất (án thư, sập) | 26 |
| `?luong:bao lương thực` | bao lương thực | 10 |
| `BAC_HA_CHA` |  | 3 |
| `BAC_HA_CON` |  | 3 |
| `?bia:bia đá` | bia đá | 2 |
| `?gom:đồ gốm (chum, vò, ấm)` | đồ gốm (chum, vò, ấm) | 2 |
| `?nen:nến` | nến | 2 |
| `MAP_P01` | bản đồ | 1 |
| `MAP_P02` | bản đồ | 1 |
| `MAP_T03` | bản đồ | 1 |
| `MAP_T04` | bản đồ | 1 |
| `MAP_P04` | bản đồ | 1 |
| `MAP_T05` | bản đồ | 1 |
| `MAP_P05` | bản đồ | 1 |
| `MAP_T09` | bản đồ | 1 |
| `MAP_T10` | bản đồ | 1 |
| `GFX_TL_P07` | trục năm / dòng thời gian | 1 |
| `MAP_P07` | bản đồ | 1 |
| `GFX_TL_P08` | trục năm / dòng thời gian | 1 |
| `MAP_T16` | bản đồ | 1 |
| `GFX_TL_P09` | trục năm / dòng thời gian | 1 |
| `MAP_T17` | bản đồ | 1 |
| `GFX_TL_P10` | trục năm / dòng thời gian | 1 |
| `MAP_P10` | bản đồ | 1 |
| `MAP_P11` | bản đồ | 1 |

Vai "Quân lính" (không có mã NV) có **631** câu thoại trong các phim/trận → cần vai quần chúng `QC01` dựng theo kit.

### Âm thanh theo `audio_direction` và `audio_layers`

Khả năng của `engine/audio.py` (CPU, không API): **có** = có hàm tổng hợp; **một phần** = gần đúng; **chưa** = cần synth mới hoặc mẫu CC0 có ghi nguồn.

| Mã âm thanh | Khả năng | Số phim | Cách làm / thiếu gì |
|---|---|---:|---|
| `SFX:but` | chưa | 48 | chưa có foley bút/giấy |
| `SFX:vai` | chưa | 42 | chưa có foley vải |
| `SFX:chim` | chưa | 36 | chưa có synth tiếng chim |
| `SFX:bat` | chưa | 33 | chưa có foley gốm/bát |
| `SFX:tre` | chưa | 22 | chưa có foley tre/đan |
| `SFX:hoi_tho` | chưa | 18 | tiếng người không lời: cần thu/TTS vai, không dùng MC |
| `SFX:chieng` | chưa | 17 | chưa có synth kim khí ngân (chiêng, chuông, mõ) |
| `AMB:con_trung` | chưa | 3 | chưa có tiếng côn trùng/đêm |
| `MUS:dan_day` | một phần | 49 | pentatonic_pad (drone dây); chưa có giai điệu đàn |
| `MUS:sao_chu_de` | một phần | 48 | pentatonic_pad có nốt sáo xa; chưa có giai điệu chủ đề viết sẵn |
| `AMB:la` | một phần | 19 | nhiễu lọc (wind) gần đúng; chưa có lá xào xạc riêng |
| `AMB:mua` | một phần | 13 | chỉ có nhiễu lọc (wind) và s_thud/s_cannon trầm; chưa có mưa riêng |
| `SFX:mai_cheo` | một phần | 6 | s_splash nhỏ lặp; chưa có nhịp chèo gỗ |
| `SFX:trong_le` | một phần | 5 | s_drum(big<1) gần đúng; chưa có âm sắc trống đồng |
| `AMB:gio` | có | 50 | wind (lọc thông thấp nhiễu) trong cmd_mix |
| `MUS:nen` | có | 50 | pentatonic_pad |
| `SFX:trong` | có | 46 | s_drum |
| `AMB:nuoc` | có | 45 | lớp nước tự bật khi preset river/sea/swamp; cảnh không phải trận cần gọi riêng |
| `MUS:im` | có | 30 | không đặt nhạc (đã có trong mix) |
| `SFX:buoc` | có | 27 | steps trong cmd_mix |
| `SFX:binh_khi` | có | 17 | s_clash |
| `AMB:dam_dong` | có | 8 | crowd roar trong cmd_mix |
| `AMB:lua` | có | 4 | fire crackle trong cmd_mix |
| `SFX:va_dap` | có | 4 | s_thud |
| `SFX:tu_va` | có | 1 | s_horn |
| `SFX:voi` | có | 1 | s_elephant |
| `SFX:phao` | có | 1 | s_cannon |

## Theo từng phim

### P01 — Nỏ thần Cổ Loa (khoảng 208–179 TCN, 45 phút)

Trận gắn vào phim: T01, T02. Tài sản cần: 31; dùng lại ngay: 20; dùng có điều kiện: 3; mã tạm/engine: 5; có nhưng chưa đạt: 0; thiếu: 3.

- **Dùng lại:** `CV06`, `CV14`, `NV001`, `NV002`, `NV003`, `NV004`, `NV005`, `NV006`, `NV007`, `K01`, `K02`, `K28`, `BC02`, `V01`, `V03`, `V04`, `V07`, `V13`, `V38`, `V39`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `BC01` Thành Cổ Loa (vòng xoắn): kịch bản: Thiếu BC riêng giếng và cảnh hiện đại khảo cổ, dùng BC01/BC03 tượng trưng, không tự tạo ID.
  - `BC03` Bờ biển Mộ Dạ: kịch bản: Thiếu BC riêng giếng và cảnh hiện đại khảo cổ, dùng BC01/BC03 tượng trưng, không tự tạo ID.
  - `V27` Lũy đất: SAI NIÊN ĐẠI? V27 thuộc '1077', phim khoảng 208–179 TCN | engine chưa gắn module V vào sprite (rig tự vẽ vũ khí theo unit); module V dùng cho cận cảnh đạo cụ
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `DC01` (dựng thử 0 ms/lần vẽ), `DC02` (dựng thử 1 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC07` (dựng thử 1 ms/lần vẽ)
- **Thiếu:**
  - `MAP_P01` bản đồ [bản đồ] — cảnh P01-S02. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?bia:bia đá` bia đá [đạo cụ chưa có mã] — cảnh T01-S06. dựng mới bằng code: bia đá; cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P01-S11, T01-S02. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:binh_khi, SFX:buoc, SFX:trong; một phần: AMB:mua, MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:bat, SFX:chieng, SFX:chim, SFX:tre, SFX:vai.

### P02 — Hai Bà Trưng I – Thù nhà nợ nước (năm 34–40, 45 phút)

Trận gắn vào phim: T03. Tài sản cần: 28; dùng lại ngay: 14; dùng có điều kiện: 4; mã tạm/engine: 5; có nhưng chưa đạt: 0; thiếu: 5.

- **Dùng lại:** `CV05`, `NV008`, `NV009`, `NV010`, `NV011`, `NV012`, `K03`, `K04`, `K28`, `BC05`, `BC06`, `CV15`, `V38`, `V39`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `CV01` Voi chiến bọc giáp: dùng ngoài phim gốc (Excel ghi P04, P15, P21, P33, P49); kiểm trang phục/kiến trúc đúng thời kỳ | thân 'elephant' cho kit K03
  - `NV016` Lê Chân: dùng ngoài phim gốc (Excel ghi P03, P04); kiểm trang phục/kiến trúc đúng thời kỳ | có thoại: cần bust + khẩu hình
  - `BC04` Làng Mê Linh: kịch bản: BC04–06 minh họa, không khẳng định kiến trúc thế kỷ I.
  - `CV16` Thuyền độc mộc: dùng ngoài phim gốc (Excel ghi P07); kiểm trang phục/kiến trúc đúng thời kỳ | thuyền dân: CV16 với kit dân thường (K28), không lính
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC02` (dựng thử 1 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `MAP_P02` bản đồ [bản đồ] — cảnh P02-S07. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `MAP_T03` bản đồ [bản đồ] — cảnh T03-S08. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?gom:đồ gốm (chum, vò, ấm)` đồ gốm (chum, vò, ấm) [đạo cụ chưa có mã] — cảnh P02-S01. dựng mới bằng code: đồ gốm (chum, vò, ấm); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
  - `?luong:bao lương thực` bao lương thực [đạo cụ chưa có mã] — cảnh P02-S02, P02-S09, P02-S12. dựng mới bằng code: bao lương thực; cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P02-S05. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:nen, SFX:trong; một phần: MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:bat, SFX:but, SFX:chim, SFX:tre, SFX:vai.

### P03 — Hai Bà Trưng II – Trưng Vương (năm 40–41, 40 phút)

Trận gắn vào phim: T04. Tài sản cần: 27; dùng lại ngay: 15; dùng có điều kiện: 4; mã tạm/engine: 6; có nhưng chưa đạt: 0; thiếu: 2.

- **Dùng lại:** `CV05`, `NV008`, `NV009`, `NV013`, `NV014`, `NV015`, `NV017`, `NV018`, `K03`, `K04`, `K28`, `BC07`, `BC08`, `CV15`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `CV01` Voi chiến bọc giáp: dùng ngoài phim gốc (Excel ghi P04, P15, P21, P33, P49); kiểm trang phục/kiến trúc đúng thời kỳ
  - `NV016` Lê Chân: kịch bản: NV016 thuộc P03 nhưng vai trò trực tiếp trong cảnh chỉ là tái dựng; | có thoại: cần bust + khẩu hình
  - `BC04` Làng Mê Linh: dùng ngoài phim gốc (Excel ghi P02); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC09` Đồng Lãng Bạc: dùng ngoài phim gốc (Excel ghi P04); kiểm trang phục/kiến trúc đúng thời kỳ
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC02` (dựng thử 1 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `MAP_T04` bản đồ [bản đồ] — cảnh T04-S05. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?luong:bao lương thực` bao lương thực [đạo cụ chưa có mã] — cảnh P03-S02. dựng mới bằng code: bao lương thực; cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:buoc, SFX:trong; một phần: AMB:la, AMB:mua, MUS:sao_chu_de; chưa có: SFX:bat, SFX:but, SFX:chieng, SFX:chim.

### P04 — Hai Bà Trưng III – Lãng Bạc, Cấm Khê (năm 42–43, 55 phút)

Trận gắn vào phim: T05, T06. Tài sản cần: 31; dùng lại ngay: 20; dùng có điều kiện: 3; mã tạm/engine: 5; có nhưng chưa đạt: 0; thiếu: 3.

- **Dùng lại:** `CV01`, `CV05`, `NV008`, `NV009`, `NV013`, `NV014`, `NV016`, `NV017`, `NV018`, `NV019`, `NV020`, `K03`, `K04`, `K28`, `BC08`, `BC09`, `BC10`, `V07`, `V38`, `V39`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `BC04` Làng Mê Linh: dùng ngoài phim gốc (Excel ghi P02); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC05` Cửa sông Hát: kịch bản: dùng BC05 tượng trưng, không giả danh di tích chính xác.
  - `BC12` Núi Tùng – đồng Cửu Chân: dùng ngoài phim gốc (Excel ghi P05); kiểm trang phục/kiến trúc đúng thời kỳ
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `DC01` (dựng thử 0 ms/lần vẽ), `DC02` (dựng thử 1 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC07` (dựng thử 1 ms/lần vẽ)
- **Thiếu:**
  - `MAP_P04` bản đồ [bản đồ] — cảnh P04-S02, P04-S03. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `MAP_T05` bản đồ [bản đồ] — cảnh T05-S13. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P04-S01, P04-S04. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:binh_khi, SFX:buoc, SFX:trong, SFX:tu_va; một phần: AMB:la, AMB:mua, MUS:dan_day, MUS:sao_chu_de; chưa có: AMB:con_trung, SFX:bat, SFX:chieng, SFX:hoi_tho, SFX:tre, SFX:vai.

### P05 — Bà Triệu – Cưỡi voi đánh giặc (năm 248, 45 phút)

Trận gắn vào phim: T07, T08. Tài sản cần: 20; dùng lại ngay: 8; dùng có điều kiện: 5; mã tạm/engine: 5; có nhưng chưa đạt: 0; thiếu: 2.

- **Dùng lại:** `CV03`, `CV05`, `NV021`, `NV022`, `NV023`, `K05`, `K28`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `CV01` Voi chiến bọc giáp: dùng ngoài phim gốc (Excel ghi P04, P15, P21, P33, P49); kiểm trang phục/kiến trúc đúng thời kỳ | thân 'elephant' cho kit K03
  - `NV024` Nghĩa binh núi Nưa: kịch bản: NV024 là hư cấu nghệ thuật. | có thoại: cần bust + khẩu hình
  - `K03` Nghĩa quân Bắc thuộc (Hai Bà, Bà Triệu): kịch bản: K03 dùng chung Hai Bà và Bà Triệu, cờ chữ Trưng không hợp năm 248;
  - `BC11` Núi Nưa: kịch bản: Bối cảnh BC11/12 chưa phải bản đồ khảo cổ chính xác;
  - `BC12` Núi Tùng – đồng Cửu Chân: kịch bản: BC12 là bối cảnh ước lệ;
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC02` (dựng thử 1 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `MAP_P05` bản đồ [bản đồ] — cảnh P05-S01, P05-S02. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh T07-S03, T07-S07. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, MUS:im, MUS:nen, SFX:binh_khi, SFX:buoc, SFX:trong, SFX:voi; một phần: AMB:la, AMB:mua, MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:bat, SFX:but, SFX:chieng, SFX:chim, SFX:hoi_tho, SFX:tre, SFX:vai.

### P06 — Lý Nam Đế – Nước Vạn Xuân (năm 542–544, 50 phút)

Trận gắn vào phim: T09, T10. Tài sản cần: 23; dùng lại ngay: 12; dùng có điều kiện: 3; mã tạm/engine: 6; có nhưng chưa đạt: 0; thiếu: 2.

- **Dùng lại:** `CV06`, `NV025`, `NV026`, `NV027`, `NV028`, `NV029`, `NV032`, `K06`, `K28`, `BC13`, `V38`, `V39`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `CV01` Voi chiến bọc giáp: dùng ngoài phim gốc (Excel ghi P04, P15, P21, P33, P49); kiểm trang phục/kiến trúc đúng thời kỳ | thân 'elephant' cho kit K06
  - `K07` Quân nhà Lương: kịch bản: Không dùng K07 hoặc dựng trận. | kịch bản: Không dùng K07 của nhà Lương cho Lâm Ấp;
  - `BC14` Cửa sông Tô Lịch – hồ Điển Triệt: kịch bản: Chưa có kit và bối cảnh Cửu Đức đã kiểm, BC14 chỉ lớp trung tính. | kịch bản: BC14 vốn gắn cửa sông Tô Lịch;
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ), `DC07` (dựng thử 1 ms/lần vẽ)
- **Thiếu:**
  - `MAP_T09` bản đồ [bản đồ] — cảnh T09-S01. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `MAP_T10` bản đồ [bản đồ] — cảnh T10-S02, T10-S04, T10-S09. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:nen, SFX:binh_khi, SFX:buoc, SFX:trong; một phần: MUS:dan_day, MUS:sao_chu_de, SFX:trong_le; chưa có: SFX:bat, SFX:but, SFX:chieng, SFX:vai.

### P07 — Dạ Trạch Vương – Đầm lầy nghìn mũi tên (năm 545–550, 60 phút)

Trận gắn vào phim: T11, T12, T13, T14. Tài sản cần: 30; dùng lại ngay: 19; dùng có điều kiện: 4; mã tạm/engine: 5; có nhưng chưa đạt: 0; thiếu: 2.

- **Dùng lại:** `CV06`, `CV11`, `NV025`, `NV027`, `NV029`, `NV030`, `NV031`, `NV033`, `NV035`, `K06`, `K07`, `K28`, `BC13`, `BC16`, `CV15`, `CV16`, `CV17`, `V07`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `NV026` Tinh Thiều: dùng ngoài phim gốc (Excel ghi P06); kiểm trang phục/kiến trúc đúng thời kỳ | có thoại: cần bust + khẩu hình
  - `NV034` Dương Phiêu: kịch bản: không dùng nhân vật NV034 thay.
  - `BC14` Cửa sông Tô Lịch – hồ Điển Triệt: kịch bản: BC14 gộp hai địa điểm, cần tách nhãn cảnh bằng lớp tiêu đề. | kịch bản: BC14 chung với T11, cần nhãn hồ riêng.
  - `BC15` Đầm Dạ Trạch: kịch bản: BC15 và thuyền là hình ước lệ;
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `DC01` (dựng thử 0 ms/lần vẽ), `DC03` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `GFX_TL_P07` trục năm / dòng thời gian [đồ họa] — cảnh T13-S12. đồ họa trục năm/dòng thời gian: thêm vào HUD (engine/hud.py chưa có hàm timeline)
  - `MAP_P07` bản đồ [bản đồ] — cảnh P07-S03, P07-S09. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
- **Âm thanh:** có: AMB:gio, AMB:lua, AMB:nuoc, MUS:im, MUS:nen, SFX:buoc, SFX:trong; một phần: AMB:la, AMB:mua, MUS:dan_day, MUS:sao_chu_de, SFX:mai_cheo; chưa có: AMB:con_trung, SFX:bat, SFX:but, SFX:chieng, SFX:chim, SFX:hoi_tho, SFX:vai.

### P08 — Mai Hắc Đế và Bố Cái Đại Vương (năm 713/722 và 766–791, 50 phút)

Trận gắn vào phim: T15, T16. Tài sản cần: 25; dùng lại ngay: 11; dùng có điều kiện: 6; mã tạm/engine: 6; có nhưng chưa đạt: 0; thiếu: 2.

- **Dùng lại:** `CV05`, `NV036`, `NV037`, `NV038`, `NV039`, `NV040`, `NV041`, `NV043`, `K28`, `BC18`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `CV01` Voi chiến bọc giáp: dùng ngoài phim gốc (Excel ghi P04, P15, P21, P33, P49); kiểm trang phục/kiến trúc đúng thời kỳ | thân 'elephant' cho kit K08
  - `NV042` Cao Chính Bình: kịch bản: NV042 dùng K29, không mặc nhiên là phục trang đã kiểm chứng;
  - `K08` Nghĩa quân thời Đường (Mai, Phùng): kịch bản: Không đồng nhất hình tượng K08/K09 với khảo cổ trang phục đã xác nhận.
  - `K09` Quân nhà Đường: kịch bản: Không đồng nhất hình tượng K08/K09 với khảo cổ trang phục đã xác nhận.
  - `K29` Triều đình phương Bắc (văn quan, sứ giả): kịch bản: NV042 dùng K29, không mặc nhiên là phục trang đã kiểm chứng;
  - `BC17` Thành Vạn An: kịch bản: BC17/18 chưa có BC làng Đường Lâm;
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ), `DC07` (dựng thử 1 ms/lần vẽ)
- **Thiếu:**
  - `GFX_TL_P08` trục năm / dòng thời gian [đồ họa] — cảnh P08-S07. đồ họa trục năm/dòng thời gian: thêm vào HUD (engine/hud.py chưa có hàm timeline)
  - `MAP_T16` bản đồ [bản đồ] — cảnh T16-S03. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:buoc, SFX:trong; một phần: AMB:la, MUS:dan_day, MUS:sao_chu_de, SFX:trong_le; chưa có: SFX:bat, SFX:but, SFX:chieng, SFX:chim, SFX:hoi_tho.

### P09 — Họ Khúc dựng quyền tự chủ (năm 905–930, 35 phút)

Trận gắn vào phim: T17. Tài sản cần: 20; dùng lại ngay: 9; dùng có điều kiện: 3; mã tạm/engine: 5; có nhưng chưa đạt: 0; thiếu: 3.

- **Dùng lại:** `CV05`, `NV044`, `NV045`, `NV046`, `K11`, `K28`, `BC18`, `BC19`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `NV047` Lý Khắc Chính: kịch bản: NV047 theo tên trong Bible, không khẳng định duy nhất.
  - `NV048` Dương Đình Nghệ: dùng ngoài phim gốc (Excel ghi P10); kiểm trang phục/kiến trúc đúng thời kỳ
  - `K10` Quân Khúc – Dương – Ngô: kịch bản: K10 cờ chữ Ngô không hợp họ Khúc; | kịch bản: Không dùng K10 cờ chữ Ngô để khẳng định cờ họ Khúc.
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ), `DC07` (dựng thử 1 ms/lần vẽ)
- **Thiếu:**
  - `GFX_TL_P09` trục năm / dòng thời gian [đồ họa] — cảnh P09-S01. đồ họa trục năm/dòng thời gian: thêm vào HUD (engine/hud.py chưa có hàm timeline)
  - `MAP_T17` bản đồ [bản đồ] — cảnh T17-S03. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P09-S04, P09-S05, P09-S06. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, MUS:nen, SFX:trong; một phần: MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:bat, SFX:but.

### P10 — Dương Đình Nghệ – Ba nghìn giả tử (năm 931–937, 40 phút)

Trận gắn vào phim: T18. Tài sản cần: 22; dùng lại ngay: 11; dùng có điều kiện: 4; mã tạm/engine: 4; có nhưng chưa đạt: 0; thiếu: 3.

- **Dùng lại:** `CV05`, `NV048`, `NV049`, `NV050`, `NV051`, `NV054`, `K11`, `K28`, `K29`, `BC20`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `NV052` Trình Bảo: kịch bản: Tên Trình Bảo/Trần Bảo khác giữa bản nguồn và Bible, giữ NV052, không dùng tên duy nhất chắc chắn. | kịch bản: Giữ NV052 theo Bible là Trình Bảo, ghi dị bản Trần Bảo;
  - `K10` Quân Khúc – Dương – Ngô: kịch bản: T18 dạng tên Trình/Trần Bảo, cờ K10 chữ Ngô chưa hợp thời Dương Đình Nghệ. | kịch bản: Không xác nhận cờ K10 chữ Ngô dùng dưới Dương.
  - `BC18` Thành Tống Bình – Đại La: kịch bản: BC18 và BC19 dùng hai địa điểm, cần hỗ trợ chuyển cảnh đối thoại.
  - `BC19` Ái Châu – trại luyện quân: kịch bản: Thiếu cảnh gia cư và triều chính, dùng BC19/18/20 ước lệ. | kịch bản: BC18 và BC19 dùng hai địa điểm, cần hỗ trợ chuyển cảnh đối thoại.
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `DC01` (dựng thử 0 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ), `DC07` (dựng thử 1 ms/lần vẽ)
- **Thiếu:**
  - `GFX_TL_P10` trục năm / dòng thời gian [đồ họa] — cảnh P10-S11. đồ họa trục năm/dòng thời gian: thêm vào HUD (engine/hud.py chưa có hàm timeline)
  - `MAP_P10` bản đồ [bản đồ] — cảnh P10-S03, P10-S07. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P10-S09. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:buoc, SFX:trong; một phần: AMB:la, AMB:mua, MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:bat, SFX:but, SFX:chim, SFX:hoi_tho, SFX:tre.

### P11 — Ngô Quyền I – Báo thù (năm 937–938, 35 phút)

Trận gắn vào phim: T19. Tài sản cần: 26; dùng lại ngay: 11; dùng có điều kiện: 7; mã tạm/engine: 6; có nhưng chưa đạt: 0; thiếu: 2.

- **Dùng lại:** `CV05`, `NV049`, `NV053`, `NV054`, `NV055`, `NV056`, `K10`, `K11`, `K28`, `V25`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `NV048` Dương Đình Nghệ: dùng ngoài phim gốc (Excel ghi P10); kiểm trang phục/kiến trúc đúng thời kỳ
  - `NV057` Lão ngư Bạch Đằng: dùng ngoài phim gốc (Excel ghi P12, P13); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC18` Thành Tống Bình – Đại La: kịch bản: cần BC18 khi minh họa thành rộng; | dùng ngoài phim gốc (Excel ghi P08, P09, P10); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC19` Ái Châu – trại luyện quân: dùng ngoài phim gốc (Excel ghi P09, P10); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC20` Phủ Đại La: kịch bản: BC20 là nội cảnh;
  - `BC21` Bờ sông Bạch Đằng, bãi cọc: dùng ngoài phim gốc (Excel ghi P12); kiểm trang phục/kiến trúc đúng thời kỳ
  - `CV16` Thuyền độc mộc: dùng ngoài phim gốc (Excel ghi P07); kiểm trang phục/kiến trúc đúng thời kỳ | thuyền dân: CV16 với kit dân thường (K28), không lính
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ), `DC07` (dựng thử 1 ms/lần vẽ)
- **Thiếu:**
  - `MAP_P11` bản đồ [bản đồ] — cảnh P11-S05, P11-S07. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P11-S01, P11-S04, P11-S09. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:nen, SFX:trong; một phần: AMB:la, AMB:mua, MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:bat, SFX:but, SFX:vai.

### P12 — Ngô Quyền II – Rừng cọc dưới sông (năm 938, 45 phút)

Trận gắn vào phim: T20. Tài sản cần: 22; dùng lại ngay: 8; dùng có điều kiện: 6; mã tạm/engine: 6; có nhưng chưa đạt: 0; thiếu: 2.

- **Dùng lại:** `NV054`, `K10`, `K11`, `K28`, `CV15`, `CV17`, `V25`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `NV056` Lưu Hoằng Tháo: dùng ngoài phim gốc (Excel ghi P11, P13); kiểm trang phục/kiến trúc đúng thời kỳ
  - `NV057` Lão ngư Bạch Đằng: kịch bản: NV057/NV058 hư cấu. | có thoại: cần bust + khẩu hình
  - `NV058` Trinh sát Bạch Đằng: kịch bản: NV057/NV058 hư cấu. | có thoại: cần bust + khẩu hình
  - `BC21` Bờ sông Bạch Đằng, bãi cọc: kịch bản: T20 cần đồng nhất BC21/BC22 và màu cờ ở phần kế tiếp.
  - `BC22` Cửa sông Bạch Đằng – thủy chiến: kịch bản: T20 cần đồng nhất BC21/BC22 và màu cờ ở phần kế tiếp. | dùng ngoài phim gốc (Excel ghi P13, P15, P31, P32); kiểm trang phục/kiến trúc đúng thời kỳ
  - `CV16` Thuyền độc mộc: dùng ngoài phim gốc (Excel ghi P07); kiểm trang phục/kiến trúc đúng thời kỳ | thuyền dân: CV16 với kit dân thường (K28), không lính
- **Mã tạm đã dựng / do engine vẽ:** `DC01` (dựng thử 0 ms/lần vẽ), `DC02` (dựng thử 1 ms/lần vẽ), `DC03` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC07` (dựng thử 1 ms/lần vẽ), `DC08` (dựng thử 3 ms/lần vẽ)
- **Thiếu:**
  - `GFX_TL_P12` trục năm / dòng thời gian [đồ họa] — cảnh P12-S10. đồ họa trục năm/dòng thời gian: thêm vào HUD (engine/hud.py chưa có hàm timeline)
  - `MAP_P12` bản đồ [bản đồ] — cảnh P12-S04. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:trong; một phần: AMB:la, MUS:dan_day, MUS:sao_chu_de, SFX:mai_cheo; chưa có: AMB:con_trung, SFX:bat, SFX:but, SFX:chim, SFX:tre.

### P13 — Ngô Quyền III – Bạch Đằng 938 (năm 938, 60 phút)

Trận gắn vào phim: T21. Tài sản cần: 31; dùng lại ngay: 10; dùng có điều kiện: 9; mã tạm/engine: 12; có nhưng chưa đạt: 0; thiếu: 0.

- **Dùng lại:** `NV053`, `NV054`, `NV055`, `NV056`, `K28`, `CV15`, `CV17`, `V07`, `V25`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `NV057` Lão ngư Bạch Đằng: kịch bản: NV057/NV058 hư cấu. | kịch bản: NV057/NV058 là nhân vật đại diện sáng tác, không phải nhân chứng đã xác minh. | có thoại: cần bust + khẩu hình
  - `NV058` Trinh sát Bạch Đằng: kịch bản: NV057/NV058 hư cấu. | kịch bản: NV057/NV058 là nhân vật đại diện sáng tác, không phải nhân chứng đã xác minh. | dùng ngoài phim gốc (Excel ghi P12); kiểm trang phục/kiến trúc đúng thời kỳ | có thoại: cần bust + khẩu hình
  - `K10` Quân Khúc – Dương – Ngô: kịch bản: BC22/K10/K11 chỉ là ước lệ;
  - `K11` Quân Nam Hán: kịch bản: BC22/K10/K11 chỉ là ước lệ;
  - `BC21` Bờ sông Bạch Đằng, bãi cọc: dùng ngoài phim gốc (Excel ghi P12); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC22` Cửa sông Bạch Đằng – thủy chiến: kịch bản: BC22/K10/K11 chỉ là ước lệ;
  - `BC23` Cổ Loa thời Ngô: kịch bản: Cổ Loa 939 dùng BC23 minh họa, không khẳng định kiến trúc nguyên trạng.
  - `CV16` Thuyền độc mộc: dùng ngoài phim gốc (Excel ghi P07); kiểm trang phục/kiến trúc đúng thời kỳ | thuyền dân: CV16 với kit dân thường (K28), không lính
  - `V27` Lũy đất: SAI NIÊN ĐẠI? V27 thuộc '1077', phim năm 938 | engine chưa gắn module V vào sprite (rig tự vẽ vũ khí theo unit); module V dùng cho cận cảnh đạo cụ
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_TL_P13` (vẽ thử 4 ms/lần (1280×720)), `MAP_P13` (vẽ thử 10 ms/lần (1280×720)), `MAP_T21`, `DC01` (dựng thử 0 ms/lần vẽ), `DC02` (dựng thử 1 ms/lần vẽ), `DC03` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ), `DC06` (dựng thử 0 ms/lần vẽ), `DC07` (dựng thử 1 ms/lần vẽ), `DC08` (dựng thử 3 ms/lần vẽ)
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:binh_khi, SFX:trong, SFX:va_dap; một phần: AMB:la, MUS:dan_day, MUS:sao_chu_de, SFX:mai_cheo, SFX:trong_le; chưa có: SFX:bat, SFX:but, SFX:chim, SFX:tre, SFX:vai.

### P14 — Lê Hoàn I – Áo long cổn (năm 979–980, 40 phút)

Trận gắn vào phim: T22. Tài sản cần: 24; dùng lại ngay: 13; dùng có điều kiện: 4; mã tạm/engine: 5; có nhưng chưa đạt: 0; thiếu: 2.

- **Dùng lại:** `CV05`, `NV059`, `NV060`, `NV061`, `NV062`, `NV063`, `NV064`, `NV065`, `NV070`, `K13`, `K28`, `BC25`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `CV01` Voi chiến bọc giáp: dùng ngoài phim gốc (Excel ghi P04, P15, P21, P33, P49); kiểm trang phục/kiến trúc đúng thời kỳ | thân 'elephant' cho kit K12
  - `K12` Quân Đinh – Tiền Lê: kịch bản: K12 chữ Lê chưa dùng cho nhà Đinh;
  - `BC24` Kinh đô Hoa Lư: kịch bản: BC24 là bối cảnh ước lệ;
  - `V27` Lũy đất: SAI NIÊN ĐẠI? V27 thuộc '1077', phim năm 979–980 | engine chưa gắn module V vào sprite (rig tự vẽ vũ khí theo unit); module V dùng cho cận cảnh đạo cụ
- **Mã tạm đã dựng / do engine vẽ:** `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ), `DC07` (dựng thử 1 ms/lần vẽ)
- **Thiếu:**
  - `MAP_T22` bản đồ [bản đồ] — cảnh T22-S03. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P14-S02, T22-S06. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, MUS:im, MUS:nen, SFX:trong; một phần: MUS:dan_day, MUS:sao_chu_de, SFX:trong_le; chưa có: SFX:bat, SFX:but, SFX:chim, SFX:vai.

### P15 — Lê Hoàn II – Phá Tống năm 981 (năm 981, 55 phút)

Trận gắn vào phim: T23, T24. Tài sản cần: 30; dùng lại ngay: 16; dùng có điều kiện: 7; mã tạm/engine: 6; có nhưng chưa đạt: 0; thiếu: 1.

- **Dùng lại:** `CV01`, `CV05`, `NV059`, `NV065`, `NV066`, `NV067`, `NV068`, `NV069`, `NV070`, `K28`, `CV15`, `CV17`, `V07`, `V25`, `V38`, `V39`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `NV060` Thái hậu Dương Vân Nga: dùng ngoài phim gốc (Excel ghi P14); kiểm trang phục/kiến trúc đúng thời kỳ | có thoại: cần bust + khẩu hình
  - `K12` Quân Đinh – Tiền Lê: kịch bản: BC22 trùng T21 nhưng cờ K12/K13 thay đổi;
  - `K13` Quân Tống: kịch bản: BC22 trùng T21 nhưng cờ K12/K13 thay đổi;
  - `BC22` Cửa sông Bạch Đằng – thủy chiến: kịch bản: BC22 trùng T21 nhưng cờ K12/K13 thay đổi;
  - `BC24` Kinh đô Hoa Lư: dùng ngoài phim gốc (Excel ghi P14); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC25` Cung điện Hoa Lư: dùng ngoài phim gốc (Excel ghi P14); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC26` Ải Chi Lăng (thung lũng hẹp): kịch bản: BC26 chỉ minh họa giả thuyết. | kịch bản: BLOCK: tiêu đề/BC26 và pha quân sự trong Bible cần chủ dự án quyết định sau nghiên cứu chính sử; | kịch bản: BC26 chỉ dùng khi nêu giả thuyết, ghi chữ chưa chắc;
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ), `DC07` (dựng thử 1 ms/lần vẽ)
- **Thiếu:**
  - `MAP_P15` bản đồ [bản đồ] — cảnh P15-S04, P15-S07, P15-S08. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:trong; một phần: MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:bat, SFX:but, SFX:chim, SFX:vai.

### P16 — Lý Thường Kiệt I – Tiên phát chế nhân (năm 1075, 45 phút)

Trận gắn vào phim: T25, T26. Tài sản cần: 23; dùng lại ngay: 14; dùng có điều kiện: 2; mã tạm/engine: 5; có nhưng chưa đạt: 0; thiếu: 2.

- **Dùng lại:** `CV05`, `NV071`, `NV072`, `NV073`, `NV074`, `NV079`, `K13`, `K14`, `K28`, `CV15`, `CV17`, `V07`, `V27`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `BC27` Khâm Châu – bến biển: kịch bản: BC27/BC28 chỉ minh họa địa điểm, không dùng asset bến biển làm cung điện.
  - `BC28` Thành Liêm Châu: kịch bản: BC27/BC28 chỉ minh họa địa điểm, không dùng asset bến biển làm cung điện.
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC02` (dựng thử 1 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `GFX_TL_P16` trục năm / dòng thời gian [đồ họa] — cảnh P16-S01, P16-S12. đồ họa trục năm/dòng thời gian: thêm vào HUD (engine/hud.py chưa có hàm timeline)
  - `MAP_P16` bản đồ [bản đồ] — cảnh P16-S04, P16-S10. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
- **Âm thanh:** có: AMB:gio, AMB:lua, AMB:nuoc, MUS:im, MUS:nen, SFX:binh_khi, SFX:buoc, SFX:phao, SFX:trong; một phần: MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:but, SFX:chim, SFX:vai.

### P17 — Lý Thường Kiệt II – Vây Ung Châu 42 ngày (năm 1075–1076, 55 phút)

Trận gắn vào phim: T27, T28. Tài sản cần: 22; dùng lại ngay: 9; dùng có điều kiện: 2; mã tạm/engine: 5; có nhưng chưa đạt: 0; thiếu: 6.

- **Dùng lại:** `CV05`, `NV071`, `NV072`, `NV080`, `NV081`, `K13`, `K14`, `V07`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `BC29` Ải Côn Lôn: kịch bản: BC29/BC30 là minh họa.
  - `BC30` Thành Ung Châu: kịch bản: BC29/BC30 là minh họa. | kịch bản: BC30 và công trình thành chỉ ước lệ;
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `GFX_TL_P17` trục năm / dòng thời gian [đồ họa] — cảnh P17-S01, P17-S10. đồ họa trục năm/dòng thời gian: thêm vào HUD (engine/hud.py chưa có hàm timeline)
  - `MAP_P17` bản đồ [bản đồ] — cảnh P17-S02, P17-S05, P17-S11. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `MAP_T27` bản đồ [bản đồ] — cảnh T27-S01. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `MAP_T28` bản đồ [bản đồ] — cảnh T28-S04, T28-S09. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?luong:bao lương thực` bao lương thực [đạo cụ chưa có mã] — cảnh T28-S04. dựng mới bằng code: bao lương thực; cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P17-S10. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:binh_khi, SFX:buoc, SFX:trong, SFX:va_dap; một phần: AMB:la, MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:bat, SFX:but, SFX:hoi_tho, SFX:vai.

### P18 — Như Nguyệt I – Phòng tuyến sông Cầu (năm 1076–1077, 50 phút)

Trận gắn vào phim: T29, T30. Tài sản cần: 25; dùng lại ngay: 15; dùng có điều kiện: 4; mã tạm/engine: 4; có nhưng chưa đạt: 0; thiếu: 2.

- **Dùng lại:** `CV05`, `NV071`, `NV075`, `NV078`, `NV079`, `NV082`, `NV083`, `K14`, `BC31`, `BC32`, `CV15`, `CV17`, `V07`, `V38`, `V45`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `NV084` Dương Tùng Tiên: kịch bản: Đã xác minh NV084 Dương Tùng Tiên, K13; | kịch bản: NV084 là Dương Tùng Tiên, không diễn nội tâm hoặc lời không có căn cứ.
  - `K13` Quân Tống: kịch bản: Đã xác minh NV084 Dương Tùng Tiên, K13;
  - `BC27` Khâm Châu – bến biển: kịch bản: BLOCK: T29 và T30 dùng nhầm bối cảnh BC40/BC27; | kịch bản: BLOCK: Bible gán BC27 (Khâm Châu – bến biển) cho Đông Kênh; | kịch bản: BC40 là Ải Nội Bàng, BC27 là Khâm Châu, không phải Quyết Lý và Đông Kênh. | kịch bản: BC27 trong thư viện là Khâm C…
  - `BC40` Ải Nội Bàng – Lạng Sơn: kịch bản: BLOCK: T29 và T30 dùng nhầm bối cảnh BC40/BC27; | kịch bản: BLOCK: Bible gán BC40 (Ải Nội Bàng – Lạng Sơn) cho Quyết Lý. | kịch bản: BC40 là Ải Nội Bàng, BC27 là Khâm Châu, không phải Quyết Lý và Đông Kênh. | kịch bản: BC40 trong thư viện là Ải Nộ…
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `GFX_TL_P18` trục năm / dòng thời gian [đồ họa] — cảnh P18-S02. đồ họa trục năm/dòng thời gian: thêm vào HUD (engine/hud.py chưa có hàm timeline)
  - `MAP_P18` bản đồ [bản đồ] — cảnh P18-S01, P18-S04. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
- **Âm thanh:** có: AMB:dam_dong, AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:trong; một phần: AMB:la, MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:but, SFX:chim, SFX:tre, SFX:vai.

### P19 — Như Nguyệt II – Nam quốc sơn hà (năm 1077, 50 phút)

Trận gắn vào phim: T31. Tài sản cần: 20; dùng lại ngay: 8; dùng có điều kiện: 5; mã tạm/engine: 6; có nhưng chưa đạt: 0; thiếu: 1.

- **Dùng lại:** `CV05`, `NV071`, `NV082`, `NV083`, `BC31`, `CV15`, `V27`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `NV076` Hoàng tử Hoằng Chân: dùng ngoài phim gốc (Excel ghi P20); kiểm trang phục/kiến trúc đúng thời kỳ
  - `NV077` Hoàng tử Chiêu Văn: dùng ngoài phim gốc (Excel ghi P20); kiểm trang phục/kiến trúc đúng thời kỳ
  - `K13` Quân Tống: kịch bản: Hình cờ theo K13/K14 chỉ là quy ước.
  - `K14` Quân Đại Việt nhà Lý: kịch bản: Hình cờ theo K13/K14 chỉ là quy ước.
  - `BC33` Đền Trương Hống – Trương Hát (đêm): kịch bản: BC33 là đền ước lệ;
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC02` (dựng thử 1 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC07` (dựng thử 1 ms/lần vẽ)
- **Thiếu:**
  - `MAP_T31` bản đồ [bản đồ] — cảnh T31-S05. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:buoc, SFX:trong; một phần: AMB:la, MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:bat, SFX:but, SFX:chieng, SFX:chim, SFX:tre, SFX:vai.

### P20 — Như Nguyệt III – Giảng hòa trên thế thắng (năm 1077, 55 phút)

Trận gắn vào phim: T32, T33. Tài sản cần: 25; dùng lại ngay: 16; dùng có điều kiện: 1; mã tạm/engine: 7; có nhưng chưa đạt: 0; thiếu: 1.

- **Dùng lại:** `CV05`, `NV071`, `NV073`, `NV076`, `NV077`, `NV078`, `NV082`, `NV083`, `K13`, `K14`, `K28`, `BC31`, `BC32`, `V27`, `V38`, `V39`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `BC33` Đền Trương Hống – Trương Hát (đêm): kịch bản: BC33 chỉ dùng cảnh truyền thuyết; | dùng ngoài phim gốc (Excel ghi P19); kiểm trang phục/kiến trúc đúng thời kỳ
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC02` (dựng thử 1 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ), `DC06` (dựng thử 0 ms/lần vẽ), `DC07` (dựng thử 1 ms/lần vẽ)
- **Thiếu:**
  - `MAP_T32` bản đồ [bản đồ] — cảnh T32-S05. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:trong; một phần: MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:bat, SFX:but, SFX:chieng, SFX:chim, SFX:hoi_tho, SFX:tre, SFX:vai.

### P21 — Nguyên Mông lần 1 – Bình Lệ Nguyên (năm 1257–1258, 50 phút)

Trận gắn vào phim: T34. Tài sản cần: 23; dùng lại ngay: 11; dùng có điều kiện: 5; mã tạm/engine: 4; có nhưng chưa đạt: 0; thiếu: 3.

- **Dùng lại:** `CV01`, `CV05`, `CV07`, `NV087`, `NV088`, `NV108`, `NV109`, `NV110`, `BC34`, `BC35`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `NV089` Lê Phụ Trần: kịch bản: NV089 mang tên Lê Phụ Trần trong Bible nhưng thoại năm 1258 trước phong thưởng gọi Lê Tần. | có thoại: cần bust + khẩu hình
  - `K15` Quân Đại Việt nhà Trần: kịch bản: K15/K16 chứa dấu hiệu niên đại chưa phù hợp; | kịch bản: K16 có chữ Nguyên và K15 có quy ước Sát Thát: không hiển thị chi tiết ấy cho 1258.
  - `K16` Kỵ binh Mông Cổ: kịch bản: K15/K16 chứa dấu hiệu niên đại chưa phù hợp; | kịch bản: BLOCK: kiểm và tắt chữ 元 của K16, cũng như họa tiết Sát Thát chưa xác nhận ở 1258; | kịch bản: K16 có chữ Nguyên và K15 có quy ước Sát Thát: không hiển thị chi tiết ấy cho 1258.
  - `BC36` Kinh thành Thăng Long thời Trần: dùng ngoài phim gốc (Excel ghi P22, P23, P25, P27, P30); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC37` Bến Thiên Mạc: dùng ngoài phim gốc (Excel ghi P22, P25); kiểm trang phục/kiến trúc đúng thời kỳ
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `MAP_P21` bản đồ [bản đồ] — cảnh P21-S01. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `MAP_T34` bản đồ [bản đồ] — cảnh T34-S02, T34-S03. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P21-S01, P21-S02. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:nen, SFX:buoc, SFX:trong; một phần: MUS:dan_day; chưa có: SFX:bat, SFX:but, SFX:chieng, SFX:hoi_tho, SFX:vai.

### P22 — Nguyên Mông lần 1 – Đông Bộ Đầu (năm 1258, 50 phút)

Trận gắn vào phim: T35. Tài sản cần: 20; dùng lại ngay: 7; dùng có điều kiện: 7; mã tạm/engine: 4; có nhưng chưa đạt: 0; thiếu: 2.

- **Dùng lại:** `NV087`, `NV088`, `NV108`, `NV109`, `CV15`, `CV17`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `NV089` Lê Phụ Trần: dùng ngoài phim gốc (Excel ghi P21); kiểm trang phục/kiến trúc đúng thời kỳ | có thoại: cần bust + khẩu hình
  - `NV090` Trần Thánh Tông: dùng ngoài phim gốc (Excel ghi P23, P24, P25); kiểm trang phục/kiến trúc đúng thời kỳ | có thoại: cần bust + khẩu hình
  - `K15` Quân Đại Việt nhà Trần: kịch bản: BLOCK: xử lý chi tiết niên đại cờ K16 và K15, cần adapter cảnh đời sống. | kịch bản: K15/K16 cần bỏ chi tiết sai niên đại. | kịch bản: K16 chữ 元 và K15 Sát Thát không hiển thị tại 1258.
  - `K16` Kỵ binh Mông Cổ: kịch bản: BLOCK: xử lý chi tiết niên đại cờ K16 và K15, cần adapter cảnh đời sống. | kịch bản: K15/K16 cần bỏ chi tiết sai niên đại. | kịch bản: K16 chữ 元 và K15 Sát Thát không hiển thị tại 1258.
  - `BC34` Bình Lệ Nguyên: dùng ngoài phim gốc (Excel ghi P21); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC36` Kinh thành Thăng Long thời Trần: kịch bản: Địa danh và bố cục BC36/BC37 chỉ ước lệ;
  - `BC37` Bến Thiên Mạc: kịch bản: Địa danh và bố cục BC36/BC37 chỉ ước lệ;
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC04` (dựng thử 0 ms/lần vẽ), `DC06` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `MAP_T35` bản đồ [bản đồ] — cảnh T35-S03. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?bia:bia đá` bia đá [đạo cụ chưa có mã] — cảnh P22-S04, T35-S03. dựng mới bằng code: bia đá; cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:nen, SFX:trong; một phần: MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:bat, SFX:but, SFX:chieng, SFX:chim, SFX:vai.

### P23 — Nguyên Mông lần 2 – Bình Than, Diên Hồng (năm 1282–1284, 45 phút)

Trận gắn vào phim: T36. Tài sản cần: 22; dùng lại ngay: 14; dùng có điều kiện: 3; mã tạm/engine: 4; có nhưng chưa đạt: 1; thiếu: 0.

- **Dùng lại:** `CV05`, `CV07`, `NV090`, `NV091`, `NV092`, `NV093`, `NV095`, `NV111`, `K15`, `K16`, `BC36`, `BC38`, `BC39`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `CV01` Voi chiến bọc giáp: dùng ngoài phim gốc (Excel ghi P04, P15, P21, P33, P49); kiểm trang phục/kiến trúc đúng thời kỳ | thân 'elephant' cho kit K15
  - `NV094` Trần Nhật Duật: dùng ngoài phim gốc (Excel ghi P26); kiểm trang phục/kiến trúc đúng thời kỳ
  - `NV097` Trần Khánh Dư: dùng ngoài phim gốc (Excel ghi P29); kiểm trang phục/kiến trúc đúng thời kỳ
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC04` (dựng thử 0 ms/lần vẽ), `DC06` (dựng thử 0 ms/lần vẽ)
- **Có nhưng chưa đạt kiểm tra:** `NV107` (asset_check CHƯA ĐẠT (điểm thấp nhất 6/10); dựng thử 1 ms/lần vẽ)
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:binh_khi, SFX:buoc, SFX:trong, SFX:va_dap; một phần: MUS:dan_day, MUS:sao_chu_de, SFX:trong_le; chưa có: SFX:but, SFX:chieng, SFX:chim, SFX:hoi_tho, SFX:vai.

### P24 — Nguyên Mông lần 2 – Vạn Kiếp rút lui (năm 1285, 55 phút)

Trận gắn vào phim: T37, T38. Tài sản cần: 26; dùng lại ngay: 14; dùng có điều kiện: 5; mã tạm/engine: 5; có nhưng chưa đạt: 0; thiếu: 2.

- **Dùng lại:** `CV05`, `CV07`, `NV090`, `NV091`, `NV092`, `NV112`, `NV113`, `K15`, `K16`, `K17`, `CV15`, `CV17`, `V07`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `NV114` Ô Mã Nhi: dùng ngoài phim gốc (Excel ghi P28, P29, P31, P32); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC36` Kinh thành Thăng Long thời Trần: dùng ngoài phim gốc (Excel ghi P22, P23, P25, P27, P30); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC37` Bến Thiên Mạc: dùng ngoài phim gốc (Excel ghi P22, P25); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC40` Ải Nội Bàng – Lạng Sơn: kịch bản: BC40/BC41 chỉ minh họa địa danh; | kịch bản: BC40 là tham chiếu núi ước lệ, không chứng nhận tọa độ.
  - `BC41` Vạn Kiếp – sông Lục Đầu: kịch bản: BC40/BC41 chỉ minh họa địa danh;
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC04` (dựng thử 0 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ), `DC06` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `GFX_TL_P24` trục năm / dòng thời gian [đồ họa] — cảnh T37-S05, T38-S04. đồ họa trục năm/dòng thời gian: thêm vào HUD (engine/hud.py chưa có hàm timeline)
  - `MAP_P24` bản đồ [bản đồ] — cảnh P24-S01. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:binh_khi, SFX:buoc, SFX:trong; một phần: AMB:la, MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:but, SFX:hoi_tho, SFX:vai.

### P25 — Nguyên Mông lần 2 – Ta thà làm quỷ nước Nam (năm 1285, 50 phút)

Trận gắn vào phim: T39, T40. Tài sản cần: 19; dùng lại ngay: 13; dùng có điều kiện: 1; mã tạm/engine: 4; có nhưng chưa đạt: 0; thiếu: 1.

- **Dùng lại:** `CV05`, `CV07`, `NV090`, `NV091`, `NV096`, `NV104`, `NV105`, `NV112`, `K15`, `K16`, `BC36`, `BC37`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `NV092` Trần Hưng Đạo (Trần Quốc Tuấn): dùng ngoài phim gốc (Excel ghi P23, P24, P27, P28, P29, P30, P31, P32); kiểm trang phục/kiến trúc đúng thời kỳ
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC04` (dựng thử 0 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `MAP_T39` bản đồ [bản đồ] — cảnh T39-S01. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:im, MUS:nen; một phần: MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:but, SFX:vai.

### P26 — Nguyên Mông lần 2 – Hàm Tử (năm 1285, 50 phút)

Trận gắn vào phim: T41. Tài sản cần: 18; dùng lại ngay: 9; dùng có điều kiện: 3; mã tạm/engine: 4; có nhưng chưa đạt: 0; thiếu: 2.

- **Dùng lại:** `NV094`, `NV095`, `NV106`, `K15`, `K16`, `BC42`, `CV15`, `CV17`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `K13` Quân Tống: kịch bản: Cần variant K13 cho người lưu vong, tách khỏi biểu tượng triều Tống; | kịch bản: Cần kiểm kit K13 với người Tống lưu vong. | kit dùng ngoài phim gốc (Excel ghi P15, P16, P17, P18, P19, P20)
  - `BC36` Kinh thành Thăng Long thời Trần: dùng ngoài phim gốc (Excel ghi P22, P23, P25, P27, P30); kiểm trang phục/kiến trúc đúng thời kỳ
  - `CV16` Thuyền độc mộc: dùng ngoài phim gốc (Excel ghi P07); kiểm trang phục/kiến trúc đúng thời kỳ | thuyền dân: CV16 với kit dân thường (K28), không lính
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `GFX_TL_P26` trục năm / dòng thời gian [đồ họa] — cảnh P26-S10. đồ họa trục năm/dòng thời gian: thêm vào HUD (engine/hud.py chưa có hàm timeline)
  - `MAP_T41` bản đồ [bản đồ] — cảnh T41-S01. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:nen, SFX:binh_khi, SFX:trong; một phần: MUS:dan_day, MUS:sao_chu_de, SFX:mai_cheo; chưa có: SFX:bat, SFX:but, SFX:chieng, SFX:chim, SFX:tre, SFX:vai.

### P27 — Nguyên Mông lần 2 – Chương Dương (năm 1285, 50 phút)

Trận gắn vào phim: T42, T43. Tài sản cần: 25; dùng lại ngay: 12; dùng có điều kiện: 5; mã tạm/engine: 5; có nhưng chưa đạt: 0; thiếu: 3.

- **Dùng lại:** `CV05`, `CV07`, `NV093`, `NV098`, `K15`, `K16`, `BC36`, `CV15`, `CV17`, `V13`, `V25`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `NV090` Trần Thánh Tông: dùng ngoài phim gốc (Excel ghi P23, P24, P25); kiểm trang phục/kiến trúc đúng thời kỳ | có thoại: cần bust + khẩu hình
  - `NV091` Trần Nhân Tông: dùng ngoài phim gốc (Excel ghi P23, P24, P25, P28, P30, P32); kiểm trang phục/kiến trúc đúng thời kỳ | có thoại: cần bust + khẩu hình
  - `NV095` Trần Quốc Toản: dùng ngoài phim gốc (Excel ghi P23, P26); kiểm trang phục/kiến trúc đúng thời kỳ | có thoại: cần bust + khẩu hình
  - `BC43` Bến Chương Dương: kịch bản: BC43 preset đêm/lửa có nguy cơ thành khẳng định sai;
  - `CV16` Thuyền độc mộc: dùng ngoài phim gốc (Excel ghi P07); kiểm trang phục/kiến trúc đúng thời kỳ | thuyền dân: CV16 với kit dân thường (K28), không lính
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC02` (dựng thử 1 ms/lần vẽ), `DC03` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `MAP_T42` bản đồ [bản đồ] — cảnh T42-S01. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?gom:đồ gốm (chum, vò, ấm)` đồ gốm (chum, vò, ấm) [đạo cụ chưa có mã] — cảnh T43-S02. dựng mới bằng code: đồ gốm (chum, vò, ấm); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
  - `?luong:bao lương thực` bao lương thực [đạo cụ chưa có mã] — cảnh T43-S02. dựng mới bằng code: bao lương thực; cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:dam_dong, AMB:gio, AMB:nuoc, MUS:nen, SFX:buoc, SFX:trong, SFX:va_dap; một phần: MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:but, SFX:chieng, SFX:chim, SFX:hoi_tho, SFX:tre, SFX:vai.

### P28 — Nguyên Mông lần 2 – Tây Kết và ống đồng (năm 1285, 60 phút)

Trận gắn vào phim: T44, T45. Tài sản cần: 24; dùng lại ngay: 13; dùng có điều kiện: 2; mã tạm/engine: 4; có nhưng chưa đạt: 0; thiếu: 5.

- **Dùng lại:** `CV05`, `CV07`, `NV091`, `NV092`, `NV112`, `NV113`, `NV114`, `NV115`, `K15`, `K16`, `BC41`, `BC44`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `NV090` Trần Thánh Tông: dùng ngoài phim gốc (Excel ghi P23, P24, P25); kiểm trang phục/kiến trúc đúng thời kỳ | có thoại: cần bust + khẩu hình
  - `BC36` Kinh thành Thăng Long thời Trần: dùng ngoài phim gốc (Excel ghi P22, P23, P25, P27, P30); kiểm trang phục/kiến trúc đúng thời kỳ
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC04` (dựng thử 0 ms/lần vẽ), `DC07` (dựng thử 1 ms/lần vẽ)
- **Thiếu:**
  - `MAP_P28` bản đồ [bản đồ] — cảnh P28-S08. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `MAP_T44` bản đồ [bản đồ] — cảnh T44-S02. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?luong:bao lương thực` bao lương thực [đạo cụ chưa có mã] — cảnh T45-S07. dựng mới bằng code: bao lương thực; cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
  - `?nen:nến` nến [đạo cụ chưa có mã] — cảnh T44-S06. dựng mới bằng code: nến; cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P28-S02, P28-S11. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:dam_dong, AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:buoc, SFX:trong; một phần: MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:but, SFX:chim, SFX:vai.

### P29 — Nguyên Mông lần 3 – Vân Đồn (năm 1287–1288, 55 phút)

Trận gắn vào phim: T46, T47. Tài sản cần: 26; dùng lại ngay: 16; dùng có điều kiện: 1; mã tạm/engine: 5; có nhưng chưa đạt: 1; thiếu: 3.

- **Dùng lại:** `CV05`, `CV07`, `NV092`, `NV097`, `NV111`, `NV112`, `NV114`, `K15`, `K16`, `BC40`, `BC41`, `BC45`, `CV15`, `CV17`, `CV18`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `BC36` Kinh thành Thăng Long thời Trần: dùng ngoài phim gốc (Excel ghi P22, P23, P25, P27, P30); kiểm trang phục/kiến trúc đúng thời kỳ
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC06` (dựng thử 0 ms/lần vẽ)
- **Có nhưng chưa đạt kiểm tra:** `NV119` (asset_check CHƯA ĐẠT (điểm thấp nhất 6/10); dựng thử 1 ms/lần vẽ)
- **Thiếu:**
  - `GFX_TL_P29` trục năm / dòng thời gian [đồ họa] — cảnh P29-S10. đồ họa trục năm/dòng thời gian: thêm vào HUD (engine/hud.py chưa có hàm timeline)
  - `?luong:bao lương thực` bao lương thực [đạo cụ chưa có mã] — cảnh T46-S01, T46-S04, T46-S05. dựng mới bằng code: bao lương thực; cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P29-S02, P29-S07. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:nen, SFX:binh_khi, SFX:trong; một phần: MUS:dan_day, MUS:sao_chu_de, SFX:mai_cheo; chưa có: SFX:bat, SFX:but, SFX:chim, SFX:vai.

### P30 — Nguyên Mông lần 3 – Thành không, quân đói (năm 1288, 40 phút)

Trận gắn vào phim: T48. Tài sản cần: 20; dùng lại ngay: 10; dùng có điều kiện: 2; mã tạm/engine: 4; có nhưng chưa đạt: 0; thiếu: 4.

- **Dùng lại:** `CV05`, `CV07`, `NV091`, `NV092`, `NV112`, `K15`, `K16`, `BC36`, `BC46`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `NV087` Trần Thái Tông: dùng ngoài phim gốc (Excel ghi P21, P22); kiểm trang phục/kiến trúc đúng thời kỳ
  - `NV090` Trần Thánh Tông: dùng ngoài phim gốc (Excel ghi P23, P24, P25); kiểm trang phục/kiến trúc đúng thời kỳ
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `MAP_P30` bản đồ [bản đồ] — cảnh P30-S07. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `MAP_T48` bản đồ [bản đồ] — cảnh T48-S03, T48-S04. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?luong:bao lương thực` bao lương thực [đạo cụ chưa có mã] — cảnh T48-S01. dựng mới bằng code: bao lương thực; cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P30-S02, P30-S08. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:binh_khi, SFX:trong; một phần: AMB:la, MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:bat, SFX:but, SFX:hoi_tho, SFX:vai.

### P31 — Nguyên Mông lần 3 – Cọc Bạch Đằng (năm 1288, 45 phút)

Trận gắn vào phim: T49. Tài sản cần: 16; dùng lại ngay: 10; dùng có điều kiện: 1; mã tạm/engine: 3; có nhưng chưa đạt: 0; thiếu: 2.

- **Dùng lại:** `NV092`, `NV099`, `NV100`, `NV114`, `K15`, `K16`, `BC47`, `CV15`, `CV17`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `BC22` Cửa sông Bạch Đằng – thủy chiến: kịch bản: cần kiểm phục trang/role Yết Kiêu, Dã Tượng và BC22 variant. | kịch bản: BC22 từng dùng cho 938 cần variant mỹ thuật riêng 1288.
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC05` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `MAP_P31` bản đồ [bản đồ] — cảnh P31-S03, P31-S04. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P31-S10. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:nen, SFX:trong; một phần: MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:but, SFX:chim, SFX:tre.

### P32 — Nguyên Mông lần 3 – Bạch Đằng 1288 (năm 1288, 60 phút)

Trận gắn vào phim: T50, T51. Tài sản cần: 26; dùng lại ngay: 15; dùng có điều kiện: 7; mã tạm/engine: 4; có nhưng chưa đạt: 0; thiếu: 0.

- **Dùng lại:** `CV05`, `CV07`, `NV091`, `NV092`, `NV102`, `NV112`, `NV114`, `NV117`, `K15`, `K16`, `BC40`, `CV15`, `CV17`, `V25`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `NV090` Trần Thánh Tông: dùng ngoài phim gốc (Excel ghi P23, P24, P25); kiểm trang phục/kiến trúc đúng thời kỳ | có thoại: cần bust + khẩu hình
  - `NV098` Phạm Ngũ Lão: kịch bản: Còn chặn: Bible gán NV098 Phạm Ngũ Lão và NV101 Nguyễn Khoái làm tướng (engine_group_refs tuong_A_NV098, tuong_A_NV101) nên engine sẽ dựng họ chỉ huy tại Nội Bàng;
  - `NV101` Nguyễn Khoái: kịch bản: Còn chặn: Bible gán NV098 Phạm Ngũ Lão và NV101 Nguyễn Khoái làm tướng (engine_group_refs tuong_A_NV098, tuong_A_NV101) nên engine sẽ dựng họ chỉ huy tại Nội Bàng; | có thoại: cần bust + khẩu hình
  - `NV118` Tích Lệ Cơ: kịch bản: Tên NV118 trong thư viện dạng Tích Lệ Cơ, Toàn thư ghi Tích Lệ Cơ Ngọc;
  - `BC22` Cửa sông Bạch Đằng – thủy chiến: kịch bản: chưa xác nhận variant BC22 và T51.
  - `BC36` Kinh thành Thăng Long thời Trần: dùng ngoài phim gốc (Excel ghi P22, P23, P25, P27, P30); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC47` Sông Hóa Giang: dùng ngoài phim gốc (Excel ghi P31); kiểm trang phục/kiến trúc đúng thời kỳ
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ)
- **Âm thanh:** có: AMB:dam_dong, AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:trong; một phần: AMB:la, MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:bat, SFX:but, SFX:hoi_tho, SFX:vai.

### P33 — Nhà Hồ – Thành Đa Bang (năm 1406–1407, 55 phút)

Trận gắn vào phim: T52, T53. Tài sản cần: 24; dùng lại ngay: 14; dùng có điều kiện: 2; mã tạm/engine: 6; có nhưng chưa đạt: 0; thiếu: 2.

- **Dùng lại:** `CV01`, `CV06`, `NV122`, `NV123`, `NV124`, `NV125`, `NV126`, `K18`, `K20`, `BC48`, `BC49`, `CV15`, `CV17`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `BC42` Bến Hàm Tử: kịch bản: BC42 cần variant năm 1407;
  - `V27` Lũy đất: SAI NIÊN ĐẠI? V27 thuộc '1077', phim năm 1406–1407 | engine chưa gắn module V vào sprite (rig tự vẽ vũ khí theo unit); module V dùng cho cận cảnh đạo cụ
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ), `DC07` (dựng thử 1 ms/lần vẽ)
- **Thiếu:**
  - `MAP_P33` bản đồ [bản đồ] — cảnh P33-S04, P33-S07. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P33-S02, P33-S06. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:buoc, SFX:trong; một phần: AMB:mua, MUS:dan_day; chưa có: SFX:but, SFX:chim, SFX:hoi_tho, SFX:vai.

### P34 — Hậu Trần – Đại thắng Bô Cô (năm 1407–1409, 55 phút)

Trận gắn vào phim: T54. Tài sản cần: 23; dùng lại ngay: 11; dùng có điều kiện: 3; mã tạm/engine: 5; có nhưng chưa đạt: 0; thiếu: 4.

- **Dùng lại:** `CV06`, `NV126`, `NV127`, `NV129`, `NV130`, `NV131`, `NV133`, `NV134`, `K19`, `K20`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `NV132` Trùng Quang Đế (Trần Quý Khoáng): dùng ngoài phim gốc (Excel ghi P35); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC50` Bô Cô (Nam Định): kịch bản: Cần kiểm S62/S63, địa danh BC50 và niên đại khi trình chiếu; | kịch bản: dùng BC50 theo Bible.
  - `BC51` Nghệ An – Hóa Châu: kịch bản: BC51 là không gian dân sự ước lệ không khẳng định vị trí. | dùng ngoài phim gốc (Excel ghi P35); kiểm trang phục/kiến trúc đúng thời kỳ
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC07` (dựng thử 1 ms/lần vẽ)
- **Thiếu:**
  - `MAP_P34` bản đồ [bản đồ] — cảnh P34-S05. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?luong:bao lương thực` bao lương thực [đạo cụ chưa có mã] — cảnh T54-S05, T54-S06. dựng mới bằng code: bao lương thực; cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
  - `?nen:nến` nến [đạo cụ chưa có mã] — cảnh T54-S07. dựng mới bằng code: nến; cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P34-S02, P34-S04, P34-S08, P34-S10, T54-S07. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:dam_dong, AMB:gio, AMB:nuoc, MUS:nen, SFX:binh_khi, SFX:trong; một phần: MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:but, SFX:chim, SFX:vai.

### P35 — Trùng Quang Đế – Đặng Dung mài gươm (năm 1409–1414, 50 phút)

Trận gắn vào phim: T55, T56. Tài sản cần: 18; dùng lại ngay: 11; dùng có điều kiện: 1; mã tạm/engine: 6; có nhưng chưa đạt: 0; thiếu: 0.

- **Dùng lại:** `CV06`, `NV125`, `NV132`, `NV133`, `NV134`, `NV135`, `K19`, `K20`, `BC51`, `V12`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `BC52` Doanh trại Trương Phụ (đêm): kịch bản: BC52 dùng nền đồ họa, không phục dựng doanh trại. | kịch bản: BC52 kiểm địa danh;
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ), `DC07` (dựng thử 1 ms/lần vẽ)
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:trong; một phần: AMB:mua, MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:bat, SFX:but, SFX:hoi_tho.

### P36 — Lam Sơn I – Dựng cờ (năm 1416–1418, 45 phút)

Trận gắn vào phim: T57. Tài sản cần: 19; dùng lại ngay: 7; dùng có điều kiện: 5; mã tạm/engine: 5; có nhưng chưa đạt: 1; thiếu: 1.

- **Dùng lại:** `CV06`, `NV136`, `NV137`, `NV138`, `K20`, `K21`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `CV01` Voi chiến bọc giáp: dùng ngoài phim gốc (Excel ghi P04, P15, P21, P33, P49); kiểm trang phục/kiến trúc đúng thời kỳ | thân 'elephant' cho kit K21
  - `NV141` Lê Ngân: dùng ngoài phim gốc (Excel ghi P40); kiểm trang phục/kiến trúc đúng thời kỳ | có thoại: cần bust + khẩu hình
  - `NV160` Mã Kỳ: dùng ngoài phim gốc (Excel ghi P42); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC53` Lũng Nhai: kịch bản: BC53/BC54 cần góc dân sự 1416–1418, bàn gốm và cast hai anh em riêng;
  - `BC54` Rừng Lam Sơn: kịch bản: BC53/BC54 cần góc dân sự 1416–1418, bàn gốm và cast hai anh em riêng; | kịch bản: dùng BC54 tượng trưng. | kịch bản: BC54 chỉ minh họa rừng Lam Sơn.
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC02` (dựng thử 1 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ)
- **Có nhưng chưa đạt kiểm tra:** `NV146` (asset_check CHƯA ĐẠT (điểm thấp nhất 6/10); dựng thử 1 ms/lần vẽ)
- **Thiếu:**
  - `MAP_P36` bản đồ [bản đồ] — cảnh P36-S08. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
- **Âm thanh:** có: AMB:gio, MUS:nen, SFX:binh_khi, SFX:trong; một phần: AMB:la, AMB:mua, MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:bat, SFX:but, SFX:chim, SFX:hoi_tho, SFX:vai.

### P37 — Lam Sơn II – Lê Lai cứu chúa (khoảng 1418–1419, 45 phút)

Trận gắn vào phim: T58. Tài sản cần: 17; dùng lại ngay: 7; dùng có điều kiện: 3; mã tạm/engine: 5; có nhưng chưa đạt: 0; thiếu: 2.

- **Dùng lại:** `CV06`, `NV136`, `NV138`, `K20`, `K21`, `V38`, `V39`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `CV01` Voi chiến bọc giáp: dùng ngoài phim gốc (Excel ghi P04, P15, P21, P33, P49); kiểm trang phục/kiến trúc đúng thời kỳ | thân 'elephant' cho kit K21
  - `BC53` Lũng Nhai: dùng ngoài phim gốc (Excel ghi P36); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC55` Núi Chí Linh: kịch bản: BC55 chỉ minh họa núi, cần variant không gian tưởng niệm và cast A/B;
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `MAP_P37` bản đồ [bản đồ] — cảnh P37-S04. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P37-S02. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, AMB:lua, MUS:im, MUS:nen; một phần: AMB:la, AMB:mua, MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:bat, SFX:but, SFX:chieng, SFX:chim, SFX:vai.

### P38 — Lam Sơn III – Những ngày Chí Linh (năm 1420–1423, 40 phút)

Trận gắn vào phim: T59. Tài sản cần: 22; dùng lại ngay: 6; dùng có điều kiện: 5; mã tạm/engine: 7; có nhưng chưa đạt: 1; thiếu: 3.

- **Dùng lại:** `CV06`, `NV136`, `NV140`, `K20`, `K21`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `CV01` Voi chiến bọc giáp: dùng ngoài phim gốc (Excel ghi P04, P15, P21, P33, P49); kiểm trang phục/kiến trúc đúng thời kỳ | thân 'elephant' cho kit K21
  - `NV160` Mã Kỳ: dùng ngoài phim gốc (Excel ghi P42); kiểm trang phục/kiến trúc đúng thời kỳ
  - `NV162` Trần Trí: dùng ngoài phim gốc (Excel ghi P41); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC54` Rừng Lam Sơn: kịch bản: Bàn sửa mái và gốm cần variant dân sự BC54.
  - `BC55` Núi Chí Linh: kịch bản: BC55 là núi Chí Linh, không thay mã.
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC02` (dựng thử 1 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC06` (dựng thử 0 ms/lần vẽ), `DC07` (dựng thử 1 ms/lần vẽ)
- **Có nhưng chưa đạt kiểm tra:** `NV146` (asset_check CHƯA ĐẠT (điểm thấp nhất 6/10); dựng thử 1 ms/lần vẽ)
- **Thiếu:**
  - `MAP_P38` bản đồ [bản đồ] — cảnh P38-S05. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?luong:bao lương thực` bao lương thực [đạo cụ chưa có mã] — cảnh P38-S07. dựng mới bằng code: bao lương thực; cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P38-S02, P38-S04, P38-S10. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, AMB:lua, AMB:nuoc, MUS:im, MUS:nen, SFX:buoc; một phần: AMB:mua, MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:bat, SFX:but, SFX:chim, SFX:tre, SFX:vai.

### P39 — Lam Sơn IV – Kế Nghệ An (năm 1424, 55 phút)

Trận gắn vào phim: T60, T61, T62. Tài sản cần: 26; dùng lại ngay: 8; dùng có điều kiện: 10; mã tạm/engine: 4; có nhưng chưa đạt: 0; thiếu: 4.

- **Dùng lại:** `CV06`, `NV136`, `NV139`, `NV144`, `NV159`, `NV161`, `K20`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `CV01` Voi chiến bọc giáp: dùng ngoài phim gốc (Excel ghi P04, P15, P21, P33, P49); kiểm trang phục/kiến trúc đúng thời kỳ | thân 'elephant' cho kit K21
  - `NV141` Lê Ngân: dùng ngoài phim gốc (Excel ghi P40); kiểm trang phục/kiến trúc đúng thời kỳ | có thoại: cần bust + khẩu hình
  - `NV145` Lê Văn An: dùng ngoài phim gốc (Excel ghi P44); kiểm trang phục/kiến trúc đúng thời kỳ | có thoại: cần bust + khẩu hình
  - `NV162` Trần Trí: dùng ngoài phim gốc (Excel ghi P41); kiểm trang phục/kiến trúc đúng thời kỳ
  - `K21` Nghĩa quân Lam Sơn (1418–1424): kịch bản: BC56/BC57 variant riêng theo địa danh và K21/K22 cần duyệt. | kịch bản: Cần duyệt mốc lịch và kit chuyển tiếp K21/K22;
  - `K22` Quân Lam Sơn chính quy (1425–1427): kịch bản: BC56/BC57 variant riêng theo địa danh và K21/K22 cần duyệt. | kịch bản: Cần duyệt mốc lịch và kit chuyển tiếp K21/K22; | kit dùng ngoài phim gốc (Excel ghi P40–P45)
  - `BC51` Nghệ An – Hóa Châu: dùng ngoài phim gốc (Excel ghi P35); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC56` Đa Căng – Trà Lân: kịch bản: BC56/BC57 variant riêng theo địa danh và K21/K22 cần duyệt. | kịch bản: Chỉ dùng BC56 tượng trưng, không khẳng định vị trí chính xác.
  - `BC57` Khả Lưu – Bồ Ải: kịch bản: BC56/BC57 variant riêng theo địa danh và K21/K22 cần duyệt.
  - `V27` Lũy đất: SAI NIÊN ĐẠI? V27 thuộc '1077', phim năm 1424 | engine chưa gắn module V vào sprite (rig tự vẽ vũ khí theo unit); module V dùng cho cận cảnh đạo cụ
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `GFX_TL_P39` trục năm / dòng thời gian [đồ họa] — cảnh P39-S03. đồ họa trục năm/dòng thời gian: thêm vào HUD (engine/hud.py chưa có hàm timeline)
  - `MAP_P39` bản đồ [bản đồ] — cảnh P39-S01. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?luong:bao lương thực` bao lương thực [đạo cụ chưa có mã] — cảnh T60-S02, T61-S02, T62-S02, T62-S03. dựng mới bằng code: bao lương thực; cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P39-S05. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:nen, SFX:binh_khi, SFX:buoc, SFX:trong; một phần: MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:bat, SFX:but, SFX:chim, SFX:tre, SFX:vai.

### P40 — Lam Sơn V – Tân Bình, Thuận Hóa (năm 1425, 45 phút)

Trận gắn vào phim: T63, T64. Tài sản cần: 25; dùng lại ngay: 9; dùng có điều kiện: 8; mã tạm/engine: 6; có nhưng chưa đạt: 1; thiếu: 1.

- **Dùng lại:** `CV06`, `NV136`, `NV141`, `NV142`, `K20`, `K22`, `CV15`, `CV17`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `CV01` Voi chiến bọc giáp: dùng ngoài phim gốc (Excel ghi P04, P15, P21, P33, P49); kiểm trang phục/kiến trúc đúng thời kỳ | thân 'elephant' cho kit K22
  - `NV140` Lê Sát: dùng ngoài phim gốc (Excel ghi P38, P43, P44, P45); kiểm trang phục/kiến trúc đúng thời kỳ | có thoại: cần bust + khẩu hình
  - `NV144` Đinh Lễ: dùng ngoài phim gốc (Excel ghi P39, P41, P42); kiểm trang phục/kiến trúc đúng thời kỳ
  - `NV145` Lê Văn An: dùng ngoài phim gốc (Excel ghi P44); kiểm trang phục/kiến trúc đúng thời kỳ | có thoại: cần bust + khẩu hình
  - `NV149` Lưu Nhân Chú: dùng ngoài phim gốc (Excel ghi P41, P44); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC49` Thành Tây Đô: kịch bản: BC49 variant nhà Minh chiếm giữ năm 1425, BC58 variant đời sống dân thường;
  - `BC51` Nghệ An – Hóa Châu: dùng ngoài phim gốc (Excel ghi P35); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC58` Tân Bình – Thuận Hóa: kịch bản: BC49 variant nhà Minh chiếm giữ năm 1425, BC58 variant đời sống dân thường;
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC02` (dựng thử 1 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ), `DC06` (dựng thử 0 ms/lần vẽ)
- **Có nhưng chưa đạt kiểm tra:** `NV147` (asset_check CHƯA ĐẠT (điểm thấp nhất 7/10); dựng thử 1 ms/lần vẽ)
- **Thiếu:**
  - `MAP_P40` bản đồ [bản đồ] — cảnh P40-S05. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:nen, SFX:buoc, SFX:trong; một phần: MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:but, SFX:chim, SFX:tre, SFX:vai.

### P41 — Lam Sơn VI – Ba đạo Bắc tiến (năm 1426, 45 phút)

Trận gắn vào phim: T65. Tài sản cần: 21; dùng lại ngay: 9; dùng có điều kiện: 5; mã tạm/engine: 4; có nhưng chưa đạt: 1; thiếu: 2.

- **Dùng lại:** `CV06`, `NV148`, `NV149`, `NV154`, `NV159`, `NV162`, `K20`, `K22`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `NV136` Lê Lợi: dùng ngoài phim gốc (Excel ghi P36, P37, P38, P39, P40, P43, P45); kiểm trang phục/kiến trúc đúng thời kỳ
  - `NV143` Nguyễn Xí: kịch bản: giữ NV144/NV143 ở tham chiếu nhưng không đặt trực tiếp tại trận, chưa dựng pha gốc. | dùng ngoài phim gốc (Excel ghi P42); kiểm trang phục/kiến trúc đúng thời kỳ
  - `NV144` Đinh Lễ: kịch bản: giữ NV144/NV143 ở tham chiếu nhưng không đặt trực tiếp tại trận, chưa dựng pha gốc.
  - `BC59` Ninh Kiều: kịch bản: Thiếu bối cảnh lớp học dân sự, bảng gỗ/thẻ giấy và binder hai vai, variant BC59/BC61 1426.
  - `BC61` Thành Đông Quan – Bồ Đề: kịch bản: Thiếu bối cảnh lớp học dân sự, bảng gỗ/thẻ giấy và binder hai vai, variant BC59/BC61 1426. | dùng ngoài phim gốc (Excel ghi P43, P45); kiểm trang phục/kiến trúc đúng thời kỳ
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC02` (dựng thử 1 ms/lần vẽ), `DC06` (dựng thử 0 ms/lần vẽ)
- **Có nhưng chưa đạt kiểm tra:** `NV147` (asset_check CHƯA ĐẠT (điểm thấp nhất 7/10); dựng thử 1 ms/lần vẽ)
- **Thiếu:**
  - `MAP_P41` bản đồ [bản đồ] — cảnh P41-S05. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P41-S02, P41-S04. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:buoc, SFX:trong; một phần: AMB:la, MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:but, SFX:chim, SFX:vai.

### P42 — Lam Sơn VII – Tốt Động, Chúc Động (năm 1426, 60 phút)

Trận gắn vào phim: T66. Tài sản cần: 25; dùng lại ngay: 10; dùng có điều kiện: 6; mã tạm/engine: 7; có nhưng chưa đạt: 1; thiếu: 1.

- **Dùng lại:** `CV06`, `NV143`, `NV144`, `NV154`, `NV159`, `NV160`, `K20`, `K22`, `V38`, `V39`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `CV01` Voi chiến bọc giáp: dùng ngoài phim gốc (Excel ghi P04, P15, P21, P33, P49); kiểm trang phục/kiến trúc đúng thời kỳ | thân 'elephant' cho kit K22
  - `NV136` Lê Lợi: dùng ngoài phim gốc (Excel ghi P36, P37, P38, P39, P40, P43, P45); kiểm trang phục/kiến trúc đúng thời kỳ
  - `NV137` Nguyễn Trãi: dùng ngoài phim gốc (Excel ghi P36, P43, P45); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC59` Ninh Kiều: dùng ngoài phim gốc (Excel ghi P41); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC60` Đồng lầy Tốt Động – Chúc Động: kịch bản: BC60 variant dân sự/hậu quả;
  - `BC61` Thành Đông Quan – Bồ Đề: dùng ngoài phim gốc (Excel ghi P43, P45); kiểm trang phục/kiến trúc đúng thời kỳ
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC02` (dựng thử 1 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ), `DC06` (dựng thử 0 ms/lần vẽ)
- **Có nhưng chưa đạt kiểm tra:** `NV147` (asset_check CHƯA ĐẠT (điểm thấp nhất 7/10); dựng thử 1 ms/lần vẽ)
- **Thiếu:**
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P42-S02, P42-S05, P42-S09, P42-S11. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:dam_dong, AMB:gio, AMB:nuoc, MUS:nen, SFX:binh_khi, SFX:buoc, SFX:trong; một phần: AMB:mua, MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:but, SFX:chim, SFX:hoi_tho, SFX:tre, SFX:vai.

### P43 — Lam Sơn VIII – Vây Đông Quan (năm 1427, 50 phút)

Trận gắn vào phim: T67, T68. Tài sản cần: 19; dùng lại ngay: 9; dùng có điều kiện: 3; mã tạm/engine: 5; có nhưng chưa đạt: 0; thiếu: 2.

- **Dùng lại:** `CV06`, `NV136`, `NV137`, `NV140`, `NV142`, `NV154`, `K20`, `K22`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `CV01` Voi chiến bọc giáp: dùng ngoài phim gốc (Excel ghi P04, P15, P21, P33, P49); kiểm trang phục/kiến trúc đúng thời kỳ | thân 'elephant' cho kit K22
  - `BC61` Thành Đông Quan – Bồ Đề: kịch bản: BC61 không gắn trạng thái chiếm thành;
  - `BC62` Thành Xương Giang: kịch bản: BC62 variant hạ thành khác BC65 trận về sau;
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC02` (dựng thử 1 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `GFX_TL_P43` trục năm / dòng thời gian [đồ họa] — cảnh P43-S03. đồ họa trục năm/dòng thời gian: thêm vào HUD (engine/hud.py chưa có hàm timeline)
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P43-S11. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:nen, SFX:buoc, SFX:trong; một phần: MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:bat, SFX:but.

### P44 — Lam Sơn IX – Chi Lăng (năm 1427, 60 phút)

Trận gắn vào phim: T69, T70, T71. Tài sản cần: 22; dùng lại ngay: 10; dùng có điều kiện: 6; mã tạm/engine: 3; có nhưng chưa đạt: 0; thiếu: 3.

- **Dùng lại:** `CV05`, `CV06`, `NV126`, `NV140`, `NV149`, `NV155`, `NV156`, `K20`, `K22`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `NV136` Lê Lợi: dùng ngoài phim gốc (Excel ghi P36, P37, P38, P39, P40, P43, P45); kiểm trang phục/kiến trúc đúng thời kỳ
  - `NV148` Phạm Văn Xảo: dùng ngoài phim gốc (Excel ghi P41); kiểm trang phục/kiến trúc đúng thời kỳ | có thoại: cần bust + khẩu hình
  - `NV150` Trần Lựu: kịch bản: Giữ NV150 theo Bible, ghi dị dạng tên; | có thoại: cần bust + khẩu hình
  - `BC62` Thành Xương Giang: dùng ngoài phim gốc (Excel ghi P43); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC63` Ải Chi Lăng – núi Mã Yên: kịch bản: BC63/BC64 variant di tích và phong cảnh trung tính, binder hai vai hư cấu.
  - `BC64` Lê Hoa (biên giới Vân Nam): kịch bản: BC63/BC64 variant di tích và phong cảnh trung tính, binder hai vai hư cấu.
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `GFX_TL_P44` trục năm / dòng thời gian [đồ họa] — cảnh P44-S11. đồ họa trục năm/dòng thời gian: thêm vào HUD (engine/hud.py chưa có hàm timeline)
  - `MAP_P44` bản đồ [bản đồ] — cảnh P44-S06, P44-S11. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `MAP_T70` bản đồ [bản đồ] — cảnh T70-S01. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:buoc, SFX:trong; một phần: MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:but, SFX:chim, SFX:tre, SFX:vai.

### P45 — Lam Sơn X – Xương Giang và Bình Ngô đại cáo (năm 1427–1428, 60 phút)

Trận gắn vào phim: T72, T73. Tài sản cần: 30; dùng lại ngay: 11; dùng có điều kiện: 11; mã tạm/engine: 5; có nhưng chưa đạt: 0; thiếu: 3.

- **Dùng lại:** `CV06`, `NV128`, `NV136`, `NV137`, `NV140`, `NV154`, `NV158`, `K20`, `K22`, `BC61`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `CV01` Voi chiến bọc giáp: dùng ngoài phim gốc (Excel ghi P04, P15, P21, P33, P49); kiểm trang phục/kiến trúc đúng thời kỳ | thân 'elephant' cho kit K22
  - `NV142` Trần Nguyên Hãn: dùng ngoài phim gốc (Excel ghi P40, P43); kiểm trang phục/kiến trúc đúng thời kỳ | có thoại: cần bust + khẩu hình
  - `NV143` Nguyễn Xí: dùng ngoài phim gốc (Excel ghi P42); kiểm trang phục/kiến trúc đúng thời kỳ | có thoại: cần bust + khẩu hình
  - `NV145` Lê Văn An: dùng ngoài phim gốc (Excel ghi P44); kiểm trang phục/kiến trúc đúng thời kỳ | có thoại: cần bust + khẩu hình
  - `NV149` Lưu Nhân Chú: dùng ngoài phim gốc (Excel ghi P41, P44); kiểm trang phục/kiến trúc đúng thời kỳ | có thoại: cần bust + khẩu hình
  - `NV156` Lương Minh: dùng ngoài phim gốc (Excel ghi P44); kiểm trang phục/kiến trúc đúng thời kỳ
  - `NV157` Lý Khánh: dùng ngoài phim gốc (Excel ghi P44); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC54` Rừng Lam Sơn: dùng ngoài phim gốc (Excel ghi P36, P38); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC62` Thành Xương Giang: dùng ngoài phim gốc (Excel ghi P43); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC65` Cánh đồng Xương Giang: kịch bản: BC65 variant Cần Trạm/Phố Cát chỉ ước lệ. | kịch bản: BC65 dùng chung Xương Giang, cần ghi chú minh họa vùng đồng bằng, không xác định chính xác Cần Trạm/Phố Cát.
  - `V27` Lũy đất: SAI NIÊN ĐẠI? V27 thuộc '1077', phim năm 1427–1428 | engine chưa gắn module V vào sprite (rig tự vẽ vũ khí theo unit); module V dùng cho cận cảnh đạo cụ
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC02` (dựng thử 1 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `GFX_TL_P45` trục năm / dòng thời gian [đồ họa] — cảnh P45-S04. đồ họa trục năm/dòng thời gian: thêm vào HUD (engine/hud.py chưa có hàm timeline)
  - `MAP_P45` bản đồ [bản đồ] — cảnh P45-S02. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P45-S11. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:nen, SFX:buoc, SFX:trong; một phần: MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:bat, SFX:but, SFX:chim, SFX:vai.

### P46 — Tây Sơn tam kiệt (năm 1771–1777, 45 phút)

Trận gắn vào phim: T74. Tài sản cần: 17; dùng lại ngay: 7; dùng có điều kiện: 3; mã tạm/engine: 5; có nhưng chưa đạt: 0; thiếu: 2.

- **Dùng lại:** `CV06`, `NV163`, `NV164`, `NV165`, `NV187`, `K23`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `CV01` Voi chiến bọc giáp: dùng ngoài phim gốc (Excel ghi P04, P15, P21, P33, P49); kiểm trang phục/kiến trúc đúng thời kỳ | thân 'elephant' cho kit K23
  - `K27` Quân Nguyễn Ánh: kịch bản: không có kit riêng quan quân chúa Nguyễn giai đoạn 1773, không thay bằng K27 quân Nguyễn Ánh.
  - `BC66` Ấp Tây Sơn – thành Quy Nhơn: kịch bản: Cần variant BC66 dân sự và phủ thành Châu Thành; | kịch bản: Kiểm BC66 tránh nhầm Đồ Bàn với phủ thành Châu Thành;
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC02` (dựng thử 1 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `P46_CHI`  [vai hư cấu chưa chốt] — cảnh P46(director), P46-S02, P46-S04, P46-S07, P46-S09. chờ chốt nhân vật và giọng vai (binding PENDING); không dùng giọng MC
  - `P46_EM`  [vai hư cấu chưa chốt] — cảnh P46(director), P46-S02, P46-S04, P46-S07, P46-S09. chờ chốt nhân vật và giọng vai (binding PENDING); không dùng giọng MC
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:nen, SFX:trong; một phần: MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:but, SFX:chieng, SFX:chim, SFX:tre, SFX:vai.

### P47 — Rạch Gầm – Xoài Mút (năm 1784–1785, 55 phút)

Trận gắn vào phim: T75. Tài sản cần: 22; dùng lại ngay: 8; dùng có điều kiện: 5; mã tạm/engine: 6; có nhưng chưa đạt: 0; thiếu: 3.

- **Dùng lại:** `NV164`, `NV187`, `K23`, `K24`, `CV15`, `CV17`, `V07`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `NV185` Chiêu Tăng: kịch bản: NV185/NV186 đối phương chỉ dùng bảng tên không lời.
  - `NV186` Chiêu Sương: kịch bản: NV185/NV186 đối phương chỉ dùng bảng tên không lời.
  - `K27` Quân Nguyễn Ánh: kịch bản: Kiểm K27 đúng hệ quân Nguyễn Ánh 1784–1785;
  - `BC67` Sông Mỹ Tho – Rạch Gầm, Xoài Mút: kịch bản: BC67 cần variant bến dân sự, thuyền chợ tĩnh, đồ đựng bằng tre;
  - `CV16` Thuyền độc mộc: dùng ngoài phim gốc (Excel ghi P07); kiểm trang phục/kiến trúc đúng thời kỳ | thuyền dân: CV16 với kit dân thường (K28), không lính
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC02` (dựng thử 1 ms/lần vẽ), `DC03` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `P47_CON`  [vai hư cấu chưa chốt] — cảnh P47(director), P47-S02, P47-S04, P47-S08, P47-S10. chờ chốt nhân vật và giọng vai (binding PENDING); không dùng giọng MC
  - `P47_ME`  [vai hư cấu chưa chốt] — cảnh P47(director), P47-S02, P47-S04, P47-S08, P47-S10. chờ chốt nhân vật và giọng vai (binding PENDING); không dùng giọng MC
  - `MAP_P47` bản đồ [bản đồ] — cảnh P47-S03, P47-S09. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
- **Âm thanh:** có: AMB:dam_dong, AMB:gio, AMB:nuoc, MUS:nen, SFX:trong; một phần: AMB:la, MUS:dan_day, MUS:sao_chu_de, SFX:mai_cheo; chưa có: SFX:but, SFX:chim, SFX:tre, SFX:vai.

### P48 — Quang Trung lên ngôi – Thần tốc (năm 1788, 50 phút)

Trận gắn vào phim: T76. Tài sản cần: 22; dùng lại ngay: 13; dùng có điều kiện: 0; mã tạm/engine: 4; có nhưng chưa đạt: 1; thiếu: 4.

- **Dùng lại:** `CV06`, `NV164`, `NV166`, `NV170`, `NV176`, `NV177`, `NV178`, `K23`, `K25`, `K26`, `K28`, `BC68`, `V38`
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ)
- **Có nhưng chưa đạt kiểm tra:** `BC69` (asset_check CHƯA ĐẠT (điểm thấp nhất 5/10); dựng thử 33 ms/lần vẽ)
- **Thiếu:**
  - `BAC_HA_CHA`  [vai hư cấu chưa chốt] — cảnh P48(director), P48-S02, P48-S04, P48-S09, P48-S11. chờ chốt nhân vật và giọng vai (binding PENDING); không dùng giọng MC
  - `BAC_HA_CON`  [vai hư cấu chưa chốt] — cảnh P48(director), P48-S02, P48-S04, P48-S09, P48-S11. chờ chốt nhân vật và giọng vai (binding PENDING); không dùng giọng MC
  - `MAP_P48` bản đồ [bản đồ] — cảnh P48-S01. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P48-S04. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:nen, SFX:buoc; một phần: MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:bat, SFX:but, SFX:chieng, SFX:vai.

### P49 — Hà Hồi – Ngọc Hồi (Tết Kỷ Dậu 1789, 60 phút)

Trận gắn vào phim: T77, T78, T79. Tài sản cần: 24; dùng lại ngay: 7; dùng có điều kiện: 6; mã tạm/engine: 6; có nhưng chưa đạt: 1; thiếu: 4.

- **Dùng lại:** `CV01`, `CV06`, `NV164`, `NV178`, `NV180`, `V13`, `V38`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `NV177` Lê Chiêu Thống: dùng ngoài phim gốc (Excel ghi P48, P50); kiểm trang phục/kiến trúc đúng thời kỳ
  - `K23` Quân Tây Sơn: kịch bản: BC71, kit K23/K25/K26 cần đối chứng mỹ thuật.
  - `K25` Quân Thanh (Lục doanh): kịch bản: BC71, kit K23/K25/K26 cần đối chứng mỹ thuật.
  - `K26` Quân Thanh (Bát kỳ): kịch bản: BC71, kit K23/K25/K26 cần đối chứng mỹ thuật.
  - `BC70` Đồn Hà Hồi: kịch bản: BC69 cần variant Gián Khẩu riêng, BC70/BC71 cần địa hình minh họa và cảnh dân sự. | kịch bản: Đồn BC70 cần duyệt mỹ thuật;
  - `BC71` Đồn Ngọc Hồi: kịch bản: BC69 cần variant Gián Khẩu riêng, BC70/BC71 cần địa hình minh họa và cảnh dân sự. | kịch bản: BC71, kit K23/K25/K26 cần đối chứng mỹ thuật.
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `MAP_T79`, `DC01` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC07` (dựng thử 1 ms/lần vẽ)
- **Có nhưng chưa đạt kiểm tra:** `BC69` (asset_check CHƯA ĐẠT (điểm thấp nhất 5/10); dựng thử 33 ms/lần vẽ)
- **Thiếu:**
  - `BAC_HA_CHA`  [vai hư cấu chưa chốt] — cảnh P49(director), P49-S02, P49-S08. chờ chốt nhân vật và giọng vai (binding PENDING); không dùng giọng MC
  - `BAC_HA_CON`  [vai hư cấu chưa chốt] — cảnh P49(director), P49-S02, P49-S08. chờ chốt nhân vật và giọng vai (binding PENDING); không dùng giọng MC
  - `MAP_P49` bản đồ [bản đồ] — cảnh P49-S01. viết spec bản đồ ước lệ (hud.tactical_map), không ranh giới hiện đại
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P49-S02. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:binh_khi, SFX:buoc, SFX:trong; một phần: MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:but, SFX:hoi_tho, SFX:tre, SFX:vai.

### P50 — Đống Đa – Thăng Long mùa xuân (Tết Kỷ Dậu 1789, 60 phút)

Trận gắn vào phim: T80, T81. Tài sản cần: 27; dùng lại ngay: 12; dùng có điều kiện: 6; mã tạm/engine: 5; có nhưng chưa đạt: 0; thiếu: 4.

- **Dùng lại:** `CV06`, `NV164`, `NV166`, `NV177`, `NV178`, `NV179`, `K23`, `K25`, `K26`, `K28`, `V38`, `V44`
- **Dùng có điều kiện (niên đại/ước lệ):**
  - `CV01` Voi chiến bọc giáp: dùng ngoài phim gốc (Excel ghi P04, P15, P21, P33, P49); kiểm trang phục/kiến trúc đúng thời kỳ | thân 'elephant' cho kit K23
  - `NV172` Đô đốc Long: kịch bản: NV172 Đô đốc Long, chưa giải tranh luận đồng nhất Đặng Tiến Đông/Đặng Văn Long;
  - `BC71` Đồn Ngọc Hồi: dùng ngoài phim gốc (Excel ghi P49); kiểm trang phục/kiến trúc đúng thời kỳ
  - `BC72` Đồn Khương Thượng – gò Đống Đa: kịch bản: BC72/73 cần variant địa danh và hậu quả phi giao chiến;
  - `BC73` Cầu phao sông Hồng: kịch bản: Giữ BC73 và ID T81.
  - `CV16` Thuyền độc mộc: dùng ngoài phim gốc (Excel ghi P07); kiểm trang phục/kiến trúc đúng thời kỳ | thuyền dân: CV16 với kit dân thường (K28), không lính
- **Mã tạm đã dựng / do engine vẽ:** `QC01` (dựng thử 1 ms/lần vẽ), `GFX_CARD`, `DC01` (dựng thử 0 ms/lần vẽ), `DC04` (dựng thử 0 ms/lần vẽ), `DC05` (dựng thử 0 ms/lần vẽ)
- **Thiếu:**
  - `BAC_HA_CHA`  [vai hư cấu chưa chốt] — cảnh P50(director), P50-S02, P50-S09, P50-S12. chờ chốt nhân vật và giọng vai (binding PENDING); không dùng giọng MC
  - `BAC_HA_CON`  [vai hư cấu chưa chốt] — cảnh P50(director), P50-S02, P50-S09, P50-S12. chờ chốt nhân vật và giọng vai (binding PENDING); không dùng giọng MC
  - `GFX_TL_P50` trục năm / dòng thời gian [đồ họa] — cảnh P50-S13. đồ họa trục năm/dòng thời gian: thêm vào HUD (engine/hud.py chưa có hàm timeline)
  - `?noi_that:đồ nội thất (án thư, sập)` đồ nội thất (án thư, sập) [đạo cụ chưa có mã] — cảnh P50-S02, P50-S09, T81-S04. dựng mới bằng code: đồ nội thất (án thư, sập); cần mã trong Excel (sheet Vu_khi hoặc sheet đạo cụ mới)
- **Âm thanh:** có: AMB:dam_dong, AMB:gio, AMB:nuoc, MUS:im, MUS:nen, SFX:trong; một phần: MUS:dan_day, MUS:sao_chu_de; chưa có: SFX:bat, SFX:but, SFX:chim, SFX:tre, SFX:vai.

