# -*- coding: utf-8 -*-
"""GFX_TL_P26 — trục năm phủ lên cảnh cho phim P26 "Hàm Tử" (mã tạm, chờ mã chính thức trong Excel).

Nhịp P26-S10: "Niên biểu từ Hàm Tử đến chặng Chương Dương", "Đối chiếu tên Quốc Toản tại chặng khác"; lời dẫn: phản
công năm 1285 không dừng lại với Hàm Tử, tên Chương Dương và kinh thành Thăng Long sẽ tiếp tục xuất hiện, sự khôi
phục kinh thành. Cả ba mốc chung một năm 1285 (ngoặc năm), xếp theo thứ tự kể của phim, không ghi ngày.
Quốc Toản ghi ở dòng chú thích (S49 xếp ở mạch Tây Kết), không gắn vào mốc Hàm Tử.

Preset:
  "S10" (P26-S10) — ngoặc 1285: Hàm Tử (tô, Trần Nhật Duật) → Chương Dương (chặng tiếp) → Thăng Long (khôi phục).
Dùng: draw(ctx, W, H, t, preset="S10", a=1.0, progress=1.0).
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


META = {"id": "GFX_TL_P26", "ten": "Trục năm cho P26 (mã tạm)", "kind": "graphic", "provisional": True,
        "presets": ["S10"], "scene_presets": {"P26-S10": "S10"}}

PRESETS = {
    "S10": dict(events=[("1285", "Hàm Tử", {"sub": "Trần Nhật Duật"}),
                        ("1285", "Chương Dương", {"sub": "chặng tiếp theo"}),
                        ("1285", "Thăng Long", {"sub": "khôi phục kinh thành"})],
                highlight=0, breaks=[], band=None, groups=[(0, 2, "1285")],
                note="Quốc Toản: ghi ở mạch Tây Kết – một chặng khác"),
}


def draw(ctx, W, H, t=0.0, preset="S10", a=1.0, progress=1.0, events=None, highlight=None):
    """t: giây kể từ lúc hiện trục (nhịp sáng mốc chính); progress 0→1 mở dần (None: tự tính theo t).
    events=[(năm, nhãn)…], highlight="năm": tự đặt mốc (renderer dùng khi nhịp chỉ khớp vài mốc)."""
    _kit().draw(ctx, W, H, PRESETS.get(preset) or PRESETS["S10"], t=t, a=a, progress=progress,
                events=events, highlight=highlight)
