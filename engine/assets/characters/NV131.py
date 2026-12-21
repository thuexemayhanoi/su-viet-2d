# -*- coding: utf-8 -*-
"""NV131 Nguyễn Cảnh Chân — Tướng Hậu Trần (1407–1409), giáp lam, cầm giáo, cưỡi ngựa trắng.
Gốc tọa độ: chạm đất (view full) hoặc giữa ngực (view bust). Quay mặt sang phải."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        pose, draw_human, draw_horse, _helmet)

META = {"id": "NV131", "ten": "Nguyễn Cảnh Chân", "height": 1.0}

TAU = math.tau
DARK = (0.12, 0.08, 0.06)
BEARD = (0.20, 0.16, 0.13)
BEARD_HI = (0.34, 0.28, 0.24)
MOUTH_IN = (0.40, 0.11, 0.10)
LIP = (0.55, 0.30, 0.24)
TEETH = (0.96, 0.95, 0.90)
SCLERA = (0.97, 0.95, 0.90)
IRIS = (0.10, 0.07, 0.05)
BUST_S = 2.7
HEAD_R = 9.5
LIGHT = (1.0, 0.97, 0.90)
HAT_LIFT = -4.5

# (lông mày trong, lông mày ngoài, độ mở mắt, độ cong miệng, độ há miệng)
EXPR = {
    "neutral":    (-0.36, -0.40, 0.85, 0.0, 0.0),
    "angry":      (-0.10, -0.62, 0.60, -0.7, 0.0),
    "determined": (-0.20, -0.50, 0.70, -0.1, 0.0),
    "sad":        (-0.56, -0.24, 0.75, -0.8, 0.0),
    "shout":      (-0.50, -0.58, 1.00, 0.0, 0.85),
    "smile":      (-0.40, -0.42, 0.60, 0.9, 0.0),
    "fear":       (-0.60, -0.60, 1.00, -0.2, 0.40),
    "dead":       (-0.46, -0.26, 0.15, -0.5, 0.0),
}

VISEME = {"A": (0.30, 0.32), "E": (0.34, 0.17), "I": (0.36, 0.07),
          "O": (0.18, 0.22), "U": (0.14, 0.15)}
MOUTHS = ("X", "A", "E", "I", "O", "U", "F")


def _ellipse(ctx, cx, cy, rx, ry, rgb, lw=1.2, outline=True):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(max(rx, 1e-3), max(ry, 1e-3))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgb(*rgb)
    if outline and lw > 0:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _mouth_pos(R):
    return 0.26 * R, 0.44 * R


def _mouth_backdrop(ctx, R, mouth, t, skin):
    """Mảng da mềm quanh miệng (không viền) để miệng không bị râu nuốt."""
    mx, my = _mouth_pos(R)
    if mouth in VISEME:
        rx, ry = VISEME[mouth]
        w, h = (rx + 0.20) * R, (ry + 0.15) * R
    elif mouth == "F":
        w, h = 0.40 * R, 0.24 * R
    else:
        w, h = 0.40 * R, (0.16 + 0.14 * t[4]) * R
    _ellipse(ctx, mx, my, w, h, shade(skin, 0.90), outline=False)


def _mouth(ctx, R, mouth, t):
    m, op = t[3], t[4]
    mx, my = _mouth_pos(R)
    lw = max(1.2, 0.10 * R)
    if mouth == "F":                      # răng trên chạm môi dưới
        _poly(ctx, [(mx - 0.20 * R, my - 0.12 * R), (mx + 0.18 * R, my - 0.12 * R),
                    (mx + 0.18 * R, my - 0.02 * R), (mx - 0.20 * R, my - 0.02 * R)],
              TEETH, outline=False)
        _ellipse(ctx, mx, my + 0.04 * R, 0.21 * R, 0.09 * R, LIP, lw=1.0)
        _seg(ctx, (mx - 0.25 * R, my - 0.02 * R), (mx + 0.25 * R, my - 0.02 * R),
             max(1.3, 0.07 * R), DARK, outline=False)
        return
    if mouth in VISEME:
        rx, ry = VISEME[mouth]
        if mouth == "I":
            _poly(ctx, [(mx - 0.26 * R, my - 0.05 * R), (mx + 0.26 * R, my - 0.05 * R),
                        (mx + 0.26 * R, my + 0.02 * R), (mx - 0.26 * R, my + 0.02 * R)],
                  TEETH, outline=False)
            _seg(ctx, (mx - 0.34 * R, my + 0.03 * R), (mx + 0.34 * R, my + 0.03 * R),
                 max(1.5, 0.10 * R), DARK, outline=False)
        else:
            if mouth in ("O", "U"):       # môi tròn/chu viền sáng
                dx = 0.02 * R if mouth == "U" else 0
                pad = 0.07 if mouth == "U" else 0.05
                _ellipse(ctx, mx + dx, my, (rx + pad) * R, (ry + 0.05) * R, LIP, lw=0.9)
                _ellipse(ctx, mx + dx, my, rx * R, ry * R, MOUTH_IN, lw=0.8)
            else:
                _ellipse(ctx, mx, my, rx * R, ry * R, MOUTH_IN, lw=1.0)
                _poly(ctx, [(mx - rx * R * 0.7, my - ry * R * 0.9), (mx + rx * R * 0.7, my - ry * R * 0.9),
                            (mx + rx * R * 0.7, my - ry * R * 0.5), (mx - rx * R * 0.7, my - ry * R * 0.5)],
                      TEETH, outline=False)
                _ellipse(ctx, mx, my + ry * R * 0.55, rx * R * 0.5, ry * R * 0.3,
                         (0.75, 0.32, 0.30), outline=False)   # lưỡi
        return
    if op > 0.1:
        _ellipse(ctx, mx, my, 0.19 * R, (0.10 + 0.16 * op) * R, MOUTH_IN, lw=1.0)
        if op > 0.5:
            _poly(ctx, [(mx - 0.15 * R, my - 0.12 * R * op), (mx + 0.15 * R, my - 0.12 * R * op),
                        (mx + 0.15 * R, my - 0.04 * R * op), (mx - 0.15 * R, my - 0.04 * R * op)],
                  TEETH, outline=False)
        return
    mw = 0.28 * R
    ends = my - m * 0.16 * R
    ctx.move_to(mx - mw, ends)
    ctx.curve_to(mx - mw / 3, my + 0.07 * R, mx + mw / 3, my + 0.07 * R, mx + mw, ends)
    ctx.set_line_width(lw)
    ctx.set_source_rgb(*DARK)
    ctx.stroke()


def _eye(ctx, R, ex, ey, eye, sad=0.0):
    rx, ry = 0.18 * R, 0.16 * R
    if eye < 0.3:                          # mắt nhắm: một nét cong
        ctx.move_to(ex - rx, ey - 0.02 * R)
        ctx.curve_to(ex - rx * 0.4, ey + 0.09 * R, ex + rx * 0.4, ey + 0.09 * R, ex + rx, ey - 0.02 * R)
        ctx.set_line_width(max(1.4, 0.09 * R))
        ctx.set_source_rgb(*DARK)
        ctx.stroke()
        return
    oh = max(0.35, eye)
    _ellipse(ctx, ex, ey, rx, ry * oh, SCLERA, lw=0.45)
    _circle(ctx, ex + 0.05 * R, ey + 0.02 * R, 0.085 * R * oh, IRIS, outline=False)
    _circle(ctx, ex + 0.08 * R, ey - 0.01 * R, 0.025 * R, (1, 1, 1), outline=False)
    # mí trên: nét cong mảnh theo mép trên của mắt (rev 2, 21/12): bản cũ là thanh đậm 1,8 + viền 0,9 + vạch xám
    # dưới mắt, hai mắt thành khung như đeo kính (GOM_LOI #28, P34 cận ~1120 s); nét theo NV130 (viền 0,45, mí 0,6)
    ctx.save()
    ctx.translate(ex, ey)
    ctx.rotate(-0.12 * sad)
    ctx.scale(rx * 1.04, ry * oh * 1.04)
    ctx.arc(0, 0, 1, math.pi * 1.08, math.pi * 1.92)
    ctx.restore()
    ctx.set_line_width(0.6)
    ctx.set_source_rgb(*DARK)
    ctx.stroke()


def _face(ctx, R, expr, mouth, skin):
    """Vẽ mặt. Gốc là tâm đầu, hướng mặt sang phải. Ánh sáng từ trên-trái."""
    t = EXPR.get(expr, EXPR["neutral"])
    b_in, b_out, eye, _, _ = t
    _poly(ctx, [(0.34 * R, -0.25 * R), (0.85 * R, 0.10 * R), (0.74 * R, 0.85 * R), (0.34 * R, 0.62 * R)],
          shade(skin, 0.80), outline=False)
    _ellipse(ctx, -0.30 * R, -0.36 * R, 0.24 * R, 0.09 * R, mix(skin, LIGHT, 0.40), outline=False)
    _ellipse(ctx, -0.28 * R, 0.22 * R, 0.16 * R, 0.12 * R, mix(skin, (0.85, 0.35, 0.25), 0.18), outline=False)  # gò má
    _poly(ctx, [(-0.80 * R, -0.52 * R), (0.80 * R, -0.52 * R), (0.80 * R, -0.36 * R), (-0.80 * R, -0.30 * R)],
          shade(skin, 0.62), outline=False)
    _poly(ctx, [(-0.44 * R, 0.56 * R), (-0.22 * R, 0.82 * R), (0.02 * R, 1.00 * R),
                (0.26 * R, 0.86 * R), (0.42 * R, 0.56 * R), (0.20 * R, 0.66 * R),
                (0.02 * R, 0.70 * R), (-0.20 * R, 0.66 * R)],
          BEARD, lw=max(0.6, 0.05 * R))
    _poly(ctx, [(0.02 * R, 0.76 * R), (0.26 * R, 0.86 * R), (0.42 * R, 0.56 * R), (0.20 * R, 0.66 * R)],
          shade(BEARD, 0.7), outline=False)
    _seg(ctx, (-0.46 * R, 0.40 * R), (-0.40 * R, 0.62 * R), max(1.2, 0.07 * R), BEARD, outline=False)
    _seg(ctx, (0.48 * R, 0.40 * R), (0.42 * R, 0.60 * R), max(1.2, 0.07 * R), BEARD, outline=False)
    _poly(ctx, [(0.02 * R, 0.26 * R), (0.42 * R, 0.18 * R), (0.40 * R, 0.25 * R), (0.10 * R, 0.32 * R)],
          BEARD_HI, lw=0.5)
    _mouth_backdrop(ctx, R, mouth, t, skin)
    lw = max(1.6, 0.14 * R)
    _seg(ctx, (-0.36 * R, b_out * R), (0.04 * R, b_in * R), lw, DARK, outline=False)
    _seg(ctx, (0.28 * R, b_in * R), (0.58 * R, b_out * R), lw, DARK, outline=False)
    sad = 1.0 if expr in ("sad", "dead") else 0.0
    _eye(ctx, R, -0.12 * R, 0.04 * R, eye, sad=sad)
    _eye(ctx, R, 0.36 * R, 0.04 * R, eye, sad=sad)
    _seg(ctx, (0.12 * R, -0.06 * R), (0.22 * R, 0.18 * R), max(1.0, 0.07 * R), shade(skin, 0.7), outline=False)
    _seg(ctx, (0.16 * R, 0.22 * R), (0.29 * R, 0.21 * R), max(1.0, 0.06 * R), shade(skin, 0.55), outline=False)
    _seg(ctx, (0.30 * R, 0.28 * R), (0.46 * R, 0.40 * R), max(0.9, 0.05 * R), shade(skin, 0.6), outline=False)
    _mouth(ctx, R, mouth, t)


def _hat_shade(ctx, kit):
    """Mặt tối bên phải và vệt sáng bên trái của nón (nguồn sáng trên-trái)."""
    metal = hex2rgb(kit.get("mau_giap", "#777777"))
    base = mix(metal, (0.8, 0.6, 0.2), 0.45)
    hy = HAT_LIFT
    _poly(ctx, [(0, hy - 22), (15, hy - 3), (0, hy - 3)], shade(base, 0.72), outline=False)
    _seg(ctx, (-3, hy - 17), (-11, hy - 5), 1.6, mix(base, LIGHT, 0.4), outline=False)
    _seg(ctx, (-15, hy - 3), (15, hy - 3), 2, hex2rgb(kit.get("mau_vien", "#ffcc00")), outline=False)


def _ground(ctx, rx, dx=8):
    ctx.save()
    ctx.translate(dx, 0)
    ctx.scale(rx, rx * 0.16)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.22)
    ctx.fill()


def _seat_head(anim, ph):
    p = pose("attack" if anim == "attack" else "idle", ph, "thrust")
    sh = _pt((0, -28), 180 + p["lean"], 30)
    return _pt(sh, 180 + p["lean"], 12)


def _stand_head(anim, ph):
    p = pose(anim, ph, "thrust")
    hip = (0, -50 - p["bob"])
    sh = _pt(hip, 180 + p["lean"], 30)
    return _pt(sh, 180 + p["lean"], 12), p


def _bighead(ctx, kit, skin, expr, mouth, k=1.18):
    """Đầu phóng to nhẹ phủ lên đầu của rig để mặt đọc được ở cỡ nhỏ."""
    ctx.save()
    ctx.scale(k, k)
    _circle(ctx, 0, 0, HEAD_R, skin, lw=0.9)
    pts = [(0.0, 0.0)] + [(HEAD_R * math.cos(a), HEAD_R * math.sin(a))
                          for a in [math.radians(d) for d in range(-80, 91, 20)]]
    _poly(ctx, pts, shade(skin, 0.82), outline=False)
    _face(ctx, HEAD_R, expr, mouth, skin)
    _helmet(ctx, kit.get("mu", "conical_bronze"), 0, HAT_LIFT, kit)
    _hat_shade(ctx, kit)
    ctx.restore()


def _full(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#c68e5a"))
    if anim in ("die", "dead"):
        _ground(ctx, 46)
        ctx.save()
        ctx.translate(0, 5)                      # nằm sát mặt đất
        draw_human(ctx, kit, "civilian", anim, ph, 1.0, cape=True, beard=True)
        head, p = _stand_head(anim, ph)
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
        ctx.translate(*head)
        ex = "dead" if (anim == "dead" or ph > 0.5) else "fear"
        _bighead(ctx, kit, skin, ex, "X", 1.1)
        ctx.restore()
        return
    horse_anim = {"attack": "attack", "run": "run", "walk": "walk"}.get(anim, "idle")
    run = horse_anim in ("run", "attack")
    _ground(ctx, 118)
    draw_horse(ctx, kit, horse_anim, ph, rider_unit="spear", general=True)
    bob = (6 if run else 2) * abs(math.sin(TAU * ph))
    nod = (2.0 * math.sin(TAU * ph * 2)) if run else 0.0
    head = _seat_head(anim, ph)
    ctx.save()
    ctx.translate(-4, -70 - bob + nod)
    ctx.translate(*head)
    _bighead(ctx, kit, skin, expr, mouth)
    ctx.restore()


def _bust(ctx, kit, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#c68e5a"))
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    armor = hex2rgb(kit.get("mau_giap", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    sash = hex2rgb(kit.get("mau_dai") or kit.get("mau_co", "#aa2222"))
    ctx.save()
    ctx.translate(14, 84)
    ctx.scale(90, 9)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.28)
    ctx.fill()
    body = [(-80, 40), (-82, 4), (-74, -20), (-54, -36), (-20, -42), (20, -42),
            (54, -36), (74, -20), (82, 4), (80, 40)]
    _poly(ctx, body, cloth, lw=2.2)
    _poly(ctx, [(22, -42), (54, -36), (74, -20), (82, 4), (80, 40), (22, 40)],
          shade(cloth, 0.70), outline=False)
    _seg(ctx, (-62, -24), (-40, -34), 4, mix(cloth, LIGHT, 0.35), outline=False)
    _seg(ctx, (-79, 2), (-72, -18), 2.5, mix(cloth, LIGHT, 0.25), outline=False)
    _poly(ctx, [(-30, -32), (30, -32), (24, 22), (-24, 22)], armor, lw=2)
    for i in range(1, 4):
        _seg(ctx, (-28 + i * 6, -28), (-22 + i * 6, 18), 1.5, shade(armor, 0.7), outline=False)
    _seg(ctx, (-30, -32), (30, -32), 2.5, trim, outline=False)
    _poly(ctx, [(-76, -18), (-24, -40), (-22, -22), (-72, -4)], armor, lw=2)
    _poly(ctx, [(76, -18), (24, -40), (22, -22), (72, -4)], shade(armor, 0.75), lw=2)
    _seg(ctx, (-78, 30), (78, 30), 7, sash, outline=False)
    _seg(ctx, (-78, 38), (78, 38), 2, OUTLINE, outline=False)
    _poly(ctx, [(-13, -44), (13, -44), (13, -26), (-13, -26)], skin, lw=1.5)
    _poly(ctx, [(4, -42), (13, -42), (13, -26), (4, -26)], shade(skin, 0.8), outline=False)
    # bóng cằm đổ xuống cổ
    _poly(ctx, [(-13, -44), (13, -44), (13, -37), (0, -33), (-13, -38)], shade(skin, 0.6), outline=False)
    ctx.save()
    ctx.translate(0, -68)
    ctx.scale(BUST_S, BUST_S)
    _circle(ctx, -9.2, 1.0, 2.4, skin, lw=0.6)
    _circle(ctx, 0, 0, HEAD_R, skin, lw=0.7)
    pts = [(0.0, 0.0)] + [(HEAD_R * math.cos(a), HEAD_R * math.sin(a))
                          for a in [math.radians(d) for d in range(-80, 91, 20)]]
    _poly(ctx, pts, shade(skin, 0.82), outline=False)
    _helmet(ctx, kit.get("mu", "conical_bronze"), 0, HAT_LIFT, kit)
    _hat_shade(ctx, kit)
    _face(ctx, HEAD_R, expr, mouth, skin)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ NV131. view: full | bust. anim: idle|walk|run|attack|die|dead.
    expr: neutral|angry|determined|sad|shout|smile|fear|dead. mouth: X|A|E|I|O|U|F."""
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in MOUTHS:
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
