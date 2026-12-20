# -*- coding: utf-8 -*-
"""NV177 - Lê Chiêu Thống (1788), vua Lê cầu viện nhà Thanh.
Trẻ, bạc nhược; văn phục nâu, nón lá viền vàng có quai, sash #B7950B, ria mỏng; cưỡi ngựa, không binh khí."""
import math
from engine.rig import draw_horse, _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV177", "ten": "Lê Chiêu Thống", "height": 1.0}

TAU = math.tau
THEME = hex2rgb("#B7950B")
HAIR = (0.08, 0.06, 0.05)
MOUTH_DARK = (0.22, 0.07, 0.06)
LIP = (0.62, 0.30, 0.25)
TEETH = (0.96, 0.94, 0.88)
RIM = (1.0, 0.95, 0.80)
EYEW = (0.97, 0.95, 0.90)

BROW = {
    "neutral": (-5.4, -5.4), "angry": (-7.0, -3.4), "sad": (-4.0, -7.2),
    "determined": (-5.8, -4.6), "shout": (-7.0, -4.2), "smile": (-6.0, -6.0),
    "fear": (-7.6, -7.4),
}
LID = {"neutral": 0.0, "angry": 1.6, "sad": -1.2, "determined": 0.6,
       "shout": 0.7, "smile": -0.2, "fear": -0.3}
FULL_FACE_K = 1.7
HAT_LIFT_FULL = 3.0
HAT_LIFT_BUST = 3.5


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _shadow(ctx, cx, cy, rx, ry, dx=0.0, a=0.26):
    ctx.save()
    ctx.translate(cx + dx, cy)
    ctx.scale(1.0, ry / rx)
    ctx.arc(0, 0, rx, 0, TAU)
    ctx.restore()
    _c(ctx, (0.05, 0.03, 0.02), a)
    ctx.fill()


def _ellipse(ctx, x, y, rx, ry, rgb):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    ctx.fill()


# ---------------------------------------------------------------- nón lá
def _hat(ctx, cloth, trim, lift=0.0):
    brim = mix(cloth, (1.0, 0.9, 0.6), 0.25)
    y0 = -7 - lift
    _poly(ctx, [(-15, y0), (15, y0), (0, y0 - 16)], shade(cloth, 1.05), lw=1.6)
    for dx in (-6, 0, 6):
        _seg(ctx, (0, y0 - 15), (dx, y0 + 0.5), 0.8, shade(cloth, 0.7), outline=False)
    _seg(ctx, (-7, y0 - 9), (-3, y0 - 13), 1.0, mix(cloth, RIM, 0.45), outline=False)
    ctx.save()
    ctx.translate(0, y0)
    ctx.scale(17, 3.2)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, brim)
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _seg(ctx, (-14, y0 - 0.2), (14, y0 - 0.2), 1.6, trim, outline=False)
    _seg(ctx, (-8, y0 + 3.4), (9, y0 + 3.6), 1.4, (0.18, 0.10, 0.07), outline=False)


def _eye(ctx, ex, ey, s, ry, pr, tilt, skin):
    ctx.save()
    ctx.translate(ex, ey)
    ctx.scale(1.9 * s, ry * s)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, EYEW)
    ctx.fill_preserve()
    ctx.set_line_width(0.45)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _circle(ctx, ex + 0.55 * s, ey + 0.1, pr * s, (0.06, 0.04, 0.03), outline=False)
    _circle(ctx, ex + 0.15 * s, ey - 0.35, 0.3, (1, 1, 1), outline=False)
    _seg(ctx, (ex - 2.1 * s, ey - ry * s * 0.8), (ex + 2.0 * s, ey - ry * s * 0.8 + tilt * s), 1.35, HAIR, outline=False)


# ---------------------------------------------------------------- mặt
def _face(ctx, k, skin, expr, mouth, cloth, trim, hat_lift=0.0):
    lw = 2.0 / k
    r = 9.5
    ctx.save()
    ctx.arc(0, 0, r, 0, TAU)
    ctx.clip()
    ctx.rectangle(-20, -20, 40, 40)
    _c(ctx, shade(skin, 0.7))
    ctx.fill()
    _circle(ctx, -1.2, -1.2, r, skin, outline=False)
    _ellipse(ctx, 9.5, 2.0, 4.0, 9.0, shade(skin, 0.82))
    ctx.restore()
    ctx.arc(0, 0, r, 0, TAU)
    _c(ctx, OUTLINE)
    ctx.set_line_width(lw)
    ctx.stroke()
    ctx.arc(0, 0, r - 1.0, math.radians(200), math.radians(262))
    _c(ctx, RIM, 0.55)
    ctx.set_line_width(1.8 / k)
    ctx.stroke()
    _circle(ctx, -6.3, 1.0, 1.9, shade(skin, 0.85), lw=lw)
    _circle(ctx, -6.1, 1.0, 0.9, shade(skin, 0.65), outline=False)
    ctx.save()
    ctx.arc(0, 0, r + 0.3, math.radians(-172), math.radians(-62))
    ctx.arc_negative(0, 0, r - 3.0, math.radians(-62), math.radians(-172))
    ctx.close_path()
    _c(ctx, HAIR)
    ctx.fill()
    ctx.restore()
    _seg(ctx, (-3.2, -7.4), (-1.6, -5.6), 0.9, HAIR, outline=False)
    _seg(ctx, (-5.2, -7.9), (-3.8, -6.0), 0.9, HAIR, outline=False)
    _seg(ctx, (6.6, -0.9), (7.8, 1.5), 1.2, shade(skin, 0.75), outline=False)     # mũi
    # quai nón dưới má
    ctx.move_to(-7.5, -5.0)
    ctx.curve_to(-8.0, 3.0, -4.0, 8.0, 1.5, 9.2)
    _c(ctx, shade(trim, 0.8))
    ctx.set_line_width(1.0)
    ctx.stroke()
    _hat(ctx, cloth, trim, hat_lift)
    yo, yi = BROW.get(expr, BROW["neutral"])
    _seg(ctx, (0.2, yo), (4.8, yi), 1.9, HAIR, outline=False)
    _seg(ctx, (5.4, yi + 0.1), (7.4, yi + 0.5), 1.1, HAIR, outline=False)
    tilt = LID.get(expr, 0.0)
    ry = {"fear": 2.0, "shout": 1.7, "sad": 1.35, "angry": 1.35, "smile": 1.3}.get(expr, 1.55)
    pr = 0.7 if expr == "fear" else 0.95
    _eye(ctx, 1.7, -2.2, 1.0, ry, pr, tilt, skin)
    _eye(ctx, 5.5, -2.0, 0.88, ry, pr, tilt, skin)
    if expr == "smile":
        _seg(ctx, (1.0, 0.8), (3.2, 0.3), 0.5, shade(skin, 0.7), outline=False)
    if expr == "sad":
        _seg(ctx, (0.6, 0.0), (2.0, 0.6), 0.5, shade(skin, 0.6), outline=False)
    # ria mỏng của vị vua trẻ
    _seg(ctx, (2.4, 2.6), (6.6, 2.9), 0.8, HAIR, outline=False)
    _mouth(ctx, mouth, expr)


def _mouth(ctx, mouth, expr):
    """Phóng khẩu hình 1,35 lần quanh tâm miệng để đọc được ở cỡ nhỏ."""
    mx, my = 4.4, 4.9
    ctx.save()
    ctx.translate(mx, my)
    ctx.scale(1.35, 1.35)
    ctx.translate(-mx, -my)
    _mouth_raw(ctx, mouth, expr, mx, my)
    ctx.restore()


def _mouth_raw(ctx, mouth, expr, mx, my):
    if mouth == "X" and expr not in ("shout", "fear"):
        ctx.save()
        ctx.set_line_cap(1)
        ctx.set_line_width(1.2)
        if expr == "smile":
            ctx.move_to(mx - 1.7, my - 0.8)
            ctx.curve_to(mx - 0.5, my + 1.1, mx + 0.5, my + 1.1, mx + 1.7, my - 0.8)
        elif expr == "sad":
            ctx.move_to(mx - 1.6, my + 0.8)
            ctx.curve_to(mx - 0.5, my - 0.7, mx + 0.5, my - 0.7, mx + 1.6, my + 0.8)
        else:
            ctx.move_to(mx - 1.5, my)
            ctx.line_to(mx + 1.5, my + (0.6 if expr in ("angry", "determined") else 0.2))
        _c(ctx, MOUTH_DARK)
        ctx.stroke()
        ctx.restore()
        return
    if mouth == "X":
        mouth = "O"
    ms = 1.2 if expr == "shout" else 1.0
    if mouth == "A":
        _ellipse(ctx, mx, my, 1.6 * ms, 2.1 * ms, MOUTH_DARK)
        _ellipse(ctx, mx, my + 1.0, 1.0 * ms, 0.55 * ms, (0.72, 0.36, 0.34))
        _seg(ctx, (mx - 1.0, my - 1.7), (mx + 1.0, my - 1.7), 0.6, TEETH, outline=False)
    elif mouth == "E":
        _ellipse(ctx, mx, my, 2.1, 1.1, MOUTH_DARK)
        _seg(ctx, (mx - 1.5, my - 0.8), (mx + 1.5, my - 0.8), 0.6, TEETH, outline=False)
    elif mouth == "I":
        ctx.save()
        ctx.set_line_cap(1)
        ctx.move_to(mx - 2.2, my + 0.3)
        ctx.line_to(mx + 2.2, my - 0.4)
        ctx.set_line_width(1.5)
        _c(ctx, MOUTH_DARK)
        ctx.stroke()
        ctx.restore()
        _seg(ctx, (mx - 1.4, my - 0.2), (mx + 1.4, my - 0.5), 0.5, TEETH, outline=False)
    elif mouth == "O":
        _ellipse(ctx, mx, my, 1.4, 1.7, MOUTH_DARK)
        _ellipse(ctx, mx, my + 1.0, 0.7, 0.4, (0.72, 0.36, 0.34))
    elif mouth == "U":
        _circle(ctx, mx, my, 1.4, LIP, outline=False)
        _ellipse(ctx, mx, my, 0.8, 0.8, MOUTH_DARK)
    elif mouth == "F":
        _poly(ctx, [(mx - 1.5, my - 0.8), (mx + 1.5, my - 0.8), (mx + 1.5, my + 0.2), (mx - 1.5, my + 0.2)],
              TEETH, outline=False)
        _ellipse(ctx, mx, my + 0.9, 1.6, 0.75, LIP)


# ---------------------------------------------------------------- thân trên
def _upper(ctx, hip, sh, head, skin, cloth, expr, mouth, anim, ph, kit_trim, k=1.0, hat_lift=0.0, saddle=False,
           rein_to=None):
    hx, hy = hip
    sx, sy = sh
    dark = shade(cloth, 0.78)
    light_side = shade(cloth, 0.86)
    walk = anim in ("walk", "run")
    sw = (7 if anim == "run" else 4) * math.sin(TAU * ph) if walk else 0.0
    _seg(ctx, (sx - 8, sy + 4), (sx - 10 - sw * 0.3, sy + 18), 6.5, dark)
    _seg(ctx, (sx - 10 - sw * 0.3, sy + 18), (sx - 6 - sw, sy + 30), 6, dark)
    _circle(ctx, sx - 6 - sw, sy + 31, 2.6, shade(skin, 0.85), lw=1)
    _poly(ctx, [(sx - 4, sy - 4), (sx + 4, sy - 4), (sx + 5, sy + 1), (sx - 5, sy + 1)], shade(skin, 0.85), lw=1.2)
    body = [(sx - 10, sy), (sx + 10, sy), (hx + 13, hy), (hx + 17, hy + 16), (hx - 17, hy + 16), (hx - 13, hy)]
    _poly(ctx, body, cloth, lw=1.8)
    _poly(ctx, [(sx + 3, sy), (sx + 10, sy), (hx + 13, hy), (hx + 17, hy + 16), (hx + 5, hy + 16)],
          light_side, outline=False)
    _seg(ctx, (sx - 7, sy + 2), (sx - 9, sy + 11), 1.3, mix(cloth, RIM, 0.3), outline=False)
    _seg(ctx, (sx - 4, sy + 8), (hx - 7, hy + 10), 1.6, dark, outline=False)
    _poly(ctx, [(sx - 5, sy), (sx + 5, sy), (sx, sy + 9)], kit_trim, outline=False)
    _seg(ctx, (hx - 13, hy - 4), (hx + 14, hy - 4), 4.2, THEME, outline=True)
    if saddle:
        _seg(ctx, (hx - 14, hy + 17), (hx + 16, hy + 17), 2.4, (0.10, 0.06, 0.04), outline=False)
    if anim == "attack":
        e = (sx + 18, sy + 2); h = (sx + 16, sy - 14)
    elif rein_to is not None:       # tay nắm cương, vươn ra trước
        e = (sx + 14, sy + 14); h = (sx + 24, sy + 20 - sw * 0.3)
        _seg(ctx, h, rein_to, 1.2, (0.30, 0.18, 0.10), outline=False)
    else:
        e = (sx + 13, sy + 18 - sw * 0.3); h = (sx + 11 + sw * 0.5, sy + 30 + sw * 0.4)
    _seg(ctx, (sx + 8, sy + 4), e, 7, cloth)
    _seg(ctx, e, h, 6.2, cloth)
    _circle(ctx, h[0], h[1], 2.8, skin, lw=1)
    ctx.save()
    ctx.translate(head[0], head[1])
    ctx.scale(k, k)
    _face(ctx, k, skin, expr, mouth, cloth, kit_trim, hat_lift)
    ctx.restore()


# ---------------------------------------------------------------- các view
def _rider(ctx, kit, skin, cloth, trim, anim, ph, expr, mouth):
    horse_anim = anim if anim in ("walk", "run", "attack") else "idle"
    hph = ph if horse_anim != "idle" else 0.0
    _shadow(ctx, 0, 0, 100, 10, dx=16, a=0.24)
    draw_horse(ctx, kit, horse_anim, hph, rider_unit="civilian")
    run = horse_anim in ("run", "attack")
    moving = horse_anim != "idle"
    bob = ((6 if run else 2) * abs(math.sin(TAU * hph))) if moving else 0.8 * math.sin(TAU * ph)
    lean = (3 if run else 1.5) * math.sin(TAU * hph) if moving else 1.0 * math.sin(TAU * ph + 1.0)
    oy = -70 - bob
    ox = -4 + lean
    hip = (ox, oy - 28)
    sh = (ox, oy - 58)
    head = (ox + lean * 0.5, oy - 70)
    rein = None if anim == "attack" else (70, -122 - bob)
    _upper(ctx, hip, sh, head, skin, cloth, expr, mouth, anim, ph, trim, FULL_FACE_K,
           hat_lift=HAT_LIFT_FULL, saddle=True, rein_to=rein)


def _fallen(ctx, skin, cloth, trim, anim, ph, expr, mouth):
    rot = -95 * min(1.0, ph * 1.3) if anim == "die" else -95
    _shadow(ctx, 0, 0, 62, 8, dx=12, a=0.22)
    ctx.translate(-10, 0)
    ctx.rotate(math.radians(rot))
    pants = shade(cloth, 0.6)
    _seg(ctx, (0, -50), (-5, -6), 9, pants)
    _seg(ctx, (0, -50), (7, -6), 9, shade(pants, 0.85))
    _upper(ctx, (0, -50), (0, -80), (0, -92), skin, cloth, expr, mouth, "idle", 0.0, trim, FULL_FACE_K,
           hat_lift=HAT_LIFT_FULL)


def _bust(ctx, skin, cloth, trim, expr, mouth):
    """Cận cảnh nửa người: đầu k = 3,1, vai hẹp hơn để đầu cân đối (vua trẻ gầy)."""
    k = 3.1
    dark = shade(cloth, 0.78)
    _poly(ctx, [(-8, -20), (8, -20), (9, -4), (-9, -4)], shade(skin, 0.85), lw=1.6)
    body = [(-44, -2), (-20, -10), (20, -10), (44, -2), (54, 72), (-54, 72)]
    _poly(ctx, body, cloth, lw=2.2)
    _poly(ctx, [(4, -10), (20, -10), (44, -2), (54, 72), (18, 72), (8, 6)], shade(cloth, 0.86), outline=False)
    _poly(ctx, [(-8, -10), (8, -10), (0, 6)], trim, lw=1.2)
    _seg(ctx, (-50, 40), (52, 40), 7, THEME, outline=True)
    _seg(ctx, (-14, 14), (-22, 60), 1.8, dark, outline=False)
    _seg(ctx, (-36, 2), (-42, 30), 2.0, mix(cloth, RIM, 0.3), outline=False)
    ctx.save()
    ctx.translate(0, -33)
    ctx.scale(k, k)
    _face(ctx, k, skin, expr, mouth, cloth, trim, hat_lift=HAT_LIFT_BUST)
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view='full': toàn thân, gốc chạm đất. view='bust': cận cảnh, gốc giữa ngực.
    anim: idle | walk | run | attack | die | dead ; expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F."""
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    cloth = hex2rgb(kit.get("mau_ao", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    if expr not in BROW:
        expr = "neutral"
    ctx.save()
    if view == "bust":
        _bust(ctx, skin, cloth, trim, expr, mouth)
    elif anim in ("die", "dead"):
        _fallen(ctx, skin, cloth, trim, anim, ph, expr, mouth)
    else:
        _rider(ctx, kit, skin, cloth, trim, anim, ph, expr, mouth)
    ctx.restore()
