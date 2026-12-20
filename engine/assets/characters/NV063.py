# -*- coding: utf-8 -*-
"""NV063 - Đinh Điền, đại thần nhà Đinh dấy binh (979-980). Cắt giấy 2D bằng cairo.
Trang phục: giáp đồng, nón đồng có tua đỏ, áo lót màu kit, không chữ Latin.
Quy ước tọa độ theo engine.rig: gốc tại điểm chạm đất, quay mặt sang phải."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV063", "ten": "Đinh Điền", "height": 1.0}

TAU = math.tau
BRONZE = (0.80, 0.60, 0.28)
INK = (0.12, 0.08, 0.06)
LIP = (0.52, 0.24, 0.20)
MOUTH_IN = (0.28, 0.08, 0.07)
TEETH = (0.96, 0.94, 0.88)
EYE_W = (0.97, 0.95, 0.90)
BEARD = (0.14, 0.11, 0.09)
SASH = hex2rgb("#7D6608")
BOOT = (0.20, 0.14, 0.10)
GRIP = (0.25, 0.14, 0.08)
IRON = (0.78, 0.80, 0.82)
LIGHT = (1.0, 0.97, 0.88)
SKIN = hex2rgb("#C68E5A")

# brow=(đầu ngoài dy, đầu trong dy), eye=độ mở mắt, curve=độ cong khóe miệng, open=độ mở miệng, lid=mí trên đè xuống
EXPR = {
    "neutral":    dict(brow=(0.0, 0.0),    eye=0.090, curve=0.0,   open=1.0, lid=0.0),
    "angry":      dict(brow=(-0.06, 0.18), eye=0.075, curve=0.07,  open=0.9, lid=0.5),
    "determined": dict(brow=(0.0, 0.10),   eye=0.080, curve=0.01,  open=0.8, lid=0.25),
    "sad":        dict(brow=(0.14, -0.12), eye=0.080, curve=0.12,  open=0.9, lid=0.3),
    "shout":      dict(brow=(-0.08, 0.06), eye=0.105, curve=0.0,   open=1.6, lid=0.15),
    "smile":      dict(brow=(0.0, -0.04),  eye=0.040, curve=-0.12, open=0.8, lid=0.0),
    "fear":       dict(brow=(-0.16, -0.16), eye=0.130, curve=0.03, open=1.3, lid=0.0),
}

# (độ mở, nửa độ rộng, môi tròn) theo đơn vị R
VISEME = {
    "X": (0.00, 0.28, 0),
    "A": (0.46, 0.30, 0),
    "E": (0.22, 0.38, 0),
    "I": (0.08, 0.42, 0),
    "O": (0.44, 0.19, 1),
    "U": (0.20, 0.13, 1),
    "F": (0.12, 0.30, 0),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, a=1.0, outline=False, lw=1.5):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(rx, 1e-3), max(ry, 1e-3))
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    if outline:
        _c(ctx, rgb, a); ctx.fill_preserve()
        ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        _c(ctx, rgb, a); ctx.fill()


def _kit_cols(kit):
    return dict(
        cloth=hex2rgb(kit.get("mau_ao", "#B26A00")),
        armor=mix(hex2rgb(kit.get("mau_giap", "#6D4C41")), BRONZE, 0.35),
        trim=hex2rgb(kit.get("mau_vien", "#FFEB3B")),
        skin=hex2rgb(kit.get("mau_da", "#C68E5A")),
        red=hex2rgb(kit.get("mau_co", "#E65100")),
    )


def _lit(rgb, t):
    return mix(rgb, LIGHT, t) if t > 0 else shade(rgb, 1.0 + t)


# ---------------------------------------------------------------- mặt
def _mouth(ctx, hx, hy, R, mouth, ec):
    open_, hw, rnd = VISEME.get(mouth, VISEME["X"])
    o = open_ * ec["open"] * R
    w = hw * R
    cx, cy = hx + 0.66 * R, hy + 0.44 * R
    c = ec["curve"] * R
    lwid = max(1.3, 0.08 * R)
    if mouth == "X" or o < 0.02 * R:
        ctx.move_to(cx - w, cy + c)
        ctx.curve_to(cx - w * 0.3, cy, cx + w * 0.3, cy, cx + w, cy + c)
        ctx.set_line_width(lwid + 1.4); _c(ctx, OUTLINE); ctx.stroke_preserve()
        ctx.set_line_width(lwid); _c(ctx, LIP); ctx.stroke()
        return
    lw = max(1.0, 0.07 * R)
    if rnd:
        _ell(ctx, cx, cy, w * 0.9, o * 0.55, MOUTH_IN, outline=True, lw=lw)
        _ell(ctx, cx, cy + o * 0.22, w * 0.55, o * 0.2, (0.6, 0.25, 0.22))
    else:
        _poly(ctx, [(cx - w, cy + c), (cx, cy - o * 0.5), (cx + w, cy + c), (cx, cy + o * 0.55)],
              MOUTH_IN, lw=lw)
        if o > 0.12 * R:
            _ell(ctx, cx, cy + o * 0.28, w * 0.45, o * 0.16, (0.65, 0.28, 0.25))
    if mouth == "F":
        _poly(ctx, [(cx - w * 0.7, cy - o * 0.4), (cx + w * 0.7, cy - o * 0.4),
                    (cx + w * 0.7, cy - o * 0.02), (cx - w * 0.7, cy - o * 0.02)], TEETH, outline=False)
    elif o > 0.10 * R and not rnd:
        _poly(ctx, [(cx - w * 0.8, cy - o * 0.45), (cx + w * 0.8, cy - o * 0.45),
                    (cx + w * 0.8, cy - o * 0.15), (cx - w * 0.8, cy - o * 0.15)], TEETH, outline=False)


def _face(ctx, hx, hy, R, expr, mouth):
    ec = EXPR.get(expr, EXPR["neutral"])

    def P(dx, dy):
        return hx + dx * R, hy + dy * R

    lw = max(1.0, 0.08 * R)
    # mặt tối bên phải (nguồn sáng trái trên) + bóng dưới nón
    _poly(ctx, [P(0.50, -0.9), P(0.98, -0.5), P(1.0, 0.5), P(0.60, 0.95), P(0.40, 0.2)],
          shade(SKIN, 0.86), outline=False)
    _poly(ctx, [P(-0.9, -0.5), P(0.9, -0.5), P(0.9, -0.36), P(-0.9, -0.36)], shade(SKIN, 0.78), outline=False)
    _circle(ctx, *P(-0.12, 0.05), 0.17 * R, shade(SKIN, 0.78), lw=1.0)
    if expr == "smile":
        _ell(ctx, *P(0.58, 0.18), 0.2 * R, 0.1 * R, (0.85, 0.4, 0.3), a=0.45)
    # nếp trán khi mày nhướng
    if ec["brow"][0] + ec["brow"][1] < -0.1 or ec["brow"][1] > 0.1:
        for yy in (-0.64, -0.56):
            _seg(ctx, P(0.25, yy), P(0.72, yy - 0.03), max(0.8, 0.03 * R), shade(SKIN, 0.6), outline=False)
    for ex in (0.28, 0.62):
        ex_c, ey = P(ex, -0.14)
        ry = ec["eye"] * R * 1.5
        _ell(ctx, ex_c, ey, 0.17 * R, ry, EYE_W, outline=True, lw=max(0.9, 0.035 * R))
        _circle(ctx, ex_c + 0.04 * R, ey + 0.01 * R, min(0.095 * R, ry * 0.95), INK, outline=False)
        _circle(ctx, ex_c + 0.06 * R, ey - 0.03 * R, max(0.5, 0.025 * R), EYE_W, outline=False)
        lid = ec["lid"]
        top = ey - ry
        slope = 0.0
        if expr == "angry" or expr == "determined":
            slope = 0.09 * R if ex < 0.5 else -0.0
        if lid > 0:
            sgn = -1 if expr == "sad" else 1
            _poly(ctx, [(ex_c - 0.18 * R, top - 1), (ex_c + 0.18 * R, top - 1),
                        (ex_c + 0.18 * R, top + ry * lid * (1 + (0.3 if sgn > 0 else -0.3))),
                        (ex_c - 0.18 * R, top + ry * lid * (1 - (0.3 if sgn > 0 else -0.3)))],
                  shade(SKIN, 0.7), outline=False)
        _seg(ctx, (ex_c - 0.18 * R, top + ry * lid * 0.6), (ex_c + 0.17 * R, top + ry * lid * 0.9 - slope * 0.1),
             max(1.3, 0.06 * R), INK, outline=False)
    bl, br = ec["brow"]
    for ex in (0.28, 0.62):
        _seg(ctx, P(ex - 0.19, -0.46 + bl), P(ex + 0.18, -0.46 + br), lw * 1.5, (0.16, 0.10, 0.07), outline=False)
    _seg(ctx, P(0.74, -0.12), P(0.92, 0.14), lw * 0.9, shade(SKIN, 0.62), outline=False)
    _seg(ctx, P(0.92, 0.14), P(0.78, 0.20), lw * 0.8, shade(SKIN, 0.62), outline=False)
    # ria mép mảnh nằm sát mũi, râu cằm tách xa miệng
    _poly(ctx, [P(0.66, 0.25), P(1.02, 0.22), P(0.98, 0.29), P(0.70, 0.30)], BEARD, outline=False)
    _poly(ctx, [P(0.50, 0.76), P(0.90, 0.70), P(0.84, 1.02), P(0.62, 1.08), P(0.46, 0.90)],
          BEARD, outline=False)
    _mouth(ctx, hx, hy, R, mouth, ec)


def _helmet(ctx, hx, hy, R, kit):
    k = _kit_cols(kit)
    bronze = mix(hex2rgb(kit.get("mau_giap", "#6D4C41")), BRONZE, 0.5)

    def P(dx, dy):
        return hx + dx * R, hy + dy * R

    _seg(ctx, P(-0.92, -0.42), P(-0.86, 0.55), max(1.5, 0.12 * R), (0.20, 0.14, 0.08), outline=False)
    ctx.move_to(*P(0.12, -1.62))
    ctx.curve_to(*P(-0.20, -1.98), *P(-0.92, -1.86), *P(-1.22, -1.18))
    ctx.curve_to(*P(-0.96, -1.62), *P(-0.50, -1.62), *P(-0.20, -1.48))
    ctx.close_path(); _c(ctx, shade(k["red"], 0.9)); ctx.fill_preserve()
    ctx.set_line_width(max(1.0, 0.1 * R)); _c(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [P(-1.02, -0.44), P(1.02, -0.44), P(0.16, -1.66), P(0.02, -1.66)], bronze,
          lw=max(1.5, 0.15 * R))
    _poly(ctx, [P(0.30, -1.30), P(0.16, -1.64), P(1.0, -0.46), P(0.5, -0.46)], shade(bronze, 0.75), outline=False)
    _poly(ctx, [P(-0.90, -0.80), P(-0.20, -1.36), P(-0.30, -1.06), P(-0.84, -0.60)],
          _lit(bronze, 0.4), outline=False)
    _seg(ctx, P(-0.02, -1.66), P(0.14, -1.42), max(1.0, 0.08 * R), _lit(bronze, 0.35), outline=False)
    _poly(ctx, [P(-1.10, -0.44), P(1.10, -0.44), P(1.04, -0.58), P(-1.04, -0.58)], k["trim"],
          lw=max(1.0, 0.1 * R))


# ---------------------------------------------------------------- kiếm
def _sword(ctx, hand, ang, kit, R=1.0):
    k = _kit_cols(kit)
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    L = 50
    guard = (hand[0] + d[0] * 6, hand[1] + d[1] * 6)
    tip = (hand[0] + d[0] * (6 + L), hand[1] + d[1] * (6 + L))
    _seg(ctx, (hand[0] - d[0] * 6, hand[1] - d[1] * 6), guard, 3.5, GRIP)
    _seg(ctx, (guard[0] + n[0] * 6, guard[1] + n[1] * 6), (guard[0] - n[0] * 6, guard[1] - n[1] * 6),
         2.5, k["trim"])
    _seg(ctx, guard, tip, 3.2, IRON)
    _seg(ctx, (guard[0] + d[0] * 10 - n[0] * 0.9, guard[1] + d[1] * 10 - n[1] * 0.9),
         (guard[0] + d[0] * 30 - n[0] * 0.9, guard[1] + d[1] * 30 - n[1] * 0.9), 0.8, LIGHT, outline=False)
    return tip


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    k = _kit_cols(kit)
    attack = "slash"
    p = pose(anim, ph, attack)
    cloth, armor, trim, skin, red = k["cloth"], k["armor"], k["trim"], k["skin"], k["red"]
    pants = shade(cloth, 0.6)
    R = 11.0
    # bóng dưới chân vẽ trước khi xoay, thu nhỏ khi nhảy/ngã
    _ell(ctx, 0, 2, 42 + (10 if p["rot"] else 0), 7, (0, 0, 0), a=0.28)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    breath = 0.7 * math.sin(TAU * ph) if anim == "idle" else 0.0
    hip = (0, -50 - p["bob"] - breath * 0.3)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30 + breath)
    head = _pt(sh, 180 + lean, 12)
    if mouth != "X":
        head = (head[0], head[1] + 0.6)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    flut = 4 * math.sin(TAU * ph) if anim in ("walk", "run") else 1.5 * math.sin(TAU * ph)

    def leg(lg, col):
        kk = _pt(hip, lg[0], 26); f = _pt(kk, lg[0] - lg[1], 24)
        _seg(ctx, hip, kk, 10, col); _seg(ctx, kk, f, 9, col)
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 3), (f[0] + 10, f[1] + 3), (f[0] - 4, f[1] + 3)],
              BOOT, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 16); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 8, col); _seg(ctx, e, h, 7, col)
        _circle(ctx, h[0], h[1], 3.6, skin, lw=1)
        return h, a[0] + a[1]

    _poly(ctx, [(sh[0] - 3, sh[1] - 2), (sh[0] + 4, sh[1]), (hip[0] - 14, hip[1] + 38 + flut),
                (hip[0] - 36, hip[1] + 30 - flut), (hip[0] - 28, hip[1] - 6)], shade(red, 0.78))
    hB, aB = arm(p["armB"], shade(cloth, 0.8))
    tip = _sword(ctx, hB, aB, kit)
    if anim == "attack" and 0.2 < ph < 0.6:
        ctx.move_to(*hB)
        ctx.curve_to(hB[0] + 30, hB[1] - 30, tip[0] + 10, tip[1] - 20, tip[0], tip[1])
        ctx.set_line_width(3); _c(ctx, (1, 0.95, 0.7), 0.5); ctx.stroke()
    leg(p["legB"], shade(pants, 0.85))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, armor, lw=1.6)
    mA, mB = mix(torso[0], torso[1], 0.5), mix(torso[3], torso[2], 0.5)
    _poly(ctx, [mA, torso[1], torso[2], mB], shade(armor, 0.62), outline=False)
    _poly(ctx, [torso[3], mB, mix(torso[3], torso[2], 0.2), mix(torso[0], torso[3], 0.5)],
          _lit(armor, 0.22), outline=False)
    for i in range(1, 4):
        t = i / 4
        _seg(ctx, mix(torso[0], torso[3], t), mix(torso[1], torso[2], t), 1.0, shade(armor, 0.62), outline=False)
    _circle(ctx, sh[0] - 2 * n[0], sh[1] - 2 * n[1], 7, _lit(armor, 0.15), lw=1.3)
    _seg(ctx, (hip[0] - 12 * n[0], hip[1] - 1), (hip[0] + 12 * n[0], hip[1] - 1), 3.5, SASH, outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
               (hip[0] - 15, hip[1] + 16)], shade(armor, 0.8), lw=1.5)
    for xx in (-6, 0, 6):
        _seg(ctx, (hip[0] + xx, hip[1] + 1), (hip[0] + xx * 1.2, hip[1] + 15), 1, trim, outline=False)
    leg(p["legF"], pants)
    _circle(ctx, head[0], head[1], R, skin)
    _face(ctx, head[0], head[1], R, expr, mouth)
    _helmet(ctx, head[0], head[1], R, kit)
    arm(p["armF"], cloth)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, anim, ph, expr, mouth):
    k = _kit_cols(kit)
    cloth, armor, trim, skin, red = k["cloth"], k["armor"], k["trim"], k["skin"], k["red"]
    s = math.sin(TAU * ph)
    br = (1.0 if anim != "idle" else 0.6) * s
    jaw = 0.0 if mouth == "X" else 1.6
    R = 28.0
    hc = (6 + (1.0 if expr in ("shout", "angry") else 0), -80 + br + jaw)
    _poly(ctx, [(-10, -52), (14, -52), (14, -38), (-10, -38)], shade(skin, 0.85), lw=1.5)
    _poly(ctx, [(-46, 20), (-52, -20), (-40, -36), (-22, -46)], shade(red, 0.78), lw=2)
    _poly(ctx, [(-46, 40), (-46, -30 + br * 0.5), (-30, -44 + br), (30, -44 + br), (46, -30 + br * 0.5), (46, 40)],
          armor, lw=2.2)
    _poly(ctx, [(10, -42), (46, -30), (46, 40), (14, 40)], shade(armor, 0.62), outline=False)
    _poly(ctx, [(-44, -28), (-26, -42), (-18, 36), (-44, 36)], _lit(armor, 0.22), outline=False)
    for y in (-14, 4, 22):
        _seg(ctx, (-46, y), (46, y), 1.2, shade(armor, 0.6), outline=False)
    _seg(ctx, (-44, 18), (44, 18), 4, SASH, outline=False)
    _circle(ctx, -36, -36 + br, 11, _lit(armor, 0.15), lw=1.8)
    _circle(ctx, 36, -36 + br, 11, shade(armor, 0.8), lw=1.8)
    if expr in ("shout", "determined", "angry"):
        e, h = (56, -48), (66, -68 - 1.5 * s)
    else:
        e, h = (56, -14), (60, 6)
    _seg(ctx, (38, -34), e, 13, cloth)
    _seg(ctx, e, h, 11, cloth)
    _seg(ctx, (38, -34), e, 4, _lit(cloth, 0.2), outline=False)
    _circle(ctx, h[0], h[1], 6.5, skin, lw=1.4)
    for i in range(3):  # các ngón tay nắm
        _circle(ctx, h[0] + 3 + i * 0.5, h[1] - 3 + i * 3, 2.4, shade(skin, 0.9), lw=0.8)
    _circle(ctx, hc[0], hc[1], R, skin, lw=2.0)
    _face(ctx, hc[0], hc[1], R, expr, mouth)
    _helmet(ctx, hc[0], hc[1], R, kit)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân; view="bust": cận cảnh nửa người.
    anim: idle | walk | run | attack | die | dead ; expr: neutral | angry | determined |
    sad | shout | smile | fear ; mouth: X | A | E | I | O | U | F."""
    ph = ph % 1.0 if anim not in ("die", "dead") else min(ph, 1.0)
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VISEME:
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, anim, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
