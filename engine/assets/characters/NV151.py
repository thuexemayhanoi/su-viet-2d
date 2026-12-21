# -*- coding: utf-8 -*-
"""NV151 - Đinh Liệt, Tướng Lam Sơn (1427-1428). Cưỡi ngựa, cầm giáo.
Cutout 2D bằng cairo. Nguồn sáng: mặt trời buổi sáng, từ trên-trái."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, show_text_upright

META = {"id": "NV151", "ten": "Đinh Liệt", "height": 1.0}

TAU = math.tau
LIGHT = (-0.75, -0.66)
HAIR = (0.08, 0.07, 0.06)
BEARD = (0.20, 0.18, 0.16)
LIP = (0.52, 0.27, 0.22)
TEETH = (0.95, 0.93, 0.88)
WOOD = (0.45, 0.30, 0.15)
IRON = (0.78, 0.78, 0.80)
COAT = (0.40, 0.27, 0.17)
RIM = (1.0, 0.92, 0.7)

# (độ cao mắt, lông mày ngoài, lông mày trong, độ cong khóe miệng; + là xuống)
EXPR = {
    "neutral":    (0.13, -0.34, -0.34, 0.00),
    "angry":      (0.09, -0.50, -0.12, 0.16),
    "determined": (0.10, -0.40, -0.30, 0.03),
    "sad":        (0.12, -0.20, -0.52, 0.20),
    "shout":      (0.19, -0.52, -0.46, 0.00),
    "smile":      (0.08, -0.36, -0.36, -0.20),
    "fear":       (0.20, -0.44, -0.56, 0.00),
}

# Khẩu hình: (rx, ry); None = ngậm
VISEME = {
    "X": None, "A": (0.17, 0.19), "E": (0.19, 0.09),
    "I": (0.20, 0.045), "O": (0.10, 0.11), "U": (0.07, 0.07), "F": (0.15, 0.06),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts, dx=0.0, dy=0.0):
    ctx.move_to(pts[0][0] + dx, pts[0][1] + dy)
    for p in pts[1:]:
        ctx.line_to(p[0] + dx, p[1] + dy)
    ctx.close_path()


def _lit_poly(ctx, pts, base, lw=2.0, lit=3.0, rim=False):
    """Đa giác hai mảng sáng-tối; rim=True thêm viền sáng ở cạnh đối diện nguồn sáng."""
    ctx.save()
    _path(ctx, pts); ctx.clip()
    _c(ctx, shade(base, 0.58)); ctx.paint()
    _path(ctx, pts, lit * LIGHT[0], lit * LIGHT[1])
    _c(ctx, base); ctx.fill()
    if rim:
        _path(ctx, pts, -1.2, -1.0)
        ctx.set_line_width(1.0); _c(ctx, mix(base, RIM, 0.5), 0.8)
        ctx.stroke()
    ctx.restore()
    _path(ctx, pts)
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _lit_circle(ctx, x, y, r, base, lw=2.0):
    k = r * 0.25
    ctx.save()
    ctx.arc(x, y, r, 0, TAU); ctx.clip()
    _c(ctx, shade(base, 0.58)); ctx.paint()
    ctx.arc(x + LIGHT[0] * k, y + LIGHT[1] * k, r * 0.97, 0, TAU)
    _c(ctx, base); ctx.fill()
    ctx.restore()
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _ell(ctx, cx, cy, rx, ry, rgb, outline=False, lw=1.0):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _up(o, lean_deg, length):
    a = math.radians(lean_deg)
    return (o[0] + length * math.sin(a), o[1] - length * math.cos(a))


def _ground_shadow(ctx, x, w, bob=0.0):
    """Bóng đổ: vùng tối rộng và vùng tiếp xúc đậm hơn, lệch về phải (đối diện nguồn sáng)."""
    ctx.save(); ctx.translate(x + 0.12 * w, 0); ctx.scale(w, 7)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.12, 0.08, 0.04, 0.30); ctx.fill()
    ctx.save(); ctx.translate(x + 0.10 * w, 0); ctx.scale(w * 0.45, 3.5)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.08, 0.05, 0.02, 0.42); ctx.fill()


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(bob=0.0, lean=0.0, armF=(45, 40), armB=(60, 50), k=0.0, rot=0.0, legs=0.0)
    if anim == "idle":
        p["bob"] = 1.0 * abs(s)
    elif anim in ("walk", "run"):
        run = anim == "run"
        p["bob"] = (6 if run else 2.5) * abs(s)
        p["lean"] = 10 if run else 4
        p["legs"] = (18 if run else 9) * s
        p["armF"] = (50 + 10 * s, 40); p["armB"] = (60 - 8 * s, 50)
    elif anim == "attack":
        k = math.sin(math.pi * min(1.0, ph / 0.55)) if ph < 0.55 else 0.0
        p["k"] = k
        p["bob"] = 3 * abs(s)
        p["lean"] = 6 + 12 * k
        p["legs"] = 4 * s
        p["armF"] = (55 + 30 * k, 40 - 25 * k)
        p["armB"] = (60 + 20 * k, 50)
    elif anim == "die":
        p["rot"] = -95 * min(1.0, ph * 1.3)
    elif anim == "dead":
        p["rot"] = -95
    return p


def _hair(ctx, kit, x, y, s):
    """Tóc mai hai bên và búi tóc đen sau nón."""
    _poly(ctx, [(x - 1.10 * s, y - 0.30 * s), (x - 0.95 * s, y + 0.30 * s),
                (x - 0.55 * s, y - 0.10 * s), (x - 0.70 * s, y - 0.45 * s)], HAIR, lw=1.0)
    _lit_circle(ctx, x - 1.0 * s, y - 0.55 * s, 0.24 * s, HAIR, lw=1.0)


def _helmet(ctx, kit, x, y, s):
    """Nón đồng hình chóp theo kit, vành vàng, viền sáng phía trên-trái."""
    bronze = mix(hex2rgb("#8A6A2A"), (0.8, 0.6, 0.2), 0.35)
    trim = hex2rgb(kit["mau_vien"])
    pts = [(x - 1.45 * s, y - 0.40 * s), (x + 1.45 * s, y - 0.40 * s),
           (x + 0.35 * s, y - 2.05 * s), (x - 0.25 * s, y - 2.05 * s)]
    _lit_poly(ctx, pts, bronze, lw=1.6, lit=1.6, rim=True)
    _seg(ctx, (x - 1.5 * s, y - 0.40 * s), (x + 1.5 * s, y - 0.40 * s), max(1.6, 0.16 * s), trim, outline=False)
    _circle(ctx, x + 0.05 * s, y - 2.1 * s, max(1.2, 0.13 * s), trim, lw=1.0)


def _mouth(ctx, mx, my, s, vis, corner):
    w = 0.20 * s
    shape = VISEME.get(vis)
    lw = max(1.4, 0.10 * s)
    if shape is None:  # ngậm (m, b, p); khóe cong theo biểu cảm
        ctx.move_to(mx - w, my + corner * s * 1.4)
        ctx.curve_to(mx - w * 0.4, my - 0.05 * s, mx + w * 0.4, my - 0.05 * s, mx + w, my + corner * s * 1.4)
        ctx.set_line_width(lw); _c(ctx, LIP); ctx.stroke()
        return
    rx, ry = max(0.09 * s, shape[0] * s), max(0.05 * s, shape[1] * s)
    if vis == "F":  # răng trên chạm môi dưới
        _ell(ctx, mx, my + 0.02 * s, rx, ry * 1.1, LIP, outline=True, lw=0.8)
        _poly(ctx, [(mx - rx * 0.8, my - 0.03 * s), (mx + rx * 0.8, my - 0.03 * s),
                    (mx + rx * 0.8, my + 0.02 * s), (mx - rx * 0.8, my + 0.02 * s)], TEETH, outline=False)
        return
    if vis == "U":
        _ell(ctx, mx, my, rx * 1.4, ry * 1.5, LIP, outline=True, lw=0.9)
        _ell(ctx, mx, my, rx, ry, (0.18, 0.07, 0.05))
        return
    if vis == "I":
        _ell(ctx, mx, my, rx * 1.2, ry * 1.6, LIP, outline=True, lw=0.7)
        _ell(ctx, mx, my, rx, ry, (0.25, 0.08, 0.06))
        return
    _ell(ctx, mx, my, rx * 1.15, ry * 1.15, LIP, outline=True, lw=0.9)
    _ell(ctx, mx, my, rx, ry, (0.22, 0.07, 0.05))
    if ry > 0.09 * s:  # hàm răng trên
        _poly(ctx, [(mx - rx * 0.7, my - ry * 0.85), (mx + rx * 0.7, my - ry * 0.85),
                    (mx + rx * 0.7, my - ry * 0.35), (mx - rx * 0.7, my - ry * 0.35)], TEETH, outline=False)


def _face(ctx, kit, x, y, s, expr, mouth):
    skin = hex2rgb(kit["mau_da"])
    eh, bo, bi, corner = EXPR.get(expr, EXPR["neutral"])
    vis = mouth if mouth in VISEME else "X"
    if expr == "shout" and vis in ("X", "E"):
        vis = "A"
    lwb = max(1.0, 0.07 * s)
    # tai
    _circle(ctx, x - 0.12 * s, y + 0.06 * s, 0.22 * s, shade(skin, 0.85), lw=max(1.0, 0.08 * s))
    _lit_circle(ctx, x, y, s, skin, lw=max(1.5, 0.09 * s))
    # chòm râu nhỏ ở cằm, tách khỏi má và khóe miệng
    chin = [(-0.12, 0.70), (0.20, 0.90), (0.50, 0.78), (0.36, 0.66), (0.06, 0.70)]
    _poly(ctx, [(x + bx * s, y + by * s) for bx, by in chin], BEARD, lw=lwb)
    # ria mép mảnh
    _poly(ctx, [(x + 0.30 * s, y + 0.32 * s), (x + 0.70 * s, y + 0.30 * s),
                (x + 0.66 * s, y + 0.37 * s), (x + 0.34 * s, y + 0.39 * s)], BEARD, lw=0.8)
    # mắt: lòng trắng, mí trên đậm, con ngươi nhìn về phía trước
    for ex in (0.20, 0.52):
        cx, cy = x + ex * s, y - 0.12 * s
        _ell(ctx, cx, cy, 0.15 * s, eh * s, (0.95, 0.94, 0.90), outline=True, lw=max(0.7, 0.03 * s))
        _ell(ctx, cx + 0.04 * s, cy + 0.01 * s, 0.075 * s, 0.085 * s, HAIR)
        _seg(ctx, (cx - 0.18 * s, cy - eh * s * 0.9), (cx + 0.18 * s, cy - eh * s * 0.9), max(1.2, 0.07 * s), HAIR, outline=False)
        # lông mày: ngoài = cạnh tai, trong = cạnh mũi
        _seg(ctx, (cx - 0.18 * s, y + bo * s), (cx + 0.18 * s, y + bi * s), max(1.8, 0.14 * s), HAIR, outline=False)
    # mũi
    _poly(ctx, [(x + 0.80 * s, y - 0.06 * s), (x + 1.06 * s, y + 0.18 * s), (x + 0.78 * s, y + 0.22 * s)],
          shade(skin, 0.9), lw=max(0.9, 0.05 * s))
    _mouth(ctx, x + 0.50 * s, y + 0.50 * s, s, vis, corner)


def _head(ctx, kit, x, y, s, expr, mouth):
    _hair(ctx, kit, x, y, s)
    _face(ctx, kit, x, y, s, expr, mouth)
    _helmet(ctx, kit, x, y, s)


def _horse(ctx, kit, anim, ph, bob):
    dark = shade(COAT, 0.62)
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    amp = 30 if run else 14
    nod = 4 * s if run else 0
    hoof = (0.10, 0.07, 0.05)

    def leg(x, off, col):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -84 - bob)
        k = _pt(top, a, 36)
        # khớp gối gập khi chân đưa về sau
        f = _pt(k, a - (26 if a > 0 else 4) + (14 if a < 0 else 0), 32)
        _seg(ctx, top, k, 10, col); _seg(ctx, k, f, 7, col)
        _poly(ctx, [(f[0] - 4, f[1] - 1), (f[0] + 8, f[1] - 1), (f[0] + 8, f[1] + 5), (f[0] - 4, f[1] + 5)], hoof, lw=1)

    leg(-48, 0.5, dark); leg(40, 0.0, dark)
    # đuôi
    ctx.move_to(-70, -92 - bob); ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7); _c(ctx, (0.1, 0.07, 0.05)); ctx.stroke()
    # thân: khối sáng-tối theo nguồn sáng
    ctx.save(); ctx.translate(-5, -88 - bob); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    _c(ctx, shade(COAT, 0.8)); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    ctx.save(); ctx.translate(-9, -98 - bob); ctx.scale(0.8, 0.28); ctx.arc(0, 0, 60, 0, TAU); ctx.restore()
    _c(ctx, COAT); ctx.fill()
    _ell(ctx, -5, -74 - bob, 56, 8, dark)
    _seg(ctx, (-40, -112 - bob), (10, -116 - bob), 2, mix(COAT, RIM, 0.4), outline=False)
    leg(-38, 0.0, dark); leg(50, 0.5, dark)
    # bờm đen
    _poly(ctx, [(40, -104 - bob), (58, -144 - bob + nod), (66, -136 - bob + nod), (50, -98 - bob)], (0.12, 0.08, 0.05), lw=1.2)
    # cổ và đầu
    _poly(ctx, [(30, -100 - bob), (52, -98 - bob), (70, -136 - bob + nod), (62, -142 - bob + nod)], COAT, lw=2)
    _poly(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)], COAT, lw=2)
    _seg(ctx, (60, -144 - bob + nod), (36, -102 - bob), 6, (0.1, 0.07, 0.05), outline=False)
    _circle(ctx, 80, -134 - bob + nod, 2.2, (0.02, 0.02, 0.02), outline=False)
    trim = hex2rgb(kit["mau_vien"])
    _seg(ctx, (66, -124 - bob + nod), (94, -116 - bob + nod), 1.6, trim, outline=False)
    # yên
    _lit_poly(ctx, [(-30, -110 - bob), (24, -110 - bob), (20, -92 - bob), (-26, -92 - bob)],
              hex2rgb(kit["mau_co"]), lw=1.5, lit=2.0)
    _seg(ctx, (-30, -94 - bob), (22, -94 - bob), 3, trim, outline=False)


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 14)
    _seg(ctx, sh, e, 7, col); _seg(ctx, e, h, 6, col)
    _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
    return h


def _spear(ctx, hand, p):
    k = p["k"]
    a = math.radians(94 - 6 * k)
    d = (math.sin(a), math.cos(a))
    L = 70 + 55 * k
    back = (hand[0] - d[0] * 38, hand[1] - d[1] * 38)
    tip = (hand[0] + d[0] * L, hand[1] + d[1] * L)
    _seg(ctx, back, tip, 3.2, WOOD)
    n = (-d[1], d[0])
    _poly(ctx, [(tip[0] + d[0] * 16, tip[1] + d[1] * 16), (tip[0] + n[0] * 4.5, tip[1] + n[1] * 4.5),
                (tip[0] - n[0] * 4.5, tip[1] - n[1] * 4.5)], IRON, lw=1.2)
    t = (tip[0] - d[0] * 8, tip[1] - d[1] * 8)
    _seg(ctx, t, (t[0] - n[0] * 6, t[1] - n[1] * 6), 2.6, hex2rgb("#FFD54F"), outline=False)


def _banner(ctx, kit, base, ph):
    top = (base[0], base[1] - 125)
    _seg(ctx, base, top, 3, WOOD)
    w = math.sin(TAU * ph) * 5
    cloth = hex2rgb(kit["mau_co"])
    ctx.move_to(*top)
    ctx.curve_to(top[0] - 22, top[1] + w, top[0] - 44, top[1] - w, top[0] - 64, top[1] + w)
    ctx.line_to(top[0] - 64, top[1] + 44 + w)
    ctx.curve_to(top[0] - 44, top[1] + 44 - w, top[0] - 22, top[1] + 44 + w, top[0], top[1] + 44)
    ctx.close_path(); _c(ctx, cloth); ctx.fill_preserve()
    ctx.set_line_width(1.5); _c(ctx, OUTLINE); ctx.stroke()
    txt = kit.get("chu_tren_co") or ""
    if txt:
        ctx.select_font_face("Noto Serif CJK SC", 0, 1)
        ctx.set_font_size(20)
        ext = ctx.text_extents(txt)
        ctx.move_to(top[0] - 32 - ext.width / 2, top[1] + 29)
        _c(ctx, hex2rgb(kit["mau_vien"])); show_text_upright(ctx, txt)


def _rider(ctx, kit, p, ph, expr, mouth):
    cloth = hex2rgb(kit["mau_ao"]); armor = hex2rgb(kit["mau_giap"])
    trim = hex2rgb(kit["mau_vien"]); skin = hex2rgb(kit["mau_da"])
    pants = shade(cloth, 0.6)
    hip = (0.0, -116 - p["bob"])
    lean = p["lean"]
    sh = _up(hip, lean, 34)
    hd = _up(sh, lean, 14)
    lg = p["legs"]
    # chân xa (khuất, tối)
    kf = (hip[0] + 20 + lg * 0.5, hip[1] + 18)
    _seg(ctx, hip, kf, 9, shade(pants, 0.6))
    _seg(ctx, kf, (kf[0] + 4 + lg, kf[1] + 20), 8, shade(pants, 0.6))
    _arm(ctx, sh, p["armB"], shade(cloth, 0.6), skin)
    # thân áo và giáp
    _lit_poly(ctx, [(hip[0] - 12, hip[1]), (hip[0] + 12, hip[1]),
                    (sh[0] + 11, sh[1]), (sh[0] - 11, sh[1])], cloth, rim=True)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 11, mid[1] + 2), (mid[0] + 11, mid[1] + 2),
            (sh[0] + 9, sh[1] + 4), (sh[0] - 9, sh[1] + 4)]
    _lit_poly(ctx, vest, armor, lw=1.4, lit=2.2)
    _seg(ctx, (mid[0] - 10, mid[1] + 8), (mid[0] + 10, mid[1] + 8), 1.6, trim, outline=False)
    _lit_poly(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2),
                    (hip[0] + 16, hip[1] + 16), (hip[0] - 16, hip[1] + 16)], shade(cloth, 0.95), lw=1.5)
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), 3, trim, outline=False)
    # chân gần: đối pha chân xa
    kn = (hip[0] + 22 - lg * 0.5, hip[1] + 18)
    _seg(ctx, hip, kn, 9, pants)
    _seg(ctx, kn, (kn[0] + 4 - lg, kn[1] + 20), 8, pants)
    _poly(ctx, [(kn[0] + 1 - lg, kn[1] + 17), (kn[0] + 11 - lg, kn[1] + 18),
                (kn[0] + 11 - lg, kn[1] + 23), (kn[0] + 1 - lg, kn[1] + 23)], (0.15, 0.10, 0.07), lw=1)
    _head(ctx, kit, hd[0], hd[1], 10.5, expr, mouth)
    handF = _arm(ctx, sh, p["armF"], cloth, skin)
    _spear(ctx, handF, p)
    return handF


def _bust(ctx, kit, expr, mouth):
    cloth = hex2rgb(kit["mau_ao"]); armor = hex2rgb(kit["mau_giap"])
    trim = hex2rgb(kit["mau_vien"]); skin = hex2rgb(kit["mau_da"])
    sx, sy = -66, -18
    _lit_circle(ctx, sx, sy, 34, (0.62, 0.48, 0.25), lw=2.5)
    ctx.arc(sx, sy, 22, 0, TAU); ctx.set_line_width(1.2); _c(ctx, (0.40, 0.28, 0.12)); ctx.stroke()
    _circle(ctx, sx, sy, 6, trim, lw=1.2)
    _lit_poly(ctx, [(-80, 60), (-74, -20), (-42, -36), (0, -32), (42, -36), (74, -20), (80, 60)], cloth, lw=2.5, rim=True)
    # cổ áo chữ V
    _poly(ctx, [(-22, -34), (22, -34), (0, -14)], shade(cloth, 0.7), lw=1.2)
    _lit_poly(ctx, [(-44, -30), (0, -24), (44, -30), (40, 24), (0, 30), (-40, 24)], armor, lw=2, lit=4)
    for yy in (-2, 12):
        _seg(ctx, (-40, yy), (40, yy), 2.4, trim, outline=False)
    _poly(ctx, [(-22, -40), (22, -40), (0, -18)], trim, lw=1.5)
    _poly(ctx, [(-14, -54), (14, -54), (16, -34), (-16, -34)], shade(skin, 0.9), lw=1.5)
    _head(ctx, kit, 0, -74, 28, expr, mouth)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view='full': toàn thân cưỡi ngựa, gốc tại chạm đất, quay mặt sang phải.
    view='bust': cận cảnh nửa người, gốc giữa ngực."""
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
        return
    p = _pose(anim, ph)
    ctx.save()
    if anim in ("die", "dead"):
        _ground_shadow(ctx, -40, 110)
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
        _rider(ctx, kit, p, ph, expr, mouth)
    else:
        _ground_shadow(ctx, 0, 150)
        if anim != "idle":
            _banner(ctx, kit, (-34, -106 - p["bob"]), ph)
        _horse(ctx, kit, anim, ph, p["bob"])
        _rider(ctx, kit, p, ph, expr, mouth)
    ctx.restore()
