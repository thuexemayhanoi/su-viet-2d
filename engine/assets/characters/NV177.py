# -*- coding: utf-8 -*-
"""NV177 - Lê Chiêu Thống (1788), vua Lê cầu viện nhà Thanh.
Trẻ, bạc nhược; văn phục nâu, nón lá viền vàng, sash màu #B7950B; cưỡi ngựa, không binh khí.
Vẽ bằng cairo, quy ước tọa độ như engine.rig."""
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

BROW = {
    "neutral": (-5.2, -5.2), "angry": (-6.6, -3.2), "sad": (-4.0, -6.9),
    "determined": (-5.6, -4.6), "shout": (-6.6, -4.0), "smile": (-5.8, -5.8),
    "fear": (-7.0, -6.8),
}
LID = {"neutral": 0.0, "angry": 1.4, "sad": -1.0, "determined": 0.5,
       "shout": 0.6, "smile": -0.3, "fear": -0.2}
FULL_FACE_K = 1.6    # phóng đầu ở cảnh toàn thân để mắt, khẩu hình đọc được
HAT_LIFT_FULL = 3.0  # nâng nón để lông mày không bị vành che
HAT_LIFT_BUST = 3.5


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _shadow(ctx, cx, cy, rx, ry, dx=0.0, a=0.26):
    """Bóng đổ dưới chân (một lớp duy nhất); dx > 0 ngả về phải theo nguồn sáng trên-trái."""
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
    """Nón lá; lift > 0 nâng vành để không che lông mày. Có bóng vành đổ xuống trán."""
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
    # bóng vành nón đổ xuống trán (nguồn sáng phía trên-trái, bóng lệch phải)
    _seg(ctx, (-8, y0 + 3.4), (9, y0 + 3.6), 1.4, (0.18, 0.10, 0.07), outline=False)


# ---------------------------------------------------------------- mặt
def _face(ctx, k, skin, expr, mouth, cloth, trim, hat_lift=0.0):
    """Đầu trong hệ tọa độ đơn vị: tâm (0,0), r 9.5, nhìn sang phải."""
    lw = 2.0 / k
    r = 9.5
    ctx.save()
    ctx.arc(0, 0, r, 0, TAU)
    ctx.clip()
    ctx.rectangle(-20, -20, 40, 40)
    _c(ctx, shade(skin, 0.7))
    ctx.fill()
    _circle(ctx, -1.2, -1.2, r, skin, outline=False)
    _ellipse(ctx, 9.5, 2.0, 4.0, 9.0, shade(skin, 0.82))   # bóng phải (đối nguồn sáng)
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
    _seg(ctx, (-7.0, -8.6), (-2.0, -9.2), 0.6, shade(HAIR, 1.6), outline=False)
    _seg(ctx, (6.4, -1.2), (7.4, 1.2), 1.1, shade(skin, 0.78), outline=False)     # mũi
    _hat(ctx, cloth, trim, hat_lift)
    yo, yi = BROW.get(expr, BROW["neutral"])
    _seg(ctx, (0.8, yo), (4.4, yi), 1.6, HAIR, outline=False)
    big = expr in ("fear", "shout")
    rr = 1.6 if big else 1.45          # mắt lớn để đọc được ở cỡ nhỏ
    tilt = LID.get(expr, 0.0)
    for ex, ey, s in ((2.0, -2.0, 1.0), (5.0, -1.8, 0.9)):
        _ellipse(ctx, ex, ey, rr * s * 1.15, rr * s * 0.9, (0.07, 0.05, 0.04))
        _circle(ctx, ex - 0.4, ey - 0.4, 0.4, (1, 1, 1), outline=False)
        _seg(ctx, (ex - 1.7 * s, ey - 1.0 * s), (ex + 1.5 * s, ey - 1.1 * s + tilt * s), 1.2, HAIR, outline=False)
    if expr == "smile":
        _seg(ctx, (1.4, 0.9), (3.4, 0.4), 0.5, shade(skin, 0.7), outline=False)
    _mouth(ctx, mouth, expr)


def _mouth(ctx, mouth, expr):
    """Khẩu hình tiếng Việt: X ngậm (m,b,p), A, E, I, O, U, F (ph,v). Biểu cảm chi phối khi X.
    Khẩu hình đặt vào trong má (mx 4.4) để không chạm mép mặt."""
    mx, my = 4.4, 4.3
    if mouth == "X" and expr not in ("shout", "fear"):
        ctx.save()
        ctx.set_line_cap(1)
        ctx.set_line_width(1.2)
        if expr == "smile":
            ctx.move_to(mx - 1.6, my - 0.8)
            ctx.curve_to(mx - 0.5, my + 0.9, mx + 0.5, my + 0.9, mx + 1.6, my - 0.8)
        elif expr == "sad":
            ctx.move_to(mx - 1.6, my + 0.7)
            ctx.curve_to(mx - 0.5, my - 0.6, mx + 0.5, my - 0.6, mx + 1.6, my + 0.7)
        else:
            ctx.move_to(mx - 1.5, my)
            ctx.line_to(mx + 1.5, my + (0.6 if expr in ("angry", "determined") else 0.2))
        _c(ctx, MOUTH_DARK)
        ctx.stroke()
        ctx.restore()
        return
    if mouth == "X":
        mouth = "O"
    ms = 1.15 if expr == "shout" else 1.0
    if mouth == "A":
        _ellipse(ctx, mx, my, 1.5 * ms, 2.0 * ms, MOUTH_DARK)
        _ellipse(ctx, mx, my + 0.9, 0.9 * ms, 0.5 * ms, (0.72, 0.36, 0.34))
    elif mouth == "E":
        _ellipse(ctx, mx, my, 2.0, 1.1, MOUTH_DARK)
        _seg(ctx, (mx - 1.3, my - 0.9), (mx + 1.3, my - 0.9), 0.5, LIP, outline=False)
    elif mouth == "I":
        ctx.save()
        ctx.set_line_cap(1)
        ctx.move_to(mx - 2.0, my + 0.3)
        ctx.line_to(mx + 2.0, my - 0.4)
        ctx.set_line_width(1.4)
        _c(ctx, MOUTH_DARK)
        ctx.stroke()
        ctx.restore()
    elif mouth == "O":
        _ellipse(ctx, mx, my, 1.3, 1.6, MOUTH_DARK)
        _ellipse(ctx, mx, my + 1.0, 0.7, 0.4, (0.72, 0.36, 0.34))
    elif mouth == "U":
        _circle(ctx, mx, my, 1.3, LIP, outline=False)
        _ellipse(ctx, mx, my, 0.8, 0.8, MOUTH_DARK)
    elif mouth == "F":
        _poly(ctx, [(mx - 1.4, my - 0.8), (mx + 1.4, my - 0.8), (mx + 1.4, my + 0.1), (mx - 1.4, my + 0.1)],
              TEETH, outline=False)
        _ellipse(ctx, mx, my + 0.8, 1.5, 0.7, LIP)
        ctx.arc(mx, my + 0.8, 1.5, 0, TAU)
        _c(ctx, MOUTH_DARK)
        ctx.set_line_width(0.5)
        ctx.stroke()


# ---------------------------------------------------------------- thân trên
def _upper(ctx, hip, sh, head, skin, cloth, expr, mouth, anim, ph, kit_trim, k=1.0, hat_lift=0.0, saddle=False):
    """Vẽ thân áo văn quan, tay, đầu. Toạ độ tuyệt đối trong frame hiện tại."""
    hx, hy = hip
    sx, sy = sh
    dark = shade(cloth, 0.78)
    light_side = shade(cloth, 0.86)
    walk = anim in ("walk", "run")
    sw = (7 if anim == "run" else 4) * math.sin(TAU * ph) if walk else 0.0
    # tay xa (lắc theo nhịp)
    _seg(ctx, (sx - 8, sy + 4), (sx - 10 - sw * 0.3, sy + 18), 6.5, dark)
    _seg(ctx, (sx - 10 - sw * 0.3, sy + 18), (sx - 6 - sw, sy + 30), 6, dark)
    _circle(ctx, sx - 6 - sw, sy + 31, 2.6, shade(skin, 0.85), lw=1)
    # cổ áo + thân
    _poly(ctx, [(sx - 4, sy - 4), (sx + 4, sy - 4), (sx + 5, sy + 1), (sx - 5, sy + 1)], shade(skin, 0.85), lw=1.2)
    body = [(sx - 10, sy), (sx + 10, sy), (hx + 13, hy), (hx + 17, hy + 16), (hx - 17, hy + 16), (hx - 13, hy)]
    _poly(ctx, body, cloth, lw=1.8)
    _poly(ctx, [(sx + 3, sy), (sx + 10, sy), (hx + 13, hy), (hx + 17, hy + 16), (hx + 5, hy + 16)],
          light_side, outline=False)
    _seg(ctx, (sx - 7, sy + 2), (sx - 9, sy + 11), 1.3, mix(cloth, RIM, 0.3), outline=False)
    _seg(ctx, (sx - 4, sy + 8), (hx - 7, hy + 10), 1.6, dark, outline=False)
    _poly(ctx, [(sx - 5, sy), (sx + 5, sy), (sx, sy + 9)], kit_trim, outline=False)
    _seg(ctx, (hx - 13, hy - 4), (hx + 14, hy - 4), 4.2, THEME, outline=True)
    if saddle:  # bóng người đổ xuống yên, nguồn sáng trên-trái
        _seg(ctx, (hx - 14, hy + 17), (hx + 16, hy + 17), 2.4, (0.10, 0.06, 0.04), outline=False)
    # tay gần (vung theo nhịp, hoặc vươn khi tấn công)
    if anim == "attack":
        e = (sx + 18, sy + 2); h = (sx + 16, sy - 14)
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
    _shadow(ctx, 0, 0, 100, 10, dx=16, a=0.24)     # một bóng đổ duy nhất, ngả về phải
    draw_horse(ctx, kit, horse_anim, hph, rider_unit="civilian")
    run = horse_anim in ("run", "attack")
    bob = ((6 if run else 2) * abs(math.sin(TAU * hph))) if horse_anim != "idle" else 0.0
    lean = (3 if run else 1.5) * math.sin(TAU * hph) if horse_anim != "idle" else 0.0
    oy = -70 - bob
    ox = -4 + lean
    hip = (ox, oy - 28)
    sh = (ox, oy - 58)
    head = (ox + lean * 0.5, oy - 70)
    _upper(ctx, hip, sh, head, skin, cloth, expr, mouth, anim, ph, trim, FULL_FACE_K,
           hat_lift=HAT_LIFT_FULL, saddle=True)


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
    """Cận cảnh nửa người: gốc giữa ngực, đầu ~57 đơn vị (k = 2,8)."""
    k = 2.8
    dark = shade(cloth, 0.78)
    _poly(ctx, [(-9, -22), (9, -22), (10, -4), (-10, -4)], shade(skin, 0.85), lw=1.6)
    body = [(-50, -2), (-22, -10), (22, -10), (50, -2), (58, 72), (-58, 72)]
    _poly(ctx, body, cloth, lw=2.2)
    _poly(ctx, [(4, -10), (22, -10), (50, -2), (58, 72), (18, 72), (8, 6)], shade(cloth, 0.86), outline=False)
    _poly(ctx, [(-8, -10), (8, -10), (0, 6)], trim, lw=1.2)
    _seg(ctx, (-54, 40), (56, 40), 7, THEME, outline=True)
    _seg(ctx, (-14, 14), (-22, 60), 1.8, dark, outline=False)
    _seg(ctx, (-40, 2), (-46, 30), 2.0, mix(cloth, RIM, 0.3), outline=False)
    ctx.save()
    ctx.translate(0, -36)
    ctx.scale(k, k)
    _face(ctx, k, skin, expr, mouth, cloth, trim, hat_lift=HAT_LIFT_BUST)
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view='full': toàn thân, gốc chạm đất, 100 = 1,8 m. view='bust': cận cảnh, gốc giữa ngực.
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
