# -*- coding: utf-8 -*-
"""NV044 – Khúc Thừa Dụ (Tiết độ sứ, 905–930). Hào trưởng phúc hậu, khăn xếp, áo bào tím, kiếm."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV044", "ten": "Khúc Thừa Dụ", "height": 1.0}

TAU = math.tau
ROBE = hex2rgb("#6C3483")
TURBAN = (0.14, 0.09, 0.12)
HAIR = (0.16, 0.13, 0.12)
PANTS = (0.22, 0.16, 0.12)
SHOE = (0.12, 0.08, 0.06)
WARM = (1.0, 0.95, 0.82)


def _pat(box, rgb, dark=0.66):
    """Nguồn sáng chính phía trên bên phải (trước mặt nhân vật)."""
    x0, y0, x1, y1 = box
    g = cairo.LinearGradient(x0, y1, x1, y0)
    g.add_color_stop_rgb(0.0, *shade(rgb, dark))
    g.add_color_stop_rgb(0.5, *rgb)
    g.add_color_stop_rgb(1.0, *mix(rgb, WARM, 0.25))
    return g


def _fill_lit(ctx, rgb, lw, dark=0.66):
    ctx.set_source(_pat(ctx.fill_extents(), rgb, dark))
    ctx.fill_preserve()
    ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()


def _gpoly(ctx, pts, rgb, lw=2.0, dark=0.66):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _fill_lit(ctx, rgb, lw, dark)


def _gell(ctx, x, y, rx, ry, rgb, lw=2.0, dark=0.66):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _fill_lit(ctx, rgb, lw, dark)


def _gseg(ctx, p, q, w, rgb):
    _seg(ctx, p, q, w, rgb)
    n = (q[1] - p[1], -(q[0] - p[0]))
    L = math.hypot(*n) or 1
    o = (n[0] / L * w * 0.25, n[1] / L * w * 0.25)
    if o[0] < 0:
        o = (-o[0], -o[1])
    c = mix(rgb, WARM, 0.35)
    ctx.set_line_width(w * 0.3); ctx.set_source_rgba(c[0], c[1], c[2], 0.7)
    ctx.move_to(p[0] + o[0], p[1] + o[1]); ctx.line_to(q[0] + o[0], q[1] + o[1]); ctx.stroke()


def _ground_shadow(ctx, w, a=0.32):
    ctx.save(); ctx.translate(-8, 0); ctx.scale(w, 5); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, a); ctx.fill()


# ---------------------------------------------------------------- khuôn mặt
MOUTH = {"X": (4.0, 0.0), "A": (4.2, 4.4), "E": (5.0, 2.2), "I": (5.2, 1.2),
         "O": (3.0, 3.8), "U": (2.0, 2.6), "F": (4.0, 1.0)}
CURVE = {"neutral": 0.35, "smile": 1.3, "sad": -1.1, "angry": -0.7, "determined": -0.2,
         "shout": -0.3, "fear": -0.6}
EYE_OPEN = {"neutral": 1.15, "smile": 0.5, "sad": 0.85, "angry": 0.75, "determined": 0.85,
            "shout": 1.3, "fear": 1.8}
BROW_IN = {"angry": 2.0, "determined": 1.1, "sad": -1.8, "fear": -2.0, "shout": 1.5}
BROW_UP = {"fear": -1.4, "sad": -0.4, "smile": -0.6, "shout": -0.3}


def _eye_path(ctx, ex, ey, rx, ry):
    ctx.save(); ctx.translate(ex, ey); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _head(ctx, cx, cy, s, expr="neutral", mouth="X", ph=0.0, blink=True, tilt=0.0):
    skin = _head.skin
    LW = 1.4 if s < 1.5 else 2.3 / s
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(math.radians(tilt)); ctx.scale(s, s)
    _poly(ctx, [(-8.5, -4), (-4, -5), (-3.5, 5), (-8, 3)], HAIR, lw=LW)
    _gell(ctx, -3.2, 1.0, 2.2, 3.0, skin, LW)
    ctx.move_to(-5.5, -7)
    ctx.curve_to(0, -11.5, 9, -10, 10.2, -3)
    ctx.curve_to(11.2, 3, 11.5, 8, 9, 10.5)
    ctx.curve_to(5.5, 13, 0, 12, -3, 8.5)
    ctx.curve_to(-6, 5, -7, -2, -5.5, -7)
    ctx.close_path()
    _fill_lit(ctx, skin, LW, 0.72)
    # vùng tối phía sau mặt (xa nguồn sáng)
    ctx.set_source_rgba(0.30, 0.14, 0.08, 0.22)
    ctx.move_to(-5.5, -6); ctx.curve_to(-7, -1, -6, 5, -3, 8.5)
    ctx.curve_to(-1, 6, -1.5, -1, 0.5, -6.5); ctx.close_path(); ctx.fill()
    # bóng dưới hàm
    ctx.set_source_rgba(0.35, 0.18, 0.10, 0.25)
    ctx.move_to(-3, 8.5); ctx.curve_to(0, 12, 5.5, 13, 9, 10.5); ctx.line_to(6, 9); ctx.curve_to(3, 10, 0, 9, -3, 6)
    ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.85, 0.35, 0.30, 0.2 if expr != "smile" else 0.32)
    ctx.arc(5.6, 3.0, 2.4, 0, TAU); ctx.fill()
    ctx.set_source_rgb(*shade(skin, 0.6)); ctx.set_line_width(LW * 0.6)
    ctx.move_to(3.5, 11.3); ctx.curve_to(5.5, 12.4, 7.5, 12.2, 9, 11); ctx.stroke()
    # mắt
    op = EYE_OPEN.get(expr, 1.1)
    if blink and expr not in ("shout", "fear") and 0.90 < ph % 1.0 < 0.95:
        op = 0.12
    for ex, r, ri in ((2.6, 1.45, 0.8), (7.3, 1.95, 1.0)):
        ey = -1.2
        h = r * 0.62 * op
        if h > 0.25:
            _eye_path(ctx, ex, ey, r, h)
            ctx.set_source_rgb(0.97, 0.95, 0.9); ctx.fill()
            px = ex + r * 0.3 + (-0.4 if expr in ("fear", "sad") else 0)
            ctx.save(); _eye_path(ctx, ex, ey, r, h); ctx.clip()
            _circle(ctx, px, ey + (0.3 if expr == "sad" else 0), ri, (0.08, 0.05, 0.04), outline=False)
            _circle(ctx, px + 0.3, ey - 0.35, ri * 0.3, (1, 1, 1), outline=False)
            ctx.restore()
        ctx.set_source_rgb(*OUTLINE); ctx.set_line_width(LW * 1.0)
        lift = 0.6 if expr == "smile" else 0.0
        ctx.move_to(ex - r, ey + lift * 0.4)
        ctx.curve_to(ex - r * 0.4, ey - h - 0.5 - lift, ex + r * 0.4, ey - h - 0.5 - lift, ex + r, ey - 0.1)
        ctx.stroke()
        if expr == "smile":
            ctx.set_line_width(LW * 0.5)
            ctx.move_to(ex + r + 0.2, ey + 0.4); ctx.line_to(ex + r + 1.0, ey + 1.1); ctx.stroke()
    # lông mày: dịch mạnh để đọc được ở cỡ nhỏ
    inner = BROW_IN.get(expr, 0.0); up = BROW_UP.get(expr, 0.0)
    for (xa, xb), w in (((0.6, 4.0), 1.2), ((5.4, 9.8), 1.6)):
        far = xb < 5
        ya = -4.4 + up + (0 if far else inner)
        yb = -4.7 + up + (inner if far else 0)
        ctx.set_line_cap(1); ctx.set_line_width(w); ctx.set_source_rgb(*HAIR)
        ctx.move_to(xa, ya); ctx.curve_to(xa + 1, ya - 0.8, xb - 1, yb - 0.8, xb, yb); ctx.stroke()
    _gpoly(ctx, [(9.2, -1.2), (12.0, 3.4), (11.2, 4.1), (9.3, 3.8)], skin, LW * 0.8, 0.7)
    ctx.set_source_rgba(0.3, 0.15, 0.08, 0.35); ctx.arc(10.0, 4.4, 1.1, 0, math.pi); ctx.fill()
    # miệng
    w, h = MOUTH.get(mouth, MOUTH["X"])
    if expr == "shout":
        h = max(h, 2.5) * 1.5; w *= 1.1
    elif expr == "fear" and h > 0:
        h *= 1.2
    c = CURVE.get(expr, 0.3)
    mx, my = 7.4, 7.0
    if h < 0.3:
        ctx.set_source_rgb(0.35, 0.12, 0.10); ctx.set_line_width(LW * 1.0)
        ctx.move_to(mx - w / 2, my - c); ctx.curve_to(mx - w / 4, my + 0.4, mx + w / 4, my + 0.4, mx + w / 2, my - c)
        ctx.stroke()
    else:
        round_ = mouth in ("O", "U")
        ctx.move_to(mx - w / 2, my - c * 0.4)
        k = 0.6 if round_ else 0.35
        ctx.curve_to(mx - w / 3, my - h * k, mx + w / 3, my - h * k, mx + w / 2, my - c * 0.4)
        ctx.curve_to(mx + w / 2.5, my + h, mx - w / 2.5, my + h, mx - w / 2, my - c * 0.4)
        ctx.close_path()
        ctx.set_source_rgb(0.30, 0.06, 0.06); ctx.fill_preserve()
        ctx.save(); ctx.clip_preserve()
        ctx.set_line_width(LW * (1.3 if round_ else 0.8)); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
        if mouth in ("A", "E", "I", "F") or expr == "shout":
            ctx.rectangle(mx - w, my - h * 0.4 - 1, 2 * w, 0.7 + h * 0.25 + (0.4 if mouth == "F" else 0))
            ctx.set_source_rgb(0.96, 0.94, 0.88); ctx.fill()
        if mouth in ("A", "O") or expr == "shout":
            ctx.arc(mx, my + h * 0.8, w * 0.35, 0, TAU); ctx.set_source_rgb(0.78, 0.32, 0.32); ctx.fill()
        ctx.restore(); ctx.new_path()
        if mouth == "F":
            ctx.set_source_rgb(*shade(skin, 0.75)); ctx.set_line_width(LW * 1.2)
            ctx.move_to(mx - w / 2, my + 0.6); ctx.line_to(mx + w / 2, my + 0.6); ctx.stroke()
    # ria + chòm râu muối tiêu
    beard = mix(HAIR, (0.6, 0.58, 0.55), 0.2)
    _poly(ctx, [(5.0, 5.9), (7.4, 4.9), (10.4, 5.4), (10.9, 6.6), (9.3, 6.1), (7.4, 5.8), (5.4, 6.9)], beard, lw=LW * 0.6)
    bj = h * 0.7 if h > 0.3 else 0
    _poly(ctx, [(6.2, 9.8 + bj), (9.4, 9.4 + bj), (8.6, 13.4 + bj), (7.4, 13.8 + bj)], beard, lw=LW * 0.6)
    ctx.set_source_rgba(0.8, 0.78, 0.74, 0.55); ctx.set_line_width(0.35)
    ctx.move_to(7.8, 10.4 + bj); ctx.line_to(7.9, 13.0 + bj); ctx.stroke()
    # bóng khăn đổ xuống trán
    ctx.set_source_rgba(0.25, 0.10, 0.06, 0.28)
    ctx.move_to(-8.5, -2.6); ctx.curve_to(-2, -6.5, 6, -6.8, 10.8, -4.9)
    ctx.line_to(10.6, -3.4); ctx.curve_to(6, -5.2, -2, -5.0, -8.0, -1.0); ctx.close_path(); ctx.fill()
    # khăn xếp (nếp cuộn cong, không có nét gấp khúc)
    ctx.move_to(-8.8, -2.5)
    ctx.curve_to(-10, -11, -2, -15.5, 4, -14.5)
    ctx.curve_to(9.5, -13.5, 11.5, -9, 10.8, -4.8)
    ctx.curve_to(6, -6.6, -2, -6.2, -8.8, -2.5)
    ctx.close_path()
    _fill_lit(ctx, TURBAN, LW, 0.55)
    tc = mix(TURBAN, WARM, 0.28)
    ctx.set_line_width(LW * 0.55)
    for i in range(3):
        y = -7.0 - i * 2.4
        ctx.set_source_rgba(tc[0], tc[1], tc[2], 0.9)
        ctx.move_to(-8.2 + i * 0.8, y + 3.5 - i * 0.5); ctx.curve_to(-2, y - 1.2, 5, y - 1.6, 10.6 - i * 0.6, y + 1.5)
        ctx.stroke()
    ctx.set_source_rgba(1, 0.95, 0.85, 0.35); ctx.set_line_width(LW * 0.9)
    ctx.arc(1.5, -5.5, 8.5, -1.25, -0.55); ctx.stroke()
    ctx.restore()


# ---------------------------------------------------------------- kiếm
def _sword(ctx, hand, ang, trim, sheathed=False):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    if sheathed:
        tip = (hand[0] + d[0] * 36, hand[1] + d[1] * 36)
        _gseg(ctx, hand, tip, 4.5, (0.30, 0.14, 0.10))
        _seg(ctx, (tip[0] - d[0] * 4, tip[1] - d[1] * 4), tip, 5, trim)
        back = (hand[0] - d[0] * 9, hand[1] - d[1] * 9)
    else:
        tip = (hand[0] + d[0] * 44, hand[1] + d[1] * 44)
        _seg(ctx, hand, tip, 3.2, (0.80, 0.82, 0.86))
        ctx.set_line_width(1); ctx.set_source_rgb(1, 1, 1)
        ctx.move_to(hand[0] + d[0] * 6, hand[1] + d[1] * 6); ctx.line_to(tip[0] - d[0] * 3, tip[1] - d[1] * 3); ctx.stroke()
        back = (hand[0] - d[0] * 8, hand[1] - d[1] * 8)
    _seg(ctx, (hand[0] + n[0] * 5, hand[1] + n[1] * 5), (hand[0] - n[0] * 5, hand[1] - n[1] * 5), 2.5, trim)
    _seg(ctx, hand, back, 3, (0.25, 0.12, 0.08))
    _circle(ctx, back[0], back[1], 2.2, trim, lw=1)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    _head.skin = skin
    p = pose(anim, ph, "slash")
    if anim == "idle":
        p["armF"] = (14, 48); p["armB"] = (16, 30)
    dead = anim in ("die", "dead")
    _ground_shadow(ctx, 30 if not dead else 30 + 30 * (1 if anim == "dead" else min(1, ph * 1.3)))
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 29)
    head = _pt(sh, 180 + lean, 14)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _gseg(ctx, hip, k, 10, col); _gseg(ctx, k, f, 8.5, col)
        _gpoly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 11, f[1] + 2), (f[0] - 4, f[1] + 3)], SHOE, 1.2)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 14)
        _gseg(ctx, sh, e, 9, col); _gseg(ctx, e, h, 8, col)
        _gpoly(ctx, [_pt(e, a[0] + a[1] - 70, 3), _pt(h, a[0] + a[1] - 80, 6), _pt(h, a[0] + a[1] + 80, 6),
                     _pt(e, a[0] + a[1] + 70, 5)], col, 1.3)
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
        return h, a[0] + a[1]

    attack = anim == "attack"
    b = _pt(hip, 180 + lean, 6)
    if not attack:   # kiếm đeo bên hông, chĩa xuống phía sau, nằm sau thân
        _sword(ctx, (b[0] - 6 * n[0], b[1] - 2), -28 + lean, trim, sheathed=True)
    hB, aB = arm(p["armB"], shade(ROBE, 0.78))
    if attack:
        _sword(ctx, hB, aB, trim)
    leg(p["legB"], shade(PANTS, 0.8))
    leg(p["legF"], PANTS)
    # áo bào dài: vạt loe theo bước chân nhưng giữ dáng thang
    fx = 14 * math.sin(math.radians(p["legF"][0]))
    bx = 14 * math.sin(math.radians(p["legB"][0]))
    sp = max(fx, bx); sm = min(fx, bx)
    hy = hip[1] + 36
    skirt = [(hip[0] - 14 * n[0], hip[1] - 14 * n[1] - 2), (hip[0] + 15 * n[0], hip[1] + 15 * n[1] - 2),
             (hip[0] + 19 + sp, hy - 2), (hip[0] + 4 + sp * 0.5, hy + 2),
             (hip[0] - 6 + sm * 0.5, hy + 2), (hip[0] - 20 + sm, hy - 1)]
    _gpoly(ctx, skirt, ROBE, 2)
    ctx.set_source_rgba(0.15, 0.05, 0.15, 0.25)   # nếp tối ở mặt khuất
    ctx.move_to(*skirt[0]); ctx.line_to(skirt[0][0] + 7, skirt[0][1]); ctx.line_to(skirt[4][0], skirt[4][1])
    ctx.line_to(*skirt[5]); ctx.close_path(); ctx.fill()
    _seg(ctx, skirt[2], skirt[3], 2, trim, outline=False)
    _seg(ctx, skirt[3], skirt[4], 2, trim, outline=False)
    _seg(ctx, skirt[4], skirt[5], 2, trim, outline=False)
    torso = [(hip[0] - 14 * n[0], hip[1] - 14 * n[1]), (hip[0] + 15 * n[0] + 3 * n[1], hip[1] + 15 * n[1]),
             (sh[0] + 12 * n[0], sh[1] + 12 * n[1] + 3), (sh[0] + 9 * n[0], sh[1] - 2),
             (sh[0] - 10 * n[0], sh[1] - 2), (sh[0] - 12 * n[0], sh[1] - 12 * n[1] + 4)]
    _gpoly(ctx, torso, ROBE, 2)
    _seg(ctx, (sh[0] - 4 * n[0], sh[1] + 1), _pt(hip, 180 + lean, 9), 2.5, trim, outline=False)
    _seg(ctx, (sh[0] + 7 * n[0], sh[1]), (sh[0] + 1, sh[1] + 10), 2.5, trim, outline=False)
    _seg(ctx, (b[0] - 14 * n[0], b[1] - 14 * n[1]), (b[0] + 15 * n[0], b[1] + 15 * n[1]), 4.5, shade(trim, 0.85))
    _circle(ctx, b[0] + 4, b[1], 2.6, (0.4, 0.75, 0.55), lw=1)
    _gseg(ctx, sh, _pt(sh, 180 + lean, 5), 8, skin)
    hexpr = "sad" if dead and expr == "neutral" else expr
    if attack and expr == "neutral":
        hexpr = "determined"
    _head(ctx, head[0], head[1], 0.95, hexpr, mouth, ph, blink=not dead, tilt=lean * 0.5)
    arm(p["armF"], ROBE)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, anim, ph, expr, mouth):
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    _head.skin = skin
    br = 1.2 * math.sin(TAU * ph)
    y0 = br + {"shout": -3, "fear": -4, "sad": 3, "angry": -1}.get(expr, 0)
    body = [(-48, 60), (-46, 8 + y0), (-36, -18 + y0), (-12, -28 + y0), (14, -28 + y0), (36, -16 + y0),
            (46, 10 + y0), (48, 60)]
    _gpoly(ctx, body, ROBE, 2.5)
    fc = shade(ROBE, 0.55)
    ctx.set_source_rgba(fc[0], fc[1], fc[2], 0.8); ctx.set_line_width(1.6)
    for x in (-30, 28):
        ctx.move_to(x, -8 + y0); ctx.curve_to(x + 4, 15, x - 3, 35, x + 2, 58); ctx.stroke()
    _gpoly(ctx, [(-8, -40 + y0), (13, -40 + y0), (13, -22 + y0), (-9, -22 + y0)], skin, 2, 0.6)
    _poly(ctx, [(-10, -26 + y0), (14, -26 + y0), (4, -2 + y0)], (0.93, 0.9, 0.82), lw=1.6)
    # bóng đầu đổ xuống cổ và cổ áo (cong theo cằm)
    ctx.set_source_rgba(0.25, 0.10, 0.06, 0.38)
    ctx.move_to(-9, -40 + y0); ctx.line_to(14, -40 + y0); ctx.line_to(14, -30 + y0)
    ctx.curve_to(6, -24 + y0, -2, -26 + y0, -9, -31 + y0); ctx.close_path(); ctx.fill()
    for a, b2 in (((-14, -28 + y0), (10, 30)), ((16, -28 + y0), (2, 6 + y0))):
        _seg(ctx, a, b2, 7, trim)
    ctx.set_source_rgba(0.15, 0.04, 0.15, 0.3)     # mặt khuất của thân
    ctx.move_to(-48, 60); ctx.line_to(-46, 8 + y0); ctx.line_to(-36, -18 + y0)
    ctx.curve_to(-30, 10, -34, 40, -30, 60); ctx.close_path(); ctx.fill()
    _seg(ctx, (-46, 48), (46, 48), 7, shade(trim, 0.85))
    _circle(ctx, 8, 48, 5, (0.4, 0.75, 0.55), lw=1.5)
    tilt = {"sad": 7, "angry": -4, "determined": -2, "shout": -7, "fear": 5}.get(expr, 0) + 1.5 * math.sin(TAU * ph)
    _head(ctx, -2, -56 + y0, 2.25, expr, mouth, ph, tilt=tilt)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       view="bust": nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị."""
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, anim, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.new_path()
    ctx.restore()
