# -*- coding: utf-8 -*-
"""P47_ME (mã tạm, vai hư cấu chưa chốt) - Mẹ ở bến (vai hư cấu P47, Gia Định 1784–1785): người mẹ ~38 tuổi, áo năm thân nâu sẫm, quần đen, khăn vấn nâu,
chân đất; cầm bó nan tre vá giỏ (cam="nan"), toàn thân xách giỏ tre (gio=True). non=True: đội nón lá (chỉ toàn thân).

Lời thoại trong screenplay: speaker "Quân lính" + cast_role "P47_ME" (xem engine/assets/provisional.json).
Vẽ bằng bộ chung _dan_thuong.py. draw(ctx, kit, anim, ph, view, expr, mouth, cam=..., gio=..., non=...):
cam = vật cầm tay ("giay"|"but"|"vai"|"tui"|"nan"|"goi"|None), gio = xách giỏ tre (toàn thân), non = nón lá (toàn thân).
"""
from engine.assets.characters._dan_thuong import draw_role

META = {"id": "P47_ME", "ten": "Mẹ ở bến (vai hư cấu P47)", "height": 0.86, "provisional": True, "fictional": True}
CFG = dict(sex="nu", age="lon", tuoi_gia=0.6, hair="bui_khan", khan=(0.46, 0.31, 0.19), top="dai",
           top_col=(0.27, 0.21, 0.17), pants=(0.10, 0.09, 0.09), chan="tran", cam="nan", gio=True, skin="#B98252")
CFG["height"] = META["height"]


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", cam="mac_dinh", gio=None, non=False):
    """view="full": toàn thân, gốc = điểm chạm đất, quay phải, 100 đv = 1,8 m.
       view="bust": cận cảnh, gốc giữa ngực, đầu cao ~60 đv. expr/mouth: biểu cảm và khẩu hình."""
    draw_role(ctx, CFG, kit, anim, ph, view, expr, mouth, cam, gio, non)
