# -*- coding: utf-8 -*-
"""MAP_P30 — bảng niên biểu 1288 cho phim P30 (mã tạm, chờ mã chính thức trong Excel).

Nhịp P30-S07: "Chữ tình thế khó khăn của quân Nguyên", "Hai ô 1288: chiếm kinh thành và tiếp tục kháng chiến",
"Chữ chặng cuối: quyết định rút quân", "Tên Thoát Hoan không kèm lời tưởng tượng", "Chữ Bạch Đằng như tên chương
tiếp, không sơ đồ"; ánh sáng: "Bảng niên biểu trung tính, không bản đồ đường rút". Bối cảnh P30: "Đầu 1288, quân
Nguyên chiếm Thăng Long nhưng gặp khó khăn…". Vì vậy đây là BẢNG CHỮ trên giấy kẻ dòng: không đường rút, không
mũi tên chuyển quân, không gán lời/nội tâm cho Thoát Hoan (chỉ ghi tên, đặt ở phía nhà Nguyên).

Preset:
  "nien_bieu_1288" (P30-S07) — tình thế khó khăn → hai ô 1288 → chặng cuối rút quân → tên chương tiếp Bạch Đằng.
Dùng: draw(ctx, W, H, t, preset="nien_bieu_1288", a=1.0, progress=1.0).
Nguồn: vẽ bằng code trong repo, không dùng ảnh.
"""


def _kit():
    import importlib.util
    import os
    import sys
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_ban_do_kit.py")
    mt = os.path.getmtime(p)
    m = sys.modules.get("_su_viet_ban_do_kit")
    if m is None or getattr(m, "_MTIME", None) != mt:
        sp = importlib.util.spec_from_file_location("_su_viet_ban_do_kit", p)
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        m._MTIME = mt
        sys.modules["_su_viet_ban_do_kit"] = m
    return m


K = _kit()

META = {"id": "MAP_P30", "ten": "Bảng niên biểu 1288 cho P30 (mã tạm)", "kind": "map", "provisional": True,
        "presets": ["nien_bieu_1288"], "scene_presets": {"P30-S07": "nien_bieu_1288"}}

SPECS = {
    "nien_bieu_1288": {
        "title": "1288 – tình thế của quân Nguyên",
        "note": K.NOTE_BOARD,
        "rules": [0.19, 0.53, 0.86],
        "items": [
            {"kind": "note", "text": "Quân Nguyên gặp khó khăn trong việc tiếp tục cuộc chiến", "at": (0.5, 0.245),
             "size": 0.034, "p": 0.20},
            {"kind": "card", "text": "Chiếm kinh thành", "sub": "quân Nguyên vào Thăng Long, đầu 1288", "tone": "b",
             "at": (0.29, 0.385), "w": 0.36, "sub_ratio": 0.68, "p": 0.32},
            {"kind": "card", "text": "Tiếp tục kháng chiến", "sub": "Đại Việt còn nhiều thử thách", "tone": "a",
             "at": (0.71, 0.385), "w": 0.36, "sub_ratio": 0.68, "p": 0.42},
            {"kind": "card", "text": "Thoát Hoan", "sub": "phía nhà Nguyên", "tone": "b", "at": (0.20, 0.665),
             "w": 0.23, "size": 0.042, "sub_ratio": 0.72, "p": 0.52},
            {"kind": "card", "text": "Chặng cuối: quyết định rút quân", "sub": "kết quả của nhiều sự kiện",
             "tone": "n", "at": (0.62, 0.665), "w": 0.50, "sub_ratio": 0.68, "p": 0.62, "hl": True},
            {"kind": "note", "text": "Chương tiếp: Bạch Đằng", "at": (0.5, 0.815), "size": 0.034, "box": True,
             "tone": "m", "bold": True, "p": 0.74},
        ],
    },
}


def spec(name="nien_bieu_1288"):
    return _kit().hud_spec(SPECS.get(name, SPECS["nien_bieu_1288"]))


def draw(ctx, W, H, t=0.0, preset="nien_bieu_1288", a=1.0, progress=1.0):
    _kit().draw(ctx, W, H, SPECS.get(preset) or SPECS["nien_bieu_1288"], t=t, a=a, progress=progress)
