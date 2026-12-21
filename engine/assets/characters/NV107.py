# -*- coding: utf-8 -*-
"""NV107 - Bô lão Diên Hồng (Việt, dân, 1282–1284): vai tập thể vô danh đại diện các bô lão, không phải chân dung
một người có thật. Tóc bạc búi tó cài trâm gỗ, râu bạc dài, lông mày bạc, áo the nâu (màu kit) dài, thắt lưng
nâu đỏ, chân đất, lưng hơi còng, chống gậy gỗ.

Vẽ bằng bộ chung _dan_thuong.py (cùng phong cách NV166). Bản sửa lỗi asset_check: mặt không còn vân "quả dừa",
đầu toàn thân to rõ, cận cảnh gọn trong ô (không tràn), gậy dựng bên phải không cắt qua mặt; khi ngã gậy đổ
dọc thân trên mặt đất, bóng kéo dài theo thân nằm; đầu gật nhẹ theo khẩu hình khi nói.
"""
from engine.assets.characters._dan_thuong import draw_role

META = {"id": "NV107", "ten": "Bô lão Diên Hồng", "height": 0.92, "mau": "#A0522D"}
CFG = dict(sex="nam", age="lon", tuoi_gia=1.6, hair="bui_bac", hair_col=(0.93, 0.92, 0.89),
           brow_col=(0.86, 0.85, 0.82), rau="dai", rau_col=(0.94, 0.93, 0.90), top="giao", top_col="kit",
           sash=(0.63, 0.32, 0.18), pants=(0.62, 0.50, 0.40), chan="tran", cam="gay", cong=7,
           skin="#BF8758", height=META["height"])


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc = điểm chạm đất, quay phải, 100 đv = 1,8 m.
       view="bust": cận cảnh, gốc giữa ngực, đầu cao ~60 đv. expr/mouth: biểu cảm và khẩu hình."""
    draw_role(ctx, CFG, kit, anim, ph, view, expr, mouth)
