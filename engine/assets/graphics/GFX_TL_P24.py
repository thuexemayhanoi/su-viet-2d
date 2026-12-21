# -*- coding: utf-8 -*-
"""GFX_TL_P24 — trục năm phủ lên cảnh cho phim P24 "Nội Bàng – Vạn Kiếp" (trận T37, T38; mã tạm).

Năm chỉ lấy từ lời dẫn T37-S05 / T38-S04: 1284 (duyệt binh, chuẩn bị), 1285 (Nội Bàng, Vạn Kiếp, quân Nguyên tiến
về kinh thành, Thiên Mạc và việc rời kinh thành – phần tiếp theo), 1288 (Nội Bàng còn được nhắc trong cuộc chiến
năm ấy — mốc mờ, ngăn bằng vạch ngắt để không trộn hai niên đại). Không đường tiến, không bố trí, không số quân.
Mốc đặt cách đều, không theo tỉ lệ thời gian.

Preset (đặt tên theo mã trận để không trùng cảnh P24-Sxx):
  "T37_S05" (T37-S05) — 1284 duyệt binh → 1285 Nội Bàng (tô) // 1288 cuộc kháng chiến khác (mờ).
  "T38_S04" (T38-S04) — một ngoặc năm 1285: Vạn Kiếp (tô) → tiến về kinh thành → Thiên Mạc · Thăng Long (phần sau).
Dùng: draw(ctx, W, H, t, preset="T37_S05", a=1.0, progress=1.0).
Nguồn: vẽ bằng code trong repo, không dùng ảnh.
"""


def _kit():
    import importlib.util
    import os
    import sys
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_truc_nam_kit.py")
    mt = os.path.getmtime(p)
    m = sys.modules.get("_su_viet_truc_nam_kit")
    if m is None or getattr(m, "_MTIME", None) != mt:
        sp = importlib.util.spec_from_file_location("_su_viet_truc_nam_kit", p)
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        m._MTIME = mt
        sys.modules["_su_viet_truc_nam_kit"] = m
    return m


META = {"id": "GFX_TL_P24", "ten": "Trục năm cho P24 / T37–T38 (mã tạm)", "kind": "graphic", "provisional": True,
        "presets": ["T37_S05", "T38_S04"],
        "scene_presets": {"T37-S05": "T37_S05", "T38-S04": "T38_S04"}}

PRESETS = {
    "T37_S05": dict(events=[("1284", "Duyệt binh", {"sub": "chuẩn bị"}),
                            ("1285", "Nội Bàng", {"sub": "thử thách thật sự"}),
                            ("1288", "Cuộc kháng chiến khác", {"kind": "muted", "sub": "Nội Bàng còn được nhắc"})],
                    highlight=1, breaks=[1], band=None,
                    note="Không trộn lẫn hai niên đại 1285 và 1288"),
    "T38_S04": dict(events=[("1285", "Vạn Kiếp", {"sub": "quân Trần gặp bất lợi"}),
                            ("1285", "Hướng về kinh thành", {"sub": "quân Nguyên tiếp tục tiến"}),
                            ("1285", "Thiên Mạc · Thăng Long", {"sub": "phần tiếp theo"})],
                    highlight=0, breaks=[], band=None, groups=[(0, 2, "1285")],
                    note="Cùng năm 1285 – chưa phải đoạn kết của chiến dịch"),
}


def draw(ctx, W, H, t=0.0, preset="T37_S05", a=1.0, progress=1.0, events=None, highlight=None):
    """t: giây kể từ lúc hiện trục (nhịp sáng mốc chính); progress 0→1 mở dần (None: tự tính theo t).
    events=[(năm, nhãn)…], highlight="năm": tự đặt mốc (renderer dùng khi nhịp chỉ khớp vài mốc)."""
    _kit().draw(ctx, W, H, PRESETS.get(preset) or PRESETS["T37_S05"], t=t, a=a, progress=progress,
                events=events, highlight=highlight)
