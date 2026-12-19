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

BROW = {
    "neutral": (-5.2, -5.2), "angry": (-6.2, -3.9), "sad": (-4.4, -6.5),
    "determined": (-5.0, -5.0), "shout": (-6.3, -4.3), "smile": (-5.8, -5.8),
    "fear": (-6.8, -6.4),
}
LID = {"neutral": 0.0, "angry": 0.9, "sad": -0.8, "determined": 0.3,
       "shout": 0.6, "smile": -0.3, "fear": -0.2}
FULL_FACE_K = 1.25   # phóng đầu ở cảnh toàn thân để khẩu hình đọc được


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _shadow(ctx, cx, cy, rx, ry, dx=0.0):
    """Bóng đổ dưới chân; dx > 0 là bóng ngả về phải (nguồn sáng trên-trái)."""
    ctx.save()
    ctx.translate(cx + dx, cy)
    ctx.scale(1.0, ry / rx)
    ctx.arc(0, 0, rx, 0, TAU)
    ctx.restore()
    _c(ctx, (0.05, 0.03, 0.02), 0.22 if dx else 0.28)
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
    """Nón lá; lift > 0 nâng vành để không che trán (dùng ở cận cảnh)."""
    brim = mix(cloth, (1.0, 0.9, 0.6), 0.25)
    y0 = -7 - lift
    _poly(ctx, [(-15, y0), (15, y0), (0, y0 - 16)], shade(cloth, 1.05), lw=1.6)
    for dx in (-6, 0, 6):
        _seg(ctx, (0, y0 - 15), (dx, y0 + 0.5), 0.8, shade(cloth, 0.7), outline=False)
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


# ---------------------------------------------------------------- mặt
def _face(ctx, k, skin, expr, mouth, cloth, trim, hat_lift=0.0):
    """Đầu trong hệ tọa độ đơn vị: tâm (0,0), r 9.5, nhìn sang phải. Nét chia k để luôn mảnh."""
    lw = 2.0 / k
    r = 9.5
    ctx.save()
    ctx.arc(0, 0, r, 0, TAU)
    ctx.clip()
    ctx.rectangle(-20, -20, 40, 40)
    _c(ctx, shade(skin, 0.7))
    ctx.fill()
    _circle(ctx, -1.2, -1.2, r, skin, outline=False)
    ctx.restore()
    ctx.arc(0, 0, r, 0, TAU)
    _c(ctx, OUTLINE)
    ctx.set_line_width(lw)
    ctx.stroke()
    _circle(ctx, -1.6, 1.2, 2.0, shade(skin, 0.92), lw=lw)
    # tóc: tóc mai xếp theo đường cong, búi tóc sau đầu
    ctx.save()
    ctx.arc(0, 0, r + 0.3, math.radians(-178), math.radians(-38))
    ctx.arc_negative(0, 0, r - 2.8, math.radians(-38), math.radians(-178))
    ctx.close_path()
    _c(ctx, HAIR)
    ctx.fill()
    ctx.restore()
    _circle(ctx, -6.2, -7.8, 2.8, HAIR, lw=lw)
    _seg(ctx, (-7.0, -8.6), (-2.0, -9.2), 0.6, shade(HAIR, 1.6), outline=False)  # tóc ánh sáng
    _seg(ctx, (6.8, -1.0), (7.9, 1.4), 1.1, shade(skin, 0.78), outline=False)     # mũi
    _hat(ctx, cloth, trim, hat_lift)
    yo, yi = BROW.get(expr, BROW["neutral"])
    _seg(ctx, (0.8, yo), (4.6, yi), 1.1, HAIR, outline=False)
    big = expr in ("fear", "shout")
    rr = 1.25 if big else 0.9
    tilt = LID.get(expr, 0.0)
    for ex, ey, s in ((2.6, -2.0, 1.0), (5.6, -1.7, 0.7)):
        _circle(ctx, ex, ey, rr * s, (0.07, 0.05, 0.04), outline=False)
        _circle(ctx, ex - 0.3, ey - 0.4, 0.3, (1, 1, 1), outline=False)
        _seg(ctx, (ex - 1.6 * s, ey - 1.1 * s), (ex + 1.6 * s, ey - 1.1 * s + tilt * s), 0.7, HAIR, outline=False)
    if expr == "smile":
        _seg(ctx, (1.6, 0.9), (3.6, 0.4), 0.5, shade(skin, 0.7), outline=False)
    _mouth(ctx, mouth, expr)


def _mouth(ctx, mouth, expr):
    """Khẩu hình tiếng Việt: X ngậm (m,b,p), A, E, I, O, U, F (ph,v). Biểu cảm chi phối khi X."""
    mx, my = 5.8, 4.2
    if mouth == "X" and expr not in ("shout", "fear"):
        ctx.save()
        ctx.set_line_cap(1)
        ctx.set_line_width(0.9)
        if expr == "smile":
            ctx.move_to(mx - 1.9, my - 0.8)
            ctx.curve_to(mx - 0.5, my + 0.9, mx + 0.5, my + 0.9, mx + 1.9, my - 0.8)
        elif expr == "sad":
            ctx.move_to(mx - 1.9, my + 0.7)
            ctx.curve_to(mx - 0.5, my - 0.6, mx + 0.5, my - 0.6, mx + 1.9, my + 0.7)
        else:
            ctx.move_to(mx - 1.8, my)
            ctx.line_to(mx + 1.8, my + (0.5 if expr in ("angry", "determined") else 0.2))
        _c(ctx, MOUTH_DARK)
        ctx.stroke()
        ctx.restore()
        return
    if mouth == "X":
        mouth = "O"
    ms = 1.2 if expr == "shout" else 1.0
    if mouth == "A":
        _ellipse(ctx, mx, my, 1.8 * ms, 2.3 * ms, MOUTH_DARK)
        _ellipse(ctx, mx, my + 1.0, 1.2 * ms, 0.7 * ms, (0.7, 0.3, 0.3))
    elif mouth == "E":
        _ellipse(ctx, mx, my, 2.3, 1.2, MOUTH_DARK)
    elif mouth == "I":
        ctx.save()
        ctx.set_line_cap(1)
        ctx.move_to(mx - 2.2, my + 0.3)
        ctx.line_to(mx + 2.2, my - 0.4)
        ctx.set_line_width(1.2)
        _c(ctx, MOUTH_DARK)
        ctx.stroke()
        ctx.restore()
    elif mouth == "O":
        _ellipse(ctx, mx, my, 1.4, 1.7, MOUTH_DARK)
        _ellipse(ctx, mx, my + 1.1, 0.8, 0.45, (0.7, 0.3, 0.3))
    elif mouth == "U":
        _circle(ctx, mx, my, 1.4, LIP, outline=False)
        _ellipse(ctx, mx, my, 0.9, 0.9, MOUTH_DARK)
    elif mouth == "F":
        _poly(ctx, [(mx - 1.6, my - 0.8), (mx + 1.6, my - 0.8), (mx + 1.6, my + 0.1), (mx - 1.6, my + 0.1)],
              TEETH, outline=False)
        _ellipse(ctx, mx, my + 0.8, 1.7, 0.75, LIP)
        ctx.arc(mx, my + 0.8, 1.7, 0, TAU)
        _c(ctx, MOUTH_DARK)
        ctx.set_line_width(0.5)
        ctx.stroke()


# ---------------------------------------------------------------- thân trên
def _upper(ctx, hip, sh, head, skin, cloth, expr, mouth, anim, ph, kit_trim, k=1.0, hat_lift=0.0):
    """Vẽ thân áo văn quan, tay, đầu. Toạ độ tuyệt đối trong frame hiện tại."""
    hx, hy = hip
    sx, sy = sh
    dark = shade(cloth, 0.78)
    light_side = shade(cloth, 0.86)
    _seg(ctx, (sx - 8, sy + 4), (sx - 10, sy + 18), 6.5, dark)
    _seg(ctx, (sx - 10, sy + 18), (sx - 6, sy + 30), 6, dark)
    _circle(ctx, sx - 6, sy + 31, 2.6, shade(skin, 0.85), lw=1)
    body = [(sx - 10, sy), (sx + 10, sy), (hx + 13, hy), (hx + 17, hy + 16), (hx - 17, hy + 16), (hx - 13, hy)]
    _poly(ctx, body, cloth, lw=1.8)
    _poly(ctx, [(sx + 3, sy), (sx + 10, sy), (hx + 13, hy), (hx + 17, hy + 16), (hx + 5, hy + 16)],
          light_side, outline=False)
    _seg(ctx, (sx - 4, sy + 8), (hx - 7, hy + 10), 1.6, dark, outline=False)
    _poly(ctx, [(sx - 5, sy), (sx + 5, sy), (sx, sy + 9)], kit_trim, outline=False)
    _seg(ctx, (hx - 13, hy - 4), (hx + 14, hy - 4), 4.2, THEME, outline=True)
    if anim == "attack":
        e = (sx + 18, sy + 2); h = (sx + 16, sy - 14)
    else:
        e = (sx + 13, sy + 18); h = (sx + 11, sy + 30)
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
    _shadow(ctx, 0, 0, 105, 11)
    _shadow(ctx, 0, 0, 90, 8, dx=28)      # bóng ngả về phải: nguồn sáng trên-trái
    draw_horse(ctx, kit, horse_anim, hph, rider_unit="civilian")
    run = horse_anim in ("run", "attack")
    bob = ((6 if run else 2) * abs(math.sin(TAU * hph))) if horse_anim != "idle" else 0.0
    oy = -70 - bob
    ox = -4
    hip = (ox, oy - 28)
    sh = (ox, oy - 58)
    head = (ox, oy - 70)
    _upper(ctx, hip, sh, head, skin, cloth, expr, mouth, anim, ph, trim, FULL_FACE_K, hat_lift=0.0)


def _fallen(ctx, skin, cloth, trim, anim, ph, expr, mouth):
    rot = -95 * min(1.0, ph * 1.3) if anim == "die" else -95
    _shadow(ctx, 0, 0, 60, 9)
    ctx.translate(-10, 0)
    ctx.rotate(math.radians(rot))
    pants = shade(cloth, 0.6)
    _seg(ctx, (0, -50), (-5, -6), 9, pants)
    _seg(ctx, (0, -50), (7, -6), 9, shade(pants, 0.85))
    _upper(ctx, (0, -50), (0, -80), (0, -92), skin, cloth, expr, mouth, "idle", 0.0, trim, FULL_FACE_K)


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
    ctx.save()
    ctx.translate(0, -36)
    ctx.scale(k, k)
    _face(ctx, k, skin, expr, mouth, cloth, trim, hat_lift=2.0)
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
