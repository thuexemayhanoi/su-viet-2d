# -*- coding: utf-8 -*-
"""P46_EM (mã tạm, vai hư cấu chưa chốt) - Em thợ may (vai hư cấu P46, Đàng Trong 1771–1777).

Mặc định là cậu em trai ~16 tuổi (giọng nam Thái Sơn trong tools/film_cast.py): tóc búi nhỏ, dải khăn chàm buộc trán,
áo cánh nâu đất, quần ngà, chân đất; cầm túi tiền vải (cam="tui"). gioi="nu" đổi sang cô em gái (búi tóc vấn khăn,
áo năm thân nâu đỏ) nếu chủ dự án chốt vai là nữ.
Lời thoại trong screenplay: speaker "Quân lính" + cast_role "P46_EM" (xem engine/assets/provisional.json).
Vẽ bằng bộ chung _dan_thuong.py.
"""
from engine.assets.characters._dan_thuong import draw_role

META = {"id": "P46_EM", "ten": "Em thợ may (vai hư cấu P46)", "height": 0.88, "provisional": True, "fictional": True}
CFG = dict(sex="nam", age="thieu", hair="khan_buoc", khan=(0.22, 0.31, 0.46), top="canh", top_col=(0.56, 0.37, 0.24),
           pants=(0.86, 0.82, 0.72), chan="tran", cam="tui", skin="#C08856", height=META["height"])
CFG_NU = dict(sex="nu", age="thieu", hair="bui_khan", khan=(0.30, 0.22, 0.16), top="dai", top_col=(0.55, 0.27, 0.22),
              pants=(0.12, 0.11, 0.11), chan="tran", cam="tui", skin="#C99062", height=0.84)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", cam="mac_dinh", gio=None, non=False,
         gioi="nam"):
    """view="full": toàn thân, gốc = điểm chạm đất, quay phải, 100 đv = 1,8 m.
       view="bust": cận cảnh, gốc giữa ngực, đầu cao ~60 đv. expr/mouth: biểu cảm và khẩu hình."""
    draw_role(ctx, CFG_NU if gioi == "nu" else CFG, kit, anim, ph, view, expr, mouth, cam, gio, non)
