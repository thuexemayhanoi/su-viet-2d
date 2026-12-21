# -*- coding: utf-8 -*-
"""MAP_P31 — bảng Bạch Đằng (hai mốc 938/1288 và khảo cổ) cho phim P31 (mã tạm, chờ mã chính thức trong Excel).

Ánh sáng P31-S03 ghi "nền sông không có tọa độ hoặc sơ đồ bố trí"; nhịp S03: "Niên biểu tách Ngô Quyền 938 và
nhà Trần 1288", "Chữ nhà Nguyên và Đại Việt", "Niên biểu nối P29, P30 sang 1288". Nhịp S04: "Thẻ tên Cao Quỳ và
khảo cổ Bạch Đằng", "Bảng phân biệt văn bản lịch sử và vật chứng", "Cận chữ niên đại, địa tầng, bồi lấp không sơ đồ",
"Đồ họa câu hỏi về sự thay đổi cảnh quan", "Hình nước ước lệ nhiều lớp", "Dừng bảng ghi cần tiếp tục nghiên cứu".
Giới hạn P31: bãi cọc chỉ nhắc ở mức kết quả nghiên cứu, không dựng sơ đồ → KHÔNG vẽ cọc, luồng, vị trí, đường đi.
Cao Quỳ là nơi có kết quả nghiên cứu (lời dẫn), không đặt chấm định vị.

Preset:
  "hai_moc" (P31-S03) — mặt sông ước lệ; thẻ 938 · Ngô Quyền ≠ 1288 · nhà Trần; Đại Việt | nhà Nguyên; nối P29–P30.
  "khao_co" (P31-S04) — thẻ Cao Quỳ; văn bản lịch sử | vật chứng; niên đại · địa tầng · bồi lấp; câu hỏi cảnh quan;
                        nước nhiều lớp; "Cần tiếp tục nghiên cứu".
Dùng: draw(ctx, W, H, t, preset="hai_moc", a=1.0, progress=1.0).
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

META = {"id": "MAP_P31", "ten": "Bảng Bạch Đằng 938/1288 và khảo cổ cho P31 (mã tạm)", "kind": "map",
        "provisional": True, "presets": ["hai_moc", "khao_co"],
        "scene_presets": {"P31-S03": "hai_moc", "P31-S04": "khao_co"}}

SPECS = {
    "hai_moc": {
        "title": "Bạch Đằng: 938 và 1288",
        "note": K.NOTE_BOARD,
        "ridges": [{"y": 0.66, "amp": 0.10, "seed": 41, "tone": 0.18, "freq": 2.2},
                   {"y": 0.68, "amp": 0.06, "seed": 43, "tone": 0.35, "freq": 1.4}],
        "water": {"y0": 0.655, "y1": 1.0, "rows": 7},
        "items": [
            {"kind": "card", "text": "938", "sub": "Ngô Quyền", "tone": "m", "at": (0.25, 0.33), "w": 0.30,
             "size": 0.060, "sub_ratio": 0.62, "p": 0.22},
            {"kind": "label", "text": "≠", "at": (0.5, 0.36), "size": 0.080, "p": 0.33},
            {"kind": "card", "text": "1288", "sub": "kháng chiến của nhà Trần", "tone": "a", "at": (0.75, 0.33),
             "w": 0.30, "size": 0.060, "sub_ratio": 0.62, "p": 0.40, "hl": True},
            {"kind": "label", "text": "Đại Việt", "at": (0.665, 0.51), "size": 0.038, "tone": "a", "p": 0.50},
            {"kind": "label", "text": "nhà Nguyên", "at": (0.845, 0.51), "size": 0.038, "tone": "b",
             "with_prev": True},
            {"kind": "label", "text": "hai sự kiện – hai thời đại", "at": (0.5, 0.215), "size": 0.034,
             "font": "DejaVu Sans", "bold": False, "p": 0.58},
            {"kind": "label", "text": "Bạch Đằng", "at": (0.5, 0.75), "size": 0.050, "spacing": 0.10, "p": 0.64},
            {"kind": "note", "text": "Nối từ các tập trước: Vân Đồn, Thăng Long (1288)", "at": (0.5, 0.845),
             "size": 0.030, "box": True, "tone": "m", "p": 0.74},
        ],
    },
    "khao_co": {
        "title": "Khảo cổ Bạch Đằng",
        "note": K.NOTE_BOARD,
        "water": {"y0": 0.70, "y1": 1.0, "rows": 9},
        "items": [
            {"kind": "card", "text": "Cao Quỳ", "sub": "kết quả nghiên cứu khảo cổ", "tone": "n", "at": (0.5, 0.245),
             "w": 0.34, "size": 0.048, "sub_ratio": 0.68, "p": 0.20},
            {"kind": "card", "text": "Văn bản lịch sử", "sub": "tài liệu viết", "tone": "n", "at": (0.29, 0.425),
             "w": 0.32, "size": 0.046, "sub_ratio": 0.72, "p": 0.30},
            {"kind": "divider", "x": 0.5, "y0": 0.35, "y1": 0.50, "with_prev": True},
            {"kind": "card", "text": "Vật chứng", "sub": "dấu vết khảo cổ", "tone": "n", "at": (0.71, 0.425),
             "w": 0.32, "size": 0.046, "sub_ratio": 0.72, "p": 0.38},
            {"kind": "label", "text": "niên đại · địa tầng · bồi lấp", "at": (0.5, 0.585), "size": 0.046,
             "p": 0.48},
            {"kind": "label", "text": "Cảnh quan xưa có khác ngày nay?", "at": (0.5, 0.665), "size": 0.034,
             "font": "DejaVu Sans", "bold": False, "p": 0.58},
            {"kind": "card", "text": "Cần tiếp tục nghiên cứu", "tone": "m", "dashed": True, "at": (0.5, 0.80),
             "size": 0.044, "p": 0.72, "hl": True},
        ],
    },
}


def spec(name="hai_moc"):
    return _kit().hud_spec(SPECS.get(name, SPECS["hai_moc"]))


def draw(ctx, W, H, t=0.0, preset="hai_moc", a=1.0, progress=1.0):
    _kit().draw(ctx, W, H, SPECS.get(preset) or SPECS["hai_moc"], t=t, a=a, progress=progress)
