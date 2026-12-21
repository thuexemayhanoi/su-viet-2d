# -*- coding: utf-8 -*-
"""NV098 — Phạm Ngũ Lão (năm 1285): thanh niên nông dân đan sọt, sau mặc giáp, cầm giáo.
view="full": toàn thân, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m, quay mặt sang phải.
view="bust": cận cảnh nửa người, gốc ở giữa ngực.
Ánh sáng: nguồn chính phía trên-trái; mọi mảng tối nằm bên phải-dưới."""
import math
import cairo
from engine.rig import (ear, _seg, _poly, _circle, _pt, hex2rgb, shade, mix,
                        OUTLINE, pose, _weapon, _helmet)

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

META = {"id": "NV098", "ten": "Phạm Ngũ Lão", "height": 1.0}

TAU = math.tau
BASKET = hex2rgb("#6E2C00")
HAIR = (0.11, 0.08, 0.06)
DARK = (0.08, 0.05, 0.04)
LIP = (0.52, 0.24, 0.20)
LIP_HI = (0.72, 0.42, 0.36)
INNER = (0.28, 0.07, 0.06)
TEETH = (0.96, 0.94, 0.90)
WHITE = (0.97, 0.95, 0.92)

EXPR = {
    "neutral":    (-0.34, -0.36, 1.00,  0.00,  0.00),
    "angry":      (-0.10, -0.62, 0.50,  0.06,  0.70),
    "determined": (-0.26, -0.44, 0.70,  0.00,  0.40),
    "sad":        (-0.60, -0.20, 0.80,  0.14, -0.60),
    "shout":      (-0.58, -0.66, 1.40,  0.00,  0.00),
    "smile":      (-0.42, -0.48, 0.28, -0.22,  0.00),
    "fear":       (-0.66, -0.66, 1.60,  0.00,  0.00),
}

VIS = {"A": (0.24, 0.34), "E": (0.28, 0.16), "I": (0.30, 0.08),
       "O": (0.15, 0.19), "U": (0.11, 0.11)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(rx, 0.4), max(ry, 0.4))
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb); ctx.fill()


# ---------------------------------------------------------------- nón
def _hat(ctx, cx, cy, R, kit):
    """Nón chóp nhỏ, đặt cao trên trán để lộ lông mày và mắt. Sáng trái, tối phải."""
    metal = hex2rgb(kit.get("mau_giap", "#777777"))
    trim = hex2rgb(kit.get("mau_vien", "#ffcc00"))
    col = mix(metal, (0.8, 0.6, 0.2), 0.55)
    by = cy - 0.74 * R
    L = (cx - 1.22 * R, by + 0.14 * R)
    Rr = (cx + 1.18 * R, by - 0.04 * R)
    ap = (cx - 0.05 * R, by - 1.0 * R)
    # quai nón bên má trái (sau tai)
    # 21/12 (P32 T51-S03 lần 2): quai chạy chéo qua má trông như che mắt → men theo quai hàm phía sau tai
    _seg(ctx, (cx - 0.86 * R, by + 0.12 * R), (cx - 0.66 * R, cy + 0.74 * R),
         max(1.0, 0.07 * R), (0.55, 0.12, 0.10), outline=False)
    _poly(ctx, [L, Rr, ap], col, lw=max(1.4, 0.12 * R))
    _poly(ctx, [(cx + 0.05 * R, by - 0.02 * R), Rr, ap], shade(col, 0.68), outline=False)
    _seg(ctx, (cx - 0.9 * R, by - 0.05 * R), (cx - 0.12 * R, by - 0.82 * R),
         max(0.8, 0.07 * R), mix(col, (1, 1, 1), 0.35), outline=False)
    _seg(ctx, L, Rr, max(1.6, 0.14 * R), trim, outline=False)
    _seg(ctx, (L[0] + 0.1 * R, L[1] + 0.12 * R), (Rr[0] - 0.1 * R, Rr[1] + 0.12 * R),
         max(0.8, 0.06 * R), shade(trim, 0.6), outline=False)


def _headgear(ctx, kit, hx, hy, R):
    mu = kit.get("mu", "none")
    if mu == "conical_bronze":
        _hat(ctx, hx, hy, R, kit)
    else:
        _helmet(ctx, mu, hx, hy, kit)


# ---------------------------------------------------------------- khẩu hình
def _mouth(ctx, mx, my, R, v, expr, lift):
    L = lift * R
    v = v if v in ("A", "E", "I", "O", "U", "F") else "X"
    lw_min = max(1.2, 0.07 * R)
    if v == "X":
        _seg(ctx, (mx - 0.22 * R, my + L), (mx + 0.22 * R, my + L), lw_min * 1.2, LIP, outline=False)
        _seg(ctx, (mx - 0.16 * R, my + L + 0.05 * R), (mx + 0.16 * R, my + L + 0.05 * R),
             max(0.7, 0.04 * R), LIP_HI, outline=False)
        return
    if v == "F":
        _poly(ctx, [(mx - 0.16 * R, my - 0.10 * R), (mx + 0.16 * R, my - 0.10 * R),
                    (mx + 0.16 * R, my + 0.02 * R), (mx - 0.16 * R, my + 0.02 * R)], TEETH, outline=False)
        _ell(ctx, mx, my + 0.09 * R, 0.22 * R, 0.09 * R, LIP)
        return
    rx, ry = VIS[v]
    if expr == "shout":
        ry *= 1.3
    dx = 0.08 * R if v == "U" else 0.0
    rx = max(rx * R, 1.6)
    ry = max(ry * R, 1.4)
    _ell(ctx, mx + dx, my + L, rx * 1.12, ry * 1.12, LIP)
    _ell(ctx, mx + dx, my + L + 0.02 * R, rx * 0.85, ry * 0.85, INNER)
    if v in ("A", "E", "I"):
        _ell(ctx, mx + dx, my + L - ry * 0.45, rx * 0.62, max(0.6, ry * 0.2), TEETH)
    if v in ("A", "O", "U"):
        _ell(ctx, mx + dx - 0.02 * R, my + L + ry * 0.45, rx * 0.4, max(0.5, ry * 0.18), LIP_HI)


# ---------------------------------------------------------------- mặt
def _face(ctx, cx, cy, R, skin, expr, mouth):
    bi, bo, eo, lift, lid = EXPR.get(expr, EXPR["neutral"])
    lit = mix(skin, (1, 0.96, 0.9), 0.20)
    shd = shade(skin, 0.68)
    ctx.new_path(); ctx.arc(cx, cy, R, 0, TAU); _c(ctx, shd); ctx.fill()
    ctx.save(); ctx.arc(cx, cy, R, 0, TAU); ctx.clip()
    _circle(ctx, cx - 0.22 * R, cy - 0.22 * R, 0.90 * R, skin, outline=False)
    _circle(ctx, cx - 0.32 * R, cy - 0.32 * R, 0.60 * R, lit, outline=False)
    ctx.new_path(); ctx.rectangle(cx - 3 * R, cy - 3 * R, 6 * R, 6 * R)
    ctx.arc(cx - 0.24 * R, cy - 0.24 * R, 0.98 * R, 0, TAU)
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); _c(ctx, shd, 0.55); ctx.fill()
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    ctx.restore()
    # tai sau má (21/12, báo cáo P32 T51-S03: tai ở -0,14R sát mắt trông như kính một mắt) → dời ra sau, nhỏ lại
    ear(ctx, cx - 0.56 * R, cy + 0.12 * R, 0.18 * R, skin)
    # tóc mai sát tai (bản cũ ở -0,10R…-0,24R: dải đen giữa má, trông như che mắt)
    _seg(ctx, (cx - 0.36 * R, cy - 0.52 * R), (cx - 0.42 * R, cy - 0.02 * R),
         max(1.4, 0.13 * R), HAIR, outline=False)
    # tóc: phần sau đầu và mái mỏng, chân tóc cao để lộ mày
    ctx.new_path(); ctx.arc(cx, cy, R * 1.02, math.pi * 0.85, math.pi * 1.62)
    ctx.line_to(cx + 0.20 * R, cy - 0.66 * R)
    ctx.line_to(cx - 0.30 * R, cy - 0.40 * R)
    ctx.close_path()
    _c(ctx, HAIR); ctx.fill_preserve(); ctx.set_line_width(1.6); _c(ctx, OUTLINE); ctx.stroke()
    ctx.new_path(); ctx.arc(cx, cy, R, 0, TAU)
    ctx.set_line_width(1.6); _c(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (cx + 0.12 * R, cy + bi * R), (cx + 0.50 * R, cy + bo * R),
         max(2.0, 0.18 * R), HAIR, outline=False)
    ex, ey = cx + 0.34 * R, cy - 0.08 * R
    rxe = max(2.4, 0.20 * R)
    rye = max(2.2, 0.20 * R) * eo
    _ell(ctx, ex, ey, rxe, max(1.1, rye), WHITE)
    _ell(ctx, ex + 0.12 * rxe, ey, rxe * 0.62, max(1.0, rye * 0.78), DARK)
    _circle(ctx, ex + 0.22 * rxe, ey - 0.25 * rye, max(0.7, 0.24 * rxe), (1, 1, 1), outline=False)
    if lid:
        _seg(ctx, (ex - rxe * 1.2, ey - rye * 0.9 + lid * rxe * 0.35),
             (ex + rxe * 1.2, ey - rye * 0.9 - lid * rxe * 0.35), max(1.6, 0.12 * R), DARK, outline=False)
    _seg(ctx, (cx + 0.55 * R, cy + 0.02 * R), (cx + 0.82 * R, cy + 0.20 * R), max(0.9, 0.06 * R), shade(skin, 0.7), outline=False)
    _poly(ctx, [(cx + 0.86 * R, cy - 0.08 * R), (cx + 1.12 * R, cy + 0.18 * R),
                (cx + 0.90 * R, cy + 0.26 * R)], skin, lw=1.2)
    if expr in ("angry", "shout", "fear"):
        for dy in (-0.70, -0.58):
            _seg(ctx, (cx + 0.05 * R, cy + dy * R), (cx + 0.40 * R, cy + (dy - 0.04) * R),
                 max(0.9, 0.06 * R), shade(skin, 0.6), outline=False)
    if expr == "smile":
        _circle(ctx, cx + 0.38 * R, cy + 0.26 * R, 0.14 * R, mix(skin, (0.9, 0.4, 0.35), 0.45), outline=False)
    if expr == "sad":
        _circle(ctx, ex + 0.05 * R, cy + 0.16 * R, max(1.0, 0.07 * R), (0.6, 0.8, 1.0), outline=False)
    _mouth(ctx, cx + 0.42 * R, cy + 0.44 * R, R, mouth, expr, lift)


# ---------------------------------------------------------------- phụ kiện
def _basket(ctx):
    b = BASKET
    _poly(ctx, [(40, -34), (76, -34), (70, -4), (46, -4)], b)
    for i in range(1, 4):
        y = -34 + i * 7.5
        _seg(ctx, (42 + i * 0.4, y), (74 - i * 0.4, y), 1.2, shade(b, 0.6), outline=False)
    for i in range(5):
        x = 44 + i * 6
        _seg(ctx, (x, -33), (x + 3, -5), 1.0, shade(b, 0.7), outline=False)
    _seg(ctx, (40, -34), (76, -34), 3, shade(b, 0.7))
    _seg(ctx, (44, -30), (48, -8), 2, mix(b, (1, 1, 1), 0.25), outline=False)


def _shadow(ctx, x, y, rx, ry, a):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, a); ctx.fill()


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "thrust")
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = shade(cloth, 0.6)
    dead = anim in ("die", "dead")
    _shadow(ctx, 8, 0, 62, 7, 0.30)
    if anim == "idle":
        _basket(ctx)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    breath = 0.6 * math.sin(TAU * ph) if anim == "idle" else 0.0
    hip = (0, -50 - p["bob"] - breath * 0.5)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    hd = _pt(sh, 180 + lean, 12)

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

    arm(p["armB"], shade(cloth, 0.7))
    leg(p["legB"], shade(pants, 0.80))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    _poly(ctx, [mix(torso[0], torso[1], 0.5), torso[1], torso[2], mix(torso[2], torso[3], 0.5)],
          shade(cloth, 0.76), outline=False)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    _poly(ctx, [mix(vest[0], vest[1], 0.5), vest[1], vest[2], mix(vest[2], vest[3], 0.5)],
          shade(armor, 0.62), outline=False)
    for t in (1 / 3, 2 / 3):
        a1 = mix(vest[0], vest[3], t); a2 = mix(vest[1], vest[2], t)
        _seg(ctx, a1, a2, 1.2, shade(armor, 0.7), outline=False)
    _seg(ctx, (vest[0][0] + 2, vest[0][1] + 1), (vest[3][0] + 2, vest[3][1] + 1), 1.4,
         mix(armor, (1, 1, 1), 0.28), outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _poly(ctx, [(hip[0] + 2, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] + 4, hip[1] + 16)], shade(cloth, 0.7), outline=False)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3.2, BASKET, outline=False)
    leg(p["legF"], pants)
    _face(ctx, hd[0], hd[1], 10.5, skin, expr, mouth)
    _headgear(ctx, kit, hd[0], hd[1], 10.5)
    hF, aF = arm(p["armF"], cloth)
    if not dead:
        _weapon_if(ctx, "spear", hF, aF, kit, p["flash"], ph)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    """Nửa người nằm gọn trong khoảng x∈[-26,26] (đơn vị cục bộ), y∈[-46,24]."""
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    br = 0.3 * math.sin(TAU * ph)
    ctx.save()
    ctx.scale(2.6, 2.6)
    _shadow(ctx, 0, 25, 26, 3.5, 0.30)
    ctx.translate(0, br)
    # cổ
    _poly(ctx, [(-4.5, -12), (4.5, -12), (5.5, -2), (-5.5, -2)], skin, lw=1.2)
    _poly(ctx, [(-4.5, -8), (4.5, -8), (5.5, -2), (-5.5, -2)], shade(skin, 0.72), outline=False)
    # thân áo + vai
    _poly(ctx, [(-21, 1), (-10, -3), (10, -3), (21, 1), (23, 24), (-23, 24)], cloth)
    _poly(ctx, [(0, -3), (10, -3), (21, 1), (23, 24), (0, 24)], shade(cloth, 0.74), outline=False)
    _poly(ctx, [(-13, -3), (13, -3), (15, 24), (-15, 24)], armor, lw=1.5)
    _poly(ctx, [(3, -3), (13, -3), (15, 24), (4, 24)], shade(armor, 0.6), outline=False)
    for y in (3, 9, 15, 21):
        _seg(ctx, (-14, y), (14, y), 1.1, shade(armor, 0.7), outline=False)
    _circle(ctx, -19, 2, 5, armor, lw=1.4)
    _circle(ctx, 19, 2, 5, shade(armor, 0.72), lw=1.4)
    _seg(ctx, (-15, 16), (15, 16), 3.0, BASKET)
    _seg(ctx, (-10, 1), (-11, 15), 1.4, mix(armor, (1, 1, 1), 0.3), outline=False)
    R = 11.5
    _face(ctx, 1, -17, R, skin, expr, mouth)
    _headgear(ctx, kit, 1, -17, R)
    ctx.restore()


# ---------------------------------------------------------------- API
def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân. anim: idle | walk | run | attack | die | dead.
    view="bust": cận cảnh. expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X (m,b,p) | A (a,ă,â) | E (e,ê) | I (i,y) | O (o,ô,ơ) | U (u,ư) | F (ph,v)."""
    ph = float(ph) % 1.0
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, kit, ph, expr, mouth)
        else:
            _full(ctx, kit, anim, ph, expr, mouth)
    finally:
        ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
