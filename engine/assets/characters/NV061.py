# -*- coding: utf-8 -*-
"""NV061 – Đinh Tiên Hoàng (Đinh Bộ Lĩnh), hoàng đế hồi tưởng, 979–980.
Cờ lau, giáp đỏ, kiếm, cưỡi ngựa. Vẽ bằng pycairo theo phong cách cắt giấy."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix,
                        OUTLINE, pose, draw_horse, draw_human)

META = {"id": "NV061", "ten": "Đinh Tiên Hoàng (Đinh Bộ Lĩnh)", "height": 1.0}

TAU = math.tau
ARMOR = hex2rgb("#A93226")
SKIN = (0.80, 0.58, 0.38)
INK = (0.12, 0.07, 0.05)
LIPS = (0.62, 0.30, 0.24)
LIP_HI = (0.92, 0.66, 0.56)
MOUTH_IN = (0.24, 0.07, 0.06)
BRONZE = (0.64, 0.50, 0.24)
HAIR = (0.07, 0.05, 0.04)
SHADOW_SKIN = (0.52, 0.34, 0.22)
HEAD_SCALE_FULL = 1.3
MOUTH_SCALE = 1.3      # khẩu hình phóng to để đọc được ở cỡ nhỏ

EXPR = {
    "neutral":    dict(eye=1.0,  brow="flat",  by=-4.6, corner=0.0,  tilt=0.0),
    "angry":      dict(eye=0.65, brow="angry", by=-4.4, corner=-0.8, tilt=-2.0),
    "determined": dict(eye=0.85, brow="heavy", by=-4.5, corner=-0.2, tilt=-1.0),
    "sad":        dict(eye=0.9,  brow="sad",   by=-4.5, corner=-1.0, tilt=2.5),
    "shout":      dict(eye=1.25, brow="angry", by=-5.0, corner=0.0,  tilt=-3.0),
    "smile":      dict(eye=0.45, brow="arch",  by=-5.0, corner=1.0,  tilt=1.5),
    "fear":       dict(eye=1.4,  brow="fear",  by=-5.6, corner=-0.4, tilt=-1.5),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, lw=0.0, alpha=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, alpha)
    if lw > 0:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, p, q, w, rgb):
    ctx.set_line_cap(1); ctx.set_line_width(w); _c(ctx, rgb)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _curve(ctx, pts, w, rgb):
    ctx.move_to(*pts[0]); ctx.curve_to(*pts[1], *pts[2], *pts[3])
    ctx.set_line_cap(1); ctx.set_line_width(w); _c(ctx, rgb); ctx.stroke()


# ---------------------------------------------------------------- mặt (bán kính đầu = 10)
def _brow(ctx, x, y, style):
    if style == "angry":
        _line(ctx, (x - 2.2, y - 1.0), (x + 2.0, y + 0.9), 1.1, INK)
    elif style == "sad":
        _line(ctx, (x - 2.2, y + 0.9), (x + 2.0, y - 1.0), 1.0, INK)
    elif style == "fear":
        _curve(ctx, [(x - 2.1, y + 0.4), (x - 1.0, y - 1.8), (x + 1.0, y - 1.8), (x + 2.1, y - 0.3)], 0.9, INK)
    elif style == "arch":
        _curve(ctx, [(x - 2.1, y + 0.3), (x - 0.8, y - 1.6), (x + 0.8, y - 1.6), (x + 2.1, y + 0.1)], 0.9, INK)
    elif style == "heavy":
        _line(ctx, (x - 2.3, y), (x + 2.1, y), 1.8, INK)
    else:
        _line(ctx, (x - 2.1, y), (x + 2.1, y), 1.0, INK)


def _eye(ctx, x, y, expr, e):
    if expr == "smile":
        _curve(ctx, [(x - 1.6, y + 0.3), (x - 0.6, y - 1.8), (x + 0.6, y - 1.8), (x + 1.6, y + 0.3)], 0.9, INK)
        return
    ry = 1.25 * e["eye"]
    _ell(ctx, x, y, 1.9, ry, (0.98, 0.96, 0.92), lw=0.4)
    _ell(ctx, x + 0.6, y + 0.15, 1.0, 1.0 * min(1.1, e["eye"]), INK)
    _ell(ctx, x + 0.25, y - 0.35, 0.35, 0.35, (1, 1, 1))
    _curve(ctx, [(x - 1.9, y - 0.2), (x - 0.8, y - ry - 0.6), (x + 0.8, y - ry - 0.6), (x + 1.9, y - 0.2)], 0.7, INK)
    if expr in ("angry", "determined", "sad", "shout"):
        tilt = -0.8 if expr == "sad" else 0.9
        _poly(ctx, [(x - 2.1, y - 1.6), (x + 2.1, y - 1.6 + tilt), (x + 2.1, y - 0.5 + tilt),
                    (x - 2.1, y - 0.5 - tilt)], SKIN, outline=False)
        _line(ctx, (x - 2.0, y - 0.5 - tilt), (x + 2.0, y - 0.5 + tilt), 0.7, INK)


def _mouth(ctx, viseme, expr, e):
    ctx.save()
    mx, my = 4.6, 5.2
    ctx.translate(mx, my); ctx.scale(MOUTH_SCALE, MOUTH_SCALE); ctx.translate(-mx, -my)
    corner = e["corner"]
    if expr == "shout":
        _ell(ctx, mx, my + 0.2, 2.6, 3.2, MOUTH_IN, lw=0.4)
        _ell(ctx, mx + 0.2, my + 1.8, 1.5, 0.9, (0.8, 0.35, 0.35))
        ctx.restore(); return
    if expr == "fear" and viseme in ("X", "I", "E"):
        viseme = "O"
    if viseme == "A":
        _ell(ctx, mx, my + 0.3, 2.5, 3.0, MOUTH_IN, lw=0.5)
        _ell(ctx, mx + 0.2, my + 1.6, 1.4, 0.8, (0.78, 0.36, 0.36))
    elif viseme == "E":
        _ell(ctx, mx, my + 0.2, 2.6, 1.9, MOUTH_IN, lw=0.5)
        _ell(ctx, mx, my - 0.9, 1.7, 0.5, (0.97, 0.96, 0.92))
    elif viseme == "I":
        _ell(ctx, mx, my, 3.4, 1.1, MOUTH_IN, lw=0.4)
        _line(ctx, (mx - 3.2, my - 0.6 - corner * 0.6), (mx - 3.7, my - 1.1 - corner * 0.7), 0.6, LIPS)
        _line(ctx, (mx + 3.2, my - 0.6 - corner * 0.6), (mx + 3.7, my - 1.1 - corner * 0.7), 0.6, LIPS)
    elif viseme == "O":
        _ell(ctx, mx, my, 2.2, 2.4, MOUTH_IN, lw=0.5)
        _ell(ctx, mx, my + 1.0, 1.2, 0.6, (0.7, 0.3, 0.3))
    elif viseme == "U":
        _ell(ctx, mx + 0.6, my, 1.8, 2.0, LIPS, lw=0.5)
        _ell(ctx, mx + 0.6, my, 1.1, 1.2, MOUTH_IN)
        _ell(ctx, mx + 0.6, my - 1.0, 0.9, 0.35, LIP_HI, alpha=0.8)
    elif viseme == "F":
        _ell(ctx, mx, my + 1.2, 2.7, 1.2, LIPS, lw=0.4)
        _poly(ctx, [(mx - 2.4, my - 0.9), (mx + 2.4, my - 0.9), (mx + 2.4, my + 0.4), (mx - 2.4, my + 0.4)],
              (0.97, 0.96, 0.92), outline=False)
        _line(ctx, (mx - 2.4, my + 0.5), (mx + 2.4, my + 0.5), 0.45, INK)
    else:
        _ell(ctx, mx, my + 0.2, 2.5, 0.9, LIPS, lw=0.4)
        _line(ctx, (mx - 2.7, my - corner * 0.4), (mx + 2.7, my + corner * 0.4), 0.7, INK)
        _line(ctx, (mx - 2.9, my - 0.2 - corner * 0.6), (mx - 2.6, my - corner * 0.4), 0.5, INK)
        _line(ctx, (mx + 2.9, my + 0.2 + corner * 0.6), (mx + 2.6, my + corner * 0.4), 0.5, INK)
    ctx.restore()


def _face(ctx, expr, viseme):
    """Đầu hướng sang phải, tâm ở gốc, bán kính 10. Ánh sáng từ trên-trái."""
    e = EXPR.get(expr, EXPR["neutral"])
    ctx.save(); ctx.rotate(math.radians(e["tilt"]))
    # tai bên trái (phía sau đầu), vẽ trước đĩa mặt
    _ell(ctx, -8.6, 0.8, 2.4, 3.0, shade(SKIN, 0.8), lw=0.8)
    _ell(ctx, -8.4, 0.9, 1.1, 1.6, shade(SKIN, 0.6), alpha=0.6)
    # tóc chỏm phía sau và trên đỉnh
    _ell(ctx, -6.6, -4.2, 4.2, 4.0, HAIR, lw=0.5)
    _ell(ctx, -3.0, -7.4, 4.0, 2.2, HAIR, lw=0.4)
    _ell(ctx, 0, 0, 10, 10, shade(SKIN, 0.68), lw=0.8)
    _ell(ctx, -0.9, -0.9, 8.9, 8.9, SKIN)
    _ell(ctx, -4.2, -4.0, 2.8, 2.0, (1, 0.93, 0.80), alpha=0.25)
    _ell(ctx, 2.5, 7.0, 5.0, 2.2, SHADOW_SKIN, alpha=0.35)
    _ell(ctx, -2.8, 1.2, 1.9, 2.5, shade(SKIN, 0.85), lw=0.5)
    _brow(ctx, 1.6, e["by"], e["brow"])
    _brow(ctx, 5.8, e["by"] - 0.1, e["brow"])
    _eye(ctx, 1.6, -1.8, expr, e)
    _eye(ctx, 5.6, -1.8, expr, e)
    _ell(ctx, 4.2, 0.5, 0.9, 1.6, shade(SKIN, 0.72), alpha=0.5)
    _curve(ctx, [(6.8, -1.2), (8.4, 0.0), (8.6, 1.6), (6.8, 2.4)], 0.7, shade(SKIN, 0.55))
    _curve(ctx, [(3.6, 3.4), (5.0, 2.6), (6.2, 2.7), (7.0, 3.0)], 0.9, HAIR)
    _line(ctx, (4.0, 4.4), (6.0, 4.3), 0.5, shade(SKIN, 0.6))
    if expr in ("smile", "shout"):
        _ell(ctx, 3.6, 3.0, 1.6, 1.0, (0.85, 0.35, 0.3), alpha=0.38)
    _mouth(ctx, viseme, expr, e)
    ctx.restore()


def _helmet(ctx, kit):
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    _poly(ctx, [(-11, -5), (10, -6), (8, -11), (0, -20), (-9, -12)], BRONZE, lw=0.8)
    _poly(ctx, [(0, -20), (8, -11), (2, -11)], shade(BRONZE, 0.7), outline=False)
    _poly(ctx, [(-10.5, -8.5), (9.5, -9.5), (9.0, -11), (-10.0, -10.0)], trim, lw=0.4)
    _ell(ctx, 0, -20.5, 1.3, 1.3, trim, lw=0.4)
    _ell(ctx, -4.5, -13.0, 2.0, 1.2, (1, 1, 1), alpha=0.25)
    _ell(ctx, 0, -9.6, 1.1, 1.1, (0.85, 0.12, 0.10), lw=0.3)


def _head(ctx, kit, expr, viseme):
    _face(ctx, expr, viseme)
    _helmet(ctx, kit)


# ---------------------------------------------------------------- toàn thân
def _flag(ctx, kit, ph, bob):
    flag = hex2rgb(kit.get("mau_co", "#E65100"))
    x0, top = -40, -240 - bob
    _seg(ctx, (x0, -100 - bob), (x0, top), 3.5, (0.42, 0.28, 0.16))
    w = math.sin(TAU * ph) * 4
    ctx.move_to(x0, top)
    ctx.curve_to(x0 - 12, top + w, x0 - 25, top - w, x0 - 40, top + w)
    ctx.line_to(x0 - 40, top + 50 + w)
    ctx.curve_to(x0 - 25, top + 50 - w, x0 - 12, top + 50 + w, x0, top + 50)
    ctx.close_path(); _c(ctx, flag); ctx.fill_preserve()
    ctx.set_line_width(1.5); _c(ctx, OUTLINE); ctx.stroke()
    for i in range(5):
        xx = x0 - 5 - i * 7
        _line(ctx, (xx, top + 50 + w * 0.5), (xx - 1.5, top + 58 + w * 0.5), 1.2, (0.98, 0.82, 0.45))


def _shadow(ctx, rx, ry=9):
    ctx.save(); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.30); ctx.fill()


def _neck(ctx):
    # cổ nối đầu với thân (toạ độ cục bộ của đầu)
    _seg(ctx, (1, 8), (-2, 20), 9, shade(SKIN, 0.8))
    _seg(ctx, (2, 9), (0, 20), 4, shade(SKIN, 0.9), outline=False)


def _full(ctx, kit, anim, ph, expr, viseme):
    if anim in ("die", "dead"):
        _shadow(ctx, 60)
        p = pose(anim, ph, "slash")
        draw_human(ctx, kit, "sword_shield", anim, ph, 1.0)
        ctx.save()
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
        ctx.translate(0, -92); ctx.scale(HEAD_SCALE_FULL, HEAD_SCALE_FULL)
        _neck(ctx)
        _head(ctx, kit, "sad" if anim == "dead" else expr, viseme)
        ctx.restore()
        return
    hanim = anim if anim in ("idle", "walk", "run", "attack") else "idle"
    s = math.sin(TAU * ph)
    run = hanim in ("run", "attack")
    bob = (6 if run else 2) * abs(s)
    p = pose(hanim, ph, "slash")
    _shadow(ctx, 95)
    _flag(ctx, kit, ph, bob)
    draw_horse(ctx, kit, hanim, ph, rider_unit="sword_shield")
    lean = math.radians(p["lean"])
    hx = -4 - 42 * math.sin(lean)
    hy = -70 - bob - 28 - 42 * math.cos(lean)
    ctx.save()
    ctx.translate(hx, hy)
    ctx.scale(HEAD_SCALE_FULL, HEAD_SCALE_FULL)
    _neck(ctx)
    _head(ctx, kit, expr, viseme)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh nửa người
def _arm(ctx, x, sgn, cloth):
    _poly(ctx, [(x - 9, -34), (x + 9, -34), (x + 10 * sgn * 0.2 + 8, 6), (x - 8, 6)],
          shade(ARMOR, 0.9 if sgn < 0 else 0.7), lw=2.0)
    _ell(ctx, x, 7, 8, 5, shade(SKIN, 0.9), lw=1.5)


def _bust(ctx, kit, ph, expr, viseme):
    bob = 1.2 * math.sin(TAU * ph)
    ctx.save(); ctx.translate(0, bob)
    cloth = hex2rgb(kit.get("mau_ao", "#B26A00"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    _ell(ctx, 0, 12, 70, 6, (0, 0, 0), alpha=0.28)
    _poly(ctx, [(-8, -36), (8, -36), (9, -22), (-9, -22)], shade(SKIN, 0.82), lw=1.5)
    _poly(ctx, [(-8, -36), (8, -36), (8, -30), (-8, -30)], shade(SKIN, 0.55), outline=False)
    torso = [(-62, 8), (-60, -24), (-40, -40), (0, -44), (40, -40), (60, -24), (62, 8)]
    _poly(ctx, torso, ARMOR, lw=2.4)
    _poly(ctx, [(-58, -22), (-40, -40), (-16, -34), (-24, -2), (-56, 2)], shade(ARMOR, 1.18), outline=False)
    _poly(ctx, [(16, -38), (40, -40), (60, -24), (62, 8), (28, 8)], shade(ARMOR, 0.62), outline=False)
    for y in (-14, 0):
        _line(ctx, (-54, y), (54, y), 1.6, trim)
        _line(ctx, (-54, y - 0.9), (54, y - 0.9), 0.6, shade(trim, 1.15))
    _line(ctx, (0, -36), (0, 6), 1.2, shade(ARMOR, 0.7))
    _arm(ctx, -56, -1, cloth)
    _arm(ctx, 56, 1, cloth)
    _poly(ctx, [(-66, -30), (-40, -44), (-42, -34), (-64, -22)], shade(ARMOR, 1.1), lw=1.8)
    _poly(ctx, [(66, -30), (40, -44), (42, -34), (64, -22)], shade(ARMOR, 0.75), lw=1.8)
    _ell(ctx, 0, -18, 6, 6, trim, lw=1.2)
    _poly(ctx, [(-16, -42), (16, -42), (10, -30), (-10, -30)], cloth, lw=1.5)
    ctx.save(); ctx.translate(0, -70); ctx.scale(2.8, 2.8)
    _head(ctx, kit, expr, viseme)
    ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân trên ngựa, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead. expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    k2 = dict(kit)
    k2["mau_giap"] = "#A93226"
    k2["mu"] = kit.get("mu", "conical_bronze")
    k2.setdefault("khien", "rattan_round")
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, k2, ph, expr, mouth)
    else:
        _full(ctx, k2, anim, ph, expr, mouth)
    ctx.restore()
