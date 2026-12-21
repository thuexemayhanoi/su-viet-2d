# -*- coding: utf-8 -*-
"""NV141 - Lê Ngân, Tướng Lam Sơn (năm 1425). Vẽ cutout 2D bằng cairo.

view="full": gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị.
Nguồn sáng: phía trên-trái (buổi sớm), mặt tối ở phía phải.
Chỉ dùng math, cairo và engine.rig (tiện ích + tư thế)."""
import math
from engine.rig import (pose, _seg, _poly, _circle, _pt, _helmet, _weapon,
                        hex2rgb, shade, mix)

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

META = {"id": "NV141", "ten": "Lê Ngân", "height": 1.0}

TAU = math.tau
EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")
VISEMES = ("X", "A", "E", "I", "O", "U", "F")
HOUSE = hex2rgb("#186A3B")
INK = (0.10, 0.07, 0.05)
BROW = (0.10, 0.07, 0.05)
MOUTH_IN = (0.30, 0.07, 0.06)
TEETH = (0.97, 0.95, 0.88)
LIPS = (0.62, 0.30, 0.24)
BEARD = (0.12, 0.09, 0.07)

BROW_SET = {
    "neutral": (0.0, 0.0), "angry": (-1.2, 1.3), "determined": (0.0, 0.7),
    "sad": (0.9, -1.2), "shout": (-1.3, -1.0), "smile": (-0.4, -0.4),
    "fear": (-1.3, -1.8),
}
MOUTH_CORNER = {"smile": -0.9, "sad": 0.9, "angry": 0.6, "determined": 0.3,
                "fear": 0.0, "shout": 0.2, "neutral": 0.0}
DEFAULT_KIT = {"mu": "conical_bronze", "khien": "none", "mau_ao": "#1B5E20",
               "mau_giap": "#5D4037", "mau_vien": "#FFD54F", "mau_da": "#B07A4F",
               "mau_co": "#1B5E20"}


def _k(kit, key):
    return hex2rgb(kit.get(key, DEFAULT_KIT[key]))


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, a=1.0, line=0.0):
    ctx.save()
    ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    if line:
        ctx.fill_preserve(); ctx.set_line_width(line); _c(ctx, INK); ctx.stroke()
    else:
        ctx.fill()


def _shade_poly(ctx, pts, a=0.22):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, (0.05, 0.03, 0.02), a); ctx.fill()


def _limb(ctx, p, q, w, col):
    _seg(ctx, p, q, w, shade(col, 0.70))
    _seg(ctx, (p[0] - 1.0, p[1] - 0.5), (q[0] - 1.0, q[1] - 0.5), w * 0.55, col, outline=False)


def _ground(ctx, x, y, rx, ry):
    _ell(ctx, x + 8, y + 1.5, rx, ry, (0.05, 0.04, 0.03), 0.35)


def _eye(ctx, x, y, r, closed, smile=False):
    if smile:                                   # mắt cười ^
        ctx.set_line_cap(1); ctx.set_line_width(0.9); _c(ctx, INK)
        ctx.move_to(x - 1.5, y + 0.5); ctx.curve_to(x - 0.8, y - 1.0, x + 0.8, y - 1.0, x + 1.5, y + 0.5)
        ctx.stroke(); return
    if closed:
        ctx.set_line_cap(1); ctx.set_line_width(0.9); _c(ctx, INK)
        ctx.move_to(x - 1.5, y); ctx.line_to(x + 1.5, y + 0.4); ctx.stroke(); return
    _ell(ctx, x, y, r * 1.35, r * 1.2, (0.98, 0.96, 0.9), 1.0, 0.45)   # tròng trắng
    _circle(ctx, x + 0.45, y + 0.05, r * 0.72, INK, outline=False)       # nhãn cầu nhìn sang phải
    _circle(ctx, x + 0.8, y - 0.35, 0.28, (1, 1, 1), outline=False)


def _oval(ctx, rx, ry, fill):
    _ell(ctx, 0, 0, rx, ry, fill, 1.0, 0.4)


def _mouth(ctx, vis, expr):
    c = MOUTH_CORNER.get(expr, 0.0)
    sz = 1.25 if expr == "shout" else (0.9 if expr == "fear" else 1.0)
    ctx.save()
    ctx.translate(5.6, 5.6); ctx.scale(1.3, 1.3)
    if vis == "X":
        ctx.set_line_cap(1); ctx.set_line_width(0.8); _c(ctx, MOUTH_IN)
        ctx.move_to(-2.0, c); ctx.curve_to(-0.8, -c * 0.8 + 0.2, 0.8, -c * 0.8 + 0.2, 2.0, c); ctx.stroke()
        if expr == "shout":
            _oval(ctx, 1.8, 1.4, MOUTH_IN)
    elif vis == "A":
        _oval(ctx, 1.7, 2.3 * sz, MOUTH_IN)
        _ell(ctx, 0, 1.2 * sz, 1.0, 0.7, (0.80, 0.36, 0.32))
        _poly(ctx, [(-1.4, -1.9 * sz), (1.4, -1.9 * sz), (1.2, -1.2 * sz), (-1.2, -1.2 * sz)], TEETH, outline=False)
    elif vis == "E":
        _oval(ctx, 2.4, 1.2 * sz, MOUTH_IN)
        _poly(ctx, [(-2.0, -0.9), (2.0, -0.9), (1.8, -0.3), (-1.8, -0.3)], TEETH, outline=False)
    elif vis == "I":
        _oval(ctx, 2.7, 0.65 * sz, MOUTH_IN)
        _poly(ctx, [(-2.4, -0.5), (2.4, -0.5), (2.4, 0.05), (-2.4, 0.05)], TEETH, outline=False)
    elif vis == "O":
        _oval(ctx, 1.4, 1.7 * sz, MOUTH_IN)
        ctx.arc(0, 0, 1.9, 0, TAU); ctx.set_line_width(0.5); _c(ctx, LIPS); ctx.stroke()
    elif vis == "U":
        _ell(ctx, 0, 0, 1.4, 1.3, LIPS, 1.0, 0.4)
        _ell(ctx, 0, 0, 0.6, 0.55 * sz, MOUTH_IN)
    elif vis == "F":
        _ell(ctx, 0, 0.2, 2.2, 0.9, LIPS, 1.0, 0.4)
        _poly(ctx, [(-1.8, -1.1), (1.8, -1.1), (1.7, -0.1), (-1.7, -0.1)], TEETH, outline=False)
    ctx.restore()


def _face(ctx, kit, expr, mouth, anim):
    """Mắt, mày, mũi, râu, miệng trong hệ tọa độ đầu (R = 10)."""
    skin = _k(kit, "mau_da")
    dark = shade(skin, 0.6)
    closed = anim in ("dead",)
    ey = 1.4
    r = 1.6 if expr in ("shout", "fear") else 1.25
    if expr == "determined":
        r = 1.0
    # má hồng
    _ell(ctx, 3.6, 4.2, 2.2, 1.3, (0.80, 0.38, 0.30), 0.30)
    for ex in (3.0, 6.6):
        _eye(ctx, ex, ey, r, closed, smile=(expr == "smile" and not closed))
    if expr == "determined":
        for ex in (3.0, 6.6):
            _seg(ctx, (ex - 1.8, ey - 0.9), (ex + 1.8, ey - 0.7), 0.8, INK, outline=False)
    # lông mày dày
    bo, bi = BROW_SET.get(expr, (0.0, 0.0))
    by = -1.5
    _seg(ctx, (1.2, by + bo), (4.4, by + bi), 1.5, BROW, outline=False)
    _seg(ctx, (5.4, by + bi), (8.4, by + bo), 1.5, BROW, outline=False)
    if expr == "angry":
        _seg(ctx, (4.6, -0.3), (5.0, 1.0), 0.5, dark, outline=False)
    if expr == "fear":                           # giọt mồ hôi
        _ell(ctx, -3.2, 2.0, 0.8, 1.2, (0.7, 0.88, 0.98), 0.95, 0.3)
    if expr == "sad":
        _ell(ctx, 7.0, 4.0, 0.6, 1.0, (0.7, 0.88, 0.98), 0.9)
    # mũi
    ctx.set_line_cap(1); ctx.set_line_width(0.8); _c(ctx, dark)
    ctx.move_to(7.2, 1.8); ctx.curve_to(8.6, 3.4, 9.0, 3.6, 7.6, 4.0); ctx.stroke()
    # râu: ria trên, chòm cằm, tóc mai (không che miệng)
    _poly(ctx, [(2.4, 4.3), (8.6, 3.9), (9.0, 4.6), (5.6, 4.4), (2.6, 5.0)], BEARD, outline=False)
    _poly(ctx, [(2.0, 7.8), (8.2, 7.2), (7.0, 13.8), (4.2, 12.8)], BEARD, outline=False)
    _poly(ctx, [(-7.5, 1.0), (-5.0, 1.6), (-1.0, 7.8), (2.0, 7.8), (2.2, 9.4), (-3.0, 9.0), (-7.0, 4.0)],
          BEARD, outline=False)
    _mouth(ctx, mouth, expr)


def _head(ctx, hx, hy, R, kit, expr, mouth, anim):
    skin = _k(kit, "mau_da")
    dark = shade(skin, 0.72)
    ctx.save()
    ctx.translate(hx, hy)
    k = R / 10.0
    ctx.scale(k, k)
    _circle(ctx, 0, 0, 10, dark, lw=1.6)
    _circle(ctx, -0.5, -0.5, 9.2, skin, lw=1.0)
    _circle(ctx, -8.4, 1.6, 2.0, skin, lw=1.0)
    _ell(ctx, -8.4, 1.6, 0.8, 1.0, dark, 0.7)
    _face(ctx, kit, expr, mouth, anim)
    _helmet(ctx, kit.get("mu", DEFAULT_KIT["mu"]), 0, 0, kit)
    if kit.get("mu", DEFAULT_KIT["mu"]) == "conical_bronze":
        _shade_poly(ctx, [(0, -22), (15, -3), (0, -3)], 0.28)           # mặt tối nón
        _seg(ctx, (-13, -4.5), (-1, -19.5), 1.0, (1, 0.95, 0.75), outline=False)  # ánh sáng cạnh trái
        _seg(ctx, (-9, -2.5), (-9, 3), 0.7, INK, outline=False)           # dây mũ
    _ell(ctx, 0, -2.6, 10, 1.0, (0.05, 0.03, 0.02), 0.25)              # bóng vành mũ trên trán
    ctx.restore()


def _deck(ctx):
    wood = (0.42, 0.28, 0.16)
    _ground(ctx, 0, 0, 44, 6)
    _poly(ctx, [(-58, 0), (58, 0), (62, 8), (-54, 8)], wood, lw=1.5)
    for x in (-30, 0, 30):
        _seg(ctx, (x, 1), (x - 2, 7), 0.8, shade(wood, 0.7), outline=False)


def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "thrust")
    cloth = _k(kit, "mau_ao")
    armor = _k(kit, "mau_giap")
    trim = _k(kit, "mau_vien")
    pants = shade(cloth, 0.6)
    _deck(ctx)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, -11)           # nằm trên sàn, không chìm xuống
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def leg(lg):
        kn = _pt(hip, lg[0], 25)
        ft = _pt(kn, lg[0] - lg[1], 24)
        _limb(ctx, hip, kn, 9, pants)
        _limb(ctx, kn, ft, 8, pants)
        _poly(ctx, [(ft[0] - 3, ft[1] - 3), (ft[0] + 9, ft[1] - 2), (ft[0] + 9, ft[1] + 3), (ft[0] - 3, ft[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    def arm(a):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 7, cloth)
        _limb(ctx, e, h, 6, cloth)
        _circle(ctx, h[0], h[1], 3.2, _k(kit, "mau_da"), lw=1)
        return h, a[0] + a[1]

    if not p["rot"]:
        _poly(ctx, [(sh[0] - 3, sh[1] - 2), (sh[0] + 4, sh[1]), (hip[0] - 14, hip[1] + 40),
                    (hip[0] - 36, hip[1] + 34), (hip[0] - 30, hip[1] + 10)], shade(HOUSE, 0.85), lw=1.5)
        _seg(ctx, (hip[0] - 36, hip[1] + 33), (hip[0] - 14, hip[1] + 39), 1.8, trim, outline=False)
    hB, aB = arm(p["armB"])
    _weapon_if(ctx, "spear", hB, aB, kit, p["flash"], ph)
    leg(p["legB"])
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    for i in range(1, 4):
        t = i / 4
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(armor, 0.65), outline=False)
    _seg(ctx, vest[3], vest[2], 1.6, trim, outline=False)
    _shade_poly(ctx, [vest[1], vest[2], (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (mid[0] + 10 * n[0], mid[1] + 10 * n[1])])
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _shade_poly(ctx, [(hip[0] + 4, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                      (hip[0] + 5, hip[1] + 16)], 0.2)
    _seg(ctx, (hip[0] - 14, hip[1] + 15), (hip[0] + 15, hip[1] + 15), 2.5, trim, outline=False)
    leg(p["legF"])
    _head(ctx, head[0], head[1], 10.2, kit, expr, mouth, anim)
    arm(p["armF"])
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth, anim):
    cloth = _k(kit, "mau_ao")
    armor = _k(kit, "mau_giap")
    trim = _k(kit, "mau_vien")
    skin = _k(kit, "mau_da")
    breath = 1.2 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, breath)
    _poly(ctx, [(-12, -26), (12, -26), (12, -6), (-12, -6)], shade(skin, 0.9), lw=2)
    _poly(ctx, [(-62, 90), (-60, -4), (-34, -14), (0, -10), (34, -14), (60, -4), (62, 90)], cloth, lw=2.5)
    _poly(ctx, [(-42, -8), (0, -2), (42, -8), (40, 52), (0, 60), (-40, 52)], armor, lw=2)
    for y in (8, 22, 36, 50):
        _seg(ctx, (-40, y), (40, y), 1.0, shade(armor, 0.65), outline=False)
    for x in (-14, 14):
        _seg(ctx, (x, 0), (x * 1.05, 56), 1.0, shade(armor, 0.65), outline=False)
    _seg(ctx, (-42, -8), (0, -2), 2.5, trim, outline=False)
    _seg(ctx, (0, -2), (42, -8), 2.5, trim, outline=False)
    _seg(ctx, (-40, 52), (40, 52), 2.2, trim, outline=False)
    _shade_poly(ctx, [(0, -2), (42, -8), (40, 52), (0, 60)], 0.2)
    _shade_poly(ctx, [(34, -14), (60, -4), (62, 90), (34, 90)], 0.22)
    for sx in (-1, 1):
        _ell(ctx, sx * 50, -6, 16, 12, armor, 1.0, 2.0)
        _seg(ctx, (sx * 40, -10), (sx * 60, -4), 2, trim, outline=False)
    _shade_poly(ctx, [(-14, -20), (14, -20), (16, -4), (-14, -6)], 0.25)   # bóng dưới cằm
    _head(ctx, 0, -50, 28, kit, expr, mouth, anim)
    ctx.restore()


def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Lê Ngân. kit: dict quân phục K22; anim: idle|walk|run|attack|die|dead;
    view: full|bust; expr: neutral|angry|determined|sad|shout|smile|fear;
    mouth: X|A|E|I|O|U|F (khẩu hình tiếng Việt)."""
    kit = dict(DEFAULT_KIT, **(kit or {}))
    if expr not in EXPRS:
        expr = "neutral"
    if mouth not in VISEMES:
        mouth = "X"
    ph = float(ph) % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth, anim)
    else:
        if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
            anim = "idle"
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
