# -*- coding: utf-8 -*-
"""NV185 - Chiêu Tăng, tướng Xiêm (1784–1785). Vẽ cutout 2D bằng cairo.

view="full": toàn thân, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m, quay mặt sang phải.
view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
Ánh sáng: một nguồn từ trên-trái (buổi sáng); mặt phải tối, bóng đổ dưới chân.
Không đọc file, không mạng, không random toàn cục."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV185", "ten": "Chiêu Tăng", "height": 1.0}

TAU = math.tau
GOLD = hex2rgb("#B7950B")
GOLD_HI = mix(GOLD, (1.0, 1.0, 0.85), 0.45)
HAIR = (0.08, 0.06, 0.05)
INK = (0.16, 0.07, 0.04)
LIP = (0.52, 0.20, 0.16)
DARK = (0.12, 0.03, 0.02)
TEETH = (0.97, 0.95, 0.88)
IRON = (0.80, 0.82, 0.86)
BOOT = (0.16, 0.11, 0.08)
LIGHT = (1.0, 0.95, 0.75)

# Lông mày: (đầu trong, đầu ngoài, nâng chung). Đậm và cong hơn để đọc ở cỡ nhỏ.
BROW = {
    "neutral": (0.0, 0.0, 0.0), "angry": (2.6, -1.2, 0.2), "determined": (1.4, 0.0, 0.0),
    "sad": (-1.8, 1.2, 0.0), "shout": (-0.6, -0.8, -1.8), "smile": (-0.3, -0.6, -0.6),
    "fear": (-1.8, -1.0, -2.0),
}


# ---------------------------------------------------------------- tiện ích nét
def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _stroke(ctx, pts, w, rgb, a=1.0):
    ctx.set_line_cap(1); ctx.set_line_join(1)
    ctx.set_line_width(w); _c(ctx, rgb, a)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _colors(kit):
    return {
        "cloth": hex2rgb(kit.get("mau_ao", "#F9A825")),
        "armor": hex2rgb(kit.get("mau_giap", "#8D6E63")),
        "red": hex2rgb(kit.get("mau_vien", "#D50000")),
        "skin": hex2rgb(kit.get("mau_da", "#B07A4F")),
    }


def _ground(ctx, w=46.0):
    ctx.save(); ctx.translate(0, 1); ctx.scale(w, 5.0); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28); ctx.fill()


def _lit(ctx, pts, base, amt=0.22):
    """Vùng sáng phẳng trên-trái của một mảng: pha trộn base về phía LIGHT."""
    _poly(ctx, pts, mix(base, LIGHT, amt), outline=False)


# ---------------------------------------------------------------- mặt
def _eye(ctx, x, y, s, expr, lw):
    if expr == "smile":
        _stroke(ctx, [(x - 1.4 * s, y + 0.3), (x, y - 1.1 * s), (x + 1.4 * s, y + 0.3)], lw + 0.5, INK)
        return
    if expr == "fear":
        _ell(ctx, x, y, 2.0 * s, 2.3 * s, (0.98, 0.96, 0.92), outline=True, lw=0.4)
        _ell(ctx, x + 0.1, y, 0.9 * s, 1.1 * s, DARK)
        _ell(ctx, x + 0.5 * s, y - 0.5 * s, 0.4 * s, 0.4 * s, (1, 1, 1))
        return
    rx, ry, dy = {
        "neutral": (1.3, 1.5, 0), "angry": (1.4, 0.6, 0.3), "determined": (1.4, 0.7, 0.2),
        "sad": (1.2, 1.3, 0.4), "shout": (1.5, 1.8, 0),
    }.get(expr, (1.3, 1.5, 0))
    _ell(ctx, x, y + dy, rx * s, ry * s, DARK)
    _ell(ctx, x + 0.35 * s, y + dy - 0.45 * s, 0.45 * s, 0.45 * s, (1, 1, 1))
    if expr in ("angry", "determined"):
        _stroke(ctx, [(x - 1.8 * s, y - 0.6), (x + 1.8 * s, y - 0.1)], lw + 0.6, INK)
    if expr == "sad":
        _stroke(ctx, [(x - 1.2 * s, y + 1.4 * s), (x + 1.2 * s, y + 1.0 * s)], 0.7, INK, 0.7)


def _mouth(ctx, v, expr):
    """Khẩu hình tiếng Việt: X ngậm (m,b,p) | A | E | I | O | U | F. Kích thước lớn để đọc ở cỡ nhỏ."""
    cy = {"smile": -1.0, "sad": 1.0, "angry": 0.6}.get(expr, 0.0)
    mx, my = 4.6, 4.9
    k = 1.25 if expr == "shout" else 1.1
    if expr == "shout" and v == "X":
        v = "A"
    if v == "X":
        _stroke(ctx, [(mx - 2.6, my + cy * 0.6), (mx, my + 0.35 + cy * 0.25), (mx + 2.6, my + cy * 0.6)], 1.8, LIP)
        _stroke(ctx, [(mx - 1.8, my + 1.1), (mx + 2.0, my + 1.1)], 0.6, shade(LIP, 0.6), 0.6)
    elif v == "A":
        _ell(ctx, mx, my + 0.3, 2.4 * k, 3.0 * k, DARK, outline=True, lw=0.7)
        _ell(ctx, mx + 0.2, my + 1.7 * k, 1.4 * k, 0.8 * k, (0.7, 0.25, 0.22))
    elif v == "E":
        _ell(ctx, mx, my + 0.2, 3.0 * k, 1.8 * k, DARK, outline=True, lw=0.7)
        _stroke(ctx, [(mx - 2.8, my + 0.2), (mx + 2.8, my + 0.2)], 0.6, LIP, 0.8)
    elif v == "I":
        _ell(ctx, mx, my + 0.1 + cy * 0.2, 2.4, 0.7, DARK)
        _stroke(ctx, [(mx - 3.0, my - 0.4 + cy), (mx, my + 0.3), (mx + 3.0, my - 0.4 + cy)], 1.2, LIP)
    elif v == "O":
        _ell(ctx, mx, my + 0.2, 2.2 * k, 2.6 * k, LIP, outline=True, lw=0.9)
        _ell(ctx, mx, my + 0.2, 1.3 * k, 1.6 * k, DARK)
    elif v == "U":
        _ell(ctx, mx + 0.8, my + 0.2, 1.7, 1.7, LIP, outline=True, lw=0.6)
        _ell(ctx, mx + 0.9, my + 0.2, 1.0, 1.1, DARK)
    elif v == "F":
        _poly(ctx, [(mx - 2.0, my - 0.3), (mx + 1.7, my - 0.3), (mx + 1.7, my + 0.6), (mx - 2.0, my + 0.6)], TEETH, lw=0.5)
        _ell(ctx, mx - 0.1, my + 1.1, 2.2, 0.8, LIP, outline=True, lw=0.5)
    else:
        _stroke(ctx, [(mx - 2.2, my + cy), (mx + 2.2, my + cy)], 1.2, LIP)


def _head(ctx, kit, expr, mouth, ph, cols):
    """Đầu quanh (0,0), bán kính 10 đơn vị. Ánh sáng từ trên-trái, mặt phải tối."""
    skin = cols["skin"]
    red = cols["red"]
    _ell(ctx, -2.5, -1.0, 8.6, 8.2, HAIR)
    _ell(ctx, -1.5, 1.6, 1.8, 2.4, shade(skin, 0.85), outline=True, lw=0.6)
    _circle(ctx, 0, 0, 10, skin, lw=1.0)
    _ell(ctx, 5.4, 3.5, 2.6, 2.0, mix(skin, DARK, 0.16))        # gò má bên tối
    _ell(ctx, -1.8, 0.4, 1.9, 2.6, shade(skin, 0.8), outline=True, lw=0.6)  # tai
    _poly(ctx, [(9.2, -0.6), (11.0, 2.2), (9.0, 2.9)], skin, lw=0.7)
    _stroke(ctx, [(7.2, -2.6), (9.2, -0.6)], 0.7, shade(skin, 0.7), 0.9)   # sống mũi
    _stroke(ctx, [(9.2, 2.9), (8.2, 3.2)], 0.9, INK)
    _ell(ctx, -5.2, -4.2, 2.8, 1.5, mix(skin, LIGHT, 0.35))
    _stroke(ctx, [(7.0, 5.0), (7.4, 7.6)], 0.5, shade(skin, 0.6), 0.6)     # nếp mũi-môi
    dl, dr, lift = BROW.get(expr, BROW["neutral"])
    _stroke(ctx, [(1.8, -3.8 + lift + dl), (4.0, -4.3 + lift + (dl + dr) / 2), (6.2, -3.8 + lift + dr)], 1.6, INK)
    _stroke(ctx, [(-0.4, -3.6 + lift + dl * 0.5), (1.4, -3.8 + lift + dl * 0.5)], 1.0, INK, 0.8)
    _eye(ctx, 4.0, -1.4, 1.0, expr, 0.8)
    _eye(ctx, 0.9, -1.6, 0.8, expr, 0.7)
    if expr == "angry":
        _stroke(ctx, [(0.6, -6.6), (2.6, -6.0)], 0.7, INK, 0.7)
    if expr == "determined":
        _stroke(ctx, [(0.5, 7.8), (4.0, 8.0)], 0.7, INK, 0.6)
    _mouth(ctx, mouth, expr)
    _stroke(ctx, [(-3.0, 9.4), (2.5, 9.9)], 0.6, shade(skin, 0.7), 0.5)
    _poly(ctx, [(-10.5, -3.0), (10.0, -4.0), (9.2, -8.0), (-10.8, -7.6)], GOLD, lw=0.9)
    _poly(ctx, [(-11.0, -6.6), (10.2, -7.4), (10.0, -9.2), (-11.2, -8.6)], red, lw=0.6)
    ctx.move_to(-10.0, -7.0)
    ctx.curve_to(-10.5, -17.0, -6.0, -24.0, 1.0, -30.0)
    ctx.curve_to(4.0, -32.5, 7.5, -34.5, 9.5, -33.0)
    ctx.curve_to(5.5, -27.5, 4.2, -21.0, 5.2, -14.0)
    ctx.curve_to(4.0, -11.0, 1.5, -9.2, -2.0, -9.0)
    ctx.close_path()
    _c(ctx, GOLD); ctx.fill_preserve(); ctx.set_line_width(1.0); _c(ctx, OUTLINE); ctx.stroke()
    _stroke(ctx, [(-7.5, -10.5), (-5.0, -18.0), (-1.5, -24.0)], 0.9, GOLD_HI, 0.9)
    _circle(ctx, 0.2, -10.8, 1.3, red, lw=0.4)


# ---------------------------------------------------------------- tay / kiếm
def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, col)
    _seg(ctx, e, h, 6, col)
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1.0)
    return h, a[0] + a[1]


def _sword(ctx, hand, ang):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    g = (hand[0] + d[0] * 4, hand[1] + d[1] * 4)
    tip = (hand[0] + d[0] * 48 + n[0] * 2, hand[1] + d[1] * 48 + n[1] * 2)
    _seg(ctx, (hand[0] - d[0] * 6, hand[1] - d[1] * 6), g, 2.4, (0.30, 0.20, 0.10))
    _seg(ctx, (g[0] - n[0] * 7, g[1] - n[1] * 7), (g[0] + n[0] * 7, g[1] + n[1] * 7), 2.4, GOLD)
    mid = (g[0] + d[0] * 22 + n[0] * 1.5, g[1] + d[1] * 22 + n[1] * 1.5)
    _poly(ctx, [(g[0] + n[0] * 1.6, g[1] + n[1] * 1.6), mid, tip, (g[0] - n[0] * 1.6, g[1] - n[1] * 1.6)], IRON, lw=1.0)
    _stroke(ctx, [(g[0] - n[0] * 0.2, g[1] - n[1] * 0.2), (tip[0] - n[0] * 0.3, tip[1] - n[1] * 0.3)], 0.5, (0.95, 0.96, 0.98), 0.9)


def _trail(ctx, sh, ang, ph):
    """Vệt kiếm vẽ trước thân để không đè lên đầu."""
    base = math.pi / 2 - math.radians(ang)
    ctx.set_line_cap(1)
    ctx.arc(sh[0], sh[1], 50, base - 1.1, base)
    ctx.set_line_width(5); ctx.set_source_rgba(1, 0.97, 0.85, 0.35 * min(1.0, ph * 3)); ctx.stroke()


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth, cols):
    cloth, armor, red, skin = cols["cloth"], cols["armor"], cols["red"], cols["skin"]
    pants = shade(cloth, 0.55)
    _ground(ctx)
    p = pose(anim, ph, "slash")
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]) if not p["sit"] else (0, -28)
    lean = min(p["lean"], 14.0)
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col)
        _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], BOOT, lw=1)

    flutter = 4 * math.sin(TAU * ph) if anim in ("walk", "run", "attack") else 1.5 * math.sin(TAU * ph)
    if anim == "attack":
        hB0, aB0 = _arm(ctx, sh, p["armB"], shade(cloth, 0.78), skin)
        _trail(ctx, sh, aB0, ph)
    _poly(ctx, [(sh[0] - 4, sh[1] - 2), (sh[0] + 5, sh[1] + 1), (hip[0] + 8, hip[1] + 40),
                (hip[0] - 30 + flutter, hip[1] + 36), (hip[0] - 34 + flutter, hip[1] + 26)],
          shade(red, 0.85), lw=1.6)
    hB, aB = _arm(ctx, sh, p["armB"], shade(cloth, 0.78), skin)
    _sword(ctx, hB, aB)
    leg(p["legB"], shade(pants, 0.8))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth, lw=1.6)
    tl, tr, br, bl = torso[3], torso[2], torso[1], torso[0]
    _poly(ctx, [mix(tl, tr, 0.45), tr, br, mix(bl, br, 0.45)], shade(cloth, 0.72), outline=False)
    _lit(ctx, [tl, mix(tl, tr, 0.4), mix(bl, br, 0.35), bl], cloth, 0.24)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.2)
    for i in range(1, 3):
        t = i / 3
        _stroke(ctx, [mix(vest[0], vest[3], t), mix(vest[1], vest[2], t)], 0.7, shade(armor, 0.65), 0.8)
    _circle(ctx, mid[0] + 3 * n[0], mid[1] + 3 * n[1] - 1, 2.2, GOLD, lw=0.6)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)],
          shade(cloth, 0.9), lw=1.4)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, red, outline=False)
    leg(p["legF"], pants)
    hF, aF = _arm(ctx, sh, p["armF"], cloth, skin)
    _circle(ctx, hF[0] + 4, hF[1] - 4, 16, (0.45, 0.30, 0.18), lw=2.0)
    _circle(ctx, hF[0] + 4, hF[1] - 4, 4, GOLD, lw=0.8)
    ctx.save(); ctx.translate(head[0], head[1]); ctx.scale(1.25, 1.25)
    _head(ctx, kit, expr, mouth, ph, cols)
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth, cols):
    cloth, armor, red, skin = cols["cloth"], cols["armor"], cols["red"], cols["skin"]
    bob = 1.2 * math.sin(TAU * ph)
    ctx.save(); ctx.translate(0, bob)
    _poly(ctx, [(-30, -24), (-58, -4), (-64, 80), (-18, 80)], shade(red, 0.85), lw=2.2)
    _ell(ctx, -44, -4, 11, 15, shade(cloth, 0.9), outline=True, lw=1.8)
    _ell(ctx, 44, -4, 11, 15, shade(cloth, 0.62), outline=True, lw=1.8)
    # thân áo: vai tròn bằng hai cung Bezier
    ctx.move_to(-46, 80); ctx.line_to(-48, 0)
    ctx.curve_to(-48, -14, -38, -22, -24, -22)
    ctx.line_to(24, -22)
    ctx.curve_to(38, -22, 48, -14, 48, 0)
    ctx.line_to(46, 80); ctx.close_path()
    _c(ctx, cloth); ctx.fill_preserve(); ctx.set_line_width(2.2); _c(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(6, -20), (30, -22), (46, -6), (46, 80), (8, 80)], shade(cloth, 0.7), outline=False)
    _poly(ctx, [(-6, -20), (6, -20), (2, 80), (-10, 80)], mix(cloth, (1, 1, 1), 0.08), outline=False)
    _lit(ctx, [(-44, 0), (-24, -18), (-6, -18), (-20, 30), (-44, 60)], cloth, 0.26)
    _poly(ctx, [(-36, -16), (36, -16), (40, 30), (-40, 30)], armor, lw=1.8)
    _poly(ctx, [(10, -16), (36, -16), (40, 30), (12, 30)], shade(armor, 0.7), outline=False)
    for y in (-2, 12):
        _stroke(ctx, [(-38, y), (38, y)], 1.4, shade(armor, 0.6), 0.85)
    _seg(ctx, (-40, 30), (40, 30), 4, red)
    _circle(ctx, 0, 14, 7, GOLD, lw=1.4)
    _circle(ctx, 0, 14, 3, red, lw=0.6)
    _ell(ctx, 0, -20, 9, 6, shade(skin, 0.7))                  # bóng cổ dưới cằm
    _poly(ctx, [(-9, -26), (9, -26), (9, -12), (-9, -12)], shade(skin, 0.85), lw=1.4)
    ctx.save(); ctx.translate(0, -38); ctx.scale(3.0, 3.0)
    _head(ctx, kit, expr, mouth, ph, cols)
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Chiêu Tăng. view: full|bust; expr: neutral|angry|determined|sad|shout|smile|fear."""
    kit = kit or {}
    cols = _colors(kit)
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph % 1.0, expr, mouth, cols)
    else:
        _full(ctx, kit, anim, ph % 1.0, expr, mouth, cols)
    ctx.restore()
