# -*- coding: utf-8 -*-
"""NV089 - Lê Phụ Trần, tướng hộ giá nhà Trần (1257-1258).
Cutout 2D vẽ bằng cairo. Mặt quay sang phải, gốc tọa độ ở điểm chạm đất (view full)
hoặc giữa ngực (view bust). Ánh sáng chính từ trên-trái, bóng đổ lệch về phải."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV089", "ten": "Lê Phụ Trần", "height": 1.0}

TAU = math.tau
BEARD = (0.10, 0.08, 0.07)
BEARD_HI = (0.26, 0.22, 0.20)
MOUTH_IN = (0.22, 0.06, 0.05)
LIP = (0.45, 0.18, 0.14)
TEETH = (0.95, 0.93, 0.85)
HORSE_COAT = (0.36, 0.25, 0.16)
VISEMES = ("X", "A", "E", "I", "O", "U", "F")

# (nghiêng lông mày, nghiêng mí trong, khóe miệng: +cười/-buồn, nâng lông mày, độ mở mắt)
EXPR = {
    "neutral":    (0.0, 0.0, 0.0, 0.0, 1.0),
    "angry":      (1.8, 1.2, -0.5, 0.0, 0.6),
    "determined": (1.0, 0.5, 0.0, 0.0, 0.85),
    "sad":        (-1.4, -0.8, -1.4, 0.2, 0.8),
    "shout":      (0.9, 0.5, 0.0, 0.9, 1.3),
    "smile":      (-0.4, 0.0, 1.4, 0.0, 0.45),
    "fear":       (-0.9, -0.3, 0.0, -1.8, 1.4),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=0.3):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _lit_path(ctx, pts, rgb, lw=2.0, lit=0.38):
    """Mảng phẳng có viền; nửa phải/dưới tối dần theo nguồn sáng trên-trái."""
    _poly(ctx, pts, rgb, lw=lw)
    ctx.save()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path(); ctx.clip()
    g = cairo.LinearGradient(-50, -90, 50, 40)
    g.add_color_stop_rgba(0.0, 1, 1, 1, 0.14)
    g.add_color_stop_rgba(0.45, 0, 0, 0, 0.0)
    g.add_color_stop_rgba(1.0, 0, 0, 0, lit)
    ctx.set_source(g); ctx.paint()
    ctx.restore()


def _shadow(ctx, rx):
    """Bóng đổ dưới chân: ellipse dẹt, lệch về phải theo nguồn sáng."""
    ctx.save(); ctx.translate(rx * 0.14, 0); ctx.scale(rx, rx * 0.12)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.34); ctx.fill()


# ---------------------------------------------------------------- khuôn mặt
def _helmet(ctx, kit):
    """Mũ đồng nón, viền vàng, đặt cao trên đỉnh đầu để trán lộ rõ."""
    metal = mix(hex2rgb(kit.get("mau_giap", "#777777")), (0.8, 0.6, 0.2), 0.35)
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    _poly(ctx, [(-10.5, -6.2), (10.5, -6.2), (0.2, -24.0)], metal, lw=0.45)
    _poly(ctx, [(0.2, -24.0), (10.5, -6.2), (4.0, -6.2)], shade(metal, 0.7), outline=False)
    _seg(ctx, (-11.5, -6.4), (11.5, -6.4), 1.5, trim, outline=False)


def _beard(ctx):
    """Râu quai nón men theo hàm, tách khỏi vùng miệng."""
    _poly(ctx, [(-4.8, 2.4), (-1.8, 10.2), (2.8, 11.0), (3.6, 7.6), (0.2, 6.0), (-2.8, 3.6)], BEARD, lw=0.4)
    _seg(ctx, (-3.4, 4.0), (-0.6, 8.8), 0.4, BEARD_HI, outline=False)


def _mouth(ctx, expr, vis, lift, tilt):
    """Khẩu hình tiếng Việt, cỡ lớn để đọc được; hàm mở theo nguyên âm."""
    cx, cy = 6.0, 6.2
    shout = expr == "shout"
    ext = 1.4 if shout else 1.0
    if vis == "A":
        _ell(ctx, cx, cy, 2.8, 3.8 * ext, MOUTH_IN, lw=0.5)
        _ell(ctx, cx, cy - 2.6 * ext, 2.2, 0.9, TEETH, outline=False)
        _ell(ctx, cx, cy + 2.6 * ext, 1.6, 0.8, LIP, outline=False)
    elif vis == "E":
        _ell(ctx, cx, cy, 3.4, 2.0 * ext, MOUTH_IN, lw=0.5)
        _poly(ctx, [(cx - 3.0, cy - 1.1), (cx + 3.0, cy - 1.1), (cx + 3.0, cy - 0.1), (cx - 3.0, cy - 0.1)],
              TEETH, outline=False)
    elif vis == "I":
        y = cy - 0.4 - lift * 0.3
        _seg(ctx, (cx - 3.8, y), (cx + 3.8, y + tilt * 0.2), 1.8, MOUTH_IN)
        _seg(ctx, (cx - 3.8, y), (cx + 3.8, y + tilt * 0.2), 0.6, LIP, outline=False)
    elif vis == "O":
        _ell(ctx, cx - 0.3, cy, 2.2, 3.0 * ext, MOUTH_IN, lw=0.6)
        _ell(ctx, cx - 0.3, cy + 2.0, 1.5, 0.7, LIP, outline=False)
    elif vis == "U":
        _ell(ctx, cx + 0.6, cy + 0.2, 2.0, 1.8, LIP, lw=0.6)
        _ell(ctx, cx + 0.6, cy + 0.2, 1.2, 1.1, MOUTH_IN, outline=False)
    elif vis == "F":
        _poly(ctx, [(cx - 3.0, cy - 1.2), (cx + 3.0, cy - 1.2), (cx + 3.0, cy + 0.3), (cx - 3.0, cy + 0.3)],
              TEETH, outline=False)
        _ell(ctx, cx, cy + 1.4, 3.2, 1.0, LIP, lw=0.5)
    else:  # X: môi khép (m, b, p)
        L = (cx - 3.0, cy - lift * 0.5 - tilt * 0.6)
        R = (cx + 3.0, cy - lift * 0.5 + tilt * 0.6)
        ctx.move_to(*L)
        ctx.curve_to(cx - 1.2, cy + 1.3, cx + 1.2, cy + 1.3, *R)
        ctx.set_line_width(1.3); _c(ctx, LIP); ctx.stroke()


def _face(ctx, cx, cy, k, kit, expr, mouth, beard):
    """Vẽ đầu. Tâm (0,0), bán kính 10 đơn vị; k = tỉ lệ thu phóng."""
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    tilt_b, tilt_l, lift, brow_up, eye_open = EXPR.get(expr, EXPR["neutral"])
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)
    _circle(ctx, 0, 0, 10, shade(skin, 0.80), lw=0.4)
    _circle(ctx, -1.2, -1.2, 8.7, skin, outline=False)
    _ell(ctx, 3.8, 1.5, 3.0, 4.2, shade(skin, 0.86), outline=False)
    _ell(ctx, -2.5, 3.8, 3.0, 1.6, mix(skin, (1, 1, 0.9), 0.18), outline=False)
    if beard:
        _beard(ctx)
    _helmet(ctx, kit)
    by = -5.6 - brow_up
    lw_b = 1.9 if expr in ("angry", "determined") else 1.5
    _seg(ctx, (1.6, by), (6.6, by + tilt_b), lw_b, BEARD, outline=False)
    # mắt lớn: lòng trắng + mí trên + đồng tử
    ex, ey = 4.2, -2.0
    ry = 1.9 * eye_open
    _ell(ctx, ex, ey, 2.4, ry, (0.97, 0.94, 0.90), lw=0.35)
    _circle(ctx, ex + 0.6, ey + 0.2, 1.4, (0.06, 0.04, 0.03), outline=False)
    _circle(ctx, ex + 0.1, ey - 0.6, 0.45, (1, 1, 1), outline=False)
    _seg(ctx, (ex - 2.6, ey - 1.2), (ex + 2.6, ey - 1.2 + tilt_l), 1.4, BEARD, outline=False)
    if expr == "smile":
        _seg(ctx, (ex - 2.0, ey + 1.4), (ex + 2.0, ey + 1.2), 0.7, shade(skin, 0.5), outline=False)
    # mũi: sống mũi + cánh mũi
    _seg(ctx, (6.9, -1.2), (6.4, 2.4), 0.7, shade(skin, 0.55), outline=False)
    _seg(ctx, (4.9, 2.8), (6.9, 2.9), 0.5, shade(skin, 0.55), outline=False)
    _seg(ctx, (3.4, 1.6), (4.6, 5.4), 0.5, shade(skin, 0.7), outline=False)
    _mouth(ctx, expr, mouth, lift, tilt_b)
    ctx.restore()


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(lean=0.0, bob=0.0, armF=(14, 22), armB=(32, 40), rot=0.0, slash=0.0)
    if anim == "idle":
        p["bob"] = 0.8 * s
        p["armB"] = (28, 46)
    elif anim in ("walk", "run"):
        p["bob"] = 2.2 * abs(s)
        p["lean"] = 3 if anim == "walk" else 8
        p["armF"] = (14 - 12 * s, 40)
        p["armB"] = (30 + 10 * s, 50)
    elif anim == "attack":
        p["lean"] = 6 + (8 if 0.45 <= ph < 0.6 else 0)
        a = 160 - 150 * (ph / 0.45) if ph < 0.45 else 10 + 150 * min(1.0, (ph - 0.45) / 0.55)
        p["armB"] = (a, 12)
        p["armF"] = (50, 60)
        p["slash"] = 1.0 if 0.40 <= ph < 0.62 else 0.0
    elif anim == "die":
        p["rot"] = 95 * min(1.0, ph * 1.3)   # ngã ra sau, xoay quanh hông
        p["armF"] = (60 + 60 * ph, 30); p["armB"] = (80, 20)
    elif anim == "dead":
        p["rot"] = 95
        p["armF"] = (120, 30); p["armB"] = (90, 10)
    return p


# ---------------------------------------------------------------- ngựa
def _leg_jointed(ctx, top, a, col):
    """Chân ngựa dày: đùi, cẳng, móng; độ dài chân hợp với thân."""
    k = _pt(top, a * 0.7, 30)
    f = _pt(k, a * 0.4 - 6, 34)
    _seg(ctx, top, k, 12, col)
    _seg(ctx, k, f, 9, col)
    _poly(ctx, [(f[0] - 4, f[1] + 2), (f[0] + 6, f[1] + 2), (f[0] + 6, f[1] + 6), (f[0] - 4, f[1] + 6)],
          (0.12, 0.09, 0.07), lw=0.8)


def _horse(ctx, kit, anim, ph):
    coat = HORSE_COAT
    dark = shade(coat, 0.66)
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    amp = {"run": 30, "attack": 24, "walk": 14}.get(anim, 0)
    fast = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (5 if fast else 2 if anim == "walk" else 0.8) * abs(s)
    # chân xa (tối) rồi chân gần (sáng)
    for x, off, col in ((-50, 0.0, dark), (-34, 0.5, dark), (34, 0.5, coat), (50, 0.0, coat)):
        a = amp * math.sin(TAU * (ph + off))
        _leg_jointed(ctx, (x, -76 - bob), a, col)
    # đuôi
    ctx.move_to(-70, -92 - bob); ctx.curve_to(-100, -82, -100, -52 + 6 * s, -92, -38 + 6 * s)
    ctx.set_line_width(8); _c(ctx, (0.1, 0.07, 0.05)); ctx.stroke()
    # thân
    ctx.save(); ctx.translate(-4, -90 - bob); ctx.scale(1.0, 0.40); ctx.arc(0, 0, 72, 0, TAU); ctx.restore()
    _c(ctx, coat); ctx.fill_preserve(); ctx.set_line_width(2.4); _c(ctx, OUTLINE); ctx.stroke()
    _ell(ctx, -24, -106 - bob, 26, 6, mix(coat, (1, 0.9, 0.7), 0.25), outline=False)
    _ell(ctx, -6, -68 - bob, 58, 6, shade(coat, 0.62), outline=False)
    # cổ dày, bờm đen
    _lit_path(ctx, [(30, -104 - bob), (52, -156 - bob), (74, -150 - bob), (60, -92 - bob)], coat, lw=2.2)
    _seg(ctx, (50, -154 - bob), (34, -106 - bob), 7, (0.10, 0.07, 0.05), outline=False)
    # đầu ngựa: hộp đầu dài, mõm, tai
    _lit_path(ctx, [(58, -158 - bob), (98, -138 - bob), (100, -122 - bob), (84, -116 - bob), (66, -124 - bob)], coat, lw=2.2)
    _circle(ctx, 80, -134 - bob, 2.4, (0.05, 0.03, 0.02), outline=False)
    _poly(ctx, [(62, -160 - bob), (66, -172 - bob), (72, -158 - bob)], dark, lw=1.4)
    # yên cương
    _lit_path(ctx, [(-32, -110 - bob), (28, -110 - bob), (24, -90 - bob), (-28, -90 - bob)], cloth, lw=2.0)
    _seg(ctx, (-32, -97 - bob), (26, -97 - bob), 3, trim, outline=False)


# ---------------------------------------------------------------- người
def _blade(ctx, hand, ang, kit, slash=0.0):
    """Đao: lưỡi cong, chuôi vàng; slash>0 vẽ vệt quét cung."""
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    if slash > 0:
        ctx.set_line_width(8); _c(ctx, (1, 0.95, 0.75), 0.35 * slash)
        ctx.move_to(hand[0] - 4, hand[1] - 40)
        ctx.curve_to(hand[0] + 26, hand[1] - 10, hand[0] + 30, hand[1] + 16, hand[0] + 8, hand[1] + 40)
        ctx.stroke()
    tip = (hand[0] + d[0] * 50, hand[1] + d[1] * 50)
    mid = (hand[0] + d[0] * 26 + n[0] * 4, hand[1] + d[1] * 26 + n[1] * 4)
    ctx.move_to(*hand); ctx.curve_to(mid[0], mid[1], mid[0], mid[1], *tip)
    ctx.set_line_width(5); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(3); _c(ctx, (0.84, 0.84, 0.88)); ctx.stroke()
    _seg(ctx, (hand[0] - n[0] * 6, hand[1] - n[1] * 6), (hand[0] + n[0] * 6, hand[1] + n[1] * 6), 2.5, trim)
    _seg(ctx, (hand[0] - d[0] * 6, hand[1] - d[1] * 6), hand, 3, (0.35, 0.22, 0.12), outline=False)


def _rider(ctx, kit, hip, p, expr, mouth, mounted):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    cape = hex2rgb(kit.get("mau_cape", kit.get("mau_ao", "#922B21")))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = shade(cloth, 0.55)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 14)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 8, col)
        _seg(ctx, e, h, 7, col)
        _circle(ctx, h[0], h[1], 3.4, skin)
        return h, a[0] + a[1]

    def leg(lg, col):
        if mounted:
            k = (hip[0] + 16, hip[1] + 16); f = (hip[0] + 12, hip[1] + 36)
        else:
            k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 10, col)
        _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    _lit_path(ctx, [(sh[0] - 4, sh[1] - 2), (sh[0] + 4, sh[1]), (hip[0] - 14, hip[1] + 32),
                    (hip[0] - 40, hip[1] + 24), (hip[0] - 30, hip[1] - 8)], cape, lw=1.6)
    hB, aB = arm(p["armB"], shade(cloth, 0.8))
    _blade(ctx, hB, aB, kit, p.get("slash", 0.0))
    leg(p.get("legB", (0, 6)), shade(pants, 0.85))
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _lit_path(ctx, torso, cloth)
    vest = [_lerp(torso[0], torso[3], 0.2), _lerp(torso[1], torso[2], 0.2), torso[2], torso[3]]
    _lit_path(ctx, vest, armor, lw=1.5)
    for i in range(1, 3):
        t = i / 3.0
        _seg(ctx, _lerp(vest[0], vest[3], t), _lerp(vest[1], vest[2], t), 1, shade(armor, 0.65), outline=False)
    _lit_path(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hip[0] + 16, hip[1] + 16),
                    (hip[0] - 16, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), 3, trim, outline=False)
    leg(p.get("legF", (0, 6)), pants)
    _face(ctx, head[0], head[1], 1.5, kit, expr, mouth, beard=True)
    hF, aF = arm(p["armF"], cloth)
    # khiên ở bên tay, không che mặt
    sc = (hF[0] + 12, hF[1] + 8)
    _circle(ctx, sc[0], sc[1], 18, (0.62, 0.48, 0.25))
    for r in (13, 8):
        ctx.arc(sc[0], sc[1], r, 0, TAU); ctx.set_line_width(1.2); _c(ctx, (0.40, 0.28, 0.12)); ctx.stroke()
    ctx.arc(sc[0], sc[1], 17, 0, TAU); ctx.set_line_width(2.2); _c(ctx, trim); ctx.stroke()
    _circle(ctx, sc[0], sc[1], 4, trim, lw=1.0)
    _circle(ctx, sc[0] - 1.2, sc[1] - 1.2, 1.6, (1, 0.95, 0.7), outline=False)


def _full(ctx, kit, anim, ph, expr, mouth):
    mounted = anim in ("idle", "walk", "run", "attack")
    p = _pose(anim, ph)
    _shadow(ctx, 110 if mounted else 40)
    if mounted:
        _horse(ctx, kit, anim, ph)
        hip = (0.0, -118 - p["bob"])
        _rider(ctx, kit, hip, p, expr, mouth, True)
    else:
        # xoay quanh hông đặt sát đất để người ngã không bị trôi
        hip = (0.0, -50 - p["bob"])
        ctx.save()
        ctx.translate(-4, -6)
        ctx.rotate(math.radians(p["rot"]))
        ctx.translate(4, 6)
        _rider(ctx, kit, hip, p, expr, mouth, False)
        ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    cape = hex2rgb(kit.get("mau_cape", kit.get("mau_ao", "#922B21")))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    bob = 1.2 * math.sin(TAU * ph)
    _poly(ctx, [(-68, -18 + bob), (-44, -26 + bob), (-52, 90), (-84, 90)], cape)
    _poly(ctx, [(68, -18 + bob), (44, -26 + bob), (50, 90), (84, 90)], shade(cape, 0.8))
    _seg(ctx, (0, -22 + bob), (0, -42 + bob), 14, shade(skin, 0.8))
    _lit_path(ctx, [(-58, 90), (-56, 4 + bob), (-40, -18 + bob), (-12, -24 + bob), (12, -24 + bob),
                    (40, -18 + bob), (56, 4 + bob), (58, 90)], cloth, lw=2.2)
    _lit_path(ctx, [(-34, -8 + bob), (34, -8 + bob), (36, 62), (-36, 62)], armor, lw=1.8)
    for y in (6, 22, 38):
        _seg(ctx, (-34, y + bob), (34, y + bob), 1.2, shade(armor, 0.6), outline=False)
    _seg(ctx, (-40, -12 + bob), (40, -12 + bob), 3, trim, outline=False)
    _circle(ctx, -48, -14 + bob, 13, armor, lw=1.8)
    _circle(ctx, -51, -17 + bob, 5, mix(armor, (1, 1, 1), 0.25), outline=False)
    _circle(ctx, 50, -12 + bob, 14, shade(armor, 0.8), lw=1.8)
    _face(ctx, 0, -52 + bob, 3.0, kit, expr, mouth, beard=True)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead ; expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F."""
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VISEMES:
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph % 1.0, expr, mouth)
    else:
        _full(ctx, kit, anim, ph % 1.0, expr, mouth)
    ctx.restore()
