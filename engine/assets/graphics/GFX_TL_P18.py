# -*- coding: utf-8 -*-
"""GFX_TL_P18 — trục năm phủ lên cảnh cho phim P18 "Như Nguyệt I" (mã tạm, chờ mã chính thức trong Excel).

Chỉ dùng năm có trong lời dẫn P18: 1075–1076 (chiến dịch trước, Khâm, Liêm, Ung), 1076–1077 (nhà Tống xâm lược,
Đại Việt kháng chiến), 1077 (kháng chiến tại Như Nguyệt). Không mũi tên chuyển quân, không số quân (nhịp S02).
Hai hệ màu nhận diện ở dòng chú thích S02: nhà Tống (Quách Quỳ, Triệu Tiết) – Đại Việt (Lý Thường Kiệt).
Mốc đặt cách đều, không theo tỉ lệ thời gian. Dải băng ở nửa trên khung để chừa phụ đề.

Preset (theo đuôi mã cảnh, renderer tra PRESETS[đuôi]):
  "S01" (P18-S01) — nối tập trước (1075–1076, mờ) sang 1076–1077; ghi chú tên Như Nguyệt sẽ trở lại.
  "S02" (P18-S02) — 1075–1076 → 1076–1077 (tô) → 1077 Như Nguyệt; tên chỉ huy hai phía, hai màu.
  "S10" (P18-S10) — trục dồn sang trái (chừa chỗ chân dung NV071 bên phải), tô 1077 Như Nguyệt.
Dùng: draw(ctx, W, H, t, preset="S02", a=1.0, progress=1.0).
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


META = {"id": "GFX_TL_P18", "ten": "Trục năm cho P18 (mã tạm)", "kind": "graphic", "provisional": True,
        "presets": ["S01", "S02", "S10"],
        "scene_presets": {"P18-S01": "S01", "P18-S02": "S02", "P18-S10": "S10"}}

PRESETS = {
    "S01": dict(events=[("1075–1076", "Khâm, Liêm, Ung", {"kind": "muted", "sub": "chiến dịch tập trước"}),
                        ("1076–1077", "Đại Việt – nhà Tống", {"sub": "trở lại đất Đại Việt"})],
                highlight=1, breaks=[], band=None, xr=(0.20, 0.80),
                note="Tên Như Nguyệt sẽ trở lại trong ba tập tiếp theo"),
    "S02": dict(events=[("1075–1076", "Chiến dịch trước", {"kind": "muted"}),
                        ("1076–1077", "Nhà Tống xâm lược", {"sub": "Đại Việt kháng chiến"}),
                        ("1077", "Như Nguyệt", {"sub": "chống giữ"})],
                highlight=1, breaks=[], band=None,
                note=[("nhà Tống: Quách Quỳ, Triệu Tiết", "b"), ("     ·     ", "m"),
                      ("Đại Việt: Lý Thường Kiệt", "a")]),
    "S10": dict(events=[("1075–1076", "Chiến dịch trước", {"kind": "muted"}),
                        ("1076–1077", "Kháng chiến chống Tống"),
                        ("1077", "Như Nguyệt", {"sub": "sông Cầu ngày nay"})],
                highlight=2, breaks=[], band=None, xr=(0.05, 0.69),
                note="Ký ức về cuộc kháng chiến năm 1077"),
}


def draw(ctx, W, H, t=0.0, preset="S02", a=1.0, progress=1.0, events=None, highlight=None):
    """t: giây kể từ lúc hiện trục (nhịp sáng mốc chính); progress 0→1 mở dần (None: tự tính theo t).
    events=[(năm, nhãn)…], highlight="năm": tự đặt mốc (renderer dùng khi nhịp chỉ khớp vài mốc)."""
    _kit().draw(ctx, W, H, PRESETS.get(preset) or PRESETS["S02"], t=t, a=a, progress=progress,
                events=events, highlight=highlight)
