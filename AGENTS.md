# Sử Việt 2D • Tiếp tục Cinematic V3

- Đọc CLAUDE.md, README.md, docs/CINEMATIC_V2.md và docs/CINEMATIC_V3.md. Bắt đầu từ HEAD của cinematic-v3. Gốc là PR #15, 9e9e0d843329b7addfca8e89fcf300737f68f63a. Giữ nguyên main và PR V2. Chỉ merge sau khi chủ dự án duyệt.
- Thử nghiệm 2.5D bằng CPU, không gọi dịch vụ trả phí. V3 chỉ bật khi yêu cầu. Không render hàng loạt 81 trận. Giữ nguyên ID và tài sản. Dữ liệu gốc là Excel, không sửa tay JSON trong data/.
- Trước khi xuất clip, kiểm tra ảnh tĩnh, thời điểm cắt, hướng sáng và phụ đề ở kích thước điện thoại. Chạy python -m unittest discover -s tests -v. Không đưa video, stem, mô hình hay thư mục out/ vào Git.
- Giữ giọng nữ Ngọc Linh, nhạc và âm thanh theo sự kiện. Đo AAC cuối ở −14 LUFS, đỉnh ≤ −1,5 dBTP. Ghi rõ nếu thiếu giọng. Không tự cộng điểm để qua ngưỡng camera và ánh sáng 8/10.
- Sau mỗi chặng cập nhật docs/CINEMATIC_V3.md với lệnh, bằng chứng, hạn chế và bước tiếp theo. Chỉ đẩy lên cinematic-v3.
