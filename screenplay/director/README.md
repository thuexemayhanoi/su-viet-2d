# Lớp kịch bản đạo diễn • Sử Việt 2D

Kế hoạch đề xuất gắn với JSON văn học trên GitHub. Không dùng trực tiếp làm JSON chạy engine. Không kéo dài cảnh tĩnh để đạt số phút, không đưa chi tiết truyền thuyết vào sử liệu, không tự thêm quân số, không máu me; số lượng sprite không phải quân số thật.
 
## Các file
- battles/Txx.json, films/Pxx.json: một tài liệu cùng mã gốc; mỗi dòng cảnh chứa các nhịp và shot đề xuất, mốc ms, profile camera/diễn xuất/ánh sáng/âm thanh và cue lời gốc.
- PROFILES.json: giải nghĩa bốn nhóm profile tái sử dụng; chuyển động tương đối, chưa có pose/đường máy/rig chính xác.
- MASTER_DIRECTOR_MATRIX.csv: 81 trận + 50 phim, trạng thái văn học, shot, cue, phút, hash, status và đường dẫn.
- SUMMARY.json: thống kê, không cộng phút trận vào phim; cảnh battle_ref dẫn tới kế hoạch trận bằng offset, không lặp lời/sound.
- REVIEW_LEDGER.json: bằng chứng QA độc lập; không tự cập nhật PASS.
 
## Tạo và đối soát
Ở checkout đầy đủ của nhánh đang viết:
```
python tools/screenplay_matrix.py
python tools/screenplay_director.py
python tools/screenplay_director.py --check
python -m unittest discover -s tests -p test_screenplay_director.py -v
```
Mỗi lô 5 phim chạy lại. Mốc shot/beat là thời gian màn hình dự kiến; các nhịp chưa có beat_timeline chia đều theo nguồn và đánh dấu proportional_draft. Người đạo diễn phải biên tập khoảng này để tránh các cú máy cơ học hoặc lời dẫn thưa. Không khẳng định thời lượng WAV/hình đã kiểm tra. Chênh hash sau sửa nguồn sẽ khiến --check thất bại cho tới khi dựng lại kế hoạch; review cũ phải nghiệm thu lại.
 
## QA văn bản + đạo diễn trước khi merge
REVIEW_LEDGER.json chỉ được bổ sung sau khi đọc toàn bộ bản nguồn và kế hoạch. Mỗi khóa reviews là mã Txx/Pxx; mẫu trường (không phải dữ liệu QA thật):
```json
{
  "status": "APPROVED_TEXT_AND_DIRECTION",
  "source_sha256": "<hash từ matrix>",
  "plan_sha256": "<hash từ matrix>",
  "reviewer": "<người/phiên QA độc lập>",
  "reviewed_on": "<ngày>",
  "criteria": {
    "history": {"score": 0, "evidence": "<bằng chứng theo cảnh và nguồn>"},
    "story": {"score": 0, "evidence": "<nhận xét>"},
    "direction": {"score": 0, "evidence": "<nhận xét>"},
    "camera": {"score": 0, "evidence": "<nhận xét>"},
    "lighting": {"score": 0, "evidence": "<nhận xét>"},
    "acting_motion": {"score": 0, "evidence": "<nhận xét>"},
    "dialogue_mc": {"score": 0, "evidence": "<nhận xét>"},
    "sound_plan": {"score": 0, "evidence": "<nhận xét>"},
    "timing": {"score": 0, "evidence": "<nhận xét>"},
    "integration": {"score": 0, "evidence": "<nhận xét>"}
  },
  "blockers": []
}
```
Điểm minh họa 0 không đạt. Lịch sử ≥9, các mục khác ≥8, mỗi mục có bằng chứng, không blocker; nguồn phải TEXT_QA_PASS. Không chấm tự động từ JSON. Ghi kiểm soát về ánh sáng, bố cục, cỡ khung, ngắt thoại, diễn xuất, kiểm nhịp và đối chiếu nguồn thực.
```
python tools/screenplay_director.py --merge-gate
```
Lệnh chỉ PASS đủ 131 review khớp phiên bản; còn thiếu/mất hiệu lực thì exit 2. Đây là cổng văn bản/kế hoạch, không xác nhận quality của khung hình, giọng hay mix thật. Không dùng thay QA video.

## Khóa sản xuất
Tuân theo docs/MC_VOICE_GUIDE.md, Ngọc Linh VieNeu-TTS offline đúng preset, cue vid, provenance, kiểm nghe mẫu 20–30 s; không fallback. Chưa khóa tiếng nhân vật, chưa sinh WAV, chưa đo LUFS. SFX chỉ kích đúng sự kiện hình hoặc cue dự kiến sau adapter, không tự gắn sự kiện ngoài nguồn. Mục tiêu sau khi có file thật: -14 LUFS và true peak ≤ -1,5 dBTP. Cấm render hàng loạt ở giai đoạn này. Không commit video, audio stem hoặc model.
