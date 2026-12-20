# -*- coding: utf-8 -*-
"""NV147 - Lý Triện, Tướng Lam Sơn (năm 1426).
Cutout cairo: viền nâu sẫm, mảng màu phẳng, nguồn sáng từ trên-trái, bóng đổ lệch về phải dưới chân.
full = toàn thân quay mặt sang phải, gốc = điểm chạm đất (100 đơn vị = 1,8 m).
bust = cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị."""
import math
import re
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV147", "ten": "Lý Triện", "height": 1.0}

TAU = math.tau
DEFAULTS = {"mau_ao": "#1B5E20", "mau_giap": "#5D4037", "mau_vien": "#FFD54F",
            "mau_da": "#B07A4F", "mau_co": "#1B5E20"}
WHITE = (0.95, 0.94, 0.90)
DARK = (0.08, 0.06, 0.05)
BEARD = (0.17, 0.15, 0.14)
GOLD = (0.95, 0.75, 0.25)
HIGHLIGHT = (1.0, 0.97, 0.85)
HORSE_C = (0.40, 0.25, 0.14)
BLUE_TEAR = (0.55, 0.75, 0.92)
LIP = (0.50, 0.16, 0.13)
LIGHT_DIR = (-0.7, -0.7)
_HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")

EYE_OPEN = {"neutral": 1.0, "angry": 0.6, "determined": 0.7, "sad": 0.8,
            "shout": 1.15, "smile": 0.35, "fear": 1.4}
BROW = {"neutral": (-0.5, -0.5), "angry": (-1.2, 2.0), "determined": (0.8, 0.8),
        "sad": (0.9, -1.8), "shout": (-1.2, -1.0), "smile": (-0.8, -0.6), "fear": (-1.6, -2.4)}
BEND = {"neutral": 0.0, "angry": 1.0, "determined": 0.4, "sad": 1.5,
        "shout": 0.0, "smile": -1.2, "fear": 0.0}
VIS = {"X": (3.2, 0.0), "A": (4.6, 5.6), "E": (5.2, 3.0), "I": (6.0, 1.2),
       "O": (3.0, 4.6), "U": (2.4, 2.6), "F": (4.6, 1.2)}


def _kit(kit):
    k = dict(DEFAULTS)
    if kit:
        for key, val in kit.items():
            if key.startswith("mau_") and isinstance(val, str) and _HEX.match(val):
                k[key] = val
    return {x: hex2rgb(y) for x, y in k.items()}


def _ln(ctx, pts, w, col):
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    ctx.set_source_rgb(*[min(1.0, c) for c in col])
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _ground(ctx, x, w, a=0.30):
    ctx.save()
    ctx.translate(x + 0.18 * w, 0)
    ctx.scale(w, 6)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, a)
    ctx.fill()


def _bez(p0, c, p1, t):
    u = 1 - t
    return (u * u * p0[0] + 2 * u * t * c[0] + t * t * p1[0],
            u * u * p0[1] + 2 * u * t * c[1] + t * t * p1[1])


# ---------------------------------------------------------------- mặt
def _mouth(ctx, vis, expr, skin):
    w, oh = VIS.get(vis, VIS["X"])
    bend = BEND.get(expr, 0.0)
    if expr == "shout":
        oh, w = max(oh, 4.8), max(w, 4.4)
    elif expr == "fear":
        oh = max(oh, 3.0)
    cx, cy = 6.6 + (0.6 if vis == "U" else 0.0), 5.0
    # mảng da quanh miệng để môi nổi trên nền râu
    ctx.save()
    ctx.translate(cx, cy + 0.2)
    ctx.scale(max(3.6, w * 0.75 + 1.4), max(2.2, oh * 0.6 + 1.6))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgb(*shade(skin, 0.88))
    ctx.fill()
    L, R = (cx - w / 2, cy + bend), (cx + w / 2, cy + bend)
    top = [_bez(L, (cx, cy - oh / 2 + bend * 0.5), R, i / 8) for i in range(9)]
    bot = [_bez(R, (cx, cy + oh / 2 + bend * 0.5), L, i / 8) for i in range(9)]
    if oh < 0.5:
        _ln(ctx, top, 1.6, DARK)
        _ln(ctx, [(L[0] + 0.6, L[1] + 0.9), (cx, cy + bend + 1.3), (R[0] - 0.6, R[1] + 0.9)], 0.8, LIP)
        return
    ctx.move_to(*top[0])
    for p in top[1:] + bot[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgb(0.30, 0.08, 0.07)
    ctx.fill_preserve()
    ctx.set_line_width(0.8)
    ctx.set_source_rgb(*LIP)
    ctx.stroke()
    ctx.save()
    ctx.move_to(*top[0])
    for p in top[1:] + bot[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.clip()
    if oh > 2.4:
        ctx.translate(cx, cy + oh * 0.34)
        ctx.scale(min(1.5, w * 0.38), 0.75)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.set_source_rgb(0.72, 0.28, 0.24)
        ctx.fill()
    ctx.restore()
    if vis in ("F", "E", "A", "O"):
        ty = top[4][1]
        ctx.rectangle(cx - w * 0.32, ty + 0.1, w * 0.64, min(1.0, oh * 0.3))
        ctx.set_source_rgb(*WHITE)
        ctx.fill()
    _ln(ctx, top, 0.8, DARK)


def _eye(ctx, x, y, o, expr, k=1.0):
    if expr == "smile":
        _ln(ctx, [(x - 1.8 * k, y + 0.4), (x, y - 1.0), (x + 1.8 * k, y + 0.4)], 1.0, DARK)
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(k, o * k)
    ctx.arc(0, 0, 2.0, 0, TAU)
    ctx.restore()
    ctx.set_source_rgb(*WHITE)
    ctx.fill_preserve()
    ctx.set_line_width(0.45)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    ctx.arc(x + 0.5 * k, y + 0.05, 1.1 * k, 0, TAU)
    ctx.set_source_rgb(*DARK)
    ctx.fill()
    ctx.arc(x + 0.9 * k, y - 0.4 * o, 0.35 * k, 0, TAU)
    ctx.set_source_rgb(*WHITE)
    ctx.fill()
    _ln(ctx, [(x - 2.2 * k, y - 0.55 * o * k - 0.4), (x + 2.2 * k, y - 0.55 * o * k - 0.4)], 1.0, DARK)


def _face(ctx, skin, expr, vis, beard):
    _circle(ctx, -2.0, 0.5, 2.0, shade(skin, 0.9), lw=0.4)
    if beard:
        _poly(ctx, [(-3.2, 2.0), (-1.0, 6.5), (3.0, 10.6), (6.0, 10.2), (8.0, 6.6),
                    (9.2, 4.6), (6.2, 3.9), (2.2, 3.9), (-2.4, 3.2)], BEARD, lw=0.5)
        _seg(ctx, (5.0, 3.9), (8.8, 3.7), 0.9, BEARD, outline=False)
    # mũi: sống mũi + chóp mũi có khối
    _poly(ctx, [(7.4, -2.2), (9.6, 1.6), (8.6, 2.8), (7.0, 2.4)], shade(skin, 1.06), lw=0.5)
    _circle(ctx, 9.0, 1.9, 0.5, shade(skin, 0.55), outline=False)
    _ln(ctx, [(7.2, -2.6), (7.6, 1.6)], 0.4, shade(skin, 0.7))
    o = EYE_OPEN.get(expr, 1.0)
    k = 1.0 if expr == "fear" else 0.95
    _eye(ctx, 0.6, -1.7, o, expr, 0.85)
    _eye(ctx, 4.4, -1.6, o, expr, k)
    bo, bi = BROW.get(expr, BROW["neutral"])
    _ln(ctx, [(-1.0, -4.5 + bo), (2.2, -4.8 + (bo + bi) / 2), (6.4, -4.3 + bi)], 2.0, DARK)
    if expr == "angry":
        _ln(ctx, [(0.8, -6.8), (2.4, -6.3)], 0.5, OUTLINE)
    if expr == "sad":
        _circle(ctx, 4.8, 1.8, 0.6, BLUE_TEAR, outline=False)
    _mouth(ctx, vis, expr, skin)


def _head(ctx, cx, cy, r, kit, expr, vis, beard=True, hat=True):
    s = r / 10.0
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(s, s)
    lw = 2.2 / s
    _circle(ctx, -7.8, -6.8, 3.2, DARK, outline=False)
    _circle(ctx, 0, 0, 10, kit["mau_da"], lw=lw)
    _circle(ctx, -3.8, -4.6, 2.4, mix(kit["mau_da"], HIGHLIGHT, 0.45), outline=False)
    _face(ctx, kit["mau_da"], expr, vis, beard)
    if hat:
        metal = mix(kit["mau_giap"], (0.8, 0.6, 0.2), 0.45)
        _poly(ctx, [(-10.5, -7.5), (10.5, -7.5), (0.4, -19)], metal, lw=lw)
        _poly(ctx, [(-5.0, -9.0), (0.4, -18), (-2.0, -9.0)], mix(metal, HIGHLIGHT, 0.35), outline=False)
        _poly(ctx, [(-11.5, -7.0), (11.5, -7.0), (10.5, -9.0), (-10.5, -9.0)], kit["mau_vien"], lw=lw * 0.8)
        _ln(ctx, [(0.2, -14.5), (-0.3, -19.5)], 0.8, GOLD)
    ctx.restore()


# ---------------------------------------------------------------- toàn thân
def _spear(ctx, hand, ang, kit):
    a = math.radians(ang)
    f = (math.sin(a), math.cos(a))
    n = (-f[1], f[0])
    tail = (hand[0] - f[0] * 34, hand[1] - f[1] * 34)
    tip = (hand[0] + f[0] * 78, hand[1] + f[1] * 78)
    _seg(ctx, tail, tip, 3, (0.45, 0.30, 0.15))
    _poly(ctx, [(tip[0] + f[0] * 16, tip[1] + f[1] * 16), (tip[0] + n[0] * 4.5, tip[1] + n[1] * 4.5),
                (tip[0] - n[0] * 4.5, tip[1] - n[1] * 4.5)], (0.78, 0.78, 0.80), lw=1.2)
    tz = (hand[0] + f[0] * 62, hand[1] + f[1] * 62)
    _poly(ctx, [(tz[0] + n[0] * 2, tz[1] + n[1] * 2), (tz[0] + n[0] * 9 - f[0] * 6, tz[1] + n[1] * 9 - f[1] * 6),
                (tz[0] - f[0] * 10, tz[1] - f[1] * 10)], kit["mau_vien"], lw=0.8)


def _figure(ctx, kit, anim, ph, expr, vis, seated=False, cape=True):
    p = pose(anim, ph, "thrust")
    if seated:
        hip = (0.0, -4.0)
        lean = p["lean"] * 0.35
        k = math.sin(math.pi * min(1.0, ph / 0.55)) if (anim == "attack" and ph < 0.55) else 0.0
        p["armF"] = (80 + 12 * k, 12)
        p["armB"] = (50, 40)
    else:
        hip = (0.0, -50 - p["bob"])
        lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    cloth, armor, trim, skin = kit["mau_ao"], kit["mau_giap"], kit["mau_vien"], kit["mau_da"]
    pants = shade(cloth, 0.55)
    flutter = 4 * math.sin(TAU * ph)
    if cape:
        _poly(ctx, [(sh[0] - 6, sh[1] - 2), (sh[0] + 5, sh[1] + 2), (hip[0] + 10, hip[1] + 34),
                    (hip[0] - 24, hip[1] + 44 + flutter), (hip[0] - 42, hip[1] + 30 + flutter)], cloth, lw=1.8)
        _poly(ctx, [(hip[0] - 4, hip[1] + 26), (hip[0] - 24, hip[1] + 44 + flutter), (hip[0] - 14, hip[1] + 20)],
              shade(cloth, 0.7), outline=False)

    def leg(lg, col):
        if seated:
            k = (hip[0] + 15, hip[1] + 1)
            f = (hip[0] + 17, hip[1] + 24)
        else:
            k = _pt(hip, lg[0], 25)
            f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 10, col)
        _seg(ctx, k, f, 9, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], DARK, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 8, col)
        _seg(ctx, e, h, 7, col)
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
        return h, a[0] + a[1]

    arm(p["armB"], shade(cloth, 0.8))
    leg(p["legB"], shade(pants, 0.85))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    fr_h = (hip[0] + 11 * n[0], hip[1] + 11 * n[1])
    fr_s = (sh[0] + 9 * n[0], sh[1] + 9 * n[1])
    bk_h = (hip[0] - 11 * n[0], hip[1] - 11 * n[1])
    bk_s = (sh[0] - 9 * n[0], sh[1] - 9 * n[1])
    _poly(ctx, [bk_h, fr_h, fr_s, bk_s], cloth, lw=2)
    _poly(ctx, [mix(bk_h, fr_h, 0.6), fr_h, fr_s, mix(bk_s, fr_s, 0.6)], shade(cloth, 0.68), outline=False)
    _poly(ctx, [bk_h, mix(bk_h, fr_h, 0.3), mix(bk_s, fr_s, 0.3), bk_s], mix(cloth, HIGHLIGHT, 0.18), outline=False)
    for i in range(3):
        t = 0.25 + i * 0.25
        _seg(ctx, mix(bk_h, bk_s, t), mix(fr_h, fr_s, t), 2.4, armor, outline=False)
    _seg(ctx, bk_s, fr_s, 2.8, trim, outline=False)
    _seg(ctx, bk_h, fr_h, 2.8, trim, outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)
    leg(p["legF"], pants)
    _head(ctx, head[0], head[1], 10.5, kit, expr, vis)
    hF, aF = arm(p["armF"], cloth)
    if anim in ("attack", "idle", "walk", "run"):
        if seated:  # giáo cầm trên lưng ngựa: chĩa lên-trước hoặc cắp ngang khi xung phong
            aF = {"idle": 120, "walk": 112, "run": 102, "attack": 96}.get(anim, 110)
        _spear(ctx, hF, aF, kit)
    return hF


def _horse(ctx, kit, anim, ph):
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (6 if run else 2) * abs(s)
    amp = 34 if run else 18
    dark = shade(HORSE_C, 0.66)
    light = mix(HORSE_C, HIGHLIGHT, 0.22)

    def legpair(xs, col, offs):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -70 - bob)
            k = _pt(top, a, 36)
            f = _pt(k, a - (30 if a > 0 else 5), 34)
            _seg(ctx, top, k, 12, col)
            _seg(ctx, k, f, 8, col)
            _seg(ctx, (f[0] - 2, f[1]), (f[0] + 7, f[1] + 1), 5, DARK, outline=False)

    legpair((-48, 40), dark, (0.5, 0.0))
    ctx.move_to(-70, -92 - bob)
    ctx.curve_to(-98, -84, -104, -48 + 6 * s, -90, -34 + 8 * s)
    ctx.set_line_width(9)
    ctx.set_source_rgb(0.12, 0.08, 0.05)
    ctx.stroke()
    ctx.save()
    ctx.translate(-5, -88 - bob)
    ctx.scale(1.0, 0.48)
    ctx.arc(0, 0, 70, 0, TAU)
    ctx.restore()
    ctx.set_source_rgb(*HORSE_C)
    ctx.fill_preserve()
    ctx.set_line_width(2)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    _seg(ctx, (-50, -122 - bob), (28, -120 - bob), 9, light, outline=False)
    _seg(ctx, (-46, -80 - bob), (30, -78 - bob), 8, dark, outline=False)
    _seg(ctx, (-56, -104 - bob), (-40, -104 - bob), 5, light, outline=False)
    nod = 4 * s if run else 0
    _seg(ctx, (42, -128 - bob + nod), (60, -146 - bob + nod), 5, DARK, outline=False)
    _poly(ctx, [(38, -100 - bob), (62, -144 - bob + nod), (82, -138 - bob + nod), (64, -84 - bob)], HORSE_C, lw=2)
    _seg(ctx, (50, -120 - bob), (68, -134 - bob + nod), 3, light, outline=False)
    _poly(ctx, [(62, -148 - bob + nod), (100, -128 - bob + nod), (97, -113 - bob + nod), (66, -126 - bob + nod)],
          HORSE_C, lw=2)
    _poly(ctx, [(68, -150 - bob + nod), (74, -158 - bob + nod), (76, -146 - bob + nod)], dark, lw=1.2)
    _seg(ctx, (60, -146 - bob + nod), (36, -102 - bob), 7, DARK, outline=False)
    _circle(ctx, 80, -137 - bob + nod, 2.4, DARK, outline=False)
    _circle(ctx, 79.4, -138 - bob + nod, 0.7, WHITE, outline=False)
    legpair((-38, 50), HORSE_C, (0.0, 0.5))
    _poly(ctx, [(-30, -110 - bob), (24, -110 - bob), (19, -93 - bob), (-25, -93 - bob)], kit["mau_co"], lw=1.5)
    _seg(ctx, (-30, -96 - bob), (24, -96 - bob), 3.5, kit["mau_vien"], outline=False)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, expr, vis):
    cloth, armor, trim, skin = kit["mau_ao"], kit["mau_giap"], kit["mau_vien"], kit["mau_da"]
    _poly(ctx, [(-70, -20), (-30, -30), (-40, 110), (-96, 110)], cloth, lw=3)
    _poly(ctx, [(-70, -20), (-52, -22), (-62, 110), (-96, 110)], shade(cloth, 0.7), outline=False)
    _poly(ctx, [(-16, -14), (16, -14), (14, -26), (-14, -26)], shade(skin, 0.8), lw=2.2)
    _poly(ctx, [(-58, -18), (-12, -30), (12, -30), (58, -18), (66, 110), (-66, 110)], cloth, lw=3)
    _poly(ctx, [(16, -28), (58, -18), (66, 110), (28, 110)], shade(cloth, 0.68), outline=False)
    _poly(ctx, [(-58, -18), (-20, -28), (-30, 20), (-60, 10)], mix(cloth, HIGHLIGHT, 0.16), outline=False)
    for i in range(4):
        y = 6 + i * 22
        _seg(ctx, (-60 + i * 2, y), (60 - i * 2, y), 5, armor, outline=False)
    _seg(ctx, (-56, -16), (56, -16), 5, trim, outline=False)
    _head(ctx, 0, -55, 30, kit, expr, vis)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Lý Triện. view: full | bust; anim: idle/walk/run/attack/die/dead."""
    k = _kit(kit)
    vis = mouth if mouth in VIS else "X"
    if expr not in EYE_OPEN:
        expr = "neutral"
    ph = ph % 1.0
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, k, expr, vis)
        else:
            if anim in ("idle", "walk", "run", "attack"):
                _ground(ctx, 0, 160)
                _horse(ctx, k, anim, ph)
                ctx.save()
                ctx.translate(-4, -70 - (6 if anim in ("run", "attack") else 2) * abs(math.sin(TAU * ph)))
                ctx.scale(1.25, 1.25)
                _figure(ctx, k, anim, ph, expr, vis, seated=True)
                ctx.restore()
            else:
                _ground(ctx, -30, 70)
                ctx.save()
                p = pose(anim, ph)
                ctx.translate(-10, -6 * min(1.0, ph * 1.3) if anim == "die" else -6)
                ctx.rotate(math.radians(p["rot"]))
                _figure(ctx, k, anim, ph, expr, vis, cape=False)
                ctx.restore()
    finally:
        ctx.restore()
