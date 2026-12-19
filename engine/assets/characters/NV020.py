# -*- coding: utf-8 -*-
"""NV020 - Đô Dương, thủ lĩnh Cửu Chân (năm 42–43).
Cắt giấy 2D bằng cairo: áo vạt cài chéo, dây đai da, khăn đỏ (kit K03), râu cằm, cầm giáo.
Chỉ dùng math, pycairo và tiện ích của engine.rig."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV020", "ten": "Đô Dương", "height": 1.0}

TAU = math.tau
LEATHER_TINT = hex2rgb("#795548")
HAIR = (0.13, 0.09, 0.07)
TEETH = (0.96, 0.94, 0.88)
MOUTH_IN = (0.30, 0.10, 0.08)
LIP = (0.50, 0.22, 0.18)
IRON = (0.78, 0.78, 0.80)
WOOD = (0.42, 0.28, 0.15)
EYE_W = (0.96, 0.94, 0.88)

# Khẩu hình tiếng Việt: (bán kính ngang, bán kính dọc) theo đơn vị R; ry = 0 -> ngậm môi
VIS = {"X": (0.0, 0.0), "A": (0.20, 0.26), "E": (0.26, 0.12), "I": (0.26, 0.05),
       "O": (0.13, 0.17), "U": (0.09, 0.09), "F": (0.22, 0.05)}

# brow: + hạ lông mày trong; corner: +1 cười, -1 nhăn; eye: độ mở; lid: mí sập
EXPR = {
    "neutral":    dict(brow=0.00, eye=1.00, corner=0.0,  lid=0.0),
    "angry":      dict(brow=0.28, eye=0.62, corner=-0.8, lid=0.9),
    "determined": dict(brow=0.12, eye=0.80, corner=-0.2, lid=0.4),
    "sad":        dict(brow=-0.26, eye=0.90, corner=-0.9, lid=0.1),
    "shout":      dict(brow=0.18, eye=1.00, corner=-0.3, lid=0.4),
    "smile":      dict(brow=-0.06, eye=0.45, corner=1.0, lid=0.7),
    "fear":       dict(brow=-0.32, eye=1.35, corner=-0.5, lid=0.0),
}


def _fill(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, cx, cy, rx, ry, rgb, lw=1.2):
    """Ellipse; nét giữ nguyên độ dày nhờ dựng trong hệ đã scale."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(max(rx, 0.05), max(ry, 0.05))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _fill(ctx, rgb)
    if lw > 0:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _fill(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _lin(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def _curve(ctx, pts, w, rgb):
    """Nét cong mở qua các điểm (Catmull đơn giản bằng line_to)."""
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _fill(ctx, rgb)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


# ---------------------------------------------------------------- khuôn mặt
def _mouth(ctx, cx, cy, R, mouth, expr):
    rx, ry = VIS.get(mouth, VIS["X"])
    corner = EXPR[expr]["corner"]
    lw = max(1.0, 0.09 * R)
    if expr == "shout":
        rx, ry = max(rx, 0.22), max(ry, 0.24)
        _ell(ctx, cx, cy, rx * R, ry * R, MOUTH_IN, lw)
        _poly(ctx, [(cx - rx * R * 0.8, cy - ry * R * 0.9), (cx + rx * R * 0.8, cy - ry * R * 0.9),
                    (cx + rx * R * 0.8, cy - ry * R * 0.2), (cx - rx * R * 0.8, cy - ry * R * 0.2)],
              TEETH, outline=False)
        return
    if ry <= 0.0:  # ngậm môi (m, b, p): vạch môi cong theo cảm xúc
        x0, x1 = cx - 0.28 * R, cx + 0.28 * R
        c = cy + 0.18 * R * corner
        e = cy - 0.04 * R * corner
        _curve(ctx, [(x0, e), (cx, c), (x1, e)], lw + 1.6, LIP)
        return
    # miệng mở: răng trên khi mở ngang, môi viền nâu (không đen)
    _ell(ctx, cx, cy, rx * R, ry * R, MOUTH_IN, lw)
    if mouth in ("E", "I", "F"):
        _poly(ctx, [(cx - rx * R * 0.8, cy - ry * R * 0.8), (cx + rx * R * 0.8, cy - ry * R * 0.8),
                    (cx + rx * R * 0.8, cy - ry * R * 0.15), (cx - rx * R * 0.8, cy - ry * R * 0.15)],
              TEETH, outline=False)
    if mouth == "F":  # môi dưới chạm răng trên
        _seg(ctx, (cx - rx * R * 0.8, cy + ry * R * 0.7), (cx + rx * R * 0.8, cy + ry * R * 0.7),
             lw, LIP, outline=False)
    # viền môi trên ấm để tách khỏi râu
    _curve(ctx, [(cx - rx * R, cy - ry * R * 0.2), (cx, cy - ry * R * 1.25), (cx + rx * R, cy - ry * R * 0.2)],
           max(0.8, 0.05 * R), LIP)


def _eye(ctx, cx, cy, R, ex, skin, gaze=0.25):
    """Mắt: lòng trắng không viền đậm, tròng nhìn về phía trước, mí trên và nếp mắt."""
    rx = 0.15 * R
    ry = 0.12 * R * ex["eye"]
    _ell(ctx, cx, cy, rx, ry, EYE_W, lw=max(0.5, 0.04 * R))
    _circle(ctx, cx + gaze * rx, cy + 0.04 * ry, max(1.4, 0.5 * ry), HAIR, outline=False)
    if R > 15:
        _circle(ctx, cx + gaze * rx - 0.3 * ry, cy - 0.3 * ry, 0.12 * ry, (1, 1, 1), outline=False)
    # mí trên: phủ phần trên lòng trắng, sập theo lid
    k = 0.55 - 0.45 * ex["lid"]
    _poly(ctx, [(cx - rx * 1.1, cy - ry * 1.2), (cx + rx * 1.1, cy - ry * 1.2),
                (cx + rx * 1.1, cy - ry * k), (cx - rx * 1.1, cy - ry * k)], shade(skin, 0.95), outline=False)
    _curve(ctx, [(cx - rx * 1.1, cy - ry * k), (cx + rx * 1.1, cy - ry * k * 0.9)], max(1.2, 0.1 * R), HAIR)


def _head(ctx, hx, hy, R, skin, kit, expr, mouth, var):
    ex = EXPR.get(expr, EXPR["neutral"])
    lw = max(0.8, 0.1 * R)
    wrap = hex2rgb(kit.get("mau_vien", "#E53935"))
    # khối đầu: nền tối + vầng sáng lệch trên-trái; mảng tối bên phải
    _circle(ctx, hx, hy, R, shade(skin, 0.74), lw=lw)
    _circle(ctx, hx - 0.1 * R, hy - 0.08 * R, 0.9 * R, skin, outline=False)
    _poly(ctx, [(hx + 0.62 * R, hy - 0.5 * R), (hx + 0.95 * R, hy), (hx + 0.7 * R, hy + 0.7 * R),
                (hx + 0.4 * R, hy + 0.2 * R)], shade(skin, 0.8), outline=False)
    _circle(ctx, hx - 0.2 * R, hy + 0.1 * R, 0.18 * R, shade(skin, 0.9), lw=lw * 0.8)  # tai
    # râu: var = (độ dài, có ria mép, có sẹo má)
    ln, mustache, scar = var
    ext = 1.0 + 0.12 * ln
    beard = [(-0.5, -0.05), (-0.36, 0.5 * ext), (-0.1, 0.92 * ext), (0.2, 1.04 * ext), (0.5, 0.94 * ext),
             (0.66, 0.6), (0.6, 0.42), (0.42, 0.66), (0.2, 0.72), (-0.06, 0.64), (-0.3, 0.34)]
    _poly(ctx, [(hx + x * R, hy + y * R) for x, y in beard], HAIR, lw=lw)
    if mustache:
        _poly(ctx, [(hx + 0.1 * R, hy + 0.36 * R), (hx + 0.44 * R, hy + 0.34 * R), (hx + 0.56 * R, hy + 0.42 * R),
                    (hx + 0.4 * R, hy + 0.42 * R), (hx + 0.1 * R, hy + 0.42 * R)], HAIR, lw=max(0.6, lw * 0.6))
    if scar:
        _seg(ctx, (hx + 0.24 * R, hy - 0.34 * R), (hx + 0.36 * R, hy - 0.08 * R), max(0.8, 0.05 * R),
             shade(skin, 0.55), outline=False)
    # khăn đỏ (headwrap) hoặc tóc búi
    if kit.get("mu") == "headwrap":
        outer = [(hx + 1.06 * R * math.cos(a), hy + 1.06 * R * math.sin(a)) for a in _lin(math.pi, 2 * math.pi, 10)]
        inner = [(hx + 0.72 * R * math.cos(a), hy + 0.72 * R * math.sin(a)) for a in _lin(2 * math.pi, math.pi, 10)]
        _poly(ctx, [(hx - 1.5 * R, hy + 0.35 * R), (hx - 1.2 * R, hy + 0.6 * R), (hx - 0.9 * R, hy + 0.1 * R)], wrap, lw=lw)
        _poly(ctx, outer + inner, wrap, lw=lw)
        _seg(ctx, (hx - 1.0 * R, hy - 0.2 * R), (hx + 1.0 * R, hy - 0.25 * R), max(0.8, 0.06 * R),
             shade(wrap, 0.7), outline=False)
    else:
        _poly(ctx, [(hx - R, hy - 0.1 * R), (hx - 0.9 * R, hy - 0.8 * R), (hx + 0.8 * R, hy - 0.9 * R),
                    (hx + 0.9 * R, hy - 0.1 * R)], HAIR, lw=lw)
    # lông mày: dày, hạ/nhướng theo cảm xúc
    b = ex["brow"] * R
    bw = max(1.8, 0.18 * R)
    _seg(ctx, (hx + 0.02 * R, hy - 0.36 * R - 0.6 * b), (hx + 0.28 * R, hy - 0.38 * R + b), bw, HAIR, outline=False)
    _seg(ctx, (hx + 0.32 * R, hy - 0.38 * R + b), (hx + 0.6 * R, hy - 0.36 * R - 0.6 * b), bw, HAIR, outline=False)
    for ox in (0.14, 0.46):
        _eye(ctx, hx + ox * R, hy - 0.14 * R, R, ex, skin)
    # sống mũi: bóng bên phải
    _seg(ctx, (hx + 0.5 * R, hy), (hx + 0.64 * R, hy + 0.26 * R), max(1.0, 0.07 * R), shade(skin, 0.7), outline=False)
    _mouth(ctx, hx + 0.26 * R, hy + 0.5 * R, R, mouth, expr)


# ---------------------------------------------------------------- thân
def _spear(ctx, hB, hF, ang, trim):
    a = math.radians(ang)
    f = (math.sin(a), math.cos(a))
    nn = (-f[1], f[0])
    back = (hB[0] - f[0] * 40, hB[1] - f[1] * 40)
    base = (hF[0] + f[0] * 78, hF[1] + f[1] * 78)
    tip = (base[0] + f[0] * 22, base[1] + f[1] * 22)
    _seg(ctx, back, base, 3, WOOD)
    _poly(ctx, [base, (base[0] + nn[0] * 4.5, base[1] + nn[1] * 4.5), tip,
                (base[0] - nn[0] * 4.5, base[1] - nn[1] * 4.5)], IRON, lw=1.2)
    t = (base[0] - f[0] * 3, base[1] - f[1] * 3)
    _seg(ctx, t, (t[0], t[1] + 11), 3, trim, outline=False)


def _full(ctx, kit, anim, ph, expr, mouth, skin, cloth, armor, trim, leather, var):
    p = pose(anim, ph, "thrust")
    wrapc = mix(cloth, (0.8, 0.7, 0.5), 0.3)
    pants = shade(cloth, 0.65)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    else:  # bóng đổ dưới chân, lệch phải theo nguồn sáng trên-trái
        ctx.save(); ctx.translate(8, 0); ctx.scale(1.0, 0.16); ctx.arc(0, 0, 46, 0, TAU); ctx.restore()
        ctx.set_source_rgba(0, 0, 0, 0.3); ctx.fill()
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 - lean, 30)
    head = _pt(sh, 180 - lean, 13)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col, wrap):
        k = _pt(hip, lg[0], 28)
        f = _pt(k, lg[0] - lg[1], 27)
        _seg(ctx, hip, k, 11, col)
        _seg(ctx, k, f, 9.5, col)
        if wrap:
            _seg(ctx, mix(k, f, 0.25), mix(k, f, 0.8), 10.5, wrapc, outline=False)
        # bàn chân: sáng nhẹ mũi, không còn khối đen
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 3), (f[0] - 4, f[1] + 3)],
              shade(leather, 0.7), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 17)
        h = _pt(e, a[0] + a[1], 16)
        _seg(ctx, sh, e, 8.5, col)
        _seg(ctx, e, h, 7.5, col)
        _circle(ctx, h[0], h[1], 4, skin, lw=1)
        return h

    hB = arm(p["armB"], shade(cloth, 0.7))
    leg(p["legB"], shade(pants, 0.8), True)
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    _poly(ctx, [(hip[0] + 4 * n[0], hip[1] + 4 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
                (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] + 2 * n[0], sh[1] + 2 * n[1])],
          shade(cloth, 0.72), outline=False)
    _seg(ctx, (sh[0] - 4 * n[0], sh[1]), (hip[0] + 6 * n[0], hip[1] - 2), 2, shade(cloth, 0.6), outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), 4, leather, outline=False)
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), 1.2, trim, outline=False)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0], mid[1] - 10 * n[1]), (mid[0] + 10 * n[0], mid[1] + 10 * n[1]),
            (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, leather, lw=1.5)
    _seg(ctx, vest[1], vest[2], 3, shade(leather, 0.7), outline=False)
    _seg(ctx, (sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (hip[0] + 9 * n[0], hip[1] + 9 * n[1]), 2.5,
         shade(leather, 0.8), outline=False)
    leg(p["legF"], pants, True)
    _head(ctx, head[0], head[1], 9.5, skin, kit, expr, mouth, var)
    hF = arm(p["armF"], cloth)
    _spear(ctx, hB, hF, 92 if anim == "attack" else 104, trim)
    ctx.restore()


def _bust(ctx, kit, skin, cloth, leather, trim, expr, mouth, ph, var):
    br = 1.2 * math.sin(TAU * ph)  # nhịp thở
    _seg(ctx, (-78, 60), (-88, -150 + br), 4.5, WOOD)
    _poly(ctx, [(-92, -150 + br), (-88, -172 + br), (-84, -150 + br)], IRON, lw=1.2)
    _ell(ctx, -4, -22, 22, 7, shade(skin, 0.6), lw=0)  # bóng đầu đổ lên cổ
    _poly(ctx, [(-60, 60), (-56, 10), (-30, -6), (30, -6), (56, 10), (60, 60)], cloth)
    _poly(ctx, [(14, -4), (30, -6), (56, 10), (60, 60), (22, 60)], shade(cloth, 0.72), outline=False)
    _poly(ctx, [(-46, 60), (-42, 6), (-18, -2), (18, -2), (42, 6), (46, 60)], leather, lw=2)
    for y in (24, 40):
        _seg(ctx, (-44, y), (44, y), 1.6, shade(leather, 0.62), outline=False)
    _seg(ctx, (-30, -4), (10, 40), 2.5, shade(cloth, 0.6), outline=False)
    _poly(ctx, [(-12, -24), (12, -24), (13, -4), (-13, -4)], shade(skin, 0.88), lw=1.5)
    _poly(ctx, [(-40, -2), (-22, -4), (-26, 14), (-44, 16)], leather, lw=1.5)
    _poly(ctx, [(40, -2), (22, -4), (26, 14), (44, 16)], shade(leather, 0.85), lw=1.5)
    _head(ctx, 0, -46 + br, 28, skin, kit, expr, mouth, var)


# ---------------------------------------------------------------- điểm vào
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất. view="bust": cận cảnh, gốc giữa ngực.
    Kit tùy chọn: "rau" (0 ngắn, 1 vừa, 2 dài), "ria" (bool), "seo" (bool) để phân biệt nhân vật."""
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    cloth = hex2rgb(kit.get("mau_ao", "#8D4925"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    leather = mix(armor, LEATHER_TINT, 0.35)
    if expr not in EXPR:
        expr = "neutral"
    var = (int(kit.get("rau", 1)), bool(kit.get("ria", True)), bool(kit.get("seo", False)))
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, skin, cloth, leather, trim, expr, mouth, ph, var)
    else:
        _full(ctx, kit, anim, ph, expr, mouth, skin, cloth, armor, trim, leather, var)
    ctx.restore()
