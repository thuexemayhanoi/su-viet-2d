# -*- coding: utf-8 -*-
"""BAC_HA_CON (mã tạm, vai hư cấu chưa chốt) - Người con (vai hư cấu P48–P50): cậu bé ~12 tuổi đang học viết, đầu cạo để chỏm, áo cánh chàm, quần ngà, chân đất;
cầm bút lông (cam="but").

Lời thoại trong screenplay: speaker "Quân lính" + cast_role "BAC_HA_CON" (xem engine/assets/provisional.json).
Vẽ bằng bộ chung _dan_thuong.py. draw(ctx, kit, anim, ph, view, expr, mouth, cam=..., gio=..., non=...):
cam = vật cầm tay ("giay"|"but"|"vai"|"tui"|"nan"|"goi"|None), gio = xách giỏ tre (toàn thân), non = nón lá (toàn thân).
"""
from engine.assets.characters._dan_thuong import draw_role

META = {"id": "BAC_HA_CON", "ten": "Người con nhà dân Bắc Hà (vai hư cấu P48–P50)", "height": 0.72, "self_scaled": True, "provisional": True, "fictional": True}
CFG = dict(sex="nam", age="tre", hair="chom", top="canh", top_col=(0.24, 0.33, 0.46), pants=(0.86, 0.83, 0.74),
           chan="tran", cam="but", skin="#C48C5C")
CFG["height"] = META["height"]


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", cam="mac_dinh", gio=None, non=False):
    """view="full": toàn thân, gốc = điểm chạm đất, quay phải, 100 đv = 1,8 m.
       view="bust": cận cảnh, gốc giữa ngực, đầu cao ~60 đv. expr/mouth: biểu cảm và khẩu hình."""
    draw_role(ctx, CFG, kit, anim, ph, view, expr, mouth, cam, gio, non)
