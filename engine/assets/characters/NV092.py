# -*- coding: utf-8 -*-
"""NV092 – Trần Hưng Đạo (Trần Quốc Tuấn), Quốc công tiết chế, 1282–1284.
Cắt giấy 2D: râu dài muối tiêu, áo choàng đỏ sẫm, giáp vảy, hộ tâm kính đồng, mũ trụ đồng tua đỏ, kiếm.
Nguồn sáng: trước-trên bên phải; bóng ngả trái. Vảy giáp dùng tile cache để vẽ nhanh."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV092", "ten": "Trần Hưng Đạo (Trần Quốc Tuấn)", "height": 1.02}
TAU = math.tau
CAPE = hex2rgb("#7B241C"); GOLD = (0.93, 0.74, 0.25); BRONZE = (0.70, 0.50, 0.24)
HAIR = (0.15, 0.13, 0.12); BEARD = (0.24, 0.22, 0.21); GREY = (0.62, 0.60, 0.57); LIGHT = (1.0, 0.96, 0.86)
_TILE = {}


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()


def _gfill(ctx, rgb, bbox, outline=True, lw=2.0, lit=0.22, dark=0.62):
    x0, y0, x1, y1 = bbox
    g = cairo.LinearGradient(x1, y0, x0, y1)
    g.add_color_stop_rgb(0, *mix(rgb, LIGHT, lit)); g.add_color_stop_rgb(0.55, *rgb)
    g.add_color_stop_rgb(1, *shade(rgb, dark))
    ctx.set_source(g)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _gpoly(ctx, pts, rgb, outline=True, lw=2.0, lit=0.22, dark=0.62):
    xs = [q[0] for q in pts]; ys = [q[1] for q in pts]
    _path(ctx, pts); _gfill(ctx, rgb, (min(xs), min(ys), max(xs), max(ys)), outline, lw, lit, dark)


def _scales(ctx, x0, y0, x1, y1, base, step):
    """Vảy giáp: tile dựng sẵn một lần (cache), lặp bằng SurfacePattern -> rất nhanh."""
    key = (tuple(round(c, 3) for c in base), round(step, 1))
    per = step * 1.24
    ent = _TILE.get(key)
    if ent is None:
        w = max(4, int(round(step * 4))); h = max(4, int(round(per * 4)))
        kx, ky = w / step, h / per
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        c = cairo.Context(surf); c.scale(kx, ky)
        r = step * 0.55
        for row, yy in enumerate((0.0, step * 0.62, per)):
            off = step * 0.5 if row == 1 else 0.0
            x = -step + off
            c.move_to(x, yy)
            while x < 2 * step:
                c.curve_to(x + step * 0.1, yy + r, x + step * 0.9, yy + r, x + step, yy); x += step
            c.set_line_width(max(0.6, step * 0.18)); c.set_source_rgb(*shade(base, 0.5)); c.stroke()
            x = -step * 0.6 + off
            while x < 2 * step:
                c.move_to(x, yy + r * 0.5); c.line_to(x + step * 0.3, yy + r * 0.3); x += step
            hc = mix(base, LIGHT, 0.5); c.set_source_rgba(hc[0], hc[1], hc[2], 0.65)
            c.set_line_width(step * 0.13); c.stroke()
        pat = cairo.SurfacePattern(surf); pat.set_extend(cairo.EXTEND_REPEAT); pat.set_filter(cairo.FILTER_GOOD)
        ent = (pat, surf, kx, ky); _TILE[key] = ent
    pat, _s, kx, ky = ent
    pat.set_matrix(cairo.Matrix(kx, 0, 0, ky, -x0 * kx, -y0 * ky))
    ctx.set_source(pat); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.fill()


EXPR = {  # brow_in, brow_out, mở mắt, khóe miệng
    "neutral": (0.6, 0.0, 0.66, 0.0), "angry": (3.8, -2.0, 0.80, -1.4),
    "determined": (2.2, -0.9, 0.68, -0.5), "sad": (-3.4, 1.8, 0.50, -1.7),
    "shout": (3.4, -2.2, 1.0, -0.5), "smile": (-0.6, -0.8, 0.45, 1.8),
    "fear": (-3.2, -2.6, 1.15, -1.0)}
MOUTH = {"X": (4.4, 0.0), "A": (5.6, 6.0), "E": (6.6, 3.0), "I": (6.8, 1.6),
         "O": (3.8, 5.4), "U": (2.6, 3.6), "F": (5.6, 1.4)}


def _eye(ctx, x, y, s, op, look):
    w, h = 2.2 * s, 1.6 * s * op
    ctx.save(); ctx.translate(x, y)
    ctx.move_to(-w, 0); ctx.curve_to(-w * 0.4, -h, w * 0.5, -h, w, -0.1)
    ctx.curve_to(w * 0.4, h * 0.7, -w * 0.4, h * 0.7, -w, 0); ctx.close_path()
    ctx.set_source_rgb(0.95, 0.92, 0.86); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    _circle(ctx, look * s, 0, 1.15 * s, (0.22, 0.14, 0.08), outline=False)
    _circle(ctx, look * s + 0.1, 0, 0.65 * s, (0.03, 0.02, 0.02), outline=False)
    _circle(ctx, look * s + 0.35 * s, -0.35 * s, 0.27 * s, (1, 1, 1), outline=False)
    ctx.restore(); ctx.new_path()
    ctx.move_to(-w, 0); ctx.curve_to(-w * 0.4, -h, w * 0.5, -h, w, -0.1)
    ctx.set_line_width(0.95 * s); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    ctx.restore()


def _head(ctx, kit, expr, mouth, ph):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A")); tassel = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    bi, bo, op, mc = EXPR.get(expr, EXPR["neutral"])
    mw, mh = MOUTH.get(mouth, MOUTH["X"])
    if expr == "shout":
        mw, mh = mw * 1.15, max(mh, 4.0) * 1.35
    if ph > 0.93 and expr not in ("shout", "fear"):
        op *= 0.12
    jaw = mh * 0.5
    _poly(ctx, [(-9, -4), (-6, -6), (-5, 9), (-10, 7)], HAIR, lw=1.2)
    ctx.save(); ctx.scale(0.93, 1.05); ctx.arc(0, 0, 10, 0, TAU); ctx.restore()
    _gfill(ctx, skin, (-10, -10, 10, 10), lw=1.6, lit=0.2, dark=0.7)
    ctx.move_to(6, 6); ctx.line_to(10.4, 6.5 + jaw); ctx.line_to(4, 10 + jaw); ctx.close_path()
    ctx.set_source_rgb(*shade(skin, 0.95)); ctx.fill()
    ctx.save(); ctx.scale(0.93, 1.05); ctx.arc(0, 0, 10, 0, TAU); ctx.restore()
    ctx.save(); ctx.clip()
    ctx.arc(4.5, -2.5, 10.5, 0, TAU); ctx.arc_negative(0, 0, 15, TAU, 0)
    ctx.set_source_rgba(0.25, 0.1, 0.05, 0.4); ctx.fill(); ctx.restore()
    ctx.save(); ctx.translate(-3.4, 1); ctx.scale(0.7, 1.0); ctx.arc(0, 0, 2.6, 0, TAU); ctx.restore()
    ctx.set_source_rgb(*shade(skin, 0.82)); ctx.fill_preserve(); ctx.set_line_width(0.8)
    ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    look = 0.35 if expr != "fear" else 0.05
    _eye(ctx, 3.6, -0.6, 1.1, op, look); _eye(ctx, 8.4, -0.7, 0.75, op, look * 0.8)
    ctx.set_line_width(0.35); ctx.set_source_rgba(0.35, 0.18, 0.1, 0.55)
    for k in (0, 1):
        ctx.move_to(1.5, -6.6 - k * 1.2); ctx.curve_to(3.5, -7.2 - k * 1.2, 6.5, -7.2 - k * 1.2, 8.5, -6.6 - k * 1.2)
        ctx.stroke()
    if expr in ("angry", "determined", "shout", "sad", "fear"):
        ctx.set_line_width(0.6); ctx.move_to(6.0, -4.8); ctx.line_to(6.3, -2.6)
        if expr in ("sad", "fear"):
            ctx.move_to(5.2, -5.8); ctx.curve_to(6, -6.4, 6.8, -6.4, 7.4, -5.8)
        ctx.stroke()
    for (xo, xi, sc) in ((0.6, 5.9, 1.0), (7.0, 10.1, 0.75)):
        ctx.move_to(xo, -3.3 - bo * sc)
        ctx.curve_to(xo + 1.5, -4.9 - bo * sc, xi - 1.5, -4.6 + bi * 0.4 * sc, xi, -3.5 + bi * 0.5 * sc)
        ctx.set_line_width(2.6 * sc); ctx.set_line_cap(1); ctx.set_source_rgb(*HAIR); ctx.stroke()
    _poly(ctx, [(7.6, -1.2), (10.7, 3.2), (9.6, 4.2), (7.5, 3.7)], skin, lw=0.9)
    bd = [(-2.4, 2.5), (-0.2, 7.5), (1.0, 13 + jaw), (2.6, 20 + jaw), (4.4, 26 + jaw), (6.0, 21 + jaw),
          (8.2, 14 + jaw), (10.0, 10.5 + jaw), (10.3, 9.0 + jaw), (6.2, 10.4 + jaw), (2.0, 6.0)]
    _gpoly(ctx, bd, BEARD, lw=1.1, lit=0.35)
    ctx.new_path()
    for i in range(6):
        x = 1.2 + i * 1.4
        ctx.move_to(x, 11 + jaw); ctx.curve_to(x + 0.4, 15 + jaw, x - 0.2, 19 + jaw, 2.8 + i * 0.5, 23 + jaw)
    ctx.set_line_width(0.4); ctx.set_source_rgba(GREY[0], GREY[1], GREY[2], 0.65); ctx.stroke()
    cx, cy = 6.3, 6.9 + jaw * 0.5
    # vùng da quanh môi rộng để khẩu hình nổi rõ khỏi râu
    ctx.save(); ctx.translate(cx, cy); ctx.scale(mw / 2 + 2.0, mh / 2 + 1.9); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgb(*shade(skin, 0.9)); ctx.fill()
    # ria mép vuốt lên cao, không đè môi
    for side, tip in ((-1, (2.2, 6.6 - mc * 0.6)), (1, (10.4, 6.3 - mc * 0.5))):
        ctx.move_to(cx, 4.0); ctx.curve_to(cx + side * 2.6, 3.4, tip[0] - side * 0.6, tip[1] - 2.8, tip[0], tip[1])
        ctx.set_line_width(1.3 if side < 0 else 0.9); ctx.set_line_cap(1); ctx.set_source_rgb(*BEARD); ctx.stroke()
    if mh <= 0.05:
        ctx.move_to(cx - mw / 2, cy - mc * 0.8); ctx.curve_to(cx - 0.5, cy + 0.6, cx + 0.5, cy + 0.6, cx + mw / 2, cy - mc * 0.8)
        ctx.set_line_width(1.5); ctx.set_source_rgb(0.40, 0.12, 0.10); ctx.stroke()
    else:
        ctx.save(); ctx.translate(cx, cy); ctx.scale(mw / 2 + 0.7, mh / 2 + 0.7); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        ctx.set_source_rgb(0.70, 0.33, 0.28); ctx.fill()
        ctx.save(); ctx.translate(cx, cy); ctx.scale(mw / 2, mh / 2); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        ctx.set_source_rgb(0.22, 0.04, 0.04); ctx.fill_preserve(); ctx.set_line_width(0.7)
        ctx.set_source_rgb(*OUTLINE); ctx.stroke_preserve()
        ctx.save(); ctx.clip()
        if mouth in ("A", "E", "I", "F") or expr == "shout":
            ctx.rectangle(cx - mw, cy - mh / 2 - 0.2, mw * 2, min(1.4, mh * 0.35) + 0.2)
            ctx.set_source_rgb(0.96, 0.94, 0.88); ctx.fill()
        if mouth == "A" or expr == "shout":
            _circle(ctx, cx, cy + mh / 2, mw * 0.34, (0.88, 0.40, 0.40), outline=False)
        ctx.restore()
        if mouth == "F":
            ctx.move_to(cx - mw / 2, cy + 0.6); ctx.line_to(cx + mw / 2, cy + 0.4)
            ctx.set_line_width(1.3); ctx.set_source_rgb(0.62, 0.32, 0.26); ctx.stroke()
    if expr == "smile":
        ctx.move_to(1.6, 2.4); ctx.curve_to(2.4, 4.0, 3.0, 4.8, 3.6, 5.2)
        ctx.set_line_width(0.6); ctx.set_source_rgba(0.35, 0.18, 0.1, 0.75); ctx.stroke()
    ctx.new_sub_path(); ctx.arc(0.4, -4.2, 10.8, math.pi, TAU); ctx.close_path()
    _gfill(ctx, BRONZE, (-10, -15, 11, -4), lw=1.6, lit=0.5, dark=0.5)
    _poly(ctx, [(-10.6, -4.6), (-12.4, 5.5), (-6.5, 6.0), (-6.4, -4.4)], shade(BRONZE, 0.68), lw=1.2)
    _seg(ctx, (-10.6, -4.5), (11.4, -4.9), 1.6, GOLD)
    for x in (-6, -2, 2, 6):
        _circle(ctx, x, -9.5, 0.7, GOLD, outline=False)
    ctx.move_to(0.4, -15); ctx.line_to(0.4, -19); ctx.set_line_width(1.3); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    sw = math.sin(TAU * ph) * 1.2
    _poly(ctx, [(0.4, -19.5), (-2.2 + sw, -17.0), (-5.5 + sw * 1.6, -11.5), (-2.0 + sw, -12.4), (0.8, -16)], tassel, lw=0.9)
    _circle(ctx, 0.4, -19.8, 1.3, GOLD, lw=0.7)
    ctx.new_sub_path(); ctx.arc(0.4, -4.2, 9.8, -1.3, -0.25)
    ctx.set_line_width(0.9); ctx.set_source_rgba(1, 0.95, 0.75, 0.8); ctx.stroke()
    ctx.new_sub_path(); ctx.arc(0, 0, 9.6, -0.6, 0.5)
    ctx.set_line_width(0.8); ctx.set_source_rgba(1, 0.92, 0.7, 0.6); ctx.stroke()


def _sword(ctx, hand, ang, ph, attack=False):
    a = math.radians(ang); d = (math.sin(a), math.cos(a)); n = (-d[1], d[0]); L = 46
    tip = (hand[0] + d[0] * L, hand[1] + d[1] * L); b0 = (hand[0] + d[0] * 5, hand[1] + d[1] * 5)
    blade = [(b0[0] + n[0] * 1.8, b0[1] + n[1] * 1.8), (tip[0] - d[0] * 4 + n[0] * 1.6, tip[1] - d[1] * 4 + n[1] * 1.6),
             tip, (tip[0] - d[0] * 4 - n[0] * 1.6, tip[1] - d[1] * 4 - n[1] * 1.6), (b0[0] - n[0] * 1.8, b0[1] - n[1] * 1.8)]
    _poly(ctx, blade, (0.80, 0.82, 0.86), lw=1.2)
    _seg(ctx, b0, (tip[0] - d[0] * 5, tip[1] - d[1] * 5), 0.7, (1, 1, 1), outline=False)
    _seg(ctx, (b0[0] + n[0] * 5, b0[1] + n[1] * 5), (b0[0] - n[0] * 5, b0[1] - n[1] * 5), 2.4, GOLD)
    _seg(ctx, hand, (hand[0] - d[0] * 8, hand[1] - d[1] * 8), 2.6, (0.35, 0.10, 0.08))
    _circle(ctx, hand[0] - d[0] * 9, hand[1] - d[1] * 9, 1.9, GOLD, lw=0.8)
    if attack and 0.35 < ph < 0.6:
        ctx.new_sub_path(); ctx.arc(hand[0], hand[1], L * 0.9, -a + 0.6, -a + 2.0)
        ctx.set_line_width(5); ctx.set_source_rgba(1, 0.97, 0.85, 0.35); ctx.stroke()


def _limb(ctx, a, b, w, col):
    _seg(ctx, a, b, w, col)
    _seg(ctx, (a[0] + 1.2, a[1] - 0.6), (b[0] + 1.2, b[1] - 0.6), w * 0.3, mix(col, LIGHT, 0.3), outline=False)


def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    skin = hex2rgb(kit.get("mau_da", "#C68E5A")); robe = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = mix(hex2rgb(kit.get("mau_giap", "#5D4037")), BRONZE, 0.35)
    pants = shade(robe, 0.55); boot = (0.16, 0.11, 0.08)
    moving = anim in ("walk", "run"); fallen = anim in ("die", "dead")
    if anim in ("idle", "walk"):
        p["armB"] = (18 + (8 * math.sin(TAU * ph) if anim == "walk" else 0), -8)
    down = 1.0 if anim == "dead" else min(1.0, ph * 1.3) if anim == "die" else 0.0
    ctx.save(); ctx.translate(-14 + 40 * down, 0); ctx.scale(1.0, 0.16)
    ctx.arc(0, 0, 34 + 22 * down, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.12, 0.08, 0.05, 0.48); ctx.fill()
    if fallen and down > 0.6:
        _sword(ctx, (46, -3), 95, ph)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    lean = p["lean"]; la = math.radians(lean)
    hip = (0, -50 - p["bob"]) if not p["sit"] else (0, -28)
    sh = (hip[0] + 30 * math.sin(la), hip[1] - 30 * math.cos(la))
    hb = 1.2 * math.sin(TAU * ph * 2) if moving else 0.0       # đầu nhấp theo bước
    head = (sh[0] + 13 * math.sin(la) + 1, sh[1] - 13 * math.cos(la) + hb)
    fl = (10 if anim == "walk" else 22 if anim == "run" else 3) * (0.6 + 0.4 * math.sin(TAU * ph * 2))
    if anim == "attack":
        fl = 6 + 18 * math.sin(math.pi * min(1.0, ph / 0.7))
    cape = [(sh[0] - 7, sh[1] - 2), (sh[0] + 4, sh[1] - 1), (hip[0] - 4, hip[1] + 36),
            (hip[0] - 18 - fl * 0.6, hip[1] + 44 - fl * 0.5), (hip[0] - 26 - fl, hip[1] + 34 - fl * 0.9),
            (hip[0] - 20 - fl * 0.5, hip[1] + 6)]
    _gpoly(ctx, cape, CAPE, lit=0.15, dark=0.45)
    e = _pt(sh, p["armF"][0], 15); h = _pt(e, p["armF"][0] + p["armF"][1], 15)
    _seg(ctx, sh, e, 7, shade(robe, 0.6)); _seg(ctx, e, h, 6, shade(robe, 0.6))
    _circle(ctx, h[0], h[1], 3.1, shade(skin, 0.7), lw=1)

    def leg(lg, col, near):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 9, col); _limb(ctx, k, f, 8, boot if near else shade(boot, 0.7))
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 9, f[1] - 2), (f[0] + 10, f[1] + 2), (f[0] - 4, f[1] + 2)], boot, lw=1)
    leg(p["legB"], shade(pants, 0.75), False)
    ctx.save(); ctx.translate(*hip); ctx.rotate(la)
    _gpoly(ctx, [(-11, 0), (11, 0), (10, -30), (-9, -30)], robe)
    ap = [(-10.5, -2), (10.5, -2), (9.6, -27), (-8.6, -27)]
    _path(ctx, ap); ctx.set_source_rgb(*armor); ctx.fill_preserve()
    ctx.save(); ctx.clip(); _scales(ctx, -11, -27, 11, -2, armor, 4.5)
    g = cairo.LinearGradient(10, -27, -11, 0)
    g.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.3); g.add_color_stop_rgba(1, 0.1, 0.04, 0.02, 0.55)
    _path(ctx, ap); ctx.set_source(g); ctx.fill(); ctx.restore()
    _path(ctx, ap); ctx.set_line_width(1.5); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    _circle(ctx, 3.5, -18, 4.2, mix(BRONZE, LIGHT, 0.25), lw=1.2)
    _circle(ctx, 4.5, -19, 1.4, (1, 0.95, 0.8), outline=False)
    _seg(ctx, (-9, -28), (9.5, -28.5), 2.2, GOLD)
    _seg(ctx, (-11, -2), (11, -2), 3.2, (0.28, 0.14, 0.08))
    _circle(ctx, 4, -2, 1.8, GOLD, lw=0.8)
    _seg(ctx, (10.2, -4), (9.4, -26), 1.0, (1, 0.9, 0.7), outline=False)
    ctx.restore()
    sw = 3 * math.sin(TAU * ph) if moving else 0
    _gpoly(ctx, [(hip[0] - 12, hip[1]), (hip[0] + 12, hip[1]), (hip[0] + 15 + sw, hip[1] + 20), (hip[0] - 15 + sw, hip[1] + 20)],
           robe, lw=1.5)
    for sx in (-1, 1):
        tp = [(hip[0] + sx, hip[1] + 1), (hip[0] + sx * 12, hip[1] + 1), (hip[0] + sx * 13 + sw, hip[1] + 14),
              (hip[0] + sx * 2 + sw, hip[1] + 15)]
        _gpoly(ctx, tp, armor if sx > 0 else shade(armor, 0.72), lw=1.2)
        _seg(ctx, tp[3], tp[2], 1.5, GOLD, outline=False)
    leg(p["legF"], pants, True)
    ctx.save(); ctx.translate(*head); ctx.rotate(la * 0.7)
    _head(ctx, kit, expr, mouth, ph)
    ctx.restore()
    _gpoly(ctx, [(sh[0] - 8, sh[1] - 3), (sh[0] + 9, sh[1] - 2), (sh[0] + 8, sh[1] + 8), (sh[0] - 9, sh[1] + 10)],
           CAPE, lw=1.4, lit=0.25)
    _seg(ctx, (sh[0] - 9, sh[1] + 9), (sh[0] + 8, sh[1] + 7.5), 1.3, GOLD, outline=False)
    a0, a1 = p["armB"]
    e = _pt(sh, a0, 15); h = _pt(e, a0 + a1, 15)
    _limb(ctx, sh, e, 7.5, armor); _limb(ctx, e, h, 6.5, robe)
    _seg(ctx, mix(e, h, 0.55), mix(e, h, 0.85), 7, GOLD, outline=False)
    if not (fallen and down > 0.6):
        sang = a0 + a1 + 15 if anim == "attack" else 120 if anim == "run" else a0 + a1 if fallen else 28
        _sword(ctx, h, sang, ph, anim == "attack")
    _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    robe = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = mix(hex2rgb(kit.get("mau_giap", "#5D4037")), BRONZE, 0.35)
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    br = 1.2 * math.sin(TAU * ph)
    nod = (0.8 * math.sin(TAU * ph * 2) if mouth != "X" else 0.0) + (2.5 if expr == "sad" else -1.5 if expr == "shout" else 0)
    _poly(ctx, [(-62, -8), (-30, -30), (-30, 70), (-70, 70)], (0.1, 0.06, 0.04), outline=False)
    _gpoly(ctx, [(-50, -16 + br), (48, -16 + br), (60, 70), (-62, 70)], CAPE, lit=0.12, dark=0.42)
    body = [(-38, -20 + br), (40, -20 + br), (46, 70), (-42, 70)]
    _path(ctx, body); ctx.set_source_rgb(*armor); ctx.fill_preserve()
    ctx.save(); ctx.clip(); _scales(ctx, -44, -20 + br, 48, 70, armor, 10.0)
    g = cairo.LinearGradient(40, -20, -40, 70)
    g.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.32); g.add_color_stop_rgba(0.5, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0.1, 0.03, 0.02, 0.6)
    _path(ctx, body); ctx.set_source(g); ctx.fill(); ctx.restore()
    _path(ctx, body); ctx.set_line_width(2.5); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    _seg(ctx, (39, -16 + br), (44, 66), 2.2, (1, 0.9, 0.7), outline=False)
    _circle(ctx, 14, 28 + br, 13, mix(BRONZE, LIGHT, 0.2), lw=2)
    _circle(ctx, 14, 28 + br, 9, BRONZE, outline=False)
    _circle(ctx, 18, 24 + br, 3, (1, 0.95, 0.8), outline=False)
    _gpoly(ctx, [(-14, -26 + br), (16, -26 + br), (20, -14 + br), (-16, -14 + br)], robe, lw=2)
    _gpoly(ctx, [(-8, -36), (12, -36), (12, -22 + br), (-8, -22 + br)], skin, lw=1.8, dark=0.55)
    for sx in (-1, 1):
        pts = [(sx * 8, -24 + br), (sx * 46, -18 + br), (sx * 52, 8 + br), (sx * 30, 14 + br), (sx * 14, -4 + br)]
        _gpoly(ctx, pts, CAPE if sx > 0 else shade(CAPE, 0.75), lw=2.2, lit=0.3)
        _seg(ctx, pts[3], pts[2], 3, GOLD, outline=False)
    _circle(ctx, 0, -14 + br, 4.5, GOLD, lw=1.4)
    ctx.save(); ctx.translate(3, -60 + br * 0.4 + nod); ctx.rotate(math.radians(nod)); ctx.scale(2.7, 2.7)
    _head(ctx, kit, expr, mouth, ph)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở chân, quay phải, 100 = 1,8 m. view="bust": gốc giữa ngực."""
    kit = kit or {}
    ph = (ph or 0.0) % 1.0
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, kit, ph, expr, mouth)
        else:
            if expr == "neutral" and anim == "attack":
                expr = "shout" if 0.3 < ph < 0.6 else "determined"
            ctx.scale(META["height"], META["height"])
            _full(ctx, kit, anim, ph, expr, mouth)
    finally:
        ctx.restore()
