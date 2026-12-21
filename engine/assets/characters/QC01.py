# -*- coding: utf-8 -*-
"""QC01 (mã tạm) - "Quân lính": vai quần chúng có thoại, dựng theo kit (quân phục) của từng phim.

Thay cho người nói "Quân lính" trong kịch bản (không có mã NV). Không phải nhân vật lịch sử có tên.
Chưa có mã trong Excel (sheet Vai_quan_chung): chủ dự án cấp mã chính thức rồi đổi tên file.
Vẽ hoàn toàn bằng code (cairo, cắt giấy 2D), màu và kiểu mũ/khiên lấy từ kit (data/kits.json).
Kit chỉ là ước lệ (ví dụ K10/K11 ở Bạch Đằng 938): không khẳng định là quân phục phục dựng.

view="full": gọi engine.rig.draw_human (gốc ở điểm chạm đất, 100 đơn vị = 1,8 m, quay mặt sang phải),
  thêm mắt/lông mày/miệng theo expr, mouth cho các tư thế đứng/đi/chạy.
view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao ~60 đơn vị; 7 biểu cảm, 7 khẩu hình.
Tham số thêm: unit (spear|halberd|archer|crossbow|sword_shield|flag|general|civilian, như rig) và
variant (số nguyên) đổi khuôn mặt (ria, tuổi, má) để nhiều người lính nói liên tiếp không giống hệt nhau.
"""
import math
from engine import rig
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

TAU = math.tau
META = {"id": "QC01", "ten": "Quân lính (vai quần chúng theo kit, mã tạm)", "height": 1.0, "provisional": True}

HAIR = (0.08, 0.06, 0.05)
LIP = (0.55, 0.26, 0.20)
MOUTH_IN = (0.22, 0.07, 0.05)
WHITE = (0.96, 0.95, 0.92)
PUPIL = (0.05, 0.03, 0.02)
IRON = (0.62, 0.64, 0.68)
WOOD = (0.45, 0.30, 0.17)
LIGHT_EDGE = (1.0, 0.92, 0.75)

# (ria mép, râu cằm, nếp nhăn, độ rộng má, lông mày dày)
VARIANTS = [
    (False, False, False, 1.00, 1.0),
    (True, False, False, 1.04, 1.2),
    (True, True, True, 0.98, 1.1),
    (False, False, False, 1.10, 0.9),
    (False, True, False, 0.95, 1.3),
    (True, False, True, 1.02, 1.0),
]


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.4):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _kit(kit):
    kit = kit or {}

    def h(k, d):
        return hex2rgb(kit.get(k) or d)
    K = dict(ao=h("mau_ao", "#8D6E63"), giap=h("mau_giap", "#6D4C41"), vien=h("mau_vien", "#FFB300"),
             da=h("mau_da", "#C68E5A"), co=h("mau_co", kit.get("mau_vien") or "#C62828"),
             mu=kit.get("mu") or "none", khien=kit.get("khien") or "none")
    K["armored"] = K["mu"] not in ("none", "headwrap", "han_cap")
    return K


# ---------------------------------------------------------------- mặt
def _face(ctx, cx, cy, R, expr, mouth, skin, var, lw=1.0):
    mus, beard, wr, cheek, bw = VARIANTS[var % len(VARIANTS)]

    def P(x, y):
        return (cx + x * R, cy + y * R)

    lid = {"angry": 0.35, "determined": 0.28, "smile": 0.28, "sad": 0.12}.get(expr, 0.0)
    er = {"fear": 0.15, "shout": 0.13}.get(expr, 0.115)
    # tai (phía sau, bên trái vì mặt quay phải). 21/12, báo cáo máy 3 (P24, 2099,5 s): tai cũ ở (−0,14; 0,06),
    # ngay dưới mắt phía sau, nên viền tai bao quanh mắt trông như kính một mắt
    _circle(ctx, *P(-0.66, 0.04), 0.17 * R, skin, lw=lw)
    _circle(ctx, *P(-0.64, 0.04), 0.07 * R, shade(skin, 0.8), outline=False)
    for ex, sc in ((0.22, 1.0), (-0.16, 0.8)):
        ec = P(ex, -0.1)
        r = er * R * sc
        _circle(ctx, ec[0], ec[1], r, WHITE, outline=False)
        _circle(ctx, ec[0] + 0.03 * R, ec[1], 0.065 * R, PUPIL, outline=False)
        _circle(ctx, ec[0] + 0.05 * R, ec[1] - 0.03 * R, 0.02 * R, (1, 1, 1), outline=False)
        if lid > 0:
            top = ec[1] - r - 1
            bot = ec[1] - r + 2 * r * lid
            _poly(ctx, [(ec[0] - r - 1, top), (ec[0] + r + 1, top), (ec[0] + r + 1, bot), (ec[0] - r - 1, bot)],
                  skin, outline=False)
            _seg(ctx, (ec[0] - r, bot), (ec[0] + r, bot), 1.4 * lw, OUTLINE, outline=False)
        else:
            _seg(ctx, (ec[0] - r, ec[1] - r * 0.9), (ec[0] + r, ec[1] - r * 0.9), min(1.2 * lw, 0.055 * R), OUTLINE,
                 outline=False)
        if expr == "sad":
            _seg(ctx, (ec[0] - r * 0.6, ec[1] + r * 1.4), (ec[0] + r * 0.6, ec[1] + r * 1.2), 0.8 * lw,
                 shade(skin, 0.7), outline=False)
    brow = {
        "angry": ((-0.12, -0.36), (0.12, -0.22)),
        "sad": ((-0.12, -0.24), (0.12, -0.36)),
        "fear": ((-0.12, -0.38), (0.12, -0.44)),
        "shout": ((-0.12, -0.38), (0.12, -0.34)),
        "smile": ((-0.12, -0.32), (0.12, -0.36)),
        "determined": ((-0.12, -0.30), (0.12, -0.27)),
    }.get(expr, ((-0.12, -0.31), (0.12, -0.31)))
    # mày: nét có trần theo cỡ đầu và nâng 0,05 R — ở toàn thân (R 9,5) mày cũ dày ~0,2 R chạm mi thành dải
    # đen như đeo kính (21/12, báo cáo máy 3 P25, máy 5 P41)
    for ex in (0.22, -0.16):
        a, b = brow
        _seg(ctx, P(ex + a[0], a[1] - 0.05), P(ex + b[0], b[1] - 0.05), min(3.0 * bw * lw, 0.11 * R * bw), HAIR,
             outline=False)
    if wr:                                               # nếp nhăn tuổi trung niên
        _seg(ctx, P(0.06, -0.52), P(0.30, -0.54), 0.8 * lw, shade(skin, 0.72), outline=False)
        _seg(ctx, P(0.10, 0.18), P(0.16, 0.36), 0.8 * lw, shade(skin, 0.75), outline=False)
    # mũi
    _seg(ctx, P(0.33, -0.06), P(0.41, 0.10), 1.7 * lw, shade(skin, 0.8), outline=False)
    _seg(ctx, P(0.31, 0.13), P(0.40, 0.14), 1.3 * lw, shade(skin, 0.7), outline=False)
    if expr == "smile":
        _circle(ctx, *P(0.10, 0.22), 0.09 * R * cheek, mix(skin, (0.85, 0.35, 0.30), 0.35), outline=False)
    if beard:
        _poly(ctx, [P(0.14, 0.58), P(0.42, 0.56), P(0.30, 0.82), P(0.20, 0.80)], HAIR, outline=False)
    _mouth(ctx, cx, cy, R, mouth, expr, lw)
    if mus:
        _poly(ctx, [P(0.16, 0.33), P(0.30, 0.28), P(0.42, 0.34), P(0.40, 0.38), P(0.30, 0.34), P(0.18, 0.38)],
              HAIR, outline=False)


def _mouth(ctx, cx, cy, R, code, expr, lw=1.0):
    """Khẩu hình tiếng Việt: X ngậm, A, E, I, O, U, F (răng trên chạm môi dưới)."""
    lift = {"smile": -0.04, "sad": 0.04, "angry": 0.02, "fear": 0.02}.get(expr, 0.0)
    k = 1.3 if expr == "shout" else 1.0
    mx, my = 0.28, 0.45

    def P(x, y):
        return (cx + x * R, cy + y * R)

    if code == "A":
        _ell(ctx, *P(mx, my + 0.02), 0.085 * k * R, 0.12 * k * R, MOUTH_IN, lw=1.1 * lw)
        _ell(ctx, *P(mx, my + 0.07 * k), 0.045 * k * R, 0.028 * k * R, (0.75, 0.35, 0.35), False)
    elif code == "E":
        _ell(ctx, *P(mx, my + lift * 0.5), 0.10 * k * R, 0.055 * k * R, MOUTH_IN, lw=1.1 * lw)
        _seg(ctx, P(mx - 0.07, my - 0.01), P(mx + 0.07, my - 0.01), 1.0 * lw, WHITE, outline=False)
    elif code == "I":
        _poly(ctx, [P(mx - 0.12, my + lift), P(mx, my - 0.01), P(mx + 0.12, my + lift), P(mx, my + 0.05)],
              MOUTH_IN, lw=1.1 * lw)
    elif code == "O":
        _ell(ctx, *P(mx, my), 0.08 * k * R, 0.095 * k * R, LIP, lw=1.2 * lw)
        _ell(ctx, *P(mx, my), 0.05 * k * R, 0.068 * k * R, MOUTH_IN, False)
    elif code == "U":
        _ell(ctx, *P(mx + 0.01, my), 0.065 * k * R, 0.055 * k * R, LIP, lw=1.2 * lw)
        _ell(ctx, *P(mx + 0.01, my), 0.033 * k * R, 0.03 * k * R, MOUTH_IN, False)
    elif code == "F":
        _poly(ctx, [P(mx - 0.09, my - 0.03), P(mx + 0.09, my - 0.03), P(mx + 0.09, my + 0.01),
                    P(mx - 0.09, my + 0.01)], WHITE, lw=1.0 * lw)
        _ell(ctx, *P(mx, my + 0.035), 0.10 * k * R, 0.035 * k * R, LIP, lw=1.0 * lw)
    else:
        _seg(ctx, P(mx - 0.10, my + lift * 0.6), P(mx + 0.10, my + lift * 0.6), 3.2 * lw, OUTLINE, outline=False)
        _seg(ctx, P(mx - 0.09, my + lift * 0.6), P(mx + 0.09, my + lift * 0.6), 2.0 * lw, LIP, outline=False)


# ---------------------------------------------------------------- mũ cỡ cận cảnh
def _helmet(ctx, style, cx, cy, R, K):
    metal, trim, cloth = K["giap"], K["vien"], K["ao"]
    if style == "conical_bronze":
        bronze = mix(metal, (0.80, 0.60, 0.20), 0.45)
        top = (cx + 0.08 * R, cy - 2.15 * R)
        _poly(ctx, [(cx - 1.55 * R, cy - 0.36 * R), (cx + 1.55 * R, cy - 0.36 * R), top], bronze)
        _poly(ctx, [(cx + 0.15 * R, cy - 0.36 * R), (cx + 1.55 * R, cy - 0.36 * R), top], shade(bronze, 0.72),
              outline=False)
        _seg(ctx, (cx - 1.2 * R, cy - 0.7 * R), top, 1.2, mix(bronze, LIGHT_EDGE, 0.5), outline=False)
        _seg(ctx, (cx - 1.55 * R, cy - 0.36 * R), (cx + 1.55 * R, cy - 0.36 * R), 3.0, trim, outline=False)
    elif style in ("pointed_iron", "round_iron"):
        ctx.arc(cx, cy - 0.22 * R, 1.12 * R, math.pi, TAU)
        ctx.close_path()
        _c(ctx, metal)
        ctx.fill_preserve()
        ctx.set_line_width(1.8)
        _c(ctx, OUTLINE)
        ctx.stroke()
        ctx.arc(cx, cy - 0.22 * R, 1.12 * R, math.pi * 1.55, TAU)
        ctx.line_to(cx, cy - 0.22 * R)
        ctx.close_path()
        _c(ctx, shade(metal, 0.75))
        ctx.fill()
        for k in range(1, 4):                            # gân phiến sắt
            a = math.pi + k * math.pi / 4
            _seg(ctx, (cx + math.cos(a) * 0.3 * R, cy - 0.22 * R + math.sin(a) * 0.3 * R),
                 (cx + math.cos(a) * 1.08 * R, cy - 0.22 * R + math.sin(a) * 1.08 * R), 0.9,
                 shade(metal, 0.6), outline=False)
        _seg(ctx, (cx - 1.12 * R, cy - 0.24 * R), (cx + 1.12 * R, cy - 0.24 * R), 2.4, trim, outline=False)
        # tấm che gáy (phía sau = bên trái)
        _poly(ctx, [(cx - 1.12 * R, cy - 0.24 * R), (cx - 1.30 * R, cy + 0.75 * R), (cx - 0.62 * R, cy + 0.80 * R),
                    (cx - 0.55 * R, cy - 0.24 * R)], shade(metal, 0.82))
        if style == "pointed_iron":
            _seg(ctx, (cx, cy - 1.32 * R), (cx, cy - 2.05 * R), 2.6, metal)
            _circle(ctx, cx, cy - 2.12 * R, 0.16 * R, trim, lw=1.0)
    elif style == "han_cap":
        _poly(ctx, [(cx - 0.70 * R, cy - 0.62 * R), (cx + 0.62 * R, cy - 0.66 * R), (cx + 0.48 * R, cy - 1.55 * R),
                    (cx - 0.52 * R, cy - 1.55 * R)], (0.10, 0.10, 0.10))
        _seg(ctx, (cx - 0.2 * R, cy - 1.55 * R), (cx + 0.4 * R, cy - 1.95 * R), 2.0, trim, outline=False)
    elif style == "headwrap":
        _poly(ctx, [(cx - 1.08 * R, cy - 0.18 * R), (cx + 1.0 * R, cy - 0.36 * R), (cx + 0.86 * R, cy - 1.10 * R),
                    (cx - 0.10 * R, cy - 1.25 * R), (cx - 0.95 * R, cy - 0.95 * R)], cloth)
        _seg(ctx, (cx - 1.0 * R, cy - 0.30 * R), (cx + 0.95 * R, cy - 0.48 * R), 1.6, shade(cloth, 0.65), outline=False)
        _seg(ctx, (cx - 0.95 * R, cy - 0.45 * R), (cx - 1.55 * R, cy + 0.30 * R), 0.30 * R, cloth)
    elif style == "feather":
        _poly(ctx, [(cx - 1.0 * R, cy - 0.30 * R), (cx + 1.0 * R, cy - 0.40 * R), (cx + 0.95 * R, cy - 0.75 * R),
                    (cx - 1.0 * R, cy - 0.70 * R)], trim)
        for i, a in enumerate((-35, -15, 5, 25)):
            base = (cx - 0.2 * R + i * 0.18 * R, cy - 0.72 * R)
            _seg(ctx, base, _pt(base, 180 + a, 1.9 * R + (i % 2) * 0.5 * R), 4.0, mix(trim, (1, 1, 1), 0.3))
    elif style == "mongol_fur":
        _poly(ctx, [(cx - 0.95 * R, cy - 0.75 * R), (cx + 0.95 * R, cy - 0.75 * R), (cx + 0.32 * R, cy - 2.0 * R),
                    (cx - 0.32 * R, cy - 2.0 * R)], metal)
        _poly(ctx, [(cx - 1.35 * R, cy - 0.25 * R), (cx + 1.25 * R, cy - 0.25 * R), (cx + 1.15 * R, cy - 0.85 * R),
                    (cx - 1.25 * R, cy - 0.85 * R)], (0.42, 0.30, 0.20))
        _seg(ctx, (cx - 1.15 * R, cy - 0.40 * R), (cx - 1.65 * R, cy + 0.85 * R), 0.4 * R, (0.42, 0.30, 0.20))
    elif style == "thai_pointed":
        _poly(ctx, [(cx - 0.95 * R, cy - 0.40 * R), (cx + 0.95 * R, cy - 0.40 * R), (cx, cy - 3.0 * R)],
              (0.85, 0.65, 0.15))
        _seg(ctx, (cx - 0.95 * R, cy - 0.42 * R), (cx + 0.95 * R, cy - 0.42 * R), 2.4, trim, outline=False)
    elif style == "qing_cap":
        _poly(ctx, [(cx - 1.35 * R, cy - 0.40 * R), (cx + 1.35 * R, cy - 0.40 * R), (cx + 0.85 * R, cy - 1.25 * R),
                    (cx - 0.85 * R, cy - 1.25 * R)], (0.12, 0.12, 0.14))
        _circle(ctx, cx, cy - 1.35 * R, 0.30 * R, (0.80, 0.10, 0.10), outline=False)
        for dx in (-0.35, 0.0, 0.35):
            _seg(ctx, (cx, cy - 1.25 * R), (cx + dx * 1.6 * R, cy - 0.55 * R), 1.5, (0.80, 0.10, 0.10), outline=False)


def _head(ctx, hc, R, K, expr, mouth, var):
    cheek = VARIANTS[var % len(VARIANTS)][3]
    skin = K["da"]
    # tóc gáy và búi (lộ dưới mũ, phía sau)
    _circle(ctx, hc[0] - 0.55 * R, hc[1] - 0.55 * R, 0.62 * R, HAIR, outline=False)
    _ell(ctx, hc[0], hc[1], R * cheek, R, shade(skin, 0.80), lw=1.5)
    _ell(ctx, hc[0] - 0.6, hc[1] - 0.6, R * cheek - 0.9, R - 0.9, skin, outline=False)
    if K["mu"] in ("none", "han_cap"):
        _poly(ctx, [(hc[0] - 1.0 * R, hc[1] - 0.05 * R), (hc[0] - 0.8 * R, hc[1] - 0.80 * R),
                    (hc[0] + 0.1 * R, hc[1] - 1.02 * R), (hc[0] + 0.75 * R, hc[1] - 0.70 * R),
                    (hc[0] + 0.2 * R, hc[1] - 0.60 * R), (hc[0] - 0.55 * R, hc[1] - 0.25 * R)], HAIR, outline=False)
        if K["mu"] == "none":
            _circle(ctx, hc[0] - 0.35 * R, hc[1] - 1.08 * R, 0.34 * R, HAIR, outline=False)
    _face(ctx, hc[0], hc[1], R, expr, mouth, skin, var)
    _helmet(ctx, K["mu"], hc[0], hc[1], R, K)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, K, ph, expr, mouth, unit, var):
    s = math.sin(TAU * ph)
    ctx.translate(0, 1.2 * s)
    # vũ khí sau lưng theo đơn vị
    if unit in ("spear", "halberd", "general", "flag"):
        _seg(ctx, (-30, 75), (-22, -150), 4.0, WOOD)
        if unit == "flag":
            _poly(ctx, [(-22, -150), (24, -142), (20, -112), (-24, -118)], K["co"], lw=1.4)
        else:
            _poly(ctx, [(-24.5, -150), (-19.5, -150), (-21.5, -172)], IRON, lw=1.2)
    elif unit == "archer":
        ctx.move_to(-38, -60)
        ctx.curve_to(-60, -10, -60, 30, -38, 75)
        ctx.set_line_width(4.0)
        _c(ctx, WOOD)
        ctx.stroke()
    elif unit in ("sword_shield", "straw_shield") and K["khien"] != "none":
        _circle(ctx, -36, 10, 30, mix(K["giap"], (0.62, 0.48, 0.25), 0.5), lw=1.6)
    _poly(ctx, [(-8, -38), (8, -38), (9, -50), (-9, -50)], shade(K["da"], 0.85), lw=1.2)
    body = [(-42, 70), (-44, -26), (-31, -41), (-14, -45), (14, -45), (31, -41), (44, -26), (42, 70)]
    _poly(ctx, body, K["ao"])
    ctx.save()
    ctx.move_to(*body[0])
    for q in body[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.clip()
    _poly(ctx, [(-44, -45), (-4, -45), (-4, 70), (-44, 70)], mix(K["ao"], (1, 1, 1), 0.08), outline=False)
    _poly(ctx, [(12, -45), (44, -26), (42, 70), (10, 70)], shade(K["ao"], 0.72), outline=False)
    # cổ áo giao lĩnh (vạt trái đè vạt phải), viền màu kit
    _poly(ctx, [(-14, -45), (-2, -45), (16, 10), (8, 14)], shade(K["ao"], 0.85), lw=1.2)
    _seg(ctx, (-12, -44), (12, 12), 3.0, K["vien"], outline=False)
    if K["armored"]:
        vest = [(-36, -26), (-4, -32), (2, 66), (-38, 66)]
        _poly(ctx, vest, K["giap"], lw=1.2)
        for j in range(6):                               # hàng phiến giáp
            y = -22 + j * 14
            for i in range(4):
                x = -34 + i * 9 + (j % 2) * 4
                _poly(ctx, [(x, y), (x + 8, y - 1), (x + 8, y + 10), (x, y + 11)], shade(K["giap"], 0.88 + 0.06 * (i % 2)),
                      lw=0.7)
        _seg(ctx, (-34, -22), (-36, 60), 1.4, mix(K["giap"], LIGHT_EDGE, 0.35), outline=False)
    _seg(ctx, (-46, 30), (46, 30), 6, shade(K["vien"], 0.85), outline=False)   # thắt lưng vải
    ctx.restore()
    ctx.move_to(*body[0])
    for q in body[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    _c(ctx, OUTLINE)
    ctx.set_line_width(1.8)
    ctx.stroke()
    sh, el, hd = (33, -34), (45, 6), (40, 36)
    arm_col = K["giap"] if K["armored"] else K["ao"]
    _seg(ctx, (sh[0] + 1.5, sh[1] + 1), (el[0] + 1.5, el[1] + 1), 13, shade(arm_col, 0.68))
    _seg(ctx, sh, el, 13, arm_col)
    _seg(ctx, el, hd, 11, K["ao"])
    _circle(ctx, hd[0], hd[1] + 2, 6, K["da"], lw=1.5)
    _circle(ctx, sh[0], sh[1], 6.5, arm_col, lw=1.5)
    _head(ctx, (0, -66), 22, K, expr, mouth, var)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, K, anim, ph, expr, mouth, unit, var):
    a = anim if anim in ("idle", "walk", "run", "attack", "die", "dead") else "idle"
    ctx.save()
    ctx.save()
    ctx.scale(34, 6)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.25)
    ctx.fill()
    # bỏ chữ trên cờ: font CJK chưa có trên máy dựng nên rig in "NOGLYPH"; cờ quần chúng để trơn
    kit_v = dict(kit or {})
    kit_v.pop("chu_tren_co", None)
    rig.draw_human(ctx, kit_v, unit=unit, anim=a, ph=ph)
    if a in ("idle", "walk", "run"):
        # vẽ lại mặt ở cỡ toàn thân (rig chỉ có một chấm mắt) để đọc biểu cảm và khẩu hình
        p = rig.pose(a, ph, rig.UNIT_TYPES.get(unit, rig.UNIT_TYPES["spear"])[2])
        hip = (0, -50 - p["bob"])
        sh = _pt(hip, 180 + p["lean"], 30)
        hc = _pt(sh, 180 + p["lean"], 12)
        R = 9.5
        _circle(ctx, hc[0], hc[1], R, K["da"], lw=2.0)
        _face(ctx, hc[0], hc[1], R, expr, mouth, K["da"], var, lw=0.55)
        rig._helmet(ctx, kit.get("mu", "none") if kit else "none", hc[0], hc[1], kit or {})
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", unit="spear", variant=0):
    K = _kit(kit)
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, K, ph, expr, mouth, unit, int(variant))
    else:
        _full(ctx, kit, K, anim, ph, expr, mouth, unit, int(variant))
    ctx.restore()
