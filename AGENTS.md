# Sử Việt 2D • Tiếp tục Cinematic V3

- Đọc CLAUDE.md, README.md, docs/CINEMATIC_V2.md và docs/CINEMATIC_V3.md. Bắt đầu từ HEAD của cinematic-v3. Gốc là PR #15, 9e9e0d843329b7addfca8e89fcf300737f68f63a. Giữ nguyên main và PR V2. Chỉ merge sau khi chủ dự án duyệt.
- Thử nghiệm 2.5D bằng CPU, không gọi dịch vụ trả phí. V3 chỉ bật khi yêu cầu. Không render hàng loạt 81 trận. Giữ nguyên ID và tài sản. Dữ liệu gốc là Excel, không sửa tay JSON trong data/.
- Trước khi xuất clip, kiểm tra ảnh tĩnh, thời điểm cắt, hướng sáng và phụ đề ở kích thước điện thoại. Chạy python -m unittest discover -s tests -v. Không đưa video, stem, mô hình hay thư mục out/ vào Git.
- Giữ giọng nữ Ngọc Linh, nhạc và âm thanh theo sự kiện. Đo AAC cuối ở −14 LUFS, đỉnh ≤ −1,5 dBTP. Ghi rõ nếu thiếu giọng. Không tự cộng điểm để qua ngưỡng camera và ánh sáng 8/10.
- Sau mỗi chặng cập nhật docs/CINEMATIC_V3.md với lệnh, bằng chứng, hạn chế và bước tiếp theo. Chỉ đẩy lên cinematic-v3.

## Quy định bắt buộc — MC Ngọc Linh

- MC duy nhất của series: **Ngọc Linh**, giọng nữ Việt Nam, dùng VieNeu-TTS v3 Turbo offline với đúng preset/voice reference đã được cấp quyền trong bộ VieNeu-TTS hoặc repo `video-youtube`. Không tự ý thay bằng MiniMax, Edge TTS, gTTS, giọng mặc định của hệ điều hành hay một giọng AI khác. Không gọi API TTS trả phí.
- Phải đọc và thực hiện `docs/MC_VOICE_GUIDE.md` trước mọi tác vụ sinh giọng, phối âm hoặc xuất bản. Thiếu model, preset, tệp reference hợp lệ, QA hoặc bằng chứng nguồn giọng: **BLOCKED_VOICE**, dừng xuất bản phim hoàn chỉnh; báo lỗi và khắc phục. Không trộn giọng thay thế và không đổi tên file/metadata để giả danh Ngọc Linh.
- Chỉ dựng hàng loạt sau khi mẫu 20–30 giây bằng đúng Ngọc Linh đạt QA giọng ≥ 8/10. Giữ nguyên một nhận diện MC cho 81 kịch bản; nhân vật/tiếng hô riêng không thay MC. Chỉ đổi MC khi chủ dự án yêu cầu rõ ràng.
