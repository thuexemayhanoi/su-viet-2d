# -*- coding: utf-8 -*-
"""NV072 - Tông Đản, tướng đạo bộ binh Đại Việt thời Lý (năm 1075).
Cutout 2D bằng cairo. Nguồn sáng: mặt trời buổi sáng, từ trên-trái; bóng đổ về phía phải.
view="full": gốc = điểm chạm đất. view="bust": gốc = giữa ngực.
Không chữ Latin trên trang phục, không máu me."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        pose, _shield, _weapon)

META = {"id": "NV072", "ten": "Tông Đản", "height": 1.0}
TAU = math.tau
INDIGO = (0.16, 0.20, 0.36)
BEARD = (0.12, 0.09, 0.07)
BROW = (0.08, 0.04, 0.03)
HORSE = (0.36, 0.22, 0.13)
MANE = (0.12, 0.08, 0.05)
CAPE = (0.48, 0.14, 0.11)
BRONZE = (0.62, 0.46, 0.20)
LIGHT = (1.0, 0.95, 0.85)

EXPR = {
    # (lông mày trái, lông mày phải, độ dày, độ mở mắt, độ cong khóe miệng)
    "neutral":    ((-3.6, -5.2), (3.8, -5.2), 1.9, 1.0, 0.0),
    "angry":      ((-3.6, -6.0), (3.8, -2.6), 2.6, 0.75, 0.4),
    "determined": ((-3.6, -5.0), (3.8, -3.6), 2.3, 0.9, 0.2),
    "sad":        ((-3.6, -3.4), (3.8, -6.0), 1.8, 0.8, 1.0),
    "shout":      ((-3.6, -6.4), (3.8, -6.8), 2.0, 1.35, 0.0),
    "smile":      ((-3.6, -5.2), (3.8, -5.4), 1.6, 0.5, -0.9),
    "fear":       ((-3.6, -3.8), (3.8, -7.2), 1.7, 1.5, 0.2),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, lw=0.6, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    if lw > 0:
        _c(ctx, rgb, a); ctx.fill_preserve()
        ctx.set_line_width(lw); _c(ctx, OUTLINE, a); ctx.stroke()
    else:
        _c(ctx, rgb, a); ctx.fill()


def _shadow(ctx, x, w, feet=()):
    """Bóng đổ mờ trên đất, lệch về phải (nguồn sáng từ trên-trái)."""
    _ell(ctx, x + w * 0.18, 1, w * 1.05, w * 0.12, (0.10, 0.07, 0.05), lw=0, a=0.35)
    for fx in feet:
        _ell(ctx, fx + 5, 1, 8, 2.4, (0.08, 0.05, 0.03), lw=0, a=0.45)


# ---------------------------------------------------------------- khuôn mặt
def _mouth(ctx, vis, expr, cx, cy, mc):
    """Khẩu hình: X ngậm (m,b,p) | A (a,ă,â) | E (e,ê) | I (i,y) | O (o,ô,ơ) | U (u,ư) | F (ph,v)."""
    dark = (0.26, 0.06, 0.05)
    lip = (0.60, 0.28, 0.20)
    k = 1.5 if expr == "shout" else (1.25 if expr == "fear" else 1.0)
    if vis == "X":
        ctx.move_to(cx - 2.4, cy + mc)
        ctx.curve_to(cx - 0.7, cy - 0.5, cx + 0.7, cy - 0.5, cx + 2.4, cy + mc)
        ctx.set_line_width(1.4); _c(ctx, OUTLINE); ctx.stroke()
        _seg(ctx, (cx - 1.0, cy + 0.5), (cx + 1.0, cy + 0.5), 1.0, lip, outline=False)
    elif vis == "A":
        _ell(ctx, cx, cy, 2.6, 3.3 * k, dark, 0.7)
        _ell(ctx, cx + 0.2, cy + 1.7 * k, 1.6, 0.8, (0.78, 0.36, 0.36), lw=0)
    elif vis == "E":
        _ell(ctx, cx + 0.2, cy, 3.2, 1.9 * k, dark, 0.7)
    elif vis == "I":
        _ell(ctx, cx, cy - 0.2, 3.8, 1.1, dark, 0.7)
    elif vis == "O":
        _ell(ctx, cx, cy, 2.2, 2.5 * k, dark, 0.7)
    elif vis == "U":
        _circle(ctx, cx + 1.1, cy, 2.5, lip, lw=0.8)
        _ell(ctx, cx + 1.2, cy, 1.3, 1.2, dark, lw=0.3)
    elif vis == "F":
        _poly(ctx, [(cx - 2.0, cy - 1.7), (cx + 2.2, cy - 1.7), (cx + 2.2, cy - 0.1), (cx - 2.0, cy - 0.1)],
              (0.97, 0.95, 0.9), lw=0.6)
        _ell(ctx, cx + 0.2, cy + 0.9, 2.3, 1.0 * k, lip, lw=0.7)


def _face(ctx, skin, expr, vis):
    (bx1, by1), (bx2, by2), bw, eyeh, mc = EXPR.get(expr, EXPR["neutral"])
    _circle(ctx, 0, 0, 10.5, skin, lw=1.3)
    _circle(ctx, -3.2, 1.2, 2.0, shade(skin, 0.80), lw=0.8)              # tai
    _ell(ctx, -2.0, 3.4, 3.4, 2.2, mix(skin, LIGHT, 0.28), lw=0)         # gò má sáng
    _poly(ctx, [(5.5, -5.0), (10.2, -3.5), (10.2, 6.5), (7.0, 5.0)], shade(skin, 0.74), outline=False)
    for ex in (-1.6, 3.4):
        if expr == "smile":
            ctx.move_to(ex - 1.8, -1.4)
            ctx.curve_to(ex - 0.7, -3.4, ex + 0.7, -3.4, ex + 1.8, -1.4)
            ctx.set_line_width(1.3); _c(ctx, OUTLINE); ctx.stroke()
        else:
            _ell(ctx, ex, -2.0, 1.6, eyeh * 1.4, (0.98, 0.96, 0.92), lw=0.6)
            _circle(ctx, ex + 0.4, -1.9, 0.9, (0.04, 0.02, 0.02), outline=False)
            if expr in ("sad", "angry", "determined"):                   # mí trên sụp
                _seg(ctx, (ex - 1.5, -3.0 if expr != "angry" else -2.4),
                     (ex + 1.5, -2.4 if expr != "angry" else -3.5), 1.3, OUTLINE, outline=False)
    ctx.move_to(bx1, by1)
    ctx.curve_to(bx1 + 3, (by1 + by2) / 2 - 0.7, bx2 - 2, (by1 + by2) / 2 - 0.7, bx2, by2)
    ctx.set_line_width(bw); _c(ctx, BROW); ctx.stroke()
    _seg(ctx, (5.4, -1.0), (7.8, 2.6), 1.0, shade(skin, 0.68), outline=False)   # sống mũi
    # râu quai nón: viền hàm, tách khỏi má bằng dải sáng
    _poly(ctx, [(1.0, 6.4), (8.4, 6.2), (7.2, 12.8), (4.0, 13.8), (1.4, 9.4)], BEARD, outline=False)
    cx, cy = 4.6, 5.4
    _seg(ctx, (cx - 2.8, cy - 1.6), (cx + 2.7, cy - 1.8), 2.4, BEARD, outline=False)  # ria
    _mouth(ctx, vis, expr, cx, cy, mc)


def _head(ctx, kit, expr, vis):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    metal = hex2rgb(kit.get("mau_giap", "#8D6E63"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD600"))
    # khăn buộc: nút nhỏ + đuôi ngắn gọn sau gáy (không thò ra xa)
    _seg(ctx, (-8.5, -3.0), (-14.0, -1.0), 3.4, INDIGO)
    _circle(ctx, -8.5, -3.0, 2.2, INDIGO, lw=0.8)
    _face(ctx, skin, expr, vis)
    # nón chóp đồng
    _poly(ctx, [(-12.5, -4.0), (12.5, -4.0), (0.0, -21.0)], mix(metal, BRONZE, 0.5))
    _poly(ctx, [(-3.0, -9.0), (3.0, -9.0), (0.0, -21.0)], shade(metal, 0.7), outline=False)
    _seg(ctx, (-9.0, -6.0), (-2.0, -17.0), 1.2, mix(metal, LIGHT, 0.5), outline=False)
    _seg(ctx, (-12.0, -4.0), (12.0, -4.0), 2.2, trim, outline=False)
    _seg(ctx, (-7.0, -10.0), (7.0, -10.0), 1.4, trim, outline=False)
    _seg(ctx, (-8.5, 1.0), (-3.0, 7.5), 1.8, INDIGO, outline=False)   # dây quai cằm


# ---------------------------------------------------------------- thân người
def _leg(ctx, hip, lg, col, sit):
    if sit:
        k = (hip[0] + 20, hip[1]); f = (hip[0] + 26, hip[1] + 22)
    else:
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
          (0.15, 0.10, 0.07), lw=1)


def _fist(ctx, h, skin):
    _circle(ctx, h[0], h[1], 3.6, skin, lw=1.0)


def _figure(ctx, kit, p, expr, vis, hip, sit=False, weapon=True, legs=True, shield=True, wpn="glaive"):
    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    armor = hex2rgb(kit.get("mau_giap", "#8D6E63"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD600"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = shade(cloth, 0.6)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def arm(a, col):
        e = _pt(sh, a[0], 12); h = _pt(e, a[0] + a[1], 11)   # tay ngắn, khớp khuỷu gọn
        _seg(ctx, sh, e, 6.5, col); _seg(ctx, e, h, 5.5, col)
        return h

    # phía xa: áo choàng đỏ sẫm (bóng về phải), cánh tay xa, vũ khí
    _poly(ctx, [(sh[0] - 3, sh[1] - 2), (sh[0] + 4, sh[1]), (hip[0] - 14, hip[1] + 36),
                (hip[0] - 34, hip[1] + 28)], shade(CAPE, 0.9))
    hB = arm(p["armB"], shade(cloth, 0.78))
    if weapon:
        _weapon(ctx, wpn, hB, p["armB"][0] + p["armB"][1], kit, 0.0, 0.0)
    _fist(ctx, hB, skin)
    if legs:
        _leg(ctx, hip, p["legB"], shade(pants, 0.85), sit)
    # thân: sáng trái, tối phải
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    _poly(ctx, [torso[1], mix(torso[1], torso[0], 0.5), mix(torso[2], torso[3], 0.5), torso[2]],
          shade(cloth, 0.70), outline=False)
    _seg(ctx, mix(torso[0], torso[3], 0.5), mix(torso[0], torso[3], 0.85), 2.0,
         mix(cloth, LIGHT, 0.3), outline=False)
    # giáp đồng
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    _poly(ctx, [vest[1], mix(vest[1], vest[0], 0.5), mix(vest[2], vest[3], 0.5), vest[2]],
          shade(armor, 0.70), outline=False)
    _seg(ctx, mix(vest[0], vest[3], 0.5), mix(vest[1], vest[2], 0.5), 1.4, trim, outline=False)
    # thắt lưng và váy
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3.4, CAPE, outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.92), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] + 15), (hip[0] + 15, hip[1] + 15), 2.0, trim, outline=False)
    if legs:
        _leg(ctx, hip, p["legF"], pants, sit)
    # đầu (lớn hơn để đọc được ở cỡ nhỏ)
    ctx.save(); ctx.translate(head[0], head[1]); ctx.scale(1.05, 1.05)
    _head(ctx, kit, expr, vis)
    ctx.restore()
    # cánh tay gần: khiên hoặc cương
    hF = arm(p["armF"], cloth)
    _fist(ctx, hF, skin)
    if shield:
        _shield(ctx, kit.get("khien", "rattan_round"), hF, kit)
    return hF


# ---------------------------------------------------------------- ngựa
def _horse(ctx, kit, ph, run):
    coat = HORSE
    dark = shade(coat, 0.7)
    s = math.sin(TAU * ph)
    amp = 34 if run else 16
    bob = (5 if run else 1.5) * abs(s)

    def legs(xs, col, offs):
        for x, o in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + o))
            top = (x, -70 - bob); k = _pt(top, a, 36); f = _pt(k, a - (28 if a > 0 else 4), 32)
            _seg(ctx, top, k, 11, col); _seg(ctx, k, f, 8, col)
            _seg(ctx, (f[0] - 4, f[1] + 1), (f[0] + 4, f[1] + 1), 3.2, (0.08, 0.05, 0.03), outline=False)

    legs((-48, 40), dark, (0.5, 0.0))
    ctx.move_to(-70, -92 - bob)
    ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(8); _c(ctx, MANE); ctx.stroke()
    ctx.save(); ctx.translate(-5, -88 - bob); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 70, 0, TAU); ctx.restore()
    _c(ctx, coat); ctx.fill_preserve(); ctx.set_line_width(2.2); _c(ctx, OUTLINE); ctx.stroke()
    _ell(ctx, -8, -100 - bob, 50, 9, mix(coat, LIGHT, 0.22), lw=0)       # ánh sáng trên lưng
    nod = 4 * s if run else 0
    # cổ, đầu ngựa có hàm và mõm
    _poly(ctx, [(40, -100 - bob), (60, -146 - bob + nod), (78, -140 - bob + nod), (62, -86 - bob)], coat, lw=1.6)
    _seg(ctx, (42, -100 - bob), (58, -144 - bob + nod), 4, MANE, outline=False)
    _poly(ctx, [(60, -150 - bob + nod), (84, -150 - bob + nod), (100, -128 - bob + nod),
                (96, -114 - bob + nod), (70, -118 - bob + nod)], coat, lw=1.6)
    _seg(ctx, (68, -152 - bob + nod), (72, -158 - bob + nod), 4, dark, outline=False)  # tai
    _circle(ctx, 88, -134 - bob + nod, 2.0, (0.04, 0.02, 0.02), outline=False)
    legs((-38, 50), coat, (0.0, 0.5))
    trim = hex2rgb(kit.get("mau_vien", "#FFD600"))
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)], CAPE)
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, trim, outline=False)


# ---------------------------------------------------------------- chế độ vẽ
def _full(ctx, kit, anim, ph, expr, vis):
    p = pose(anim, ph, "slash")
    on_foot = anim in ("die", "dead")
    if on_foot:
        _shadow(ctx, 0.0, 95)
    else:
        _shadow(ctx, 0.0, 80, feet=(-48, -38, 40, 50))
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    if on_foot:
        _figure(ctx, kit, p, expr, vis, (0, -50), sit=False, weapon=False)
    else:
        run = anim in ("run", "attack")
        _horse(ctx, kit, ph, run)
        ps = dict(p)
        ps["armF"] = (50, 35) if anim != "attack" else p["armF"]
        ps["armB"] = (55, 40) if anim != "attack" else p["armB"]
        ps["lean"] = 6 if run else 2
        ps["legF"] = (0, 0); ps["legB"] = (0, 0)
        ctx.save(); ctx.translate(-4, -4)
        _figure(ctx, kit, ps, expr, vis, (-4, -98), sit=True, legs=True, wpn="glaive")
        ctx.restore()
    ctx.restore()


def _bust(ctx, kit, expr, vis, ph):
    ctx.save()
    ctx.scale(3.0, 3.0)
    p = pose("idle", ph)
    p["armF"] = (30, 35); p["armB"] = (35, 40); p["bob"] = 0.0
    _figure(ctx, kit, p, expr, vis, (0, -4), sit=True, weapon=False, legs=False, shield=False)
    ctx.restore()


# ---------------------------------------------------------------- điểm vào
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
       view="bust": cận cảnh nửa người, gốc giữa ngực.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    ph = float(ph) % 1.0
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, kit, expr, mouth, ph)
        else:
            _full(ctx, kit, anim, ph, expr, mouth)
    finally:
        ctx.restore()
