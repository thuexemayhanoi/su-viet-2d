# Quy tắc làm dày lời thoại và lời dẫn

Ngày 20/12/2026. Áp dụng cho `screenplay/films/Pxx.json` và `screenplay/battles/Txx.json`.

## Vì sao cần làm dày

Pilot P13 đo được tốc độ đọc thật của VieNeu-TTS khoảng **3,7 từ/giây**. Với tốc độ đó, kịch bản hiện có chỉ phủ khoảng 21% thời lượng 2.500 phút, nhiều cảnh lặng lời hơn 2 phút. Brief cấm dùng khoảng lặng, ảnh tĩnh hay màn đen để kéo đủ phút. Vì vậy phải viết thêm lời có nội dung thật, giữ nguyên số phút và cấu trúc cảnh.

Đo bằng lệnh:

```bash
python3 tools/speech_coverage.py              # toàn series
python3 tools/speech_coverage.py P01 T01      # từng cảnh
python3 tools/speech_coverage.py --check P01 T01 T02
```

## Ngưỡng phải đạt

| | Phim (cảnh không phải trận) | Trận |
|---|---|---|
| Độ phủ lời toàn mục | ≥ 55% | ≥ 45% |
| Độ phủ mỗi cảnh | ≥ 40% | ≥ 30% |
| Khoảng lặng lời dài nhất trong cảnh | ≤ 20 s | ≤ 25 s |
| Mật độ mỗi câu | ≤ 3,25 từ/giây khung (nên 2,6–3,2) | như phim |

Không vượt ngưỡng bằng cách nhồi chữ. Câu nào cũng phải có nội dung.

## Được sửa gì

- Chỉ được sửa mảng `lines` của các cảnh trong mục được giao. Được viết thêm vào cuối `issues` một dòng `DENSIFY 20/12/2026: …`. Có thể bổ sung `pronunciation` cho tên mới khó đọc.
- **Không đổi**: `id`, `start`, `end` của cảnh, `label`, `setting`, `beats`, `beat_timeline`, `battle_ref`, `asset_ids`, `sources`, `minutes`, `status`. Không sửa `data/`, `bible/`, `engine/`, `battles/` gốc, `screenplay/director/`, `master_matrix.csv`, `QA_INVENTORY.csv`. Các file sinh ra này do người điều phối tạo lại.
- Giữ các câu cũ đã tốt. Được dời giờ câu cũ trong cảnh để nhịp tự nhiên, sửa câu cũ có từ hiện đại hoặc lặp ý.

## Khung giờ câu

- Mỗi câu nằm trọn trong cảnh. Câu đầu bắt đầu sau đầu cảnh ít nhất 1 s. Các câu không chồng nhau, cách nhau ≥ 0,5 s.
- Mật độ = số từ / (end − start) ≤ 3,25. Lời thật dài khoảng số từ / 3,7 giây. Hai câu thoại liền nhau nên cách 0,5–1,5 s sau phần lời thật.
- Lời dẫn dài thì tách thành nhiều câu, mỗi câu khoảng 15–45 từ.
- Bám `beat_timeline`: lời ở giây nào phải hợp với hình ở beat đó.
- Năm và số trong lời dẫn viết bằng chữ ("năm chín trăm ba mươi tám"), giống các câu sẵn có.

## Người nói và nhãn

- Lời dẫn: `"speaker": "Ngọc Linh"`, `"label": "narration"`. Ngọc Linh là MC duy nhất.
- Thoại: chỉ các mã NV đã là người nói trong chính file đó hoặc có trong `asset_ids` của file. Nhãn luôn là `"hư cấu nghệ thuật"`. Không tạo mã mới. Tra tên, thời kỳ, vai của NV trong `data/characters.json`.

## Chống bịa sử liệu

Lời dẫn chỉ được nói những điều có ở một trong các nơi sau:

1. Lời dẫn sẵn có, `context`, `outcome`, `historical_limits` của chính file đó.
2. Trường `scope` của các nguồn trong `screenplay/sources.json` mà file đó liệt kê ở `sources`.
3. Chính trang nguồn ở URL trong `sources.json`. Được dùng WebFetch để đọc; ghi rõ đã đối chiếu ở dòng `DENSIFY`.

Ngoài ra:

- Không thêm con số mới (quân số, ngày tháng, khoảng cách, số thuyền), không thêm nhân vật lịch sử mới, không đặt lời nguyên văn nếu nguồn không chép.
- Điều chưa chắc thì nói rõ: "sử chưa ghi rõ", "có ý kiến cho rằng", "nhiều nhà nghiên cứu cho rằng".
- Chi tiết truyền thuyết: câu dẫn phải có chữ "truyền thuyết" hoặc "tương truyền" ngay trong câu đó.
- Tuân thủ tuyệt đối `historical_limits`.
- Không mô tả máu, giết chóc, tự hại hay cái chết bạo lực. Kết quả trận nói ở mức sử chép ("quân Nam Hán thua", "Hoằng Tháo tử trận" chỉ khi nguồn chép), không tả cảnh chết.
- Lời dẫn gọi bên kia trung tính ("quân Nam Hán", "quân Nguyên"); thoại nhân vật được nói "giặc" theo lời người xưa.
- Câu đính chính kiểu "cảnh này là hư cấu" nói tối đa một lần mỗi phim; nhãn trên khung hình đã làm việc đó.

## Nội dung nên viết

- **Thoại** (hư cấu nghệ thuật): đời thường, cụ thể, đúng thời đại. Nói về việc làm, gia đình, ruộng, sông, thời tiết, đồ ăn, nỗi lo, lời dặn. Câu ngắn, có đối đáp, có phản ứng. Nhân vật không giảng sử. Tránh từ hiện đại ("quyền tự quyết", "chiến lược", "kế hoạch tác chiến", "hệ thống", "OK").
- **Lời dẫn**: giải thích điều đang hiện trên hình, bối cảnh, nguyên nhân, hệ quả, cách sử sách ghi và giới hạn của nguồn. Một ý không nhắc quá hai lần trong cùng phim.
- **Trận**: nhịp ngắn hơn. Có lời dẫn diễn biến theo nguồn, tiếng hô hoặc lệnh ngắn của nhân vật (hư cấu nghệ thuật). Có thể để khoảng âm thanh trận đến 25 s.

## Kiểm tra trước khi giao

```bash
python3 tools/speech_coverage.py --check <các mã>
python3 tools/screenplay_matrix.py
python3 tools/screenplay_director.py          # ghi lại kế hoạch đạo diễn để kiểm
python3 tools/screenplay_director.py --check
python3 -m unittest discover -s tests
```

Chỉ commit file nguồn `screenplay/films/*.json`, `screenplay/battles/*.json` mình được giao. Không commit `screenplay/director/`, `master_matrix.csv`, `QA_INVENTORY.csv`, `docs/production/MANIFEST.csv`: người điều phối sinh lại sau khi gộp.
