# Cinematic V3 • Sổ tiến độ

## 01 • Đối chiếu V2, 20/12/2026

PR #15 vẫn là draft. Đã đọc ba tài liệu của commit 9e9e0d8 và kiểm tra cây Git không có AGENTS.md. Tạo hướng dẫn bàn giao trên nhánh riêng. Bảy test V2 đạt. Dữ liệu đối chiếu là examples/T21_cinematic20.json, 20 giây, seed 938, 1280×720, 24 fps.

- 2 s đến 6 s có quân mai phục trước mốc appear. Thân thuyền có bóng chữ nhật, dải đất xa trống, bụi cây lặp.
- 12,5 s có thuyền xuyên bờ, giáo chắn mạn và khói tròn. Tỷ lệ sprite nhảy theo nấc 6%. Cần bám chủ thể và cắt thân theo mặt nước.
- Không có giọng trong Git. Câu dẫn thứ hai của ví dụ thiếu vid. Dùng bản sao trong out/ cho kiểm thử âm thanh.
- Chặng tiếp theo là camera, ánh sáng, kiểm thử đa cảnh rồi đo MP4. Giữ khóa sản xuất.

## 02 • Quy định giọng MC, 20/12/2026

Chủ dự án yêu cầu cố định giọng nữ Ngọc Linh (VieNeu-TTS offline). Thêm docs/MC_VOICE_GUIDE.md và quy định bắt buộc trong AGENTS.md/CLAUDE.md: cấm fallback, kiểm nguồn WAV, QA nghe mẫu ≥ 8/10 và chặn xuất bản khi thiếu giọng. Đây là thay đổi tài liệu; chưa sinh hay xác minh giọng Ngọc Linh trong checkpoint này.

## 03 • Máy quay

Dùng --cinematic-v3 để chọn góc theo events. Dùng --cinematic-v3 examples/T21_v3.json cho nhịp cắt đã biên tập, khóa mục tiêu theo group và index. Đã tách khoảng chạy dolly khỏi tiêu cự, bám bằng lọc mũ, tắt rung, giữ chân trời và tôn trọng appear trong V3. T36 và T76 có đội quân rỗng nên máy tự động bỏ qua nhóm đó. Không đổi dữ liệu trận.

V2 đo riêng trên 9e9e0d8 mất 109,17 s cho 480 frame, CPU 142,80 s, RSS đỉnh lấy mẫu cả cây tiến trình 671,7 MiB. Dùng VieNeu v3 Turbo ONNX int8, Ngọc Linh, 48 kHz, hai câu 4,32 và 3,60 s. V2 sau mix đạt −14,03 LUFS, −4,29 dBTP. Chặng tới kiểm tra phối sáng, sprite, mặt nước, phụ đề.

## 04 • Hình, ánh sáng và âm thanh

Đã kiểm tra 7 mốc T21 ở 720p và 6 nền bổ sung. Lượt đầu lộ vệt ngang ở chân núi, nền đất thừa ở BC45, cắt mất thành ở BC01, lửa rời boong và hình chữ nhật dưới CV17. Đã sửa phối cảnh nền theo từng BC, dựng lại địa hình, cắt lớp nước vẽ sẵn khi dùng V3, ghép phản xạ gợn sóng, đặt lửa theo trục boong và chờ tên chạm đích. Phụ đề lớn có viền, tránh lẫn vào lau. Tất cả thay đổi hình ảnh được bật riêng. Không thay file asset.

17 test đạt, gồm khởi tạo 81 Director cũ, lập góc tự động cho 81 kịch bản, khung hình 6 BC, bóng viền alpha và thời điểm bén lửa. Chưa chạy phim sản xuất. Xem tools/v3_scenes.py để tái tạo 6 bài thử lấy từ T01/04/06/46/78/79. Đây là cảnh rút gọn thay quân số, lệnh và giờ trong ngày để kiểm tra hình.

Đã chạy engine.audio voice trên bản sao với tools/v3_narrator.py, VieNeu 3.9.0 CPU ONNX int8, tokenizers 0.22.2. Preset Ngọc Linh có trong danh sách gốc. Hai WAV khớp SHA-256 của bản đã nghe. Báo cáo tự sinh chỉ được ghi PENDING_LISTEN, xem QA nghe riêng. Chặng tiếp theo là đo video đã giải mã, giọng sau phối, kiểm tra bản 480p và chốt điểm.

## 05 • Sửa sau khi xem lại MP4

- Bản đầu thiếu tiếng tên vì thời điểm phóng trùng biên bước mô phỏng. Ghi từng hiệu ứng V3 một lần ngay khi thấy. Chạy lại 480 bước, đối chiếu khớp toàn bộ frames và camera_v3 với bản hình đã dựng, sau đó phối lại. Có 320 sự kiện tên, 45 sự kiện nước và 13 lệnh. Giảm nền gió, tăng trống theo nhịp chèo, thay âm bọt nước bằng tiếng va và nước vỡ.
- Thu bớt nền trống BC08 và vệt chớp BC71, dựng lại sáu cảnh. Đã giải mã đủ 480 khung của từng bản T21 và 360 khung của cuộn kiểm tra. Bản 480p thêm giới hạn 20 giây để loại phần dư 10 ms khi đóng gói.
- Thêm kiểm tra nguồn WAV cho bản phối thử T21 V3. Lượt thử biến thể đọc bị hệ thống duyệt tự động từ chối do thư viện định gửi dữ liệu đo sử dụng đến Microsoft. Dừng lượt này, không đổi MC. Hai WAV đã kiểm tra trước đó được giữ nguyên. Đã bổ sung lệnh tắt telemetry khi khởi chạy, chưa chạy lại sinh giọng để kiểm chứng thay đổi này.
- Dùng tools/v3_measure.py với psutil để đo lại trên Linux. Chi tiết điểm, giới hạn và cách tái lập nằm ở checkpoint QA cuối. Khóa sản xuất vẫn giữ.

## 06 • Tái lập bản kiểm thử

Đã lưu [điểm từng tiêu chí, phép đo và dấu vân tay WAV](QA_CINEMATIC_V3.md) cho T21. Không sửa mẫu gốc. Dùng Python có cairo, numpy, scipy, soundfile, ffmpeg và ffprobe theo README. Công cụ đo cần thêm psutil. Có thể thay python bằng đường dẫn trình thông dịch tương ứng. Chạy từ gốc kho. Luôn đọc docs/MC_VOICE_GUIDE.md trước các bước có tiếng.

~~~bash
python -m unittest discover -s tests -v
mkdir -p out
cp examples/T21_cinematic20.json out/T21.json
~~~

Để kiểm tra hình khi chưa có giọng, bỏ qua bước voice và mix. Đánh dấu bản đó là kiểm tra hình im tiếng, chữ vẫn giữ thời lượng V2. Để dựng có tiếng, cần môi trường VieNeu 3.9.0 đã có đầy đủ mô hình ONNX int8, codec OpenMOSS và preset gốc đúng quyền. Đặt VIENEU_PY trỏ đến Python của môi trường này, VIENEU_ONNX_DIR trỏ đến thư mục chứa vieneu_backbone_shared.data và các tệp ONNX. Không lưu khóa hay đường dẫn máy cá nhân trong repo. Đảm bảo môi trường đã tắt đo sử dụng và không gửi dữ liệu ra ngoài. Chưa xác minh lượt sinh mới với cấu hình tắt telemetry của checkpoint 05.

~~~bash
export VIENEU_SCRIPT="$PWD/tools/v3_narrator.py"
export HF_HUB_OFFLINE=1
python -m engine.audio voice out/T21.json
~~~

Chỉ áp dụng adapter này cho N00 và N01 của ví dụ. Kiểm tra out/T21_cinematic20_audio/voices/qa_report.json, nghe từng WAV và đối chiếu nội dung, danh tính, thời lượng. Nếu chạy mới, ghi riêng dấu vân tay và đánh giá lại. Không dùng điểm nghe cũ để duyệt tiếng mới. Mẫu đã kiểm có dur trong out/T21.json lần lượt là 4.92 và 4.20. Không tiếp tục phối nếu thiếu bằng chứng. Tệp dùng cho phối phải khớp tệp đã dùng để dựng hình.

~~~bash
python tools/v3_measure.py out/render.json python -m engine.render out/T21.json --cinematic-v3 examples/T21_v3.json --res 1280x720 --fps 24 --out out/v3.mp4
python tools/v3_measure.py out/mix.json python -m engine.audio mix out/T21.json --video out/v3.mp4
python tools/v3_measure.py out/mobile.json ffmpeg -v error -i out/v3_final.mp4 -vf "scale=854:480:flags=lanczos,setsar=1" -t 20 -c:v libx264 -threads 4 -preset medium -crf 24 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart out/phone.mp4
ffmpeg -hide_banner -xerror -i out/phone.mp4 -af loudnorm=I=-14:TP=-1.5:print_format=json -f null -
~~~

Để lặp lại V2, dùng worktree rời ở 9e9e0d8, dựng examples/T21_cinematic20.json theo docs/CINEMATIC_V2.md ở 1280×720 và 24 fps. Khi phối, dùng bản sao có đủ vid và hai WAV đã kiểm chứng trong thư mục audio của worktree đó. Không thay đổi ví dụ V2 trong Git.

Chạy chế độ máy tự chọn góc bằng cách không truyền đường dẫn profile sau cờ. Với sáu cảnh thử, phiên bản 3 đã nằm trong JSON do công cụ tạo ra.

~~~bash
python -m engine.render out/T21.json --cinematic-v3 --res 854x480 --fps 24 --out out/auto.mp4
python tools/v3_scenes.py
for f in out/scenes/QA_BC??.json
do
    python -m engine.render "$f" --res 854x480 --fps 24 --out "${f%.json}.mp4"
done
~~~

Khi đổi hình, seed hoặc góc quay, phải dựng lại hình và log tương ứng. Nếu chỉ đổi nhạc nền, nhịp trống hay mức SFX, có thể phối lại trên log đã xác minh. Không đưa out/, WAV, model, ảnh xuất hoặc video vào Git.

## 07 • Tự chọn góc theo giao chiến

Trong lượt tự động 640×360, một lệnh di chuyển sát loạt tên đã chiếm lần đổi góc. Máy giữ góc thấp quá sáu giây, sau đó nhìn sang thuyền khác khi bắt đầu bắn. Đã cho hành động sắp diễn ra trong 0,65 giây được ưu tiên hơn lệnh di chuyển, tránh chọn liên tiếp cùng góc và nhóm, thêm trung cảnh khi đoạn bám thấp kéo quá dài.

T21 tự chọn lần lượt toàn 0 s, thấp 2,797 s, trung 6,066 s, cao theo mục tiêu 9,335 s, cận 11,643 s, trung 14,335 s và mở rộng 16,7 s. Test so góc cao với mục tiêu và thời điểm loạt tên đầu tiên trong kịch bản. Bản có profile vẫn giữ nguyên cả 480 bản ghi camera, mô phỏng và toàn bộ sự kiện âm thanh sau thay đổi.

Kiểm tra từng tệp giao bằng tools/v3_verify.py. Công cụ chỉ kiểm thông số, giải mã và đo âm lượng, không suy ra điểm hình hoặc điểm giọng. Phải nghe và xem lại khi có thay đổi.

~~~bash
python tools/v3_verify.py out/v3_final.mp4 out/phone.mp4
python tools/v3_verify.py --reel out/six.mp4
~~~

## 08 • Điểm dừng bàn giao

Đã dựng lại chế độ tự chọn ở 480p, nghe và giải mã đầy đủ. Xem phần bổ sung trong docs/QA_CINEMATIC_V3.md. Đã có MP4 T21 V2, V3 720p, V3 480p nhẹ, bản xếp dọc, sáu cảnh im tiếng và bản tự chọn 480p. Chỉ đưa mã cùng tài liệu vào Git. Bản PDF tóm tắt năm tệp đầu, kết quả chế độ tự chọn được lưu ở báo cáo Git. Hãy dùng HEAD của cinematic-v3. Không cần dựng lại từ V2 để tiếp tục. Chưa merge hoặc triển khai hàng loạt.

## 09 • Duyệt hợp nhất ngày 20/12/2026

Chủ dự án đã duyệt đưa cinematic-v3 vào main. Bản đã kiểm 1f97961 chứa toàn bộ lịch sử V2 từ PR #15. Kiểm tra trước hợp nhất trên nền main dc90815 cho kết quả 19/19 test đạt, Ruff đạt với các mô-đun V3. Thay đổi sau bản đã kiểm chỉ cập nhật hướng dẫn bàn giao. Sau khi hợp nhất, lấy main mới nhất làm mốc để tiếp tục. V3 vẫn bật theo yêu cầu và chưa có lệnh sản xuất 81 phim.
