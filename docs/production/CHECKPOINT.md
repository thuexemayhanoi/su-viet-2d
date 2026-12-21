# Checkpoint sản xuất — nối tiếp phiên sau

Cập nhật: 21/12/2026 04:45 UTC. Nhánh: `claude/exciting-faraday-oofhm1`.

## Trạng thái chung

| Hạng mục | Trạng thái |
|---|---|
| MP4 đạt trong 50 phim | **1/50**: P01 PASS 21/12 05:40 (45,00 phút = Matrix; −14,1 LUFS, −2,8 dBTP; 591 khối SRT, ASR lệch trung vị 0,17 s; xem: camera 8, ánh sáng 8, giọng 8, tiếng 8), đã gửi chủ dự án. Lô đang chạy trên 5 máy (xem "Lệnh dựng lô"); máy chính đang làm P02. Phim máy 2–5 đã gửi trước các bản sửa 21/12 sẽ được dựng lại phần cũ và gửi lại. |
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
setsid nohup nice -n 5 python3 tools/film_batch.py --from P01 --to P10 --jobs 3 --no-asr --overlap > out/films/batch_stdout.log 2>&1 < /dev/null &
python3 tools/film_batch.py --status          # phim nào xong / lỗi ở bước nào
tail -f out/films/batch.log
```

Mỗi phim: plan → voice (VieNeu-TTS + nhận dạng kiểm) → render (checkpoint theo đoạn) → mix → qa (`--phone-video`) → nghe lại bằng ASR (`tools/asr_sync_check.py`). Phim đã QA tự động đạt thì lô bỏ qua. Phim lỗi được ghi lại rồi lô làm phim sau; chạy lại lô là thử lại.

Sau khi phim xong: xem khung đầu/giữa/cuối, điểm cắt, khung điện thoại (`out/films/<P>/qa/`), đọc `qa/asr_sync.json`, ghi điểm bằng `film_build.py review <P> --camera … --light … --voice … --audio …`, gửi MP4 + SRT cho chủ dự án, cập nhật `MANIFEST.csv` và file này.

Đoạn nào đã có `out/films/<phim>/seg/<id>.done.json` với băm khớp thì được giữ. Băm gồm `RENDERER_VERSION` của bộ dựng và, với tài sản ghi trong `engine/assets/revisions.json`, số bản sửa của tài sản đó.
- Đổi cách dựng: tăng `RENDERER_VERSION` trong `engine/film_scene.py` hoặc `engine/battle_adapter.py` (mọi đoạn của bộ dựng đó dựng lại).
- Sửa hình một tài sản: tăng số của mã đó trong `engine/assets/revisions.json` (chỉ đoạn có mã đó dựng lại). Không cần đổi `RENDERER_VERSION`.
- `python3 tools/film_build.py fresh <P>` cho biết MP4 còn khớp mã hiện hành không; `film_batch.py` dùng lệnh này nên phim đã xong mà cũ sẽ tự dựng lại phần cũ rồi phối lại.
- Sau mỗi lần push sửa engine/tài sản: báo 4 phiên máy dựng dừng lô, `git pull --ff-only`, chạy lại lô của mình.

Sửa ngày 21/12 sau khi máy 2 chấm P11 FAIL:
1. `161519c` cảnh trận nội thất (palace/temple/tomb, Nội cảnh) hoặc mức 0 không có quân/cờ chuyển sang film_scene (126/559 cảnh).
2. `396dea3` BC21: mây vẽ thành các đĩa rời nên lúc hoàng hôn trông như nhiều mặt trời; nay một khối liền (`revisions.json` BC21=2; chỉ P11–P13 bị ảnh hưởng).
3. `745d34a` battle-4: cảnh phong cảnh mức 0–1 có cụm dân/thuyền gọn cạnh cờ, khung rộng nhắm vào người (zoom 2,2–2,6, bám người đi), chỉ một khung toàn cảnh mở. Dry-run 559/559 cảnh đạt.
4. `679230e` lệnh `fresh` và tự dựng lại phim cũ trong lô.
5. `4030f3d` mây một khối ở 10 bối cảnh khác (BC01 BC12 BC23 BC30 BC36 BC37 BC54 BC59 BC64 BC65); sprite NV chừa chỗ người cưỡi ngựa/voi (hết cụt đầu tướng trên ngựa); khung đôi không chủ thể giữ đầu người cao nhất trong khung.
6. `797afb3` đời sống nền: 247 cảnh chỉ có lời dẫn MC (~805 phút) trước là phong cảnh trống. Nay có 1 người đứng + 2 người đi ngang chậm (lính gác ở thành/trại/đồn/ải, dân thường ở làng/đồng/rừng). Bỏ qua nội cảnh, bối cảnh nước ngoài (`LIFE_FOREIGN`), sông/biển và cảnh đã có người nói. Băm đoạn có thêm `LIFE_VERSION` (`engine/film_scene.py`), nên đổi số đó chỉ dựng lại các đoạn cảnh toàn lời dẫn.
7. `31030d0` NV149 Lưu Nhân Chú: khung cận cổ ngắn, vai tròn có giáp vai, trọn chóp nón. Tài sản có nón cao khai `META["bust_room"]`. `revisions.json`: NV149, P41-S03, P44-S02.
8. `b7e743c` nhịp "Thẻ <tên nhân vật>" hiện thẻ tên ở shot đầu của nhịp, giữ cách gọi khác sau "/" (vd. "Lý Triện / Lê Triện"). Băm có `CARD_VERSION`: 27 cảnh, 87 phút, P32–P50.
9. Cảnh đêm T19-S07 (P11) dựng lại 21/12 không còn tối (độ sáng trung bình 115–118/255); mục này đóng.
10. `ae46a79` 39 tài sản NV nhận `draw(..., armed=False)`: cảnh trong nhà cất vũ khí (P01-S09 trước đó Trọng Thủy chĩa gươm về phía Mỵ Châu). Bản `armed=True` giống bản cũ từng điểm ảnh. `revisions.json`: 16 cảnh trong nhà, 48 phút (P01 P02 P03 P05 P06 P08 P09 P14 P15 P23).
11. `6df7102` bản gộp theo báo cáo P11 (máy 2) và P31 (máy 4): mây BC47 một khối (`revisions.json` BC47=2); trục năm hết khung trống ~0,5 s đầu nhịp; cảnh toàn lời dẫn ở sông/biển có thuyền lớn có người chèo, ở cung điện có hai lính gác (nhãn băm `life-1+boat1` / `+guard1`, chỉ các đoạn đó dựng lại); trận phong cảnh: khung "thở" nhắm giữa các cụm thay cho toàn cảnh trống, khung rộng nhắm người zoom 2,6/2,8. Phần trận không đổi băm: chỉ áp cho đoạn dựng mới. P01 có 3 đoạn bị ảnh hưởng (T02-S10, S13, S14) → dựng lại rồi gửi lại.
12. `cad18d0` theo báo cáo P41 (máy 5): (a) cảnh trận cắm cờ, không dàn dựng, lời dẫn nói quân ta (nghĩa quân, đạo quân, tiến ra…) mà nhịp hình không có quân → đưa các nhóm phe A của trận gốc lên hình, cờ đi giữa đạo quân (khóa băm `march-1`, chỉ 28 cảnh trận, 22 phim, 52,5 phút: P05 P07 P13 P15 P19 P20 P21 P24 P25 P26 P28 P29 P30 P37 P38 P39 P41 P42 P43 P44 P45 P49); (b) dân thường trong cảnh trận khác màu áo và nón lá/khăn/búi theo số thứ tự (không đổi băm); (c) phụ đề hiển thị "Sử Việt 2D", lời đọc vẫn "hai đê" (P20 P36 P41 P46); `fresh` báo cũ khi SRT khác bản sinh lại → lô tự mix lại. Tiêu đề mở đầu nằm giữa khung (0,36–0,64 H), không chồng vùng phụ đề: giữ nguyên.
13. `0861647` theo bảng khung P02 (máy chính): cảnh trận không giao tranh mà nhịp hình nói vòng người, hàng người, dân, chợ… → cảnh phong cảnh có ba cụm người ở ba lớp sâu; cảnh dàn dựng có vòng người sau vai diễn và một cụm xa. Khóa băm `crowd-1` chỉ khi luật thật sự thêm người: 55 đoạn, 71 phút, 21 phim (P01 P02 P03 P04 P05 P06 P07 P08 P10 P12 P13 P23 P27 P29 P30 P40 P43 P45 P46 P47 P50). Máy chính khởi động lại lúc ~06:39 (mất tiến trình, dữ liệu còn); lô chạy lại 07:14.
14. `d8ce555` + `b8795ba` chữ trên màn hình (OST): 1.161 nhịp hình kiểu "Chữ/Thẻ/Bảng/Tên/Mốc/Nhãn/Tựa" (822 ở cảnh phim, 339 ở cảnh trận) trước đây không hiện gì. Claude API (2 lô Batch qua `api_budget.py ost-submit`, 2,13 USD) soạn chữ chỉ từ nhịp hình + lời dẫn của cảnh → `screenplay/onscreen_text.json` (1.060 nhịp có chữ: bảng 885, nhãn 97, tựa 78; còn lại "none"). Kiểm tự động: mọi số và tên viết hoa trên bảng phải có trong nhịp/lời dẫn → 0/1.060 lỗi (bộ kiểm đã thử bắt số/tên bịa). Vẽ: bảng giấy góc trên trái (dưới chú thích địa danh, trên phụ đề), giữ ≤ 9 s (nhãn 14 s, tựa 6,5 s), ẩn ở bản đồ/trục năm/khung cận mặt; ở cảnh trận thay thẻ chữ cũ của bộ chuyển trận. Khóa băm `ost-1:<crc>` chỉ ở cảnh có chữ: ~569 đoạn, ~1.470 phút (≈60 % thời lượng) → phim đã dựng sẽ dựng lại phần đó.
15. `10600f1` theo báo cáo P22 (máy 3): (a) sông lúc hoàng hôn/đêm: chỉnh màu làm mặt nước ngả tím/cam nên bộ dò dải nước trả rỗng → mất thuyền chèo, cò, thuyền lớn đời sống nền; nay dò trên bản vẽ ban ngày cùng bối cảnh (`Stage.water_fallback`), đêm không đặt cò. Khóa băm `water-1:<giờ>` chỉ 34 đoạn, 108 phút, 16 phim (P06 P07 P13 P18 P19 P20 P21 P22 P24 P25 P26 P27 P31 P39 P40 P47). (b) trận ở bối cảnh không có nước (T35 ở BC36 thành thị) không đặt nhóm thuyền của trận gốc (thuyền nằm trên cỏ); khóa `noboat-1` chỉ P22-S08__T35-S03. Khung đã xem: P22-S05, P06-S03, P19-S12, T35-S02/S03.
16. `84fb5e4` theo bảng khung P02 (máy chính): bản đồ khai cửa sổ trải nhiều nhịp (`META.scene_windows`) trước đây tính diễn tiến theo từng nhịp → cùng sơ đồ vẽ lại từ trang trống ở mỗi nhịp (P02-S07: 4 lần trong 144 s, như ảnh tĩnh lặp). Nay diễn tiến liền theo cả cửa sổ (hiện dần ~3/4 cửa sổ), không chồng nhãn năm lên thẻ năm của bản đồ. Khóa `mapwin-1` chỉ 7 đoạn, 21 phút: P01-S05 P02-S07 P15-S07 P16-S04 P16-S10 P17-S02 P17-S11. P01 (đã gửi v4) sẽ gửi lại sau khi dựng lại P01-S05.
17. `76e7d53` theo báo cáo P11, P12, P21, P31, P41 (camera 7–7,5: khung tĩnh lặp): (a) khung phong cảnh không người (thuyền/chân trời/cò/mặt đất) lặp lại trong cảnh nay đổi cỡ khung ×1/×1,22/×0,86, lệch bên và kiểu chuyển động (lia/đẩy vào) mỗi lần lặp; khung rộng không người lia, đẩy vào, lùi ra, nâng máy theo lượt; nhịp chữ/bảng trên phong cảnh không người máy trôi chậm (`camvar-1`). (b) nhãn góc cũ trùng nội dung bảng chữ (cùng năm hoặc cùng tên hai chữ) mờ đi khi bảng hiện (`ostdup-1`). (c) BC15, BC21, BC41, BC60 (sông/đầm không có dải nước ngang) có người đi lại trên bãi (`life-1+shore1`). Hợp 437 đoạn ≈ 1.410 phút (máy 1: 231, máy 2: 316, máy 3: 307, máy 4: 282, máy 5: 274). Mỗi máy chạy lại lô từ phim đầu sau lượt hiện tại. Còn mở: nội cảnh đêm tối (P11, P12), nhãn "Phủ Đại La" P11-S05, quân nhỏ khung rộng T19-S07/S08 và T65-S03/S04, khung đầu bản đồ P12-S05 giấy trống.
18. `d42739a` theo báo cáo P11 (máy 2: nội cảnh đêm tối): (a) câu ánh sáng "sáng dịu/trời sáng/ban ngày/nắng/ánh ngày/sáng rõ/trời trong" nay dựng ban ngày, "sắp sáng/rạng sáng/tảng sáng/trời hửng" dựng rạng đông; trước đây rơi về giờ mặc định của bối cảnh (BC20 "Đêm" → P11-S09 "Sáng dịu trên sân thành" thành đêm, L 55–63 → 103–117). (b) đêm ở cung điện/đền/lăng: lớp tối nhẹ hơn, có ánh đèn (P11-S05 L 66–76). Khóa `light-2:<giờ>` chỉ 31 đoạn, 86 phút: P01 P05 P06 P10 (máy chính), P11 P14 P15 P19 P20 (máy 2), P37 (máy 4), P46 P48 (máy 5). Nhãn "Phủ Đại La" ở P11-S05 (cảnh Nam Hán đặt ở BC20) là lựa chọn bối cảnh của kịch bản, ghi chú duyệt, không đổi ID.
19. `9159d8a` theo báo cáo P11, P41 và bảng khung P03 (quân nhỏ khung rộng): ở bãi thưa (vài người cầm cờ, một tốp, một người cưỡi ngựa) khung cao/rộng cũ để người cao 5–10 % khung, khung gần như toàn cỏ. Nay khung cao trên bối cảnh (`high_set`) giữ người ≥ 22 % chiều cao khung; khung cao phong cảnh (`high`) nhắm vào nhóm người/cờ gần điểm nhìn nhất (không lặp nhóm trong 60 s) và giữ ≥ 17 %; khung toàn quân/khung cao nhóm trên bãi thưa (< 24 người) ≥ 15 %. Bãi đông quân giữ nguyên khung rộng. Khóa `figmin-1` 291/433 đoạn trận, 490 phút (máy 1: 63 đoạn 63 phút, máy 2: 53/80, máy 3: 55/109, máy 4: 55/109, máy 5: 65/129). Khung đã xem: T04-S01/S03 (P03), T19-S07 (P11), T65-S03 (P41), T21-S05 (P13), T01-S01 (P01).
20. `a3fb43e` (gói 3, thay figmin-1). Kiểm trước P04 cho thấy khung rộng/vista/cờ trung ở bãi thưa vẫn để người ~8–12 % khung. Nay: (a) khung rộng/cao/vista phong cảnh nhắm vào nhóm người/cờ (nhóm của điểm nhìn, không có thì nhóm gần nhất; không lặp cùng kiểu khung + nhóm trong 60 s) và giữ người ≥ 18 % (rộng), ≥ 20 % (cao, vista, cờ trung, cận nhóm), tính theo chiều cao vẽ thật của người (`figmin-2`); (b) theo báo cáo P32 (T50-S07): khung cận/phản ứng trên người đứng cạnh người cưỡi ngựa/voi trước để ngựa che tiền cảnh, mất đầu người cưỡi; nay nới khung vừa đủ giữ đầu người cưỡi (sàn 0,15 H/m) (`tallcast-1`). Hợp 386/433 đoạn trận, 631 phút: máy 1: 106 đoạn 106 phút (P01 5, P02 8, P03 5, P04 18, P05 15, P06 15, P07 23, P08 6, P09 4, P10 7); máy 2: 63 đoạn 93 phút (P11 4, P12 2, P13 10, P14 4, P15 11, P16 6, P17 7, P18 6, P19 6, P20 7); máy 3: 68 đoạn 135 phút (P21 6, P22 5, P23 1, P24 8, P25 7, P26 7, P27 8, P28 11, P29 11, P30 4); máy 4: 69 đoạn 137 phút (P31 2, P32 11, P33 9, P34 7, P35 7, P36 4, P37 4, P38 4, P39 13, P40 8); máy 5: 80 đoạn 159 phút (P41 5, P42 10, P43 7, P44 12, P45 9, P46 3, P47 6, P48 2, P49 19, P50 7). Khung đã xem: T05-S01/S06/S13, T06-S01 (P04), T21-S02/S12 (P13), T50-S07 (P32).
21. `1d837b3` (gói 4) theo báo cáo P41 (máy 5, ánh sáng 7,5: nắng ngày phẳng đều, ít chiều sâu). Ngoại cảnh ban ngày (sáng/trưa, ít mây, không mưa; không áp cho nội cảnh, cung điện, đền, lăng) nay có bóng mây mềm trôi trên mặt đất (chu kỳ 75 s, không phủ trời, bỏ qua khung chèn), phía nắng sáng hơn, phía kia tối hơn, đáy khung và đỉnh trời đậm hơn. 'Ánh ấm cuối ngày' (và 'chạng vạng', 'ngả bóng', 'nắng tắt', 'sẩm') nay dựng thành chiều thay vì sáng (P41-S12). Khóa `day-1` 263 đoạn film_scene, 682 phút: máy 1: 31 đoạn 85 phút (P01 5, P02 6, P03 4, P04 3, P05 3, P06 2, P07 1, P08 3, P09 3, P10 1); máy 2: 44/147; máy 3: 41/145; máy 4: 39/131; máy 5: 56/174. Khung đã xem: P41-S01/S03/S05/S12, P05-S02 (đèo), P18-S01 (sông), P45-S13 (rừng), P26-S03 (phố).
22. `567ca9f` + `194fcb9` (gói 5). (a) Theo bảng khung P04 (T05-S08, ~1150–1165 s): đàn voi phía sau tướng cưỡi ngựa mất bành và người trên lưng voi ở mép trên. Nới khung cận nay xét cả nhóm quân voi/tướng ngựa/kỵ cung (trước chỉ nhân vật), từ khung vừa s ≥ 0,1; khung phóng theo cỡ người và khung thấp/vừa nhắm một nhóm khi trận có voi/ngựa lùi máy vừa đủ giữ đầu cao nhất (không dưới sàn cỡ người hay 60 % zoom gốc) (`tallarmy-1`, 219 đoạn trận, 362 phút). (b) Theo báo cáo P31 (T49-S02 ~1785–1822 s, cận xen kẽ hai người trông như một khung đứng): chuỗi cận/phản ứng ≥ 12 s ở cảnh có ≥ 2 nhóm nhân vật chen một khung hai người (`closerun-1`, 209 đoạn, 328 phút). Hợp hai khóa: 318/433 đoạn trận, 514 phút: máy 1: 98 đoạn 98 phút (P01 12, P02 6, P03 3, P04 16, P05 13, P06 11, P07 22, P08 8, P09 2, P10 5); máy 2: 45/69 (P11 1, P12 2, P13 6, P14 3, P15 6, P16 4, P17 6, P18 5, P19 5, P20 7); máy 3: 58/115 (P21 6, P22 3, P23 1, P24 8, P25 6, P26 5, P27 7, P28 10, P29 8, P30 4); máy 4: 56/111 (P31 2, P32 8, P33 7, P34 4, P35 4, P36 4, P37 4, P38 2, P39 15, P40 6); máy 5: 61/122 (P41 4, P42 7, P43 6, P44 10, P45 7, P46 2, P47 5, P48 1, P49 16, P50 3). Khung đã xem: T05-S08 (P04), T49-S02 (P31). Máy 1 khởi động lại lô từ P05 sau khi P05-S01..S03 dựng xong để đoạn trận P05 dùng gói 5.
23. `4a1c6c5` (gói 6) theo kiểm trước P06. Đêm ngoài trời không đèn dựng bằng film_scene có độ sáng trung bình ~30/255 (cảnh trận đêm ~55): nay bỏ lớp hạ tối, vignette nhẹ hơn, nâng phơi sáng ×~1,45 (đen giữ đen); P06-S07 35→57, T10-S01 30→49. 'Sáng …' đứng đầu chữ ánh sáng nay là buổi sáng (P06-S11 'Sáng yên, mặt nước phản vàng' ở BC14 mặc định đêm từng dựng thành đêm trăng). Khóa `moon-1` 53 đoạn film_scene, 145 phút: máy 1: 14 đoạn 26 phút (P03 1, P04 1, P06 3, P07 9); máy 2: 5/13 (P16 3, P18 1, P19 1); máy 3: 5/17 (P23 1, P27 2, P28 1, P30 1); máy 4: 16/47 (P31 1, P32 1, P33 3, P35 3, P36 3, P37 3, P39 2); máy 5: 13/42 (P43 1, P46 6, P48 4, P49 2). Đính chính số của gói 4 (khóa `day-1`, đếm theo đúng tệp đạo diễn từng đoạn, gồm cả cảnh trận dựng bằng film_scene): 264 đoạn, 769 phút; máy 1: 41/97, máy 2: 63/174, máy 3: 46/155, máy 4: 45/143, máy 5: 69/200.
24. `b736e33` + `3051040` + `b7e16fc` (gói 7). (a) Theo báo cáo P24 (máy 3, P24-S07): bức thư trong khung chèn vẽ thành cuốn sổ trên đất trống; nay chữ "thư" (trừ binh thư, văn thư, thư tịch, sổ, chiếu thư) vẽ tờ giấy gấp ba, giấy tờ cận ngoài trời đặt trên chiếu cói (`letter-1`, 13 đoạn). (b) Cùng báo cáo, khung ~2099,5 s (cuối P24-S07): vòng tai lính quần chúng QC01 ôm mắt sau trông như kính một mắt → tai dời ra sau đầu; vai nữ / khăn quấn / tóc bạc đội nón thì khăn vấn khuất dưới nón (trước vẽ đè lên nón) (`qcear-1`, cảnh có vai QC01 ở khung cận hoặc khung trung 1–3 người, 171 đoạn). (c) BC41 Vạn Kiếp – Lục Đầu: sáu nhánh sông hội về một điểm chân trời kèm sáu đường kẻ thẳng trông như bản đồ; nay là vùng nước hợp lưu rộng có hai cù lao, ba nhánh lùi xa, ba nhánh tiến lại (revisions BC41=2, 22 đoạn: P24, P28, P29). (d) Theo kiểm P05: mi và mày Bà Triệu (NV021) dính nhau thành dải đen như đeo kính; nay nét theo tỉ lệ đầu, mày cao hơn (revisions NV021=2, 13 đoạn P05). Hợp: 209 đoạn, 630 phút: máy 1: 65 đoạn 180 phút (P02 6, P03 5, P04 5, P05 14, P06 7, P07 7, P08 2, P09 10, P10 9); máy 2: 35/103 (P11 8, P12 2, P13 1, P15 8, P16 3, P17 4, P18 3, P19 3, P20 3); máy 3: 55/173 (P21 5, P22 6, P23 4, P24 9, P25 3, P26 5, P27 2, P28 12, P29 7, P30 2); máy 4: 34/114 (P31 3, P32 3, P33 3, P34 4, P35 3, P36 5, P37 3, P38 4, P39 3, P40 3); máy 5: 20/60 (P41 4, P42 4, P43 4, P44 2, P45 6). Khung đã xem: P24-S07 t=40/176/178/179,5 (dựng thử), BC41 sáng/chiều, NV021 toàn thân/cận. P05 dựng lại 14 đoạn trước khi giao.
- Gộp sửa thành một bản rồi mới báo các máy dừng lô (máy 2 đề nghị: mỗi lần dừng mất ~10 phút).

Thử nghiệm sửa engine làm trong worktree riêng `/home/user/dev-wt` (nhánh cục bộ `dev-life`), rồi cherry-pick sang nhánh sản xuất khi đã xong, để không đổi tệp dưới lô đang chạy.

## Ước lượng máy

Trên container 4 nhân này: giọng (TTS fp32 + nhận dạng kiểm) khoảng 2,8 giây máy cho mỗi giây lời; cảnh trận khoảng 12 giây CPU cho mỗi giây phim 720p. Cả 50 phim cần khoảng 100 giờ máy, nên phải chia nhiều phiên.

## Việc tiếp theo, theo thứ tự

1. Theo dõi lô P01→P50; xem và chấm từng phim xong, gửi chủ dự án, cập nhật MANIFEST.
2. Cải thiện còn mở (không chặn lô): hai biến thể khung đôi còn giống nhau; tên "Hoằng" đọc gần "Hoàng". Phụ đề số năm đã đổi sang chữ số (`tools/vi_numerals.py`).
3. 11 trận còn chặn vì dữ liệu Excel (xem trên): cần chủ dự án quyết; lô vẫn dựng theo kịch bản hiện có.
4. Sau 50/50: gói SEO (SRT, JPG thumbnail, JSON metadata) cho từng phim; hỏi nơi lưu.
