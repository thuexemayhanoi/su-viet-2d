# -*- coding: utf-8 -*-
"""NV103 - Trần Quốc Tảng (năm 1288), con Trần Hưng Đạo.
Cutout 2D vẽ bằng cairo. Trang phục theo K15 (quân Đại Việt nhà Trần).
Gốc tọa độ: điểm chạm đất (view full) hoặc giữa ngực (view bust)."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix,
                        OUTLINE, pose, _weapon, draw_horse)

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

META = {"id": "NV103", "ten": "Trần Quốc Tảng", "height": 0.78}

TAU = math.tau
CHILD = 0.78
HEAD_K = 1.25
HAIR = (0.07, 0.05, 0.04)
DARK = (0.22, 0.08, 0.06)
WHITE = (0.98, 0.97, 0.94)
LIGHT = (1.0, 0.95, 0.85)
# (rộng, cao) khẩu hình; tăng để đọc được ở cỡ nhỏ
MOUTH_OPEN = {"A": (2.9, 3.1), "E": (3.4, 2.0), "I": (3.4, 1.3), "O": (2.4, 2.5), "U": (1.9, 1.8)}


# ---------------------------------------------------------------- tiện ích
def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=0.8, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, rx, ry, dx=0.0):
    """Bóng đổ dưới chân: ánh sáng từ trên-trái nên bóng lệch sang phải."""
    ctx.save()
    ctx.translate(rx * 0.12 + dx, 1)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.30)
    ctx.fill()


def _lit(ctx, pts, rgb, lw=1.8):
    """Mảng màu phẳng có khối: bóng tối lệch xuống-phải, dải sáng trên-trái."""
    off = [(x + 2.0, y + 1.2) for x, y in pts]
    _poly(ctx, off, shade(rgb, 0.6), outline=False)
    _poly(ctx, pts, rgb, lw=lw)
    hi = [(x * 0.55 - 6, y * 0.55 - 4) for x, y in pts[:2]]
    _poly(ctx, [pts[0], pts[1], hi[1], hi[0]], mix(rgb, LIGHT, 0.16), outline=False)


def _limb(ctx, p, q, w, rgb):
    _seg(ctx, (p[0] + 1.2, p[1] + 0.8), (q[0] + 1.2, q[1] + 0.8), w, shade(rgb, 0.6), outline=False)
    _seg(ctx, p, q, w, rgb)


# ---------------------------------------------------------------- khuôn mặt
def _eyes(ctx, expr):
    for ex in (-3.4, 3.4):
        ey = 0.4
        if expr == "smile":
            ctx.set_line_width(1.2); ctx.set_source_rgb(*HAIR)
            ctx.move_to(ex - 1.8, ey + 0.4); ctx.line_to(ex, ey - 1.2); ctx.line_to(ex + 1.8, ey + 0.4)
            ctx.stroke()
        elif expr in ("sad", "determined"):
            _ell(ctx, ex, ey + 0.4, 1.9, 1.0, HAIR)
        elif expr in ("fear", "shout"):
            _ell(ctx, ex, ey, 2.3, 2.5, WHITE, outline=True, lw=0.6)
            _circle(ctx, ex + 0.3, ey + 0.2, 1.2, HAIR, outline=False)
        else:
            _ell(ctx, ex, ey, 2.0, 2.0, WHITE, outline=True, lw=0.5)
            _circle(ctx, ex + 0.5, ey + 0.2, 1.2, HAIR, outline=False)
            _circle(ctx, ex - 0.3, ey - 0.6, 0.45, WHITE, outline=False)
        by = -4.4
        if expr == "angry":
            t = (-2.6, 1.8) if ex < 0 else (1.8, -2.6); by = -4.0
        elif expr == "sad":
            t = (1.6, -1.2) if ex < 0 else (-1.2, 1.6)
        elif expr == "fear":
            t = (0.8, -0.8); by = -5.6
        elif expr == "determined":
            t = (0.0, 0.0); by = -4.8
        else:
            t = (0.3, -0.3)
        _seg(ctx, (ex - 2.4, by + t[0]), (ex + 2.4, by + t[1]), 1.9, HAIR, outline=False)


def _mouth(ctx, x, y, shape, expr):
    if shape == "X":
        if expr == "shout":
            shape = "A"
        elif expr == "smile":
            ctx.set_line_width(1.6); ctx.set_source_rgb(*DARK)
            ctx.move_to(x - 3.2, y - 1.0)
            ctx.curve_to(x - 1.0, y + 2.4, x + 1.0, y + 2.4, x + 3.2, y - 1.0)
            ctx.stroke(); return
        elif expr == "sad":
            ctx.set_line_width(1.6); ctx.set_source_rgb(*DARK)
            ctx.move_to(x - 2.8, y + 1.6)
            ctx.curve_to(x - 1.0, y - 1.2, x + 1.0, y - 1.2, x + 2.8, y + 1.6)
            ctx.stroke(); return
        else:
            _seg(ctx, (x - 3.0, y), (x + 3.0, y), 1.7, DARK, outline=False)
            return
    if shape == "F":   # răng trên chạm môi dưới
        _poly(ctx, [(x - 3.0, y - 1.4), (x + 3.0, y - 1.4), (x + 3.0, y + 0.4), (x - 3.0, y + 0.4)],
              WHITE, outline=False)
        _seg(ctx, (x - 3.0, y + 1.4), (x + 3.0, y + 1.4), 1.4, DARK, outline=False)
        return
    rx, ry = MOUTH_OPEN.get(shape, (2.4, 2.2))
    if expr == "shout":
        rx, ry = rx * 1.15, ry * 1.15
    _ell(ctx, x, y, rx, ry, DARK, outline=True, lw=0.8)
    if shape == "A":
        _ell(ctx, x, y + ry * 0.45, rx * 0.6, ry * 0.4, (0.85, 0.4, 0.42))


def _hat(ctx, kit):
    """Nón chóp nhỏ gọn của quân Trần: đỉnh cao ~14, vành vàng, chỉ che trán trên."""
    metal = mix(hex2rgb(kit.get("mau_giap", "#B08A3E")), (0.8, 0.6, 0.2), 0.4)
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    _poly(ctx, [(-12, -7), (12, -7), (0, -22)], metal, lw=1.4)
    _poly(ctx, [(-3, -9), (3, -9), (0, -18)], shade(metal, 1.12), outline=False)
    _seg(ctx, (-13, -7.5), (13, -7.5), 2.2, trim, outline=True)


def _head(ctx, kit, expr, mouth):
    """Vẽ đầu quanh gốc (0,0), bán kính đầu ~10 đơn vị."""
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    # tóc: mảng sau gáy + búi tóc gọn phía sau đỉnh đầu + tóc mai
    _poly(ctx, [(-10, -8), (-4, -13), (7, -9), (4, -2), (-10, 6)], HAIR, lw=0.8)
    _circle(ctx, -9.5, -13.5, 4.8, HAIR, lw=1.0)
    _circle(ctx, -9.5, -15.0, 1.4, (0.45, 0.38, 0.30), outline=False)   # ánh búi
    _circle(ctx, 1.2, 1.0, 10, shade(skin, 0.62), outline=False)
    _circle(ctx, 0, 0, 10, skin, lw=1.2)
    _poly(ctx, [(-6, -3), (-3, -9), (-1, -8), (-3, -1)], HAIR, outline=False)   # tóc mai
    _ell(ctx, -1.8, 1.6, 1.9, 2.5, shade(skin, 0.85), outline=True, lw=0.6)     # tai
    _ell(ctx, 5.2, 3.6, 2.2, 1.3, mix(skin, (0.9, 0.3, 0.2), 0.35), a=0.8)      # má
    _eyes(ctx, expr)
    _seg(ctx, (2.5, 2.0), (1.8, 0.6), 1.0, shade(skin, 0.6), outline=False)     # sống mũi
    _seg(ctx, (2.0, 3.8), (4.8, 3.8), 1.3, shade(skin, 0.6), outline=False)     # cánh mũi
    _ell(ctx, -1.0, -8.0, 4.0, 1.2, HAIR, a=0.9)                                # bóng trán
    _mouth(ctx, 4.8, 7.2, mouth, expr)
    _ell(ctx, -4.5, -5.0, 2.2, 1.3, WHITE, a=0.22)                              # ánh sáng trên đầu
    _hat(ctx, kit)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = shade(cloth, 0.62)
    mounted = anim in ("run", "attack")
    p = pose(anim, ph, "slash")
    if mounted:
        p["sit"] = True
    ctx.save()
    ctx.scale(CHILD, CHILD)
    if not p["rot"] and not mounted:
        _shadow(ctx, 34, 5)
    if mounted:
        _shadow(ctx, 70, 8)
        draw_horse(ctx, kit, anim, ph, rider_unit="civilian")
        ctx.translate(-4, -70)
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -28) if p["sit"] else (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)

    def leg(lg, col):
        if p["sit"]:
            k = (hip[0] + 20, hip[1]); f = (hip[0] + 26, hip[1] + 22)
        else:
            k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 7, col); _limb(ctx, k, f, 6, col)
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 10, f[1] + 3), (f[0] - 4, f[1] + 3)],
              (0.12, 0.08, 0.06), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 14); h = _pt(e, a[0] + a[1], 14)
        _limb(ctx, sh, e, 6, col); _limb(ctx, e, h, 5, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], shade(cloth, 0.8))
    _weapon_if(ctx, "sword", hB, aB, kit, p["flash"], ph)
    leg(p["legB"], shade(pants, 0.85))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 10 * n[0], hip[1] - 10 * n[1]), (hip[0] + 10 * n[0], hip[1] + 10 * n[1]),
             (sh[0] + 8 * n[0], sh[1] + 8 * n[1]), (sh[0] - 8 * n[0], sh[1] - 8 * n[1])]
    _lit(ctx, torso, cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 9 * n[0] - 3 * n[1], mid[1] - 9 * n[1] + 3 * n[0]),
            (mid[0] + 9 * n[0] - 3 * n[1], mid[1] + 9 * n[1] + 3 * n[0]),
            (sh[0] + 8 * n[0], sh[1] + 8 * n[1]), (sh[0] - 8 * n[0], sh[1] - 8 * n[1])]
    _poly(ctx, vest, armor, lw=1.2)
    _seg(ctx, (sh[0] - 8 * n[0], sh[1] - 8 * n[1] + 1), (sh[0] + 8 * n[0], sh[1] + 8 * n[1] + 1), 1.4, trim, outline=False)
    _lit(ctx, [(hip[0] - 11, hip[1] - 2), (hip[0] + 11, hip[1] - 2), (hip[0] + 14, hip[1] + 14), (hip[0] - 14, hip[1] + 14)],
         shade(cloth, 0.92), lw=1.3)
    _seg(ctx, (hip[0] - 11, hip[1] - 1), (hip[0] + 11, hip[1] - 1), 2.5, trim, outline=False)
    leg(p["legF"], pants)
    ctx.save()
    ctx.translate(head[0], head[1])
    ctx.scale(HEAD_K, HEAD_K)
    _head(ctx, kit, expr, mouth)
    ctx.restore()
    hF, aF = arm(p["armF"], cloth)
    _seg(ctx, _pt(sh, p["armF"][0], 6), _pt(sh, p["armF"][0], 11), 7, trim, outline=False)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, expr, mouth, ph):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    bob = 1.0 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, bob)
    _shadow(ctx, 58, 6)
    # tay áo hai bên, bàn tay ở đầu tay áo (không còn dạng cánh)
    for sx in (-1, 1):
        _limb(ctx, (sx * 40, 4), (sx * 52, 46), 15, shade(cloth, 0.9))
        _circle(ctx, sx * 52, 50, 4.2, skin, lw=1.0)
    # cổ và bóng cằm
    _poly(ctx, [(-9, -24), (9, -24), (10, -10), (-10, -10)], shade(skin, 0.9), lw=1.5)
    _ell(ctx, 0, -20, 8, 3.4, shade(skin, 0.55), a=0.7)
    _lit(ctx, [(-52, 62), (-50, 14), (-34, -8), (-14, -16), (14, -16), (34, -8), (50, 14), (52, 62)], cloth, lw=2.2)
    _poly(ctx, [(-24, -14), (24, -14), (20, 40), (-20, 40)], armor, lw=1.6)
    for i in range(1, 4):
        _seg(ctx, (-22 + i * 3, -6 + i * 12), (22 - i * 3, -6 + i * 12), 1.2, shade(armor, 0.7), outline=False)
    _seg(ctx, (-24, -13), (24, -13), 2.6, trim, outline=False)
    _seg(ctx, (-14, -15), (0, 14), 2.0, trim, outline=False)
    _seg(ctx, (14, -15), (0, 14), 2.0, trim, outline=False)
    ctx.save()
    ctx.translate(0, -42)
    ctx.scale(2.6, 2.6)
    _head(ctx, kit, expr, mouth)
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- API
def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ NV103. view full|bust, anim, expr, mouth (khẩu hình tiếng Việt).
    Luôn cân bằng save/restore."""
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    if expr not in ("neutral", "angry", "determined", "sad", "shout", "smile", "fear"):
        expr = "neutral"
    if view == "bust":
        _bust(ctx, kit, expr, mouth, ph)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
