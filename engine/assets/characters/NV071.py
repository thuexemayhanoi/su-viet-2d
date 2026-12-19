# -*- coding: utf-8 -*-
"""NV071 - Lý Thường Kiệt (Thái úy nhà Lý, 1075). Giáp đỏ vảy cá, áo choàng vàng, râu ba chòm,
mũ trụ đồng chóp tua đỏ, kiếm thẳng. Nguồn sáng chính: trước - trên (phải), bóng đổ về trái."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV071", "ten": "Lý Thường Kiệt", "height": 1.04}
TAU = math.tau
ARMOR = hex2rgb("#922B21")
BEARD = (0.16, 0.14, 0.13)
BEARD_HI = (0.58, 0.56, 0.53)
BRONZE = (0.72, 0.52, 0.22)
SHADOW = (0.15, 0.03, 0.08)
EXPR = {"neutral": (0.3, 1.0, 0.05, 0.0), "angry": (2.6, 0.8, -0.7, 0.0),
        "determined": (1.5, 0.85, -0.25, 0.0), "sad": (-2.2, 0.75, -0.8, 0.0),
        "shout": (2.4, 1.1, -0.3, 0.85), "smile": (-0.3, 0.6, 1.0, 0.0),
        "fear": (-2.5, 1.4, -0.5, 0.4)}
VIS = {"X": (3.0, 0.0, "m"), "A": (3.6, 3.6, "a"), "E": (4.2, 2.0, "e"), "I": (4.2, 1.1, "e"),
       "O": (2.6, 3.2, "o"), "U": (1.8, 2.0, "o"), "F": (3.3, 0.8, "f")}
_TILES = {}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _crescent(ctx, clip_fn, cx, cy, r, dx, dy, a=0.3):
    ctx.save(); clip_fn(); ctx.clip()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.rectangle(cx - 4 * r, cy - 4 * r, 8 * r, 8 * r)
    ctx.arc(cx + dx, cy + dy, r, 0, TAU)
    _c(ctx, SHADOW, a); ctx.fill()
    ctx.restore()


def _tile(base, r, lw, light):
    """Tile vảy cá vẽ một lần (siêu lấy mẫu x4), dùng lại bằng pattern lặp."""
    key = (base, round(r, 2), round(lw, 2), light)
    pat = _TILES.get(key)
    if pat:
        return pat
    S = 4.0
    w, h = 2 * r, 2.2 * r
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, max(2, int(round(w * S))), max(2, int(round(h * S))))
    t = cairo.Context(surf); t.scale(surf.get_width() / w, surf.get_height() / h)
    _c(t, base); t.paint()
    cen = [(x * r, y * r) for x in (-2, 0, 2, 4) for y in (-2.2, 0, 2.2)]
    cen += [(x * r, y * r) for x in (-1, 1, 3) for y in (-1.1, 1.1, 3.3)]
    for x, y in cen:
        t.new_sub_path(); t.arc(x, y, r, 0.15, math.pi - 0.15)
    t.set_line_width(lw); _c(t, shade(base, 0.5)); t.stroke()
    if light:
        for x, y in cen:
            t.new_sub_path(); t.arc(x, y + r * 0.15, r * 0.7, 0.4, 1.3)
        t.set_line_width(lw * 0.8); _c(t, mix(base, (1, 0.85, 0.7), 0.4)); t.stroke()
    pat = cairo.SurfacePattern(surf); pat.set_extend(cairo.EXTEND_REPEAT)
    m = cairo.Matrix(); m.scale(surf.get_width() / w, surf.get_height() / h); pat.set_matrix(m)
    _TILES[key] = pat
    return pat


def _scales(ctx, pts, base, r, lw=0.8, light=True):
    xs = [p[0] for p in pts]
    x0, x1 = min(xs), max(xs)
    _path(ctx, pts); ctx.set_source(_tile(tuple(base), r, lw, light)); ctx.fill_preserve()
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgba(0.0, SHADOW[0], SHADOW[1], SHADOW[2], 0.45)
    g.add_color_stop_rgba(0.38, SHADOW[0], SHADOW[1], SHADOW[2], 0.0)
    g.add_color_stop_rgba(0.85, 1, 0.8, 0.6, 0.0)
    g.add_color_stop_rgba(1.0, 1, 0.8, 0.6, 0.28)
    ctx.set_source(g); ctx.fill_preserve()
    ctx.set_line_width(lw * 2); _c(ctx, OUTLINE); ctx.stroke()


# ---------------------------------------------------------------- mặt
def _face(ctx, x, y, s, skin, expr="neutral", mouth="X", tilt=0.0, lw=1.5):
    bi, eo, sm, forced = EXPR.get(expr, EXPR["neutral"])
    mw, mo, mk = VIS.get(mouth, VIS["X"])
    if forced and mo < forced * 3.6:
        mw, mo, mk = max(mw, 3.6), forced * 3.6, "a"
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(math.radians(tilt))
    _ell(ctx, -2.5, 1.0, 2.0, 2.8); _c(ctx, shade(skin, 0.8)); ctx.fill_preserve()
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    jaw = mo * 0.55
    head = lambda: (ctx.new_path(), ctx.move_to(-8, -3), ctx.curve_to(-9, -13, 8, -14, 9.5, -3),
                    ctx.curve_to(10.5, 1, 11.8, 2, 10.2, 4), ctx.curve_to(10, 9 + jaw, 6, 11 + jaw, 2, 11 + jaw),
                    ctx.curve_to(-6, 10, -9, 5, -8, -3), ctx.close_path())
    head(); _c(ctx, skin); ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    _crescent(ctx, head, 1, -1, 10.5, 3.4, -1.5, 0.32)
    _ell(ctx, 5.3, 3.2, 2.2, 1.3); _c(ctx, (0.85, 0.4, 0.3), 0.2); ctx.fill()
    ctx.move_to(7.4, 2.0); ctx.curve_to(6.4, 3.6, 6.0, 4.8, 6.0, 6.0)
    ctx.set_line_width(lw * 0.5); _c(ctx, shade(skin, 0.55)); ctx.stroke()
    for ex, ey, rx in ((4.3, -1.3, 2.3), (8.6, -1.5, 1.4)):
        ry = 1.35 * eo
        _ell(ctx, ex, ey, rx, max(0.2, ry)); _c(ctx, (0.97, 0.95, 0.9)); ctx.fill()
        if ry > 0.35:
            pr = min(1.15 * (0.75 if expr == "fear" else 1.0), ry)
            _circle(ctx, ex + rx * 0.3, ey + 0.1, pr, (0.08, 0.05, 0.03), outline=False)
            _circle(ctx, ex + rx * 0.45, ey - 0.4, 0.33, (1, 1, 1), outline=False)
        ctx.move_to(ex - rx, ey); ctx.curve_to(ex - rx * 0.4, ey - ry * 1.4, ex + rx * 0.5, ey - ry * 1.4, ex + rx, ey)
        ctx.set_line_width(lw * 0.95); _c(ctx, OUTLINE); ctx.stroke()
        if expr == "smile":
            ctx.move_to(ex - rx, ey + 0.7); ctx.curve_to(ex, ey - 0.3, ex, ey - 0.3, ex + rx, ey + 0.7)
            ctx.set_line_width(lw * 0.6); ctx.stroke()
        ib = 1.2 * bi * (1 if rx > 2 else 0.7)
        ctx.move_to(ex - rx - 0.6, ey - 2.6 - 0.35 * bi)
        ctx.curve_to(ex - 0.3, ey - 3.8, ex + 0.6, ey - 3.6 + ib * 0.5, ex + rx + 0.4, ey - 2.8 + ib)
        ctx.set_line_width(lw * (1.9 if rx > 2 else 1.3)); _c(ctx, BEARD); ctx.stroke()
    if bi > 1.5:
        ctx.move_to(6.4, -4.6); ctx.line_to(6.7, -3.0)
        ctx.set_line_width(lw * 0.5); _c(ctx, shade(skin, 0.55)); ctx.stroke()
    ctx.move_to(9.7, -0.6); ctx.curve_to(11.3, 1.8, 12.0, 3.0, 10.2, 3.4)
    ctx.set_line_width(lw * 0.85); _c(ctx, OUTLINE); ctx.stroke()
    mx, my = 7.2, 6.0
    hw = mw / 2
    for sx in (-1, 1):
        ctx.move_to(mx + 0.4 * sx, my - 1.4)
        ctx.curve_to(mx + (hw + 0.8) * sx, my - 1.4, mx + (hw + 1.4) * sx, my + 1.0,
                     mx + (hw + 1.6) * sx, my + 3.4 + jaw)
        ctx.set_line_width(lw * 0.9 + 0.3); _c(ctx, BEARD); ctx.stroke()
    if mo < 0.3:
        ctx.move_to(mx - hw, my - sm * 0.9)
        ctx.curve_to(mx - hw / 2, my + sm * 0.5, mx + hw / 2, my + sm * 0.5, mx + hw, my - sm * 0.9)
        ctx.set_line_width(lw); _c(ctx, (0.35, 0.1, 0.08)); ctx.stroke()
    else:
        ctx.new_path()
        if mk == "o":
            _ell(ctx, mx, my + mo * 0.4, hw, mo / 2)
        else:
            ctx.move_to(mx - hw, my - sm * 0.6)
            ctx.curve_to(mx - hw / 2, my - 0.4, mx + hw / 2, my - 0.4, mx + hw, my - sm * 0.6)
            ctx.curve_to(mx + hw * 0.7, my + mo, mx - hw * 0.7, my + mo, mx - hw, my - sm * 0.6)
            ctx.close_path()
        _c(ctx, (0.30, 0.06, 0.05)); ctx.fill_preserve()
        ctx.set_line_width(lw * 0.75); _c(ctx, OUTLINE); ctx.stroke_preserve()
        ctx.save(); ctx.clip()
        if mk in ("a", "e", "f"):
            ctx.rectangle(mx - hw, my - 1, mw, 0.9 if mk == "f" else 0.7); _c(ctx, (0.96, 0.94, 0.88)); ctx.fill()
        if mo > 1.5:
            _ell(ctx, mx, my + mo, hw * 0.7, mo * 0.4); _c(ctx, (0.78, 0.32, 0.32)); ctx.fill()
        ctx.restore()
        if mk == "f":
            ctx.move_to(mx - hw, my + 1.0); ctx.line_to(mx + hw, my + 1.0)
            ctx.set_line_width(lw * 0.9); _c(ctx, shade(skin, 0.7)); ctx.stroke()
    by = my + max(mo, 0.6) + 1.0
    ctx.move_to(mx - 1.6, by)
    ctx.curve_to(mx - 1.0, by + 4, mx - 0.4, by + 8, mx - 1.0, by + 11.5)
    ctx.curve_to(mx + 0.9, by + 8, mx + 1.8, by + 4, mx + 1.5, by)
    ctx.close_path(); _c(ctx, BEARD); ctx.fill_preserve()
    ctx.set_line_width(lw * 0.6); _c(ctx, OUTLINE); ctx.stroke()
    ctx.move_to(mx + 0.4, by + 1.5); ctx.curve_to(mx + 0.6, by + 5, mx, by + 8, mx - 0.5, by + 10)
    ctx.set_line_width(lw * 0.4); _c(ctx, BEARD_HI); ctx.stroke()
    ctx.move_to(-1.0, -4); ctx.curve_to(0.5, 0, 0.2, 3, 0.8, 5)
    ctx.set_line_width(lw * 1.2); _c(ctx, mix(BEARD, BEARD_HI, 0.45)); ctx.stroke()
    _helmet(ctx, lw)
    ctx.restore()


def _helmet(ctx, lw):
    trim = (1.0, 0.84, 0.0)
    _scales(ctx, [(-8.8, -4), (-2.5, -4), (-3.5, 4.5), (-10.5, 6.5)], ARMOR, 1.4, lw * 0.4, light=False)
    dome = lambda: (ctx.new_path(), ctx.move_to(-9.6, -4.2), ctx.curve_to(-9.5, -15, 9.5, -15.5, 10.4, -4.5), ctx.close_path())
    dome(); _c(ctx, BRONZE); ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    _crescent(ctx, dome, 1, -8, 9.5, 3.5, -2.5, 0.34)
    ctx.move_to(-2, -13.4); ctx.curve_to(3, -12.8, 5, -10, 5.5, -5.5)
    ctx.set_line_width(lw * 0.9); _c(ctx, (1, 0.92, 0.6), 0.8); ctx.stroke()
    _poly(ctx, [(-10, -3.4), (11, -3.8), (11, -5.8), (-10, -5.6)], trim, lw=lw * 0.8)
    _poly(ctx, [(9, -5.6), (12.5, -5.2), (10.5, -8.2)], trim, lw=lw * 0.6)
    _poly(ctx, [(-0.8, -13.6), (1.2, -13.6), (0.6, -18.5), (-0.2, -18.5)], trim, lw=lw * 0.7)
    _circle(ctx, 0.2, -19.2, 1.2, trim, lw=lw * 0.6)
    for a in (-60, -40, -20):
        _seg(ctx, (0.2, -18.6), _pt((0.2, -18.6), a, 6.5), lw * 1.1, (0.80, 0.08, 0.06), outline=False)


def _sword(ctx, hand, ang):
    a = math.radians(ang); d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 44, hand[1] + d[1] * 44)
    base = (hand[0] + d[0] * 5, hand[1] + d[1] * 5)
    _poly(ctx, [(base[0] + n[0] * 2, base[1] + n[1] * 2), (tip[0] + n[0], tip[1] + n[1]),
                (tip[0] + d[0] * 4, tip[1] + d[1] * 4), (tip[0] - n[0], tip[1] - n[1]),
                (base[0] - n[0] * 2, base[1] - n[1] * 2)], (0.82, 0.84, 0.88), lw=1.2)
    _seg(ctx, base, tip, 0.8, (1, 1, 1), outline=False)
    _seg(ctx, (base[0] - n[0] * 6, base[1] - n[1] * 6), (base[0] + n[0] * 6, base[1] + n[1] * 6), 2.5, (1, 0.84, 0))
    _seg(ctx, hand, (hand[0] - d[0] * 8, hand[1] - d[1] * 8), 3, (0.35, 0.12, 0.08))
    _circle(ctx, hand[0] - d[0] * 9, hand[1] - d[1] * 9, 2.2, (1, 0.84, 0), lw=1)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim if anim in ("idle", "walk", "run", "attack", "die", "dead") else "idle", ph, "slash")
    if anim == "attack":
        p["armF"], p["armB"] = p["armB"], (30, 50)
    dying = anim in ("die", "dead")
    if dying:   # kiếm rơi xuôi theo thân, tay ôm gọn để hình bóng không rối
        p["armF"] = (150, 10)
    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD600"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    cape = mix(trim, (0.95, 0.6, 0.1), 0.25)
    pants = shade(cloth, 0.55)
    flat = abs(p["rot"]) / 95.0
    _ell(ctx, -8 - 30 * flat, 0, 24 + 26 * flat, 5 + 2 * flat)
    _c(ctx, (0.05, 0.03, 0.02), 0.32); ctx.fill()
    ctx.save(); ctx.scale(1.04, 1.04)
    if p["rot"]:
        ctx.translate(-4, 0); ctx.scale(0.85, 0.85); ctx.rotate(math.radians(p["rot"]))
    if anim == "attack" and expr == "neutral":
        expr = "shout" if 0.3 < ph < 0.6 else "determined"
    if dying:
        expr = "fear" if anim == "die" else "sad"
    hip = (0, -50 - p["bob"]); lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30); head = _pt(sh, 180 + lean, 13)
    speed = {"walk": 1.0, "run": 2.2, "attack": 1.2}.get(anim, 0.3)
    if dying:
        speed = 0.0
    fl = math.sin(TAU * ph * 2) * 3 * speed

    def leg(lg, col, near):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 10, col); _seg(ctx, k, f, 9, (0.14, 0.10, 0.08) if near else (0.09, 0.06, 0.05))
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 3), (f[0] - 4, f[1] + 3)],
              (0.12, 0.08, 0.06), lw=1)
        if near:
            _seg(ctx, (k[0] + 2, k[1] + 3), (f[0] + 2, f[1] - 6), 1.2, (0.42, 0.34, 0.27), outline=False)

    def arm(a, col, near):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 8, col); _seg(ctx, e, h, 7, shade(col, 0.95))
        _seg(ctx, mix(e, h, 0.25), mix(e, h, 0.75), 8, trim if near else shade(trim, 0.65))
        _circle(ctx, h[0], h[1], 3.4, skin if near else shade(skin, 0.75), lw=1)
        _circle(ctx, sh[0], sh[1] + 2, 7.5, ARMOR if near else shade(ARMOR, 0.65), lw=1.5)
        return h, a[0] + a[1]

    tail = (hip[0] - 22 - 10 * speed, hip[1] + 40 - 8 * speed + fl)
    if dying:
        tail = (hip[0] - 8, hip[1] + 42)
    _poly(ctx, [(sh[0] + 3, sh[1] - 3), (sh[0] - 8, sh[1] - 1), (tail[0] - 6, tail[1] - 4),
                (tail[0] + 4, tail[1] + 3), (hip[0] - 2, hip[1] + 38)], cape)
    _poly(ctx, [(sh[0] - 4, sh[1]), (tail[0] - 3, tail[1]), (tail[0] + 4, tail[1] + 3), (hip[0] - 6, hip[1] + 36)],
          shade(cape, 0.68), outline=False)
    arm(p["armB"], shade(cloth, 0.7), False)
    leg(p["legB"], shade(pants, 0.8), False)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _scales(ctx, torso, ARMOR, 4.2, light=False)
    _circle(ctx, (hip[0] + sh[0]) / 2 + 3 * n[0], (hip[1] + sh[1]) / 2 + 3 * n[1], 4.5, trim, lw=1.2)
    _poly(ctx, [(hip[0] - 13, hip[1] - 4), (hip[0] + 13, hip[1] - 4), (hip[0] + 13, hip[1] + 1), (hip[0] - 13, hip[1] + 1)], trim, lw=1.2)
    _scales(ctx, [(hip[0] - 13, hip[1] + 1), (hip[0] + 13, hip[1] + 1), (hip[0] + 15, hip[1] + 19),
                  (hip[0] + 1, hip[1] + 21), (hip[0] - 15, hip[1] + 19)], shade(ARMOR, 0.9), 4.0, light=False)
    leg(p["legF"], pants, True)
    _seg(ctx, sh, _pt(sh, 180 + lean, 6), 7, shade(skin, 0.7))
    _poly(ctx, [(sh[0] - 9, sh[1] - 1), (sh[0] + 8, sh[1] - 2), (sh[0] + 5, sh[1] + 3), (sh[0] - 7, sh[1] + 3)], trim, lw=1.2)
    _face(ctx, head[0] - 1, head[1], 0.95, skin, expr, mouth, lean * 0.6, lw=1.6)
    hF, aF = arm(p["armF"], cloth, True)
    _sword(ctx, hF, aF)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, anim, ph, expr, mouth):
    trim = hex2rgb(kit.get("mau_vien", "#FFD600"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    cape = mix(trim, (0.95, 0.6, 0.1), 0.25)
    br = math.sin(TAU * ph); rise = 1.2 * br
    tilt = {"angry": 3, "shout": -4, "sad": 6, "fear": -3, "smile": -2}.get(expr, 0) + 1.5 * br
    _poly(ctx, [(-60, 70), (-54, -14 - rise), (-22, -34 - rise), (30, -34 - rise), (54, -18 - rise), (60, 70)], cape, lw=2.5)
    _poly(ctx, [(-60, 70), (-54, -14 - rise), (-30, -30 - rise), (-32, 70)], shade(cape, 0.65), outline=False)
    body = [(-46, 70), (-48, -8 - rise), (-20, -28 - rise), (26, -28 - rise), (50, -6 - rise), (48, 70)]
    _scales(ctx, body, ARMOR, 6.5, lw=1.3)
    _circle(ctx, 10, 22 - rise, 11, trim, lw=2)
    _circle(ctx, 13, 19 - rise, 4, (1, 0.97, 0.7), outline=False)
    _scales(ctx, [(-50, -6 - rise), (-30, -24 - rise), (-22, 10 - rise), (-46, 18 - rise)], shade(ARMOR, 0.75), 4.5, 1.2, False)
    _scales(ctx, [(30, -24 - rise), (52, -6 - rise), (50, 18 - rise), (28, 12 - rise)], shade(ARMOR, 1.08), 4.5, 1.2, False)
    _poly(ctx, [(-6, -38 - rise), (14, -38 - rise), (16, -22 - rise), (-8, -22 - rise)], shade(skin, 0.72), lw=2)
    _poly(ctx, [(-22, -28 - rise), (28, -28 - rise), (22, -16 - rise), (-18, -16 - rise)], cloth, lw=2)
    _ell(ctx, 8, -27 - rise, 14, 3); _c(ctx, SHADOW, 0.35); ctx.fill()
    _seg(ctx, (-22, -27 - rise), (28, -27 - rise), 3.5, trim)
    _circle(ctx, -18, -24 - rise, 5, trim, lw=1.5)
    _face(ctx, 2, -66 - rise, 2.8, skin, expr, mouth, tilt, lw=0.9)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc = điểm chạm đất, quay phải. view="bust": gốc giữa ngực."""
    ph = ph % 1.0
    ctx.save(); ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, anim, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
