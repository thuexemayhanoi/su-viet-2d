# -*- coding: utf-8 -*-
"""NV033 - Trần Bá Tiên (tướng nhà Lương, 545–550). Giáp đen bạc kiểu minh quang, mặt góc cạnh, kiếm thẳng."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV033", "ten": "Trần Bá Tiên", "height": 1.03}

TAU = math.tau
SIG = "#212F3D"
BEARD = (0.11, 0.09, 0.09)
LIGHT = (1.0, 0.97, 0.88)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.5, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _limb(ctx, p, q, w, col):
    """đoạn chi có viền + vệt sáng phía nguồn sáng (trên-phải) + vệt tối phía sau."""
    _seg(ctx, p, q, w, col)
    o = w * 0.22
    _seg(ctx, (p[0] - o, p[1] + o), (q[0] - o, q[1] + o), w * 0.35, shade(col, 0.7), outline=False)
    _seg(ctx, (p[0] + o, p[1] - o), (q[0] + o, q[1] - o), w * 0.25, mix(col, LIGHT, 0.3), outline=False)


def _pal(kit):
    armor = mix(hex2rgb(kit.get("mau_giap", "#37474F")), hex2rgb(SIG), 0.6)
    silver = mix(hex2rgb(kit.get("mau_vien", "#90A4AE")), (0.85, 0.87, 0.9), 0.5)
    return dict(armor=armor, silver=silver, cloth=hex2rgb(kit.get("mau_ao", "#455A64")),
                skin=hex2rgb(kit.get("mau_da", "#D9B38C")), sig=hex2rgb(SIG),
                plume=(0.62, 0.10, 0.10))


# ---------------------------------------------------------------- đầu (đơn vị cục bộ: bán kính ~10)
MOUTHS = {"X": (3.2, 0.0), "A": (3.0, 3.2), "E": (3.7, 1.7), "I": (3.7, 1.0),
          "O": (2.1, 2.7), "U": (1.5, 1.7), "F": (3.0, 0.7)}
BROW = {"neutral": 0, "angry": 1.6, "determined": 0.9, "sad": -1.6, "shout": 1.3, "smile": -0.3, "fear": -1.9}
EYEH = {"neutral": 1.3, "angry": 0.95, "determined": 1.0, "sad": 1.1, "shout": 1.45, "smile": 0.85, "fear": 1.85}


def _head(ctx, x, y, s, pal, expr="neutral", mouth="X", tilt=0.0, helmet=True):
    ctx.save(); ctx.translate(x, y); ctx.rotate(math.radians(tilt)); ctx.scale(s, s)
    skin = pal["skin"]
    w, h = MOUTHS.get(mouth, MOUTHS["X"])
    if expr == "shout":
        w, h = max(w, 3.4), max(h, 3.8)
    j = h * 0.45                                   # hàm hạ theo độ mở miệng
    face = [(-9, -6), (-7, -10), (0, -11.5), (7, -9), (9, -4), (9.4, -1.5), (12.2, 2.6), (9.6, 3.7),
            (9.9, 5.4 + j * 0.3), (9.2, 7.6 + j), (7, 10.6 + j), (1, 11 + j * 0.6), (-5, 8), (-9, 2)]
    # cổ
    _poly(ctx, [(-4, 7), (3, 9), (3, 16), (-5, 16)], shade(skin, 0.8), lw=1.0)
    _poly(ctx, face, skin, lw=1.2)
    # mặt tối (phía sau đầu) và gò má góc cạnh
    ctx.move_to(-9, -6); ctx.line_to(-3, -9); ctx.line_to(-2.5, 1); ctx.line_to(-0.5, 10.6 + j * 0.6)
    ctx.line_to(-5, 8); ctx.line_to(-9, 2); ctx.close_path(); _c(ctx, shade(skin, 0.72), 0.85); ctx.fill()
    _seg(ctx, (2.2, 3.6), (6.5, 3.0), 0.7, shade(skin, 0.7), outline=False)
    _seg(ctx, (1.5, 4.5), (5.0, 9.5 + j), 0.6, shade(skin, 0.78), outline=False)
    _seg(ctx, (9.6, -1.2), (11.6, 2.2), 0.6, mix(skin, LIGHT, 0.45), outline=False)
    # tai
    _ell(ctx, -3.2, 1.0, 1.8, 2.8, shade(skin, 0.9), lw=0.8)
    _seg(ctx, (-3.2, 0), (-3.0, 2.2), 0.6, shade(skin, 0.6), outline=False)
    # mắt
    eh = EYEH.get(expr, 1.3)
    for ex, rx in ((3.6, 2.2), (9.0, 1.25)):
        _ell(ctx, ex, -1.4, rx, eh, (0.96, 0.94, 0.9), lw=0.5)
        pr = 0.9 if expr != "fear" else 0.7
        _circle(ctx, ex + rx * 0.3, -1.4, min(pr, eh * 0.9), (0.08, 0.05, 0.04), outline=False)
        _circle(ctx, ex + rx * 0.3 + 0.35, -1.75, 0.25, (1, 1, 1), outline=False)
        _seg(ctx, (ex - rx, -1.4), (ex + rx, -1.4 - eh * 0.9), 0.7, OUTLINE, outline=False)
    # lông mày (đầu trong = gần sống mũi)
    d = BROW.get(expr, 0)
    _seg(ctx, (1.0, -4.6 - (0.5 if d < 0 else 0)), (6.0, -4.4 + d), 1.6, BEARD, outline=False)
    _seg(ctx, (7.6, -4.3 + d), (10.2, -4.7), 1.3, BEARD, outline=False)
    if d > 0.8:
        _seg(ctx, (6.4, -3.6), (6.8, -2.2), 0.5, shade(skin, 0.65), outline=False)   # nếp nhăn cau mày
    # mũi
    _seg(ctx, (7.6, -2.0), (11.4, 2.4), 0.8, shade(skin, 0.65), outline=False)
    _seg(ctx, (11.4, 2.6), (9.6, 3.4), 0.8, shade(skin, 0.55), outline=False)
    # miệng
    mx, my = 6.6, 6.2 + j * 0.3
    curve = {"smile": -1.1, "sad": 1.0, "fear": 0.6, "angry": 0.5}.get(expr, 0.0)
    l, r = (mx - w / 2, my + curve), (mx + w / 2, my + curve * 0.6)
    if h < 0.3:
        ctx.move_to(*l); ctx.curve_to(mx - 0.5, my - 0.3, mx + 0.5, my - 0.3, *r)
        ctx.set_line_width(0.8); _c(ctx, (0.35, 0.12, 0.1)); ctx.stroke()
    else:
        ctx.move_to(*l)
        ctx.curve_to(mx - w * 0.3, my - h * 0.5, mx + w * 0.3, my - h * 0.5, *r)
        ctx.curve_to(mx + w * 0.3, my + h * 0.9, mx - w * 0.3, my + h * 0.9, *l)
        ctx.close_path(); _c(ctx, (0.28, 0.06, 0.06)); ctx.fill_preserve()
        ctx.save(); ctx.clip()
        if mouth in ("A", "E", "I", "F") or expr == "shout":
            ctx.rectangle(mx - w, my - h, 2 * w, h * (0.55 if mouth != "F" else 1.0)); _c(ctx, (0.95, 0.93, 0.88)); ctx.fill()
        if mouth in ("A", "O") or expr == "shout":
            _ell(ctx, mx, my + h * 0.55, w * 0.35, h * 0.25, (0.7, 0.25, 0.25), outline=False)
        ctx.restore()
        ctx.set_line_width(0.6); _c(ctx, OUTLINE); ctx.move_to(*l)
        ctx.curve_to(mx - w * 0.3, my - h * 0.5, mx + w * 0.3, my - h * 0.5, *r)
        ctx.curve_to(mx + w * 0.3, my + h * 0.9, mx - w * 0.3, my + h * 0.9, *l); ctx.stroke()
        if mouth == "F":
            _seg(ctx, (mx - 1.5, my + 0.9), (mx + 1.6, my + 0.9), 0.9, shade(skin, 0.6), outline=False)
        if mouth == "U":
            _seg(ctx, (mx - 1.2, my + 1.6), (mx + 1.2, my + 1.6), 0.6, shade(skin, 0.6), outline=False)
    # râu mép + chòm râu cằm
    _poly(ctx, [(mx - 2.6, my - 1.0), (mx + 2.8, my - 1.8), (mx + 3.3, my - 0.8), (mx + 0.2, my - 1.0),
                (mx - 2.9, my + 1.4)], BEARD, outline=False)
    _poly(ctx, [(5.6, 9.6 + j), (9.2, 8.2 + j), (8.2, 14.5 + j), (6.6, 13.8 + j)], BEARD, outline=False)
    _seg(ctx, (7.2, 10.5 + j), (7.6, 13.4 + j), 0.4, (0.4, 0.38, 0.38), outline=False)
    _poly(ctx, [(-2, -6), (0.5, -6), (0.8, 2.5), (-1, 3)], BEARD, outline=False)     # tóc mai
    if expr in ("fear", "sad"):
        _ell(ctx, 1.0, -6.5, 0.5, 0.9, (0.7, 0.85, 1.0), outline=False, a=0.7)      # giọt mồ hôi
    # mũ sắt tròn có vành bạc, che gáy, tua đỏ
    if helmet:
        _poly(ctx, [(-10, -4), (-14, 8), (-5.5, 8.5), (-4.5, -4)], shade(pal["armor"], 0.85), lw=1.0)
        for k in range(3):
            _seg(ctx, (-11.2 - k * 0.6, -1 + k * 3), (-5.2, -1 + k * 3), 0.4, pal["silver"], outline=False)
        ctx.arc(-0.5, -4.5, 11.5, math.pi, TAU); ctx.close_path(); _c(ctx, pal["armor"]); ctx.fill_preserve()
        ctx.set_line_width(1.2); _c(ctx, OUTLINE); ctx.stroke()
        ctx.arc(-0.5, -4.5, 9.0, math.pi * 1.55, math.pi * 1.85)
        ctx.set_line_width(1.6); _c(ctx, mix(pal["silver"], LIGHT, 0.4)); ctx.stroke()
        _seg(ctx, (-0.5, -16), (-0.5, -5.5), 0.8, pal["silver"], outline=False)
        _poly(ctx, [(-12.5, -5.5), (11.8, -5.5), (13.0, -3.6), (-12.5, -3.4)], pal["silver"], lw=0.9)
        _seg(ctx, (-0.5, -16), (-0.5, -19), 1.2, pal["silver"])
        for a in (-40, -20, 0):
            _seg(ctx, (-0.5, -19), _pt((-0.5, -19), 180 + a - 30, 6), 1.4, pal["plume"], outline=False)
    ctx.restore()


# ---------------------------------------------------------------- kiếm thẳng
def _sword(ctx, hand, ang, pal):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 50, hand[1] + d[1] * 50)
    base = (hand[0] + d[0] * 5, hand[1] + d[1] * 5)
    _poly(ctx, [(base[0] + n[0] * 2.2, base[1] + n[1] * 2.2), (tip[0] - d[0] * 4 + n[0] * 1.6, tip[1] - d[1] * 4 + n[1] * 1.6),
                tip, (tip[0] - d[0] * 4 - n[0] * 1.6, tip[1] - d[1] * 4 - n[1] * 1.6),
                (base[0] - n[0] * 2.2, base[1] - n[1] * 2.2)], (0.82, 0.84, 0.88), lw=1.0)
    _seg(ctx, base, (tip[0] - d[0] * 5, tip[1] - d[1] * 5), 0.7, (0.55, 0.58, 0.62), outline=False)
    _seg(ctx, (base[0] + n[0] * 5, base[1] + n[1] * 5), (base[0] - n[0] * 5, base[1] - n[1] * 5), 2.5, pal["silver"])
    _seg(ctx, hand, (hand[0] - d[0] * 7, hand[1] - d[1] * 7), 3, (0.2, 0.12, 0.08))
    _circle(ctx, hand[0] - d[0] * 8, hand[1] - d[1] * 8, 2.2, pal["silver"], lw=0.8)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, pal, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    if anim == "idle":
        p["armB"] = (14 + 2 * math.sin(TAU * ph), 28)
    # bóng đổ dưới chân
    k = 1.0 if anim not in ("die", "dead") else 1.0 + (1.0 if anim == "dead" else ph)
    _ell(ctx, 4 * k, 0, 26 * k, 4.5, (0, 0, 0), outline=False, a=0.28)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 14)
    armor, silver, cloth, skin = pal["armor"], pal["silver"], pal["cloth"], pal["skin"]
    boot = (0.12, 0.10, 0.09)

    def leg(lg, dim):
        kn = _pt(hip, lg[0], 25); f = _pt(kn, lg[0] - lg[1], 24)
        _limb(ctx, hip, kn, 10, shade(cloth, 0.65 * dim))
        _limb(ctx, kn, f, 8.5, shade(boot, dim + 0.4))
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 2), (f[0] - 4, f[1] + 2)], boot, lw=1)

    def arm(a, dim):
        e = _pt(sh, a[0], 15); hnd = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 8, shade(armor, dim)); _limb(ctx, e, hnd, 7, shade(cloth, dim * 0.8))
        _seg(ctx, _pt(e, a[0] + a[1], 4), _pt(e, a[0] + a[1], 11), 7.5, shade(silver, dim * 0.75))  # hộ cổ tay
        _circle(ctx, hnd[0], hnd[1], 3.4, shade(skin, dim), lw=1)
        return hnd, a[0] + a[1]

    # áo choàng (màu nhân vật), bay theo nhịp
    fl = (6 if anim in ("walk", "run") else 2) * math.sin(TAU * ph) + (10 if anim == "run" else 0)
    _poly(ctx, [(sh[0] - 4, sh[1] - 3), (sh[0] + 5, sh[1]), (hip[0] - 8, hip[1] + 34),
                (hip[0] - 30 - fl, hip[1] + 30), (hip[0] - 22 - fl * 0.5, hip[1] + 5)], shade(pal["sig"], 0.85))
    arm(p["armF"], 0.7)
    leg(p["legB"], 0.75)
    # thân: giáp lá đen viền bạc + hai tấm hộ tâm tròn (minh quang giáp)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _poly(ctx, torso, armor)
    _poly(ctx, [torso[0], mix(torso[0], torso[1], 0.3), mix(torso[3], torso[2], 0.3), torso[3]], shade(armor, 0.65), outline=False)
    for i in range(1, 5):
        t = i / 5
        _seg(ctx, mix(torso[0], torso[3], t), mix(torso[1], torso[2], t), 0.8, shade(silver, 0.6), outline=False)
    c = mix(mix(torso[3], torso[2], 0.62), mix(torso[0], torso[1], 0.62), 0.28)
    _circle(ctx, c[0], c[1], 5.2, silver, lw=1.2)
    _circle(ctx, c[0] + 1.3, c[1] - 1.3, 1.8, mix(silver, LIGHT, 0.7), outline=False)
    _seg(ctx, mix(torso[0], torso[3], 0.08), mix(torso[1], torso[2], 0.08), 3, silver)          # đai lưng
    # vạt giáp đùi
    _poly(ctx, [(hip[0] - 13, hip[1]), (hip[0] + 13, hip[1]), (hip[0] + 16, hip[1] + 17), (hip[0] - 16, hip[1] + 17)], shade(armor, 0.9), lw=1.5)
    for xx in (-8, 0, 8):
        _seg(ctx, (hip[0] + xx, hip[1] + 2), (hip[0] + xx * 1.2, hip[1] + 16), 0.8, silver, outline=False)
    leg(p["legF"], 1.0)
    # vai giáp
    _poly(ctx, [(sh[0] - 9, sh[1] - 2), (sh[0] + 8, sh[1] - 3), (sh[0] + 10, sh[1] + 7), (sh[0] - 8, sh[1] + 8)], silver, lw=1.3)
    _head(ctx, head[0], head[1], 1.0, pal, expr, mouth, tilt=lean * 0.5)
    hnd, aa = arm(p["armB"], 1.0)
    _sword(ctx, hnd, aa, pal)
    if anim == "attack" and 0.35 < ph < 0.6:     # vệt chém
        ctx.arc(sh[0], sh[1], 55, -1.9, 0.6); ctx.set_line_width(4); _c(ctx, (1, 1, 1), 0.35); ctx.stroke()
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, pal, ph, expr, mouth):
    br = 1.2 * math.sin(TAU * ph)
    armor, silver = pal["armor"], pal["silver"]
    # áo choàng sau vai
    _poly(ctx, [(-62, 70), (-50, -22 + br), (50, -22 + br), (60, 70)], shade(pal["sig"], 0.8))
    # thân giáp
    body = [(-48, 70), (-46, -14 + br), (-14, -26 + br), (16, -26 + br), (46, -14 + br), (50, 70)]
    _poly(ctx, body, armor, lw=2.5)
    _poly(ctx, [(-48, 70), (-46, -14 + br), (-18, -24 + br), (-14, 70)], shade(armor, 0.65), outline=False)
    for i in range(6):
        y = 8 + i * 11 + br
        _seg(ctx, (-44, y), (46, y), 1.2, shade(silver, 0.55), outline=False)
    for cx in (-10, 26):
        _circle(ctx, cx, 20 + br, 12 if cx > 0 else 10, silver, lw=2)
        _circle(ctx, cx + 3, 17 + br, 4, mix(silver, LIGHT, 0.75), outline=False)
    _poly(ctx, [(-58, -10 + br), (-30, -24 + br), (-24, 8 + br), (-54, 18 + br)], shade(silver, 0.8), lw=2)
    _poly(ctx, [(30, -24 + br), (58, -12 + br), (56, 18 + br), (26, 8 + br)], silver, lw=2)
    _poly(ctx, [(-16, -28 + br), (18, -28 + br), (14, -18 + br), (-12, -18 + br)], shade(pal["cloth"], 0.8), lw=1.5)  # cổ áo
    tilt = {"sad": 8, "shout": -6, "fear": -3, "angry": 3}.get(expr, 0) + 1.5 * math.sin(TAU * ph * 0.5)
    _head(ctx, 2, -54 + br, 2.6, pal, expr, mouth, tilt=tilt)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 = 1,8 m.
       view="bust": nửa người, gốc ở giữa ngực, đầu cao ~60 đơn vị."""
    pal = _pal(kit or {})
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, pal, ph, expr, mouth)
    else:
        ctx.scale(META["height"], META["height"])
        _full(ctx, pal, anim, ph, expr, mouth)
    ctx.restore()
