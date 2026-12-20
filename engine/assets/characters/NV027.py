# -*- coding: utf-8 -*-
"""NV027 Phạm Tu - tướng Vạn Xuân, già, giáp đỏ, mũ đồng chóp, cầm đao lớn, cưỡi ngựa.

Nguồn sáng: mặt trời buổi sáng từ phía trên-trái; mặt phải và đáy các khối tối hơn."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV027", "ten": "Phạm Tu", "height": 1.0}

TAU = math.tau
ARMOR = hex2rgb("#922B21")
IRON = (0.74, 0.74, 0.77)
HAIR = (0.90, 0.89, 0.86)
DARK = (0.22, 0.10, 0.07)
TEETH = (0.97, 0.95, 0.90)
BRONZE = (0.62, 0.42, 0.14)

VISEME = {
    "X": (0.34, 0.00, 0.00), "A": (0.30, 0.36, 0.00), "E": (0.42, 0.16, 0.00),
    "I": (0.46, 0.08, 0.10), "O": (0.15, 0.22, 0.00), "U": (0.10, 0.12, 0.00),
    "F": (0.26, 0.04, 0.00),
}
EXPR = {
    "neutral":    dict(mouth=(0.30, 0.00, 0.00), eye=0.90, brow=(0.00, 0.00)),
    "angry":      dict(mouth=(0.34, 0.00, -0.06), eye=0.55, brow=(0.16, 0.00)),
    "determined": dict(mouth=(0.36, 0.02, -0.02), eye=0.62, brow=(0.09, 0.00)),
    "sad":        dict(mouth=(0.28, 0.00, -0.12), eye=0.80, brow=(-0.14, 0.02)),
    "shout":      dict(mouth=(0.30, 0.42, 0.00), eye=1.10, brow=(-0.04, 0.12)),
    "smile":      dict(mouth=(0.42, 0.05, 0.12), eye=0.50, brow=(0.00, 0.00)),
    "fear":       dict(mouth=(0.20, 0.26, 0.00), eye=1.30, brow=(-0.15, 0.14)),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ellipse(ctx, x, y, rx, ry, rgb, outline=False, lw=1.0):
    ctx.save()
    ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, rx, a=0.30):
    _ellipse(ctx, 0, 2, rx, rx * 0.11, (0.05, 0.03, 0.02, ), False)
    ctx.set_source_rgba(0.05, 0.03, 0.02, a)


def _shadow_draw(ctx, rx, a=0.30):
    ctx.save()
    ctx.translate(0, 2); ctx.scale(rx, rx * 0.11)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, a)
    ctx.fill()


def _side_shade(ctx, quad, rgb, k=0.42):
    tl, tr, br, bl = quad
    _poly(ctx, [tr, mix(tr, tl, k), mix(br, bl, k), br], shade(rgb, 0.72), outline=False)


# ---------------------------------------------------------------- mặt
def _face(ctx, cx, cy, r, skin, expr, mouth, ph):
    e = EXPR.get(expr, EXPR["neutral"])
    s = hex2rgb(skin)
    s = mix(s, (1, 0.85, 0.65), 0.15)
    _circle(ctx, cx, cy, r, s, lw=max(0.8, r * 0.07))
    # mảng tối bên phải (không dùng clip)
    ctx.arc(cx, cy, r * 0.97, -1.0, 1.0); ctx.close_path(); _c(ctx, shade(s, 0.8)); ctx.fill()
    # râu bạc ngắn ở cằm, chừa chỗ cho miệng
    beard = [(cx - r * 0.80, cy + r * 0.30), (cx - r * 0.30, cy + r * 0.40), (cx + r * 0.35, cy + r * 0.40),
             (cx + r * 0.80, cy + r * 0.30), (cx + r * 0.55, cy + r * 0.80), (cx + r * 0.05, cy + r * 1.12),
             (cx - r * 0.45, cy + r * 0.80)]
    _poly(ctx, beard, HAIR, lw=max(0.6, r * 0.05))
    wr = mix(s, DARK, 0.5)
    _seg(ctx, (cx - r * 0.25, cy - r * 0.66), (cx + r * 0.25, cy - r * 0.64), max(0.6, r * 0.04), wr, outline=False)
    ti, lift = e["brow"]
    bw = max(1.4, r * 0.15)
    for ex in (cx - r * 0.32, cx + r * 0.34):
        ix, ox = ex + r * 0.22, ex - r * 0.26
        yin = cy - r * 0.42 + ti * r - lift * r * 0.4
        yout = cy - r * 0.44 - lift * r * 0.9
        if ex < cx:
            ix, ox = ex + r * 0.22, ex - r * 0.26
        else:
            ix, ox = ex - r * 0.22, ex + r * 0.26
        _seg(ctx, (ox, yout), (ix, yin), bw, HAIR, outline=False)
        _seg(ctx, (ox, yout), (ix, yin), max(0.5, bw * 0.3), DARK, outline=False)
    eh = r * 0.15 * e["eye"]
    for ex in (cx - r * 0.32, cx + r * 0.34):
        ey = cy - r * 0.16
        _poly(ctx, [(ex - r * 0.2, ey), (ex, ey - eh), (ex + r * 0.2, ey), (ex, ey + eh * 0.8)],
              (0.98, 0.97, 0.94), lw=max(0.5, r * 0.04))
        _circle(ctx, ex + r * 0.05, ey, max(0.8, r * 0.10), DARK, outline=False)
        if expr in ("angry", "determined", "sad"):
            k = 1 if expr == "sad" else -1
            _seg(ctx, (ex - r * 0.22, ey - eh * 0.4 + k * r * 0.03), (ex + r * 0.22, ey - eh * 0.4 - k * r * 0.03),
                 max(0.8, r * 0.09), s, outline=False)
    _seg(ctx, (cx + r * 0.04, cy - r * 0.05), (cx + r * 0.20, cy + r * 0.20), max(0.6, r * 0.07), wr, outline=False)
    _seg(ctx, (cx + r * 0.02, cy + r * 0.22), (cx + r * 0.20, cy + r * 0.22), max(0.6, r * 0.07), wr, outline=False)
    _mouth(ctx, cx + r * 0.04, cy + r * 0.56, r, mouth, expr)


def _mouth(ctx, x, y, r, mouth, expr):
    if mouth in VISEME and mouth != "X":
        w, h, c = VISEME[mouth]
    else:
        w, h, c = EXPR.get(expr, EXPR["neutral"])["mouth"]
    W, H, C = w * r, h * r, c * r
    lw = max(0.8, r * 0.09)
    if H < 0.02 * r:
        if mouth == "F":
            _poly(ctx, [(x - W * 0.8, y - 0.05 * r), (x + W * 0.8, y - 0.05 * r),
                        (x + W * 0.8, y + 0.02 * r), (x - W * 0.8, y + 0.02 * r)], TEETH, outline=False)
        ctx.move_to(x - W, y - C)
        ctx.curve_to(x - W * 0.4, y + 0.06 * r, x + W * 0.4, y + 0.06 * r, x + W, y - C)
        ctx.set_line_width(lw); _c(ctx, DARK); ctx.stroke()
    elif mouth in ("O", "U"):
        _ellipse(ctx, x, y, W * 1.1, H * 0.95, DARK, outline=True, lw=lw * 0.6)
    else:
        _poly(ctx, [(x - W, y - C), (x - W * 0.2, y - H * 0.5), (x + W * 0.3, y - H * 0.5), (x + W, y - C),
                    (x + W * 0.2, y + H * 0.5), (x - W * 0.4, y + H * 0.5)], DARK, lw=lw * 0.6)
        if H > 0.12 * r:
            _poly(ctx, [(x - W * 0.6, y - H * 0.5), (x + W * 0.6, y - H * 0.5),
                        (x + W * 0.5, y - H * 0.15), (x - W * 0.5, y - H * 0.15)], TEETH, outline=False)


# ---------------------------------------------------------------- mũ
def _helmet(ctx, hx, hy, r, kit):
    gold = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    red = hex2rgb(kit.get("mau_co", "#B71C1C"))
    _circle(ctx, hx - r * 0.9, hy - r * 0.5, r * 0.32, HAIR, lw=0.8)
    quad = [(hx - r * 1.1, hy - r * 0.45), (hx + r * 1.1, hy - r * 0.45),
            (hx + r * 0.25, hy - r * 2.3), (hx - r * 0.5, hy - r * 2.0)]
    _poly(ctx, quad, BRONZE, lw=max(1.0, r * 0.08))
    _side_shade(ctx, [quad[3], quad[2], quad[1], quad[0]], BRONZE, k=0.5)
    _seg(ctx, (hx - r * 1.15, hy - r * 0.45), (hx + r * 1.15, hy - r * 0.45), max(1.2, r * 0.14), gold)
    _seg(ctx, (hx - r * 0.3, hy - r * 1.2), (hx + r * 0.2, hy - r * 1.2), max(1.0, r * 0.10), gold, outline=False)
    _seg(ctx, (hx + r * 0.25, hy - r * 2.3), (hx + r * 0.9, hy - r * 1.75), max(1.0, r * 0.15), red)


# ---------------------------------------------------------------- đao
def _dao(ctx, hand, ang, kit):
    gold = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    _seg(ctx, (hand[0] - d[0] * 14, hand[1] - d[1] * 14), hand, 4, (0.32, 0.18, 0.10))
    _seg(ctx, (hand[0] - n[0] * 8, hand[1] - n[1] * 8), (hand[0] + n[0] * 8, hand[1] + n[1] * 8), 3, gold)
    base = (hand[0] + d[0] * 8, hand[1] + d[1] * 8)
    left, right = [], []
    for i in range(6):
        t = i / 5
        px = base[0] + d[0] * 90 * t + n[0] * 9 * t * t
        py = base[1] + d[1] * 90 * t + n[1] * 9 * t * t
        w = 9.5 * (1 - 0.55 * t) if t > 0 else 4.0
        left.append((px + n[0] * w, py + n[1] * w))
        right.append((px - n[0] * w * 0.4, py - n[1] * w * 0.4))
    _poly(ctx, left + right[::-1], IRON, lw=1.6)


# ---------------------------------------------------------------- người
def _figure(ctx, kit, anim, ph, mounted, hip, expr, mouth, head_r, skin):
    p = pose(anim, ph, "slash")
    if mounted:
        p["sit"] = True
    cloth = hex2rgb(kit.get("mau_ao", "#A1371B"))
    cape = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    pants = shade(cloth, 0.6)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    sk = hex2rgb(skin)

    def leg(lg, col):
        if p["sit"]:
            k = (hip[0] + 20, hip[1]); f = (hip[0] + 26, hip[1] + 22)
        else:
            k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], DARK, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 8, col); _seg(ctx, e, h, 7, col)
        _circle(ctx, h[0], h[1], 3.4, sk, lw=1)
        return h, a[0] + a[1]

    leg(p["legB"], shade(pants, 0.85))
    arm(p["armB"], shade(ARMOR, 0.75))
    _poly(ctx, [(sh[0] - 4, sh[1] - 8), (sh[0] + 4, sh[1] - 2), (hip[0] - 14, hip[1] + 30),
                (hip[0] - 38, hip[1] + 24), (hip[0] - 32, hip[1] - 8)], shade(cape, 0.85), lw=1.5)
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 12 * n[0], sh[1] + 12 * n[1]), (sh[0] - 12 * n[0], sh[1] - 12 * n[1])]
    _poly(ctx, torso, ARMOR, lw=1.8)
    _side_shade(ctx, [torso[3], torso[2], torso[1], torso[0]], ARMOR, k=0.45)
    for i in range(1, 4):
        t = i / 4
        _seg(ctx, mix(torso[0], torso[3], t), mix(torso[1], torso[2], t), 1.4, trim, outline=False)
    _circle(ctx, sh[0] - 2, sh[1] - 2, 7, shade(ARMOR, 1.1), lw=1.2)
    _poly(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hip[0] + 16, hip[1] + 15),
                (hip[0] - 16, hip[1] + 15)], shade(ARMOR, 0.85), lw=1.5)
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), 3, trim, outline=False)
    leg(p["legF"], pants)
    _face(ctx, head[0], head[1], head_r, skin, expr, mouth, ph)
    _helmet(ctx, head[0], head[1], head_r, kit)
    hF, aF = arm(p["armF"], ARMOR)
    _dao(ctx, hF, aF, kit)


# ---------------------------------------------------------------- ngựa trắng (không kèm người)
def _horse(ctx, kit, anim, ph):
    coat = (0.93, 0.91, 0.86)
    dark = shade(coat, 0.72)
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (6 if run else 2) * abs(s)
    amp = 34 if run else 18
    mane = (0.12, 0.08, 0.06)

    def legs(xs, col, offs):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off)) if anim != "idle" else 0
            top = (x, -70 - bob); k = _pt(top, a, 36); f = _pt(k, a - (30 if a > 0 else 5), 34)
            _seg(ctx, top, k, 9, col); _seg(ctx, k, f, 6, col)
    legs((-48, 40), dark, (0.5, 0.0))
    ctx.move_to(-70, -92 - bob); ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7); _c(ctx, mane); ctx.stroke()
    _ellipse(ctx, -5, -88 - bob, 68, 30, coat, True, 2)
    _ellipse(ctx, 20, -76 - bob, 46, 14, shade(coat, 0.85))
    nod = 4 * s if run else 0
    _poly(ctx, [(40, -100 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], coat)
    _poly(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)], coat)
    _seg(ctx, (60, -144 - bob + nod), (36, -102 - bob), 6, mane, outline=False)
    _circle(ctx, 74, -136 - bob + nod, 2, (0, 0, 0), outline=False)
    legs((-38, 50), coat, (0.0, 0.5))
    trim = hex2rgb(kit.get("mau_vien", "#ffcc00"))
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)], hex2rgb(kit.get("mau_co", "#B71C1C")))
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, trim, outline=False)
    return bob


# ---------------------------------------------------------------- bust
def _bust(ctx, kit, anim, ph, expr, mouth):
    skin = kit.get("mau_da", "#C68E5A")
    cloth = hex2rgb(kit.get("mau_ao", "#A1371B"))
    cape = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    bob = 1.0 * math.sin(TAU * ph)
    _poly(ctx, [(-40, 50), (-38, -14 + bob), (-14, -26 + bob), (14, -26 + bob), (38, -14 + bob), (40, 50)],
          shade(cape, 0.9), lw=2)
    body = [(-30, -22 + bob), (30, -22 + bob), (32, 50), (-32, 50)]
    _poly(ctx, body, ARMOR, lw=2)
    _side_shade(ctx, body, ARMOR, k=0.42)
    for i in range(3):
        y = -4 + i * 14 + bob
        _seg(ctx, (-30, y), (30, y), 2, trim, outline=False)
    _poly(ctx, [(-13, -26 + bob), (13, -26 + bob), (0, -8 + bob)], cloth, lw=1.5)
    for sx in (-1, 1):
        _circle(ctx, sx * 31, -17 + bob, 11, shade(ARMOR, 1.1), lw=2)
        _seg(ctx, (sx * 31, -24 + bob), (sx * 31, -10 + bob), 2, trim, outline=False)
    hc = (0, -52 + bob)
    _face(ctx, hc[0], hc[1], 27, skin, expr, mouth, ph)
    _helmet(ctx, hc[0], hc[1], 27, kit)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, kit, anim, ph, expr, mouth)
            return
        skin = kit.get("mau_da", "#C68E5A")
        if anim in ("die", "dead"):
            _shadow_draw(ctx, 90, 0.26)
            ctx.save()
            ctx.translate(-10, 0)
            ctx.rotate(math.radians(pose(anim, ph, "slash")["rot"]))
            _figure(ctx, kit, anim, ph, False, (0, -50), "sad" if anim == "dead" else expr, "X", 11, skin)
            ctx.restore()
            return
        h_anim = anim if anim in ("walk", "run", "attack") else "idle"
        _shadow_draw(ctx, 135, 0.30)
        bob_h = _horse(ctx, kit, h_anim, ph)
        f_anim = "attack" if anim == "attack" else ("run" if h_anim == "run" else "idle")
        _figure(ctx, kit, f_anim, ph, True, (-4, -98 - bob_h), expr, mouth, 11, skin)
    finally:
        ctx.restore()
