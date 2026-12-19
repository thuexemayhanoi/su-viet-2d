# -*- coding: utf-8 -*-
"""NV172 – Đô đốc Long (Tây Sơn, Tết Kỷ Dậu 1789). Cutout 2D bằng cairo.
Gốc "full": điểm chạm đất, 100 đơn vị = 1,8 m. Gốc "bust": giữa ngực.
Nguồn sáng: mặt trời buổi sáng phía trên-trái; mặt tối đổ về phải-dưới."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV172", "ten": "Đô đốc Long", "height": 1.0}
TAU = math.tau
LIGHT = (-0.55, -0.83)
ARMOR = hex2rgb("#943126")
PANTS = (0.16, 0.12, 0.10)
IRON = (0.80, 0.80, 0.82)
BROW = (0.12, 0.08, 0.06)
LIP = (0.60, 0.28, 0.22)
MOUTH_IN = (0.20, 0.05, 0.05)
TEETH = (0.97, 0.95, 0.88)
HAIR = (0.08, 0.06, 0.05)
EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")
MOUTHS = ("X", "A", "E", "I", "O", "U", "F")


def _cols(kit):
    return {
        "skin": hex2rgb(kit.get("mau_da", "#B07A4F")),
        "cloth": hex2rgb(kit.get("mau_ao", "#C62828")),
        "gold": hex2rgb(kit.get("mau_vien", "#FFEB3B")),
        "flag": hex2rgb(kit.get("mau_co", "#C62828")),
        "armor": ARMOR,
    }


def _mk(ctx, pts):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _lit(ctx, mk, rgb, lw=2.0, k=3.0):
    """Bóng đậm (shade 0.5) làm nền; mảng sáng dịch về phía nguồn sáng;
    một dải sáng mảnh ở mép sáng tạo khối."""
    ctx.save()
    mk()
    ctx.clip()
    ctx.set_source_rgba(*shade(rgb, 0.5), 1.0)
    ctx.paint()
    ctx.translate(LIGHT[0] * k, LIGHT[1] * k)
    mk()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], 1.0)
    ctx.fill()
    ctx.restore()
    mk()
    ctx.set_line_width(lw)
    ctx.set_source_rgba(*OUTLINE, 1.0)
    ctx.stroke()


def _poly_l(ctx, pts, rgb, lw=2.0, k=3.0):
    _lit(ctx, lambda: _mk(ctx, pts), rgb, lw, k)


def _circ_l(ctx, x, y, r, rgb, lw=2.0, k=None):
    k = k if k is not None else max(1.5, r * 0.12)

    def mk():
        ctx.new_path()
        ctx.arc(x, y, r, 0, TAU)
    _lit(ctx, mk, rgb, lw, k)


def _ell(x, y, rx, ry, n=16):
    return [(x + rx * math.cos(i * TAU / n), y + ry * math.sin(i * TAU / n)) for i in range(n)]


def _shadow_ground(ctx, rx):
    ctx.save()
    ctx.translate(rx * 0.18, 0)
    ctx.scale(1.0, 0.13)
    ctx.arc(0, 0, rx, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.40)
    ctx.fill()


# ---------------------------------------------------------------- khuôn mặt
def _eye(ctx, x, y, r, expr):
    ew, eh = 0.18 * r, 0.11 * r
    lw = max(1.0, r * 0.08)
    if expr == "smile":
        ctx.new_path()
        ctx.arc(x, y + 0.05 * r, ew, math.pi * 1.1, math.pi * 1.9)
        ctx.set_line_width(lw)
        ctx.set_source_rgba(*BROW, 1.0)
        ctx.stroke()
        return
    if expr in ("sad", "determined", "angry"):
        eh *= 0.65
    if expr in ("fear", "shout"):
        eh *= 1.25
    _poly(ctx, _ell(x, y, ew, eh, 14), (0.96, 0.93, 0.88), lw=max(0.7, r * 0.05))
    ir = min(ew, eh) * 0.75
    _circle(ctx, x + ew * 0.2, y + eh * 0.05, ir, (0.10, 0.06, 0.05), outline=False)
    _circle(ctx, x + ew * 0.2 + ir * 0.3, y - ir * 0.3, ir * 0.25, (1, 1, 1), outline=False)


def _brow(ctx, x, y, r, expr):
    ew = 0.27 * r
    lw = max(1.6, r * 0.14)
    if expr == "smile":
        ctx.move_to(x - ew, y + 0.04 * r)
        ctx.curve_to(x - ew * 0.3, y - 0.14 * r, x + ew * 0.3, y - 0.14 * r, x + ew, y - 0.02 * r)
        ctx.set_line_width(lw)
        ctx.set_source_rgba(*BROW, 1.0)
        ctx.stroke()
        return
    # giận: đuôi trong xuống mạnh; quyết tâm: hơi xuống; buồn: đuôi trong lên; sợ: nâng cao
    inner = {"angry": 0.7, "determined": 0.3, "sad": -0.5, "fear": -0.1, "shout": -0.14}.get(expr, 0.0) * r
    lift = -0.14 * r if expr in ("fear", "shout") else 0.0
    _seg(ctx, (x - ew, y + lift - inner * 0.25), (x + ew, y + lift + inner), lw, BROW, outline=False)


def _nose(ctx, cx, cy, r, cols):
    lw = max(1.0, r * 0.07)
    dark = shade(cols["skin"], 0.6)
    light = shade(cols["skin"], 1.15)
    # sống mũi: vệt sáng bên trái, bóng bên phải
    _seg(ctx, (cx + 0.46 * r, cy - 0.12 * r), (cx + 0.66 * r, cy + 0.12 * r), lw * 0.8, light, outline=False)
    _seg(ctx, (cx + 0.66 * r, cy + 0.12 * r), (cx + 0.84 * r, cy + 0.24 * r), lw * 1.2, dark, outline=False)
    _seg(ctx, (cx + 0.84 * r, cy + 0.24 * r), (cx + 0.6 * r, cy + 0.3 * r), lw, dark, outline=False)


def _mouth(ctx, mx, my, r, shape):
    lw = max(1.0, r * 0.07)
    if shape == "X":                              # m, b, p: môi ngậm
        ctx.move_to(mx - 0.3 * r, my)
        ctx.curve_to(mx - 0.1 * r, my + 0.08 * r, mx + 0.1 * r, my + 0.08 * r, mx + 0.3 * r, my)
        ctx.set_line_width(lw * 2.4)
        ctx.set_source_rgba(*LIP, 1.0)
        ctx.stroke()
    elif shape == "A":                            # a, ă, â: há rộng, lưỡi thấp
        _poly(ctx, _ell(mx, my, 0.24 * r, 0.30 * r), MOUTH_IN, lw=lw)
        _poly(ctx, _ell(mx, my + 0.15 * r, 0.14 * r, 0.10 * r), (0.70, 0.32, 0.28), outline=False)
        _poly(ctx, [(mx - 0.22 * r, my - 0.24 * r), (mx + 0.22 * r, my - 0.24 * r),
                    (mx + 0.22 * r, my - 0.12 * r), (mx - 0.22 * r, my - 0.12 * r)], TEETH, outline=False)
    elif shape == "E":                            # e, ê: môi hơi mở ngang
        _poly(ctx, _ell(mx, my, 0.32 * r, 0.15 * r), MOUTH_IN, lw=lw)
        _poly(ctx, [(mx - 0.26 * r, my - 0.13 * r), (mx + 0.26 * r, my - 0.13 * r),
                    (mx + 0.26 * r, my - 0.06 * r), (mx - 0.26 * r, my - 0.06 * r)], TEETH, outline=False)
    elif shape == "I":                            # i, y: cười nhẹ, răng trên thấy rõ
        _poly(ctx, [(mx - 0.34 * r, my - 0.04 * r), (mx + 0.34 * r, my - 0.04 * r),
                    (mx + 0.22 * r, my + 0.08 * r), (mx - 0.22 * r, my + 0.08 * r)], MOUTH_IN, lw=lw)
        _poly(ctx, [(mx - 0.3 * r, my - 0.04 * r), (mx + 0.3 * r, my - 0.04 * r),
                    (mx + 0.3 * r, my + 0.0 * r), (mx - 0.3 * r, my + 0.0 * r)], TEETH, outline=False)
    elif shape == "O":                            # o, ô, ơ: tròn lớn
        _poly(ctx, _ell(mx, my, 0.20 * r, 0.24 * r), MOUTH_IN, lw=lw)
        _poly(ctx, _ell(mx, my + 0.12 * r, 0.12 * r, 0.07 * r), (0.62, 0.30, 0.26), outline=False)
    elif shape == "U":                            # u, ư: môi chu nhô ra
        _poly(ctx, _ell(mx + 0.04 * r, my, 0.15 * r, 0.12 * r), LIP, lw=lw)
        _poly(ctx, _ell(mx + 0.04 * r, my, 0.06 * r, 0.05 * r), MOUTH_IN, outline=False)
    elif shape == "F":                            # ph, v: răng trên cắn môi dưới
        _poly(ctx, [(mx - 0.2 * r, my - 0.1 * r), (mx + 0.18 * r, my - 0.1 * r),
                    (mx + 0.18 * r, my + 0.0 * r), (mx - 0.2 * r, my + 0.0 * r)], TEETH, lw=lw * 0.9)
        _poly(ctx, _ell(mx, my + 0.12 * r, 0.24 * r, 0.09 * r), LIP, lw=lw)


def _face(ctx, cx, cy, r, expr, mouth, cols):
    lw = max(1.0, r * 0.07)
    # đường hàm: một nét bóng dưới má, tách má khỏi cằm
    _seg(ctx, (cx - 0.2 * r, cy + 0.85 * r), (cx + 0.5 * r, cy + 0.9 * r), lw * 0.8,
         shade(cols["skin"], 0.7), outline=False)
    _circ_l(ctx, cx - 0.95 * r, cy + 0.08 * r, 0.22 * r, cols["skin"], lw=max(1, lw * 0.6))
    for ex in (cx + 0.22 * r, cx + 0.6 * r):
        ey = cy - 0.14 * r
        _brow(ctx, ex, ey - 0.42 * r, r, expr)
        _eye(ctx, ex, ey, r, expr)
    _nose(ctx, cx, cy, r, cols)
    if expr in ("smile", "angry", "shout"):
        _seg(ctx, (cx + 0.4 * r, cy + 0.24 * r), (cx + 0.44 * r, cy + 0.42 * r), lw * 0.7,
             shade(cols["skin"], 0.72), outline=False)
    mx, my = cx + 0.5 * r, cy + 0.58 * r
    # ria mép
    _poly(ctx, [(mx - 0.26 * r, my - 0.2 * r), (mx + 0.28 * r, my - 0.2 * r), (mx + 0.3 * r, my - 0.06 * r),
                (mx, my - 0.1 * r), (mx - 0.26 * r, my - 0.04 * r)], BROW, outline=False)
    _poly(ctx, [(cx + 0.32 * r, cy + 0.72 * r), (cx + 0.6 * r, cy + 0.7 * r), (cx + 0.64 * r, cy + 0.94 * r),
                (cx + 0.46 * r, cy + 1.02 * r)], BROW, outline=False)
    _mouth(ctx, mx, my, r, mouth)


def _wrap(ctx, cx, cy, r, cols):
    """Khăn đỏ bó trán, đuôi bay về sau, búi tóc đen ló ra sau khăn."""
    _circle(ctx, cx - 0.75 * r, cy - 0.85 * r, 0.42 * r, HAIR, outline=False)
    band = [(cx + 1.05 * r * math.cos(t), cy + 1.05 * r * math.sin(t))
            for t in [math.pi + i * math.pi / 10 for i in range(11)]]
    _poly_l(ctx, band[:6] + [(cx + 0.9 * r, cy - 0.45 * r), (cx - 0.6 * r, cy - 0.5 * r)],
            cols["flag"], lw=2.0, k=max(1.0, r * 0.1))
    tail = [(cx - 0.9 * r, cy - 0.5 * r), (cx - 1.7 * r, cy - 0.45 * r), (cx - 2.1 * r, cy + 0.2 * r),
            (cx - 1.6 * r, cy - 0.02 * r), (cx - 1.1 * r, cy - 0.2 * r)]
    _poly_l(ctx, tail, cols["flag"], lw=1.8, k=max(1.0, r * 0.1))
    _seg(ctx, (cx - 0.9 * r, cy - 0.62 * r), (cx + 0.9 * r, cy - 0.62 * r), max(1.2, r * 0.1), cols["gold"], outline=False)


def _head(ctx, cx, cy, r, expr, mouth, cols):
    _circ_l(ctx, cx, cy, r, cols["skin"], lw=max(1.2, r * 0.08), k=max(1.2, r * 0.14))
    _wrap(ctx, cx, cy, r, cols)
    _face(ctx, cx, cy, r, expr, mouth, cols)


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    c = math.cos(TAU * ph)
    p = dict(lean=0.0, bob=0.0, lf=(0.0, 4.0), lb=(0.0, 4.0), af=(12.0, 25.0), ab=(28.0, 45.0), rot=0.0)
    if anim == "idle":
        p["bob"] = 0.8 * s
        p["af"] = (14, 30)
        p["ab"] = (32, 52)
    elif anim in ("walk", "run"):
        amp = 26 if anim == "walk" else 40
        lift = 18 if anim == "walk" else 32
        p["lf"] = (amp * s, 8 + lift * max(0.0, -c))
        p["lb"] = (-amp * s, 8 + lift * max(0.0, c))
        p["bob"] = 3.0 * abs(s) * (1.5 if anim == "run" else 1.0)
        p["lean"] = 5 if anim == "walk" else 12
        p["af"] = (10 - 22 * s, 50)
        p["ab"] = (30 + 22 * s, 45)
    elif anim == "attack":
        # dồn lực: chân trước co, nhún; vung đao ra sau rồi chém xuống mượt
        if ph < 0.35:
            k = ph / 0.35
            p["af"] = (40 + 110 * k, 30 + 10 * k)
            p["lean"] = -4 * k
            p["lb"] = (-20 - 6 * k, 6)
            p["lf"] = (24, 12 + 4 * k)
        elif ph < 0.6:
            k = (ph - 0.35) / 0.25
            k2 = k * k
            p["af"] = (150 - 130 * k2, 40 - 30 * k)
            p["lean"] = -4 + 18 * k
            p["lb"] = (-26 + 4 * k, 6)
            p["lf"] = (24 - 4 * k, 16)
        else:
            k = (ph - 0.6) / 0.4
            p["af"] = (20 - 12 * k, 10 * (1 - k))
            p["lean"] = 14 * (1 - k)
            p["lb"] = (-22 + 22 * k, 6)
            p["lf"] = (20, 12)
        p["bob"] = 2.0 * math.sin(math.pi * min(1.0, ph / 0.6))
        p["ab"] = (40, 60)
    elif anim == "die":
        p["rot"] = -95 * min(1.0, ph * 1.3)
        p["af"] = (60 + 60 * ph, 30)
        p["ab"] = (80, 20)
        p["lf"] = (20 * ph, 20)
        p["lb"] = (-10, 10)
    elif anim == "dead":
        p["rot"] = -95
        p["af"] = (120, 30)
        p["ab"] = (90, 10)
        p["lf"] = (20, 20)
        p["lb"] = (-10, 10)
    return p


def _sword(ctx, hand, ang, cols):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    base = (hand[0] + d[0] * 8, hand[1] + d[1] * 8)
    tip = (hand[0] + d[0] * 66, hand[1] + d[1] * 66)
    _seg(ctx, (hand[0] - d[0] * 6, hand[1] - d[1] * 6), base, 3, (0.35, 0.22, 0.12))
    _seg(ctx, (base[0] + n[0] * 9, base[1] + n[1] * 9), (base[0] - n[0] * 9, base[1] - n[1] * 9), 3.2, cols["gold"])
    mid = (base[0] + d[0] * 30 + n[0] * 2, base[1] + d[1] * 30 + n[1] * 2)
    pts = [(base[0] + n[0] * 3.5, base[1] + n[1] * 3.5), (mid[0] + n[0] * 5, mid[1] + n[1] * 5),
           tip, (mid[0] - n[0] * 2.5, mid[1] - n[1] * 2.5), (base[0] - n[0] * 3.5, base[1] - n[1] * 3.5)]
    _poly_l(ctx, pts, IRON, lw=1.4, k=1.5)


def _flag(ctx, base_x, ph, cols):
    """Cờ đỏ viền vàng, biểu tượng bằng nét (không font, không chữ Latin)."""
    top = (base_x, -175.0)
    _seg(ctx, (base_x, 0.0), top, 3.5, (0.35, 0.22, 0.12))
    w = math.sin(TAU * ph) * 5
    pts = [top, (top[0] - 30, top[1] + 8 + w), (top[0] - 60, top[1] - w),
           (top[0] - 60, top[1] + 52 - w), (top[0] - 30, top[1] + 44 + w), (top[0], top[1] + 50)]
    _poly(ctx, pts, cols["flag"], lw=1.5)
    cx, cy = top[0] - 30, top[1] + 26 + w * 0.3
    _circle(ctx, cx, cy, 10, cols["gold"], outline=False)
    _seg(ctx, (cx - 6, cy - 6), (cx + 6, cy - 6), 2, cols["flag"], outline=False)
    _seg(ctx, (cx, cy - 8), (cx, cy + 8), 2, cols["flag"], outline=False)
    _seg(ctx, (cx - 6, cy + 6), (cx + 6, cy + 6), 2, cols["flag"], outline=False)


def _full(ctx, anim, ph, expr, mouth, cols):
    p = _pose(anim, ph)
    _shadow_ground(ctx, 60 if anim not in ("dead", "die") else 95)
    if anim not in ("dead", "die"):
        _flag(ctx, -95, ph, cols)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0.0, -50.0 - p["bob"])
    L = p["lean"]
    sh = _pt(hip, 180 + L, 30)
    hd = _pt(sh, 180 + L * 0.6, 13)
    n = (math.cos(math.radians(L)), math.sin(math.radians(L)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 10, col)
        _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.08, 0.06, 0.05), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col)
        _seg(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, cols["skin"], lw=1)
        return h, a[0] + a[1]

    leg(p["lb"], shade(PANTS, 0.8))
    hB, aB = arm(p["ab"], shade(cols["cloth"], 0.7))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly_l(ctx, torso, cols["cloth"], lw=2.0, k=2.5)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 11 * n[0] - 4 * n[1], mid[1] - 11 * n[1] + 4 * n[0]),
            (mid[0] + 11 * n[0] - 4 * n[1], mid[1] + 11 * n[1] + 4 * n[0]),
            (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _poly_l(ctx, vest, cols["armor"], lw=1.6, k=2.5)
    for i in (1, 2):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1.2, cols["gold"], outline=False)
    # vai giáp: dải elip dẹt, đặt đối xứng hai bên vai theo hướng thân
    for sx in (-1, 1):
        cx = sh[0] + sx * 4.5 * n[1] + n[0] * 0.0 - sx * 2
        cy = sh[1] - 3 + sx * 0.0
        _poly_l(ctx, _ell(cx, cy, 7.5, 5.0, 14), cols["armor"], lw=1.3, k=1.8)
        _seg(ctx, (cx - 5, cy - 2), (cx + 5, cy - 2), 1.2, cols["gold"], outline=False)
    _seg(ctx, (vest[3][0], vest[3][1] + 1), (vest[2][0], vest[2][1] + 1), 1.8, cols["gold"], outline=False)
    _poly_l(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                  (hip[0] - 15, hip[1] + 16)], cols["armor"], lw=1.5, k=2.5)
    _seg(ctx, (hip[0] - 13, hip[1] + 13), (hip[0] + 14, hip[1] + 13), 2.5, cols["gold"], outline=False)
    leg(p["lf"], PANTS)
    _head(ctx, hd[0], hd[1], 9.5, expr, mouth, cols)
    hF, aF = arm(p["af"], cols["cloth"])
    _sword(ctx, hF, aF, cols)
    ctx.restore()


def _bust(ctx, anim, ph, expr, mouth, cols):
    bob = 1.5 * math.sin(TAU * ph) if anim != "dead" else 0.0
    ctx.save()
    ctx.translate(0, bob)
    _poly_l(ctx, [(-40, -28), (40, -28), (58, 130), (-58, 130)], cols["cloth"], lw=2.5, k=4)
    _poly_l(ctx, [(-44, -26), (44, -26), (50, 118), (-50, 118)], cols["armor"], lw=2.5, k=5)
    # vai giáp: elip dẹt nằm sát thân
    _poly_l(ctx, _ell(-44, -18, 15, 19, 16), cols["armor"], lw=2.5, k=3)
    _poly_l(ctx, _ell(44, -18, 15, 19, 16), cols["armor"], lw=2.5, k=3)
    for x in (-22, 0, 22):
        _seg(ctx, (x, -20), (x * 1.1, 110), 2, cols["gold"], outline=False)
    _seg(ctx, (-48, 30), (48, 30), 3, cols["gold"], outline=False)
    _seg(ctx, (-50, 80), (50, 80), 3, cols["gold"], outline=False)
    _poly_l(ctx, [(-16, -30), (16, -30), (14, -46), (-14, -46)], cols["skin"], lw=2, k=2)
    _poly(ctx, [(-16, -30), (16, -30), (16, -36), (-16, -36)], shade(cols["skin"], 0.6), outline=False)
    _head(ctx, 0, -62, 32, expr, mouth, cols)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view='full': toàn thân (gốc chạm đất). view='bust': nửa người (gốc giữa ngực).
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    kit = kit or {}
    cols = _cols(kit)
    if expr not in EXPRS:
        expr = "neutral"
    if mouth not in MOUTHS:
        mouth = "X"
    ph = float(ph) % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, anim, ph, expr, mouth, cols)
    else:
        _full(ctx, anim, ph, expr, mouth, cols)
    ctx.restore()
