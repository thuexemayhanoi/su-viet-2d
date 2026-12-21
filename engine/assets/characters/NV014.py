# -*- coding: utf-8 -*-
"""NV014 - Lưu Long, phó tướng Đông Hán (năm 40-41). Cutout 2D vẽ bằng cairo.

Gốc (0,0): điểm chạm đất khi view="full"; giữa ngực khi view="bust".
Nguồn sáng: trên bên trái. Chỉ dùng math và engine.rig. Không đọc file, không random toàn cục.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose, _weapon

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

META = {"id": "NV014", "ten": "Lưu Long", "height": 1.0}

TAU = math.tau
HAIR_RGB = hex2rgb("#333333")
DARK = (0.08, 0.05, 0.04)
LIP = (0.62, 0.30, 0.26)
TEETH = (0.97, 0.96, 0.92)
WHITE = (0.97, 0.96, 0.92)

VISEMES = {
    "X": (0.56, 0.00), "A": (0.40, 0.52), "E": (0.54, 0.28), "I": (0.58, 0.12),
    "O": (0.28, 0.34), "U": (0.20, 0.18), "F": (0.46, 0.08),
}
BROW = {
    "neutral": (0.00, 0.00), "smile": (-0.04, 0.05), "angry": (0.26, -0.03),
    "determined": (0.12, 0.00), "shout": (0.30, 0.04), "sad": (-0.26, 0.07),
    "fear": (-0.08, 0.18),
}
CORNER = {"neutral": 0.0, "smile": 0.22, "sad": -0.2, "angry": -0.1,
          "determined": -0.04, "shout": -0.06, "fear": -0.03}
MOUTH_SCALE = {"shout": 1.35, "fear": 1.15, "determined": 0.9}


def _colors(kit):
    return {
        "cloth": hex2rgb(kit.get("mau_ao", "#212121")),
        "armor": hex2rgb(kit.get("mau_giap", "#424242")),
        "red": hex2rgb(kit.get("mau_vien", "#D32F2F")),
        "skin": hex2rgb(kit.get("mau_da", "#D9B38C")),
        "black": hex2rgb(kit.get("mau_co", "#000000")),
    }


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


# ---------------------------------------------------------------- mặt
def _eye(ctx, ex, ey, R, expr, side):
    inn = -side
    rr = 0.19 * R
    ctx.save()
    ctx.arc(ex, ey, rr, 0, TAU); ctx.clip_preserve()
    _c(ctx, WHITE); ctx.fill()
    ctx.restore()
    ctx.arc(ex, ey, rr, 0, TAU); ctx.set_line_width(max(0.8, 0.05 * R)); _c(ctx, OUTLINE); ctx.stroke()
    if expr == "smile":
        ctx.arc(ex, ey + 0.08 * R, 0.17 * R, math.pi * 1.1, math.pi * 1.9)
        ctx.set_line_width(max(1.2, 0.11 * R)); _c(ctx, DARK); ctx.stroke()
        return
    pr = 0.11 * R * (0.7 if expr == "fear" else 1.0)
    _circle(ctx, ex + 0.04 * R, ey + 0.01 * R, pr, DARK, outline=False)
    if expr != "fear":
        _circle(ctx, ex + 0.01 * R, ey - 0.03 * R, 0.03 * R, WHITE, outline=False)
    lid = {"angry": (0.14, -0.02, 0.05), "determined": (0.08, 0.0, 0.06),
           "shout": (0.16, -0.02, 0.04), "sad": (-0.05, 0.12, 0.05)}.get(expr)
    if lid is None:
        return
    a, b, c = lid
    x0, x1 = ex + inn * rr * 1.15, ex - inn * rr * 1.15
    ytop = ey - rr * 1.2
    _poly(ctx, [(x0, ytop), (x1, ytop), (x1, ey - rr + (b + c) * R), (x0, ey - rr + (a + c) * R + 0.02 * R)],
          shade(HAIR_RGB, 0.6), lw=0.8)


def _mouth(ctx, mx, my, R, expr, mouth):
    w0, h0 = VISEMES.get(mouth, VISEMES["X"])
    w = w0 * R
    h = h0 * R * MOUTH_SCALE.get(expr, 1.0)
    c = CORNER.get(expr, 0.0) * R
    lw = max(1.4, 0.13 * R)
    if mouth == "X" or h < 0.1 * R:
        ctx.move_to(mx - w / 2, my - c)
        ctx.curve_to(mx - w / 6, my + 0.05 * R + c * 0.3, mx + w / 6, my + 0.05 * R + c * 0.3, mx + w / 2, my - c)
        ctx.set_line_width(lw); _c(ctx, DARK); ctx.stroke()
        if mouth == "F":
            _poly(ctx, [(mx - w * 0.35, my - c - 0.07 * R), (mx + w * 0.35, my - c - 0.07 * R),
                        (mx + w * 0.35, my - c + 0.02 * R), (mx - w * 0.35, my - c + 0.02 * R)],
                  TEETH, lw=0.8)
        if mouth == "I":
            _seg(ctx, (mx - w * 0.42, my - c), (mx + w * 0.42, my - c), max(1.4, 0.1 * R), TEETH, outline=False)
        return
    pts = []
    for i in range(18):
        t = TAU * i / 18
        cs, sn = math.cos(t), math.sin(t)
        pts.append((mx + w / 2 * cs, my + h / 2 * sn - c * cs * cs))
    _poly(ctx, pts, LIP, lw=max(1.0, 0.1 * R))
    inner = [(mx + (x - mx) * 0.8, my + (y - my) * 0.76) for x, y in pts]
    _poly(ctx, inner, (0.22, 0.07, 0.06), outline=False)
    if mouth != "U" and h > 0.2 * R:
        _poly(ctx, [(mx - w * 0.33, my - h * 0.36 - c * 0.3), (mx + w * 0.33, my - h * 0.36 - c * 0.3),
                    (mx + w * 0.33, my - h * 0.08), (mx - w * 0.33, my - h * 0.08)], TEETH, outline=False)
    if mouth in ("A", "E") and h > 0.2 * R:
        _circle(ctx, mx, my + h * 0.3, w * 0.2, (0.75, 0.32, 0.30), outline=False)
    if mouth == "U":
        _circle(ctx, mx, my, max(0.9, h / 2 + 0.05 * R), LIP, lw=max(0.8, 0.08 * R))
        _circle(ctx, mx, my, max(0.6, h / 2 - 0.02 * R), (0.22, 0.07, 0.06), outline=False)


def _head(ctx, cx, cy, R, expr, mouth, C, ph=0.0):
    skin = C["skin"]
    ctx.save()
    ctx.arc(cx, cy, R, 0, TAU); ctx.clip()
    _c(ctx, shade(skin, 0.78)); ctx.paint()
    _c(ctx, skin); ctx.arc(cx - 0.2 * R, cy - 0.2 * R, 0.95 * R, 0, TAU); ctx.fill()
    _c(ctx, mix(skin, (1, 1, 1), 0.25), 0.6); ctx.arc(cx - 0.45 * R, cy + 0.1 * R, 0.22 * R, 0, TAU); ctx.fill()
    _c(ctx, shade(skin, 0.6), 0.55)
    ctx.rectangle(cx - R, cy - 0.5 * R, 2 * R, 0.16 * R); ctx.fill()
    _c(ctx, shade(skin, 0.6), 0.28)                       # bóng viền mũ đổ xuống trán
    ctx.rectangle(cx - R, cy - 0.34 * R, 2 * R, 0.2 * R); ctx.fill()
    _c(ctx, shade(skin, 0.7), 0.5)
    ctx.arc(cx, cy + 1.05 * R, 0.6 * R, 0, TAU); ctx.fill()
    _c(ctx, shade(skin, 0.65), 0.35)                      # má phải tối
    ctx.arc(cx + 0.95 * R, cy + 0.1 * R, 0.45 * R, 0, TAU); ctx.fill()
    if expr == "smile":
        _c(ctx, (0.85, 0.4, 0.35), 0.35)
        ctx.arc(cx + 0.5 * R, cy + 0.3 * R, 0.16 * R, 0, TAU); ctx.fill()
    ctx.restore()
    ctx.arc(cx, cy, R, 0, TAU); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    _circle(ctx, cx - R * 0.95, cy + 0.05 * R, 0.22 * R, shade(skin, 0.9), lw=1.2)
    _seg(ctx, (cx - 0.97 * R, cy - 0.02 * R), (cx - 0.93 * R, cy + 0.12 * R), max(0.8, 0.05 * R),
         shade(skin, 0.6), outline=False)
    # tóc mai mảnh, thon dần dọc quai hàm
    ctx.move_to(cx - 0.74 * R, cy - 0.02 * R)
    ctx.curve_to(cx - 0.66 * R, cy + 0.25 * R, cx - 0.62 * R, cy + 0.45 * R, cx - 0.56 * R, cy + 0.66 * R)
    ctx.curve_to(cx - 0.52 * R, cy + 0.40 * R, cx - 0.52 * R, cy + 0.2 * R, cx - 0.56 * R, cy - 0.02 * R)
    ctx.close_path(); _c(ctx, HAIR_RGB); ctx.fill()
    # mũi
    _seg(ctx, (cx + 0.05 * R, cy - 0.05 * R), (cx + 0.16 * R, cy + 0.22 * R), max(1.0, 0.1 * R),
         shade(skin, 0.7), outline=False)
    _seg(ctx, (cx + 0.12 * R, cy + 0.24 * R), (cx + 0.26 * R, cy + 0.24 * R), max(1.0, 0.08 * R),
         shade(skin, 0.6), outline=False)
    # ria mép rủ hai bên
    mw = max(1.2, 0.11 * R)
    _seg(ctx, (cx + 0.02 * R, cy + 0.37 * R), (cx + 0.40 * R, cy + 0.42 * R), mw, HAIR_RGB, outline=False)
    _seg(ctx, (cx + 0.02 * R, cy + 0.37 * R), (cx - 0.22 * R, cy + 0.46 * R), mw, HAIR_RGB, outline=False)
    _poly(ctx, [(cx - 0.22 * R, cy + 0.86 * R), (cx + 0.22 * R, cy + 0.86 * R),
                (cx + 0.14 * R, cy + 1.16 * R), (cx - 0.14 * R, cy + 1.16 * R)], HAIR_RGB, lw=1.0)
    lx, rx = cx - 0.36 * R, cx + 0.36 * R
    ey = cy - 0.08 * R
    _eye(ctx, lx, ey, R, expr, -1)
    _eye(ctx, rx, ey, R, expr, 1)
    tilt, raise_ = BROW.get(expr, (0.0, 0.0))
    by = cy - 0.32 * R - raise_ * R
    bw = max(1.3, 0.13 * R)
    _seg(ctx, (lx - 0.24 * R, by - tilt * 0.45 * R), (lx + 0.24 * R, by + tilt * R), bw, HAIR_RGB, outline=False)
    _seg(ctx, (rx - 0.24 * R, by + tilt * R), (rx + 0.24 * R, by - tilt * 0.45 * R), bw, HAIR_RGB, outline=False)
    _mouth(ctx, cx + 0.04 * R, cy + 0.58 * R, R, expr, mouth)
    # dải đỏ buộc trán, đuôi dải lay theo pha
    sw = math.sin(TAU * ph) * 0.18 * R
    ex_, ey_ = cx - 1.35 * R, cy + 0.35 * R + sw
    _seg(ctx, (cx - 0.95 * R, cy - 0.2 * R), (ex_, ey_), max(1.5, 0.14 * R), C["red"])
    _circle(ctx, ex_ - 0.03 * R, ey_ + 0.05 * R, 0.1 * R, C["red"], lw=1)
    ctx.move_to(cx - 1.05 * R, cy - 0.46 * R)
    ctx.arc(cx, cy - 0.06 * R, 1.06 * R, math.pi, TAU)
    ctx.line_to(cx + 1.06 * R, cy - 0.46 * R)
    ctx.close_path()
    _c(ctx, mix(C["armor"], (1, 1, 1), 0.1)); ctx.fill_preserve()
    ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(cx + 0.2 * R, cy - 0.95 * R), (cx + 1.0 * R, cy - 0.55 * R),
                (cx + 1.0 * R, cy - 0.46 * R), (cx + 0.2 * R, cy - 0.46 * R)], shade(C["armor"], 0.55), outline=False)
    _poly(ctx, [(cx - 1.06 * R, cy - 0.46 * R), (cx + 1.06 * R, cy - 0.46 * R),
                (cx + 1.06 * R, cy - 0.36 * R), (cx - 1.06 * R, cy - 0.36 * R)], C["red"], lw=1.2)
    _seg(ctx, (cx - 0.6 * R, cy - 0.88 * R), (cx - 0.1 * R, cy - 1.0 * R), max(1.2, 0.1 * R),
         mix(C["armor"], (1, 1, 1), 0.5), outline=False)


# ---------------------------------------------------------------- thân
def _scales(ctx, quad, armor):
    dark = shade(armor, 0.6)
    for i in range(1, 4):
        t = i / 4
        _seg(ctx, mix(quad[0], quad[3], t), mix(quad[1], quad[2], t), 1.2, dark, outline=False)
    mid = ((quad[1][0] + quad[2][0]) / 2, (quad[1][1] + quad[2][1]) / 2)
    _poly(ctx, [mid, quad[1], quad[2], (quad[2][0] + 3, quad[2][1])], shade(armor, 0.7), outline=False)
    _seg(ctx, mix(quad[0], quad[3], 0.1), mix(quad[1], quad[2], 0.1), 2,
         mix(armor, (1, 1, 1), 0.3), outline=False)


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, col)
    _seg(ctx, e, h, 6, col)
    _seg(ctx, (sh[0] + 2, sh[1]), (e[0] + 2, e[1]), 2, shade(col, 0.65), outline=False)
    _seg(ctx, (sh[0] - 2, sh[1]), (e[0] - 2, e[1]), 1.5, mix(col, (1, 1, 1), 0.25), outline=False)
    return e, h, a[0] + a[1]


def _draw_full(ctx, kit, anim, ph, expr, mouth, C):
    p = pose(anim, ph, "thrust")
    armor = mix(C["armor"], (1, 1, 1), 0.1)
    cloth = mix(C["cloth"], (0.5, 0.5, 0.55), 0.22)
    pants = mix(C["cloth"], (0.5, 0.5, 0.55), 0.14)
    lean, bob = p["lean"], p["bob"]

    ctx.save()
    ctx.translate(6 + lean * 0.3, 1); ctx.scale(1.0, 0.14); ctx.arc(0, 0, 40, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.38); ctx.fill()

    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - bob)
    sh = _pt(hip, 180 + lean, 30)
    hd = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
        _seg(ctx, (hip[0] + 2.5, hip[1]), (k[0] + 2.5, k[1]), 2, shade(col, 0.65), outline=False)
        _seg(ctx, (hip[0] - 2, hip[1]), (k[0] - 2, k[1]), 2, mix(col, (1, 1, 1), 0.25), outline=False)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.16, 0.13, 0.10), lw=1)

    eB, hB, aB = _arm(ctx, sh, p["armB"], shade(cloth, 0.7), C["skin"])
    _circle(ctx, hB[0], hB[1], 3.2, C["skin"], lw=1)
    _weapon_if(ctx, "halberd", hB, aB, kit, 0.0, ph)
    leg(p["legB"], shade(pants, 0.7))

    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, armor)
    _scales(ctx, torso, armor)
    _seg(ctx, (sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), 3, C["red"], outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(armor, 0.85), lw=1.5)
    _poly(ctx, [(hip[0] + 5, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] + 7, hip[1] + 16)], shade(armor, 0.6), outline=False)
    _seg(ctx, (hip[0] - 14, hip[1] + 15), (hip[0] + 14, hip[1] + 15), 3, C["red"], outline=False)
    leg(p["legF"], pants)

    _seg(ctx, (hd[0] - 1, hd[1] + 6), (sh[0], sh[1] - 2), 4, shade(C["skin"], 0.85), outline=False)
    _head(ctx, hd[0], hd[1], 9.5, expr, mouth, C, ph)

    eF, hF, aF = _arm(ctx, sh, p["armF"], cloth, C["skin"])
    _seg(ctx, _pt(eF, aF, 11), hF, 4.0, C["red"], outline=False)
    _circle(ctx, hF[0], hF[1], 3.2, C["skin"], lw=1)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _draw_bust(ctx, kit, expr, mouth, C):
    armor, red = mix(C["armor"], (1, 1, 1), 0.12), C["red"]
    quad = [(-62, -18), (-30, -30), (30, -30), (62, -18), (70, 80), (-70, 80)]
    ctx.save()
    ctx.move_to(*quad[0])
    for q in quad[1:]:
        ctx.line_to(*q)
    ctx.close_path(); ctx.clip()
    _c(ctx, shade(armor, 0.55)); ctx.paint()
    _c(ctx, armor); ctx.arc(-35, 10, 105, 0, TAU); ctx.fill()
    _c(ctx, mix(armor, (1, 1, 1), 0.3), 0.6)
    ctx.arc(-50, -22, 22, 0, TAU); ctx.fill()
    _c(ctx, (0, 0, 0), 0.35)
    ctx.save(); ctx.translate(6, -22); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 30, 0, TAU); ctx.restore(); ctx.fill()
    _c(ctx, (0, 0, 0), 0.3)                               # bóng vai phải đổ xuống ngực
    ctx.save(); ctx.translate(52, -4); ctx.scale(1.0, 0.6); ctx.arc(0, 0, 18, 0, TAU); ctx.restore(); ctx.fill()
    ctx.restore()
    dk = shade(armor, 0.55)
    for i in range(6):
        y = -6 + i * 16
        _seg(ctx, (-68, y), (68, y), 1.4, dk, outline=False)
        for j in range(-4, 5):
            x = j * 16 + (8 if i % 2 else 0)
            ctx.arc(x, y, 8, 0.2, math.pi - 0.2)
            ctx.set_line_width(1.0); _c(ctx, dk); ctx.stroke()
    ctx.move_to(*quad[0])
    for q in quad[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.set_line_width(2.5); _c(ctx, OUTLINE); ctx.stroke()
    _circle(ctx, -58, -18, 14, mix(armor, (1, 1, 1), 0.12), lw=2)
    _circle(ctx, 58, -18, 14, shade(armor, 0.8), lw=2)
    _seg(ctx, (-64, -24), (-52, -28), 2.5, mix(armor, (1, 1, 1), 0.5), outline=False)
    _seg(ctx, (52, -10), (64, -14), 2, shade(armor, 0.55), outline=False)
    _poly(ctx, [(-22, -30), (22, -30), (0, -4)], red, lw=1.5)
    _seg(ctx, (-18, -29), (-2, -8), 1.5, mix(red, (1, 1, 1), 0.3), outline=False)
    _poly(ctx, [(-13, -34), (13, -34), (13, -18), (-13, -18)], shade(C["skin"], 0.8), lw=1.5)
    _head(ctx, 0, -54, 27, expr, mouth, C, 0.0)


# ---------------------------------------------------------------- API
def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Lưu Long. Xem mô tả ở đầu module."""
    if expr not in BROW:
        expr = "neutral"
    if mouth not in VISEMES:
        mouth = "X"
    C = _colors(kit)
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit, expr, mouth, C)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth, C)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
