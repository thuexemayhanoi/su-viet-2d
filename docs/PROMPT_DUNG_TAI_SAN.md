# Lệnh cho Claude Code: dựng 330 nhân vật, đạo cụ, con vật, phương tiện, bối cảnh

Mở Claude Code (web hoặc app điện thoại) với repo `thuexemayhanoi/su-viet-2d`, dán nguyên khối dưới đây.
Hết phiên thì mở phiên mới và dán lại đúng khối này: tiến độ nằm trong `bible/assets_progress.json` nên Claude làm tiếp từ chỗ dừng.

```
Bạn đang ở repo su-viet-2d (phim hoạt hình 2D lịch sử Việt Nam). Cài: pip install -r requirements.txt (thiếu cairo thì apt-get install libcairo2-dev pkg-config trước). Đọc README.md, CLAUDE.md, docs/CLAUDE_API.md và engine/rig.py.

NHIỆM VỤ: tự viết code vẽ cho toàn bộ 330 món trong series bible (187 nhân vật, 53 vũ khí/phương tiện, 14 con vật,
76 bối cảnh), mỗi món một file engine/assets/<loại>/<ID>.py, đúng hợp đồng hàm và phong cách mà
`python tools/asset_check.py todo` in ra. Không cần khóa API: chính bạn viết code.

Thứ tự: nhân vật hạng A → con vật → vũ khí và phương tiện → nhân vật hạng B, C → bối cảnh.

VÒNG LÀM VIỆC cho mỗi đợt 5 món:
1. python tools/asset_check.py status   rồi   python tools/asset_check.py todo --type <loại> [--rank A] -n 5
2. Viết 5 module. Nhân vật phải nhận ra được từng người: khuôn mặt (mắt, mày, mũi, miệng, râu tóc, tuổi) và trang phục
   theo cột tao_hinh, vai_tro, thoi_ky; có view="bust" cho cảnh thoại với đủ 7 biểu cảm (expr) và 7 khẩu hình tiếng Việt (mouth).
   Ánh sáng: một nguồn sáng chính trên-trái, mặt tối đổ khối, viền sáng, bóng dưới chân. Không máu me. Dưới 50 ms mỗi lần vẽ.
3. python tools/asset_check.py preview <5 ID>   rồi dùng công cụ Read mở từng out/previews/<ID>.png để XEM ảnh.
4. Tự chấm thật khắt khe theo mục tiêu in ở bước 1 (thang 10, như đạo diễn phim hoạt hình). Hạng mục nào dưới mục tiêu
   thì sửa code, preview và xem lại; tối đa 3 vòng mỗi món.
5. python tools/asset_check.py done <ID> --scores '{"<hạng mục>": <điểm>, ...}' --issues "<lỗi còn lại nếu có>"
6. git add engine/assets bible/assets_progress.json && git commit -m "Tài sản: <ID đầu>–<ID cuối>" && git push
Lặp lại tới khi status báo 330/330. Không hỏi lại giữa chừng; nếu một món không thể đạt sau 3 vòng thì ghi điểm thật,
ghi lỗi vào --issues và chuyển món khác.

KHÔNG: sửa tay data/*.json, commit thư mục out/, dùng thư viện ngoài cairo/math/random(seed cố định), gọi mạng.

Khi xong một loại, render thử một trận có dùng tài sản đó (vd đặt "unit": "NV093" cho tướng trong battles/T50_*.json,
chạy python -m engine.render <file> --stills 10,20) để chắc engine vẽ đúng, rồi báo lại số món đạt / chưa đạt.
```

## Kiểm tra tiến độ trên điện thoại

Mở `bible/assets_progress.json` trên GitHub: mỗi ID có điểm từng hạng mục và `ok: true` khi đạt mục tiêu.
