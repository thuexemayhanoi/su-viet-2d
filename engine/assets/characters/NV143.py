# -*- coding: utf-8 -*-
"""NV143 - Nguyễn Xí, tướng Lam Sơn (1426), trẻ, dũng mãnh, cưỡi ngựa, dùng đao.
Vẽ bằng cairo theo kiểu cắt giấy 2D. Chỉ dùng math, cairo và engine.rig."""
import math
import cairo
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix,
                        OUTLINE, pose, _weapon)

TAU = math.tau
META = {"id": "NV143", "ten": "Nguyễn Xí", "height": 1.0}

# (độ mở mắt, độ nghiêng lông mày, nâng lông mày)
EXPR = {
    "neutral": (1.0, 0.0, 0.0),
    "angry": (0.55, 3.4, 0.3),
    "determined": (0.7, 2.0, 0.4),
    "sad": (0.9, -3.0, -0.6),
    "shout": (1.5, 2.6, -1.2),
    "smile": (0.35, 0.0, 0.4),
    "fear": (1.6, -2.4, -1.6),
}
CORNER = {"smile": -2.2, "sad": 2.0, "angry": 0.8, "fear": 0.6, "determined": 0.2}
HAIR = (0.07, 0.05, 0.04)
HORSE = (0.40, 0.26, 0.15)
SAND = (0.97, 0.95, 0.90)
SASH = (0.92, 0.70, 0.18)   # đai vàng đồng: tương phản với áo xanh


def _fill(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, lw=None):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(rx, 0.05), max(ry, 0.05))
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _fill(ctx, rgb); ctx.fill_preserve()
    ctx.set_line_width(lw or max(0.6, min(rx, ry) * 0.25)); _fill(ctx, OUTLINE); ctx.stroke()


def _lit(ctx, pts):
    """Ánh sáng trái-trên: dải sáng bên trái, bóng tối mềm bên phải."""
    xs = [p[0] for p in pts]
    x0, x1 = min(xs), max(xs)
    ctx.save()
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path(); ctx.clip()
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgba(0.0, 1, 0.95, 0.8, 0.14)
    g.add_color_stop_rgba(0.45, 0.05, 0.03, 0.02, 0.0)
    g.add_color_stop_rgba(1.0, 0.05, 0.03, 0.02, 0.30)
    ctx.set_source(g); ctx.paint()
    ctx.restore()


def _lit_circle(ctx, x, y, r):
    ctx.save(); ctx.arc(x, y, r, 0, TAU); ctx.clip()
    g = cairo.RadialGradient(x - 0.4 * r, y - 0.4 * r, 0.1 * r, x, y, r)
    g.add_color_stop_rgba(0.0, 1, 0.95, 0.8, 0.14)
    g.add_color_stop_rgba(0.6, 0.05, 0.03, 0.02, 0.0)
    g.add_color_stop_rgba(1.0, 0.05, 0.03, 0.02, 0.26)
    ctx.set_source(g); ctx.paint()
    ctx.restore()


def _eye(ctx, x, y, w, op):
    """Mắt: lòng trắng, đồng tử, mí trên dày và mí dưới mảnh."""
    op = max(0.15, op)
    ctx.save(); ctx.translate(x, y); ctx.scale(1.0, op)
    ctx.arc(0, 0, w, 0, TAU); ctx.restore()
    _fill(ctx, SAND); ctx.fill_preserve()
    ctx.set_line_width(max(0.8, w * 0.18)); _fill(ctx, OUTLINE); ctx.stroke()
    ctx.save(); ctx.translate(x, y + 0.05 * w); ctx.scale(1.0, op)
    ctx.arc(0, 0, w * 0.55, 0, TAU); ctx.restore()
    _fill(ctx, (0.10, 0.07, 0.05)); ctx.fill()
    _circle(ctx, x - 0.25 * w, y - 0.25 * w * op, max(0.6, w * 0.18), (1, 1, 1), outline=False)
    # mí trên dày, nhìn rõ ở cỡ nhỏ
    ctx.set_line_cap(1); ctx.set_line_width(max(1.0, w * 0.32)); _fill(ctx, OUTLINE)
    ctx.arc(x, y, w * 0.98, math.pi * 1.10, math.pi * 1.90); ctx.stroke()


def _mouth(ctx, cx, cy, k, v, expr):
    """Khẩu hình tiếng Việt, cỡ tối thiểu đủ đọc: X ngậm, A, E, I, O, U, F."""
    dark, lip, teeth = (0.25, 0.08, 0.07), (0.62, 0.30, 0.26), (0.97, 0.96, 0.92)
    c = CORNER.get(expr, 0.0) * k
    s = max(1.45, k * (1.4 if expr == "shout" else 1.2))
    if v == "A":
        _ell(ctx, cx, cy + c * 0.2, 3.2 * s, 4.4 * s, dark, lw=max(0.9, 0.6 * s))
        _ell(ctx, cx, cy + 2.2 * s, 2.0 * s, 1.0 * s, (0.75, 0.35, 0.35), lw=0.5)
    elif v == "E":
        _ell(ctx, cx, cy + c * 0.4, 4.4 * s, 2.4 * s, dark, lw=max(0.9, 0.6 * s))
        _seg(ctx, (cx - 3.0 * s, cy - 0.8 * s), (cx + 3.0 * s, cy - 0.8 * s), 0.9 * s, teeth, outline=False)
    elif v == "I":
        _poly(ctx, [(cx - 5.2 * s, cy + c * 0.6 - 0.6 * s), (cx + 5.2 * s, cy + c * 0.6 - 0.6 * s),
                    (cx + 5.2 * s, cy + c * 0.6 + 0.8 * s), (cx - 5.2 * s, cy + c * 0.6 + 0.8 * s)], teeth, lw=0.7)
        _seg(ctx, (cx - 5.4 * s, cy + c * 0.6), (cx + 5.4 * s, cy + c * 0.6), max(1.0, 0.7 * s), dark, outline=False)
    elif v == "O":
        _ell(ctx, cx, cy, 3.0 * s, 3.4 * s, lip, lw=max(0.9, 0.6 * s))
        _ell(ctx, cx, cy, 1.8 * s, 2.1 * s, dark, lw=0.6)
    elif v == "U":
        _ell(ctx, cx, cy, 2.4 * s, 2.4 * s, lip, lw=max(0.9, 0.6 * s))
        _ell(ctx, cx, cy, 1.2 * s, 1.2 * s, dark, lw=0.6)
        _seg(ctx, (cx - 3.2 * s, cy + 0.2 * s), (cx + 3.2 * s, cy + 0.2 * s), 0.8, lip, outline=False)
    elif v == "F":
        _poly(ctx, [(cx - 3.0 * s, cy - 1.8 * s), (cx + 3.0 * s, cy - 1.8 * s),
                    (cx + 3.0 * s, cy + 0.2 * s), (cx - 3.0 * s, cy + 0.2 * s)], teeth, lw=0.8)
        _ell(ctx, cx, cy + 1.4 * s, 3.6 * s, 1.6 * s, lip, lw=max(0.9, 0.5 * s))
    else:  # X: môi ngậm khép, nếp môi dưới
        ctx.move_to(cx - 4.4 * s, cy + c)
        ctx.curve_to(cx - 1.6 * s, cy - 0.4 * s, cx + 1.6 * s, cy - 0.4 * s, cx + 4.4 * s, cy + c)
        ctx.set_line_cap(1); ctx.set_line_width(max(1.6, 1.2 * s)); _fill(ctx, dark); ctx.stroke()
        _seg(ctx, (cx - 2.8 * s, cy + 1.8 * s), (cx + 2.8 * s, cy + 1.8 * s), max(0.9, 0.6 * s), lip, outline=False)


def _hat(ctx, hx, hy, r, kit):
    """Nón đồng: vành đặt cao trên lông mày để không che mắt."""
    metal = hex2rgb(kit.get("mau_giap", "#8A6A2A"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    base_y = hy - 0.66 * r
    tri = [(hx - 0.95 * r, base_y), (hx + 0.95 * r, base_y), (hx, hy - 1.75 * r)]
    _poly(ctx, tri, mix(metal, (0.8, 0.6, 0.2), 0.45), lw=2)
    _lit(ctx, tri)
    _seg(ctx, (hx - 0.98 * r, base_y), (hx + 0.98 * r, base_y), max(1.4, 0.13 * r), trim, outline=False)


def _face(ctx, hx, hy, r, skin, expr, mouth):
    k = r / 10.0
    op, tilt, lift = EXPR.get(expr, EXPR["neutral"])
    _circle(ctx, hx, hy, r, skin)
    _lit_circle(ctx, hx, hy, r)
    _circle(ctx, hx - 0.12 * r, hy + 0.06 * r, 0.20 * r, shade(skin, 0.88), lw=1.0)  # tai
    for ex, ey, sc in ((0.34, -0.10, 1.0), (-0.18, -0.08, 0.80)):  # mắt gần, mắt xa
        ew = 0.21 * r * sc
        ax = hx + ex * r
        _eye(ctx, ax, hy + ey * r, ew, op)
        yb = hy + (ey - 0.34) * r + lift * k
        # lông mày dày, đủ đọc cảm xúc ở cỡ nhỏ
        ctx.set_line_cap(1); ctx.set_line_width(max(2.0, 0.20 * r)); _fill(ctx, HAIR)
        ctx.move_to(ax - 0.24 * r, yb + tilt * k * 0.6); ctx.line_to(ax + 0.22 * r, yb - tilt * k * 0.6); ctx.stroke()
    # mũi
    _seg(ctx, (hx + 0.46 * r, hy - 0.02 * r), (hx + 0.64 * r, hy + 0.20 * r), max(1.2, 0.08 * r),
         shade(skin, 0.78), outline=False)
    _seg(ctx, (hx + 0.64 * r, hy + 0.20 * r), (hx + 0.46 * r, hy + 0.24 * r), max(0.9, 0.06 * r),
         shade(skin, 0.7), outline=False)
    # má đỏ khi gắng sức
    flush = 0.25 if expr in ("smile", "determined", "shout") else 0.0
    _circle(ctx, hx + 0.12 * r, hy + 0.30 * r, 0.14 * r, mix(skin, (0.85, 0.35, 0.3), flush), outline=False)
    _mouth(ctx, hx + 0.42 * r, hy + 0.50 * r, k, mouth, expr)


def _head(ctx, kit, hx, hy, r, skin, expr, mouth):
    # tóc đen: búi sau gáy, tóc mai hai bên và mái dày, để nhận ra nhân vật trẻ
    _circle(ctx, hx - 0.55 * r, hy - 0.02 * r, 0.46 * r, HAIR)
    _circle(ctx, hx - 0.84 * r, hy + 0.04 * r, 0.26 * r, HAIR)
    _circle(ctx, hx - 0.30 * r, hy - 0.70 * r, 0.42 * r, HAIR, outline=False)
    _face(ctx, hx, hy, r, skin, expr, mouth)
    # mái và tóc mai (hai bên sau nón)
    ctx.arc(hx, hy, r * 1.02, math.pi * 1.05, math.pi * 1.95); ctx.close_path()
    _fill(ctx, HAIR); ctx.fill()
    _seg(ctx, (hx + 0.55 * r, hy - 0.40 * r), (hx + 0.62 * r, hy + 0.05 * r), max(1.5, 0.12 * r), HAIR, outline=False)
    _seg(ctx, (hx - 0.92 * r, hy - 0.20 * r), (hx - 0.86 * r, hy + 0.35 * r), max(1.5, 0.12 * r), HAIR, outline=False)
    _hat(ctx, hx, hy, r, kit)


def _horse(ctx, kit, anim, ph, bob):
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    amp = 30 if run else (12 if anim != "idle" else 2)
    dark = shade(HORSE, 0.7)
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    cloth = hex2rgb(kit.get("mau_co", "#1B5E20"))

    def legs(xs, col, offs):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * ph + off)
            top = (x, -88 - bob)
            # gối gập khi chân đưa lên: góc gối phụ thuộc pha
            kn = _pt(top, a, 30)
            lift = max(0.0, math.cos(TAU * ph + off)) * (10 if run else 4)
            ft = _pt(kn, -abs(a) * 0.3 + 4, 30 - lift)
            _seg(ctx, top, kn, 13, col); _seg(ctx, kn, ft, 10, col)
            _circle(ctx, kn[0], kn[1], 4.5, col, lw=1.2)
            _poly(ctx, [(ft[0] - 6, ft[1] - 1), (ft[0] + 6, ft[1] - 1), (ft[0] + 6, ft[1] + 4), (ft[0] - 6, ft[1] + 4)],
                  (0.10, 0.07, 0.05), lw=0.8)  # móng guốc

    legs((-44, 36), dark, (0.5, 0.0))
    ctx.move_to(-66, -100 - bob); ctx.curve_to(-95, -90, -98, -60 + 5 * s, -90, -44 + 5 * s)
    ctx.set_line_width(9); _fill(ctx, (0.12, 0.08, 0.05)); ctx.stroke()
    ctx.save(); ctx.translate(-5, -96 - bob); ctx.scale(1.0, 0.42); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    _fill(ctx, HORSE); ctx.fill_preserve(); ctx.set_line_width(2); _fill(ctx, OUTLINE); ctx.stroke()
    _lit(ctx, [(-70, -126 - bob), (66, -126 - bob), (66, -70 - bob), (-70, -70 - bob)])
    nod = 4 * s if run else 0
    _poly(ctx, [(40, -112 - bob), (62, -150 - bob + nod), (80, -144 - bob + nod), (62, -96 - bob)], HORSE)
    _seg(ctx, (60, -150 - bob + nod), (40, -112 - bob), 7, (0.10, 0.07, 0.05), outline=False)  # bờm
    _poly(ctx, [(64, -152 - bob + nod), (98, -130 - bob + nod), (94, -118 - bob + nod), (68, -128 - bob + nod)], HORSE)
    _circle(ctx, 82, -140 - bob + nod, 2.2, (0.05, 0.03, 0.02), outline=False)
    legs((-30, 44), HORSE, (0.0, 0.5))
    _poly(ctx, [(-30, -120 - bob), (24, -120 - bob), (20, -102 - bob), (-26, -102 - bob)], cloth)  # yên
    _seg(ctx, (-30, -103 - bob), (24, -103 - bob), 3, trim, outline=False)


def _rider(ctx, kit, anim, ph, expr, mouth, bob):
    if anim in ("die", "dead"):
        p = pose(anim, ph)
    elif anim == "attack":
        p = pose("attack", ph, "slash")
    elif anim in ("walk", "run"):
        p = pose(anim, ph)
    else:
        p = pose("idle", ph)
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    pants = shade(cloth, 0.6)
    lean = p["lean"]
    hip = (-2, -122 - bob)
    if p["rot"]:
        ctx.translate(hip[0], hip[1]); ctx.rotate(math.radians(p["rot"])); ctx.translate(-hip[0], -hip[1])
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 15)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def arm(a, col):
        e = _pt(sh, a[0], 16); h = _pt(e, a[0] + a[1], 16)
        _seg(ctx, sh, e, 8, col); _seg(ctx, e, h, 7, col)
        _circle(ctx, h[0], h[1], 3.6, skin, lw=1)
        return h, a[0] + a[1]

    kn = (hip[0] + 20, hip[1] + 6); ft = (hip[0] + 24, hip[1] + 26)
    _seg(ctx, hip, kn, 11, pants); _seg(ctx, kn, ft, 10, pants)
    _seg(ctx, (ft[0] - 3, ft[1] + 4), (ft[0] + 8, ft[1] + 4), 4, (0.30, 0.22, 0.12), outline=False)
    arm(p["armB"], shade(cloth, 0.8))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _poly(ctx, torso, cloth)
    _lit(ctx, torso)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
            (mid[0] + 10 * n[0], mid[1] + 10 * n[1]), (mid[0] - 10 * n[0], mid[1] - 10 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    _lit(ctx, vest)
    _seg(ctx, (sh[0] - 7 * n[0] - 3, sh[1] - 7 * n[1] - 2), (hip[0] + 9, hip[1] + 6), 5, SASH, outline=True)
    _seg(ctx, sh, _pt(sh, 180 + lean, 5), 8, skin, outline=False)
    _head(ctx, kit, head[0], head[1], 13, skin, expr, mouth)
    hF, aF = arm(p["armF"], cloth)
    _weapon(ctx, "glaive", hF, aF, kit, 0, ph)


def _bust(ctx, kit, ph, expr, mouth):
    bob = 1.5 * math.sin(TAU * ph)
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    sy = -14 - bob
    # vai hẹp hơn để tỷ lệ đầu/thân gần người trẻ
    body = [(-46, 70), (-46, sy + 6), (-30, sy - 8), (0, sy - 12), (30, sy - 8), (46, sy + 6), (46, 70)]
    _poly(ctx, body, cloth)
    _lit(ctx, body)
    plate = [(-33, 70), (-35, sy + 4), (35, sy + 4), (33, 70)]
    _poly(ctx, plate, armor, lw=2)
    _lit(ctx, plate)
    neck = [(-13, sy - 4), (13, sy - 4), (15, -36 - bob), (-15, -36 - bob)]
    _poly(ctx, neck, shade(skin, 0.92))
    _lit(ctx, neck)
    _seg(ctx, (-30, sy - 2), (30, 66), 9, SASH, outline=True)
    _head(ctx, kit, 0, -54 - bob, 30, skin, expr, mouth)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân trên ngựa, gốc ở điểm chạm đất, quay mặt sang phải.
       view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị."""
    if expr not in EXPR:
        expr = "neutral"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
        ctx.restore()
        return
    if anim in ("run", "attack"):
        bob = 4 * abs(math.sin(TAU * ph))
    elif anim in ("walk", "idle"):
        bob = 1.5 * abs(math.sin(TAU * ph))
    else:
        bob = 0.0
    # bóng đổ chung dưới ngựa: tâm ở giữa, nguồn sáng trái-trên nên bóng lệch nhẹ về phải
    ctx.save(); ctx.translate(12, 0); ctx.scale(95, 8); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _fill(ctx, (0, 0, 0), 0.28); ctx.fill()
    hanim = "idle" if anim in ("die", "dead") else anim
    _horse(ctx, kit, hanim, ph, bob)
    _rider(ctx, kit, anim, ph, expr, mouth, bob)
    ctx.restore()
