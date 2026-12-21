# -*- coding: utf-8 -*-
"""NV109 - A Truật, tướng trẻ Mông Cổ (P21, P22). Cutout 2D bằng cairo.
Gốc full: điểm chạm đất; bust: giữa ngực. Ánh sáng chính từ trên-trái."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        pose, _weapon)

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

META = {"id": "NV109", "ten": "A Truật", "height": 1.0}
TAU = math.tau
HAIR = (0.07, 0.05, 0.04)
HAIR_HI = (0.22, 0.17, 0.13)
FUR = (0.42, 0.30, 0.20)
EYE_WHITE = (0.95, 0.93, 0.89)
LIP = (0.55, 0.28, 0.24)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path_poly(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _lit_fn(ctx, build, base, dark, off=(-2.5, -2.0), lw=2.0, rim=None):
    """Nền tối; vùng sáng dịch về nguồn sáng trên-trái; rim sáng ở cạnh phải-dưới."""
    ctx.save()
    ctx.new_path(); build(ctx); ctx.clip()
    _c(ctx, dark); ctx.paint()
    ctx.save()
    ctx.translate(*off)
    ctx.new_path(); build(ctx); _c(ctx, base); ctx.fill()
    ctx.restore()
    if rim is not None:
        ctx.save()
        ctx.translate(-off[0] * 2.4, -off[1] * 2.4)
        ctx.new_path(); build(ctx)
        ctx.set_line_width(lw * 2.2); _c(ctx, rim); ctx.stroke()
        ctx.restore()
    ctx.restore()
    ctx.new_path(); build(ctx)
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _lit_poly(ctx, pts, base, dark, off=(-2.5, -2.0), lw=2.0, rim=None):
    _lit_fn(ctx, lambda c: _path_poly(c, pts), base, dark, off, lw, rim)


def _lit_circle(ctx, x, y, r, base, dark, off=(-1.5, -1.5), lw=1.8, rim=None):
    _lit_fn(ctx, lambda c: c.arc(x, y, r, 0, TAU), base, dark, off, lw, rim)


def _ell(cx, cy, rx, ry, n=18):
    return [(cx + rx * math.cos(TAU * i / n), cy + ry * math.sin(TAU * i / n)) for i in range(n)]


# ---------------------------------------------------------------- mũ lông Mông Cổ
def _fur_hat(ctx, x, y, R):
    """Mũ lông gọn: vòm tròn, một túm lông đỉnh, tai che ngắn hai bên."""
    light = shade(FUR, 1.25)
    for side in (-1, 1):
        _lit_poly(ctx, [(x + side * 0.62 * R, y - 0.42 * R), (x + side * 1.00 * R, y - 0.25 * R),
                        (x + side * 1.08 * R, y + 0.34 * R), (x + side * 0.70 * R, y + 0.16 * R)],
                  FUR, shade(FUR, 0.55), off=(-0.3, -0.3), lw=max(1.3, 0.07 * R))

    def dome(c):
        c.move_to(x - 0.72 * R, y - 0.48 * R)
        c.curve_to(x - 0.82 * R, y - 1.10 * R, x - 0.42 * R, y - 1.36 * R, x, y - 1.34 * R)
        c.curve_to(x + 0.42 * R, y - 1.36 * R, x + 0.82 * R, y - 1.10 * R, x + 0.72 * R, y - 0.48 * R)
        c.close_path()
    _lit_fn(ctx, dome, FUR, shade(FUR, 0.55), off=(-0.5, -0.5), lw=max(1.4, 0.08 * R), rim=shade(FUR, 1.4))
    for dx in (-0.16, 0.16):
        _seg(ctx, (x + dx * R * 0.5, y - 1.30 * R), (x + dx * R, y - 1.58 * R), 0.20 * R, light)
    _lit_poly(ctx, [(x - 0.80 * R, y - 0.76 * R), (x + 0.80 * R, y - 0.76 * R),
                    (x + 0.78 * R, y - 0.50 * R), (x - 0.78 * R, y - 0.50 * R)],
              shade(FUR, 0.95), shade(FUR, 0.5), off=(-0.6, -0.6), lw=max(1.4, 0.09 * R))


# ---------------------------------------------------------------- khuôn mặt
EXPR_BROW = {"angry": 0.16, "determined": 0.08, "sad": -0.18, "fear": -0.18, "shout": -0.12}
EXPR_ARCH = {"shout": -0.08, "fear": -0.09, "angry": 0.03, "determined": 0.0, "sad": -0.06}
EXPR_OPEN = {"angry": 0.75, "determined": 0.90, "sad": 0.80, "fear": 1.45, "shout": 1.35, "smile": 0.60}
EXPR_CORNER = {"smile": 0.12, "sad": -0.22, "angry": -0.06, "determined": -0.02, "fear": -0.02}
VISEME = {"X": (0.24, 0.0), "A": (0.22, 0.46), "E": (0.28, 0.24), "I": (0.34, 0.08),
          "O": (0.15, 0.34), "U": (0.11, 0.24), "F": (0.24, 0.12)}


def _face(ctx, cx, cy, R, expr="neutral", mouth="X", t=0.0):
    def P(x, y):
        return (cx + x * R, cy + y * R)
    lw = max(1.0, 0.07 * R)
    dark = (0.12, 0.08, 0.06)
    inner = EXPR_BROW.get(expr, 0.0)
    arch = EXPR_ARCH.get(expr, 0.0)
    _circle(ctx, *P(-0.92, 0.05), 0.22 * R, shade((0.78, 0.62, 0.45), 0.95), lw=lw * 0.9)
    ctx.set_line_cap(1)
    for a, b in (((-0.46, -0.40 + arch), (-0.08, -0.46 + inner)),
                 ((0.10, -0.46 + inner), (0.50, -0.40 + arch))):
        ctx.move_to(*P(*a)); ctx.line_to(*P(*b))
        ctx.set_line_width(lw * 2.0); _c(ctx, dark); ctx.stroke()
    op = EXPR_OPEN.get(expr, 0.95)
    for ex, ey in ((-0.20, -0.06), (0.26, -0.06)):
        hh = 0.15 * op
        l = P(ex - 0.22, ey + 0.01); r = P(ex + 0.22, ey - 0.01)
        ctx.move_to(*l)
        ctx.curve_to(*P(ex - 0.08, ey - hh * 1.6), *P(ex + 0.08, ey - hh * 1.6), *r)
        ctx.curve_to(*P(ex + 0.08, ey + hh * 1.4), *P(ex - 0.08, ey + hh * 1.4), *l)
        _c(ctx, EYE_WHITE); ctx.fill_preserve()
        ctx.set_line_width(lw * 0.9); _c(ctx, OUTLINE); ctx.stroke()
        pr = 0.085 if expr in ("fear", "shout") else 0.100
        _circle(ctx, *P(ex + 0.03, ey + 0.005), pr * R, (0.06, 0.04, 0.03), outline=False)
        _circle(ctx, *P(ex + 0.06, ey - 0.02), 0.030 * R, (1, 1, 1), outline=False)
        ctx.move_to(*P(ex - 0.22, ey - 0.02 * op))
        ctx.curve_to(*P(ex - 0.08, ey - hh * 1.9), *P(ex + 0.08, ey - hh * 1.9), *P(ex + 0.22, ey - 0.04))
        ctx.set_line_width(lw * (2.4 if expr in ("angry", "determined") else 1.6)); _c(ctx, dark); ctx.stroke()
    ctx.move_to(*P(0.36, -0.02)); ctx.line_to(*P(0.58, 0.14)); ctx.line_to(*P(0.44, 0.20))
    ctx.set_line_width(lw * 1.1); _c(ctx, shade(dark, 1.4)); ctx.stroke()
    _seg(ctx, P(0.20, 0.30), P(0.46, 0.31), lw * 0.9, HAIR, outline=False)
    mx, my = 0.28, 0.44
    c = EXPR_CORNER.get(expr, 0.0)
    w, h = VISEME.get(mouth, VISEME["X"])
    w = max(w, 0.18)
    if expr == "shout":
        w, h = max(w, 0.22), max(h, 0.40)
    if expr == "fear":
        my += 0.012 * math.sin(TAU * t * 4)
    if h == 0.0:
        ctx.move_to(*P(mx - w, my - c))
        ctx.curve_to(*P(mx - w * 0.4, my + 0.03), *P(mx + w * 0.4, my + 0.03), *P(mx + w, my - c))
        ctx.set_line_width(lw * 2.2); _c(ctx, LIP if expr != "angry" else dark); ctx.stroke()
    elif mouth == "F":
        _poly(ctx, [P(mx - w * 0.8, my - 0.12 - c * 0.5), P(mx + w * 0.8, my - 0.12 - c * 0.5),
                    P(mx + w * 0.8, my - 0.01), P(mx - w * 0.8, my - 0.01)], (0.97, 0.96, 0.92), lw=lw * 0.8)
        _poly(ctx, _ell(*P(mx, my + 0.05), w * R, 0.10 * R, 14), LIP, lw=lw * 0.9)
    elif mouth == "U":
        _poly(ctx, _ell(*P(mx, my), w * R, h * R * 0.6, 14), (0.22, 0.09, 0.08), lw=lw * 1.5)
        _circle(ctx, *P(mx, my - h * R * 0.35), w * R * 0.55, LIP, outline=False)
    elif mouth == "O":
        _poly(ctx, _ell(*P(mx, my), w * R, h * R * 0.55, 16), (0.22, 0.08, 0.08), lw=lw * 1.4)
    else:
        _poly(ctx, _ell(*P(mx, my - c * 0.3), w * R, max(h, 0.06) * R * 0.5, 16), (0.28, 0.09, 0.08), lw=lw * 1.2)
        if mouth in ("E", "I") or h >= 0.2:
            _seg(ctx, P(mx - w * 0.7, my - h * 0.32), P(mx + w * 0.7, my - h * 0.32), lw * 1.5,
                 (0.95, 0.93, 0.88), outline=False)
        if mouth == "A":
            _circle(ctx, *P(mx, my + h * 0.28), 0.10 * R, (0.70, 0.30, 0.28), outline=False)


def _braid(ctx, pts, rad=(4.4, 3.2)):
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        t = i / max(1, n - 1)
        r = rad[0] * (1 - t) + rad[1] * t
        _circle(ctx, x, y, r, HAIR_HI if i % 2 == 0 else HAIR, lw=1.0)
    _circle(ctx, pts[-1][0], pts[-1][1] + 2, 2.6, (0.42, 0.30, 0.14), lw=1.0)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, K, anim, ph, expr, mouth):
    cloth = hex2rgb(K.get("mau_ao", "#1F3A5F"))
    armor = hex2rgb(K.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(K.get("mau_vien", "#90CAF9"))
    skin = hex2rgb(K.get("mau_da", "#C9A27A"))
    pants = shade(cloth, 0.7)
    p = pose(anim, ph, "bow")
    lying = bool(p["rot"])
    ctx.save()
    if lying:
        k = min(1.0, abs(p["rot"]) / 95.0)
        # bóng nằm ngang dưới thân
        ctx.save(); ctx.translate(-4, 1); ctx.scale(1, 0.14); ctx.arc(0, 0, 70, 0, TAU); ctx.restore()
        _c(ctx, (0, 0, 0), 0.30 * k); ctx.fill()
        p["bob"] = 0
        # xoay quanh hông, rồi hạ hông xuống sát đất theo mức xoay
        ctx.translate(0, 41 * k + 0)
        ctx.translate(0, -50); ctx.rotate(math.radians(p["rot"])); ctx.translate(0, 50)
    else:
        ctx.save(); ctx.translate(0, 0.5); ctx.scale(1, 0.15); ctx.arc(0, 0, 60, 0, TAU); ctx.restore()
        _c(ctx, (0, 0, 0), 0.32); ctx.fill()
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    hx, hy = head

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col); _seg(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], shade(cloth, 0.75))
    leg(p["legB"], shade(pants, 0.8))
    if not lying:
        _lit_poly(ctx, [(sh[0] - 3, sh[1] - 2), (sh[0] + 4, sh[1]), (hip[0] - 14, hip[1] + 38),
                        (hip[0] - 36, hip[1] + 30)], shade(cloth, 0.8), shade(cloth, 0.55), lw=1.6)
    _braid(ctx, [(hx - 4, hy - 3), (hx - 8, hy + 3), (hx - 10, hy + 9), (hx - 11, hy + 15), (hx - 12, hy + 21)],
           (3.6, 2.6))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _lit_poly(ctx, torso, cloth, shade(cloth, 0.55), off=(-2.5, 0), lw=2, rim=shade(cloth, 1.45))
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _lit_poly(ctx, vest, armor, shade(armor, 0.5), off=(-2, -1), lw=1.5)
    for i in range(1, 3):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(armor, 0.55), outline=False)
    _seg(ctx, (sh[0] - 6 * n[0], sh[1] - 6 * n[1] + 1), (sh[0] + 7 * n[0], sh[1] + 7 * n[1] + 1), 4, FUR)
    _lit_poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2),
                    (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.92), shade(cloth, 0.6), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)
    leg(p["legF"], pants)
    _lit_circle(ctx, hx, hy, 9.5, skin, shade(skin, 0.6), off=(-1.5, -1.5), rim=shade(skin, 1.12))
    _face(ctx, hx, hy, 9.5, expr, mouth, ph)
    _fur_hat(ctx, hx, hy, 9.5)
    hF, aF = arm(p["armF"], cloth)
    if not lying:
        _weapon_if(ctx, "bow", hF, aF, K)
    ctx.restore()
    if lying:
        # cung rơi bên cạnh người, nằm trên đất
        ctx.save(); ctx.translate(52, -2); ctx.scale(1, 0.35)
        ctx.arc(0, 0, 22, 0.4, TAU - 0.4)
        ctx.set_line_width(5); _c(ctx, OUTLINE); ctx.stroke_preserve()
        ctx.set_line_width(3); _c(ctx, (0.45, 0.30, 0.15)); ctx.stroke(); ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, K, ph, expr, mouth):
    cloth = hex2rgb(K.get("mau_ao", "#1F3A5F"))
    armor = hex2rgb(K.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(K.get("mau_vien", "#90CAF9"))
    skin = hex2rgb(K.get("mau_da", "#C9A27A"))
    R = 32.0
    hx, hy = 0.0, -42.0
    _poly(ctx, _ell(4, 50, 66, 6, 16), (0.0, 0.0, 0.0), outline=False)
    # thân nhỏ, vai dốc
    body = [(-60, 50), (-56, 20), (-42, 6), (-22, -2), (-12, -6), (12, -6), (22, -2), (42, 6), (56, 20), (60, 50)]
    _lit_poly(ctx, body, cloth, shade(cloth, 0.5), off=(-4, -3), lw=2.4, rim=shade(cloth, 1.5))
    # cổ + bóng cằm
    _lit_poly(ctx, [(-12, -22), (12, -22), (13, -2), (-13, -2)], skin, shade(skin, 0.5),
              off=(-2, 0), lw=1.6, rim=shade(skin, 1.15))
    _poly(ctx, [(-12, -22), (14, -22), (14, -12), (-12, -8)], shade(skin, 0.45), outline=False)
    # giáp ngực gọn
    _lit_poly(ctx, [(-28, 50), (28, 50), (24, 18), (-24, 18)], armor, shade(armor, 0.5), off=(-3, -2), lw=2)
    _seg(ctx, (0, 20), (0, 48), 1.4, shade(armor, 0.55), outline=False)
    _seg(ctx, (-24, 28), (24, 34), 2.5, shade(trim, 0.6), outline=False)
    # viền lông cổ áo thấp, nằm dưới cằm
    for i in range(7):
        bx = -24 + i * 8
        _seg(ctx, (bx, 4), (bx + (i % 2) * 2 - 1, 14 + (i % 3) * 2), 7, FUR if i % 2 else shade(FUR, 0.8))
    # bím tóc rũ ngoài đầu, bên trái
    _braid(ctx, [(-31, -26), (-37, -12), (-41, 2), (-43, 16), (-44, 28)], (4.6, 3.4))
    _lit_circle(ctx, hx, hy, R, skin, shade(skin, 0.6), off=(-4, -4), lw=2.2, rim=shade(skin, 1.12))
    _face(ctx, hx, hy, R, expr, mouth, ph)
    _fur_hat(ctx, hx, hy, R)


def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view=full: toàn thân, gốc chạm đất, 100 đơn vị = 1,8 m.
    view=bust: cận cảnh, gốc giữa ngực, đầu cao ~64 đơn vị."""
    K = kit or {}
    if view == "bust":
        _bust(ctx, K, ph, expr, mouth)
    else:
        _full(ctx, K, anim, ph, expr, mouth)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
