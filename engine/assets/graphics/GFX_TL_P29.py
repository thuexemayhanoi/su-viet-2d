# -*- coding: utf-8 -*-
"""GFX_TL_P29 — trục năm phủ lên cảnh cho phim P29 "Vân Đồn" (mã tạm, chờ mã chính thức trong Excel).

Nhịp P29-S10: "Chữ Trở lại dòng thời gian 1288". Năm chỉ lấy từ lời dẫn/bối cảnh P29: 1285 (cuộc kháng chiến trước,
mốc mờ), 1287–1288 (Vân Đồn; Vạn Kiếp cuối năm 1287 — giới hạn P29: không khẳng định Vạn Kiếp xảy ra sau Vân Đồn,
nên hai tên đứng chung một mốc, không xếp trước–sau), 1288 (Thăng Long, chương sau). Bạch Đằng chỉ ghi là chặng
tiếp theo, không gán năm/ngày ở đây. Không đường quân, không số quân. Mốc cách đều, không theo tỉ lệ thời gian.

Preset:
  "S10" (P29-S10) — 1285 (mờ) // 1287–1288 Vân Đồn · Vạn Kiếp → 1288 Thăng Long (tô); ghi chú chặng Bạch Đằng.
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


META = {"id": "GFX_TL_P29", "ten": "Trục năm cho P29 (mã tạm)", "kind": "graphic", "provisional": True,
        "presets": ["S10"], "scene_presets": {"P29-S10": "S10"}}

PRESETS = {
    "S10": dict(events=[("1285", "Kháng chiến lần trước", {"kind": "muted"}),
                        ("1287–1288", "Vân Đồn · Vạn Kiếp", {"sub": "không xếp trước – sau"}),
                        ("1288", "Thăng Long", {"sub": "chương sau"})],
                highlight=2, breaks=[0], band=None,
                note="Tiếp theo: chặng Bạch Đằng"),
}


def draw(ctx, W, H, t=0.0, preset="S10", a=1.0, progress=1.0, events=None, highlight=None):
    """t: giây kể từ lúc hiện trục (nhịp sáng mốc chính); progress 0→1 mở dần (None: tự tính theo t).
    events=[(năm, nhãn)…], highlight="năm": tự đặt mốc (renderer dùng khi nhịp chỉ khớp vài mốc)."""
    _kit().draw(ctx, W, H, PRESETS.get(preset) or PRESETS["S10"], t=t, a=a, progress=progress,
                events=events, highlight=highlight)
