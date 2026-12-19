# -*- coding: utf-8 -*-
"""NV002 Cao Lỗ: tướng Âu Lạc, người chế nỏ liên châu. Vẽ cutout bằng cairo.
view="full": gốc tại điểm chạm đất, 100 đơn vị = 1,8 m, quay mặt sang phải.
view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV002", "ten": "Cao Lỗ", "height": 1.0}

TAU = math.tau
CHAR_RGB = hex2rgb("#8B5A2B")
HAIR = (0.12, 0.08, 0.05)
BEARD = (0.22, 0.15, 0.09)
DARK = (0.08, 0.05, 0.04)
LIP = (0.55, 0.25, 0.20)
TEETH = (0.95, 0.93, 0.88)
STEEL = (0.75, 0.75, 0.78)
WOOD = (0.45, 0.30, 0.15)
LEATHER = (0.40, 0.26, 0.14)
SCLERA = (0.96, 0.94, 0.90)
FEATHER = (0.95, 0.92, 0.85)
NOSE_SH = (0.30, 0.18, 0.10)
SUN = (-0.7, -0.7)

BROW_Y = {"neutral": (-0.42, -0.42), "angry": (-0.20, -0.56), "determined": (-0.30, -0.46),
          "sad": (-0.56, -0.36), "shout": (-0.62, -0.62), "smile": (-0.46, -0.46),
          "fear": (-0.64, -0.64)}


# ------------------------------------------------------------ chiếu sáng
def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=1.2, alpha=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.3), max(ry, 0.3))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    if outline:
        ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], alpha)
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
    else:
        ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], alpha)
        ctx.fill()


def _limb(ctx, p, q, w, col):
    """Chi cắt giấy: nền tối, dải sáng lệch về phía nguồn sáng."""
    _seg(ctx, p, q, w, shade(col, 0.70))
    off = (SUN[0] * -0.9, SUN[1] * -0.9)
    _seg(ctx, (p[0] + off[0], p[1] + off[1]), (q[0] + off[0], q[1] + off[1]),
         w * 0.42, mix(col, (1, 1, 1), 0.18), outline=False)


def _torso(ctx, pts, col):
    """Thân áo: nền tối, mảng sáng bên trái, dải tối sát mép phải."""
    _poly(ctx, pts, shade(col, 0.72))
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    inner = [(p[0] + (cx - p[0]) * 0.30 - 1.6, p[1] + (cy - p[1]) * 0.22 - 1.0) for p in pts]
    _poly(ctx, inner, mix(col, (1, 1, 1), 0.14), outline=False)
    right = [pts[-1], pts[0], (pts[0][0] - 3, pts[0][1]), (pts[-1][0] - 3, pts[-1][1])]
    _poly(ctx, right, shade(col, 0.55), outline=False)


def _ground_shadow(ctx):
    ctx.save()
    ctx.set_source_rgba(0.0, 0.0, 0.0, 0.5)
    ctx.translate(6, 2)
    ctx.scale(56, 8)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.fill()


def _shade_side(ctx, cx, cy, r, skin):
    """Mảng tối đổ khối phía phải khuôn mặt (ngược nguồn sáng)."""
    ctx.save()
    ctx.set_source_rgb(*shade(skin, 0.74))
    ctx.arc(cx, cy, r * 0.96, -0.9, 0.9)
    ctx.arc_negative(cx + r * 0.25, cy, r * 0.96, 0.9, -0.9)
    ctx.close_path()
    ctx.fill()
    ctx.restore()


# ------------------------------------------------------------ khuôn mặt
def _eye(ctx, ex, ey, er, inner_dir, expr):
    _ell(ctx, ex, ey, er * 1.05, er * 0.8, SCLERA, outline=True, lw=0.8)
    _circle(ctx, ex + inner_dir * er * 0.15, ey + er * 0.05, er * 0.5, DARK, outline=False)
    lid = {"angry": (0.25, 0.75), "determined": (0.30, 0.55), "sad": (0.75, 0.35)}.get(expr)
    if lid:
        yi, yo = lid
        ctx.set_line_cap(1)
        _seg(ctx, (ex + inner_dir * er * 1.1, ey - er * yi), (ex - inner_dir * er * 1.1, ey - er * yo),
             max(1.0, er * 0.9), DARK, outline=False)


def _mouth(ctx, mx, my, r, mouth, expr):
    """Khẩu hình: viền môi LIP trên nền da sáng để đọc được ở cỡ nhỏ."""
    w = 0.34 * r
    ctx.set_line_cap(1)
    if mouth == "A":
        _ell(ctx, mx, my, 0.38 * r, 0.46 * r, LIP, outline=True, lw=0.8)
        _ell(ctx, mx, my + 0.02 * r, 0.29 * r, 0.38 * r, DARK)
        _ell(ctx, mx, my + 0.20 * r, 0.17 * r, 0.10 * r, (0.72, 0.32, 0.32), outline=False)
    elif mouth == "E":
        _ell(ctx, mx, my, 0.46 * r, 0.28 * r, LIP, outline=True, lw=0.8)
        _ell(ctx, mx, my, 0.38 * r, 0.19 * r, DARK)
    elif mouth == "I":
        _ell(ctx, mx, my, 0.48 * r, 0.18 * r, LIP, outline=True, lw=0.8)
        _ell(ctx, mx, my, 0.40 * r, 0.11 * r, DARK)
        _seg(ctx, (mx - 0.3 * r, my - 0.04 * r), (mx + 0.3 * r, my - 0.04 * r), 0.08 * r, TEETH, outline=False)
    elif mouth == "O":
        _ell(ctx, mx, my, 0.29 * r, 0.33 * r, LIP, outline=True, lw=0.8)
        _ell(ctx, mx, my, 0.18 * r, 0.23 * r, DARK)
    elif mouth == "U":
        _ell(ctx, mx, my, 0.26 * r, 0.24 * r, LIP, outline=True, lw=0.8)
        _ell(ctx, mx, my, 0.14 * r, 0.12 * r, DARK)
    elif mouth == "F":
        _poly(ctx, [(mx - 0.32 * r, my - 0.14 * r), (mx + 0.32 * r, my - 0.14 * r),
                    (mx + 0.32 * r, my - 0.01 * r), (mx - 0.32 * r, my - 0.01 * r)], TEETH, outline=False)
        _ell(ctx, mx, my + 0.05 * r, 0.32 * r, 0.10 * r, LIP, outline=True, lw=0.8)
    else:  # X: khẩu hình khép, biểu cảm quyết định độ cong
        if expr == "shout":
            _ell(ctx, mx, my, 0.32 * r, 0.36 * r, LIP, outline=True, lw=0.8)
            _ell(ctx, mx, my, 0.21 * r, 0.26 * r, DARK)
            return
        if expr == "fear":
            _ell(ctx, mx, my, 0.22 * r, 0.26 * r, LIP, outline=True, lw=0.8)
            _ell(ctx, mx, my, 0.13 * r, 0.17 * r, DARK)
            return
        ctx.set_source_rgb(*LIP)
        ctx.set_line_width(max(1.6, 0.17 * r))
        if expr == "smile":
            ctx.move_to(mx - w, my - 0.04 * r)
            ctx.curve_to(mx, my + 0.34 * r, mx, my + 0.34 * r, mx + w, my - 0.04 * r)
        elif expr == "sad":
            ctx.move_to(mx - w, my + 0.08 * r)
            ctx.curve_to(mx, my - 0.22 * r, mx, my - 0.22 * r, mx + w, my + 0.08 * r)
        elif expr == "angry":
            ctx.move_to(mx - w, my - 0.04 * r)
            ctx.line_to(mx + w, my + 0.08 * r)
        else:
            ctx.move_to(mx - w, my)
            ctx.line_to(mx + w, my)
        ctx.stroke()


def _ear(ctx, x, y, r, skin):
    _ell(ctx, x, y, 0.22 * r, 0.30 * r, shade(skin, 0.9), outline=True, lw=1.0)
    _ell(ctx, x + 0.04 * r, y, 0.10 * r, 0.16 * r, shade(skin, 0.7), outline=False)


def _face(ctx, cx, cy, r, expr, mouth, profile, skin, ms=1.0):
    """profile=True: nhìn nghiêng phải (toàn thân); False: nhìn thẳng (cận cảnh)."""
    by = BROW_Y.get(expr, BROW_Y["neutral"])
    er = 0.18 * r if expr == "fear" else (0.11 * r if expr in ("sad", "determined") else 0.14 * r)
    if profile:
        eyes = [(cx + 0.42 * r, cy - 0.12 * r, 1)]
        nose_pts = [(cx + 0.90 * r, cy - 0.02 * r), (cx + 1.12 * r, cy + 0.20 * r), (cx + 0.92 * r, cy + 0.24 * r)]
        mc = (cx + 0.60 * r, cy + 0.55 * r)
        _ear(ctx, cx - 0.12 * r, cy - 0.02 * r, r, skin)
    else:
        eyes = [(cx - 0.36 * r, cy - 0.10 * r, 1), (cx + 0.36 * r, cy - 0.10 * r, -1)]
        nose_pts = [(cx + 0.02 * r, cy - 0.04 * r), (cx + 0.16 * r, cy + 0.22 * r), (cx - 0.02 * r, cy + 0.28 * r)]
        mc = (cx + 0.02 * r, cy + 0.60 * r)
        _ear(ctx, cx - 0.92 * r, cy - 0.02 * r, r, skin)
        _ear(ctx, cx + 0.92 * r, cy - 0.02 * r, r, skin)
    for ex, ey, d in eyes:
        _eye(ctx, ex, ey, er, d, expr)
        _seg(ctx, (ex + d * 0.26 * r, cy + by[0] * r), (ex - d * 0.30 * r, cy + by[1] * r),
             max(1.4, 0.12 * r), HAIR, outline=False)
    # mũi: bóng đậm phía đối diện nguồn sáng
    _seg(ctx, nose_pts[0], nose_pts[1], max(1.6, 0.13 * r), NOSE_SH, outline=False)
    _seg(ctx, nose_pts[1], nose_pts[2], max(1.6, 0.13 * r), NOSE_SH, outline=False)
    # vùng môi sáng để khẩu hình nổi trên râu
    _ell(ctx, mc[0], mc[1], 0.62 * r * ms, 0.48 * r * ms, mix(skin, (1, 1, 1), 0.12), alpha=0.9)
    _mouth(ctx, mc[0], mc[1], r * ms, mouth, expr)


# ------------------------------------------------------------ nỏ liên châu
def _no(ctx, hand, d):
    """Nỏ liên châu lớn: thân gỗ, cung hai nhánh, dây, hộp tên có mũi tên."""
    n = (-d[1], d[0])
    up = (-n[0], -n[1])
    tail = (hand[0] - d[0] * 18, hand[1] - d[1] * 18)
    tip = (hand[0] + d[0] * 40, hand[1] + d[1] * 40)
    c = (hand[0] + d[0] * 34, hand[1] + d[1] * 34)
    a = (c[0] + n[0] * 22 + d[0] * 6, c[1] + n[1] * 22 + d[1] * 6)
    b = (c[0] - n[0] * 22 + d[0] * 6, c[1] - n[1] * 22 + d[1] * 6)
    mag = [(hand[0] + up[0] * 5 - d[0] * 8, hand[1] + up[1] * 5 - d[1] * 8),
           (hand[0] + up[0] * 5 + d[0] * 12, hand[1] + up[1] * 5 + d[1] * 12),
           (hand[0] + up[0] * 17 + d[0] * 12, hand[1] + up[1] * 17 + d[1] * 12),
           (hand[0] + up[0] * 17 - d[0] * 8, hand[1] + up[1] * 17 - d[1] * 8)]
    _seg(ctx, tail, tip, 5, WOOD)
    _seg(ctx, c, a, 3.5, WOOD)
    _seg(ctx, c, b, 3.5, WOOD)
    _seg(ctx, a, b, 1.0, (0.92, 0.92, 0.86), outline=False)
    _poly(ctx, mag, LEATHER, lw=1.2)
    for k in range(3):
        o = 7 + k * 3.5
        p0 = (hand[0] + up[0] * o - d[0] * 4, hand[1] + up[1] * o - d[1] * 4)
        p1 = (hand[0] + up[0] * o + d[0] * 14, hand[1] + up[1] * o + d[1] * 14)
        _seg(ctx, p0, p1, 1.3, WOOD, outline=False)
        _circle(ctx, p1[0], p1[1], 1.8, STEEL, outline=False)


def _topknot(ctx, hx, hy, r, trim):
    """Búi tóc sau đầu + khăn lông chim: lông cong, nền sẫm để nổi trên nền sáng."""
    _circle(ctx, hx - 0.9 * r, hy - 0.8 * r, 0.62 * r, HAIR, outline=False)
    _poly(ctx, [(hx - r * 1.0, hy - 4), (hx + r * 0.9, hy - 5),
                (hx + r * 0.7, hy - 8.5), (hx - r * 0.9, hy - 8.5)], trim, lw=1)
    for i, a in enumerate((-32, -10, 12)):
        base = (hx - 0.3 * r + i * 2, hy - 0.8 * r)
        mid = _pt(base, 180 + a, 0.9 * r)
        tip = _pt(mid, 180 + a * 1.5 + 10, 0.8 * r)
        _seg(ctx, base, mid, 2.6, shade(FEATHER, 0.85))
        _seg(ctx, mid, tip, 2.0, FEATHER)


# ------------------------------------------------------------ toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "aim")
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    cloth = mix(hex2rgb(kit.get("mau_ao", "#8D6E63")), CHAR_RGB, 0.5)
    trim = hex2rgb(kit.get("mau_vien", "#FFB300"))
    pants = shade(cloth, 0.55)
    if anim not in ("die", "dead"):
        _ground_shadow(ctx)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 12, col)
        _limb(ctx, k, f, 10, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 3), (f[0] - 3, f[1] + 3)],
              skin, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 16)
        h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 13, col)
        _limb(ctx, e, h, 12, col)
        _circle(ctx, h[0], h[1], 4.2, skin, lw=1)
        return e, h

    eB, hB = arm(p["armB"], shade(cloth, 0.8))
    leg(p["legB"], shade(pants, 0.85))
    qx, qy = sh[0] - 4, sh[1]
    for k in range(3):
        _seg(ctx, (qx - 4 + k * 3, qy - 14), (qx - 6 + k * 3, qy - 26), 1.2, STEEL, outline=False)
    _poly(ctx, [(qx - 8, qy - 14), (qx + 2, qy - 16), (qx, qy + 14), (qx - 10, qy + 16)], LEATHER, lw=1.6)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1] + 4), (hip[0] + 12 * n[0], hip[1] + 12 * n[1] + 4),
             (sh[0] + 13 * n[0], sh[1] + 13 * n[1]), (sh[0] - 13 * n[0], sh[1] - 13 * n[1])]
    _torso(ctx, torso, cloth)
    _seg(ctx, (sh[0] - 9, sh[1] - 4), (hip[0] + 12, hip[1] + 2), 3.5, LEATHER)
    _poly(ctx, [(hip[0] - 11, hip[1] + 3), (hip[0] + 11, hip[1] + 3), (hip[0] + 8, hip[1] + 20),
                (hip[0] - 6, hip[1] + 20)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 10, hip[1] + 4), (hip[0] + 10, hip[1] + 4), 2.5, trim, outline=False)
    leg(p["legF"], pants)
    _circle(ctx, head[0], head[1], 9.5, skin)
    _shade_side(ctx, head[0], head[1], 9.5, skin)
    _topknot(ctx, head[0], head[1], 9.5, trim)
    # râu dê dưới cằm, không che miệng
    _poly(ctx, [(head[0] - 1, head[1] + 9), (head[0] + 7, head[1] + 9), (head[0] + 4, head[1] + 17)],
          BEARD, outline=False)
    _face(ctx, head[0], head[1], 9.5, expr, mouth, True, skin)
    eF, hF = arm(p["armF"], cloth)
    d = (hF[0] - eF[0], hF[1] - eF[1])
    L = math.hypot(*d) or 1.0
    _no(ctx, hF, (d[0] / L, d[1] / L))
    ctx.restore()


# ------------------------------------------------------------ cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    cloth = mix(hex2rgb(kit.get("mau_ao", "#8D6E63")), CHAR_RGB, 0.5)
    trim = hex2rgb(kit.get("mau_vien", "#FFB300"))
    bob = 0.8 * math.sin(TAU * ph)
    hx, hy, r = 0.0, -40.0 + bob, 22.0
    # bóng đầu đổ lên cổ và ngực
    _ell(ctx, 4, -15, 18, 4.5, (0.0, 0.0, 0.0), alpha=0.35)
    _ell(ctx, 8, -2, 14, 5, (0.0, 0.0, 0.0), alpha=0.18)
    shoulder = [(-34, 60), (-37, 20), (-38, 6 + bob), (-35, -3), (-27, -11), (-16, -17),
                (0, -19), (16, -17), (27, -11), (35, -3), (38, 6 + bob), (37, 20), (34, 60)]
    _torso(ctx, shoulder, cloth)
    _seg(ctx, (-30, -6), (22, 44), 4, LEATHER)
    for k in range(3):
        _seg(ctx, (-22 + k * 3, -24), (-26 + k * 3, -42), 1.2, STEEL, outline=False)
    _poly(ctx, [(-35, -14), (-20, -18), (-22, 4), (-37, 6)], LEATHER, lw=1.5)
    _poly(ctx, [(-20, 60), (20, 60), (18, 46), (-18, 46)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (-20, 47), (20, 47), 3, trim, outline=False)
    _poly(ctx, [(-9, -16), (9, -16), (9, -4), (-9, -4)], shade(skin, 0.78), lw=1.5)
    _circle(ctx, hx, hy, r, skin)
    _shade_side(ctx, hx, hy, r, skin)
    _topknot(ctx, hx, hy, r, trim)
    # râu dê nhỏ dưới cằm
    _poly(ctx, [(hx - 7, hy + 16), (hx + 7, hy + 16), (hx + 3, hy + 30), (hx - 3, hy + 30)], BEARD, outline=False)
    _face(ctx, hx, hy, r, expr, mouth, False, skin, ms=1.25)


# ------------------------------------------------------------ điểm vào
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân quanh điểm chạm đất. view="bust": cận cảnh nửa người quanh giữa ngực.
    anim: idle | walk | run | attack | die | dead. expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X | A | E | I | O | U | F."""
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph % 1.0, expr, mouth)
    else:
        _full(ctx, kit, anim, ph % 1.0, expr, mouth)
    ctx.restore()
