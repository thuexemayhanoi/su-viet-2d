# QA Cinematic V3 • Bạch Đằng 938

Ngày 20/12/2026, T21_cinematic20, P13, BC22, seed 938. Gốc PR #15 ở 9e9e0d843329b7addfca8e89fcf300737f68f63a. Điểm kiểm tra hình 0fc8d10, phần sửa âm thanh và sáu cảnh bổ sung ở 135f0ae48a9caca8c96944dcd87ef956bc3be70a. Xem [sổ tiến độ](CINEMATIC_V3.md). Đây là đánh giá của người dựng trên mẫu ngắn, chưa có xác nhận của chủ dự án hay thử trực tiếp trên loa và màn hình điện thoại.

## Hình và nhịp kể

| Tiêu chí / 10 | V2 | V3 | Mốc | Bằng chứng và giới hạn |
|---|---:|---:|---:|---|
| Camera | 6,5 | 8,1 | 8 | 3 giây hạ góc bám đội thuyền, 6,5 giây nhìn cao, 11,75 giây vào cận, 16,67 giây mở cảnh. Góc thấp vẫn là hình chiếu 2.5D thiên ngang. |
| Ánh sáng | 6,2 | 8,1 | 8 | Vệt nắng gợn trên nước ở 4,5 giây, mạn thuyền hắt cam dưới lửa ở 13 giây. Chi tiết xa trong sương hơi chìm. |
| Chiều sâu | 5,9 | 8,0 | 8 | Lau gần, thuyền, bờ và núi dịch khác tốc độ. Đội hình bộ binh xa còn ít biến thể. |
| Bối cảnh | 5,8 | 7,7 | 7,5 | Bờ có tháp, lớp cây và sương. Chân núi và bụi cây xa vẫn lặp. |
| Chiến đấu | 5,6 | 7,5 | 7,5 | 9–15 giây thấy tên, cọc, va nước, thuyền nghiêng và lửa theo boong. Nhiều cụm lửa tương tự, tư thế lính ít đổi. |
| Xem nhỏ | 6,3 | 8,0 | 8 | Hai dòng chữ trắng trên vùng tối ở 390 px ngang. Toàn cảnh còn khó phân biệt từng lính. Đây là điểm mô phỏng. |

Mẫu chính dùng bảy góc trong examples/T21_v3.json. V2 giữ thời lượng chữ cũ, V3 căn lại theo WAV. Cùng nội dung, seed, fps và hai WAV. Bản xếp dọc đồng bộ V2 ở trên, V3 ở dưới, chỉ phát tiếng V3. Hình gốc được dựng riêng cho từng phiên bản.

- Giải mã toàn bộ và đối chiếu chuỗi khung mẫu. V3 lấy thêm 40 ảnh cách 0,5 giây, đối chiếu các mốc 2,5 / 4,5 / 10,5 / 13 / 15,5 giây với V2. Trong 480 bước T21, tâm chủ thể nằm trong khoảng 19–81% chiều ngang. Chân trời dao động ở 11,5–52,3% chiều cao.
- Thu kênh độ sáng còn 320×180, lấy trung bình trị tuyệt đối chênh lệch mỗi cặp khung liền nhau. Trung vị và P95 lần lượt 4,08 và 7,19 cho V2, 2,18 và 7,97 cho V3. Năm đỉnh lớn nhất V3 sát các nhát cắt có chủ ý. Không thấy hai khung liên tiếp giống hệt ở hai bản 720p hoặc cuộn sáu cảnh. Các số này chỉ giúp tìm điểm cần xem lại.
- 19/19 kiểm thử đạt. Có khởi tạo 81 Director cũ và lập danh sách góc V3 cho 81 kịch bản. Không thay đổi dữ liệu battles, data hay tài sản. Chưa kiểm đủ 81 phim từ đầu tới cuối. Không suy rộng điểm T21 cho phim khác.

## Sáu cảnh 480p

Mỗi cảnh 60 khung, 2,5 giây, rút gọn quân số và điều chỉnh lệnh, góc và thời điểm trong ngày. Cuộn thử chỉ có hình.

| Đoạn | Mẫu | Kết quả khi xem lại |
|---|---|---|
| 0–2,5 s | BC01 • Cổ Loa | Đã đưa thành trở lại khung, bóng tách hai hàng giáo. |
| 2,5–5 s | BC08 • Đường núi | Đã bớt đất trống, hàng cây phải còn đều. |
| 5–7,5 s | BC10 • Rừng | Viền hoàng hôn trên voi rõ, bước chân khá giống nhau. |
| 7,5–10 s | BC45 • Vân Đồn | Đã bỏ dải đất thừa, phản chiếu theo thuyền. Đảo xa còn góc cạnh. |
| 10–12,5 s | BC70 • Hà Hồi | Lửa đuốc hắt lên khiên. Một số áo xa nguồn sáng hơi tối. |
| 12,5–15 s | BC71 • Ngọc Hồi | Thu vùng chớp, còn thấy quân khi khai hỏa. Đất trước công sự ít chi tiết. |

## Nghe và kiểm nguồn

Đã nghe WAV, bản phối 20 giây và bản mã hóa nhẹ. VieNeu-TTS v3 Turbo 3.9.0, CPU ONNX int8, tokenizers 0.22.2, preset nữ Ngọc Linh kiểm tra trong danh sách gốc, tốc độ 1×, 48 kHz, sinh 20/12/2026. Không dùng giọng khác. Nghe xong riêng cho bản thử, báo cáo máy sinh vẫn là PENDING_LISTEN. Không gắn PASS tự động. Thiếu nguồn hoặc sai tiếng phải dừng theo [quy định MC](MC_VOICE_GUIDE.md).

| Tiêu chí | Điểm | Trọng số | Nhận xét |
|---|---:|---:|---|
| Danh tính | 10 | 30% | Cùng preset và dấu vân tay với mẫu kiểm tra cả hai câu. |
| Phát âm | 8 | 25% | Ngô Quyền, Nam Hán, Bạch Đằng và năm rõ. Đầu “Chiến thắng ấy” nhẹ. |
| Ngữ điệu | 7,6 | 25% | Ngắt có nhịp, vế kết hơi đều. |
| Độ rõ và đồng bộ | 8,5 | 20% | Nhạc hạ khi đọc, trống và tên rõ sau lời dẫn. Hai phụ đề đi trước 100 ms và lưu thêm 500 ms. |

Tổng 8,60/10. Bốn lớp giọng, nhạc, nền và hiệu ứng đều có tín hiệu. Kịch bản mẫu không có lời hô riêng. Đã khôi phục 320 sự kiện tên khi phát lại mô phỏng, không phải 320 tiếng rời nghe được. Hai lần chạy khớp 480/480 bản ghi khung hình và camera. Không thử lại các biến thể TTS bị chặn ở checkpoint 05.

| WAV | Lời đọc | Giọng (s) | Phụ đề (s) |
|---|---|---|---|
| N00.wav | Năm chín trăm ba mươi tám, Ngô Quyền đánh bại quân Nam Hán trên sông Bạch Đằng. | 2,00–6,32 | 1,90–6,82 |
| N01.wav | Chiến thắng ấy mở ra thời kỳ độc lập lâu dài của dân tộc Việt Nam. | 7,80–11,40 | 7,70–11,90 |

SHA-256 của hai WAV, mảng giọng float32 little-endian và trọng số dùng trong phiên này

~~~text
N00.wav       14d1127659397deeb163651659f7aae2e7a774bdc1f530aac33e4784fed113ff
N01.wav       ff0aa6190c920440a2de34266ab9829d8ac9a3ed76a97e2f6c8566d93e2e1d8b
speaker_f32le 8435fe8b4052a28ef3b80f7caa51509149687eae25097f1677fa7bf98706dfaf
backbone      bb683925f7c8d826fadca4f8a0252ae4d5fc5b7837c14f6857e18f4c6666588d
~~~

## Hiệu năng

Linux x86_64, CPU AMD EPYC 9V74, H.264, 24 fps. Một lượt đo mỗi bước, máy có chạy công việc khác cùng lúc. V3 trùng một phần thời gian với thử cảnh. Tổng CPU là user + system của tiến trình con, 100% tương đương một lõi. RSS lấy mẫu cả cây mỗi 50 ms, có thể tính trùng vùng nhớ chung và bỏ qua đỉnh ngắn. Không tính tải model hoặc sinh giọng.

| Công đoạn | Giây thực | Giây CPU | CPU trung bình | RSS đỉnh MiB |
|---|---:|---:|---:|---:|
| V2 hình 720p | 109,17 | 142,80 | 130,8% | 671,7 |
| V2 phối | 16,83 | 29,43 | 174,8% | 519,0 |
| V3 hình 720p | 209,12 | 243,43 | 116,4% | 516,2 |
| V3 phối lại | 12,18 | 22,45 | 184,3% | 522,6 |
| V3 mã hóa 480p | 11,16 | 46,95 | 420,7% | 207,1 |
| Sáu đoạn thử 480p | 48,95 | 66,28 | 135,4% | 242,6 |

Kiểm bằng ffprobe và ffmpeg -xerror sau đóng gói. Cả năm MP4 đều H.264 yuv420p, moov trước mdat. Bốn MP4 T21 có AAC stereo 48 kHz, 480 khung, 20,000 giây. Cuộn thử 360 khung, 15,000 giây. Dùng loudnorm đo trên AAC cuối.

| MP4 | Điểm ảnh | Byte | LUFS | dBTP |
|---|---|---:|---:|---:|
| Bach-Dang-938-V2-720p.mp4 | 1280×720 | 8169264 | -14.03 | -4.29 |
| Bach-Dang-938-V2-V3.mp4 | 864×1100 | 7888110 | -14.03 | -4.47 |
| Bach-Dang-938-V3-480p.mp4 | 854×480 | 2773983 | -14.08 | -3.93 |
| Bach-Dang-938-V3-720p.mp4 | 1280×720 | 9246221 | -14.03 | -4.47 |
| Su-Viet-V3-6-Canh-480p.mp4 | 854×480 | 3178536 | — | — |

SHA-256 của các tệp đã giao

~~~text
6cb01c116d1bdcafcac26d55f8a6bf5ce59e8dd2149aec095b1471061b697932  Bach-Dang-938-V2-720p.mp4
f292659821060286f871c7358a686eda72bd61c21ce793401d9f83444be1d05e  Bach-Dang-938-V2-V3.mp4
4e64176a0cb77093f7b37351120014e3c222282791a1e2f4ce0bb4f964a191a0  Bach-Dang-938-V3-480p.mp4
caad0b7d318b27a3efc49836030250852c267dd4df721295af8f70b76d9a4fac  Bach-Dang-938-V3-720p.mp4
bba413a31ca39f5e49bcfacc266304e394cfe05b318bd7509ccb226f143e41dc  Su-Viet-V3-6-Canh-480p.mp4
~~~

## Bổ sung sau báo cáo năm tệp • Máy tự chọn góc

Commit 076de9fd0b620cc20904a488c7974b89da99a46b. Dựng lại T21 không nạp profile, xem khung hình mỗi giây, so với bản tự động đầu và nghe đủ bản phối. Lần đầu chuyển máy sang thuyền khác ở 9 giây khi sắp bắn. Lần sau đã cho thấy thuyền trúng tên ở góc cao rồi chuyển cận cảnh lửa và mạn nghiêng. Lính tiền cảnh vẫn chen vào mép dưới cận cảnh. Trên mẫu tự chọn này chấm camera 8,0, ánh sáng 8,0, chiều sâu 8,0, bối cảnh 7,7, chiến đấu 7,5 và xem nhỏ 8,0. Vẫn cần kiểm máy thật.

Bach-Dang-938-V3-Auto-480p.mp4 là tệp bổ sung dựng trực tiếp ở 854×480, 480 khung, 20 giây. Hình mất 122,52 giây, 137,21 giây CPU, trung bình 112,0%, RSS đỉnh 352,8 MiB. Tệp phối cuối 5.050.524 byte, −14,03 LUFS, −4,33 dBTP. SHA-256 b292d9270e696e03ab4d19f3ed955b2a3926d7fa3b8f6c3b6e0d97b8db3acbf3. Không so trực tiếp thời gian này với mã hóa nhẹ từ nguồn 720p. Cả sáu tệp qua tools/v3_verify.py.

Bước sau khi chủ dự án xem là đối chiếu lời nói trên loa điện thoại, mật độ lính và độ rõ của mũi tên đang cháy trên màn hình thật, rồi cải thiện động tác và dáng lửa nếu cần. Chưa merge hoặc chạy sản xuất.
