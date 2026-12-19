# -*- coding: utf-8 -*-
"""NV027 Phạm Tu - tướng Vạn Xuân, già, giáp đỏ, mũ đồng chóp, cầm đao lớn, cưỡi ngựa.

Nguồn sáng: mặt trời buổi sáng từ phía trên-trái; mặt phải và đáy các khối tối hơn.
Chỉ dùng math, cairo và các tiện ích của engine.rig (không đọc file, không random toàn cục)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose, draw_horse

META = {"id": "NV027", "ten": "Phạm Tu", "height": 1.0}

TAU = math.tau
ARMOR = hex2rgb("#922B21")          # màu giáp đỏ của nhân vật
IRON = (0.74, 0.74, 0.77)
HAIR = (0.86, 0.85, 0.82)           # tóc, râu bạc (người già)
DARK = (0.22, 0.10, 0.07)
TEETH = (0.97, 0.95, 0.90)

# khẩu hình: (độ rộng, độ mở, độ nhếch khóe môi) theo đơn vị r
VISEME = {
    "X": (0.34, 0.00, 0.00), "A": (0.30, 0.36, 0.00), "E": (0.42, 0.16, 0.00),
    "I": (0.46, 0.08, 0.10), "O": (0.15, 0.22, 0.00), "U": (0.10, 0.12, 0.00),
    "F": (0.26, 0.04, 0.00),
}
# biểu cảm khi không nói: (độ rộng, độ mở, độ nhếch) ; mắt: độ mở ; mày: (độ nghiêng trong, nâng)
EXPR = {
    "neutral":    dict(mouth=(0.30, 0.00, 0.00), eye=0.90, brow=(0.00, 0.00)),
    "angry":      dict(mouth=(0.34, 0.00, -0.06), eye=0.55, brow=(0.14, 0.00)),
    "determined": dict(mouth=(0.36, 0.02, -0.02), eye=0.62, brow=(0.08, 0.00)),
    "sad":        dict(mouth=(0.28, 0.00, -0.12), eye=0.80, brow=(-0.12, 0.02)),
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
    """bóng đổ dưới chân/ngựa, dẹt, đậm ở giữa."""
    ctx.save()
    ctx.translate(0, 2); ctx.scale(rx, rx * 0.11)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, a)
    ctx.fill()


def _side_shade(ctx, quad, rgb, k=0.42):
    """tô phần tối bên phải (đối diện nguồn sáng) của một tứ giác."""
    tl, tr, br, bl = quad
    _poly(ctx, [tr, mix(tr, tl, k), mix(br, bl, k), br], shade(rgb, 0.72), outline=False)


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, cx, cy, r, skin, expr, mouth, ph):
    e = EXPR.get(expr, EXPR["neutral"])
    s = hex2rgb(skin)
    # đầu + mảng sáng/tối (sáng từ trái)
    _circle(ctx, cx, cy, r, s)
    ctx.save()
    ctx.arc(cx, cy, r, 0, TAU); ctx.clip()
    _circle(ctx, cx + r * 0.6, cy + r * 0.1, r * 1.0, shade(s, 0.82), outline=False)
    ctx.restore()
    ctx.arc(cx, cy, r, 0, TAU); ctx.set_line_width(max(0.8, r * 0.07)); _c(ctx, OUTLINE); ctx.stroke()
    # râu bạc: cằm và má dưới, phủ quanh miệng
    beard = [(cx - r * 0.85, cy + r * 0.20), (cx - r * 0.35, cy + r * 0.62),
             (cx + r * 0.30, cy + r * 1.02), (cx + r * 0.78, cy + r * 0.55), (cx + r * 0.55, cy + r * 0.05)]
    _poly(ctx, beard, HAIR, lw=max(0.6, r * 0.05))
    # nếp nhăn trán và đuôi mắt
    wr = mix(s, DARK, 0.45)
    _seg(ctx, (cx - r * 0.2, cy - r * 0.62), (cx + r * 0.25, cy - r * 0.60), max(0.6, r * 0.04), wr, outline=False)
    _seg(ctx, (cx + r * 0.55, cy - r * 0.18), (cx + r * 0.72, cy - r * 0.08), max(0.6, r * 0.04), wr, outline=False)
    # mày bạc rậm, nghiêng theo biểu cảm
    ti, lift = e["brow"]
    bw = max(1.2, r * 0.13)
    for ex, inner_dir in ((cx - r * 0.30, 1), (cx + r * 0.30, 1)):
        ix = ex + inner_dir * r * 0.22
        ox = ex - inner_dir * r * 0.28
        yin = cy - r * 0.40 + ti * r * 1.0 - lift * r * 0.4
        yout = cy - r * 0.42 - lift * r * 0.9
        _seg(ctx, (ox, yout), (ix, yin), bw, HAIR, outline=False)
        _seg(ctx, (ox, yout), (ix, yin), max(0.5, bw * 0.25), DARK, outline=False)
    # mắt
    eh = r * 0.13 * e["eye"]
    for ex in (cx - r * 0.30, cx + r * 0.30):
        ey = cy - r * 0.18
        _poly(ctx, [(ex - r * 0.2, ey), (ex, ey - eh), (ex + r * 0.2, ey), (ex, ey + eh * 0.8)],
              (0.97, 0.96, 0.93), lw=max(0.5, r * 0.04))
        _circle(ctx, ex + r * 0.06, ey, max(0.8, r * 0.09), DARK, outline=False)
        if expr in ("angry", "determined", "sad"):
            # mi trên sụp xuống trong sân khấu
            k = 1 if expr == "sad" else -1
            _seg(ctx, (ex - r * 0.22, ey - eh * 0.4 + k * r * 0.02), (ex + r * 0.22, ey - eh * 0.4 - k * r * 0.02),
                 max(0.8, r * 0.08), s, outline=False)
    # mũi và mạch gò má
    _seg(ctx, (cx + r * 0.02, cy - r * 0.05), (cx + r * 0.22, cy + r * 0.22), max(0.6, r * 0.07), wr, outline=False)
    _seg(ctx, (cx - r * 0.04, cy + r * 0.24), (cx + r * 0.20, cy + r * 0.24), max(0.6, r * 0.07), wr, outline=False)
    # miệng
    _mouth(ctx, cx + r * 0.04, cy + r * 0.50, r, mouth, expr)


def _mouth(ctx, x, y, r, mouth, expr):
    if mouth in VISEME and mouth != "X":
        w, h, c = VISEME[mouth]
    else:
        w, h, c = EXPR.get(expr, EXPR["neutral"])["mouth"]
    W, H, C = w * r, h * r, c * r
    lw = max(0.7, r * 0.08)
    if H < 0.02 * r:
        ctx.move_to(x - W, y - C)
        ctx.curve_to(x - W * 0.4, y + 0.06 * r, x + W * 0.4, y + 0.06 * r, x + W, y - C)
        ctx.set_line_width(lw); _c(ctx, DARK); ctx.stroke()
        if mouth == "F":   # răng trên chạm môi dưới
            _poly(ctx, [(x - W * 0.8, y - 0.03 * r), (x + W * 0.8, y - 0.03 * r),
                        (x + W * 0.8, y + 0.02 * r), (x - W * 0.8, y + 0.02 * r)], TEETH, outline=False)
            ctx.move_to(x - W, y - C)
            ctx.curve_to(x - W * 0.4, y + 0.06 * r, x + W * 0.4, y + 0.06 * r, x + W, y - C)
            ctx.set_line_width(lw * 0.8); _c(ctx, DARK); ctx.stroke()
    elif mouth == "O" or mouth == "U":
        _ellipse(ctx, x, y, W * 1.1, H * 0.95, DARK, outline=True, lw=lw * 0.6)
    else:
        _poly(ctx, [(x - W, y - C), (x - W * 0.2, y - H * 0.5), (x + W * 0.3, y - H * 0.5), (x + W, y - C),
                    (x + W * 0.2, y + H * 0.5), (x - W * 0.4, y + H * 0.5)], DARK, lw=lw * 0.6)
        if H > 0.12 * r:   # răng trên lộ ra khi mở rộng
            _poly(ctx, [(x - W * 0.6, y - H * 0.5), (x + W * 0.6, y - H * 0.5),
                        (x + W * 0.5, y - H * 0.15), (x - W * 0.5, y - H * 0.15)], TEETH, outline=False)


# ---------------------------------------------------------------- mũ đồng chóp, tóc
def _helmet(ctx, hx, hy, r, kit):
    gold = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    bronze = mix(IRON, (0.80, 0.60, 0.25), 0.5)
    red = hex2rgb(kit.get("mau_co", "#B71C1C"))
    # búi tóc bạc sau gáy
    _circle(ctx, hx - r * 0.85, hy - r * 0.55, r * 0.32, HAIR, outline=True, lw=0.8)
    # nón đồng chóp
    _poly(ctx, [(hx - r * 1.15, hy - r * 0.45), (hx + r * 1.15, hy - r * 0.45),
                (hx + r * 0.25, hy - r * 2.45), (hx - r * 0.55, hy - r * 2.10)], bronze, lw=max(0.8, r * 0.07))
    _side_shade(ctx, [(hx - r * 0.55, hy - r * 2.1), (hx + r * 0.25, hy - r * 2.45),
                      (hx + r * 1.15, hy - r * 0.45), (hx - r * 1.15, hy - r * 0.45)], bronze, k=0.55)
    _seg(ctx, (hx - r * 1.2, hy - r * 0.45), (hx + r * 1.2, hy - r * 0.45), max(1.0, r * 0.12), gold, outline=False)
    _seg(ctx, (hx - r * 0.2, hy - r * 1.2), (hx + r * 0.1, hy - r * 1.2), max(1.0, r * 0.1), gold, outline=False)
    # dải đỏ buông từ chóp
    _seg(ctx, (hx + r * 0.25, hy - r * 2.45), (hx + r * 0.9, hy - r * 1.8), max(1.0, r * 0.14), red)
    _seg(ctx, (hx + r * 0.9, hy - r * 1.8), (hx + r * 1.2, hy - r * 1.9), max(1.0, r * 0.14), red)


# ---------------------------------------------------------------- đao lớn
def _dao(ctx, hand, ang, kit):
    gold = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    grip_end = (hand[0] - d[0] * 14, hand[1] - d[1] * 14)
    _seg(ctx, grip_end, hand, 4, (0.32, 0.18, 0.10))
    _seg(ctx, (hand[0] - n[0] * 8, hand[1] - n[1] * 8), (hand[0] + n[0] * 8, hand[1] + n[1] * 8), 3, gold)
    base = (hand[0] + d[0] * 8, hand[1] + d[1] * 8)
    L, bend = 92.0, 9.0
    left, right = [], []
    for i in range(8):
        t = i / 7
        cxp = base[0] + d[0] * L * t + n[0] * bend * t * t
        cyp = base[1] + d[1] * L * t + n[1] * bend * t * t
        w = 9.5 * (1 - 0.55 * t) if t > 0 else 4.0
        left.append((cxp + n[0] * w, cyp + n[1] * w))
        right.append((cxp - n[0] * w * 0.4, cyp - n[1] * w * 0.4))
    _poly(ctx, left + list(reversed(right)), IRON, lw=1.6)
    mid = [(p[0] * 0.5 + q[0] * 0.5, p[1] * 0.5 + q[1] * 0.5) for p, q in zip(left, right)]
    _seg(ctx, mid[1], mid[-2], 1.0, (1, 1, 1), outline=False)


# ---------------------------------------------------------------- thân người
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

    def leg(lg, col):
        if p["sit"]:
            k = (hip[0] + 20, hip[1]); f = (hip[0] + 26, hip[1] + 22)
        else:
            k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              DARK, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 8, col); _seg(ctx, e, h, 7, col)
        _circle(ctx, h[0], h[1], 3.4, hex2rgb(skin), lw=1)
        return h, a[0] + a[1]

    # chân xa, cánh tay xa
    leg(p["legB"], shade(pants, 0.85))
    hB, aB = arm(p["armB"], shade(ARMOR, 0.75))
    # áo choàng đỏ sau lưng (bay theo lean)
    _poly(ctx, [(sh[0] - 4 * n[0], sh[1] - 10), (sh[0] + 6 * n[0], sh[1] - 2),
                (hip[0] - 16, hip[1] + 32), (hip[0] - 40, hip[1] + 26), (hip[0] - 34, hip[1] - 8)],
          shade(cape, 0.85), lw=1.5)
    # thân giáp đỏ theo lớp vảy
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 12 * n[0], sh[1] + 12 * n[1]), (sh[0] - 12 * n[0], sh[1] - 12 * n[1])]
    _poly(ctx, torso, ARMOR, lw=1.8)
    _side_shade(ctx, [torso[3], torso[2], torso[1], torso[0]], ARMOR, k=0.45)
    for i in range(1, 4):
        t = i / 4
        a1 = mix(torso[0], torso[3], t); a2 = mix(torso[1], torso[2], t)
        _seg(ctx, a1, a2, 1.4, trim, outline=False)
    # vai giáp và cổ áo vàng
    for sx in (-1, 1):
        _circle(ctx, sh[0] + sx * 9 * n[1] * 0 + sx * 0, sh[1] - 3, 7.5, shade(ARMOR, 1.1), lw=1.2)
    _seg(ctx, (sh[0] - 8, sh[1] + 4), (sh[0] + 8, sh[1] + 4), 2.2, trim, outline=False)
    # chân gần, đai và váy
    _poly(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hip[0] + 16, hip[1] + 15),
                (hip[0] - 16, hip[1] + 15)], shade(ARMOR, 0.85), lw=1.5)
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), 3, trim, outline=False)
    leg(p["legF"], pants)
    # đầu
    _face(ctx, head[0], head[1], head_r, skin, expr, mouth, ph)
    _helmet(ctx, head[0], head[1], head_r, kit)
    # cánh tay gần cầm đao
    hF, aF = arm(p["armF"], ARMOR)
    _dao(ctx, hF, aF, kit)


# ---------------------------------------------------------------- bust (cận cảnh)
def _bust(ctx, kit, anim, ph, expr, mouth):
    skin = kit.get("mau_da", "#C68E5A")
    cloth = hex2rgb(kit.get("mau_ao", "#A1371B"))
    cape = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    bob = 1.2 * math.sin(TAU * ph)
    # áo choàng và thân dưới cắt ngang
    _poly(ctx, [(-70, 60), (-62, -18 + bob), (-20, -36 + bob), (20, -36 + bob), (62, -18 + bob), (70, 60)],
          shade(cape, 0.9), lw=2)
    _poly(ctx, [(-44, -30 + bob), (44, -30 + bob), (48, 60), (-48, 60)], ARMOR, lw=2)
    _side_shade(ctx, [(-44, -30 + bob), (44, -30 + bob), (48, 60), (-48, 60)], ARMOR, k=0.42)
    for i in range(3):
        y = -12 + i * 16 + bob
        _seg(ctx, (-44, y), (44, y), 2.2, trim, outline=False)
    # cổ áo trong và vai giáp
    _poly(ctx, [(-18, -36 + bob), (18, -36 + bob), (0, -14 + bob)], cloth, lw=1.5)
    for sx in (-1, 1):
        _circle(ctx, sx * 42, -26 + bob, 15, shade(ARMOR, 1.1), lw=2)
        _seg(ctx, (sx * 42 - sx * 6, -36 + bob), (sx * 42 - sx * 6, -18 + bob), 2, trim, outline=False)
    # đầu lớn, râu bạc, mũ đồng
    hc = (0, -60 + bob)
    _face(ctx, hc[0], hc[1], 27, skin, expr, mouth, ph)
    _helmet(ctx, hc[0], hc[1], 27, kit)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân quanh điểm chạm đất; view="bust": cận cảnh nửa người."""
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, kit, anim, ph, expr, mouth)
            return
        skin = kit.get("mau_da", "#C68E5A")
        if anim in ("die", "dead"):
            # ngã ngửa trên đất, không có ngựa
            _shadow(ctx, 110, 0.26)
            ctx.save()
            ctx.translate(-10, 0)
            ctx.rotate(math.radians(pose(anim, ph, "slash")["rot"]))
            _figure(ctx, kit, anim, ph, False, (0, -50), "sad" if anim == "dead" else expr,
                    "X", 11, skin)
            ctx.restore()
            return
        # cưỡi ngựa: ngựa là phần gốc, người ngồi đúng yên
        h_anim = anim if anim in ("walk", "run", "attack") else "idle"
        run = h_anim in ("run", "attack")
        bob_h = (6 if run else 2) * abs(math.sin(TAU * ph))
        _shadow(ctx, 135, 0.30)
        draw_horse(ctx, kit, h_anim, ph, rider_unit="civilian", general=True)
        # người ghi đè lên hình người ngồi mặc định của ngựa
        f_anim = "attack" if anim == "attack" else ("run" if run else "idle")
        _figure(ctx, kit, f_anim, ph, True, (-4, -98 - bob_h), expr, mouth, 11, skin)
    finally:
        ctx.restore()
