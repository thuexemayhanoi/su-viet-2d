# -*- coding: utf-8 -*-
"""NV102 - Đỗ Hành, tướng Trần (bắt Ô Mã Nhi, 1288), lính thủy cầm giáo.
Cutout 2D bằng cairo. Gốc: điểm chạm đất (view full) hoặc giữa ngực (view bust).
Ánh sáng chính: mặt trời buổi chiều từ phía trên-trái; mặt tối đổ về phải-dưới."""
import math
from engine.rig import (ear, _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        pose, _weapon)

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

META = {"id": "NV102", "ten": "Đỗ Hành", "height": 1.0}

TAU = math.tau
CHAR_RGB = hex2rgb("#A04000")
HAIR = (0.10, 0.07, 0.05)
BEARD_C = (0.16, 0.11, 0.08)
TEETH = (0.97, 0.95, 0.90)
MOUTH_C = (0.12, 0.02, 0.02)
MOUTH_K = 1.6
FACE_K_FULL = 1.35

EXPR_BROW = {
    "neutral": (0.0, 0.0), "smile": (-0.5, -0.4), "angry": (-1.4, 3.4),
    "determined": (0.3, 1.8), "sad": (1.6, -2.8), "shout": (-3.2, -3.0), "fear": (-3.6, -3.6),
}
EXPR_TILT = {"neutral": 0.0, "smile": -0.9, "angry": 0.8, "determined": 0.3,
             "sad": 1.0, "shout": 0.0, "fear": 0.0}


# ---------------------------------------------------------------- chiếu sáng (không dùng clip)
def _fill(ctx, pts, rgb):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], 1.0)


def _lit_poly(ctx, pts, base, lw=2.0, d=3.0):
    """Nền tối, lớp sáng thu nhỏ dịch về phía nguồn sáng, viền sau cùng."""
    n = len(pts)
    cx = sum(p[0] for p in pts) / n
    cy = sum(p[1] for p in pts) / n
    inner = []
    for x, y in pts:
        vx, vy = x - cx, y - cy
        L = math.hypot(vx, vy) or 1.0
        k = max(0.4, 1 - d / L)
        inner.append((cx + vx * k - 1.2, cy + vy * k - 1.4))
    _fill(ctx, pts, shade(base, 0.55)); ctx.fill_preserve()
    ctx.set_line_width(lw); ctx.set_source_rgba(*OUTLINE, 1.0)
    ctx.stroke()
    _fill(ctx, inner, base); ctx.fill()


def _lit_circle(ctx, x, y, r, base, lw=2.0):
    d = max(1.0, r * 0.16)
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_source_rgba(*shade(base, 0.62), 1.0); ctx.fill_preserve()
    ctx.set_line_width(lw); ctx.set_source_rgba(*OUTLINE, 1.0); ctx.stroke()
    ctx.arc(x - d * 0.75, y - d * 0.85, r - d, 0, TAU)
    ctx.set_source_rgba(*base, 1.0); ctx.fill()


def _limb(ctx, p, q, w, base):
    _seg(ctx, p, q, w, shade(base, 0.6))
    _seg(ctx, (p[0] - 1.6, p[1] - 1.8), (q[0] - 1.6, q[1] - 1.8), w * 0.55, base, outline=False)


def _ground_shadow(ctx, rx=58):
    ctx.save()
    ctx.translate(10, 0); ctx.scale(1.0, 0.13)
    ctx.arc(0, 0, rx, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.04, 0.02, 0.02, 0.45)
    ctx.fill()


def _c_rgb(ctx, rgb):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], 1.0)


# ---------------------------------------------------------------- nón lá tướng thủy (hệ đầu r=10)
def _hat(ctx, kit):
    metal = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    base = mix(metal, (0.78, 0.58, 0.28), 0.6)
    # chóp nón
    _lit_poly(ctx, [(-10.5, -6.6), (10.5, -6.6), (1.0, -21.5)], base, lw=1.4, d=2.0)
    # vành nón rộng, hơi cong xuống hai bên
    _lit_poly(ctx, [(-14.5, -5.0), (-8, -7.6), (8, -7.6), (14.5, -5.0), (8, -6.0), (-8, -6.0)],
              shade(base, 1.05), lw=1.3, d=1.0)
    _seg(ctx, (-10, -7.0), (10, -7.0), 1.6, trim, outline=False)
    _seg(ctx, (-9.5, -6.0), (-8.5, 3.0), 0.8, shade(trim, 0.7), outline=False)   # quai nón


# ---------------------------------------------------------------- khuôn mặt (r=10, nhìn sang phải)
def _face(ctx, skin, expr, mouth, beard):
    ctx.save(); ctx.translate(-1.6, 0.6)
    dark_skin = shade(skin, 0.65)
    ear(ctx, -1.6, 2.2, 2.0, skin)
    ctx.move_to(7.4, -1.0); ctx.line_to(9.0, 2.0); ctx.line_to(7.2, 2.5)
    ctx.set_line_width(0.9); _c_rgb(ctx, dark_skin); ctx.stroke()
    if beard:
        _poly(ctx, [(3.8, 4.4), (9.4, 3.9), (8.8, 6.0), (4.4, 6.4)], BEARD_C, lw=0.8)
        _poly(ctx, [(4.4, 8.0), (8.4, 7.6), (7.4, 13.4), (5.6, 14.2), (3.8, 11.2)], BEARD_C, lw=0.8)
    if expr in ("angry", "shout", "determined", "fear"):
        _seg(ctx, (3.4, -7.0), (6.6, -7.8), 0.7, dark_skin, outline=False)
    for ex, ey in [(2.4, -1.6), (6.6, -1.4)]:    # 21/12: hai mắt từng chạm nhau như đeo kính
        if expr == "smile":
            ctx.arc(ex, ey + 0.5, 1.7, math.pi, TAU)
            ctx.set_line_width(1.3); _c_rgb(ctx, HAIR); ctx.stroke()
        else:
            r = {"fear": 2.0, "shout": 1.8, "determined": 1.6}.get(expr, 1.5)
            _circle(ctx, ex, ey, r, (0.97, 0.95, 0.92), lw=0.5)
            _circle(ctx, ex + 0.3, ey + (-0.3 if expr == "fear" else 0.1), r * 0.6, HAIR, outline=False)
            if expr == "sad":
                _seg(ctx, (ex - 1.2, ey + 2.2), (ex + 1.2, ey + 2.3), 0.7, dark_skin, outline=False)
                _circle(ctx, ex - 0.6, ey + 3.8, 0.7, (0.65, 0.82, 0.95), outline=False)
    od, idy = EXPR_BROW.get(expr, (0, 0))
    for ox, ix in ((0.8, 3.8), (4.6, 7.6)):
        _seg(ctx, (ox, -4.4 + od), (ix, -4.4 + idy), 2.0, HAIR, outline=False)
    _mouth(ctx, mouth, expr, skin)
    ctx.restore()


def _mouth(ctx, kind, expr, skin):
    mx, my = 5.6, 5.8
    tilt = EXPR_TILT.get(expr, 0.0)
    if expr == "shout" and kind == "X":
        kind = "A"
    if expr == "fear" and kind == "X":
        kind = "O"
    ctx.save(); ctx.translate(mx, my); ctx.scale(MOUTH_K, MOUTH_K)
    if kind == "X":
        ctx.move_to(-2.2, tilt); ctx.line_to(0, 0.4); ctx.line_to(2.2, tilt)
        ctx.set_line_width(1.0); _c_rgb(ctx, MOUTH_C); ctx.stroke()
    elif kind == "A":
        k = 1.25 if expr == "shout" else 1.0
        ctx.save(); ctx.translate(0, 0.4); ctx.scale(1.1 * k, 1.5 * k)
        ctx.arc(0, 0, 1.7, 0, TAU); ctx.restore()
        _c_rgb(ctx, MOUTH_C); ctx.fill()
        _seg(ctx, (-1.0, 1.2), (1.0, 1.2), 1.0, (0.72, 0.32, 0.32), outline=False)
    elif kind == "E":
        ctx.save(); ctx.translate(0, 0.2); ctx.scale(2.3, 1.0)
        ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
        _c_rgb(ctx, MOUTH_C); ctx.fill()
        _seg(ctx, (-1.3, -0.6), (1.3, -0.6), 0.7, TEETH, outline=False)
    elif kind == "I":
        ctx.move_to(-2.6, -0.8 + tilt)
        ctx.curve_to(-1.0, 1.4, 1.0, 1.4, 2.6, -0.8 + tilt)
        ctx.set_line_width(1.2); _c_rgb(ctx, MOUTH_C); ctx.stroke()
    elif kind == "O":
        ctx.save(); ctx.scale(1.0, 1.3)
        ctx.arc(0, 0, 1.4, 0, TAU); ctx.restore()
        _c_rgb(ctx, MOUTH_C); ctx.fill()
    elif kind == "U":
        _circle(ctx, 0.5, 0, 2.0, shade(skin, 0.86), lw=0.7)
        ctx.save(); ctx.translate(0.5, 0); ctx.scale(0.8, 0.65)
        ctx.arc(0, 0, 1.1, 0, TAU); ctx.restore()
        _c_rgb(ctx, MOUTH_C); ctx.fill()
    elif kind == "F":
        _poly(ctx, [(-1.9, -1.0), (1.7, -1.0), (1.7, 0.1), (-1.9, 0.1)], TEETH, outline=False)
        ctx.save(); ctx.translate(-0.1, 0.9); ctx.scale(2.0, 0.75)
        ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
        _c_rgb(ctx, shade(skin, 0.8)); ctx.fill_preserve()
        ctx.set_line_width(0.6); ctx.set_source_rgba(*MOUTH_C, 1.0); ctx.stroke()
    ctx.restore()


def _head(ctx, kit, skin, expr, mouth, beard):
    """Đầu + tóc + mặt + nón trong cùng một hệ cục bộ (r=10) để không lệch."""
    _circle(ctx, -9.0, -2.0, 4.4, HAIR, lw=1.0)          # búi tóc lòi sau nón
    _lit_circle(ctx, 0, 0, 10, skin, lw=1.8)
    _face(ctx, skin, expr, mouth, beard)
    _hat(ctx, kit)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = shade(cloth, 0.6)
    p = pose(anim, ph, "thrust")

    _ground_shadow(ctx, 62 if p["rot"] else 58)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0.0, -50 - p["bob"])
    lean = p["lean"] + (4 if anim == "attack" else 0)
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 9, col); _limb(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.12, 0.08, 0.05), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 7, col); _limb(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1], e

    hB, aB, _ = arm(p["armB"], shade(cloth, 0.75))
    _weapon_if(ctx, "spear", hB, aB, kit, p["flash"], ph)
    leg(p["legB"], shade(pants, 0.8))

    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _lit_poly(ctx, torso, cloth, d=2.0)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _lit_poly(ctx, vest, armor, lw=1.5, d=2.0)
    for i in (1, 2):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(armor, 0.55), outline=False)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3.5, CHAR_RGB)
    _lit_poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2),
                    (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.92), lw=1.5, d=2.0)
    _seg(ctx, (hip[0] - 12, hip[1] + 15), (hip[0] + 15, hip[1] + 15), 2.2, trim, outline=False)
    leg(p["legF"], pants)

    ctx.save(); ctx.translate(head[0], head[1]); ctx.scale(FACE_K_FULL, FACE_K_FULL)
    _head(ctx, kit, skin, expr, mouth, True)
    ctx.restore()

    hF, aF, eF = arm(p["armF"], cloth)
    a0 = (sh[0] + 0.22 * (eF[0] - sh[0]), sh[1] + 0.22 * (eF[1] - sh[1]))
    a1 = (sh[0] + 0.62 * (eF[0] - sh[0]), sh[1] + 0.62 * (eF[1] - sh[1]))
    _seg(ctx, a0, a1, 8.0, trim, outline=False)
    _seg(ctx, a0, a1, 4.0, CHAR_RGB, outline=False)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh nửa người
def _bust(ctx, kit, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    hc = (3.0, -50.0)
    s = 2.9

    # vai thu hẹp, thân cao hơn để không bị bẹp
    _lit_poly(ctx, [(-9, -24), (9, -24), (10, -10), (-10, -10)], shade(skin, 0.9), lw=1.5, d=2.0)
    _lit_poly(ctx, [(-54, 48), (-56, 14), (-44, -6), (-20, -16), (0, -18),
                    (20, -16), (44, -6), (56, 14), (54, 48)], cloth, lw=2.5)
    _lit_poly(ctx, [(-36, 48), (-38, 2), (-20, -8), (0, -10), (20, -8), (38, 2), (36, 48)], armor, lw=2)
    for y in (8, 24, 40):
        _seg(ctx, (-36, y), (36, y), 1.5, shade(armor, 0.55), outline=False)
    _seg(ctx, (-48, 16), (48, 16), 6, CHAR_RGB)
    _seg(ctx, (-20, -14), (0, -6), 3, trim, outline=False)
    _seg(ctx, (20, -14), (0, -6), 3, trim, outline=False)

    ctx.save(); ctx.translate(hc[0], hc[1]); ctx.scale(s, s)
    _head(ctx, kit, skin, expr, mouth, True)
    ctx.restore()


# ---------------------------------------------------------------- API
def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    kit = kit or {}
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
