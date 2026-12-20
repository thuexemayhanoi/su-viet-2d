# -*- coding: utf-8 -*-
"""NV146 – Lê Thạch: tướng trẻ Lam Sơn, cháu Lê Lợi, tử trận sớm (1420–1423).

Trang phục theo kit K21 (áo vải xanh lá, khăn đầu, đao). Cưỡi ngựa khi di chuyển,
xuống ngựa khi chết. Cận cảnh (view="bust") có mặt đầy đủ để đọc biểu cảm và khẩu hình.
Ánh sáng: một nguồn từ trên-trái. Không dùng random toàn cục, không đọc file, không mạng."""
import math
import engine.rig as R
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix,
                        OUTLINE, pose, draw_horse, _weapon)

META = {"id": "NV146", "ten": "Lê Thạch", "height": 1.0}

TAU = math.tau
INK = (0.08, 0.05, 0.04)
BEARD = (0.12, 0.09, 0.07)
HAIR = (0.10, 0.07, 0.06)
IRON = (0.75, 0.75, 0.78)
WOOD = (0.42, 0.28, 0.16)
LIP = (0.62, 0.30, 0.24)
WHITE = (0.97, 0.95, 0.90)
LIGHT_DIR = (-0.6, -0.8)

MOUTH_SHAPE = {"X": (3.4, 0.0), "A": (4.2, 3.8), "E": (5.0, 2.0), "I": (5.6, 0.9),
               "O": (2.6, 3.6), "U": (1.9, 2.0), "F": (3.8, 1.2)}
EXPR_TILT = {"neutral": 0.0, "angry": 0.8, "determined": 0.2, "sad": 1.4,
             "shout": 0.5, "smile": -1.4, "fear": 0.9}
BROWS = {"neutral": ((1.0, -4.0), (5.8, -4.0)), "angry": ((0.8, -3.0), (6.0, -5.6)),
         "determined": ((1.0, -4.4), (5.8, -4.4)), "sad": ((0.6, -5.0), (6.0, -3.0)),
         "shout": ((0.8, -5.8), (6.0, -5.8)), "fear": ((0.8, -6.2), (6.0, -6.2)),
         "smile": ((1.0, -4.6), (5.8, -4.6))}
# nghiêng đầu theo cảm xúc (rad): sad cúi, shout ngẩng
HEAD_ROT = {"neutral": 0.0, "angry": 0.06, "determined": 0.03, "sad": 0.16,
            "shout": -0.08, "smile": -0.05, "fear": -0.06}


def _st(ctx, pts, w, rgb):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_width(w)
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    ctx.set_source_rgb(*rgb)
    ctx.stroke()


def _shadow(ctx, cx, rx, cy=0.0, ry=7.0, alpha=0.42):
    ctx.save()
    ctx.translate(cx + 14, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.04, 0.03, alpha)
    ctx.fill()


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, shade(col, 0.9))
    _seg(ctx, e, h, 6, col)
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
    return h, a[0] + a[1]


def _lit_disc(ctx, cx, cy, r, base, hi):
    _circle(ctx, cx, cy, r, shade(base, 0.78), lw=1.0)
    ctx.save()
    ctx.arc(cx, cy, r, 0, TAU)
    ctx.clip()
    _circle(ctx, cx + LIGHT_DIR[0] * 2.5, cy + LIGHT_DIR[1] * 2.5, r * 0.92, hi, outline=False)
    _circle(ctx, cx + 3.5, cy + 4.5, r * 0.85, shade(base, 0.7), outline=False)
    ctx.restore()


def _eyes(ctx, expr, blink=False):
    for ex in (1.6, 5.8):
        ey = 0.4
        if blink and expr != "smile":
            _st(ctx, [(ex - 1.5, ey), (ex, ey + 0.7), (ex + 1.5, ey)], 1.1, INK)
        elif expr == "smile":
            ctx.move_to(ex - 1.4, ey + 0.3)
            ctx.curve_to(ex - 0.5, ey - 1.9, ex + 0.7, ey - 1.9, ex + 1.4, ey + 0.3)
            ctx.set_line_width(1.1); ctx.set_source_rgb(*INK); ctx.stroke()
        elif expr in ("shout", "fear"):
            _circle(ctx, ex, ey, 2.0, WHITE, lw=0.7)
            _circle(ctx, ex + 0.2, ey + 0.3, 1.1, INK, outline=False)
            _circle(ctx, ex - 0.3, ey - 0.4, 0.4, WHITE, outline=False)
        elif expr in ("angry", "determined"):
            _circle(ctx, ex, ey + 0.2, 1.6, WHITE, lw=0.6)
            _circle(ctx, ex + (0.3 if ex > 4 else -0.3), ey + 0.3, 1.05, INK, outline=False)
            _circle(ctx, ex - 0.3, ey - 0.2, 0.35, WHITE, outline=False)
            sl = 0.7 if ex > 4 else -0.7
            _st(ctx, [(ex - 1.8, ey - 1.2 - sl), (ex + 1.8, ey - 1.2 + sl)], 1.1, INK)
        elif expr == "sad":
            _circle(ctx, ex, ey + 0.3, 1.5, WHITE, lw=0.6)
            _circle(ctx, ex, ey + 0.7, 1.05, INK, outline=False)
            _circle(ctx, ex - 0.3, ey, 0.35, WHITE, outline=False)
        else:
            _circle(ctx, ex, ey, 1.5, WHITE, lw=0.6)
            _circle(ctx, ex + 0.2, ey + 0.1, 0.95, INK, outline=False)
            _circle(ctx, ex - 0.3, ey - 0.3, 0.35, WHITE, outline=False)
    b0, b1 = BROWS.get(expr, BROWS["neutral"])
    _st(ctx, [b0, b1], 2.0 if expr in ("angry", "determined") else 1.5, HAIR)


def _mouth(ctx, expr, mouth):
    MX, MY = 6.0, 5.6
    w, h = MOUTH_SHAPE.get(mouth, MOUTH_SHAPE["X"])
    t = EXPR_TILT.get(expr, 0.0)
    if expr == "shout":
        h = h * 1.3 + 0.5; w *= 1.1
    if expr == "fear":
        h += 0.6
    x0, x1 = MX - w / 2, MX + w / 2
    cy = MY + t * 0.6
    if h < 0.3:
        _st(ctx, [(x0, cy), (MX, MY + 0.5), (x1, cy)], 1.3, LIP)
        return
    top, bot = MY - 0.2, MY + h
    ctx.move_to(x0, cy)
    ctx.curve_to(MX - w * 0.2, top, MX + w * 0.2, top, x1, cy)
    ctx.curve_to(MX + w * 0.3, bot, MX - w * 0.3, bot, x0, cy)
    ctx.close_path()
    ctx.set_source_rgb(0.25, 0.06, 0.05); ctx.fill_preserve()
    ctx.set_line_width(0.7); ctx.set_source_rgb(*INK); ctx.stroke()
    if mouth == "F":
        ctx.rectangle(x0 + 0.5, top + 0.1, w - 1.0, 1.2)
        ctx.set_source_rgb(*WHITE); ctx.fill()
    elif mouth in ("A", "E") and h > 1.5:   # hàm răng trên
        ctx.rectangle(x0 + 0.8, top + 0.1, w - 1.6, 0.9)
        ctx.set_source_rgb(*WHITE); ctx.fill()
    if mouth in ("A", "O") and h > 1.2:
        _circle(ctx, MX, bot - 0.6, min(1.5, w * 0.36), (0.75, 0.38, 0.38), outline=False)
    if mouth in ("U", "O"):
        _st(ctx, [(x0 - 0.6, cy), (x1 + 0.6, cy)], 1.3, LIP)


def _head(ctx, hx, hy, u, kit, skin, expr, mouth, beard=True, blink=False, rot=0.0):
    cloth = hex2rgb(kit.get("mau_ao", "#2E7D32"))
    trim = hex2rgb(kit.get("mau_vien", "#A5D6A7"))
    ctx.save()
    ctx.translate(hx, hy)
    ctx.rotate(rot)
    ctx.scale(u, u)
    _poly(ctx, [(-8, -8), (-19, -5), (-18, 0.5), (-7, -4.5)], cloth, lw=0.8)
    _lit_disc(ctx, 0, 0, 10, skin, mix(skin, (1, 0.95, 0.85), 0.18))
    # tóc búi sau gáy + tóc mai
    ctx.new_path()
    ctx.arc(0, 0, 9.7, math.radians(100), math.radians(262))
    ctx.close_path()
    ctx.set_source_rgb(*HAIR); ctx.fill()
    _st(ctx, [(2.6, -5.8), (3.4, -1.0), (2.4, 1.8)], 1.6, HAIR)          # tóc mai
    _circle(ctx, -1.2, 1.4, 2.0, shade(skin, 0.7), lw=0.6)               # tai
    _poly(ctx, [(-10.4, -6.2), (9.8, -6.6), (8.4, -11.0), (-8.4, -11.0)], cloth, lw=0.9)
    _st(ctx, [(-8.0, -6.6), (8.8, -7.0)], 0.9, trim)
    _st(ctx, [(-8.0, -8.8), (8.6, -9.0)], 0.5, shade(cloth, 0.7))
    _st(ctx, [(8.0, -1.2), (9.4, 2.2), (7.6, 2.6)], 0.8, shade(skin, 0.6))
    _circle(ctx, 4.6, 3.6, 1.3, (0.85, 0.45, 0.38), outline=False) if expr == "smile" else None
    # ria mép mỏng nằm giữa mũi và miệng
    _st(ctx, [(4.0, 4.0), (6.2, 3.7), (8.4, 4.0)], 1.1, BEARD)
    if beard:
        _poly(ctx, [(3.0, 7.0), (6.4, 6.6), (5.8, 9.0), (3.4, 8.8)], BEARD, outline=False)
    _eyes(ctx, expr, blink)
    _mouth(ctx, expr, mouth)
    ctx.restore()


def _torso(ctx, hip, sh, lean, cloth, armor, trim):
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    _poly(ctx, [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
                (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])],
          shade(cloth, 0.85))
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    _st(ctx, [vest[3], vest[0]], 1.4, mix(armor, (1, 1, 0.9), 0.4))
    for i in range(1, 3):
        t = i / 3
        _st(ctx, [mix(vest[0], vest[3], t), mix(vest[1], vest[2], t)], 1, shade(armor, 0.7))
    _st(ctx, [(sh[0] - 8 * n[0], sh[1] - 8 * n[1] + 1), (sh[0], sh[1] + 3),
              (sh[0] + 8 * n[0], sh[1] + 8 * n[1] + 1)], 1.6, trim)


def _rider(ctx, kit, p, ph, expr, mouth, skin, cloth, armor, trim, rein=False):
    pants = shade(cloth, 0.6)
    hip = (0, -28)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    k = (hip[0] + 20, hip[1]); f = (hip[0] + 26, hip[1] + 22)
    _seg(ctx, hip, k, 9, shade(pants, 0.85)); _seg(ctx, k, f, 8, shade(pants, 0.85))
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
          (0.15, 0.10, 0.07), lw=1)
    hB, aB = _arm(ctx, sh, p["armB"], shade(cloth, 0.7), skin)
    _weapon(ctx, "glaive", hB, aB, kit, 0.0, ph)
    _torso(ctx, hip, sh, lean, cloth, armor, trim)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.85), lw=1.5)
    _st(ctx, [(hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1)], 3, trim)
    _head(ctx, head[0], head[1], 0.95, kit, skin, expr, mouth, True, False, HEAD_ROT.get(expr, 0))
    _arm(ctx, sh, (35, 55) if rein else p["armF"], cloth, skin)


def _full(ctx, kit, anim, ph, expr, mouth, skin, cloth, armor, trim):
    ha = anim if anim in ("idle", "walk", "run", "attack") else "idle"
    fast = ha in ("run", "attack")
    bob = (6 if fast else 2) * abs(math.sin(TAU * ph))
    if anim in ("die", "dead"):
        p = pose(anim, ph)
        k = 1.0 if anim == "dead" else min(1.0, ph * 1.3)
        _shadow(ctx, 0, 120)
        old = R.draw_human                       # ngựa không còn người cưỡi
        R.draw_human = lambda *a, **kw: None
        try:
            draw_horse(ctx, kit, "idle", 0.0, rider_unit="civilian")
        finally:
            R.draw_human = old
        _shadow(ctx, -150, 46, cy=-2, ry=6, alpha=0.4)
        ctx.save()
        # rơi từ yên (x=-4,y=-70) xuống đất bên cạnh ngựa (x=-150)
        ctx.translate(-4 + (-146) * k, -70 + 58 * k - 30 * math.sin(math.pi * k))
        ctx.rotate(math.radians(p["rot"]))
        _rider(ctx, kit, p, ph, "sad" if k > 0.8 else "fear", "X" if k > 0.8 else "O",
               skin, cloth, armor, trim)
        ctx.restore()
        return
    _shadow(ctx, 0, 120)
    draw_horse(ctx, kit, ha, ph, rider_unit="civilian", mongol=False, general=False)
    p = pose("attack" if anim == "attack" else "idle", ph, "slash")
    if ha == "run":
        p["lean"] = 8 + 3 * math.sin(TAU * ph)   # chồm theo nhịp phi
    elif ha == "walk":
        p["lean"] = 3
    ctx.save()
    ctx.translate(-4, -70 - bob)
    _rider(ctx, kit, p, ph, expr, mouth, skin, cloth, armor, trim, rein=(anim != "attack"))
    ctx.restore()


def _bust(ctx, kit, expr, mouth, skin, cloth, armor, trim, ph):
    breath = 0.8 * math.sin(TAU * ph)
    blink = 0.92 < ph < 0.97
    _shadow(ctx, 0, 52, cy=4, ry=6, alpha=0.36)
    _st(ctx, [(-58, 22), (-84, -165)], 5.0, INK)
    _st(ctx, [(-58, 22), (-84, -165)], 2.6, WOOD)
    _poly(ctx, [(-84, -192), (-94, -165), (-74, -165)], IRON, lw=1.5)
    _st(ctx, [(-86, -186), (-90, -169)], 1.0, WHITE)
    _poly(ctx, [(-8, -36), (8, -36), (9, -60), (-9, -60)], shade(skin, 0.85), lw=1.5)
    _st(ctx, [(-6, -58), (6, -58)], 1.5, shade(skin, 0.6))
    _circle(ctx, -30, -38 + breath, 10, cloth, lw=2.0)
    _circle(ctx, 30, -38 + breath, 10, shade(cloth, 0.78), lw=2.0)
    _poly(ctx, [(-34, -40 + breath), (34, -40 + breath), (42, 2), (-42, 2)], shade(cloth, 0.82), lw=2.5)
    _poly(ctx, [(-34, -40 + breath), (2, -40 + breath), (4, 2), (-42, 2)], cloth, outline=False)
    _poly(ctx, [(26, -38 + breath), (34, -40 + breath), (42, 2), (28, 2)], shade(cloth, 0.62), outline=False)
    _st(ctx, [(-32, -34 + breath), (-36, -2)], 2.4, mix(cloth, (1, 1, 0.9), 0.35))
    _poly(ctx, [(-22, -38 + breath), (22, -38 + breath), (26, 2), (-26, 2)], armor, lw=2.0)
    _poly(ctx, [(10, -38 + breath), (22, -38 + breath), (26, 2), (13, 2)], shade(armor, 0.72), outline=False)
    _st(ctx, [(-22, -36 + breath), (-18, 0)], 2.0, mix(armor, (1, 1, 0.9), 0.4))
    _st(ctx, [(-24, -30 + breath), (24, -30 + breath)], 1.2, shade(armor, 0.7))
    _st(ctx, [(-24, -14), (24, -14)], 1.2, shade(armor, 0.7))
    _st(ctx, [(-14, -40 + breath), (2, -28 + breath), (16, -40 + breath)], 3.0, trim)
    _seg(ctx, (-22, -30 + breath), (-44, -10), 9, shade(cloth, 0.85))
    _seg(ctx, (-44, -10), (-60, -4), 7, cloth)
    _circle(ctx, -62, -4, 4.4, skin, lw=1.2)
    _circle(ctx, -66, -10, 3.6, skin, lw=1.0)
    _seg(ctx, (26, -30 + breath), (34, -6), 8, shade(cloth, 0.7))
    _head(ctx, 2, -82 + breath, 2.6, kit, skin, expr, mouth, True, blink, HEAD_ROT.get(expr, 0))


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân cưỡi ngựa, gốc = chạm đất, 100 = 1,8 m.
    view="bust": cận cảnh nửa người, gốc = giữa ngực, đầu cao ~60 đơn vị.
    anim: idle | walk | run | attack | die | dead; ph: pha 0..1.
    expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    ph = ph % 1.0
    if expr not in EXPR_TILT:
        expr = "neutral"
    if mouth not in MOUTH_SHAPE:
        mouth = "X"
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    cloth = hex2rgb(kit.get("mau_ao", "#2E7D32"))
    armor = hex2rgb(kit.get("mau_giap", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#A5D6A7"))
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth, skin, cloth, armor, trim, ph)
    else:
        _full(ctx, kit, anim, ph, expr, mouth, skin, cloth, armor, trim)
    ctx.restore()
