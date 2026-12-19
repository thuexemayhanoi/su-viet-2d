# -*- coding: utf-8 -*-
"""NV018 Bát Nàn – nữ tướng khởi nghĩa (năm 40–41), cưỡi ngựa, đao và khiên mây.
Vẽ bằng cairo theo kiểu cắt giấy: viền nâu sẫm, mảng phẳng, ánh sáng từ trên-trái."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV018", "ten": "Bát Nàn", "height": 1.0}
TAU = math.tau
HAIR = (0.08, 0.06, 0.05)
DARK = (0.12, 0.07, 0.05)
CHAR = hex2rgb("#D35400")       # áo cam đất
RATTAN = (0.62, 0.48, 0.25)
STEEL = (0.78, 0.80, 0.82)
SKIN_DEF = (0.78, 0.56, 0.36)
LIGHT = (-0.6, -0.8)            # hướng nguồn sáng (từ trên-trái)

EXPR = {
    "neutral":    (0.0, 0.0, 1.0, 0.0),
    "angry":      (-1.4, 0.3, 0.5, -0.9),
    "determined": (-0.6, 0.0, 0.7, 0.0),
    "sad":        (1.2, -0.7, 0.85, -1.2),
    "shout":      (-0.5, -0.9, 1.35, -0.3),
    "smile":      (0.2, 0.0, 0.45, 1.2),
    "fear":       (1.4, -1.1, 1.55, -0.6),
}
# (tâm x, tâm y, rộng, cao) cho từng khẩu hình
VISEME = {"A": (4.4, 4.8, 1.7, 2.2), "E": (4.6, 4.7, 2.3, 1.4), "I": (4.5, 4.8, 2.6, 0.6),
          "O": (4.3, 4.7, 1.3, 1.5), "U": (4.9, 4.7, 1.0, 1.0), "F": (4.4, 4.7, 2.0, 1.0),
          "M": (4.5, 4.8, 2.2, 0.25)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.2, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _lpoly(ctx, pts, col, lw=1.6):
    """Mảng phẳng có bóng đổ theo hướng sáng LIGHT (mảng tối lệch về phía khuất sáng)."""
    dx, dy = -LIGHT[0] * 1.3, -LIGHT[1] * 1.3
    _poly(ctx, [(x + dx, y + dy) for x, y in pts], shade(col, 0.6), outline=False)
    _poly(ctx, pts, shade(col, 0.82), lw=lw)
    hx, hy = LIGHT[0] * 0.9, LIGHT[1] * 0.9
    _poly(ctx, [(x + hx, y + hy) for x, y in pts], col, outline=False)


def _shadow(ctx, cx, rx, a=0.28, ry=9):
    ctx.save(); ctx.translate(cx, 0); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, a); ctx.fill()


def _head(ctx, skin, expr, mouth, kit):
    """Đầu bán kính 10, gốc = tâm đầu. Gọi sau translate/scale."""
    cloth = hex2rgb(kit.get("mau_co", "#C62828"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    # búi tóc nối liền đường sau đầu
    _poly(ctx, [(-6.5, -9.0), (-11.0, -4.5), (-12.5, 1.5), (-9.0, 4.0), (-5.0, 1.0)], HAIR, lw=1.0)
    _circle(ctx, -11.5, -5.0, 3.4, HAIR, lw=1.1)
    _circle(ctx, 0, 0, 10, shade(skin, 0.72))
    _circle(ctx, -0.8, -0.9, 9.1, skin, outline=False)
    _ell(ctx, -6.0, 3.5, 3.0, 4.0, shade(skin, 0.8), outline=False, a=0.6)   # khối má-cằm đổ bóng
    _circle(ctx, -3.5, -5.0, 2.2, mix(skin, (1, 1, 1), 0.35), outline=False)  # ánh sáng trên-trái
    _ell(ctx, -0.8, 1.5, 1.6, 2.2, shade(skin, 0.85), outline=False)          # tai
    _ell(ctx, 9.0, 0.2, 1.3, 1.3, shade(skin, 0.8), outline=False)
    ctx.arc(0, 0, 10.2, math.pi * 1.02, TAU * 0.99)
    ctx.line_to(9.5, -2.2); ctx.line_to(-9.8, -1.6); ctx.close_path()
    _c(ctx, cloth); ctx.fill_preserve(); ctx.set_line_width(0.9); _c(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(-9.0, -4.0), (-16.5, -1.0), (-15.0, 3.0), (-8.0, -1.5)], cloth, lw=0.9)
    _seg(ctx, (-9.0, -2.5), (-2.0, -6.5), 0.7, trim, outline=False)
    _face(ctx, expr, mouth, skin)
    _ell(ctx, 1.5, 10.5, 5.5, 1.6, shade(skin, 0.6), outline=False)


def _face(ctx, expr, mouth, skin=SKIN_DEF):
    bt, bdy, eo, mc = EXPR.get(expr, EXPR["neutral"])
    by = -3.4 + bdy
    _ell(ctx, 3.6, 2.6, 1.5, 1.0, (0.85, 0.35, 0.3), outline=False, a=0.35 if expr != "fear" else 0.1)
    for ex in (2.6, 6.2):
        _ell(ctx, ex, -2.0, 1.6, 0.9, shade(skin, 0.75), outline=False, a=0.7)   # hõm mắt
        _seg(ctx, (ex - 1.6, by - bt * 1.0), (ex + 1.5, by + bt * 0.4), 1.4, HAIR, outline=False)  # lông mày
        _ell(ctx, ex, -1.2, 1.25, max(0.3, 1.0 * eo), DARK, outline=False)
        if eo > 0.3:
            _circle(ctx, ex + 0.4, -1.5, 0.4, (1, 1, 1), outline=False)
    _seg(ctx, (4.2, -1.2), (4.9, 1.2), 0.5, shade(SKIN_DEF, 0.7), outline=False)
    _seg(ctx, (4.4, 1.8), (5.4, 1.6), 0.6, shade(SKIN_DEF, 0.6), outline=False)
    if mouth == "X":                      # miệng cong theo cảm xúc
        my = 4.6
        ctx.move_to(3.0, my - 0.7 * mc)
        ctx.curve_to(3.8, my + 0.5 * mc, 5.0, my + 0.5 * mc, 5.9, my - 0.7 * mc)
        ctx.set_line_width(1.0); _c(ctx, DARK); ctx.stroke()
        return
    if mouth == "F":                      # răng trên chạm môi dưới
        _poly(ctx, [(3.0, 3.9), (5.8, 3.9), (5.8, 4.6), (3.0, 4.6)], (0.95, 0.93, 0.88), lw=0.6)
        _poly(ctx, [(3.2, 4.6), (5.6, 4.6), (5.4, 5.6), (3.4, 5.6)], mix((0.7, 0.4, 0.3), (0.5, 0.15, 0.1), 0.3), lw=0.6)
        return
    mx, my, rx, ry = VISEME.get(mouth, VISEME["E"])
    big = {"shout": 1.25, "fear": 1.3}.get(expr, 1.0)
    if mouth == "M":                      # môi khép: đường môi và môi dưới đầy
        _seg(ctx, (mx - rx, my), (mx + rx, my), 1.1, DARK, outline=False)
        _ell(ctx, mx, my + 0.5, rx * 0.6, 0.45, shade(SKIN_DEF, 0.7), outline=False, a=0.6)
        return
    if mouth == "U":
        _ell(ctx, mx + 0.4, my, rx * big, ry * big, DARK, lw=0.7)
        return
    _ell(ctx, mx, my, rx * big, ry * big, DARK, lw=0.7)
    if ry > 1.0:
        _ell(ctx, mx, my + ry * 0.45, rx * 0.6, ry * 0.4, (0.72, 0.3, 0.3), outline=False)


def _sword(ctx, hand, ang, length=62):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (hand[0] + d[0] * length, hand[1] + d[1] * length)
    mid = (hand[0] + d[0] * length * 0.55, hand[1] + d[1] * length * 0.55)
    _seg(ctx, (hand[0] - d[0] * 6, hand[1] - d[1] * 6), hand, 3.5, DARK)
    _seg(ctx, (hand[0] - n[0] * 7 - d[0], hand[1] - n[1] * 7 - d[1]),
         (hand[0] + n[0] * 7 - d[0], hand[1] + n[1] * 7 - d[1]), 2.2, hex2rgb("#E53935"), outline=False)
    _poly(ctx, [(hand[0] + n[0] * 2.2, hand[1] + n[1] * 2.2),
                (mid[0] + n[0] * 2.6 + d[0] * 2, mid[1] + n[1] * 2.6 + d[1] * 2),
                tip, (mid[0] - n[0] * 1.3, mid[1] - n[1] * 1.3), (hand[0] - n[0] * 2.2, hand[1] - n[1] * 2.2)],
          STEEL, lw=1.2)


def _shield(ctx, cx, cy, R=15, rim=None):
    trim = rim or hex2rgb("#E53935")
    pts = []
    for i in range(120):
        t = TAU * i / 120
        r = R + 2.2 * (1 + math.cos(10 * t)) / 2
        pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    _lpoly(ctx, pts, RATTAN, lw=1.4)
    for k in (0.72, 0.45):
        ctx.arc(cx, cy, R * k, 0, TAU); ctx.set_line_width(0.9); _c(ctx, (0.40, 0.28, 0.12)); ctx.stroke()
    for j in range(5):
        a = TAU * j / 5 + 0.3
        _circle(ctx, cx + R * 0.6 * math.cos(a), cy + R * 0.6 * math.sin(a), 2.2, trim, lw=0.8)
    _circle(ctx, cx, cy, 3.4, STEEL, lw=1.0)


def _lamel(ctx, kit, hip_pt, sh_pt, lean_n, width=10):
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    n = lean_n
    mid = ((hip_pt[0] + sh_pt[0]) / 2, (hip_pt[1] + sh_pt[1]) / 2)
    vest = [(mid[0] - width * n[0] - 4 * n[1], mid[1] - width * n[1] + 4 * n[0]),
            (mid[0] + width * n[0] - 4 * n[1], mid[1] + width * n[1] + 4 * n[0]),
            (sh_pt[0] + 9 * n[0] + 2 * n[1], sh_pt[1] + 9 * n[1]), (sh_pt[0] - 9 * n[0], sh_pt[1] - 9 * n[1])]
    _lpoly(ctx, vest, armor, lw=1.4)
    for i in (1, 2):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 0.9, shade(armor, 0.6), outline=False)


def _horse(ctx, anim, ph, kit):
    run = anim in ("run", "attack")
    walk = anim == "walk"
    amp = 30 if run else (16 if walk else 3)
    coat = (0.36, 0.24, 0.15)
    dark = shade(coat, 0.68)
    mane = (0.1, 0.07, 0.05)
    red = hex2rgb(kit.get("mau_co", "#C62828"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    s = math.sin(TAU * ph)
    bob = (4 if run else 1.5) * abs(s)

    def leg(x, off, col, front):
        # chân lệch pha: nhấc gối khi chân đưa về trước, hạ móng khi chống
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -82 - bob)
        lift = max(0.0, math.cos(TAU * (ph + off))) * (8 if run else 2)
        knee = _pt(top, a * 0.8, 40)
        knee = (knee[0], knee[1] - lift * 0.5)
        foot = _pt(knee, a * 0.35 if a > 0 else a * 0.6 - 4, 40)
        foot = (foot[0], foot[1] - lift)
        _seg(ctx, top, knee, 10, col); _seg(ctx, knee, foot, 7.5, col)
        _seg(ctx, (top[0] - 2, top[1] + 2), (knee[0] - 1, knee[1] - 2), 2, shade(col, 1.25), outline=False)
        _poly(ctx, [(foot[0] - 4, foot[1] - 3), (foot[0] + 8, foot[1] - 3), (foot[0] + 9, foot[1] + 2), (foot[0] - 4, foot[1] + 2)],
              (0.12, 0.08, 0.06), lw=0.8)

    _shadow(ctx, 0, 120 - 6 * abs(s) * (1 if run else 0), 0.28, 9 - (2 if run else 0))
    leg(-44, 0.25, dark, False); leg(44, 0.0, dark, True)
    ctx.move_to(-66, -112 - bob); ctx.curve_to(-98, -102, -102, -70 + 5 * s, -92, -56)
    ctx.set_line_width(8); _c(ctx, (0.1, 0.07, 0.05)); ctx.stroke()
    ctx.save(); ctx.translate(-4, -106 - bob); ctx.scale(70, 25); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, shade(coat, 0.62)); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    ctx.save(); ctx.translate(-2, -112 - bob); ctx.scale(64, 19); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, coat); ctx.fill()
    _ell(ctx, -10, -122 - bob, 40, 5, mix(coat, (0.9, 0.7, 0.5), 0.3), outline=False, a=0.8)
    _ell(ctx, 0, -131 - bob, 26, 4, (0.12, 0.07, 0.04), outline=False, a=0.35)  # bóng người lên lưng
    nod = 3 * s if run else 0
    ctx.move_to(40, -120 - bob); ctx.curve_to(56, -134 - bob, 62, -150 - bob + nod, 66, -162 - bob + nod)
    ctx.line_to(84, -158 - bob + nod); ctx.curve_to(80, -140 - bob, 70, -122 - bob, 58, -106 - bob)
    ctx.close_path(); _c(ctx, coat); ctx.fill_preserve(); ctx.set_line_width(1.5); _c(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(60, -160 - bob + nod), (102, -140 - bob + nod), (98, -126 - bob + nod), (66, -132 - bob + nod)], coat, lw=1.6)
    _poly(ctx, [(96, -140 - bob + nod), (104, -138 - bob + nod), (98, -128 - bob + nod)], dark, lw=0.8)
    _poly(ctx, [(60, -160 - bob + nod), (66, -176 - bob + nod), (72, -162 - bob + nod)], dark, lw=1.0)
    _poly(ctx, [(40, -120 - bob), (64, -160 - bob + nod), (56, -164 - bob + nod), (34, -126 - bob)], mane, lw=1.0)
    _circle(ctx, 80, -148 - bob + nod, 2.2, (0.05, 0.03, 0.02), outline=False)
    _circle(ctx, 80.8, -149 - bob + nod, 0.6, (1, 1, 1), outline=False)
    leg(-40, 0.75, coat, False); leg(50, 0.5, coat, True)
    _poly(ctx, [(-36, -132 - bob), (26, -132 - bob), (22, -112 - bob), (-32, -112 - bob)], red, lw=1.2)
    _seg(ctx, (-36, -113 - bob), (26, -113 - bob), 2.5, trim, outline=False)


def _rider(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = hex2rgb(kit.get("mau_ao", "#8D4925"))
    wrap = hex2rgb(kit.get("mau_vien", "#E53935"))
    s = math.sin(TAU * ph)
    lean = {"die": -70 * min(1.0, ph * 1.3), "dead": -95}.get(anim, 10 if anim == "attack" else 4)
    hip = (0.0, -120.0)
    ctx.save(); ctx.translate(*hip); ctx.rotate(math.radians(lean)); ctx.translate(-hip[0], -hip[1])
    sh = (-1.0, -150.0); neck = (-1.5, -158.0); head_c = (1.0, -168.0)
    fa = (sh[0] + 13, sh[1] + 22)
    _seg(ctx, sh, fa, 6.5, shade(CHAR, 0.8)); _circle(ctx, fa[0], fa[1] + 2, 3, skin, lw=0.8)
    # đùi ôm lưng ngựa: đầu gối đặt sát yên (y = -132 + 2), gót buông xuống
    knee = (16, -128); foot = (20, -104)
    _seg(ctx, hip, knee, 10, shade(pants, 0.9)); _seg(ctx, knee, foot, 8, pants)
    _seg(ctx, (hip[0] + 1, hip[1] - 3), (knee[0] - 2, knee[1] - 3), 2.5, mix(pants, (1, 1, 1), 0.25), outline=False)
    for t in (0.4, 0.7):
        p = mix(knee, foot, t)
        _seg(ctx, (p[0] - 4, p[1]), (p[0] + 4, p[1]), 2.2, wrap, outline=False)
    _poly(ctx, [(foot[0] - 4, foot[1] + 2), (foot[0] + 8, foot[1] + 2), (foot[0] + 8, foot[1] + 6), (foot[0] - 4, foot[1] + 6)],
          DARK, lw=0.8)
    n = (math.cos(math.radians(lean * 0.2)), math.sin(math.radians(lean * 0.2)))
    torso = [(hip[0] - 11, hip[1] + 2), (hip[0] + 11, hip[1] + 2), (sh[0] + 10, sh[1] + 4), (sh[0] - 10, sh[1] + 4)]
    _lpoly(ctx, torso, CHAR, lw=1.8)
    _lamel(ctx, kit, (hip[0], hip[1] - 3), (sh[0], sh[1] + 2), n)
    # vạt áo xẻ hai bên đùi
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 14, hip[1] + 10), (hip[0] - 14, hip[1] + 10)],
          shade(CHAR, 0.9), lw=1.2)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, wrap, outline=False)
    _seg(ctx, (hip[0], hip[1] + 2), (hip[0] - 3, hip[1] + 10), 1.0, shade(CHAR, 0.6), outline=False)
    _seg(ctx, neck, sh, 6, skin)
    ctx.save(); ctx.translate(*head_c); ctx.scale(1.1, 1.1)
    _head(ctx, skin, expr, mouth, kit)
    ctx.restore()
    if anim == "attack":
        k = min(1.0, ph / 0.6)
        ang = 200 - 150 * k
    elif anim in ("die", "dead"):
        ang = 80
    else:
        ang = 160 + 4 * s
    eb = (sh[0] + 6 * math.sin(math.radians(ang)) + 4, sh[1] + 12 * math.cos(math.radians(ang)) * 0.6 + 8)
    hand = (eb[0] + 8 * math.sin(math.radians(ang)), eb[1] + 8 * math.cos(math.radians(ang)))
    _seg(ctx, sh, eb, 7, CHAR); _seg(ctx, eb, hand, 6, CHAR)
    _circle(ctx, hand[0], hand[1], 3.2, skin, lw=0.9)
    _sword(ctx, hand, ang)
    ctx.restore()
    return hip


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân trên lưng ngựa, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
       view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị."""
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    wrap = hex2rgb(kit.get("mau_vien", "#E53935"))
    if view == "bust":
        breath = 1.2 * math.sin(TAU * ph)
        ctx.save()
        sx, sy = 52, -14 + breath
        _shield(ctx, sx, sy, R=18)
        _seg(ctx, (-30, 34 + breath), (sx - 20, sy + 14), 7, CHAR)
        _circle(ctx, sx - 19, sy + 9, 4.2, skin, lw=1.0)
        torso = [(-46, 46), (-44, -8 + breath), (-30, -16 + breath), (-12, -22 + breath),
                 (12, -22 + breath), (30, -16 + breath), (44, -8 + breath), (46, 46)]
        _lpoly(ctx, torso, CHAR, lw=2.0)
        _lamel(ctx, kit, (0, 44), (0, -14 + breath), (0.0, -1.0), width=28)
        _seg(ctx, (-46, 22), (46, 22), 5, wrap, outline=False)
        _poly(ctx, [(-10, -22 + breath), (10, -22 + breath), (6, -32 + breath), (-6, -32 + breath)], skin, lw=1.0)
        _ell(ctx, 0, -28 + breath, 9, 2.5, shade(skin, 0.55), outline=False)
        ctx.save(); ctx.translate(0, -52 + breath); ctx.scale(3.0, 3.0)
        _head(ctx, skin, expr, mouth, kit)
        ctx.restore()
        ctx.restore()
        return
    ctx.save()
    if anim in ("die", "dead"):
        horse_anim = "idle"
    elif anim == "attack":
        horse_anim = "run"
    else:
        horse_anim = anim
    bob = 4 * abs(math.sin(TAU * ph)) if anim == "run" else 0.0
    _horse(ctx, horse_anim, ph, kit)
    ctx.save(); ctx.translate(0, -bob)
    _rider(ctx, kit, anim, ph, EXPR_FOR_ANIM.get(anim, "determined") if expr == "neutral" else expr, mouth)
    ctx.restore()
    ctx.restore()


EXPR_FOR_ANIM = {"attack": "shout", "run": "determined", "walk": "determined", "idle": "neutral",
                 "die": "fear", "dead": "sad"}
