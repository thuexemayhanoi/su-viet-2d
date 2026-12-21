# -*- coding: utf-8 -*-
"""NV149 - Lưu Nhân Chú, Tướng Lam Sơn (1426), cưỡi ngựa, kiếm, giáp lục, mũ đồng.

view="full": toàn thân cưỡi ngựa, gốc ở điểm chạm đất, quay mặt sang phải.
view="bust": cận cảnh nửa người, gốc giữa ngực (vẽ ở tỉ lệ 3x).
"""
import math
from engine.rig import pose, _weapon, _helmet, _pt, hex2rgb, shade, mix, OUTLINE

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

META = {"id": "NV149", "ten": "Lưu Nhân Chú", "height": 1.0, "bust_room": 100}

TAU = math.tau
SKIN_DEF = "#B07A4F"
BEARD = (0.12, 0.09, 0.07)
EYE = (0.06, 0.04, 0.03)
MOUTH_IN = (0.30, 0.10, 0.08)
TEETH = (0.95, 0.93, 0.86)
COAT = (0.40, 0.25, 0.14)
LIGHT = (-0.707, -0.707)
HEAD_R_FULL = 14.0
FULL_FACE_GAIN = 1.6
HELMET_LIFT = 0.42

EXPR = {
    "neutral":    (-0.36, 0.00, 1.00, 0.0, 1.0),
    "angry":      (-0.46, 0.30, 0.55, -0.8, 1.0),
    "determined": (-0.42, 0.14, 0.70, -0.2, 0.9),
    "sad":        (-0.30, -0.28, 0.90, -1.0, 0.9),
    "shout":      (-0.48, 0.10, 1.25, -0.3, 1.5),
    "smile":      (-0.40, -0.06, 0.45, 1.0, 1.0),
    "fear":       (-0.56, -0.20, 1.35, -0.4, 1.2),
}

VISEME = {"A": (0.17, 0.17), "E": (0.20, 0.09), "I": (0.24, 0.05), "O": (0.12, 0.13), "U": (0.09, 0.09)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _fillpath(ctx, col, ol):
    if ol > 0:
        ctx.fill_preserve(); ctx.set_line_width(ol); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _poly(ctx, pts, col, ol=2.0):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path(); _c(ctx, col); _fillpath(ctx, col, ol)


def _circle(ctx, x, y, r, col, ol=2.0):
    ctx.arc(x, y, r, 0, TAU); _c(ctx, col); _fillpath(ctx, col, ol)


def _line(ctx, pts, w, col, cap=1):
    ctx.set_line_cap(cap); ctx.set_line_width(w); _c(ctx, col)
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.stroke()


def _limb(ctx, p, q, w, col, ol=2.0):
    _line(ctx, [p, q], w + 2 * ol, OUTLINE)
    _line(ctx, [p, q], w, col)
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    s = 1.0 if (nx * LIGHT[0] + ny * LIGHT[1]) > 0 else -1.0
    hi = (p[0] + s * nx * w * 0.25, p[1] + s * ny * w * 0.25)
    hj = (q[0] + s * nx * w * 0.25, q[1] + s * ny * w * 0.25)
    _line(ctx, [hi, hj], w * 0.3, mix(col, (1, 1, 1), 0.22))
    lo = (p[0] - s * nx * w * 0.28, p[1] - s * ny * w * 0.28)
    lq = (q[0] - s * nx * w * 0.28, q[1] - s * ny * w * 0.28)
    _line(ctx, [lo, lq], w * 0.3, shade(col, 0.70))


def _shadow(ctx, x, y, rx):
    ctx.save(); ctx.translate(x + rx * 0.25, y); ctx.scale(rx, rx * 0.12)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, (0.05, 0.04, 0.03), 0.30); ctx.fill()


# ---------------------------------------------------------------- mặt
def _face(ctx, kit, R, expr, vis, skin, gain=1.0):
    by, tilt, eo, corner, sc = EXPR[expr]
    ol = max(1.6, R * 0.16)
    _poly(ctx, [(-0.55 * R, 0.05 * R), (-0.35 * R, 0.35 * R), (0.0, 0.62 * R), (0.3 * R, 0.60 * R),
                (0.5 * R, 0.30 * R), (0.55 * R, 0.02 * R), (0.2 * R, 0.22 * R), (-0.15 * R, 0.20 * R)], BEARD, 1.0)
    _poly(ctx, [(0.0, 0.20 * R), (0.36 * R, 0.17 * R), (0.42 * R, 0.25 * R), (0.0, 0.29 * R)], BEARD, 1.0)
    lw = max(2.4, 0.14 * R * gain)
    for ecx in (-0.14 * R, 0.30 * R):
        inner = (by + tilt) * R
        ya, yb = (by * R, inner) if ecx < 0.1 * R else (inner, by * R)
        _line(ctx, [(ecx - 0.16 * R, ya), (ecx + 0.16 * R, yb)], lw, (0.08, 0.05, 0.04))
    ey = -0.12 * R
    for ecx in (-0.14 * R, 0.30 * R):
        if expr == "smile":
            _line(ctx, [(ecx - 0.12 * R, ey + 0.02 * R), (ecx, ey - 0.09 * R), (ecx + 0.12 * R, ey + 0.02 * R)],
                  ol * gain, EYE)
        else:
            ry = max(0.10 * R * eo, 0.07 * R)
            ctx.save(); ctx.translate(ecx, ey); ctx.scale(0.15 * R * gain, ry)
            ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); _c(ctx, (0.96, 0.94, 0.88)); ctx.fill()
            _circle(ctx, ecx + 0.02 * R, ey, 0.07 * R * gain, EYE, 0)
            if expr in ("angry", "determined"):
                _line(ctx, [(ecx - 0.16 * R, ey - 0.04 * R), (ecx + 0.16 * R, ey - 0.04 * R + 0.12 * R * tilt * 3)],
                      ol * gain, OUTLINE)
    _line(ctx, [(0.12 * R, -0.06 * R), (0.22 * R, 0.10 * R), (0.14 * R, 0.16 * R)], 1.4 * gain, shade(skin, 0.6))
    _line(ctx, [(0.04 * R, -0.04 * R), (0.06 * R, 0.10 * R)], 1.0 + 0.04 * R, mix(skin, (1, 1, 1), 0.2))
    _mouth(ctx, R, vis, corner, sc, gain)


def _mouth(ctx, R, vis, corner, sc, gain=1.0):
    mx, my = 0.22 * R, 0.38 * R - 0.03 * R * corner
    w = 0.28 * R * gain
    if vis not in VISEME and vis != "F":
        _line(ctx, [(mx - w / 2, my - 0.05 * R * corner), (mx, my), (mx + w / 2, my - 0.05 * R * corner)],
              max(2.0, 0.12 * R * gain), (0.18, 0.06, 0.05))
        return
    if vis == "F":
        _poly(ctx, [(mx - 0.13 * R * gain, my - 0.08 * R), (mx + 0.13 * R * gain, my - 0.08 * R),
                    (mx + 0.13 * R * gain, my), (mx - 0.13 * R * gain, my)], TEETH, 0.9)
        ctx.save(); ctx.translate(mx, my + 0.04 * R); ctx.scale(0.15 * R * gain, 0.05 * R * sc)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); _c(ctx, MOUTH_IN); ctx.fill()
        return
    rx, ry = VISEME[vis]
    rx *= R * gain * (1.1 if sc > 1.2 else 1.0)
    ry *= R * gain * sc
    ctx.save(); ctx.translate(mx, my); ctx.scale(rx, max(ry, 0.04 * R))
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); _c(ctx, MOUTH_IN); ctx.fill()
    if vis in ("A", "E") and ry > 0.05 * R:
        _poly(ctx, [(mx - rx * 0.7, my - ry * 0.85), (mx + rx * 0.7, my - ry * 0.85),
                    (mx + rx * 0.7, my - ry * 0.45), (mx - rx * 0.7, my - ry * 0.45)], TEETH, 0)
    if vis == "U":
        _line(ctx, [(mx + rx * 0.5, my - ry * 1.2), (mx + rx * 0.5, my + ry * 1.2)], 1.2, OUTLINE)


# ---------------------------------------------------------------- thân & áo giáp lục
def _torso(ctx, hip, sh, wh, ws, kit, ol):
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    strap = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    body = [(hip[0] - wh, hip[1]), (hip[0] + wh, hip[1]), (sh[0] + ws, sh[1]), (sh[0] - ws, sh[1])]
    _poly(ctx, body, cloth, ol)
    _poly(ctx, [(hip[0] + wh * 0.35, hip[1]), (hip[0] + wh, hip[1]), (sh[0] + ws, sh[1]), (sh[0] + ws * 0.35, sh[1])],
          shade(cloth, 0.70), 0)
    _line(ctx, [(sh[0] - ws * 0.7, sh[1] + 3), (hip[0] - wh * 0.7, hip[1] - 4)], max(1.5, wh * 0.18),
          mix(cloth, (1, 1, 1), 0.20))
    for i in range(1, 5):
        t = i / 5.0
        a = (hip[0] - wh + (sh[0] - ws - hip[0] + wh) * t, hip[1] + (sh[1] - hip[1]) * t)
        b = (hip[0] + wh + (sh[0] + ws - hip[0] - wh) * t, hip[1] + (sh[1] - hip[1]) * t)
        _line(ctx, [a, b], 0.9, shade(cloth, 0.6))
    _poly(ctx, [(hip[0] - wh - 2, hip[1] - 3), (hip[0] + wh + 2, hip[1] - 3),
                (hip[0] + wh + 2, hip[1] + 3), (hip[0] - wh - 2, hip[1] + 3)], strap, ol * 0.8)
    _line(ctx, [(hip[0] - wh, hip[1] - 1), (hip[0] + wh, hip[1] - 1)], 1.2, trim)
    _line(ctx, [(sh[0] - ws + 1, sh[1] + 1), (sh[0] + ws - 1, sh[1] + 1)], 1.6, trim)
    for sx in (-1, 1):
        cx, cy = sh[0] + sx * ws * 0.95, sh[1] - 2
        _circle(ctx, cx, cy, 6.5, cloth, ol * 0.8)
        ctx.arc(cx, cy, 6.5, math.pi, TAU)
        _line(ctx, [(cx - 6, cy), (cx + 6, cy)], 0.9, trim)


# ---------------------------------------------------------------- ngựa
def _horse_leg(ctx, top, a, w, col, ol):
    k = _pt(top, a, 36)
    f = _pt(k, a * 0.5 - 4, 34)
    _limb(ctx, top, k, w, col, ol)
    _limb(ctx, k, f, w * 0.8, col, ol)
    _circle(ctx, k[0], k[1], w * 0.55, shade(col, 0.92), 1.2)
    _poly(ctx, [(f[0] - 3, f[1] - 2), (f[0] + 8, f[1] - 2), (f[0] + 8, f[1] + 2), (f[0] - 3, f[1] + 2)],
          (0.12, 0.08, 0.05), 1.0)


def _horse(ctx, anim, ph, ol):
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (7 if run else 2) * abs(s)
    amp = 36 if run else 18
    dark = shade(COAT, 0.72)
    _shadow(ctx, 0, 0, 120)
    for x, off in ((-44, 0.5), (34, 0.0)):
        _horse_leg(ctx, (x, -68 - bob), amp * math.sin(TAU * (ph + off)), 8, dark, ol)
    _line(ctx, [(-70, -92 - bob), (-96, -80), (-98, -50 + 6 * s), (-92, -40 + 6 * s)], 7, (0.12, 0.08, 0.05))
    ctx.save(); ctx.translate(-5, -92 - bob); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    _c(ctx, COAT); _fillpath(ctx, COAT, ol)
    ctx.save(); ctx.translate(-5, -80 - bob); ctx.scale(1.0, 0.18); ctx.arc(0, 0, 60, 0, TAU); ctx.restore()
    _c(ctx, shade(COAT, 0.7), 0.6); ctx.fill()
    _line(ctx, [(-40, -112 - bob), (30, -116 - bob)], 5, mix(COAT, (1, 1, 1), 0.15))
    nod = 5 * s if run else 0
    _poly(ctx, [(30, -100 - bob), (52, -128 - bob + nod), (66, -146 - bob + nod), (84, -140 - bob + nod),
                (86, -126 - bob + nod), (66, -100 - bob), (56, -84 - bob)], COAT, ol)
    _poly(ctx, [(78, -132 - bob + nod), (98, -122 - bob + nod), (96, -112 - bob + nod), (76, -116 - bob + nod)],
          COAT, ol)
    _poly(ctx, [(64, -150 - bob + nod), (68, -160 - bob + nod), (72, -148 - bob + nod)], COAT, 1.2)
    _line(ctx, [(62, -146 - bob + nod), (36, -102 - bob)], 6, (0.12, 0.08, 0.05))
    _circle(ctx, 88, -124 - bob + nod, 2.0, (0.05, 0.03, 0.02), 0)
    for x, off in ((-38, 0.0), (50, 0.5)):
        _horse_leg(ctx, (x, -68 - bob), amp * math.sin(TAU * (ph + off)), 9, COAT, ol)
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)],
          hex2rgb("#1B5E20"), ol)
    _line(ctx, [(-28, -95 - bob), (22, -95 - bob)], 3, hex2rgb("#FFD54F"))


# ---------------------------------------------------------------- người cưỡi (full)
def _rider(ctx, kit, anim, ph, expr, mouth, ol):
    p = pose(anim, ph, "slash")
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    skin = hex2rgb(kit.get("mau_da", SKIN_DEF))
    pants = shade(cloth, 0.6)
    R = HEAD_R_FULL
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -28)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 15)
    for sg in (0, 1):
        k = (hip[0] + 20, hip[1] + sg * 2); f = (hip[0] + 26, hip[1] + 22 + sg * 2)
        col = pants if sg == 0 else shade(pants, 0.85)
        _limb(ctx, hip, k, 9, col, ol); _limb(ctx, k, f, 8, col, ol)
    eB = _pt(sh, p["armB"][0], 15); hB = _pt(eB, p["armB"][0] + p["armB"][1], 15)
    _limb(ctx, sh, eB, 7, shade(cloth, 0.8), ol); _limb(ctx, eB, hB, 6, shade(cloth, 0.8), ol)
    _weapon_if(ctx, "saber", hB, p["armB"][0] + p["armB"][1], kit, 0, ph)
    _torso(ctx, hip, sh, 11, 9, kit, ol)
    _circle(ctx, head[0], head[1], R, skin, ol)
    hx, hy = head[0], head[1] - HELMET_LIFT * R
    _helmet(ctx, kit.get("mu", "conical_bronze"), hx, hy, kit)
    _poly(ctx, [(head[0] - R * 0.9, head[1] - R * 0.52), (head[0] + R * 0.7, head[1] - R * 0.52),
                (head[0] + R * 0.7, head[1] - R * 0.36), (head[0] - R * 0.9, head[1] - R * 0.36)],
          shade(skin, 0.6), 0)
    ctx.save(); ctx.translate(head[0], head[1])
    _face(ctx, kit, R, expr, mouth, skin, FULL_FACE_GAIN)
    ctx.restore()
    eF = _pt(sh, p["armF"][0], 15); hF = _pt(eF, p["armF"][0] + p["armF"][1], 15)
    _limb(ctx, sh, eF, 7, cloth, ol); _limb(ctx, eF, hF, 6, cloth, ol)
    _circle(ctx, hF[0], hF[1], 3.4, skin, 1.2)
    ctx.restore()


# ---------------------------------------------------------------- bán thân (bust)
def _bust_torso(ctx, hip, sh, wh, ws, kit, ol):
    """thân cận: vai tròn liền thân (không đĩa vai rời), giáp vai lục viền vàng ôm xuống bắp tay, cổ áo viền."""
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    strap = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    y0 = sh[1]
    ctx.new_path()
    ctx.move_to(hip[0] - wh, hip[1])
    ctx.line_to(sh[0] - ws, y0 + 9)
    ctx.curve_to(sh[0] - ws, y0 + 1, sh[0] - ws + 5, y0 - 2, sh[0] - ws + 11, y0 - 2)
    ctx.line_to(sh[0] + ws - 11, y0 - 2)
    ctx.curve_to(sh[0] + ws - 5, y0 - 2, sh[0] + ws, y0 + 1, sh[0] + ws, y0 + 9)
    ctx.line_to(hip[0] + wh, hip[1])
    ctx.close_path()
    _c(ctx, cloth)
    _fillpath(ctx, cloth, ol)
    # bóng bên phải thân (nguồn sáng trái)
    _poly(ctx, [(hip[0] + wh * 0.35, hip[1]), (hip[0] + wh, hip[1]), (sh[0] + ws, y0 + 9), (sh[0] + ws * 0.40, y0 - 2)],
          shade(cloth, 0.72), 0)
    # giáp ngực: các lá giáp ngang
    for i in range(1, 6):
        yy = y0 + 6 + i * 6.0
        if yy > hip[1] - 2:
            break
        f = (yy - y0) / max(1.0, hip[1] - y0)
        half = ws + (wh - ws) * f - 2
        _line(ctx, [(-half, yy), (half, yy)], 0.8, shade(cloth, 0.58))
    # giáp vai: nửa elip ôm mép vai, phủ xuống bắp tay
    for sx in (-1, 1):
        cx, cy = sh[0] + sx * (ws - 4), y0 + 6
        ctx.save(); ctx.translate(cx, cy); ctx.scale(9.0, 8.0)
        ctx.new_path(); ctx.arc(0, 0, 1, math.pi, TAU); ctx.line_to(1, 0.55)
        ctx.curve_to(0.6, 0.85, -0.6, 0.85, -1, 0.55); ctx.close_path()
        ctx.restore()
        _c(ctx, shade(cloth, 0.85))
        _fillpath(ctx, shade(cloth, 0.85), ol * 0.8)
        _line(ctx, [(cx - 8.2, cy + 3.5), (cx + 8.2, cy + 3.5)], 1.1, trim)
    # cổ áo viền vàng và dây giáp chéo
    _line(ctx, [(-6.5, y0 - 1.5), (0, y0 + 4), (6.5, y0 - 1.5)], 1.6, trim)
    _line(ctx, [(-ws * 0.55, y0 + 2), (wh * 0.5, hip[1] - 4)], 1.6, strap)


def _bust(ctx, kit, expr, mouth, ph):
    skin = hex2rgb(kit.get("mau_da", SKIN_DEF))
    ctx.save()
    ctx.scale(3.0, 3.0)
    ol = 0.7
    sway = 0.25 * math.sin(TAU * ph)
    R = 12.0
    # cổ ngắn (tâm đầu cách vai ~1,4R), vai rộng, thân dài xuống dưới để khung cận phủ kín đáy khung
    # mà không phải phóng to cắt mất chóp nón (bản trước: cổ 2R, thân ngắn → cận P41-S03 cắt nón)
    sh = (0.0, -2.0 + sway)
    hip = (0.0, 40.0)
    head = (0.0, -19.0 + sway * 0.5)
    # cổ trước, rồi thân (vai thấp hơn đầu, không che mặt)
    _poly(ctx, [(-5, head[1] + 8), (5, head[1] + 8), (6, sh[1] + 2), (-6, sh[1] + 2)], skin, ol)
    _poly(ctx, [(-5, head[1] + 8), (5, head[1] + 8), (6, head[1] + 14), (-5, head[1] + 14)],
          shade(skin, 0.65), 0)                      # bóng cằm đổ lên cổ
    _bust_torso(ctx, hip, sh, 19, 22, kit, ol)
    _circle(ctx, head[0], head[1], R, skin, ol)
    # bóng mũ đổ xuống trán
    _poly(ctx, [(-R * 0.9, head[1] - R * 0.52), (R * 0.9, head[1] - R * 0.52),
                (R * 0.85, head[1] - R * 0.34), (-R * 0.85, head[1] - R * 0.34)], shade(skin, 0.6), 0)
    _helmet(ctx, kit.get("mu", "conical_bronze"), head[0], head[1] - HELMET_LIFT * R, kit)
    ctx.save(); ctx.translate(head[0], head[1])
    _face(ctx, kit, R, expr, mouth, skin, 1.2)
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- API
def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ NV149. Xem mô tả trong docstring đầu module."""
    if expr not in EXPR:
        expr = "neutral"
    if view == "bust":
        return _bust(ctx, kit, expr, mouth, ph)
    ol = 2.0
    if anim == "dead":
        ctx.save(); ctx.translate(0, -20); ctx.rotate(-math.pi / 2)
        _horse(ctx, "idle", 0.0, ol)
        ctx.restore()
        ctx.save(); ctx.translate(-60, -20); ctx.rotate(-math.pi / 2)
        _rider(ctx, kit, "dead", 0.0, "fear", mouth, ol)
        ctx.restore()
        return
    run_anim = anim if anim in ("walk", "run", "attack", "idle") else "idle"
    _horse(ctx, run_anim, ph, ol)
    ctx.save(); ctx.translate(-4, -72)
    if anim == "die":
        _rider(ctx, kit, "die", ph, expr if expr != "neutral" else "fear", mouth, ol)
    else:
        _rider(ctx, kit, "attack" if anim == "attack" else run_anim, ph, expr, mouth, ol)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
