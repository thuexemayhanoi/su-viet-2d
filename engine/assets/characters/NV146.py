# -*- coding: utf-8 -*-
"""NV146 – Lê Thạch: tướng trẻ nghĩa quân Lam Sơn, cháu Lê Lợi, tử trận sớm (1420–1423).

Trang phục theo kit K21 (áo vải xanh lá, giáp da nâu, khăn vấn xanh có đuôi khăn), cầm đại đao, cưỡi ngựa
hồng (nâu đỏ). Vẽ bằng bộ chung _ky_tuong (ngựa có khối, người ngồi đúng yên, đao dựng nghiêng ra trước
mặt không cắt qua mặt; ngã ngựa ra sau xuống đất bên trái). Mặt + khẩu hình dùng _dan_thuong._head:
ria rủ, chòm râu cằm (tướng trẻ), mũi có khối, không thè lưỡi.
Ánh sáng một nguồn trên-phải. Không dùng random toàn cục, không đọc file, không mạng."""
from engine.assets.characters._ky_tuong import draw_mounted

META = {"id": "NV146", "ten": "Lê Thạch", "height": 1.0}

CFG = {
    "head": {"sex": "nam", "age": "lon", "hair": "khan_van", "khan": (0.16, 0.40, 0.20),
             "rau": "tuong", "rau_col": (0.10, 0.08, 0.07)},
    "khan_duoi": True,
    "vu_khi": "dao",
    "ngua": (0.50, 0.28, 0.17),
    "bom": (0.13, 0.08, 0.05),
    "hk": 1.16,
    "height": 1.0,
}


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân cưỡi ngựa, gốc = chạm đất, 100 = 1,8 m.
    view="bust": cận cảnh nửa người, gốc = giữa ngực, đầu cao ~60 đơn vị.
    anim: idle | walk | run | attack | die | dead; ph: pha 0..1.
    expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    draw_mounted(ctx, CFG, kit or {}, anim, ph, view, expr, mouth)
