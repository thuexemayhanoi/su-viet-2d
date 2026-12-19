# Việc: viết tools/assign_generals.py để gắn tướng có tên vào kịch bản trận

Repo "Sử Việt 2D" có 81 kịch bản trận `battles/T??_*.json` (khung do tools/new_battle.py sinh ra rồi chỉnh tay).
Mỗi trận có `groups` (id, team "A" = Việt / "B" = đối phương, kit, unit, count, rows, area [x0, x1, y0, y1], facing,...)
và `events` (t, type, group: id hoặc danh sách id, ...). Engine vẽ nhân vật có tên khi `"unit": "NVxxx"` và có file
`engine/assets/characters/NVxxx.py`. Hiện chưa trận nào có tướng có tên.

Nguồn dữ liệu (chỉ đọc, KHÔNG sửa): data/battles.json (cột chi_huy_viet, chi_huy_dich: tên ngăn bằng dấu phẩy,
có thể "không rõ"), data/characters.json (id NVxxx, ten, phe, hang, phim; tên có thể kèm tên khác trong ngoặc,
vd "Đinh Tiên Hoàng (Đinh Bộ Lĩnh)"). Gửi kèm bản rút gọn của hai file.

Viết `tools/assign_generals.py` (chỉ thư viện chuẩn):
1. Với mỗi file battles/*.json: lấy dòng data/battles.json theo "id"; tách tên chỉ huy mỗi phe; khớp tên với
   characters.json (so khớp đã bỏ dấu cách thừa, so cả tên chính và tên trong ngoặc; ưu tiên nhân vật cùng phim
   với trận, rồi hạng A > B > C). Chỉ nhận nhân vật có file tài sản. Tối đa 2 tướng mỗi phe.
2. Mỗi tướng thành một group: id "tuong_<team>_<NV>", team như phe, kit lấy kit của group bộ binh/kỵ binh đầu tiên
   cùng team, unit "NVxxx", count 1, rows 1, facing như group đó, area là một dải hẹp ở phía sau (xa địch) của
   group đó. Nếu team chỉ có thuyền (unit bắt đầu "boat_"), đặt tướng trên bờ phía sau group bộ binh nếu có; nếu
   không có group trên bộ nào thì bỏ qua và báo.
3. Sự kiện: ở mọi event có "group" chứa id group gốc mà tướng bám theo, thêm id tướng vào (biến chuỗi thành danh
   sách nếu cần), để tướng tiến/lùi cùng quân; KHÔNG thêm vào event kiểu "kill" hay sự kiện làm chết quân
   (tướng không chết trong phim trừ khi lịch sử ghi rõ; nếu chi_huy bị bắt/chết, cứ để như vậy, không xử lý).
4. Idempotent: chạy lại thì xóa group "tuong_*" cũ và id của chúng khỏi events trước khi gắn lại. Ghi file giữ
   indent=1, ensure_ascii=False như file gốc. Có cờ --dry-run (chỉ in bảng trận → tướng) và in tóm tắt cuối:
   số trận gắn được, danh sách tên không khớp.
5. Không sửa data/*.json hay bible/*.xlsx.
