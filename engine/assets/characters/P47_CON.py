# -*- coding: utf-8 -*-
"""P47_CON (mã tạm, vai hư cấu chưa chốt) - Con ở bến (vai hư cấu P47): cậu bé ~11 tuổi, đầu cạo để chỏm, áo cánh nâu nhạt, quần lửng nâu sẫm, chân đất;
cầm gói hàng bọc lá (cam="goi").

Lời thoại trong screenplay: speaker "Quân lính" + cast_role "P47_CON" (xem engine/assets/provisional.json).
Vẽ bằng bộ chung _dan_thuong.py. draw(ctx, kit, anim, ph, view, expr, mouth, cam=..., gio=..., non=...):
cam = vật cầm tay ("giay"|"but"|"vai"|"tui"|"nan"|"goi"|None), gio = xách giỏ tre (toàn thân), non = nón lá (toàn thân).
"""
from engine.assets.characters._dan_thuong import draw_role

META = {"id": "P47_CON", "ten": "Con ở bến (vai hư cấu P47)", "height": 0.68, "self_scaled": True, "provisional": True, "fictional": True}
CFG = dict(sex="nam", age="tre", hair="chom", top="canh", top_col=(0.68, 0.51, 0.33), pants=(0.32, 0.26, 0.21),
           quan_ngan=True, chan="tran", cam="goi", skin="#BE8656")
CFG["height"] = META["height"]


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", cam="mac_dinh", gio=None, non=False):
    """view="full": toàn thân, gốc = điểm chạm đất, quay phải, 100 đv = 1,8 m.
       view="bust": cận cảnh, gốc giữa ngực, đầu cao ~60 đv. expr/mouth: biểu cảm và khẩu hình."""
    draw_role(ctx, CFG, kit, anim, ph, view, expr, mouth, cam, gio, non)
