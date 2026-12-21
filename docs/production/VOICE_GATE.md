# Cổng giọng MC Ngọc Linh — mẫu P13 (20/12/2026)

## Nguồn giọng (provenance)

- Engine: VieNeu-TTS v3 Turbo, ONNX CPU fp32, vieneu 3.8.7, onnxruntime 1.32.0, sea-g2p 0.11.0.
- Model khóa commit: vieneu-v3-turbo `b5daee790bf7f94da74232259b4d8388dd2b80a7`, moss-codec-nano-onnx `ceff0d0749bfb3fa2d61149794ec6feef0d1e1ae`. Giấy phép: Apache-2.0 (code + weights + MOSS codec).
- Giọng: preset **Ngọc Linh** có sẵn trong danh sách giọng gốc của VieNeu (`voices`: Nữ, Bắc, Phong cách kể chuyện). Không nhân bản (`cloned: false`), không giọng v2 CC BY-NC.
- Cài bằng skill vieneu-tts `scripts/install.sh --with-asr` (venv ~/.vieneu-tts, phụ thuộc khóa hash), `doctor` ok, offline.
- Thông số: seed 7, temperature 0.5, speed 1.0, −16 LUFS giọng thô (master phim −14 LUFS khi mix).
- Lệnh: `vieneu_tts.py script out/voice_gate/mau_ngoc_linh.txt -o out/voice_gate/mau_t0.5 --voice "Ngọc Linh" --asr --precision fp32 --seed 7 --temperature 0.5 --retries 2`
- Văn bản: hai cue Ngọc Linh đầu tiên của screenplay/films/P13.json (P13-S01).
- WAV 48 kHz mono, 28.78 s, SHA-256 `2bad99bcc2ee9229aa0c47431002d82ab0a24b1b0cc766c22e4e48ea512810c6`. MP3 gửi nghe: MAU_NGOC_LINH_P13_29s.mp3, SHA-256 b37ed6caaf9250b633577208781fc758dff3e029dadb073709679c01a727b960.
- Lưu riêng tư: Google Drive thư mục "Su_Viet_2D_ThanhPham (riêng tư)", file MAU_NGOC_LINH_P13_29s.mp3 (461.895 byte, khớp bản gốc).

## QA tự động (không thay cho nghe)

QA máy: PASS (3 tiêu chí tự động: tốc độ, khoảng lặng, CER so kịch bản bằng whisper large-v3-turbo).

| Đoạn | Dài (s) | CER | ASR nghe được |
|---|---|---|---|
| seg_001 | 3.5 | 0.075 | Thay cập trước đưa chúng ta từ biến cố Đại La tới vùng sông Bạch Đăng |
| seg_002 | 4.87 | 0.117 | Năm 1938, lực lượng ngô quyền đối diện lực lượng Nam Hán do Lưu Hoàng Tháo chỉ huy. |
| seg_003 | 6.63 | 0 | Đây là một cuộc đối đầu mà kết quả có ý nghĩa không chỉ với những người có mặt trên sông mà với vận mệnh của chính quyền tự chủ. |
| seg_004 | 4.19 | 0 | Trong tập này, Trận được kể bằng lời sử liệu, cảnh minh họa và hình tượng nhân vật. |
| seg_005 | 3.69 | 0 | Chúng ta không có bản ghi từng chuyển động, từng thời điểm của đoàn thuyền. |
| seg_006 | 3.3 | 0 | Không sử dụng chiều cao sóng hay sắc trời như bằng chứng lịch sử. |

Ghi chú phát âm: qua 7 lần sinh thử (seed 1–3, temperature 0.5/0.65/0.8), ASR nhiều lần nghe "Lưu Hoằng Tháo" thành "Lưu Hoàng Tháo"/"Liêu Hoàng Tháo" và "Ngô Quyền" có lúc thành "ngô quyển"/"mô quyền". Câu ngắn làm whisper ảo giác (ra câu quảng cáo không có trong audio), nên ASR không đủ tin để kết luận. Temperature 0.5 ổn định hơn 0.8 theo ASR. Cần người nghe xác nhận tên riêng.

## Trạng thái cổng

**PASS** — chủ dự án duyệt dùng giọng ngày 21/12/2026, sau khi nghe pilot P13 (bản nháp 2,79 phút). Nguyên văn: "giọng MC tương đối ổn nếu tốt hơn chút càng tốt ko cứ dùng vậy được".

- Chủ dự án không cho điểm số theo 4 tiêu chí. Cổng mở theo chấp thuận rõ ràng của chủ dự án (MC_VOICE_GUIDE: "chỉ thay chính sách MC khi chủ dự án chấp thuận rõ ràng"), không phải điểm máy và không phải điểm do Claude tự chấm.
- Thông số khóa cho cả series: như mục "Nguồn giọng" ở trên (v3 Turbo fp32, preset Ngọc Linh, seed 7, nhiệt 0,5). Đổi thông số thì phải gửi mẫu nghe lại.
- Việc nên làm thêm khi có thời gian ("tốt hơn chút càng tốt"): thử chỉnh phát âm tên riêng (Lưu Hoằng Tháo, Ngô Quyền) bằng lexicon, gửi chủ dự án nghe so sánh trước khi đổi.

Lịch sử: 20/12/2026 PENDING_LISTEN (đã gửi mẫu 29 s); 21/12/2026 PASS theo chấp thuận của chủ dự án.
