# -*- coding: utf-8 -*-
"""NV147 – Lý Triện, tướng Lam Sơn (năm 1426), giáp lục, nón chóp đồng, cầm giáo, cưỡi ngựa.

Kit K22 (lục đậm, giáp nâu, viền vàng, nón đồng). Vẽ bằng bộ chung _ky_tuong: ngựa có khối và bóng lệch
theo nắng, người ngồi đúng yên, áo choàng ngắn chỉ phủ lưng (không che chân), giáo dựng nghiêng ra trước,
xung phong thì chĩa ngang; ngã ngựa ra sau xuống đất, nằm ngửa sát đất, bóng kéo theo thân.
Mặt dùng _dan_thuong._head: mũi có khối, ria + chòm râu tách khỏi môi để khẩu hình đọc rõ.
gốc full = điểm chạm đất (100 đơn vị = 1,8 m); bust = giữa ngực, đầu cao ~60 đơn vị."""
from engine.assets.characters._ky_tuong import draw_mounted

META = {"id": "NV147", "ten": "Lý Triện", "height": 1.0}

CFG = {
    "head": {"sex": "nam", "age": "lon", "hair": "khan_van", "khan": (0.10, 0.09, 0.09),
             "rau": "tuong", "rau_col": (0.20, 0.18, 0.17), "brow_col": (0.10, 0.08, 0.07),
             "tuoi_gia": 0.5},
    "non_dong": True,
    "ao_choang": True,
    "choang_col": (0.30, 0.10, 0.08),
    "vu_khi": "giao",
    "ngua": (0.30, 0.21, 0.15),
    "bom": (0.08, 0.06, 0.05),
    "hk": 1.16,
    "height": 1.0,
}


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Lý Triện. view: full | bust; anim: idle/walk/run/attack/die/dead;
    expr: neutral/angry/determined/sad/shout/smile/fear; mouth: X/A/E/I/O/U/F."""
    draw_mounted(ctx, CFG, kit or {}, anim, ph, view, expr, mouth)
