# -*- coding: utf-8 -*-
"""P46_CHI (mã tạm, vai hư cấu chưa chốt) - Chị thợ may (vai hư cấu P46, Đàng Trong 1771–1777): người chị ~25 tuổi, áo năm thân màu chàm cổ đứng cài khuy nách,
quần đen, búi tóc vấn khăn nâu, chân đất; cầm mấy mảnh vải vá (cam="vai").

Lời thoại trong screenplay: speaker "Quân lính" + cast_role "P46_CHI" (xem engine/assets/provisional.json).
Vẽ bằng bộ chung _dan_thuong.py. draw(ctx, kit, anim, ph, view, expr, mouth, cam=..., gio=..., non=...):
cam = vật cầm tay ("giay"|"but"|"vai"|"tui"|"nan"|"goi"|None), gio = xách giỏ tre (toàn thân), non = nón lá (toàn thân).
"""
from engine.assets.characters._dan_thuong import draw_role

META = {"id": "P46_CHI", "ten": "Chị thợ may (vai hư cấu P46)", "height": 0.86, "provisional": True, "fictional": True}
CFG = dict(sex="nu", age="lon", hair="bui_khan", khan=(0.26, 0.19, 0.14), top="dai", top_col=(0.20, 0.31, 0.44),
           pants=(0.12, 0.11, 0.11), chan="tran", cam="vai", skin="#C99062")
CFG["height"] = META["height"]


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", cam="mac_dinh", gio=None, non=False):
    """view="full": toàn thân, gốc = điểm chạm đất, quay phải, 100 đv = 1,8 m.
       view="bust": cận cảnh, gốc giữa ngực, đầu cao ~60 đv. expr/mouth: biểu cảm và khẩu hình."""
    draw_role(ctx, CFG, kit, anim, ph, view, expr, mouth, cam, gio, non)
