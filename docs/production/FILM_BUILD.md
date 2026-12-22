# Bộ ráp phim `tools/film_build.py`

Ráp một phim P01–P50 (hoặc pilot P13) từ kế hoạch đạo diễn qua năm bước, mỗi bước có checkpoint. Chạy hoàn toàn trên CPU,
`nice 10`, không gọi API trả phí. Giọng chỉ từ VieNeu-TTS offline; preset giọng nội bộ **Ngọc Linh**, thương hiệu trong lời dẫn **Sử Việt**.

Mã nguồn: `tools/film_build.py` (lệnh), `tools/film_audio.py` (trộn tiếng từng đoạn, master), `tools/film_srt.py`
(tách câu cho TTS, phụ đề), `tools/film_cast.py` (bảng giọng VieNeu cho vai). Kiểm thử: `tests/test_film_build.py`.

## Lệnh

| Lệnh | Việc làm | Mã thoát khi chặn |
|---|---|---|
| `plan Pxx [Pyy …]` | `out/films/Pxx/plan.json`: danh sách đoạn theo thứ tự (cảnh phim + từng cảnh của trận tham chiếu), mốc tuyệt đối, loại bộ dựng, danh sách cue. Tổng phải **đúng phút Matrix** (Excel `bible/…xlsx`, sheet Phim, đối chiếu `data/films.json`), cảnh liền nhau, trận đúng độ dài. | 3 |
| `voice Pxx [--no-asr] [--allow-pending-gate]` | VieNeu `lines` cho mọi cue (MC "Ngọc Linh", vai theo `film_cast.CAST_TABLE`), đo WAV thật, sha256, khớp mốc; `voice_manifest.json`. | 4 BLOCKED_VOICE, 2 QA VieNeu, 6 tràn lời, 7 cổng giọng |
| `render Pxx [--segments a,b] [--jobs N] [--force] [--stills 0,5,30]` | dựng từng đoạn ra `seg/<seg_id>.mp4`, kiểm thời lượng/khung/giải mã, đánh dấu `seg/<seg_id>.done.json`. `--segments` nhận seg_id, id cảnh hoặc id cảnh cha (ví dụ `P13-S05` = cả trận T21). `--stills` chỉ xuất PNG vào `stills/<seg_id>/`, không checkpoint. | 5 BLOCKED_RENDERER |
| `mix Pxx [--jobs N] [--allow-pending-gate]` | nối hình (stream copy khi mọi đoạn cùng thông số H.264), trộn tiếng từng đoạn, master −14 LUFS / ≤ −1,5 dBTP đo trên AAC, ghép `Pxx.mp4` (faststart, `comment=Giọng đọc tạo bằng AI (VieNeu-TTS)`, audio `language=vie`) và `Pxx.srt`. | 2, 4, 6, 7 |
| `qa Pxx [--phone-video] [--no-frames]` | kiểm bản cuối (bảng dưới), khung hình kiểm, cập nhật `docs/production/MANIFEST.csv` (chỉ `mp4_minutes`, `export_path`, `qa_status`). | 2 nếu QA máy hỏng |
| `review Pxx --camera 8 --light 8 --voice 8 --audio 8 --reviewer "…" [--notes …]` | ghi điểm **người** đã xem và nghe bản cuối (`review.json`, kèm sha256 MP4); đạt khi mọi điểm ≥ 8. | |
| `pilot [--steps plan,voice,render,mix,qa] [--jobs N] [--spec spec.json] [--no-asr]` | pilot P13 2–3 phút → `out/films/PILOT_P13/PILOT_P13.mp4` + `.srt`. Không tính vào 50 phim, không ghi MANIFEST. | |
| `status` | bảng 50 phim + pilot: số đoạn, giọng, đoạn đã dựng, phút MP4, trạng thái QA, cổng giọng. | |

Thứ tự bắt buộc cho một phim: `plan → voice → render → mix → qa → (người xem) review`. `render` chạy được trước `voice`
(dùng mốc kế hoạch) nhưng các đoạn phim có thoại sẽ dựng lại sau khi có mốc giọng thật, vì mốc thoại nằm trong băm tham số.

Biến môi trường: `FILM_BUILD_OUT` (thư mục ra, mặc định `out/films`), `VIENEU_PY`, `VIENEU_SCRIPT`,
`FILM_BUILD_VOICE_GATE` (tệp cổng giọng, mặc định `docs/production/VOICE_GATE.md`), `FILM_BUILD_MANIFEST`,
`FILM_BUILD_RENDERERS` (thay bộ dựng khi kiểm thử: `film_scene=mod:func,battle=mod:func`).

## Cổng giọng MC

`voice` và `mix` của P01–P50 đọc mục "Trạng thái cổng" trong `docs/production/VOICE_GATE.md` (chữ đậm đầu tiên). Chưa
`PASS` (ví dụ `PENDING_LISTEN`) thì dừng với mã 7; `--allow-pending-gate` chỉ để làm bản xem trước và được ghi
`gate.override` trong manifest. Pilot được dựng khi cổng chưa đạt, nhưng `qa_status` của pilot là
`AUTO_PASS_VOICE_PENDING_LISTEN` (không bao giờ `PASS`) cho tới khi cổng giọng được chủ dự án chấm ≥ 8/10.
`voice_manifest.json` ghi `voice_qa_status` lấy từ cổng, không lấy từ QA máy.

## Cổng QA thương hiệu lời TTS (22/12/2026)

Bắt buộc thực hiện mục 5 của `docs/MC_VOICE_GUIDE.md` cho P01–P50, cả phim đã giao và phim mới. Kiểm toàn bộ cue thực sự được đọc và SRT, ưu tiên intro/outro; thay tên MC cũ bằng **Sử Việt**, giữ nguyên preset/nhãn nội bộ Ngọc Linh. Lỗi `BRAND_TTS` hoặc thiếu bằng chứng kiểm bản cuối chặn giao như phim hoàn chỉnh, kể cả phim đã đủ điểm. Cổng giọng preset đã duyệt vẫn giữ nguyên; đây là cổng QA nội dung bổ sung, không phải thay đổi giá trị `PASS` lịch sử trong `VOICE_GATE.md`. Khi sửa phim cũ, chỉ thu lại câu đổi qua cache, giữ hình stream copy nếu phù hợp; nếu phụ đề ghi cứng/timing làm hình khác, chỉ dựng đoạn cần thiết. QA lại MP4 mới và lưu checkpoint. Không tự render lại cả phim, không tự đăng YouTube.

## Giọng (VieNeu-TTS)

- Kiểm nguồn trước khi sinh: Python của venv VieNeu, `vieneu_tts.py` (`VIENEU_SCRIPT` → plugin đã đồng bộ → `~/.claude/skills`),
  lệnh `voices` (phải có "Ngọc Linh" và mọi giọng vai cần dùng), lệnh `doctor`, khóa model trong
  `~/.vieneu-tts/models/manifest.json`, sha256 tệp preset `voices_v3_turbo.json` và dấu vân tay mục "Ngọc Linh"
  (sha256 JSON đã sắp khóa). Thiếu bất kỳ thứ gì → `BLOCKED_VOICE`, không có giọng dự phòng.
- Thông số như mẫu cổng giọng: `--precision fp32 --temperature 0.5 --seed 7 --speed 1.0 --retries 2 --asr`
  (ASR có thể tắt bằng `--no-asr`). Không kéo giãn hay nén tiếng.
- Mỗi cue được tách câu (`film_srt.tts_pieces`, ≤ 180 ký tự/câu), id `<vid>__pNN`; một lần gọi `lines` cho cả phim
  (một lần nạp model). Bộ đệm theo câu của VieNeu (`voice/tts/.cache`) giúp chạy lại sau sự cố chỉ sinh câu còn thiếu;
  `voice/tts/done.json` giữ khóa của toàn bộ danh sách câu + thông số + khóa model.
- Giọng VieNeu ghi trong `qa_report.json` phải trùng giọng yêu cầu, nếu không là `BLOCKED_VOICE`. Câu QA `fail` → mã 2.
- Câu của một cue nối lại thành `voice/cues/<vid>.wav` với nghỉ 0,30 s; manifest ghi độ dài thật, sha256 từng câu và cue.

### Khớp mốc (cue_timing)

Mỗi cue **neo ở mốc bắt đầu kế hoạch**. Tiếng thật thường ngắn hơn khe kịch bản (~40 %), phần còn lại là nền/nhạc.
Nếu tiếng dài hơn khe: đẩy cue sau vào khoảng lặng phía sau (cách tối thiểu 0,35 s); nếu chạm cuối đoạn (chừa 0,35 s)
thì kéo các cue trước lùi lại trong cùng đoạn (đầu đoạn chừa 0,25 s). Không đủ chỗ → ghi `overruns`, mã 6, và `mix` từ
chối. Không bao giờ cắt lời. `cue_timing[seg_id]` có `start_ms/end_ms` theo hệ mốc của kế hoạch cảnh (tuyệt đối trên
phim với cảnh phim, tính từ đầu trận với cảnh trận) và `seg_start_s/seg_end_s` tính từ đầu đoạn.

## Bộ dựng và hệ mốc

| Bộ dựng | Hàm | `start_ms/end_ms` | `stills` | Mốc thoại |
|---|---|---|---|---|
| cảnh phim | `engine.film_scene.render_scene` | tuyệt đối trên phim | giây từ đầu khoảng dựng | `cue_timing={vid: {start_ms, end_ms}}` tuyệt đối trên phim |
| cảnh trận | `engine.battle_adapter.render_battle_scene` | tính từ đầu **cảnh** trận | giây từ đầu cảnh trận | không truyền |

Chỉ truyền `start_ms/end_ms` khi đoạn là khoảng con (pilot). Tham số không có trong chữ ký hàm thì không truyền.
Phiên bản bộ dựng = `RENDERER_VERSION`/`__version__` của module, nếu không có thì sha256 tệp module.

## Bố cục checkpoint (`out/films/<film>/`)

```
plan.json                      kế hoạch (tự lập lại khi sha256 kịch bản nguồn đổi)
voice/tts/                     lines.json, <vid>__pNN.wav, dur.json, qa_report.json, vieneu.log, .cache/, done.json
voice/cues/<vid>.wav           cue đã nối câu
voice_manifest.json            nguồn giọng, thông số, cổng, cue (WAV, sha256, độ dài, mốc), cue_timing, overruns
seg/<seg_id>.mp4               đoạn hình (không tiếng)
seg/<seg_id>.done.json         params_hash, bộ dựng + phiên bản, thời lượng, kích thước tệp, cảnh báo, nhật ký sự kiện
seg/<seg_id>.events.json       nhật ký trận (mốc 0 = đầu đoạn) cho SFX; seg/<seg_id>.script.json
seg/.tmp/<seg_id>/             thư mục tạm khi đang dựng (bị xóa khi xong)
audio/seg/<seg_id>.wav|.json   tiếng đã trộn của đoạn (+0,5 s đuôi hòa sang đoạn sau), khóa băm
audio/voice_qa.wav             rãnh chỉ có lời (16 kHz) để kiểm phụ đề
audio/audio.m4a                AAC đã master
<film>.mp4, <film>.srt         bản giao
mix.json, qa.json, review.json
qa/frames, qa/phone, qa/phone_subs, qa/contact_cuts.jpg, qa/contact_subs.jpg, qa/<film>_360p_subs.mp4
```

Một đoạn được coi là xong khi `done.json` có `params_hash` khớp băm hiện hành (đoạn, kế hoạch cảnh, cảnh văn học, mốc
thoại nếu bộ dựng nhận, độ phân giải, fps, phiên bản bộ dựng) và kích thước MP4 khớp. Lỗi một đoạn không làm mất đoạn
khác; chạy lại chỉ dựng đoạn thiếu/cũ. Đoạn được ghi vào `.tmp` rồi mới `os.replace`, nên không có MP4 dở dang.

## Trộn tiếng (tools/film_audio.py)

- Mỗi đoạn: MC (RMS lời −20 dBFS, giữa), vai (−20,5 dBFS, vang nhẹ, lệch trái/phải ±0,18 theo người nói), tiếng quân hô
  (−21 dBFS, vang 0,35); trận: SFX theo nhật ký sự kiện (chép logic `engine/audio.cmd_mix`: va chạm, tên, súng, pháo,
  nước, ngựa, voi, tù và, trống theo cường độ); nền theo `audio_direction` + preset bối cảnh (nước, gió, lửa, đám
  đông, phòng) và các lớp foley/nền/nhạc phụ ở mục dưới; nhạc ngũ cung (`pentatonic_pad`), tắt khi hướng âm thanh ghi
  "không nhạc"; "nhạc ngừng/dừng/nghỉ/lùi khi đối thoại" hạ nhạc thêm 16 dB dưới thoại; "tắt nền khi nhân vật nói" hạ
  nền thêm 10 dB dưới thoại.
- Hạ nền khi có lời: −14 dB SFX/nhạc, −10 dB nền; tiếng hô −4 dB dưới lời. Nền vào/ra 0,5 s hòa giữa các đoạn;
  cuối phim nền tắt 1,5 s. Lời không bị làm mờ.
- Master như `engine/audio.py`: nén + limiter trước, loudnorm hai lượt (I −14, TP −2, LRA 11, linear), limiter 0,7;
  mã hóa AAC 256 kbps 48 kHz stereo rồi đo lại trên AAC và chỉnh gain (tìm nhị phân) tới khi đỉnh thật ≤ −1,5 dBTP.
- `AUDIO_VERSION = film_audio/2` (đổi khi thêm foley): checkpoint trộn cũ (`audio/seg/*.json`) tự trộn lại một lần.
  Marker đoạn lưu `spec` gồm `sounds` (mã âm đã kích hoạt) và `foley` (lệnh từng lớp) để soát.

### Lớp tiếng theo hướng âm thanh (`tools/film_foley.py`)

Tổng hợp thủ tục bằng numpy/scipy trên CPU, không mẫu tải về, không API, không TTS. Mỗi lớp có bộ sinh số riêng từ
(seed đoạn, tên lớp) nên trộn lại ra đúng từng mẫu và thêm/bớt lớp này không đổi lớp khác. Tiếng động (SFX) ưu tiên
rơi vào khoảng lặng lời (đường bao lời 100 Hz); hơi thở chỉ đặt trong khoảng lặng. Foley/nền mới qua lọc thấp 8 kHz
bậc 4 (không hiss > 10 kHz) và lọc cao 30 Hz (không DC).

| Mã | Từ khóa (có dấu; cụm không dấu tương ứng cũng nhận) | Cách làm | Mức trước khi hạ dưới lời |
|---|---|---|---|
| `SFX:bat` | bát, chén, đĩa, gốm, sành, chum, ấm trà/ấm đất; bát gỗ; đồng chạm; rót, bát nước; "đặt" | mode gốm (tỉ lệ 1 : 2,71 : 5,15) + tiếng chạm, nảy; bát gỗ ngắn; đồng có phách; rót = dòng chảy + bọt khí cao dần | đỉnh −26 dBFS, ~3 lần/phút |
| `SFX:but` | bút, nét bút, mực, viết chữ; giấy, âm giấy, lá thư; lật trang, giấy lật; giấy gấp, cuộn giấy | nét bút lông = nhiễu dải 1,4–5,2 kHz có vân; giấy = xung lách tách lọc; lật trang = quét dải + phạch | đỉnh −28…−31, ~4/phút |
| `SFX:chieng` | chiêng, cồng; chuông, chuông chùa; chuông nhỏ/nhẹ/chợ/mộc | chiêng có núm (cao độ 180–300 Hz, ngân 4 s, phách); chuông chùa (hum/prime/tierce…, 10 s); chuông nhỏ 0,9–1,5 kHz | đỉnh −24…−28, 1 lần/phút ("một tiếng" = 1) |
| `SFX:trong_le` | trống lễ, trống nghi lễ, trống tế/đình; trống đồng | trống da thân gỗ, nhịp lễ chậm (3 tiếng, nghỉ); trống đồng = thịch trầm + mode mặt đồng tròn | như trống cũ, nhóm nhạc |
| `SFX:chim` | chim, tiếng chim, đàn chim, quạ; bình minh/sáng sớm (dày); chim nước, cò, vạc, bói cá, le le; chim xa/thưa; cu gáy | cá thể chim giữ cao độ/nhịp riêng: chíp quét tần, lảnh lót, huýt 2–3 nốt, cu gáy; chim nước: "quác", "chíí", "cục cục"; xa = lọc thấp + phản xạ | đỉnh −29…−40 (theo khoảng cách), nhóm nền |
| `SFX:hoi_tho` | thở, hơi thở, tiếng thở, nhịp thở; thở dài; thở gấp/dốc | nhiễu lọc không thanh (hít 0,6–2,6 kHz, thở ra 0,25–1,7 kHz), không formant lời, chỉ trong khoảng lặng | đỉnh −32…−33, ~3/phút |
| `SFX:tre` | tre, tiếng/âm tre, lũy tre; kẽo kẹt, đòn gánh, gánh, võng, dây thừng; gõ tre, thẻ tre, phách; đan, nan, giỏ, thúng, rổ, gùi, chiếu cói, sợi, dệt; "đặt" | dính–trượt kích cộng hưởng 450/1100/1900 Hz; gõ ống tre (1 : 2,76 : 5,40); đan = lách tách + miết nan | đỉnh −28…−30, ~3/phút |
| `SFX:tre` (nhạc) | nhạc tre, đàn tre, âm tre mềm | gõ ống tre có cao độ theo thang ngũ cung | theo mức nhạc +3 dB, nhóm nhạc |
| `SFX:vai` | vải, áo, tà áo, khăn, lụa, rèm; cờ, vải cờ, phần phật, buồm, lọng | hạt nhiễu 0,5–4,5 kHz; cờ = vỗ 5–9 Hz theo cơn gió + tiếng phạch | đỉnh −30…−31, ~4/phút |
| `SFX:go` | gỗ, gõ, gỗ chạm, bàn gỗ, búa, âm mộc; kẽo kẹt, sàn gỗ, ván; tiếng cửa, cửa gỗ, cổng; quét, chổi, cưa; mõ | mode gỗ; dính–trượt trầm; cửa = kẹt + đóng + chốt; mõ = chuỗi 4–8 tiếng | đỉnh −26…−31 |
| `SFX:buoc` | tiếng chân, bước chân, chân; guốc; sỏi, bậc đá; giẫm lá (không dùng trong trận có nhật ký) | gót (nhiễu thấp) + miết; gỗ/sỏi/lá thêm lớp riêng; mỗi lượt 4–10 bước | đỉnh −30, 1,5 lượt/phút |
| `SFX:mai_cheo` | mái chèo, chèo, nhịp chèo, sào | khua nước + xoáy + cọc chèo gỗ + giọt, nhịp 2,6–3,2 s theo lượt | đỉnh −28 (xa −35) |
| `AMB:con_trung` | côn trùng, dế, ve sầu; ếch, nhái, cóc; âm đêm, đêm (nhẹ) | dế theo cá thể (3,8–5,2 kHz, 3–5 xung), bè xa; ếch nhái khi có từ hoặc đêm + nước | RMS −51 (đêm nhẹ −55) |
| `AMB:mua` | mưa; mưa nhỏ/phùn/bụi; mưa to/rào/giông; giọt, nhỏ giọt, tí tách; sấm | rào nhiễu + hạt rơi Poisson lọc + tiếng tách; giọt rơi; sấm xa | RMS −48/−44/−40 |
| `AMB:la` | lá, xào xạc, cành cây, rừng; lá khô; lau, sậy, gió lau; lá tre, rặng tre; cỏ | nhiễu dải theo cơn gió + lách tách | RMS −47…−50 |
| `MUS:dan_day` | đàn, đàn dây, dây trầm, nhạc dây, âm dây, nốt đàn; đàn bầu; đàn tranh, nguyệt, tỳ bà | gảy cộng hài (dây trầm, tranh sáng); đàn bầu luyến + rung; câu 2–5 nốt mỗi 6–12 s, "một nốt" = 1 | theo mức nhạc +2 dB |
| `MUS:sao_chu_de` | chủ đề, nhạc chủ đề, sáo chủ đề, nốt sáo ("ba nốt" = 3 nốt; "mới/đổi tông" = dạng khác) | motif sáo cố định của series Re–Sol–La–Sol–Fa–Re, sáo hơi rung nhẹ | theo mức nhạc +6 dB đỉnh, 1 lần/đoạn |

- Lớp cũ giữ nguyên ý nghĩa, nay khớp nguyên từ: nước (nước, sông, sóng, mái chèo, biển, triều, suối…; không tính
  "đất nước", "nước mắt", "nước trong bát"), gió, lửa (lửa, củi, đuốc, bếp lửa…), người (chợ, đám đông, reo, hò, phố,
  tiếng người, sinh hoạt…; "xa/thưa" −47 thay vì −43 dB), phòng (preset hoặc "âm phòng", "không gian gỗ"), trống trận.
- Khớp nguyên từ, NFC, không phân biệt hoa thường ("áo" không khớp trong "sáo"). Câu viết không dấu chỉ dùng cụm
  không dấu an toàn ("tieng chim", "hoi tho", "con trung"…); từ không dấu mơ hồ (bat, tre, la, mua, vai, but, tho, go,
  dan) không tự kích hoạt. Cụm lồng: cụm dài thắng ("bát gỗ" không thêm lớp gỗ, "trống đồng" không thêm trống trận).
- Cụm chặn theo nghĩa: "khoảng thở", "nhường hơi thở", "Lê Chân", "chân trời", "bát ngát", "đàn chim/đàn ông", "lá cờ",
  "mưa tên", "hát chèo", "gió trống", "trống dừng/dừng trống", "đan xen", "gánh vác"…
- Phủ định theo vế câu (ngăn bởi dấu câu, "nhưng", "rồi"): "không/tránh/chưa/bỏ/đừng/chẳng" đứng trước từ khóa trong
  vòng 3 từ thì bỏ lớp ("không tiếng chim", "tránh trống chiến trận"); "không gian/khí/lời" không tính.
- Bổ ngữ trong cùng vế: rất nhẹ/nhỏ/xa −8 dB; nhẹ/nhỏ/mỏng/khẽ/xa −4 dB; to/lớn/mạnh +3 dB; thưa ×0,5, rất thưa ×0,3,
  dày/liên tục ×1,6–1,8; "một/hai/ba tiếng (nhịp, nốt)" giới hạn số lần; "xa" thêm lọc khoảng cách.
- Nhạc: "không nhạc / im nhạc / tắt nhạc" tắt nền nhạc cả cảnh như cũ (kể cả đàn, nhạc tre, motif). Riêng dạng "không
  nhạc lúc/khi/trong/dưới… (thoại)" thì nốt đàn/tre/sáo được gọi đích danh vẫn được đặt, nhưng chỉ trong khoảng lặng
  lời. Trống (cũ và trống lễ) không phụ thuộc cờ nhạc, như trước.
- Nghe thử và đo: `python3 tools/film_foley_demo.py` ghi `out/audio_demo/` (không commit): 60 s mỗi tiếng (WAV đúng mức
  trong phim + MP3 nâng về −20 LUFS), ba cảnh 90 s (P01-S02, P07-S03, P07-S06) với lịch cue thật và lời giữ chỗ từ phim
  thử PILOT_P13, master −14 LUFS; `report.json` có ebur128, astats (DC, đỉnh), số mẫu chạm 0 dBFS, năng lượng > 10 kHz,
  mức nền dưới lời và trong khoảng lặng.

## Ngưỡng QA tự động (`qa`)

| Kiểm | Ngưỡng |
|---|---|
| Thời lượng MP4 so phút Matrix (pilot: tổng plan) | \|Δ\| ≤ 2,0 s |
| Giải mã toàn bộ `ffmpeg -v error -i f -f null -` | không lỗi |
| Hình | 1 luồng H.264 |
| Tiếng | 1 luồng AAC, 48 kHz, 2 kênh |
| Loudness tích hợp (ebur128 trên file cuối) | −14 ± 1 LUFS |
| Đỉnh thật (ebur128 peak=true) | ≤ −1,5 dBTP |
| Nhãn giọng AI trong metadata, moov trước mdat (faststart) | có |
| SRT | đánh số liên tục, không chồng, ≤ 2 dòng × 42 ký tự, ≤ 30 ký tự/giây (cảnh báo > 22), khối cuối trong phim |
| SRT so rãnh lời | ≥ 95 % thời gian có lời được phụ đề che; ≥ 55 % thời gian phụ đề hiện có lời |
| Khung hình | đầu, giữa, cuối, ±0,5 s quanh mọi điểm nối đoạn; bản 640×360; 8 khung 360p có phụ đề đốt; tờ tiếp xúc |

`qa_status`: `FAIL_AUTO` (QA máy hỏng) · `BLOCKED_VOICE_GATE` (phim, cổng giọng chưa PASS) ·
`AUTO_PASS_VOICE_PENDING_LISTEN` (pilot, cổng chưa PASS) · `AUTO_PASS_PENDING_REVIEW` (chờ người xem) ·
`FAIL_REVIEW` / `PASS` (sau `review`, mọi điểm camera, ánh sáng, giọng, âm thanh ≥ 8/10). QA máy không bao giờ tự đặt `PASS`.

## Pilot mặc định

Tự chọn trên kịch bản hiện hành (ghi vào `plan.json → pilot`), theo thứ tự thời gian phim:
1. đối thoại P13-S02: cửa sổ ≤ 70 s nhiều lượt thoại nhất (hiện 253–320 s, NV058/NV057, 5 lượt);
2. sơ đồ/bản đồ ngoài trận có lời dẫn MC (hiện P13-S04 760–801 s, "Sơ đồ ước lệ cửa sông");
3. trận T21-S07 (qua P13-S05) 60 s có lời dẫn (hiện 540–600 s tính từ đầu trận).

Tổng phải trong 120–180 s (hiện 168 s). Đổi bằng `--spec`: `{"film":"P13","id":"PILOT_P13","parts":[{"scene":"P13-S02",
"start_ms":…,"end_ms":…},{"scene":"P13-S05","battle_scene":"T21-S07","start_ms":…,"end_ms":…}]}` (mốc như kế hoạch cảnh).
