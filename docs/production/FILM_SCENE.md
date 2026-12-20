# Bộ dựng cảnh phim không phải trận — `engine/film_scene.py`

Dựng các cảnh **không phải trận** (triều đình, trại, làng, bờ sông, lời dẫn trên phong cảnh,
nhân vật đối thoại) từ kế hoạch đạo diễn + kịch bản văn học ra **video không tiếng** (H.264,
yuv420p). Cảnh trận (`battle_ref`) vẫn đi `engine.render` / `engine.battle_adapter`.
Chạy hoàn toàn trên CPU, không gọi API, không sinh giọng.

`RENDERER_VERSION` (trong `engine/film_scene.py`, hiện `film_scene-2026.12.20-5`) được **tăng tay**
mỗi khi đổi cách dựng hình; bộ ráp phim đưa nó vào mã băm checkpoint từng đoạn. `render_scene`
trả lại giá trị này trong khóa `renderer_version`.

## Tệp

| Tệp | Vai trò |
|---|---|
| `engine/film_scene.py` | API `render_scene`, `SceneRenderer` (lập shot, máy quay, diễn xuất, chữ trên khung, bản đồ, trục năm), bảng biến thể bối cảnh, CLI |
| `engine/film_stage.py` | Nền bối cảnh BC đa lớp (parallax 2.5D, đệm lớp tĩnh, tham số biến thể), đọc chữ ánh sáng → `LightProfile`, chỉnh màu `Grade`, nạp tài sản theo mtime |
| `engine/film_cast.py` | Diễn viên NV, khẩu hình theo âm tiết tiếng Việt, biểu cảm theo câu, bộ đệm sprite có ánh sáng nướng sẵn, hình người trung tính khi thiếu tài sản |
| `engine/film_props.py` | Cận đạo cụ: dùng tài sản `engine/assets/props/DC01–DC08`, thiếu thì vẽ thủ tục |
| `engine/film_map.py` | Sơ đồ ước lệ động: mốc theo lời dẫn, hàng cọc, con nước, thuyền, nhãn theo khung tránh nhau |
| `tests/test_film_scene.py` | 24 kiểm thử nhanh (độ phân giải nhỏ) |

Không sửa `engine/render.py` hay module V3 nào; chỉ **đọc** `engine/hud.py` (`title_card`,
`caption`), `engine/core.py`, `engine/rig.py` (hình người dự phòng) và tài sản trong `engine/assets/`.

## Giao diện (cho bộ ráp phim)

```python
from engine.film_scene import render_scene, load_film, find_scene, RENDERER_VERSION
plan, lit = load_film("P13")                   # đọc lại JSON mỗi lần gọi, không cache lời thoại
sp, ls = find_scene(plan, lit, "P13-S02")
res = render_scene(plan, sp, ls, "out/p13/S02.mp4", res=(1280, 720), fps=24,
                   start_ms=None, end_ms=None, cue_timing=None, stills=None)
# res: {"scene","start_ms","end_ms","duration_s","frames","warnings","shots_rendered",
#       "renderer_version","out","stills","ms_per_frame","elapsed_s"}
```

- `film_plan` = `screenplay/director/films/Pxx.json`; `scene_plan` = một phần tử `scenes`;
  `literary_scene` = cảnh cùng id trong `screenplay/films/Pxx.json`.
- `start_ms` / `end_ms`: mốc **tuyệt đối trên phim** (ms) để dựng một đoạn con; bị kẹp vào
  `[scene.start_ms, scene.end_ms]`. Số khung = `round((end−start)·fps/1000)`; thời lượng đúng bằng
  đoạn đó (ffprobe: 12,000000 s / 288 khung; 14,000000 s / 336 khung).
- `cue_timing`: `{vid: (start_s, end_s)}` theo **giây tuyệt đối trên phim** (cùng đồng hồ với
  `voice_cues.start_ms/1000`); nhận cả `{"start_s","end_s"}` và `{"start_ms","end_ms"}`. Miệng chỉ
  mấp máy trong cửa sổ đó. Dạng dict nhận thêm **`"pieces"`** = danh sách đoạn TTS thật
  `[{"text","start_ms","end_ms"}]` (đúng như `voice_manifest.json` → `cue_timing[seg][i].pieces`):
  miệng khép giữa các đoạn, và sơ đồ động khớp từ khóa trong từng đoạn (chính xác hơn ước theo âm
  tiết trên cả cue). **Đề nghị** `tools/film_build.py` `renderer_call` gửi kèm: 
  `{"start_ms": c["start_ms"], "end_ms": c["end_ms"], "pieces": c.get("pieces")}`. Không có `pieces`
  vẫn chạy (sai lệch mốc sơ đồ ≈ ±1 s ở S04).
- `stills=[giây…]`: giây **tính từ đầu đoạn dựng**; ghi PNG thay video. `out_mp4` là thư mục →
  `<thư mục>/<scene>_t<giây trong cảnh>.png`; là `.mp4` → `<tên>_t….png`.
- Lỗi rõ ràng: cảnh `battle_ref` → `ValueError`; khoảng rỗng → `ValueError`; ffmpeg lỗi → `RuntimeError`.
- **Tất định**: cùng thời điểm luôn ra cùng khung, kể cả giữa các tiến trình khác nhau (không dùng
  `hash()` của Python — giá trị đó đổi theo `PYTHONHASHSEED`), nên dựng lại một đoạn lỗi khớp
  mối nối với đoạn bên cạnh (có kiểm thử).

## CLI

```bash
python -m engine.film_scene P13 P13-S01 --stills 5,20 --out out/scene_tests/
python -m engine.film_scene P13 P13-S02 --start-ms 253000 --end-ms 266000 --out out/scene_tests/s02.mp4
python -m engine.film_scene P13 P13-S02 --cue-timing out/p13/cue_timing.json --out out/p13/S02.mp4
# --res 1280x720  --fps 24 ; in ra JSON kết quả
```

## Bối cảnh và biến thể

- Thứ tự ưu tiên tham số biến thể của BC: trường `setting_variant` của cảnh (chuỗi hoặc dict, ở kế
  hoạch đạo diễn hoặc kịch bản văn học) → bảng `SCENE_STAGE` trong `film_scene.py` → mặc định.
  Bảng hiện tại (theo `docs/production/ASSETS_P13.md` mục 3): S01 BC22 `lang`; S03/S04/S06 BC22
  `calm`; S02/S07 BC21 `lau`; S09 BC23 `noi_that` + `den=True`.
- Đổi bối cảnh giữa cảnh, **từ một nhịp trở đi**: trường `setting` (+ `setting_variant`) ở nhịp của
  kế hoạch đạo diễn, hoặc bảng `BEAT_STAGE`. Hiện có: P13-S11 nhịp “Núi và đồng tượng trưng cho
  Hoa Lư” → BC24 “Kinh đô Hoa Lư” đến hết cảnh. Mỗi lần đổi bối cảnh có chú thích địa danh mới.
- Tài sản BC không nhận tham số biến thể → vẽ hình mặc định + cảnh báo.
- Nên chuyển hai bảng này vào dữ liệu kịch bản (trường `setting_variant`/`setting`) khi làm P01–P50.

## Dựng gì trên khung

- **Nền**: 4 lớp sky/far/mid/near, parallax theo độ sâu, sương không khí quanh chân trời; lớp tĩnh
  được đệm, lớp có chuyển động vẽ lại 8 hình/giây. Ánh sáng đọc từ chữ `light` của cảnh (bình minh/
  sáng/trưa/chiều/đêm, mây xám, mưa, đèn/đuốc, viền sáng…) → màu không khí, hướng nắng, viền sáng
  nhân vật, tia nắng mờ, quầng đèn, vignette.
- **Đời sống nền**: thuyền dân (CV16) trên đường nước trống, cò (CV11), chim, gợn sáng mặt nước,
  sương, bụi nắng, mưa — luôn có chuyển động, không có khung đứng hình.
- **Diễn viên**: người nói (`voice_cues`/`lines`), `visible_dialogue_candidates`, nhân vật được nhắc
  tên trong nhịp, nhóm “Quân lính” khi có lời hô tập thể. Thở, đung đưa, nghiêng người theo nhịp nói,
  gật ở dấu câu, quay mặt về người đang nói, liếc ra xa khi chỉ có lời dẫn. Khẩu hình X/A/E/I/O/U/F
  theo nguyên âm chính từng âm tiết, biểu cảm theo nghĩa câu (người nghe nhại nhẹ buồn/vui).
- **Máy quay** theo danh sách shot của đạo diễn (wide / medium / close / high, `move`,
  `framing_profile`):
  - thoại: **chuỗi shot thoại liền nhau trong một nhịp được cắt lại theo mốc lời thật** (`cue_timing`):
    cắt ngay trước người nói mới (−0,3 s) hoặc 0,5 s sau khi lời dứt; không shot nào dài quá 6,5 s
    (`MAX_DIALOGUE_SHOT`), mảnh ngắn nhất 1,8 s. Vai mỗi mảnh: người đang nói (khung đơn, cỡ luân
    phiên trung ↔ cận theo người), khung đôi khi cùng người nói tiếp (vẫn thấy người nói) và định kỳ
    nhắc lại không gian, mặt người nghe trong lúc lặng; hai cận liền nhau cùng người đổi thành trung
    cảnh. Shot không có thoại giữ nguyên thời lượng của kế hoạch đạo diễn;
  - khung đôi ↔ khung đơn người nói ↔ khung phản ứng người nghe, có khoảng nhìn;
    khung đơn không để ai bị mép cắt nửa người (thử zoom/khoảng nhìn, không được thì “cheat” không
    vẽ người ngoài khung — vẫn tính người đó cho hướng nhìn);
  - cận người: tượng bán thân, nền mờ sâu trường ảnh — nền dựng ở 1/3 độ phân giải với máy rộng hơn
    (≤ 1,55×) và chỉ mờ nhẹ, nên còn nhận ra lau/sông/trời (bản -3 phóng nhầm 4× → sọc ngang); cận đạo cụ (insert) đặt tài sản DC trên mặt
    phẳng (sàn gỗ nội cảnh / bờ đất), hai cỡ insert luân phiên, xen cận phản ứng khi nhịp cận dài;
  - lời dẫn trên phong cảnh: khung thuyền / chân trời / cò / mặt đất theo bố cục 1/3, máy trôi chậm,
    máy bám thuyền khi `smooth_follow`;
  - quy tắc cắt: hai shot liền nhau không gần trùng khung (đổi cỡ cảnh/hướng trôi), không ai bị mép
    cắt nửa người ở đầu/cuối shot; `dissolve_candidate` hòa tan 0,6 s.
- **Bản đồ**: nhịp `graphic` có “bản đồ”/“sơ đồ” vẽ `engine/assets/maps/MAP_<phim>.py` (preset theo
  chú thích `"preset" (Pxx-Syy)` trong docstring, rồi chữ trùng tựa preset: S04 → `cua_song`,
  S10 → `thoi_ky`). Thiếu tài sản → cảnh rộng + cảnh báo. Tựa preset ở shot đầu và cuối nhịp, chú
  thích (`note`, vd “Sơ đồ ước lệ, không theo tỉ lệ”) ở **mọi** shot sơ đồ — cả hai vẽ theo khung
  hình nên máy đẩy không cắt mất.
  - **Sơ đồ động** (`engine/film_map.py`) khi spec có `zones` + `channel` (S04 `cua_song`): mốc lấy từ
    từ khóa trong lời dẫn của nhịp (“cọc… cửa biển” → hàng cọc hiện lần lượt 3 hàng, đầu bịt sắt;
    “triều lên” → mũi tên con nước vào, cọc chìm dưới gợn nước; “thuyền nhẹ… giả thua… nhử” → hai
    thuyền nhẹ ra cửa rồi quay vào, ba thuyền giặc từ biển theo vào qua hàng cọc; “triều rút… nhô
    lên… mắc lại” → mũi tên lật ra biển, cọc nhô lên, thuyền giặc trôi ra và dừng ở hàng cọc). Chỉ ký
    hiệu, không thương vong. Máy: shot đầu rộng → đẩy dần về khu cọc; shot giữa cận khu cọc + cửa
    sông (đẩy đến lúc mắc cọc rồi lùi chậm); shot cuối lùi về toàn sơ đồ. Nhãn (tên sông, biển, hàng
    cọc, con nước, thuyền) vẽ theo khung với cỡ chữ cố định, xếp tránh nhau/tránh thuyền, giữ chỗ cũ
    khi còn trống (cỡ chữ ~3,7 % chiều cao khung, đọc được ở 360p). Dải chú thích “ước lệ” hiện dần
    một lần ở đầu nhịp rồi giữ liên tục qua các lần cắt (bản -5). Tài sản bản đồ chỉ vẽ nền: khi vẽ, spec của preset được thay tạm bằng bản bỏ
    tựa/chú thích/nhãn/khu cọc rồi **trả lại ngay** (không sửa file tài sản).
- **Trục năm**: `engine/assets/graphics/GFX_TL_<phim>.py`, preset theo đuôi mã cảnh (S03, S10, S11).
  Nhịp `graphic` có “mốc/trục/thời gian”, có năm/nhãn khớp mốc hoặc chữ của dải băng → hiện suốt
  nhịp (nhịp chỉ nhắc một vài tên, vd “Trưng Vương, Vạn Xuân”, chỉ hiện các mốc đó). Nhịp thường có
  “mốc/trục” và ≥2 năm (S03 “Mốc 931, 937, 938”) → hiện ở shot đầu nhịp, shot đó dựng rộng để dải chữ
  (10–50% chiều cao) không che mặt. Không có tài sản → trục năm dự phòng tự vẽ ở nửa trên khung.
- **Chữ trên khung** (chỉ những loại này; lời dẫn/thoại đi SRT riêng): thẻ tựa phim ở cảnh đầu,
  chú thích địa danh (+ năm khi nhịp lúc đó ghi đúng một năm) ở đầu cảnh và mỗi lần đổi bối cảnh
  (`hud.caption`, không chồng lên trục năm/bản đồ), thẻ tên nhân vật khi nhịp ghi “Tên …”, chú thích
  năm cho nhịp `graphic`, trục năm, bản đồ, và **nhãn hư cấu** “Cảnh tái dựng · lời thoại hư cấu” ở
  góc trên phải suốt cảnh `label == "dramatization"` hoặc trong cửa sổ mỗi lời thoại có nhãn
  “hư cấu nghệ thuật” (đọc được ở 360p, không che mặt, vị trí cố định).
- Không máu me; không chữ giả làm sử liệu (DC05/DC06 để trắng).
- **Nội thất / cảnh đời thường**: khi bối cảnh là nội cảnh và tài sản NV có vẽ vũ khí (`_weapon(`),
  bộ dựng xin `draw(..., armed=False)`; tài sản chưa có tham số này → vẽ mặc định + cảnh báo
  “tài sản nhân vật NVxxx chưa có tham số draw(..., armed=…)”. Hiện NV054 (Ngô Quyền) chưa có →
  S09 vẫn thấy đao tuốt trong nhà (cần tài sản thêm `armed=True` và bỏ `_weapon(...)`/cung khi False).

## Tài sản thiếu

Tài sản được nạp lại theo mtime mỗi lần dựng. Thiếu/lỗi: nhân vật → hình người trung tính thời kỳ
(rig) theo binh chủng; bối cảnh → nền thủ tục; đạo cụ DC → hình vẽ thủ tục trong `film_props.py`;
bản đồ → cảnh rộng; trục năm → trục dự phòng. Mỗi trường hợp ghi một dòng trong `warnings`
(“thiếu tài sản nhân vật NV999 …”, “thiếu tài sản bối cảnh BC_NOPE …”). P13: `warnings` rỗng ở mọi cảnh.

## Tốc độ đo được (1280×720, 24 fps, một nhân CPU, `nice -n 10 taskset -c 0`, ffmpeg cùng nhân)

| Đoạn | Chỉ dựng hình | Gồm mã hóa ffmpeg |
|---|---|---|
| P13-S01 0–12 s (BC22 `lang`, tựa phim, phong cảnh rộng) | — | 39,4 ms/khung |
| P13-S01 95–107 s (máy bám thuyền, làng ven sông) | — | 47,0 ms/khung |
| P13-S02 283–297 s (BC21 `lau`, thoại khung đơn/đôi) | — | 55,0 ms/khung |
| P13-S09 40–52 s (BC23 `noi_that`, đèn, insert bát nước) | — | 51,5 ms/khung |
| P13-S11 25–37 s (trục năm → BC24 Hoa Lư) | — | 28,6 ms/khung |
| P13-S04 765–771 s (sơ đồ cửa sông, bản -3 tĩnh) | 24,7 ms/khung* | 35,1 ms/khung* |
| P13-S03 / S08 (bối cảnh mặc định) | 26,5–26,8 ms/khung* | 39,9 ms/khung* |
| Bản -4/-5: P13-S02 253–265 s (nhiều cận, nền cận đã sửa) | — | 48,5 ms/khung |
| Bản -4/-5: P13-S02 295–307 s (đơn/đôi/cận xen kẽ) | — | 49,8 ms/khung |
| Bản -4/-5: P13-S04 770–782 s (sơ đồ động: cọc, triều, thuyền) | — | 35,9 ms/khung |
| Bản -4/-5: P13-S09 3040–3052 s (nội thất, NV054) | — | 51,3 ms/khung |
| `film_build render … --jobs 2` (2 tiến trình, máy dùng chung): X1 66,5 s / X2 41,0 s | — | 44,6 / 29,2 ms/khung (thời gian tường ÷ số khung) |

\* đo trước khi bật biến thể bối cảnh. Mục tiêu ≤ 60 ms/khung đạt ở mọi đoạn đã đo; biến thể `lau`
(lau lay ở hai lớp) nặng nhất. Một cảnh 4 phút (5 760 khung) ≈ 4–5,5 phút trên một nhân.
Khung tĩnh (`--stills`) chậm hơn (~160–190 ms) vì bộ đệm còn nguội.

## Kiểm thử

`python -m unittest discover -s tests -v` — `tests/test_film_scene.py` kiểm (bản -4 thêm: shot thoại
≤ 6,5 s và người đang nói có trong khung ở S02/S07/S09; nền cận khớp đúng vùng sân khấu; sơ đồ động
S04 khớp mốc lời dẫn, vai máy rộng→đẩy→rộng, khung giữa shot đổi theo thời gian, spec tài sản không
bị đổi; miệng khép giữa các đoạn TTS; tham số `armed` chỉ gửi khi tài sản nhận): khẩu hình âm tiết,
miệng chỉ động trong cửa sổ thoại, ghi đè `cue_timing` (3 dạng), đọc ánh sáng, PNG đúng cỡ, khung
không đen/đơn sắc và có chuyển động, tất định trong một tiến trình và giữa hai tiến trình khác
`PYTHONHASHSEED`, nhãn hư cấu (S01 không, S02 cả cảnh, S03 theo lời), bản đồ S04, trục năm S11/S03
(không chồng chú thích, shot S03 dựng rộng), đổi bối cảnh sang BC24, biến thể `lang` và trường
`setting_variant` thắng bảng, `RENDERER_VERSION` trong kết quả, không cắt nhảy, từ chối cảnh trận và
khoảng rỗng, dự phòng thiếu tài sản, MP4 con 1 s: h264, yuv420p, không luồng tiếng, đúng thời lượng.

## Giới hạn còn lại (đánh giá thật)

- Bối cảnh vector phẳng: khi zoom sâu (khung đơn z≈2,5) còn mảng màu lớn ít chi tiết; ở BC22 `lang`
  khung cò zoom sâu có thân tre tiền cảnh dựng giữa khung. Cảnh lời dẫn không người ở BC23/BC24
  (S10, S11) chỉ có vài bố cục — đủ chuyển động nhưng ít hình ảnh mới.
- Diễn xuất dựa vào tư thế `idle` của tài sản: chưa chớp mắt, chưa quay đầu riêng (chỉ lật cả người),
  chưa đi/ngồi/cầm đồ; cận “tay cầm bát” chỉ là bát đặt trên mặt phẳng.
- Khung đơn dùng “cheat” giấu người kia khi không tránh được mép cắt — kiểu hoạt hình, nhưng là gian
  lận liên tục vị trí.
- Ánh sáng: đúng giờ trong ngày và hướng nắng; cảnh trời xám chỉ khác cảnh nắng ở mức nhẹ; chưa có
  bóng đổ theo hướng nắng ngoài bóng tiếp đất.
- Nhịp `graphic` dạng chữ không khớp trục năm/bản đồ (vd “Tên Ngô Quyền trên nền chữ sử”) vẫn là cảnh
  rộng bối cảnh (theo luật chỉ cho phép chú thích địa danh/năm, thẻ tựa).
- `SCENE_STAGE`/`BEAT_STAGE` là bảng sản xuất cho P13; phim khác cần trường dữ liệu tương ứng.
