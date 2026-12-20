# -*- coding: utf-8 -*-
"""NV162 - Trần Trí, tướng nhà Minh (năm 1426).
Vẽ bằng cairo theo kiểu cắt giấy 2D. Giáp đỏ, mũ sắt nhọn, kiếm và khiên, cưỡi ngựa.
Gốc tọa độ: view="full" ở điểm chạm đất (100 đơn vị = 1,8 m), view="bust" ở giữa ngực.
Nguồn sáng: từ trên trái (cùng hướng với engine)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, draw_horse, pose

META = {"id": "NV162", "ten": "Trần Trí", "height": 1.0}
TAU = math.tau
META_COL = "#A93226"
BEARD = (0.10, 0.08, 0.07)
EYE_W = (0.96, 0.94, 0.90)
IRIS = (0.08, 0.05, 0.04)
MOUTH_IN = (0.28, 0.07, 0.06)
TEETH = (0.96, 0.95, 0.90)
TONGUE = (0.82, 0.42, 0.42)
LIP = (0.62, 0.32, 0.28)
TEAR = (0.55, 0.78, 0.95)
GOLD = (0.85, 0.65, 0.20)
HILITE = (1.0, 0.97, 0.88)

# khẩu hình tiếng Việt: (độ rộng, độ mở) theo tỉ lệ R
VISEME = {
    "X": (0.22, 0.0), "A": (0.34, 0.42), "E": (0.40, 0.20), "I": (0.52, 0.08),
    "O": (0.22, 0.40), "U": (0.16, 0.22), "F": (0.36, 0.10),
}
EYE_OPEN = {"neutral": 1.0, "angry": 0.5, "determined": 0.7, "sad": 0.8,
            "shout": 1.25, "smile": 0.35, "fear": 1.5}
CORNER = {"smile": 0.12, "sad": -0.12, "angry": -0.04}
BROW_DY = {"angry": 0.16, "determined": 0.08, "sad": -0.10, "fear": -0.12,
           "shout": -0.06, "smile": -0.02}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _colors(kit):
    return {
        "ao": hex2rgb(kit.get("mau_ao", "#B71C1C")),
        "giap": hex2rgb(kit.get("mau_giap", "#757575")),
        "vien": hex2rgb(kit.get("mau_vien", "#212121")),
        "da": hex2rgb(kit.get("mau_da", "#D9B38C")),
        "co": hex2rgb(kit.get("mau_co", "#B71C1C")),
        "tri": hex2rgb(META_COL),
    }


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, cx, cy, R, col, expr, mouth, base=True):
    """Khuôn mặt 3/4 hướng phải. Mọi tọa độ theo R (bán kính đầu)."""
    R = max(R, 11.0)

    def P(x, y):
        return (cx + x * R, cy + y * R)

    lw = max(1.0, 0.075 * R)
    eo = EYE_OPEN.get(expr, 1.0)
    skin = col["da"]
    if base:
        _circle(ctx, cx, cy, R, skin, lw=lw)
        _circle(ctx, *P(-0.98, 0.15), 0.22 * R, skin, lw=lw * 0.8)
        _circle(ctx, *P(-0.42, -0.48), 0.20 * R, mix(skin, HILITE, 0.35), outline=False)
        _poly(ctx, [P(0.55, -0.20), P(0.92, 0.05), P(0.80, 0.55), P(0.40, 0.45)],
              shade(skin, 0.80), outline=False)
        _poly(ctx, [P(-0.2, 0.80), P(0.7, 0.82), P(0.6, 1.02), P(-0.1, 1.0)],
              shade(skin, 0.7), outline=False)

    dy_in = BROW_DY.get(expr, 0.0)
    for ex, sgn in ((-0.14, 1), (0.22, -1)):
        inner = P(ex + sgn * 0.12, -0.30 + dy_in)
        outer = P(ex - sgn * 0.13, -0.31 - (0.05 if expr == "fear" else 0.0))
        _seg(ctx, outer, inner, lw * 1.9, BEARD, outline=False)

    for ex in (-0.14, 0.22):
        ec = P(ex, -0.06)
        ew = 0.15 * R
        eh = max(0.07 * R, 0.09 * R * eo)
        _seg(ctx, (ec[0] - ew * 1.2, ec[1] - eh * 1.4), (ec[0] + ew * 1.2, ec[1] - eh * 1.4),
             lw * 0.9, shade(skin, 0.70), outline=False)
        if expr == "smile":
            ctx.move_to(ec[0] - ew, ec[1] + eh * 0.3)
            ctx.curve_to(ec[0] - ew * 0.3, ec[1] - eh * 1.2, ec[0] + ew * 0.3, ec[1] - eh * 1.2,
                         ec[0] + ew, ec[1] + eh * 0.3)
            ctx.set_line_width(lw * 1.6); _c(ctx, OUTLINE); ctx.stroke()
            continue
        ctx.save(); ctx.translate(*ec); ctx.scale(ew, eh); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, EYE_W); ctx.fill_preserve()
        _c(ctx, OUTLINE); ctx.set_line_width(lw * 0.7); ctx.stroke()
        look = 0.035 * R
        _circle(ctx, ec[0] + look, ec[1] + 0.01 * R, min(eh, ew) * 0.66, IRIS, outline=False)
        _circle(ctx, ec[0] + look - 0.02 * R, ec[1] - 0.03 * R, 0.025 * R, HILITE, outline=False)
        _seg(ctx, (ec[0] - ew * 1.05, ec[1] - eh * 0.9), (ec[0] + ew * 1.05, ec[1] - eh * 0.9),
             lw * 1.2, OUTLINE, outline=False)
        if expr in ("angry", "determined"):
            _seg(ctx, (ec[0] - ew, ec[1] - eh * 0.9), (ec[0] + ew, ec[1] - eh * 0.1),
                 lw * 1.3, OUTLINE, outline=False)

    if expr == "sad":
        _seg(ctx, P(0.40, 0.02), P(0.46, 0.14), lw * 0.5, OUTLINE, outline=False)
        _circle(ctx, *P(0.36, 0.14), 0.05 * R, TEAR, lw=lw * 0.5)
    if expr == "fear":
        _poly(ctx, [P(-0.30, -0.40), P(-0.22, -0.52), P(-0.26, -0.26)], TEAR, lw=lw * 0.5)

    _seg(ctx, P(0.06, -0.10), P(0.14, 0.12), lw * 1.1, shade(skin, 0.70), outline=False)
    _seg(ctx, P(0.10, 0.14), P(0.22, 0.14), lw * 1.0, shade(skin, 0.55), outline=False)
    _seg(ctx, P(0.30, 0.10), P(0.22, 0.42), lw * 0.7, shade(skin, 0.76), outline=False)

    _seg(ctx, P(0.06, 0.28), P(0.36, 0.28), 0.08 * R, BEARD, outline=False)
    _poly(ctx, [P(0.10, 0.66), P(0.34, 0.64), P(0.30, 0.86), P(0.20, 0.98), P(0.08, 0.84)],
          BEARD, outline=False)

    _mouth(ctx, cx, cy, R, mouth, expr, lw)

    if expr in ("angry", "determined") and R > 14:
        _seg(ctx, P(-0.30, -0.60), P(0.30, -0.60), lw * 0.5, shade(skin, 0.6), outline=False)


def _mouth(ctx, cx, cy, R, mouth, expr, lw):
    w, h = VISEME.get(mouth, VISEME["X"])
    if expr == "shout":
        h, w = max(h, 0.42), max(w, 0.28)
    elif expr == "fear":
        h, w = max(h, 0.20), max(w, 0.20)
    elif expr == "angry" and h < 0.05:
        h = 0.03
    cr = CORNER.get(expr, 0.0) * R
    mx, my = cx + 0.22 * R, cy + 0.46 * R
    hw, hh = w * R / 2, h * R / 2
    left, right = (mx - hw, my - cr), (mx + hw, my - cr)

    if hh < 0.025 * R:
        ctx.move_to(*left)
        ctx.curve_to(mx - hw * 0.4, my + 0.03 * R - cr * 0.5,
                     mx + hw * 0.4, my + 0.03 * R - cr * 0.5, *right)
        ctx.set_line_width(lw * 1.8); _c(ctx, LIP); ctx.stroke_preserve()
        ctx.set_line_width(lw * 0.6); _c(ctx, OUTLINE); ctx.stroke()
        if mouth == "X":
            _seg(ctx, (mx - hw * 0.8, my - cr + 0.02 * R), (mx + hw * 0.8, my - cr + 0.02 * R),
                 lw * 0.6, shade(LIP, 0.7), outline=False)
        return

    def outline_path():
        ctx.move_to(*left)
        ctx.curve_to(mx - hw * 0.5, my - hh * 1.3 - cr * 0.3, mx + hw * 0.5, my - hh * 1.3 - cr * 0.3, *right)
        ctx.curve_to(mx + hw * 0.5, my + hh * 1.3, mx - hw * 0.5, my + hh * 1.3, *left)
        ctx.close_path()

    outline_path()
    _c(ctx, MOUTH_IN); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    if hh > 0.07 * R:
        _poly(ctx, [(mx - hw, my - hh * 1.2), (mx + hw, my - hh * 1.2),
                    (mx + hw, my - hh * 0.25), (mx - hw, my - hh * 0.25)], TEETH, outline=False)
    if hh > 0.10 * R:
        _circle(ctx, mx, my + hh * 0.7, hh * 0.55, TONGUE, outline=False)
    ctx.restore()
    outline_path()
    ctx.set_line_width(lw * 0.8); _c(ctx, OUTLINE); ctx.stroke()

    if mouth == "F":
        _poly(ctx, [(mx - hw * 0.85, my - hh * 0.3), (mx + hw * 0.85, my - hh * 0.3),
                    (mx + hw * 0.85, my + hh * 0.1), (mx - hw * 0.85, my + hh * 0.1)],
              TEETH, lw=lw * 0.4)
    if mouth == "U":
        ctx.arc(mx, my, hw * 1.15, 0, TAU)
        ctx.set_line_width(lw * 0.7); _c(ctx, LIP); ctx.stroke()


# ---------------------------------------------------------------- mũ sắt
def _helmet(ctx, cx, cy, R, col):
    lw = max(1.0, 0.07 * R)
    dome_c = (cx, cy - 0.42 * R)
    ctx.arc(dome_c[0], dome_c[1], 1.05 * R, math.pi, TAU); ctx.close_path()
    _c(ctx, col["giap"]); ctx.fill_preserve(); _c(ctx, OUTLINE); ctx.set_line_width(lw); ctx.stroke()
    _seg(ctx, (cx - 0.62 * R, cy - 0.95 * R), (cx - 0.30 * R, cy - 1.12 * R), 0.14 * R,
         mix(col["giap"], HILITE, 0.45), outline=False)
    _seg(ctx, (cx + 0.55 * R, cy - 0.85 * R), (cx + 0.85 * R, cy - 0.55 * R), 0.16 * R,
         shade(col["giap"], 0.65), outline=False)
    _seg(ctx, (cx, cy - 1.40 * R), (cx, cy - 1.95 * R), 0.10 * R, col["giap"])
    _circle(ctx, cx, cy - 1.98 * R, 0.15 * R, GOLD, lw=lw * 0.5)
    _poly(ctx, [(cx - 0.05 * R, cy - 1.45 * R), (cx + 0.60 * R, cy - 1.12 * R),
                (cx + 0.12 * R, cy - 1.00 * R)], col["tri"], lw=lw * 0.5)
    _poly(ctx, [(cx - 1.12 * R, cy - 0.46 * R), (cx + 1.10 * R, cy - 0.46 * R),
                (cx + 1.02 * R, cy - 0.30 * R), (cx - 1.04 * R, cy - 0.30 * R)], col["vien"], lw=lw * 0.5)
    _poly(ctx, [(cx - 0.9 * R, cy - 0.46 * R), (cx + 1.0 * R, cy - 0.46 * R),
                (cx + 0.9 * R, cy - 0.36 * R), (cx - 0.9 * R, cy - 0.36 * R)],
          shade(col["vien"], 0.5), outline=False)


# ---------------------------------------------------------------- ngã ngựa
def _horse_down(ctx, kit, k):
    """Ngựa không người: khuỵu hai chân trước, chúi đầu nhẹ, chân sau vẫn đứng."""
    coat = (0.35, 0.24, 0.16)
    dark = shade(coat, 0.75)
    trim = hex2rgb(kit.get("mau_vien", "#ffcc00"))
    ctx.save()
    ctx.translate(60, 0); ctx.rotate(math.radians(11 * k)); ctx.translate(-60, 0)
    for x in (-38, -52):                                 # chân sau
        _seg(ctx, (x, -72), (x - 6, -36), 9, dark if x == -52 else coat)
        _seg(ctx, (x - 6, -36), (x - 8, -3), 6, dark if x == -52 else coat)
    ctx.move_to(-70, -92); ctx.curve_to(-96, -80, -100, -52, -94, -38)
    ctx.set_line_width(7); _c(ctx, (0.1, 0.07, 0.05)); ctx.stroke()
    for x, col in ((52, dark), (40, coat)):              # chân trước gập gối
        kn = (x + 18 * k, -72 + 56 * k)
        ft = (x - 22 * k, -4)
        top = (x, -72)
        kn = (x + 20 * k, -72 + 50 * k) if k > 0.05 else (x, -36)
        ft = (x - 6 + 16 * k * (-1), -3) if k > 0.05 else (x, -3)
        _seg(ctx, top, kn, 9, col); _seg(ctx, kn, ft, 6, col)
    ctx.save(); ctx.translate(-5, -88); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    _c(ctx, coat); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    nod = 10 * k
    _poly(ctx, [(40, -100), (62, -140 + nod), (80, -134 + nod), (62, -86)], coat)
    _poly(ctx, [(62, -144 + nod), (96, -122 + nod * 1.6), (94, -110 + nod * 1.6), (66, -120 + nod)], coat)
    _seg(ctx, (60, -142 + nod), (36, -102), 6, (0.1, 0.07, 0.05), outline=False)
    _circle(ctx, 74, -134 + nod, 2, (0, 0, 0), outline=False)
    _poly(ctx, [(-28, -108), (22, -108), (18, -94), (-24, -94)], hex2rgb(kit.get("mau_co", "#aa2222")))
    _seg(ctx, (-28, -95), (22, -95), 3, trim, outline=False)
    ctx.restore()


def _fallen(ctx, kit, col, expr, mouth):
    """Tướng dựng đứng trong hệ tọa độ riêng (chân ở gốc, đầu ở trên); caller xoay."""
    pants = shade(col["ao"], 0.55)
    boot = (0.15, 0.10, 0.07)
    _seg(ctx, (-5, -30), (-7, -3), 9, shade(pants, 0.85))
    _seg(ctx, (6, -30), (8, -3), 9, pants)
    _poly(ctx, [(-10, 0), (3, 0), (3, 4), (-10, 4)], boot, lw=1)
    _poly(ctx, [(4, 0), (16, 0), (16, 4), (4, 4)], boot, lw=1)
    _seg(ctx, (-9, -58), (-22, -38), 7, shade(col["ao"], 0.8))
    _circle(ctx, -23, -36, 3.5, col["da"], lw=1)
    _poly(ctx, [(-11, -64), (11, -64), (14, -26), (-14, -26)], col["ao"])
    _poly(ctx, [(-11, -64), (-3, -64), (-5, -26), (-14, -26)], mix(col["ao"], (1, 0.85, 0.75), 0.2), outline=False)
    _poly(ctx, [(5, -64), (11, -64), (14, -26), (8, -26)], shade(col["ao"], 0.62), outline=False)
    for yy in (-52, -42, -33):
        _seg(ctx, (-11, yy), (12, yy), 3, col["giap"], outline=False)
    _seg(ctx, (-13, -27), (13, -27), 4, col["vien"], outline=False)
    _seg(ctx, (9, -58), (24, -40), 7, col["ao"])
    _circle(ctx, 25, -38, 3.5, col["da"], lw=1)
    _seg(ctx, (25, -38), (36, -8), 2.5, (0.75, 0.75, 0.78))            # kiếm rơi
    _circle(ctx, 2, -74, 12, col["da"], lw=1.2)
    _face(ctx, 2, -76, 12.0, col, expr, mouth)
    _helmet(ctx, 2, -76, 11.0, col)


# ---------------------------------------------------------------- toàn thân
def _draw_full(ctx, kit, col, anim, ph, expr, mouth):
    ctx.save(); ctx.translate(10, 0); ctx.scale(90, 9); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.32); ctx.fill()
    if anim in ("die", "dead"):
        k = min(1.0, ph * 1.3) if anim == "die" else 1.0
        _horse_down(ctx, kit, k)
        # tướng bị hất khỏi yên theo cung, rơi nằm ngửa trên đất phía sau ngựa
        tx = -4 + (-125 + 4) * k
        ty = -100 + 90 * k - 55 * math.sin(math.pi * k)
        ctx.save(); ctx.translate(122 * 0 + 0, 0)
        ctx.save(); ctx.translate(-120, 0); ctx.scale(60, 6); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        ctx.set_source_rgba(0, 0, 0, 0.25 * k); ctx.fill()
        ctx.restore()
        ctx.save(); ctx.translate(tx, ty + 0 - 12 * k * 0); ctx.rotate(math.radians(-90 * k))
        _fallen(ctx, kit, col, "sad" if k > 0.6 else "fear", "O" if k < 0.9 else "X")
        ctx.restore()
        return
    h_anim = anim if anim in ("walk", "run", "attack") else "idle"
    s = math.sin(TAU * ph)
    run = h_anim in ("run", "attack")
    bob = (6 if run else 2) * abs(s)
    draw_horse(ctx, kit, h_anim, ph, rider_unit="sword_shield", general=False)
    p = pose("attack" if h_anim == "attack" else "idle", ph, "slash")
    lean = p["lean"]
    sh = _pt((0, -28), 180 + lean, 30)
    hx, hy = _pt(sh, 180 + lean, 12)
    hx, hy = hx - 4, hy - 70 - bob
    R = 13.0
    _face(ctx, hx, hy, R, col, expr, mouth)
    _helmet(ctx, hx, hy, R * 0.92, col)


# ---------------------------------------------------------------- cận cảnh
def _draw_bust(ctx, col, ph, expr, mouth):
    by = 1.2 * math.sin(TAU * ph)
    ctx.save(); ctx.translate(0, -by)
    _poly(ctx, [(-15, -46), (15, -46), (19, -26), (-17, -26)], shade(col["da"], 0.72), lw=2)
    _poly(ctx, [(-54, -26), (54, -26), (62, 84), (-62, 84)], col["ao"], lw=2.5)
    _poly(ctx, [(-54, -26), (-20, -26), (-26, 84), (-62, 84)],
          mix(col["ao"], (1, 0.85, 0.75), 0.20), outline=False)
    _poly(ctx, [(26, -26), (54, -26), (62, 84), (32, 84)], shade(col["ao"], 0.62), outline=False)
    _seg(ctx, (-56, -22), (-60, 78), 2.5, mix(col["ao"], HILITE, 0.5), outline=False)
    for i in range(4):
        yy = -2 + i * 20
        _seg(ctx, (-52 + i * 2, yy), (52 - i * 2, yy + 2), 4, col["giap"], outline=False)
        _seg(ctx, (-52 + i * 2, yy + 3), (52 - i * 2, yy + 5), 1, shade(col["giap"], 0.6), outline=False)
    # vai nhỏ, thấp, nằm sát thân, không che mặt
    _circle(ctx, -52, -18, 13, col["giap"], lw=2.2)
    _circle(ctx, 52, -18, 13, shade(col["giap"], 0.7), lw=2.2)
    _seg(ctx, (-60, -24), (-46, -12), 2.5, mix(col["giap"], HILITE, 0.5), outline=False)
    _poly(ctx, [(-34, -28), (34, -28), (26, -14), (-26, -14)], col["vien"], lw=2)
    cx, cy, R = 0, -62, 26
    _face(ctx, cx, cy, R, col, expr, mouth)
    _helmet(ctx, cx, cy, R, col)
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    col = _colors(kit)
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, col, ph, expr, mouth)
    else:
        _draw_full(ctx, kit, col, anim, ph, expr, mouth)
    ctx.restore()
