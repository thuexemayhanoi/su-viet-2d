# -*- coding: utf-8 -*-
"""NV051 - Lý Tiến, Thứ sử thời Nam Hán (931–937), quan văn.
Cutout 2D bằng cairo. Mũ cánh chuồn, áo đại tụ nâu sẫm viền vàng, râu dê bạc.
Gốc tọa độ: view="full" ở điểm chạm đất; view="bust" ở giữa ngực."""
import math
from engine.rig import pose, _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV051", "ten": "Lý Tiến", "height": 1.0,
        "phe": "Nam Hán", "vai_tro": "Thứ sử", "kit": "K29"}

TAU = math.tau
DARK = (0.12, 0.08, 0.06)
BEARD = (0.66, 0.64, 0.60)
HAT = (0.09, 0.09, 0.10)
WHITE = (0.97, 0.95, 0.90)

# Biểu cảm: độ mở mắt, độ nghiêng lông mày (trong / ngoài, đơn vị s), độ cong khóe miệng
EXPR = {
    "neutral":    dict(eye=1.00, bi=0.0,  bo=0.0,  corner=0.0),
    "angry":      dict(eye=0.70, bi=1.8,  bo=-0.8, corner=1.0),
    "determined": dict(eye=0.80, bi=0.4,  bo=0.4,  corner=0.3),
    "sad":        dict(eye=0.85, bi=-1.8, bo=0.4,  corner=1.4),
    "shout":      dict(eye=1.20, bi=0.8,  bo=-1.0, corner=0.0),
    "smile":      dict(eye=0.55, bi=-0.3, bo=-0.6, corner=-1.4),
    "fear":       dict(eye=1.40, bi=-1.6, bo=-1.6, corner=0.6),
}


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _lit_poly(ctx, pts, dx, alpha=0.26):
    """Bóng tối phía phải (ánh sáng từ trên-trái): tô tối phần x > dx bên trong hình."""
    ctx.save(); _path(ctx, pts); ctx.clip()
    ctx.rectangle(dx, -600, 800, 1200)
    ctx.set_source_rgba(0.08, 0.04, 0.02, alpha); ctx.fill()
    ctx.restore()


def _lit_circle(ctx, x, y, r, dx, alpha=0.26):
    ctx.save(); ctx.arc(x, y, r, 0, TAU); ctx.clip()
    ctx.rectangle(dx, y - r - 2, r * 3, r * 3 + 4)
    ctx.set_source_rgba(0.08, 0.04, 0.02, alpha); ctx.fill()
    ctx.restore()


def _ellipse(ctx, x, y, rx, ry, rgb, outline=True, lw=0.9):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    if outline:
        ctx.set_source_rgb(*rgb); ctx.fill_preserve()
        ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    else:
        ctx.set_source_rgb(*rgb); ctx.fill()


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, cx, cy, s, frontal, expr, mouth, skin, beard_rgb):
    E = EXPR.get(expr, EXPR["neutral"])
    # mắt
    if frontal:
        eyes = [(cx - 3.4 * s, False), (cx + 3.4 * s, True)]   # (x, lông mày trong ở phải?)
        mx = cx
    else:
        eyes = [(cx + 1.2 * s, True), (cx + 4.3 * s, True)]
        mx = cx + 3.4 * s
    ey = cy - 1.6 * s
    hh = 1.05 * s * E["eye"]
    for x, inner_right in eyes:
        _poly(ctx, [(x - 1.3 * s, ey), (x, ey - hh), (x + 1.3 * s, ey), (x, ey + hh)], DARK, outline=False)
        _circle(ctx, x + 0.4 * s, ey - 0.4 * s, 0.32 * s, WHITE, outline=False)
        _seg(ctx, (x - 1.5 * s, ey - hh * 0.9), (x + 1.5 * s, ey - hh * 0.9), 0.9 * s, DARK, outline=False)
        # lông mày
        by = cy - 4.6 * s
        yo, yi = by + E["bo"] * s, by + E["bi"] * s
        if inner_right:
            p, q = (x - 2.2 * s, yo), (x + 2.2 * s, yi)
        else:
            p, q = (x - 2.2 * s, yi), (x + 2.2 * s, yo)
        _seg(ctx, p, q, 1.3 * s, DARK, outline=False)
    # sống mũi và má (bóng nhẹ)
    nx = cx + (0 if frontal else 6.4) * s
    _seg(ctx, (nx, cy - 1.0 * s), (nx + 0.9 * s, cy + 2.6 * s), 0.8 * s, shade(skin, 0.78), outline=False)
    for side in (-1, 1):
        if frontal:
            _seg(ctx, (cx + side * 5.2 * s, cy + 1.6 * s), (cx + side * 4.6 * s, cy + 4.6 * s), 0.6 * s,
                 shade(skin, 0.7), outline=False)
    # miệng
    my = cy + 4.6 * s
    _mouth(ctx, mx, my, s, mouth, E, expr, skin)
    # râu dê bạc
    bx = mx + (0 if frontal else 1.0) * s
    _poly(ctx, [(bx - 2.2 * s, my + 0.8 * s), (bx + 2.2 * s, my + 0.8 * s),
                (bx + 1.4 * s, my + 5.0 * s), (bx - 1.4 * s, my + 5.0 * s)], beard_rgb, outline=False)
    # nếp nhăn tuổi (khóe miệng)
    _seg(ctx, (bx - 2.6 * s, my - 1.2 * s), (bx - 3.4 * s, my + 0.6 * s), 0.5 * s, shade(skin, 0.7), outline=False)


def _mouth(ctx, mx, my, s, v, E, expr, skin):
    def M(u, w):
        return (mx + u * s, my + w * s)
    if v == "X" and expr == "shout":
        v = "A"
    if v == "A":
        k = 1.3 if expr == "shout" else 1.0
        _ellipse(ctx, mx, my, 1.6 * s * k, 1.9 * s * k, (0.30, 0.08, 0.06))
        _ellipse(ctx, mx, my + 0.9 * s, 1.0 * s * k, 0.5 * s * k, (0.62, 0.30, 0.28), outline=False)
    elif v == "E":
        _ellipse(ctx, mx, my, 1.5 * s, 1.0 * s, (0.30, 0.08, 0.06))
    elif v == "I":
        _poly(ctx, [M(-2.3, -0.2), M(2.3, -0.2), M(1.3, 0.9), M(-1.3, 0.9)], (0.30, 0.08, 0.06))
    elif v == "O":
        _ellipse(ctx, mx, my + 0.1 * s, 1.2 * s, 1.3 * s, (0.30, 0.08, 0.06))
    elif v == "U":
        _circle(ctx, mx + 0.9 * s, my, 1.5 * s, shade(skin, 0.95), lw=0.9)
        _circle(ctx, mx + 0.9 * s, my, 0.8 * s, (0.30, 0.08, 0.06), outline=False)
    elif v == "F":
        _ellipse(ctx, mx, my + 0.9 * s, 1.9 * s, 0.6 * s, shade(skin, 0.85))
        _poly(ctx, [M(-1.6, -0.4), M(1.6, -0.4), M(1.6, 0.25), M(-1.6, 0.25)], WHITE, lw=0.7)
    else:  # X: ngậm môi, đường cong theo cảm xúc
        cd = E["corner"] * s
        ctx.move_to(*M(-2.6, cd)); ctx.curve_to(*M(-1.2, 0.8), *M(1.2, 0.8), *M(2.6, cd))
        ctx.set_line_cap(1); ctx.set_line_width(1.1 * s + 1.2); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
        ctx.move_to(*M(-2.6, cd)); ctx.curve_to(*M(-1.2, 0.8), *M(1.2, 0.8), *M(2.6, cd))
        ctx.set_line_width(1.1 * s); ctx.set_source_rgb(0.25, 0.10, 0.08); ctx.stroke()


# ---------------------------------------------------------------- mũ cánh chuồn
def _hat(ctx, hx, hy, s, kit):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    # chóp mũ (mái vòm)
    ctx.arc(hx, hy - 6 * s, 9.5 * s, math.pi, TAU); ctx.close_path()
    ctx.set_source_rgb(*HAT); ctx.fill_preserve(); ctx.set_line_width(1.6); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    _poly(ctx, [(hx - 10 * s, hy - 6 * s), (hx + 10 * s, hy - 6 * s), (hx + 9 * s, hy - 2.5 * s), (hx - 9 * s, hy - 2.5 * s)], HAT)
    _seg(ctx, (hx - 9.5 * s, hy - 3.5 * s), (hx + 9.5 * s, hy - 3.5 * s), 0.8 * s, trim, outline=False)
    # hai cánh chuồn
    for sd in (-1, 1):
        pts = [(hx + sd * 6 * s, hy - 11 * s), (hx + sd * 24 * s, hy - 17 * s),
               (hx + sd * 26 * s, hy - 12 * s), (hx + sd * 7 * s, hy - 7 * s)]
        _poly(ctx, pts, HAT, lw=1.3)
        _seg(ctx, pts[0], pts[1], 0.7 * s, trim, outline=False)
        _seg(ctx, pts[2], pts[3], 0.5 * s, shade(trim, 0.85), outline=False)


def _head(ctx, hx, hy, s, expr, mouth, frontal, kit, dx_light):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    _circle(ctx, hx, hy, 10 * s, skin)
    _lit_circle(ctx, hx, hy, 10 * s, dx_light)
    # nếp trán (tuổi trung niên)
    _seg(ctx, (hx - 3 * s, hy - 7.5 * s), (hx + 3 * s, hy - 7.2 * s), 0.6 * s, shade(skin, 0.75), outline=False)
    _face(ctx, hx, hy, s, frontal, expr, mouth, skin, BEARD)
    _hat(ctx, hx, hy, s, kit)


# ---------------------------------------------------------------- tay áo đại tụ
def _sleeve(ctx, sh, e, h, cloth, trim, hand_rgb, shade_mul=1.0, cuff=True):
    col = shade(cloth, shade_mul)
    _seg(ctx, sh, e, 15, col)
    _seg(ctx, e, h, 13, col)
    if cuff:
        dx, dy = h[0] - e[0], h[1] - e[1]
        L = math.hypot(dx, dy) or 1.0
        ux, uy = dx / L, dy / L
        c = (h[0] - ux * 4, h[1] - uy * 4)
        _seg(ctx, (c[0] - uy * 8, c[1] + ux * 8), (c[0] + uy * 8, c[1] - ux * 8), 2.2, trim, outline=False)
    _circle(ctx, h[0] + 1, h[1] + 1, 2.6, hand_rgb, lw=0.8)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    inner = mix(cloth, (1, 1, 1), 0.22)
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    p = pose(anim, ph, "wave" if anim == "attack" else "thrust")
    # bóng đổ dưới chân (đặt ngoài phép xoay)
    ctx.save()
    ctx.translate(6, 0); ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.save(); ctx.scale(42, 7); ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); ctx.fill()
    ctx.restore()
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -52 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    hd = _pt(sh, 180 + lean, 12)

    def foot(lg):
        k = _pt(hip, lg[0], 25)
        return _pt(k, lg[0] - lg[1], 24)

    # giày sau
    fb = foot(p["legB"])
    _poly(ctx, [(fb[0] - 4, fb[1] - 3), (fb[0] + 10, fb[1] - 3), (fb[0] + 10, fb[1] + 2), (fb[0] - 4, fb[1] + 2)], DARK, lw=1)
    # tay sau
    eB = _pt(sh, p["armB"][0], 16); hB = _pt(eB, p["armB"][0] + p["armB"][1], 15)
    _sleeve(ctx, sh, eB, hB, cloth, trim, skin, 0.78)
    # áo dài
    robe = [(sh[0] - 11, sh[1] + 2), (sh[0] + 11, sh[1] + 2),
            (hip[0] + 21, -6), (hip[0] - 21, -6)]
    _poly(ctx, robe, cloth)
    _lit_poly(ctx, robe, hip[0] + 3)
    # cổ áo và vạt trong
    lapel = [(sh[0] - 7, sh[1] + 1), (sh[0] + 7, sh[1] + 1), (hip[0] + 4, hip[1] + 6)]
    _poly(ctx, lapel, inner, lw=1.2)
    _seg(ctx, (sh[0] + 1, sh[1] + 2), (hip[0] + 4, hip[1] + 6), 1.2, trim, outline=False)
    # thắt lưng và tua
    _seg(ctx, (hip[0] - 13, hip[1] + 6), (hip[0] + 13, hip[1] + 6), 4, trim)
    _seg(ctx, (hip[0] + 9, hip[1] + 8), (hip[0] + 12, hip[1] + 22), 1.8, trim, outline=False)
    # tay trước
    eF = _pt(sh, p["armF"][0], 16); hF = _pt(eF, p["armF"][0] + p["armF"][1], 15)
    # cổ và đầu
    _seg(ctx, sh, hd, 7, skin, outline=False)
    _head(ctx, hd[0], hd[1], 1.0, expr, mouth, False, kit, hd[0] + 1)
    _sleeve(ctx, sh, eF, hF, cloth, trim, skin, 1.0)
    # giày trước
    fF = foot(p["legF"])
    _poly(ctx, [(fF[0] - 4, fF[1] - 3), (fF[0] + 10, fF[1] - 3), (fF[0] + 10, fF[1] + 2), (fF[0] - 4, fF[1] + 2)], DARK, lw=1)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    inner = mix(cloth, (1, 1, 1), 0.22)
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    # tay áo rủ hai bên
    for sd in (-1, 1):
        sh = (sd * 40, -14)
        e = (sd * 50, 24); h = (sd * 54, 56)
        _sleeve(ctx, sh, e, h, cloth, trim, skin, 1.0)
    # thân áo
    robe = [(-44, -20), (44, -20), (60, 110), (-60, 110)]
    _poly(ctx, robe, cloth)
    _lit_poly(ctx, robe, 4)
    lapel = [(-20, -20), (20, -20), (0, 46)]
    _poly(ctx, lapel, inner, lw=1.5)
    _seg(ctx, (-2, -18), (0, 46), 2.0, trim, outline=False)
    _seg(ctx, (2, -18), (0, 46), 2.0, trim, outline=False)
    _seg(ctx, (-46, 50), (46, 50), 6, trim)
    _seg(ctx, (14, 54), (18, 80), 3, trim, outline=False)
    # cổ và đầu
    _seg(ctx, (0, -38), (0, -22), 22, skin, outline=False)
    _lit_poly(ctx, [(-11, -36), (11, -36), (11, -22), (-11, -22)], 3, 0.18)
    # bóng cằm đổ xuống cổ
    _poly(ctx, [(-12, -40), (12, -40), (12, -33), (-12, -33)], shade(skin, 0.8), outline=False)
    _head(ctx, 0, -62, 2.8, expr, mouth, True, kit, 4)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ NV051 Lý Tiến. view="full": toàn thân (gốc chạm đất); view="bust": cận cảnh (gốc giữa ngực)."""
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
    else:
        _full(ctx, kit, anim, ph % 1.0, expr, mouth)
    ctx.restore()
