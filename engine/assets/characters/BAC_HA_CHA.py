# -*- coding: utf-8 -*-
"""BAC_HA_CHA (mã tạm, vai hư cấu chưa chốt) - Người cha (vai hư cấu P48–P50, nhà dân Bắc Hà 1788–1789): ~45 tuổi, khăn vấn đen, áo giao lĩnh nâu, thắt lưng,
quần ngà, dép cói, ria và chòm râu ngắn; cầm tờ giấy trắng làm lịch (cam="giay", không chữ). Khác NV166
(áo lam, râu nhọn, cầm bút).

Lời thoại trong screenplay: speaker "Quân lính" + cast_role "BAC_HA_CHA" (xem engine/assets/provisional.json).
Vẽ bằng bộ chung _dan_thuong.py. draw(ctx, kit, anim, ph, view, expr, mouth, cam=..., gio=..., non=...):
cam = vật cầm tay ("giay"|"but"|"vai"|"tui"|"nan"|"goi"|None), gio = xách giỏ tre (toàn thân), non = nón lá (toàn thân).
"""
from engine.assets.characters._dan_thuong import draw_role

META = {"id": "BAC_HA_CHA", "ten": "Người cha nhà dân Bắc Hà (vai hư cấu P48–P50)", "height": 0.93, "provisional": True, "fictional": True}
CFG = dict(sex="nam", age="lon", tuoi_gia=1.0, rau=True, rau_col=(0.25, 0.23, 0.22), hair="khan_van",
           khan=(0.11, 0.10, 0.11), top="giao", top_col=(0.42, 0.28, 0.19), sash=(0.30, 0.21, 0.15),
           pants=(0.86, 0.83, 0.74), chan="dep", cam="giay", skin="#C08A58")
CFG["height"] = META["height"]


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", cam="mac_dinh", gio=None, non=False):
    """view="full": toàn thân, gốc = điểm chạm đất, quay phải, 100 đv = 1,8 m.
       view="bust": cận cảnh, gốc giữa ngực, đầu cao ~60 đv. expr/mouth: biểu cảm và khẩu hình."""
    draw_role(ctx, CFG, kit, anim, ph, view, expr, mouth, cam, gio, non)
