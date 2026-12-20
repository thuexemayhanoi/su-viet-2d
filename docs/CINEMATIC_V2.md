# Cinematic V2 — checkpoint 2026-12-20

Nhánh thử nghiệm camera/ánh sáng của Sử Việt 2D, không cần GPU.
Không chuyển engine 2.5D thành renderer 3D thật; không thay thư viện asset
hoặc 81 kịch bản sản xuất. Mặc định giữ pipeline cũ kể cả nền BC22.

## Cách bật

Thêm `cinematic` vào kịch bản. `shots` chứa các khoảng liên tục từ 0 đến
duration (giây), mỗi khoảng có `name`, `start`, `end`, `from`, `to`.
Pose gồm [x, z, zoom, camera height, screen anchor]; x/z/height là mét,
zoom là hệ số, anchor tính theo tỷ lệ chiều cao màn hình. Nội suy smooth
trong một shot, cắt cứng ở ranh giới. Tuỳ chọn `foreground: false` tránh vật
tiền cảnh cố định che cận cảnh, `shake` là hệ số cho track shake cũ.
Nếu không có shots, renderer dùng track camera cũ.

`lighting` có strength, vignette, water_glints và shadows. Hướng và màu
nắng từ time_of_day. Tô sáng trên alpha sprite, bóng tiếp xúc, bóng kéo dài,
ánh mặt nước, ánh lửa tại thuyền, haze và vignette trước HUD.
BC22 có lớp núi và chân trời riêng khi bật cinematic; không đổi mã BC.
Đây là thủ pháp Cairo 2.5D, chưa có đổ bóng vật lý, motion blur hay DOF.

## Preview độc lập (20 giây)

    python -m unittest discover -s tests -v
    python -m engine.render examples/T21_cinematic20.json --stills 2,6,10,14,18 --res 1280x720
    python -m engine.render examples/T21_cinematic20.json --out out/T21_cinematic20.mp4 --res 1280x720 --fps 24

Ví dụ là bản rút gọn minh hoạ của Bạch Đằng 938, không phải ID trận sản xuất mới.
Audio theo pipeline repo, narrator Ngọc Linh (VieNeu-TTS) khi sản xuất thật.
Bản preview địa phương dùng lại file giọng nữ thử có sẵn; không commit
voice, video, thư mục out hay dữ liệu sinh ra.

## QA

7 unit tests pass: legacy camera, hard cuts, horizon, invalid shots,
alpha mask, và chia số đạn cho volley nhiều group (fix crash list).
Đã kiểm tra hình tại 5 mốc; còn hạn chế sprite phẳng, tiền cảnh và bờ sông
đơn giản, chuyển động đội quân còn đồng đều. Cần QA thêm trên các BC khác
trước khi áp dụng vào toàn bộ phim. Không merge tự động.
