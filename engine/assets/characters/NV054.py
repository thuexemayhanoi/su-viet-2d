# -*- coding: utf-8 -*-
"""NV054 – Ngô Quyền (Ngô vương, 931–937). Trán rộng, mắt sáng, giáp lam vảy, áo choàng đỏ, đao và cung."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose, _weapon

META = {"id": "NV054", "ten": "Ngô Quyền", "height": 1.03}
TAU = math.tau
RED = (0.72, 0.12, 0.10)
HAIR = (0.07, 0.05, 0.04)
BRONZE = (0.72, 0.52, 0.22)
_TILES = {}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=2.0, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _dark(ctx, pts, a=0.22):
    _path(ctx, pts); ctx.set_source_rgba(0.05, 0.03, 0.08, a); ctx.fill()


def _tile(col, lw):
    key = (col, round(lw, 2))
    if key not in _TILES:
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 20, 14)
        c = cairo.Context(s)
        c.set_source_rgba(col[0], col[1], col[2], 1)
        c.set_line_width(lw)
        for y, xs in ((0, (0, 10, 20)), (7, (-5, 5, 15, 25)), (14, (0, 10, 20))):
            for x in xs:
                c.new_sub_path(); c.arc(x, y, 5.5, 0, math.pi)
        c.stroke()
        pat = cairo.SurfacePattern(s); pat.set_extend(cairo.EXTEND_REPEAT)
        _TILES[key] = pat
    return _TILES[key]


def _scales(ctx, pts, col, st=4.0, lw=0.8):
    """vảy giáp dùng ô mẫu lặp lại (nhanh)."""
    pat = _tile(col, lw * 10.0 / st)
    pat.set_matrix(cairo.Matrix(xx=10.0 / st, yy=10.0 / st))
    ctx.save(); _path(ctx, pts); ctx.clip(); ctx.set_source(pat); ctx.paint(); ctx.restore()


# ---------------------------------------------------------------- mặt
def _mouth(ctx, mouth, expr):
    mx, my = 5.0, 6.3
    shapes = {"A": (4.4, 3.8), "E": (4.8, 2.2), "I": (4.4, 1.3), "O": (2.8, 3.4), "U": (1.9, 2.1), "F": (4.0, 1.1)}
    if expr == "shout" and mouth == "X":
        mouth = "A"
    corner = {"smile": -1.3, "sad": 1.1, "angry": 0.6, "fear": 0.7, "determined": 0.2}.get(expr, 0.0)
    if mouth not in shapes:
        ctx.move_to(mx - 2.3, my + corner * 0.7)
        ctx.curve_to(mx - 0.8, my - corner * 0.5, mx + 0.8, my - corner * 0.5, mx + 2.3, my + corner)
        ctx.set_line_width(0.9); _c(ctx, (0.30, 0.10, 0.08)); ctx.stroke()
        return
    w, h = shapes[mouth]
    k = 1.25 if expr == "shout" else (1.12 if expr == "fear" else 1.0)
    w, h = w * min(k, 1.15), h * k
    cy = my + h * 0.25
    _ell(ctx, mx, cy, w / 2, h / 2, (0.28, 0.05, 0.05), lw=0.7)
    ctx.save(); ctx.translate(mx, cy); ctx.scale(w / 2, h / 2); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.save(); ctx.clip()
    if mouth in ("A", "E", "I", "F"):
        ctx.rectangle(mx - w, cy - h / 2, 2 * w, max(0.6, h * 0.3)); _c(ctx, (0.97, 0.95, 0.88)); ctx.fill()
    if mouth in ("A", "O"):
        _ell(ctx, mx + 0.2, cy + h * 0.32, w * 0.3, h * 0.22, (0.80, 0.33, 0.33), outline=False)
    ctx.restore()
    if mouth == "F":
        _seg(ctx, (mx - 1.6, cy + 0.6), (mx + 1.6, cy + 0.6), 0.8, (0.6, 0.28, 0.22), outline=False)
    if mouth in ("O", "U"):          # môi tròn chu
        ctx.save(); ctx.translate(mx, cy); ctx.scale(w / 2 + 0.4, h / 2 + 0.4); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        ctx.set_line_width(0.6); _c(ctx, (0.62, 0.30, 0.24)); ctx.stroke()


def _brow(ctx, x, y, inner_dy, outer_dy, inner_right, col):
    a, b = (x - 1.9, y), (x + 1.9, y)
    if inner_right:
        a, b = (a[0], a[1] + outer_dy), (b[0], b[1] + inner_dy)
    else:
        a, b = (a[0], a[1] + inner_dy), (b[0], b[1] + outer_dy)
    _seg(ctx, a, b, 1.35, col, outline=False)


def _head(ctx, hx, hy, s, skin, kit, expr="neutral", mouth="X", closed=False, tilt=0.0):
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(math.radians(tilt)); ctx.scale(s, s)
    _ell(ctx, -2.5, 0.5, 7.5, 9.0, HAIR, lw=1.2)
    ctx.save(); ctx.translate(0.6, 0.3); ctx.scale(8.4, 10.0); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, skin); ctx.fill_preserve(); ctx.set_line_width(1.6 / max(s, 0.6)); _c(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(2.0, 7.5), (7.6, 6.0), (6.8, 9.6), (3.0, 10.4)], skin, outline=False)
    # đổ khối: gáy tối, bóng vành mũ trên trán, bóng dưới cằm; sáng ở gò má trước
    ctx.save(); ctx.translate(0.6, 0.3); ctx.scale(8.4, 10.0); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.save(); ctx.clip()
    ctx.rectangle(-12, -12, 9.5, 26); ctx.set_source_rgba(0.25, 0.10, 0.05, 0.30); ctx.fill()
    ctx.rectangle(-12, -6, 24, 2.6); ctx.set_source_rgba(0.25, 0.10, 0.05, 0.28); ctx.fill()
    ctx.rectangle(-12, 7.5, 24, 6); ctx.set_source_rgba(0.25, 0.10, 0.05, 0.15); ctx.fill()
    _ell(ctx, 5.5, 1.5, 2.6, 1.6, (1, 0.92, 0.8), outline=False, a=0.18)
    ctx.restore()
    _ell(ctx, -3.3, 1.2, 1.8, 2.6, shade(skin, 0.85), lw=0.7)
    _ell(ctx, 6.0, 3.4, 1.5, 0.9, (0.85, 0.40, 0.35), outline=False, a=0.3)
    _poly(ctx, [(7.0, -1.6), (10.2, 3.4), (7.4, 4.3)], skin, lw=0.75)
    _seg(ctx, (7.6, 4.1), (9.0, 3.7), 0.5, shade(skin, 0.55), outline=False)
    wide = 1.5 if expr == "fear" else (0.7 if expr in ("angry", "determined") else (0.6 if expr == "smile" else 1.0))
    for ex, sc in ((1.4, 0.8), (5.6, 1.0)):
        ey = -0.6
        if closed:
            ctx.move_to(ex - 1.5 * sc, ey); ctx.curve_to(ex - 0.5, ey + 0.9, ex + 0.5, ey + 0.9, ex + 1.5 * sc, ey)
            ctx.set_line_width(0.7); _c(ctx, OUTLINE); ctx.stroke()
            continue
        _ell(ctx, ex, ey, 1.7 * sc, 1.15 * wide, (0.98, 0.97, 0.93), lw=0.5)
        _circle(ctx, ex + 0.4, ey, 0.85 * min(wide, 1.0) + 0.1, (0.10, 0.06, 0.04), outline=False)
        _circle(ctx, ex + 0.7, ey - 0.35, 0.3, (1, 1, 1), outline=False)
        _seg(ctx, (ex - 1.7 * sc, ey - 1.1 * wide), (ex + 1.7 * sc, ey - 1.2 * wide), 0.6, OUTLINE, outline=False)
    bd = {"angry": (1.5, -0.9), "determined": (0.8, -0.3), "sad": (-1.5, 0.6),
          "fear": (-1.6, -0.8), "shout": (1.4, -1.0), "smile": (-0.5, -0.6)}.get(expr, (0, 0))
    _brow(ctx, 1.3, -3.4, bd[0], bd[1], True, HAIR)
    _brow(ctx, 5.7, -3.4, bd[0], bd[1], False, HAIR)
    if expr in ("angry", "shout", "determined"):
        _seg(ctx, (3.4, -3.0), (3.6, -1.7), 0.45, shade(skin, 0.6), outline=False)
    if expr in ("sad", "fear"):
        _seg(ctx, (2.6, -4.6), (4.4, -4.6), 0.35, shade(skin, 0.65), outline=False)
    _mouth(ctx, mouth, expr)
    _seg(ctx, (6.6, 4.6), (3.2, 5.6), 0.9, HAIR, outline=False)
    _seg(ctx, (6.6, 4.6), (8.4, 5.5), 0.8, HAIR, outline=False)
    _poly(ctx, [(4.0, 9.0), (6.6, 8.6), (5.5, 12.0)], HAIR, outline=False)
    # mũ trụ đồng
    _poly(ctx, [(-9.6, -5.6), (10.0, -5.6), (5.0, -14.5), (1.0, -20.0), (-3.6, -14.5)], BRONZE, lw=1.2)
    _poly(ctx, [(-9.6, -5.6), (-1.0, -5.6), (-1.6, -14.0), (-3.6, -14.5)], shade(BRONZE, 0.72), outline=False)
    _poly(ctx, [(2.4, -17.0), (4.6, -14.0), (8.0, -6.4), (5.2, -6.4)], mix(BRONZE, (1, 1, 1), 0.35), outline=False)
    _poly(ctx, [(-10.4, -4.2), (10.6, -4.2), (10.2, -6.6), (-10.0, -6.6)], trim, lw=0.9)
    _poly(ctx, [(-10.0, -5.0), (-12.0, 4.0), (-6.4, 4.4), (-5.6, -5.0)], shade(BRONZE, 0.68), lw=0.9)
    for i in range(3):
        _seg(ctx, (1.0, -20.0), (-3.0 - i * 2.5, -24.0 + i * 3.0), 1.6 - i * 0.3, RED, outline=False)
    _circle(ctx, 1.0, -20.0, 1.3, trim, lw=0.6)
    ctx.restore()


# ---------------------------------------------------------------- áo choàng, cung
def _cape(ctx, top, hip, ph, run):
    w = math.sin(TAU * ph) * (6 if run else 3)
    fl = 16 if run else 4
    pts = [(top[0] + 4, top[1] - 2), (top[0] - 6, top[1] - 1),
           (hip[0] - 22 - fl, hip[1] + 30 + w), (hip[0] - 6 - fl * 0.5, hip[1] + 40 - w)]
    _poly(ctx, pts, RED)
    _dark(ctx, [pts[1], pts[2], mix(pts[2], pts[3], 0.5), mix(pts[0], pts[1], 0.5)], 0.28)


def _bow_back(ctx, sh, hip):
    ctx.save(); ctx.translate((sh[0] + hip[0]) / 2 - 6, (sh[1] + hip[1]) / 2); ctx.rotate(-0.35)
    ctx.arc(-6, 0, 22, -1.2, 1.2)
    ctx.set_line_width(4.5); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(2.8); _c(ctx, (0.45, 0.28, 0.12)); ctx.stroke()
    ctx.restore()


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth, armed=True):
    p = pose(anim, ph, "slash")
    if anim == "idle":
        p["armB"] = (18, 12)
    armor = mix(hex2rgb("#1A5276"), hex2rgb(kit.get("mau_ao", "#1565C0")), 0.35)
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = (0.16, 0.16, 0.22)
    sw = 40 if anim == "dead" else 24 + (12 * min(1.0, ph * 1.3) if anim == "die" else 0)
    _ell(ctx, 4, 0, sw, 4.5, (0, 0, 0), outline=False, a=0.28)
    ctx.save(); ctx.scale(1.03, 1.03)
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)
    run = anim in ("run", "attack")

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9.5, col); _seg(ctx, k, f, 8.5, (0.22, 0.14, 0.08))
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 3), (f[0] - 4, f[1] + 3)],
              (0.15, 0.09, 0.05), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7.5, col); _seg(ctx, e, h, 6.5, col)
        _seg(ctx, mix(e, h, 0.4), mix(e, h, 0.9), 4, trim, outline=False)
        _circle(ctx, h[0], h[1], 3.3, skin, lw=1)
        return h, a[0] + a[1]

    _cape(ctx, sh, hip, ph, run)
    if armed:
        _bow_back(ctx, sh, hip)
    arm(p["armF"], shade(armor, 0.7))
    leg(p["legB"], shade(pants, 0.8))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _poly(ctx, torso, armor)
    _scales(ctx, torso, shade(armor, 0.6), 4.2)
    _dark(ctx, [torso[0], hip, sh, torso[3]], 0.24)
    _dark(ctx, [torso[3], torso[2], mix(torso[2], torso[1], 0.15), mix(torso[3], torso[0], 0.15)], 0.2)
    _seg(ctx, mix(torso[1], torso[2], 0.2), mix(torso[1], torso[2], 0.8), 1.5,
         mix(armor, (1, 1, 1), 0.35), outline=False)
    _seg(ctx, (hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), 4, trim)
    skirt = [(hip[0] - 13, hip[1]), (hip[0] + 13, hip[1]), (hip[0] + 16, hip[1] + 19), (hip[0] - 16, hip[1] + 19)]
    _poly(ctx, skirt, shade(armor, 0.85), lw=1.5)
    _scales(ctx, skirt, shade(armor, 0.55), 4.0)
    _dark(ctx, [skirt[0], skirt[1], (hip[0] + 13.5, hip[1] + 3), (hip[0] - 13.5, hip[1] + 3)], 0.25)
    _dark(ctx, [skirt[0], hip, (hip[0], hip[1] + 19), skirt[3]], 0.2)
    _seg(ctx, (hip[0] - 16, hip[1] + 18), (hip[0] + 16, hip[1] + 18), 1.5, trim, outline=False)
    leg(p["legF"], pants)
    _seg(ctx, sh, mix(sh, head, 0.6), 6, shade(skin, 0.8))
    _poly(ctx, [(sh[0] - 9, sh[1] + 2), (sh[0] + 9, sh[1] + 2), (sh[0] + 6, sh[1] - 4), (sh[0] - 6, sh[1] - 4)], trim, lw=1)
    closed = anim in ("die", "dead") or (anim == "idle" and 0.90 < ph < 0.95)
    if anim in ("die", "dead"):
        expr = "sad"
    elif anim == "attack" and expr == "neutral":
        expr = "shout" if 0.35 < ph < 0.6 else "angry"
    _head(ctx, head[0] + 0.5, head[1] - 1.0, 1.0, skin, kit, expr, mouth, closed)
    hB, aB = arm(p["armB"], armor)
    if armed:
        _weapon(ctx, "saber", hB, aB, kit, 0, ph)
    _circle(ctx, sh[0] + 1, sh[1] + 2, 5.5, armor, lw=1.2)
    _circle(ctx, sh[0] + 2, sh[1] + 1, 1.6, trim, outline=False)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    armor = mix(hex2rgb("#1A5276"), hex2rgb(kit.get("mau_ao", "#1565C0")), 0.35)
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    br = 1.2 * math.sin(TAU * ph)
    tilt = {"sad": 7, "shout": -8, "fear": -4, "angry": 4, "determined": 2, "smile": -3}.get(expr, 0)
    tilt += 1.2 * math.sin(TAU * ph + 1.0)
    hx = 6 + {"angry": 3, "shout": 4, "fear": -3, "sad": -1}.get(expr, 0)
    hy = -60 + {"sad": 3, "fear": 2, "shout": -2}.get(expr, 0)
    ctx.save(); ctx.translate(0, br * 0.5)
    _poly(ctx, [(-46, -22), (40, -26), (50, 70), (-58, 70)], RED, lw=2.5)
    _dark(ctx, [(-46, -22), (-4, -24), (-6, 70), (-58, 70)], 0.28)
    torso = [(-38, -20 - br), (36, -22 - br), (44, 70), (-42, 70)]
    _poly(ctx, torso, armor, lw=2.5)
    _scales(ctx, torso, shade(armor, 0.6), 9.0, 1.6)
    _dark(ctx, [(-38, -20 - br), (-2, -21 - br), (-2, 70), (-42, 70)], 0.24)
    _ell(ctx, hx, -8, 22, 8, (0.05, 0.03, 0.08), outline=False, a=0.22)        # bóng đầu xuống ngực
    _seg(ctx, (30, -14), (38, 60), 3, mix(armor, (1, 1, 1), 0.35), outline=False)
    _ell(ctx, 10, 12, 11, 12, BRONZE, lw=1.8)
    _ell(ctx, 13, 8, 4, 4.5, mix(BRONZE, (1, 1, 1), 0.5), outline=False, a=0.8)
    _seg(ctx, (-42, 58), (44, 58), 7, trim)
    _dark(ctx, [(-42, 62), (44, 62), (44, 68), (-42, 68)], 0.25)
    _ell(ctx, -30, -18 - br, 16, 11, shade(armor, 0.8), lw=2)
    _ell(ctx, 30, -20 - br, 16, 11, armor, lw=2)
    _scales(ctx, [(16, -30), (46, -30), (46, -10), (16, -10)], shade(armor, 0.6), 7.0, 1.4)
    _circle(ctx, 22, -24 - br, 4.5, trim, lw=1.5)
    _poly(ctx, [(-4, -30), (16, -32), (18, -16), (-6, -14)], shade(skin, 0.8), lw=2)
    _poly(ctx, [(-14, -20 - br), (26, -22 - br), (20, -12), (-10, -10)], trim, lw=1.8)
    if expr in ("shout", "angry"):                      # tay giơ nắm đấm, có khuỷu
        up = 6 * math.sin(TAU * ph * 2) if expr == "shout" else 0
        e = (48, -4); h = (56, -36 + up)
        _seg(ctx, (32, -12), e, 15, armor); _seg(ctx, e, h, 13, armor)
        _seg(ctx, mix(e, h, 0.5), mix(e, h, 0.9), 9, trim, outline=False)
        _ell(ctx, h[0], h[1] - 5, 8, 7, skin, lw=2)
        _seg(ctx, (h[0] - 5, h[1] - 7), (h[0] + 4, h[1] - 8), 1.2, shade(skin, 0.6), outline=False)
    elif expr == "determined":
        _seg(ctx, (32, -10), (36, 18), 15, armor); _seg(ctx, (36, 18), (28, 40), 13, armor)
        _seg(ctx, (22, 48), (52, 30), 6, (0.30, 0.12, 0.08))
        _circle(ctx, 30, 42, 8, skin, lw=2)
    elif expr == "fear":
        _seg(ctx, (32, -10), (40, 12), 15, armor); _seg(ctx, (40, 12), (28, -8), 13, armor)
        _circle(ctx, 26, -12, 7.5, skin, lw=2)
    closed = 0.92 < ph < 0.97
    _head(ctx, hx, hy, 3.0, skin, kit, expr, mouth, closed, tilt)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       view="bust": nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
       armed=False: không vẽ kiếm và cung sau lưng (cảnh trong nhà, đời thường)."""
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth, armed)
    ctx.restore()
