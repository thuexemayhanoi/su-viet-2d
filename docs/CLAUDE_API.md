# Dựng 330 món bằng Claude API

Script `tools/claude_build_assets.py` gọi Claude để viết code vẽ từng món trong series bible:
187 nhân vật, 45 vũ khí và đạo cụ, 8 phương tiện, 14 con vật, 76 bối cảnh.

Mỗi món đi qua vòng: **viết code → render ảnh xem trước → Claude xem ảnh và chấm theo bảng mục tiêu → sửa** (tối đa `--rounds` vòng).
Tiến độ lưu ở `bible/assets_progress.json` (điểm từng hạng mục, lỗi còn lại, số token). Chạy lại lệnh thì món đã đạt được bỏ qua.

## Chạy từ điện thoại (GitHub Actions, không cần máy tính)

1. Lấy khóa API ở console.anthropic.com → API Keys → Create Key (nạp tiền ở mục Billing).
2. Mở github.com/thuexemayhanoi/su-viet-2d bằng trình duyệt điện thoại → Settings → Secrets and variables → Actions
   → New repository secret: tên `ANTHROPIC_API_KEY`, giá trị là khóa vừa tạo.
3. Tab Actions → "Dựng tài sản bằng Claude" → Run workflow → chọn loại, hạng, số món → Run.
4. Chạy xong, code tự vào `engine/assets/`, ảnh xem trước và bảng điểm ở thư mục `previews/` (mở `previews/README.md`).

Lần đầu để mặc định (3 vai chính) để xem chất lượng và chi phí, rồi mới tăng `limit` hoặc chọn `all`.

## Cài và chạy trên máy tính

```bash
git clone https://github.com/thuexemayhanoi/su-viet-2d && cd su-viet-2d
pip install -r requirements.txt anthropic
export ANTHROPIC_API_KEY=sk-ant-...        # khóa API của bạn (console.anthropic.com)

# 1) Thử 3 vai chính trước, xem ảnh trong out/previews/ và số token trong bible/assets_progress.json
python tools/claude_build_assets.py --type characters --rank A --limit 3

# 2) Ổn thì chạy theo từng đợt
python tools/claude_build_assets.py --type characters --rank A --workers 3      # 51 vai chính (model mạnh)
python tools/claude_build_assets.py --type characters --rank B,C --workers 4    # 136 vai phụ
python tools/claude_build_assets.py --type animals  --workers 4                 # 14 con vật
python tools/claude_build_assets.py --type props    --workers 4                 # 53 vũ khí, phương tiện
python tools/claude_build_assets.py --type settings --workers 3                 # 76 bối cảnh

# 3) Đưa kết quả lên repo
git add engine/assets bible/assets_progress.json && git commit -m "Thêm tài sản dựng bằng Claude" && git push
```

`--dry-run` chỉ đếm việc, không gọi API. `--ids NV093,NV149` làm đúng vài món. `--redo` làm lại món đã đạt.

## Model và chi phí

- Mặc định: `claude-sonnet-5-5` cho vai phụ, đạo cụ, bối cảnh; `claude-opus-5-5` cho 51 vai chính hạng A (`--hero-model`).
- Phần hướng dẫn chung (phong cách + code engine) được cache 1 giờ nên các lần gọi sau rẻ hơn.
- Ước lượng thô: mỗi món khoảng 2–4 lần gọi, mỗi lần ra 4–8 nghìn token. Hãy chạy đợt `--limit 3` trước rồi nhân số token trong `bible/assets_progress.json` để tính chi phí cả bộ theo bảng giá hiện hành của Anthropic.

## Engine dùng tài sản thế nào

- Nhân vật: trong kịch bản trận, đặt `"unit": "NV093"` cho nhóm 1 người là engine vẽ đúng Trần Hưng Đạo thay cho "lính tướng" chung.
- Vũ khí, con vật, bối cảnh: module nằm ở `engine/assets/<loại>/<ID>.py` theo hợp đồng hàm trong script; phần nối vào engine (bối cảnh thay nền tự sinh, cảnh thoại dùng `view="bust"` với `expr` và `mouth`) là việc tiếp theo, xem lời nhắc cho Claude Code bên dưới.

## Lời nhắc cho Claude Code (khi muốn Claude Code làm tiếp trong repo)

Dán nguyên văn vào Claude Code mở tại thư mục repo:

```
Đọc README.md, CLAUDE.md và docs/CLAUDE_API.md của repo su-viet-2d.
Mục tiêu: đưa hai demo T21 và T79 lên mức chấm của bảng mục tiêu (kiến trúc 8, cây cối 8, đạo cụ 8, khuôn mặt 8,
trang phục 8, biểu cảm 8, chuyển động 7, khẩu hình 7, ánh sáng-bóng đổ 9, góc máy 8, âm thanh 9, liên tục 9).
Làm theo thứ tự, mỗi bước xuất ảnh bằng --stills, tự chấm theo bảng, chỉ sang bước sau khi đạt:
1. Nối engine/assets vào engine: bối cảnh BCxx thay nền tự sinh khi có file; vũ khí/con vật dùng module riêng khi có.
2. Ánh sáng và bóng đổ: bóng dưới chân mọi đơn vị theo hướng nắng, ánh sáng theo giờ (tod), sương khói theo chiều sâu,
   bộ màu điện ảnh, làm mờ hậu cảnh ở cảnh cận.
3. Cảnh thoại: thêm loại cảnh "dialogue" vào kịch bản (2 nhân vật view="bust", expr theo câu, mouth theo âm tiết tiếng Việt
   lấy từ thời lượng giọng VieNeu), máy quay cắt qua lại như phim.
4. Ráp phim: nối cảnh thoại + bản đồ + trận theo 3 hồi trong sheet Phim, xuất một phim 20–60 phút, âm thanh qua engine.audio.
Không sửa tay data/*.json, không commit out/, không gọi API trả phí trong engine. Commit và push sau mỗi bước đạt.
```
