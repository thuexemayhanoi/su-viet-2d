# -*- coding: utf-8 -*-
"""NV130 - Đặng Tất (Hậu Trần, 1407–1409). Tướng trung niên, uy nghi, cầm đại đao.
Kiểu cắt giấy 2D, ánh sáng chính từ trên-phải (phía trước mặt), mặt sau đổ khối."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV130", "ten": "Đặng Tất", "height": 1.03}
TAU = math.tau
HAIR = (0.13, 0.11, 0.10)
GREY = (0.42, 0.40, 0.38)
IRON = (0.80, 0.80, 0.83)
RED = (0.72, 0.12, 0.10)


def _ell(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _fill(ctx, rgb, a=1.0, lw=0.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    if lw > 0:
        ctx.fill_preserve(); ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, pts, w, rgb, a=1.0):
    ctx.set_line_cap(1); ctx.set_line_join(1)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_width(w); ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a); ctx.stroke()


def _colors(kit):
    cloth = mix(hex2rgb(kit.get("mau_ao", "#1565C0")), hex2rgb("#1F618D"), 0.5)
    return dict(cloth=cloth, armor=hex2rgb(kit.get("mau_giap", "#4E342E")),
                trim=hex2rgb(kit.get("mau_vien", "#FFCA28")), skin=hex2rgb(kit.get("mau_da", "#C68E5A")),
                cape=shade(hex2rgb(kit.get("mau_co", "#0D47A1")), 0.8))


# khẩu hình: (rộng, cao) – lớn hơn để đọc được ở cỡ nhỏ; "M" = mím môi (b, m, p)
MOUTHS = {"X": (4.0, 0.0), "M": (4.4, 0.0), "A": (4.2, 4.2), "E": (5.2, 2.2), "I": (5.4, 1.2),
          "O": (3.0, 3.6), "U": (2.2, 2.2), "F": (4.0, 1.0)}


def _mouth_path(ctx, x0, x1, mx, my, w, top, bot, curve, round_):
    ctx.move_to(x0, my + curve)
    if round_:
        ctx.curve_to(x0, top, x1, top, x1, my + curve * 0.6); ctx.curve_to(x1, bot, x0, bot, x0, my + curve)
    else:
        ctx.curve_to(mx - w * 0.2, top, mx + w * 0.2, top, x1, my + curve * 0.6)
        ctx.curve_to(mx + w * 0.25, bot, mx - w * 0.25, bot, x0, my + curve)
    ctx.close_path()


def _face(ctx, skin, expr, mouth, dead=False, lw=0.9):
    dark = shade(skin, 0.72)
    _ell(ctx, -2.8, 1.0, 1.9, 2.6); _fill(ctx, skin, lw=lw)
    _ell(ctx, -2.8, 1.2, 0.8, 1.3); _fill(ctx, dark)
    _poly(ctx, [(-9.5, -5), (-4, -6), (-4.2, 3), (-8.5, 4)], HAIR, lw=lw)
    _line(ctx, [(-7.5, -3), (-6.5, 2)], 0.6, GREY)

    def head_path():
        ctx.move_to(-8.6, -6); ctx.curve_to(-9.8, 4, -6, 10.5, 2, 11.5)
        ctx.curve_to(6.5, 12, 9.2, 8, 9.5, 3); ctx.curve_to(10, -3, 8.5, -8, 1, -9.5)
        ctx.curve_to(-5, -10, -8, -8.5, -8.6, -6); ctx.close_path()
    head_path(); _fill(ctx, skin)
    ctx.save(); head_path(); ctx.clip()
    _ell(ctx, -9.5, 0, 8.0, 13); _fill(ctx, dark, 0.55)
    _ell(ctx, 4, 13, 9, 3.5); _fill(ctx, dark, 0.4)
    _ell(ctx, 6.5, -4, 2.6, 2); _fill(ctx, (1, 0.95, 0.85), 0.25)
    ctx.restore()
    head_path(); ctx.set_line_width(lw * 1.4); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    _poly(ctx, [(-4.2, -5.5), (-2, -5.5), (-2.4, 2.5), (-4, 2)], HAIR, outline=False)
    _line(ctx, [(1, -5.8), (5.5, -6.2)], 0.45, dark)
    _line(ctx, [(7.6, 3.6), (6.4, 6.0), (5.8, 7.6)], 0.5, dark)
    eye_h = {"angry": 0.75, "determined": 0.8, "fear": 1.45, "sad": 0.7, "shout": 1.05}.get(expr, 1.0)
    for ex, rx, ry0 in ((2.8, 1.6, 1.15), (7.6, 0.95, 1.0)):
        ey = -0.8
        if dead:
            _line(ctx, [(ex - rx, ey), (ex + rx, ey + 0.2)], 0.7, OUTLINE)
        elif expr == "smile":
            ctx.move_to(ex - rx, ey + 0.3); ctx.curve_to(ex - rx * 0.4, ey - 1.0, ex + rx * 0.4, ey - 1.0, ex + rx, ey + 0.3)
            ctx.set_line_width(0.75); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
        else:
            ry = ry0 * eye_h
            _ell(ctx, ex, ey, rx, ry); _fill(ctx, (0.97, 0.95, 0.9), lw=0.45)
            pr = 0.55 if expr == "fear" else 0.8
            _ell(ctx, ex + rx * 0.35, ey + 0.05, pr * min(1, rx), min(pr, ry)); _fill(ctx, (0.06, 0.04, 0.03))
            _line(ctx, [(ex - rx, ey - ry * 0.9), (ex + rx, ey - ry * 0.9)], 0.6, OUTLINE)
            if expr == "sad":
                _line(ctx, [(ex - rx, ey - ry * 0.4), (ex + rx, ey - ry * 1.3)], 0.5, dark)
    tilt = {"angry": 1.6, "determined": 1.0, "shout": 1.3, "sad": -1.3, "fear": -1.1, "smile": -0.2}.get(expr, 0.3)
    lift = {"fear": -1.0, "sad": -0.4, "smile": -0.4}.get(expr, 0.0)
    by = -3.4 + lift
    _line(ctx, [(0.6, by - 0.2 - tilt * 0.3), (4.8, by + tilt * 0.6)], 1.5, HAIR)
    _line(ctx, [(6.6, by + tilt * 0.6), (8.9, by - 0.3 - tilt * 0.2)], 1.2, HAIR)
    if expr in ("angry", "shout", "determined"):
        _line(ctx, [(5.6, -2.6), (5.8, -1.4)], 0.4, dark)
    _poly(ctx, [(6.6, -1.8), (10.9, 3.6), (9.6, 4.6), (7.2, 4.4)], skin, lw=lw * 0.8)
    _line(ctx, [(7.6, 3.6), (8.6, 4.3)], 0.5, dark)
    # miệng
    m = "X" if dead else (mouth if mouth in MOUTHS else "X")
    if expr == "shout" and m in ("X", "F", "I", "M"):
        m = "A"
    w, h = MOUTHS[m]
    if expr == "shout":
        h *= 1.35
    curve = {"smile": -0.9, "sad": 0.8, "fear": 0.6, "angry": 0.4}.get(expr, 0.0)
    mx, my = 6.4, 7.2
    x0, x1 = mx - w / 2, mx + w / 2
    if h <= 0.01:
        lwm = 1.3 if m == "M" else 0.8
        ctx.move_to(x0, my + curve); ctx.curve_to(mx - 0.5, my - 0.2, mx + 0.5, my - 0.2, x1, my + curve * 0.6)
        ctx.set_line_width(lwm); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
        if m == "M":  # môi dưới phồng khi mím
            _line(ctx, [(x0 + 0.8, my + 1.1), (x1 - 0.8, my + 1.0)], 0.5, shade(skin, 0.6))
    else:
        round_ = m in ("O", "U")
        top, bot = my - h * 0.35, my + h * 0.65
        _mouth_path(ctx, x0, x1, mx, my, w, top, bot, curve, round_)
        ctx.save(); ctx.clip_preserve()
        _fill(ctx, (0.30, 0.07, 0.06))
        if h > 0.7 and not round_:
            _poly(ctx, [(x0, top - 1), (x1, top - 1), (x1, top + 0.9), (x0, top + 0.9)], (0.96, 0.94, 0.88), outline=False)
        if m in ("I", "E"):
            _poly(ctx, [(x0, bot - 0.8), (x1, bot - 0.8), (x1, bot + 1), (x0, bot + 1)], (0.92, 0.90, 0.84), outline=False)
        if h > 1.8:
            _ell(ctx, mx, bot, w * 0.32, h * 0.25); _fill(ctx, (0.78, 0.32, 0.32))
        ctx.restore()
        _mouth_path(ctx, x0, x1, mx, my, w, top, bot, curve, round_)
        ctx.set_line_width(0.75 if round_ else 0.6); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
        if m == "F":
            _line(ctx, [(x0 + 0.4, my + 0.7), (x1 - 0.4, my + 0.7)], 0.7, shade(skin, 0.6))
        if round_:  # môi tròn chu ra
            _line(ctx, [(x1 + 0.3, top + 0.5), (x1 + 0.9, my), (x1 + 0.3, bot - 0.5)], 0.5, shade(skin, 0.65))
        my = bot - 0.6
    _poly(ctx, [(4.0, 6.6 + curve), (6.2, 5.2), (9.0, 5.4), (9.4, 6.8), (7.5, 6.0), (5.8, 6.4)], HAIR, lw=0.4)
    jaw = my + 2.0 if h > 0.01 else 8.8
    _poly(ctx, [(4.3, jaw), (8.0, jaw - 0.4), (7.6, jaw + 5.2), (6.1, jaw + 7.8), (4.8, jaw + 4.5)], HAIR, lw=0.45)
    _line(ctx, [(6.0, jaw + 1.5), (6.2, jaw + 6)], 0.5, GREY)


def _helmet(ctx, c, lw=1.0):
    bronze = (0.72, 0.52, 0.22)
    _poly(ctx, [(-9, -6), (-12.5, 5), (-5.5, 3.5), (-4, -6)], shade(c["armor"], 1.1), lw=lw)
    _line(ctx, [(-11.6, 0), (-5.2, -0.5)], 0.6, c["trim"])
    _poly(ctx, [(-10.5, -6.5), (10.5, -6.5), (7, -15), (0.5, -22), (-6.5, -15)], bronze, lw=lw * 1.3)
    ctx.move_to(-10.5, -6.5); ctx.line_to(-6.5, -15); ctx.line_to(0.5, -22); ctx.line_to(-1.5, -6.5)
    ctx.close_path(); ctx.set_source_rgba(0.25, 0.15, 0.05, 0.35); ctx.fill()
    _line(ctx, [(3, -8), (5.5, -15)], 0.9, (1, 0.9, 0.6), 0.8)
    _poly(ctx, [(-11.5, -5.2), (11.5, -5.2), (11, -7.8), (-11, -7.8)], c["trim"], lw=lw * 0.8)
    _ell(ctx, 0.5, -11.5, 1.8, 1.8); _fill(ctx, RED, lw=0.4)
    _line(ctx, [(0.5, -22), (0.5, -25)], 1.2, c["trim"])
    for i, a in enumerate((-60, -35, -15)):
        r = math.radians(a)
        _line(ctx, [(0.5, -25), (0.5 - 8 * math.cos(r) - 1, -20 + 4 * math.sin(r) + i)], 2.0, mix(RED, (0, 0, 0), 0.15 * i))


def _glaive(ctx, hand, wa, c):
    ctx.save(); ctx.translate(*hand); ctx.rotate(-math.radians(wa))
    _seg(ctx, (0, -34), (0, 70), 3.2, (0.38, 0.12, 0.07))
    _seg(ctx, (0, -34), (0, -40), 3.6, c["trim"])
    ctx.move_to(1.8, 67); ctx.line_to(-3, 67); ctx.curve_to(-13, 78, -14, 94, -4, 106)
    ctx.curve_to(0, 97, 3.5, 84, 2.8, 67); ctx.close_path(); _fill(ctx, IRON, lw=1.3)
    _line(ctx, [(-4, 72), (-9.5, 88), (-4.5, 102)], 0.9, (1, 1, 1), 0.7)
    _poly(ctx, [(2.5, 74), (8, 77), (2.6, 80)], IRON, lw=1)
    _poly(ctx, [(-4.5, 64), (5, 64), (4, 68), (-3.5, 68)], c["trim"], lw=1)
    for k in (-2, 0, 2):
        _line(ctx, [(0, 64), (k * 2 + 3, 56)], 1.6, RED)
    ctx.restore()


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(lean=2, bob=0, legF=(8, 4), legB=(-7, 4), armF=(30, 58), armB=(14, 22), wa=174, rot=0, dead=False, k=0.0)
    if anim == "idle":
        p["bob"] = 0.7 * s; p["armB"] = (12 + 3 * s, 20); p["wa"] = 174 + 1.5 * s
    elif anim in ("walk", "run"):
        run = anim == "run"
        amp = 38 if run else 24
        p["legF"] = (amp * s, 8 + (30 if run else 16) * max(0.0, -math.cos(TAU * ph)))
        p["legB"] = (-amp * s, 8 + (30 if run else 16) * max(0.0, math.cos(TAU * ph)))
        p["bob"] = 2.5 * abs(s) * (1.6 if run else 1); p["lean"] = 12 if run else 5
        p["armB"] = (20 - (34 if run else 20) * s, 60 if run else 25)
        p["armF"] = (40, 50) if run else (30, 55); p["wa"] = 125 if run else 155
    elif anim == "attack":
        p["legF"] = (24, 10); p["legB"] = (-20, 6)
        if ph < 0.35:
            k = ph / 0.35
            p["armF"] = (30 + 130 * k, 50 - 30 * k); p["wa"] = 174 + 40 * k; p["lean"] = -4 * k
        elif ph < 0.6:
            k = (ph - 0.35) / 0.25
            p["armF"] = (160 - 100 * k, 20); p["wa"] = 214 - 150 * k; p["lean"] = -4 + 18 * k
        else:
            k = (ph - 0.6) / 0.4
            p["armF"] = (60 - 30 * k, 20 + 38 * k); p["wa"] = 64 + 110 * k; p["lean"] = 14 - 12 * k
        p["armB"] = (40, 50)
    elif anim in ("die", "dead"):
        k = 1.0 if anim == "dead" else min(1.0, ph * 1.3)
        p["k"] = k; p["rot"] = -95 * k; p["armF"] = (40 + 70 * k, 30); p["armB"] = (60 + 30 * k, 20)
        p["legF"] = (20 * k, 20); p["legB"] = (-10, 10); p["wa"] = 174 + 40 * k; p["dead"] = k > 0.7
    return p


def _full(ctx, kit, anim, ph, expr, mouth):
    c = _colors(kit)
    p = _pose(anim, ph)
    cloth, armor, trim, skin = c["cloth"], c["armor"], c["trim"], c["skin"]
    kd = p["k"]
    _ell(ctx, -40 * kd, 0, 26 + 36 * kd, 5 + kd); _fill(ctx, (0, 0, 0), 0.28)
    drop = kd > 0.35                      # đao tuột khỏi tay, rơi xuống đất
    if drop:
        t = min(1.0, (kd - 0.35) / 0.4)
        _glaive(ctx, (14 + 6 * t, -3 - 40 * (1 - t) ** 2), 180 - 90 * t, c)
    ctx.save()
    if p["rot"]:
        ctx.translate(0, -9 * kd); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -51 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 31)
    head = _pt(sh, 180 + lean, 14)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    sw = math.sin(TAU * ph) * (6 if anim in ("walk", "run") else 2)
    cl = 1.0 - 0.7 * kd                   # áo choàng thu gọn khi ngã, không xuyên đất
    ctx.move_to(sh[0] + 2, sh[1] - 2)
    ctx.curve_to(sh[0] - 18 * cl, sh[1] + 10, hip[0] - 28 * cl + sw, hip[1] + 10, hip[0] - 36 * cl + sw, hip[1] + 38 * cl)
    ctx.line_to(hip[0] - 12 * cl, hip[1] + 40 * cl); ctx.line_to(sh[0] - 6, sh[1] + 2); ctx.close_path()
    _fill(ctx, c["cape"], lw=1.8)

    def leg(lg, col, boot):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 10, col); _seg(ctx, k, f, 8, boot)
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 2), (f[0] - 4, f[1] + 2)], shade(boot, 0.8), lw=1)
        return k

    def arm(a, col, bracer):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 9, col); _seg(ctx, e, h, 7, bracer)
        return h

    hB = arm(p["armB"], shade(cloth, 0.7), shade(armor, 0.7))
    _circle(ctx, hB[0], hB[1], 3.4, shade(skin, 0.8), lw=1)
    pants = shade(cloth, 0.45); boot = (0.16, 0.11, 0.08)
    kB = leg(p["legB"], shade(pants, 0.8), shade(boot, 0.85))
    _poly(ctx, [(hip[0] - 10, hip[1]), (hip[0] + 4, hip[1]), (kB[0] + 3, kB[1] - 2), (kB[0] - 9, kB[1] - 5)], shade(cloth, 0.68), lw=1.5)
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _poly(ctx, torso, cloth)
    vest = [mix(torso[0], torso[3], 0.1), mix(torso[1], torso[2], 0.1), mix(torso[2], torso[1], 0.05), mix(torso[3], torso[0], 0.05)]
    _poly(ctx, vest, armor, lw=1.5)
    for i in range(1, 5):
        a1 = mix(vest[0], vest[3], i / 5); a2 = mix(vest[1], vest[2], i / 5)
        _line(ctx, [a1, a2], 0.8, shade(armor, 0.6))
        for j in range(1, 4):
            q = mix(a1, a2, j / 4); _ell(ctx, q[0], q[1] + 1.5, 0.8, 0.8); _fill(ctx, trim)
    ctx.move_to(*torso[0]); ctx.line_to(*mix(torso[0], torso[1], 0.35)); ctx.line_to(*mix(torso[3], torso[2], 0.35))
    ctx.line_to(*torso[3]); ctx.close_path(); _fill(ctx, (0, 0, 0), 0.22)
    _line(ctx, [mix(torso[3], torso[2], 0.3), _pt(mix(torso[3], torso[2], 0.5), lean, 9)], 2.5, trim)
    kF = leg(p["legF"], pants, boot)
    _poly(ctx, [(hip[0] - 4, hip[1]), (hip[0] + 13, hip[1]), (kF[0] + 9, kF[1] - 4), (kF[0] - 4, kF[1] - 2)], shade(cloth, 0.92), lw=1.5)
    _line(ctx, [(kF[0] - 4, kF[1] - 2), (kF[0] + 9, kF[1] - 4)], 1.8, trim)
    _poly(ctx, [(hip[0] - 13, hip[1] - 4), (hip[0] + 13, hip[1] - 4), (hip[0] + 13, hip[1] + 2), (hip[0] - 13, hip[1] + 2)], trim, lw=1.2)
    _circle(ctx, hip[0] + 6, hip[1] - 1, 2.5, RED, lw=0.8)
    _seg(ctx, sh, _pt(sh, 180 + lean, 7), 7, shade(skin, 0.8))
    ctx.save(); ctx.translate(head[0] - 1, head[1]); ctx.rotate(math.radians(lean * 0.6)); ctx.scale(0.95, 0.95)
    _face(ctx, skin, "neutral" if p["dead"] else expr, mouth, dead=p["dead"], lw=1.0)
    _helmet(ctx, c, 1.1)
    ctx.restore()
    _ell(ctx, sh[0] + 1, sh[1] + 3, 7, 5.5); _fill(ctx, shade(armor, 1.2), lw=1.4)
    _line(ctx, [(sh[0] - 4, sh[1] + 6), (sh[0] + 6, sh[1] + 5)], 1.2, trim)
    e = _pt(sh, p["armF"][0], 15); hF = _pt(e, p["armF"][0] + p["armF"][1], 15)
    if not drop:
        _glaive(ctx, hF, p["wa"], c)
    arm(p["armF"], cloth, armor)
    _circle(ctx, hF[0], hF[1], 3.6, skin, lw=1)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    c = _colors(kit)
    cloth, armor, trim, skin = c["cloth"], c["armor"], c["trim"], c["skin"]
    b = 1.2 * math.sin(TAU * ph)
    dx = {"shout": 4, "angry": 2, "fear": -3}.get(expr, 0)
    dy = {"sad": 3, "fear": 2}.get(expr, 0)
    _glaive(ctx, (-30, -10), 168, c)
    ctx.save(); ctx.translate(0, b * 0.5)
    _poly(ctx, [(-46, -14), (-30, -30), (-8, -26), (-30, 50), (-58, 50)], c["cape"], lw=2)
    _poly(ctx, [(-38, -20), (-12, -30), (22, -30), (40, -16), (36, 52), (-34, 52)], cloth, lw=2.2)
    _poly(ctx, [(-28, -8), (26, -10), (28, 52), (-26, 52)], armor, lw=2)
    for r in range(6):
        y = -2 + r * 9
        _line(ctx, [(-27, y), (27, y)], 1.0, shade(armor, 0.6))
        for j in range(6):
            _ell(ctx, -22 + j * 9, y + 4, 1.1, 1.1); _fill(ctx, trim)
    ctx.move_to(-38, -20); ctx.line_to(-12, -30); ctx.line_to(-6, 52); ctx.line_to(-34, 52); ctx.close_path()
    _fill(ctx, (0, 0, 0), 0.22)
    _line(ctx, [(-12, -29), (6, -6), (22, -29)], 3.5, trim)
    for x, s_ in ((-34, 0.75), (34, 1.15)):
        _ell(ctx, x, -12, 13, 10); _fill(ctx, shade(armor, s_), lw=1.8)
        _line(ctx, [(x - 10, -6), (x + 10, -6)], 2, trim)
    ctx.restore()
    _poly(ctx, [(-4, -24), (14, -24), (14, -44), (-2, -44)], skin, lw=1.8)
    _poly(ctx, [(-4, -24), (3, -24), (4, -44), (-2, -44)], shade(skin, 0.75), outline=False)
    ctx.save(); ctx.translate(5 + dx, -56 + dy + b * 0.3)
    ctx.rotate(math.radians({"sad": 6, "shout": -5, "fear": -4}.get(expr, 0)))
    ctx.scale(2.45, 2.45)
    _face(ctx, skin, expr, mouth, lw=0.8)
    _helmet(ctx, c, 0.85)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao ~60 đơn vị."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        ctx.scale(META["height"], META["height"])
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
