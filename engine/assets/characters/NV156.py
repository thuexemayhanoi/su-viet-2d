# -*- coding: utf-8 -*-
"""NV156 – Lương Minh, tướng nhà Minh (1427), cưỡi ngựa, giáp đỏ, cầm kích.
Cắt giấy 2D bằng cairo. Gốc tọa độ view="full" là điểm chạm đất; view="bust" gốc giữa ngực."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

TAU = math.tau
META = {"id": "NV156", "ten": "Lương Minh", "height": 1.0}

_BEARD = (0.12, 0.10, 0.09)
_MOUTH_IN = (0.30, 0.07, 0.06)
_TONGUE = (0.92, 0.50, 0.50)
_TEETH = (0.97, 0.96, 0.92)
_WOOD = (0.42, 0.28, 0.16)
_IRON = (0.70, 0.70, 0.74)
_SHADE_RGB = (0.05, 0.03, 0.02)
EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")
VISEMES = ("X", "A", "E", "I", "O", "U", "F")


def _col(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.4):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _col(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _col(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, pts, w, rgb):
    ctx.set_line_cap(1); ctx.set_line_width(w); _col(ctx, rgb)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _shadeside(ctx, pts, x0, a):
    """Bóng đổ phía phải (ánh sáng từ trên-trái): tô tối phần nằm bên phải x0 trong đa giác."""
    ctx.save()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path(); ctx.clip()
    ctx.rectangle(x0, -400, 400, 800)
    _col(ctx, _SHADE_RGB, a); ctx.fill()
    ctx.restore()


# ---------------------------------------------------------------- khuôn mặt (toạ độ cục bộ, R = 9.5, mặt quay sang phải)
_MOUTH_SPEC = {  # viseme -> (rx, ry)
    "A": (2.2, 2.5), "E": (2.5, 1.4), "I": (2.9, 0.7),
    "O": (1.5, 1.8), "U": (1.2, 1.1), "F": (2.3, 0.9),
}
_CORNER = {"smile": -1.1, "sad": 1.2, "angry": 0.6, "determined": 0.3,
           "fear": 0.0, "shout": 0.0, "neutral": 0.0}
# (đầu trong gần mũi, đầu ngoài, độ dày): dương = xuống
_BROW = {
    "neutral": (0.0, 0.0, 1.2), "angry": (1.6, -0.6, 1.6), "determined": (0.4, 0.2, 1.8),
    "sad": (-1.3, 0.4, 1.2), "shout": (-1.6, -1.6, 1.3), "smile": (-0.5, -0.5, 1.0),
    "fear": (-1.6, -2.0, 1.1),
}


def _mouth(ctx, vis, expr):
    cx, cy = 5.2, 5.0
    c = _CORNER.get(expr, 0.0)
    if vis == "X":  # ngậm: m, b, p – môi khép, có đường môi sáng bên dưới
        _line(ctx, [(cx - 2.4, cy + c * 0.5), (cx, cy + c * 0.3 - 0.2), (cx + 2.4, cy + c * 0.5)], 1.4, _MOUTH_IN)
        _line(ctx, [(cx - 2.2, cy + c * 0.5 + 0.9), (cx + 2.2, cy + c * 0.5 + 0.9)], 0.6, (0.9, 0.6, 0.5))
        return
    rx, ry = _MOUTH_SPEC.get(vis, _MOUTH_SPEC["A"])
    if expr == "shout":
        rx, ry = rx * 1.15, max(ry, 2.0) * 1.35
    if vis == "F":  # răng trên chạm môi dưới
        _ell(ctx, cx, cy + c * 0.3, rx, ry, _MOUTH_IN, lw=1.1)
        _poly(ctx, [(cx - rx * 0.8, cy + c * 0.3 - ry * 0.9), (cx + rx * 0.8, cy + c * 0.3 - ry * 0.9),
                    (cx + rx * 0.8, cy + c * 0.3 - ry * 0.2), (cx - rx * 0.8, cy + c * 0.3 - ry * 0.2)],
              _TEETH, outline=False)
        return
    if vis == "U":  # môi chu ra
        _ell(ctx, cx + 1.0, cy + c * 0.3, rx, ry, _MOUTH_IN, lw=2.0)
        return
    _ell(ctx, cx, cy + c * 0.4, rx, ry, _MOUTH_IN, lw=1.1)
    if ry > 1.2:
        _ell(ctx, cx + 0.4, cy + c * 0.4 + ry * 0.45, rx * 0.6, ry * 0.35, _TONGUE, outline=False)
        _poly(ctx, [(cx - rx * 0.7, cy + c * 0.4 - ry * 0.85), (cx + rx * 0.7, cy + c * 0.4 - ry * 0.85),
                    (cx + rx * 0.7, cy + c * 0.4 - ry * 0.45), (cx - rx * 0.7, cy + c * 0.4 - ry * 0.45)],
              _TEETH, outline=False)


def _face(ctx, kit, expr, vis):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    metal = hex2rgb(kit.get("mau_giap", "#757575"))
    trim = hex2rgb(kit.get("mau_vien", "#212121"))
    # đầu + bóng: vùng tối dưới hàm và bên trái, gò má sáng
    _circle(ctx, 0, 0, 9.5, skin)
    _shadeside(ctx, [(-9.5, -9.5), (9.5, -9.5), (9.5, 9.5), (-9.5, 9.5)], 2.5, 0.12)
    _ell(ctx, -1.6, 1.2, 1.5, 2.0, shade(skin, 0.9), lw=1.0)
    _ell(ctx, 3.0, 2.0, 2.2, 1.2, mix(skin, (1, 1, 1), 0.2), outline=False)
    # râu cằm (bắt đầu dưới miệng, không che môi)
    _poly(ctx, [(-1.2, 7.4), (5.6, 7.2), (4.8, 12.0), (3.8, 18.0), (1.4, 21.0), (-0.2, 15.5), (-1.6, 10.0)], _BEARD)
    _poly(ctx, [(2.4, 3.6), (7.6, 3.2), (7.2, 4.2), (2.9, 4.6)], _BEARD, outline=False)  # ria mép mảnh
    # mắt (to hơn để đọc ở cỡ nhỏ)
    eyes = ((2.4, 0.3), (5.4, 0.5))
    for ex, ey in eyes:
        if expr == "smile":
            ctx.arc(ex, ey + 0.6, 1.2, 1.2 * math.pi, 1.8 * math.pi); ctx.set_line_width(1.1); _col(ctx, OUTLINE); ctx.stroke()
            continue
        if expr == "fear":
            _ell(ctx, ex, ey, 1.6, 1.6, _TEETH, lw=0.9)
            _ell(ctx, ex, ey, 0.7, 0.7, _BEARD, outline=False)
            continue
        ry = 0.7 if expr == "sad" else 1.2
        _ell(ctx, ex, ey, 1.1, ry, _BEARD, outline=False)
        _ell(ctx, ex + 0.35, ey - 0.35, 0.3, 0.3, (1, 1, 1), outline=False)
        lid = {"angry": 1.0, "sad": -0.8, "determined": 0.3}.get(expr, 0.0)
        _line(ctx, [(ex - 1.5, ey - 1.0), (ex + 1.5, ey - 1.0 + lid)], 1.1, OUTLINE)
    # lông mày
    bb, bf, bw = _BROW.get(expr, _BROW["neutral"])
    _line(ctx, [(0.6, -1.9 + bb), (7.0, -1.9 + bf)], bw, _BEARD)
    _mouth(ctx, vis, expr)
    # mũ sắt nhọn (pointed_iron)
    ctx.arc(0, -4.5, 10.5, math.pi, TAU); ctx.close_path(); _col(ctx, metal); ctx.fill_preserve()
    ctx.set_line_width(1.8); _col(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(-10, -4.0), (-11.5, 5.0), (-7, 5.5), (-7, -4.0)], shade(metal, 0.8), lw=1.2)
    _poly(ctx, [(-11, -4.5), (10.5, -4.5), (9.5, -3.2), (-11, -3.2)], shade(metal, 0.85), lw=1.2)
    _seg(ctx, (0, -14.5), (0, -23), 2.2, metal)
    _circle(ctx, 0, -24, 2.2, trim, lw=1.0)
    ctx.arc(0, -4.5, 7.0, -2.4, -1.4); ctx.set_line_width(1.2); _col(ctx, (1, 1, 1), 0.5); ctx.stroke()


# ---------------------------------------------------------------- kích
def _kich(ctx, hand, t_deg, kit, length=125):
    """Kích: cán gỗ, lưỡi sắt có móc. t_deg đo từ phương thẳng xuống, dương = về phía trước."""
    trim = hex2rgb(kit.get("mau_vien", "#212121"))
    a = math.radians(t_deg)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    butt = (hand[0] - d[0] * 40, hand[1] - d[1] * 40)
    tip = (hand[0] + d[0] * length, hand[1] + d[1] * length)
    _seg(ctx, butt, tip, 3.2, _WOOD)
    _poly(ctx, [(tip[0] - n[0] * 2.5, tip[1] - n[1] * 2.5), (tip[0] + d[0] * 24, tip[1] + d[1] * 24),
                (tip[0] + n[0] * 2.5, tip[1] + n[1] * 2.5)], _IRON, lw=1.2)
    _poly(ctx, [(tip[0] - d[0] * 4, tip[1] - d[1] * 4),
                (tip[0] - d[0] * 8 - n[0] * 11, tip[1] - d[1] * 8 - n[1] * 11),
                (tip[0] - d[0] * 16 - n[0] * 7, tip[1] - d[1] * 16 - n[1] * 7),
                (tip[0] - d[0] * 12 - n[0] * 2, tip[1] - d[1] * 12 - n[1] * 2)], _IRON, lw=1.2)
    _seg(ctx, (tip[0] - d[0] * 6, tip[1] - d[1] * 6), (tip[0] + d[0] * 10, tip[1] + d[1] * 10), 1.0, trim, outline=False)


# ---------------------------------------------------------------- ngựa
def _horse(ctx, kit, anim, ph, bob, amp, run):
    coat = (0.36, 0.23, 0.15)
    dark = shade(coat, 0.7)
    cap = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#212121"))
    s = math.sin(TAU * ph)
    # chân xa (tối), gốc chân nằm trong thân
    for x, off in ((-44, 0.25), (-32, 0.75), (34, 0.0), (46, 0.5)):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -80 - bob); k = _pt(top, a, 32); f = _pt(k, a * 0.6 - 8, 28)
        _seg(ctx, top, k, 9, dark); _seg(ctx, k, f, 7, dark)
        _seg(ctx, (f[0] - 2, f[1]), (f[0] + 4, f[1] + 1), 4, (0.1, 0.07, 0.05), outline=False)
    # đuôi
    ctx.move_to(-66, -100 - bob)
    ctx.curve_to(-96, -90, -100, -52 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7); _col(ctx, (0.1, 0.07, 0.05)); ctx.stroke()
    # thân: lớn hơn, bụng tối dưới để đổ khối
    _ell(ctx, -4, -96 - bob, 66, 30, coat)
    _ell(ctx, -6, -84 - bob, 56, 10, dark, outline=False)
    _ell(ctx, -14, -110 - bob, 38, 8, mix(coat, (1, 1, 1), 0.14), outline=False)
    # cổ và đầu liền thân
    nod = 4 * s if run else 0
    _poly(ctx, [(34, -112 - bob), (60, -150 - bob + nod), (80, -144 - bob + nod), (60, -92 - bob)], coat)
    _poly(ctx, [(60, -154 - bob + nod), (98, -132 - bob + nod), (96, -118 - bob + nod), (64, -132 - bob + nod)], coat)
    _seg(ctx, (60, -150 - bob + nod), (36, -106 - bob), 6, (0.1, 0.07, 0.05), outline=False)
    _ell(ctx, 76, -141 - bob + nod, 1.6, 1.6, (0, 0, 0), outline=False)
    # chân gần
    for x, off in ((-38, 0.0), (50, 0.5)):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -80 - bob); k = _pt(top, a, 32); f = _pt(k, a * 0.6 - 8, 28)
        _seg(ctx, top, k, 9, coat); _seg(ctx, k, f, 7, coat)
    # áo yên đỏ và viền
    _poly(ctx, [(-32, -116 - bob), (28, -116 - bob), (26, -92 - bob), (-28, -92 - bob)], cap, lw=1.4)
    _seg(ctx, (-28, -94 - bob), (26, -94 - bob), 2.5, trim, outline=False)


# ---------------------------------------------------------------- tướng cưỡi
def _rider(ctx, kit, anim, ph, bob, lean, thrust, expr, vis):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#757575"))
    trim = hex2rgb(kit.get("mau_vien", "#212121"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    pants = shade(cloth, 0.6)
    H = (-2, -118 - bob)
    S = (H[0] + 30 * math.sin(lean), H[1] - 30 * math.cos(lean))
    Hd = (S[0] + 2, S[1] - 12)
    e = _pt(S, 200, 14)
    hand_b = _pt(e, 190, 14)
    _seg(ctx, S, e, 7, shade(cloth, 0.8)); _seg(ctx, e, hand_b, 6, shade(cloth, 0.8))
    _circle(ctx, hand_b[0], hand_b[1], 3, skin, lw=1.0)
    knee = (H[0] + 22, H[1] + 8); foot = (H[0] + 26, H[1] + 26)
    _seg(ctx, H, knee, 10, pants); _seg(ctx, knee, foot, 8, pants)
    n = (math.cos(lean), math.sin(lean))
    torso = [(H[0] - 11 * n[0], H[1] - 11 * n[1]), (H[0] + 11 * n[0], H[1] + 11 * n[1]),
             (S[0] + 10 * n[0], S[1] + 10 * n[1]), (S[0] - 10 * n[0], S[1] - 10 * n[1])]
    _poly(ctx, torso, cloth)
    chest = [(H[0] - 9 * n[0] - 2, H[1] - 6), (H[0] + 9 * n[0] + 1, H[1] - 6),
             (S[0] + 9 * n[0], S[1] + 9 * n[1]), (S[0] - 9 * n[0], S[1] - 9 * n[1])]
    _poly(ctx, chest, armor, lw=1.5)
    for i in range(1, 4):
        t = i / 4.0
        a1 = mix(chest[0], chest[3], t); a2 = mix(chest[1], chest[2], t)
        _seg(ctx, a1, a2, 1.0, shade(armor, 0.65), outline=False)
    _shadeside(ctx, torso, (H[0] + S[0]) / 2 + 2, 0.24)
    _poly(ctx, [(H[0] - 13, H[1] - 2), (H[0] + 13, H[1] - 2), (H[0] + 14, H[1] + 14), (H[0] - 14, H[1] + 10)],
          shade(cloth, 0.95), lw=1.4)
    _seg(ctx, (H[0] - 13, H[1] - 1), (H[0] + 13, H[1] - 1), 2.5, trim, outline=False)
    ctx.save(); ctx.translate(*Hd); _face(ctx, kit, expr, vis); ctx.restore()
    # tay cầm kích: quán tính nhẹ theo nhịp
    t_kich = thrust if anim == "attack" else 118
    a1 = 58 + (thrust - 28) * 0.6 if anim == "attack" else 52
    el = _pt(S, a1, 15)
    hand = _pt(el, a1 + 14, 15)
    _seg(ctx, S, el, 8, cloth); _seg(ctx, el, hand, 7, cloth)
    _seg(ctx, el, _pt(el, a1 + 4, 15), 8, shade(cloth, 1.0), outline=False)
    _circle(ctx, hand[0], hand[1], 3.2, skin, lw=1.0)
    _kich(ctx, hand, t_kich, kit)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, vis):
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    if anim == "walk":
        amp, bob = 16, 2.0 * abs(s)
    elif anim == "run":
        amp, bob = 34, 6.0 * abs(s)
    elif anim == "attack":
        amp, bob = 12, 3.0 * abs(s)
    else:
        amp, bob = 0, 0.8 * s
    lean = math.radians(10 if run else 3)
    thrust = 28.0
    if anim == "attack":
        k = math.sin(math.pi * min(1.0, ph / 0.55)) if ph < 0.55 else 0.0
        thrust = 28 + 40 * k
        lean = math.radians(3 + 10 * k)
    dying = anim in ("die", "dead")
    ctx.save(); ctx.translate(12, 0); ctx.scale(130, 10); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _col(ctx, _SHADE_RGB, 0.28); ctx.fill()
    if dying:
        f = 1.0 if anim == "dead" else min(1.0, ph * 1.3)
        ctx.translate(-30, 0); ctx.rotate(math.radians(-95 * f))
        bob = 0.0
    _horse(ctx, kit, anim, ph if not dying else 0.0, bob, amp, run)
    _rider(ctx, kit, anim, ph, bob, lean, thrust, expr, vis)


def _bust(ctx, kit, expr, vis):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#757575"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    _line(ctx, [(44, 46), (34, -60)], 6.5, OUTLINE)
    _line(ctx, [(44, 46), (34, -60)], 4.0, _WOOD)
    _poly(ctx, [(34, -66), (27, -48), (36, -48)], _IRON, lw=1.5)
    body = [(-40, -4), (40, -4), (44, 40), (-44, 40)]
    _poly(ctx, body, cloth)
    chest = [(-30, -4), (30, -4), (33, 30), (-33, 30)]
    _poly(ctx, chest, armor, lw=2.0)
    for i in range(1, 5):
        y = -4 + i * 6.5
        _line(ctx, [(-31 + i * 0.6, y), (31 - i * 0.6, y)], 1.0, shade(armor, 0.65))
    _poly(ctx, [(-12, -14), (12, -14), (14, -4), (-14, -4)], cloth, lw=1.6)
    _poly(ctx, [(-8, -22), (8, -22), (10, -10), (-10, -10)], shade(skin, 0.88), lw=1.4)
    _shadeside(ctx, body, 6, 0.2)
    _shadeside(ctx, chest, 4, 0.15)
    ctx.save()
    ctx.translate(0, -38); ctx.scale(2.5, 2.5)
    _face(ctx, kit, expr, vis)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất; view="bust": cận cảnh, gốc giữa ngực.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    if expr not in EXPRS:
        expr = "neutral"
    vis = mouth if mouth in VISEMES else "X"
    ph = float(ph) % 1.0 if anim not in ("die", "dead") else min(1.0, max(0.0, float(ph)))
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, vis)
    else:
        _full(ctx, kit, anim, ph, expr, vis)
    ctx.restore()
