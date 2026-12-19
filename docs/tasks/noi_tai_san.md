# Việc: nối tài sản con vật, phương tiện, vũ khí, bối cảnh vào engine (và sửa khung nhân vật cưỡi ngựa)

Repo "Sử Việt 2D" render trận đánh 2D bằng pycairo. Tài sản đã dựng nằm ở `engine/assets/<loại>/<ID>.py`,
nạp bằng `engine.assets.load(kind, iid)` (trả về module hoặc None nếu chưa có file). Hợp đồng hàm từng loại ở
`tools/claude_build_assets.py` (CONTRACTS, gửi kèm). Hiện engine CHỈ dùng tài sản nhân vật (unit "NV…" trong
`engine/sprites.py`); con vật, phương tiện, vũ khí và bối cảnh vẫn vẽ bằng rig mặc định.

Loại và ID:
- `animals/CVxx.py`: con vật (data/animals.json có cột engine_type: horse_war, horse_mongol, horse_small,
  horse_armored, elephant_war, elephant_white, elephant_general, elephant_cargo, buffalo, crocodile, goose,
  bird_crane, bird_crow, turtle_gold). Hợp đồng: draw(ctx, kit, anim, ph, rider=None).
- `props/CVxx.py` (phương tiện: boat_light, boat_tower, boat_cargo, boat_thai, boat_dugout, boat_cannon, gun_cart,
  palanquin) và `props/Vxx.py` (vũ khí, data/weapons.json cột engine_type: spear, bow, crossbow, sword, ...).
  Hợp đồng: draw(ctx, kit, anim, ph, state="normal"); META["kind"] là weapon | vehicle | prop.
- `settings/BCxx.py`: bối cảnh. Hợp đồng: draw(ctx, W, H, t, cam_x, layer, tod), layer sky|far|mid|near|all.
  Kịch bản trận có `"setting": "BCxx"`.

Yêu cầu:
1. `engine/sprites.py`: khi vẽ unit ngựa/voi/thuyền, tra bảng engine_type → ID tài sản (dựng một lần từ
   data/animals.json, ưu tiên món đúng phe/phim nếu có thể; nếu không có file tài sản thì giữ cách vẽ cũ).
   Ngựa/voi có người cưỡi: truyền `rider` là hàm vẽ người cưỡi bằng rig cũ (draw_human ở tư thế ngồi nếu rig hỗ trợ,
   nếu không thì giữ người cưỡi như cách vẽ cũ). Thuyền: vẽ tài sản phương tiện rồi vẽ thủy thủ như cũ nếu hợp lý.
   Giữ nguyên tỉ lệ 100 đơn vị = 1,8 m và các khung BBOX đủ rộng cho tài sản.
2. Vũ khí: CHỈ nối nếu rig có điểm vẽ vũ khí tách riêng mà thay được an toàn; nếu không, không làm và ghi rõ lý do
   trong phần giải thích (đừng phá rig).
3. Bối cảnh: trong `engine/render.py` / `engine/background.py`, nếu có `engine/assets/settings/<setting>.py` thì dùng
   nó vẽ nền theo lớp (sky, far, mid sau lưng quân; near trước quân nếu kiến trúc hiện tại có lớp tiền cảnh), truyền
   cam_x (mét) và tod của kịch bản; không có file thì giữ Background cũ. Bọc try/except: tài sản lỗi thì quay về
   cách cũ và in cảnh báo một lần, không làm hỏng cả trận.
4. Sửa lỗi NV061: tài sản nhân vật có thể tự vẽ kèm ngựa (META có thể có "mounted": True hoặc chiều cao lớn), nên
   khung sprite cỡ người cắt mất ngựa. Với nhân vật có tên (unit "NV…"), dùng khung BBOX của ngựa khi META cho biết
   cưỡi ngựa, hoặc khung đủ rộng tính từ META; không đoán theo tên.
5. Hiệu năng: dùng cache sprite sẵn có; bối cảnh vẽ mỗi khung phải nhanh (nếu chậm, cache các lớp tĩnh theo
   (W, H, tod) rồi chỉ dịch thị sai).
6. Không thêm thư viện ngoài cairo/math/random(seed cố định); không đọc mạng; không sửa data/*.json.
