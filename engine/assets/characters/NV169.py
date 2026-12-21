# -*- coding: utf-8 -*-
"""NV169 - Võ Văn Dũng, Đô đốc Tây Sơn (1784–1785).
Cutout 2D bằng cairo. Giáp đỏ đen, khăn đỏ, cầm giáo.
Toạ độ: view="full" gốc = điểm chạm đất (100 đơn vị = 1,8 m); view="bust" gốc = giữa ngực, đầu tâm (0,-56), bán kính 23.
Ánh sáng: một nguồn từ trên-trái. Mảng tối ở phía phải và dưới cằm."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix,
                        OUTLINE, draw_human, pose)

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → vẽ không cầm vũ khí

META = {"id": "NV169", "ten": "Võ Văn Dũng", "height": 1.0}

TAU = math.tau
INK = (0.12, 0.08, 0.06)
LIP = (0.52, 0.20, 0.18)
LIP_HI = (0.80, 0.52, 0.45)
MOUTH_IN = (0.20, 0.04, 0.05)
TEETH = (0.97, 0.95, 0.90)
WOOD = (0.42, 0.28, 0.16)
MAU = hex2rgb("#7B241C")
LIGHT_DIR = (-0.6, -0.8)
SHADOW_TINT = (0.0, 0.0, 0.0)
BUST_S = 1.25

DEFAULT_KIT = {"mu": "headwrap", "khien": "big_straw", "mau_ao": "#C62828",
               "mau_giap": "#212121", "mau_vien": "#FFEB3B", "mau_da": "#B07A4F",
               "mau_co": "#C62828", "chu_tren_co": "Tây Sơn"}

MOUTH_SHAPES = ("X", "A", "E", "I", "O", "U", "F")
EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")


# ---------------------------------------------------------------- tiện ích
def _rgb(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _lw(ctx, w, k=1.0):
    ctx.set_line_width(max(w, 1.1 / k))


def _stroke(ctx, w, rgb, k=1.0):
    _lw(ctx, w, k)
    _rgb(ctx, rgb)
    ctx.stroke()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _ell(ctx, cx, cy, rx, ry, rgb, outline=False, lw=1.2, k=1.0, a=1.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgb(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        _stroke(ctx, lw, OUTLINE, k)
    else:
        ctx.fill()


def _cel_circle(ctx, cx, cy, r, base, shadow, lw=2.0):
    """Đầu cel: vùng tối ở rìa phải-dưới, vùng sáng lệch trên-trái."""
    ctx.save()
    ctx.arc(cx, cy, r, 0, TAU)
    ctx.clip()
    _rgb(ctx, shadow)
    ctx.paint()
    ctx.arc(cx + LIGHT_DIR[0] * r * 0.18, cy + LIGHT_DIR[1] * r * 0.18, r * 0.86, 0, TAU)
    _rgb(ctx, base)
    ctx.fill()
    ctx.restore()
    ctx.arc(cx, cy, r, 0, TAU)
    _stroke(ctx, lw, OUTLINE)


def _lit_region(ctx, clip_pts, pts, shadow_rgb, a=1.0):
    ctx.save()
    _path(ctx, clip_pts)
    ctx.clip()
    _path(ctx, pts)
    _rgb(ctx, shadow_rgb, a)
    ctx.fill()
    ctx.restore()


# ---------------------------------------------------------------- khuôn mặt (tâm (0,0), bán kính ~23)
BROW = {
    "neutral": (-5.0, -5.5), "determined": (-7.5, -4.5), "angry": (-11.0, -3.0),
    "sad": (-3.0, -11.0), "shout": (-11.0, -5.0), "smile": (-7.5, -8.5),
    "fear": (-12.0, -12.0),
}


def _eye(ctx, x, y, expr, k, s):
    """s: hệ số phóng đại đặc trưng."""
    if expr == "smile":
        ctx.arc(x, y + 1.2 * s, 3.2 * s, math.pi * 1.12, math.pi * 1.88)
        _stroke(ctx, 2.0 * s, INK, k)
        return
    r = (3.9 if expr == "fear" else 3.3) * s
    _ell(ctx, x, y, r, r * (0.85 if expr != "fear" else 1.0), TEETH, outline=True, lw=1.0 * s, k=k)
    ctx.arc(x + 0.5 * s, y + 0.3 * s, 2.1 * s, 0, TAU)
    _rgb(ctx, INK)
    ctx.fill()
    ctx.arc(x + 1.1 * s, y - 0.6 * s, 0.7 * s, 0, TAU)
    _rgb(ctx, (1, 1, 1))
    ctx.fill()
    lid = {"angry": (-2.2, -0.6), "shout": (-2.2, -0.6),
           "determined": (-1.8, -1.8), "sad": (-0.2, -2.6)}.get(expr)
    if lid:
        _seg(ctx, (x - 4.6 * s, y + lid[0] * s), (x + 4.6 * s, y + lid[1] * s), 2.0 * s, INK, outline=False)
    else:
        ctx.arc(x, y, r + 0.4 * s, math.pi * 1.05, math.pi * 1.95)
        _stroke(ctx, 1.3 * s, INK, k)


def _face(ctx, expr, mouth, k, beard=True, s=1.0):
    if expr not in EXPRS:
        expr = "neutral"
    if mouth not in MOUTH_SHAPES:
        mouth = "X"
    skin = hex2rgb(DEFAULT_KIT["mau_da"])
    skin_d = shade(skin, 0.7)
    # sống mũi và đầu mũi: nét sáng bên trái, bóng nhẹ bên phải
    _seg(ctx, (6, -2), (11, 5), 1.4 * s, shade(skin, 0.8), outline=False)
    _circle(ctx, 12.2, 6.2, 2.0 * s, shade(skin, 0.9), lw=1.0 * s)
    b0, b1 = BROW.get(expr, BROW["neutral"])
    bw = (3.0 if expr in ("determined", "angry") else 2.2) * s
    for ex in (-4, 8):
        _seg(ctx, (ex - 5.5 * s, -1 + b0 * s + 1.0 * s), (ex + 5.5 * s, -1 + b1 * s + 1.0 * s), bw, INK, outline=False)
        _eye(ctx, ex, -1, expr, k, s)
    if expr in ("angry", "determined"):
        for dx in (-2, 4):
            _seg(ctx, (dx - 2, -13), (dx + 2, -14), 1.0 * s, skin_d, outline=False)
    if beard:
        _seg(ctx, (3, 7), (14, 7), 2.8 * s, INK, outline=False)
        _poly(ctx, [(-2, 15), (12, 14), (9, 27), (3, 31), (-3, 23)], (0.14, 0.10, 0.09), lw=1.0)
    _mouth(ctx, mouth, expr, k, s)


def _mouth(ctx, shape, expr, k, s=1.0):
    mx, my = 8.0, 12.0
    corner = {"smile": -2.6, "sad": 2.4, "angry": 1.3, "determined": 0.6}.get(expr, 0.0)
    if expr == "shout":
        _ell(ctx, mx, my + 1, 6.4, 7.4, MOUTH_IN, outline=True, lw=1.5, k=k)
        _ell(ctx, mx, my - 4.0, 4.2, 1.6, TEETH)
        return
    if expr == "fear" and shape not in ("O", "U"):
        shape = "O"
    if shape == "X":                       # m, b, p: môi khép
        ctx.move_to(mx - 5.4, my + corner)
        ctx.curve_to(mx - 1, my + 1.6, mx + 2, my + 1.6, mx + 5.4, my + corner)
        _stroke(ctx, 3.2 * s, LIP, k)
        ctx.move_to(mx - 4.2, my + corner + 1.0)
        ctx.curve_to(mx - 1, my + 3.0, mx + 2, my + 3.0, mx + 4.2, my + corner + 0.8)
        _stroke(ctx, 1.4 * s, LIP_HI, k)
    elif shape == "A":                     # a: há rộng, thấy răng trên
        _ell(ctx, mx, my + 0.5, 5.2, 7.4, MOUTH_IN, outline=True, lw=1.6, k=k)
        _ell(ctx, mx, my - 3.6, 3.8, 1.6, TEETH)
        _ell(ctx, mx, my + 5.2, 2.8, 1.2, LIP, a=0.8)
    elif shape == "E":                     # e: mở vừa, kéo ngang
        _ell(ctx, mx, my + 0.5, 6.6, 3.6, MOUTH_IN, outline=True, lw=1.5, k=k)
        _ell(ctx, mx, my - 1.6, 4.6, 1.3, TEETH)
    elif shape == "I":                     # i, y: hé, mép kéo sang hai bên
        _ell(ctx, mx, my - 0.2, 7.2, 2.6, MOUTH_IN, outline=True, lw=1.4, k=k)
        _seg(ctx, (mx - 7.2, my - 2.0), (mx - 9.0, my - 3.6), 1.5, INK, outline=False)
        _seg(ctx, (mx + 7.2, my - 2.0), (mx + 9.0, my - 3.6), 1.5, INK, outline=False)
    elif shape == "O":                     # o, ô, ơ: tròn
        _ell(ctx, mx, my + 0.5, 4.4, 5.0, MOUTH_IN, outline=True, lw=1.5, k=k)
        _ell(ctx, mx, my - 2.2, 2.8, 1.2, TEETH)
    elif shape == "U":                     # u, ư: môi chu ra, lỗ nhỏ hơn
        _circle(ctx, mx + 2.4, my + 0.5, 5.0, LIP, lw=1.4)
        _circle(ctx, mx + 2.4, my + 0.5, 2.4, MOUTH_IN, outline=False)
    elif shape == "F":                     # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(mx - 5.4, my - 2.6), (mx + 4.8, my - 2.6), (mx + 4.8, my + 0.8), (mx - 5.4, my + 0.8)],
              TEETH, outline=False)
        _ell(ctx, mx - 0.3, my + 2.6, 5.2, 2.6, LIP, outline=True, lw=1.3, k=k)
        _seg(ctx, (mx - 5.4, my + 0.6), (mx + 4.8, my + 0.6), 1.0, INK, outline=False)


# ---------------------------------------------------------------- toàn thân (sàn thuyền)
def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "thrust")
    ctx.save()
    ctx.translate(6, 1.5)
    ctx.scale(46, 6)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgb(ctx, SHADOW_TINT, 0.35)
    ctx.fill()
    _poly(ctx, [(-78, 0), (78, 0), (78, 7), (-78, 7)], WOOD, lw=1.5)
    _seg(ctx, (-78, 2.5), (78, 2.5), 1.0, (0.55, 0.40, 0.25), outline=False)
    draw_human(ctx, kit, ("spear" if _ARMED[0] else "civilian"), anim, ph, 1.0, beard=False)
    bob = p["bob"]
    hip = (0, -28) if p["sit"] else (0, -50 - bob)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    k = 9.5 / 23.0
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    # che mắt chấm mặc định của rig để không bị hai khuôn mặt chồng nhau
    skin = hex2rgb(kit["mau_da"])
    _circle(ctx, head[0] + 4.5, head[1] - 1, 3.0, skin, outline=False)
    ctx.translate(*head)
    ctx.scale(k, k)
    _face(ctx, expr, mouth, k, beard=False, s=1.7)
    ctx.restore()


# ---------------------------------------------------------------- nửa người
def _bust(ctx, kit, expr, mouth, ph):
    skin = hex2rgb(kit["mau_da"])
    cloth = hex2rgb(kit["mau_ao"])
    armor = hex2rgb(kit["mau_giap"])
    trim = hex2rgb(kit["mau_vien"])
    cloth_d = shade(cloth, 0.62)
    armor_d = shade(armor, 0.55)
    s = math.sin(TAU * ph)
    bob = 1.4 * s
    tilt = 1.2 * math.sin(TAU * ph + 0.8)
    ctx.save()
    ctx.translate(0, bob)
    # bóng tiếp xúc dưới nửa thân
    _ell(ctx, 0, 96, 70, 7, (0, 0, 0), a=0.30)
    sway = 2.5 * math.sin(TAU * ph)
    s0, s1 = (-66, 74), (62 + sway, -124)
    dx, dy = s1[0] - s0[0], s1[1] - s0[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    _seg(ctx, s0, s1, 4.4, WOOD)
    tip = (s1[0] + ux * 26, s1[1] + uy * 26)
    _poly(ctx, [tip, (s1[0] + nx * 6, s1[1] + ny * 6), (s1[0] - nx * 6, s1[1] - ny * 6)],
          (0.80, 0.80, 0.82), lw=1.4)
    _seg(ctx, (s0[0] + 6, s0[1] + 6), (s1[0] + 6, s1[1] + 6), 3.0, (0, 0, 0), outline=False)
    for sx in (-1, 1):
        col = shade(cloth, 0.85) if sx < 0 else cloth_d
        sh = (50 * sx, -10)
        el = (66 * sx + 4 * s * sx, 40)
        wr = (62 * sx + 2 * s * sx, 62 + s)
        hd = (58 * sx, 74 + 2 * s)
        _seg(ctx, sh, el, 14, col, outline=True)
        _circle(ctx, el[0], el[1], 7.0, col, lw=1.6)
        _seg(ctx, el, wr, 11, col, outline=True)
        _seg(ctx, wr, hd, 7.5, col, outline=True)
        _circle(ctx, hd[0], hd[1], 6.0, skin, lw=1.6)
    _poly(ctx, [(-10, -38), (10, -38), (11, -18), (-11, -18)], shade(skin, 0.92), lw=1.6)
    torso = [(-56, -26), (56, -26), (62, 20), (66, 92), (-66, 92), (-62, 20)]
    _poly(ctx, torso, cloth)
    _lit_region(ctx, torso, [(16, -30), (80, -30), (80, 110), (16, 110)], cloth_d, a=0.85)
    vest = [(-38, -18), (38, -18), (42, 92), (-42, 92)]
    _poly(ctx, vest, armor, lw=1.6)
    line_c = mix(armor, (0.60, 0.60, 0.60), 0.40)
    for y in range(-6, 92, 12):
        _seg(ctx, (-40, y), (40, y + 1), 1.5, line_c, outline=False)
    _lit_region(ctx, vest, [(12, -30), (60, -30), (60, 110), (12, 110)], armor_d, a=0.8)
    _seg(ctx, (-36, -16), (-40, 88), 1.6, mix(armor, (1, 1, 1), 0.25), outline=False)
    _seg(ctx, (-38, -18), (38, -18), 2.4, trim, outline=False)
    _ell(ctx, 4, -33, 18, 6.0, (0, 0, 0), a=0.35)
    _poly(ctx, [(-18, -22), (18, -22), (2, 8)], cloth, lw=1.8)
    _seg(ctx, (-18, -22), (2, 8), 2.2, MAU, outline=False)
    _seg(ctx, (18, -22), (2, 8), 2.2, MAU, outline=False)
    _seg(ctx, (-46, 38 + tilt), (46, 56 + tilt), 8, MAU)
    _seg(ctx, (-46, 36 + tilt), (46, 54 + tilt), 2, mix(MAU, (1, 1, 1), 0.2), outline=False)
    for sx in (-1, 1):
        cx, cy = 50 * sx, -16
        _circle(ctx, cx, cy, 17, armor, lw=1.8)
        _circle(ctx, cx - 4, cy - 5, 4, mix(armor, (1, 1, 1), 0.3), outline=False)
        ctx.arc(cx, cy, 11, math.pi * (1.15 if sx > 0 else -0.15), math.pi * (1.85 if sx > 0 else 0.15))
        _stroke(ctx, 2.2, trim)
    H = (0.0, -56.0 + tilt * 0.3)
    skin_d = shade(skin, 0.74)
    _cel_circle(ctx, H[0], H[1], 23, skin, skin_d)
    band = [(-22, -9), (-21, -20), (-10, -28), (4, -31), (18, -27), (23, -14),
            (16, -17), (4, -20), (-8, -19), (-16, -12)]
    tail = [(-19, -22), (-42, -16), (-46, -6), (-38, -8), (-20, -13)]
    ctx.save()
    ctx.translate(*H)
    ctx.rotate(math.radians(tilt))
    _poly(ctx, tail, cloth, lw=1.6)
    _poly(ctx, [(-6, -3), (-2, -3), (-4, 4), (-7, 4)], cloth, lw=1.0)
    _poly(ctx, band, cloth, lw=1.8)
    _seg(ctx, (-14, -15), (16, -20), 1.6, trim, outline=False)
    _face(ctx, expr, mouth, 1.0, beard=False, s=BUST_S)
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- API
def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    k2 = dict(DEFAULT_KIT)
    if kit:
        k2.update(kit)
    if expr not in EXPRS:
        expr = "neutral"
    if mouth not in MOUTH_SHAPES:
        mouth = "X"
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, k2, expr, mouth, ph)
    else:
        _full(ctx, k2, anim, ph, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
