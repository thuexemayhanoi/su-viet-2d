# Lịch sử — gói SEO của 50 phim Sử Việt 2D

Bản lưu trong repo của gói SEO mà chủ dự án yêu cầu lưu vào thư mục "Lịch sử" (Google Drive). Không có video:
MP4 không lưu lên Drive và không commit vào repo.

Mỗi phim một thư mục `seo/Pxx/`:

| File | Nội dung |
|---|---|
| `Pxx.srt` | phụ đề đồng bộ lời thoại (đúng bản đã ghép vào MP4 cuối, sau các lần vá chữ) |
| `Pxx_thumbnail.jpg` | ảnh thumbnail 1280×720 lấy từ khung hình trong phim |
| `Pxx.seo.json` | tiêu đề, mô tả có chương, từ khóa, hashtag, nguồn tham khảo, nhãn nội dung AI; mục `internal` là ghi chú nội bộ, không đăng |

Sinh bằng `python3 tools/seo_package.py Pxx` trên máy có `out/films/Pxx/` (MP4 + SRT). Công cụ dừng với
`SEO_LEAK` nếu phần công khai còn mã nội bộ, và với `BRAND_TTS` nếu còn tên preset giọng.
