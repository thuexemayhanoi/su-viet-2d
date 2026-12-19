# -*- coding: utf-8 -*-
"""NV040 Đỗ Anh Hàn — văn nhân, mưu sĩ phong trào khởi nghĩa (713/722 và 766–791).
Vẽ kiểu cắt giấy (cutout) bằng cairo. Nguồn sáng cố định phía trên-trái."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV040", "ten": "Đỗ Anh Hàn", "height": 1.0}

TAU = math.tau
INK = OUTLINE
HAIR = (0.12, 0.09, 0.07)
BEARD = (0.36, 0.33, 0.31)
BEARD_HI = (0.52, 0.49, 0.46)
PAPER = (0.94, 0.90, 0.76)
CHAR_COL = hex2rgb("#7E5109")
PANTS = (0.25, 0.18, 0.14)
DEFAULT_SKIN = "#C68E5A"
LIGHT = (1.0, 0.97, 0.88)
TEETH = (0.97, 0.95, 0.90)

# Biểu cảm: bi/bo = độ hạ mày trong/ngoài, eye = độ mở mắt, corner = khoé miệng, lid = độ nghiêng mí
EXPR = {
    "neutral":    dict(bi=0.00, bo=0.00, eye=1.00, corner=0.00, lid=0.00),
    "angry":      dict(bi=0.20, bo=-0.06, eye=0.70, corner=-0.06, lid=0.12),
    "determined": dict(bi=0.10, bo=0.00, eye=0.90, corner=-0.02, lid=0.06),
    "sad":        dict(bi=-0.22, bo=0.06, eye=0.80, corner=-0.16, lid=-0.10),
    "shout":      dict(bi=-0.06, bo=-0.14, eye=1.35, corner=-0.06, lid=0.00),
    "smile":      dict(bi=-0.04, bo=-0.08, eye=0.40, corner=0.22, lid=0.00),
    "fear":       dict(bi=-0.24, bo=-0.16, eye=1.45, corner=-0.08, lid=-0.06),
}

# Khẩu hình tiếng Việt: (rộng, cao) theo đơn vị R; cao = 0 là môi khép
VISEME = {
    "X": (0.13, 0.00), "A": (0.20, 0.30), "E": (0.26, 0.14), "I": (0.32, 0.05),
    "O": (0.13, 0.22), "U": (0.10, 0.12), "F": (0.24, 0.05),
}
MOUTH_GAIN = 2.1


# ---------------------------------------------------------------- tiện ích
def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _rgb(kit, key, default):
    return hex2rgb(kit.get(key) or default)


def _oval(ctx, x, y, rx, ry, rgb, lw=1.8, outline=True):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, INK)
        ctx.stroke()
    else:
        ctx.fill()


def _scroll(ctx, hand, ang):
    a = _pt(hand, ang, -9)
    b = _pt(hand, ang, 9)
    _seg(ctx, a, b, 6, PAPER)
    _seg(ctx, a, b, 2, shade(PAPER, 0.75), outline=False)
    _circle(ctx, a[0], a[1], 3, shade(PAPER, 0.7), outline=False)
    _circle(ctx, b[0], b[1], 3, shade(PAPER, 0.7), outline=False)


def _arm(ctx, S, a1, a2, cloth, skin, hold=None):
    E = _pt(S, a1, 22)
    Hd = _pt(E, a2, 20)
    _seg(ctx, S, E, 8.5, cloth)
    _seg(ctx, E, Hd, 7.5, cloth)
    _seg(ctx, (E[0] - 1, E[1] - 1), (E[0] + 1, E[1] + 1), 1, mix(cloth, LIGHT, 0.3), outline=False)
    if hold == "point":
        tip = _pt(Hd, a2, 7)
        _seg(ctx, Hd, tip, 2.6, skin)
    _circle(ctx, Hd[0], Hd[1], 3.2, skin, lw=1.2)
    if hold == "scroll":
        _scroll(ctx, Hd, a2 + 90)
    return Hd


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, cx, cy, R, skin, expr, mouth):
    e = EXPR.get(expr, EXPR["neutral"])
    dark = shade(skin, 0.78)

    def P(x, y):
        return (cx + x * R, cy + y * R)

    _oval(ctx, cx, cy, 0.92 * R, R, dark)
    _oval(ctx, cx - 0.12 * R, cy - 0.10 * R, 0.84 * R, 0.90 * R, skin, outline=False)
    # bóng đổ phải mặt và dưới cằm (nguồn sáng trên-trái)
    ctx.save()
    _c(ctx, shade(skin, 0.68), 0.42)
    ctx.arc(cx + 0.52 * R, cy + 0.12 * R, 0.52 * R, 0, TAU)
    ctx.fill()
    ctx.restore()
    _poly(ctx, [P(-0.30, 0.70), P(0.36, 0.70), P(0.22, 0.92), P(-0.18, 0.92)], shade(skin, 0.72), outline=False)
    # vệt sáng trán bên trái
    _oval(ctx, *P(-0.38, -0.52), 0.20 * R, 0.09 * R, mix(skin, LIGHT, 0.45), outline=False)
    _circle(ctx, cx - 0.40 * R, cy + 0.22 * R, 0.14 * R, mix(skin, (0.85, 0.35, 0.25), 0.35), outline=False)
    _oval(ctx, *P(-0.90, 0.05), 0.15 * R, 0.24 * R, skin, lw=1.2)
    _oval(ctx, cx, cy - 0.22 * R, 0.96 * R, 0.78 * R, HAIR, lw=1.4)
    _oval(ctx, cx + 0.04 * R, cy + 0.20 * R, 0.84 * R, 0.74 * R, skin, outline=False)
    # bóng hốc mắt phải dưới lông mày
    _seg(ctx, P(0.12, -0.30), P(0.46, -0.22), max(1.0, 0.09 * R), shade(skin, 0.7), outline=False)
    # mắt
    lw_line = max(1.0, 0.07 * R)
    for ex in (-0.26, 0.22):
        ox, oy = P(ex, -0.10)
        inner_sign = 1 if ex < 0 else -1
        if expr == "smile":
            ctx.set_line_width(max(1.4, 0.12 * R))
            _c(ctx, INK)
            ctx.arc(ox, oy + 0.04 * R, 0.14 * R, math.pi, TAU)
            ctx.stroke()
            # nếp cười dưới mắt
            _seg(ctx, P(ex - 0.12, 0.00), P(ex - 0.04, 0.06), max(0.9, 0.05 * R), shade(skin, 0.6), outline=False)
        else:
            ry = 0.12 * R * e["eye"]
            _oval(ctx, ox, oy, 0.14 * R, ry, (0.98, 0.97, 0.94), lw=1.0)
            _circle(ctx, ox + 0.02 * R, oy + 0.02 * R, 0.07 * R, INK, outline=False)
            _circle(ctx, ox + 0.04 * R, oy - 0.03 * R, max(0.8, 0.03 * R), (1, 1, 1), outline=False)
            lid_out = (ox + inner_sign * -0.15 * R, oy - ry - 0.01 * R)
            lid_in = (ox + inner_sign * 0.15 * R, oy - ry - 0.01 * R + e["lid"] * R)
            _seg(ctx, lid_out, lid_in, lw_line, INK, outline=False)
    # lông mày dày
    bi = -0.34 + e["bi"]
    bo = -0.34 + e["bo"]
    bw = max(1.6, 0.14 * R)
    _seg(ctx, P(-0.44, bo), P(-0.10, bi), bw, HAIR, outline=False)
    _seg(ctx, P(0.10, bi), P(0.44, bo), bw, HAIR, outline=False)
    # mũi
    nose = shade(skin, 0.62)
    _seg(ctx, P(0.03, -0.06), P(0.10, 0.12), max(1.0, 0.07 * R), nose, outline=False)
    _seg(ctx, P(0.00, 0.16), P(0.12, 0.16), max(0.8, 0.05 * R), nose, outline=False)
    # ria mép
    _poly(ctx, [P(0.00, 0.31), P(0.27, 0.31), P(0.23, 0.38), P(0.00, 0.40)], BEARD, lw=0.8)
    # râu cằm: đặt trên cằm, tách khỏi miệng, có vệt sáng
    _poly(ctx, [P(-0.24, 0.60), P(0.30, 0.60), P(0.26, 0.92), P(0.03, 1.08), P(-0.18, 0.92)], BEARD, lw=1.0)
    _seg(ctx, P(-0.08, 0.66), P(-0.02, 0.92), max(0.8, 0.05 * R), BEARD_HI, outline=False)
    # khẩu hình
    w, h = VISEME.get(mouth, VISEME["X"])
    w, h = w * MOUTH_GAIN, h * MOUTH_GAIN
    mx, my = 0.12, 0.46
    corner = e["corner"]
    L = P(mx - w / 2, my - corner)
    Rp = P(mx + w / 2, my - corner)
    lip_w = max(2.0, 0.12 * R)
    if h < 0.01:
        ctx.move_to(*L)
        ctx.curve_to(*P(mx - w * 0.3, my + 0.02), *P(mx + w * 0.3, my + 0.02), *Rp)
        ctx.set_line_width(lip_w)
        _c(ctx, INK)
        ctx.stroke()
    else:
        ctx.move_to(*L)
        ctx.curve_to(*P(mx - w * 0.35, my - h * 0.8 - corner * 0.5),
                     *P(mx + w * 0.35, my - h * 0.8 - corner * 0.5), *Rp)
        ctx.curve_to(*P(mx + w * 0.35, my + h * 0.8 - corner * 0.5),
                     *P(mx - w * 0.35, my + h * 0.8 - corner * 0.5), *L)
        ctx.close_path()
        _c(ctx, (0.30, 0.06, 0.05))
        ctx.fill_preserve()
        ctx.save()
        ctx.clip()
        # răng trên và lưỡi để miệng mở đọc được ở cỡ nhỏ
        if h > 0.12:
            _poly(ctx, [P(mx - w * 0.5, my - h * 0.95), P(mx + w * 0.5, my - h * 0.95),
                        P(mx + w * 0.5, my - h * 0.40), P(mx - w * 0.5, my - h * 0.40)], TEETH, outline=False)
        if h > 0.2:
            _oval(ctx, mx * 1.0 + 0.0 * R + 0.0, 0, 0.0, 0.0, TEETH, outline=False) if False else None
            _poly(ctx, [P(mx - w * 0.3, my + h * 0.85), P(mx + w * 0.3, my + h * 0.85),
                        P(mx + w * 0.3, my + h * 0.30), P(mx - w * 0.3, my + h * 0.30)], (0.78, 0.25, 0.25), outline=False)
        ctx.restore()
        ctx.set_line_width(max(1.4, 0.09 * R))
        _c(ctx, INK)
        ctx.move_to(*L)
        ctx.curve_to(*P(mx - w * 0.35, my - h * 0.8 - corner * 0.5),
                     *P(mx + w * 0.35, my - h * 0.8 - corner * 0.5), *Rp)
        ctx.curve_to(*P(mx + w * 0.35, my + h * 0.8 - corner * 0.5),
                     *P(mx - w * 0.35, my + h * 0.8 - corner * 0.5), *L)
        ctx.close_path()
        ctx.stroke()
        if mouth == "F":
            _poly(ctx, [P(mx - w * 0.40, my - 0.02), P(mx + w * 0.40, my - 0.02),
                        P(mx + w * 0.40, my + 0.02), P(mx - w * 0.40, my + 0.02)],
                  TEETH, outline=False)


# ---------------------------------------------------------------- nón lá
def _hat(ctx, H, R):
    hx, hy = H
    tan = (0.84, 0.70, 0.42)
    dk = shade(tan, 0.74)
    apex = (hx - 2, hy - R - 15)
    _poly(ctx, [(hx - 19, hy - 6), apex, (hx + 19, hy - 6)], tan)
    _poly(ctx, [(hx, hy - 6), apex, (hx + 19, hy - 6)], dk, outline=False)
    _poly(ctx, [(hx - 17, hy - 7), apex, (hx - 6, hy - 7)], mix(tan, LIGHT, 0.35), outline=False)
    for k in (-0.6, -0.2, 0.2, 0.6):
        _seg(ctx, apex, (hx + k * 19, hy - 6), 0.9, dk, outline=False)
    # bóng nón đổ xuống trán
    _poly(ctx, [(hx - 16, hy - 4), (hx + 16, hy - 4), (hx + 14, hy - 1), (hx - 14, hy - 1)], shade(dk, 0.6), outline=False)
    _oval(ctx, hx, hy - 6, 22, 4, tan, lw=1.5)
    _seg(ctx, (hx + 12, hy - 6), (hx + 16, hy + 6), 1.2, INK, outline=False)


# ---------------------------------------------------------------- toàn thân
def _ground(ctx):
    ctx.save()
    ctx.translate(7, 0)
    ctx.scale(36, 5)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.18)
    ctx.fill()
    ctx.save()
    ctx.translate(5, 0)
    ctx.scale(20, 3)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.26)
    ctx.fill()


def _full(ctx, kit, anim, ph, expr, mouth):
    s = math.sin(TAU * ph)
    co = math.cos(TAU * ph)
    cloth = _rgb(kit, "mau_ao", "#795548")
    trim = _rgb(kit, "mau_vien", "#FFE082")
    skin = _rgb(kit, "mau_da", DEFAULT_SKIN)
    pants = shade(PANTS, 1.0)
    R = 10.5
    H = (0.0, -46.0)

    bob, lean, rot, amp = 0.0, 0.0, 0.0, 0.0
    aF, aB = (25, 60), (-6, 8)
    holdF, holdB = "scroll", "scroll"
    if anim == "idle":
        bob = 0.6 * s
    elif anim in ("walk", "run"):
        amp = 14 if anim == "walk" else 26
        sw = (22 if anim == "walk" else 40) * s
        bob = (1.5 if anim == "walk" else 3.0) * abs(s)
        lean = 3 if anim == "walk" else 8
        aF = (10 + sw, 40 if anim == "walk" else 75)
        aB = (-8 - sw, 16 if anim == "walk" else 60)
    elif anim == "attack":
        k = min(1.0, ph * 2.0)
        aF = (60 + 50 * k + 4 * s, 110 + 20 * k)
        holdF = "point"
        aB = (-10, 35)
        lean = 4 * s
    elif anim == "die":
        rot = -95 * min(1.0, ph * 1.3)
        aF = (60 + 60 * ph, 30)
        aB = (80, 20)
    elif anim == "dead":
        rot = -95
        aF = (120, 30)
        aB = (90, 10)

    _ground(ctx)

    ctx.save()
    ctx.translate(0, -42)
    if rot:
        ctx.rotate(math.radians(rot))

    if not rot:
        fx = 6 + amp * s
        bx = -6 - amp * s
        fl = 5 * max(0.0, -co) if amp else 0.0
        bl = 5 * max(0.0, co) if amp else 0.0
    else:
        fx, bx, fl, bl = 6, -6, 0.0, 0.0
    shoe = (0.22, 0.16, 0.12)

    _seg(ctx, (-5, 26), (bx + 3, 38 - bl), 7, shade(pants, 0.8))
    _oval(ctx, bx + 3, 40 - bl, 5.5, 2.6, shoe, lw=1.2)
    _seg(ctx, (5, 26), (fx + 3, 38 - fl), 7, pants)
    _seg(ctx, (6, 27), (fx + 2, 36 - fl), 2, mix(pants, LIGHT, 0.2), outline=False)
    _oval(ctx, fx + 3, 40 - fl, 5.5, 2.6, shoe, lw=1.2)

    ctx.save()
    ctx.translate(0, -bob)
    ctx.rotate(math.radians(lean))

    _arm(ctx, (-8, -30), aB[0], aB[1], shade(cloth, 0.8), skin, holdB)

    robe = [(-11, -34), (11, -34), (15, 4), (17, 32), (-17, 32), (-15, 4)]
    _poly(ctx, robe, cloth, lw=2.0)
    _poly(ctx, [(0, -34), (11, -34), (15, 4), (17, 32), (0, 32)], shade(cloth, 0.78), outline=False)
    _poly(ctx, [(-10, -32), (-2, -32), (-4, 6), (-12, 0)], mix(cloth, LIGHT, 0.18), outline=False)
    _poly(ctx, [(-3, -34), (0, -22), (3, -34)], trim, lw=1.2)
    _seg(ctx, (-17, 32), (17, 32), 3, trim, outline=False)
    _seg(ctx, (-13, -6), (13, -6), 5, CHAR_COL)
    _seg(ctx, (-13, -7), (13, -7), 1, shade(CHAR_COL, 1.3), outline=False)

    _seg(ctx, (0, -38), (0, -34), 6, shade(skin, 0.80), outline=False)
    _face(ctx, H[0], H[1], R, skin, expr, mouth)
    _circle(ctx, H[0] - 4, H[1] - R - 1, 3.2, HAIR, outline=False)
    _hat(ctx, H, R)

    _arm(ctx, (8, -30), aF[0], aF[1], cloth, skin, holdF)
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, expr, mouth, ph):
    cloth = _rgb(kit, "mau_ao", "#795548")
    trim = _rgb(kit, "mau_vien", "#FFE082")
    skin = _rgb(kit, "mau_da", DEFAULT_SKIN)
    bob = 1.2 * math.sin(TAU * ph)
    tilt = 1.5 * math.sin(TAU * ph)
    cx, cy, R = 0.0, -58.0, 28.0

    ctx.save()
    ctx.translate(0, bob)
    ctx.rotate(math.radians(tilt))

    # cổ với bóng đổ của cằm
    _poly(ctx, [(-14, -40), (14, -40), (14, -18), (-14, -18)], shade(skin, 0.85), outline=False)
    _poly(ctx, [(-14, -40), (14, -40), (14, -33), (-14, -33)], shade(skin, 0.68), outline=False)
    # thân với vai tròn (cong), không còn khối chữ nhật
    body = [(-64, 70), (-64, -2), (-58, -12), (-46, -20), (-30, -26), (30, -26),
            (46, -20), (58, -12), (64, -2), (64, 70)]
    _poly(ctx, body, cloth, lw=2.5)
    _poly(ctx, [(-60, 66), (-60, -2), (-54, -10), (-42, -18), (-28, -22), (-20, -22), (-30, 0), (-24, 66)],
          mix(cloth, LIGHT, 0.14), outline=False)
    _poly(ctx, [(10, -26), (46, -20), (58, -12), (64, -2), (64, 70), (20, 70), (12, 6)],
          shade(cloth, 0.78), outline=False)
    # bóng đổ dưới cổ áo
    _poly(ctx, [(-22, -26), (22, -26), (0, -10)], shade(cloth, 0.6), outline=False)
    _poly(ctx, [(-26, -26), (-6, -26), (2, 20), (-16, 6)], trim, lw=1.5)
    _poly(ctx, [(26, -26), (6, -26), (-2, 20), (16, 6)], trim, lw=1.5)
    _poly(ctx, [(-61, 18), (61, 18), (61, 26), (-61, 26)], CHAR_COL, lw=1.5)
    _seg(ctx, (-58, 20), (58, 20), 1.2, shade(CHAR_COL, 1.35), outline=False)

    # búi tóc sau đầu, khăn chít đặt trên lông mày
    _seg(ctx, (-22, -78), (-40, -66), 7, CHAR_COL)
    _circle(ctx, cx - 14, cy - R + 2, 10, HAIR, lw=1.6)
    _face(ctx, cx, cy, R, skin, expr, mouth)
    band = [(-24, -82), (22, -84), (23, -74), (-24, -72)]
    _poly(ctx, band, CHAR_COL, lw=1.5)
    _seg(ctx, (-20, -80), (18, -82), 1.2, shade(CHAR_COL, 1.35), outline=False)
    ctx.restore()


# ---------------------------------------------------------------- điểm vào
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead. expr: neutral | angry | determined |
    sad | shout | smile | fear. mouth: X | A | E | I | O | U | F."""
    kit = kit or {}
    ph = float(ph) % 1.0
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VISEME:
        mouth = "X"
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, kit, expr, mouth, ph)
        else:
            _full(ctx, kit, anim, ph, expr, mouth)
    finally:
        ctx.restore()
