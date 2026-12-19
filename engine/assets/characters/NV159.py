# -*- coding: utf-8 -*-
"""NV159 - Phương Chính (tướng Minh, năm 1424). Vẽ cutout bằng cairo.

view="full": cưỡi ngựa (hoặc ngã ngựa khi die/dead), gốc tại điểm chạm đất, mặt sang phải.
view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
Nguồn sáng: phía trên bên trái. Mặt tối đổ về phải, bóng đổ rơi về phải.
Khẩu hình: X (ngậm: m, b, p), A, E, I, O, U, F (ph, v), T (t, đ, n, l, d), S (s, x, ch, tr), K (k, kh, g, ng).
"""
import math
from engine.rig import (_seg, _poly, _circle, hex2rgb, shade, mix,
                        pose, draw_human, draw_horse, _helmet)

TAU = math.tau
META = {"id": "NV159", "ten": "Phương Chính", "height": 1.0,
        "mau": "#943126", "phe": "Minh", "thoi_ky": "năm 1424"}

_DARK = (0.12, 0.08, 0.06)
_HAIR = (0.12, 0.10, 0.09)
_LIP = (0.50, 0.24, 0.20)
_MOUTH_IN = (0.22, 0.06, 0.05)
_WHITE = (0.97, 0.95, 0.92)
_CHEEK = (0.86, 0.42, 0.36)
_SHADOW_FACE = (0.55, 0.36, 0.25)
_LID = (0.18, 0.11, 0.08)

# khẩu hình: (rộng, cao, kiểu). Kích thước lớn hơn để đọc ở cỡ nhỏ.
_VIS = {
    "X": (3.6, 0.9, "line"),
    "A": (3.4, 4.4, "open"),
    "E": (4.6, 3.0, "open"),
    "I": (4.4, 1.5, "open"),
    "O": (2.4, 3.0, "round"),
    "U": (1.8, 1.8, "round"),
    "F": (3.4, 1.8, "teeth"),
    "T": (3.0, 2.2, "teeth"),
    "S": (3.8, 1.3, "teeth"),
    "K": (2.6, 2.4, "open"),
}
_CORNER = {"smile": 1.1, "sad": -1.1, "angry": -0.5, "fear": -0.2,
           "determined": -0.2, "shout": 0.0, "neutral": 0.0}


def _ell(ctx, x, y, rx, ry, rgb, outline=None, lw=0.6):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.2), max(ry, 0.2))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgb(*rgb)
    if outline is None:
        ctx.fill()
    else:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgb(*outline)
        ctx.stroke()


def _stroke(ctx, pts, w, rgb, curve=False):
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    ctx.set_source_rgb(*rgb)
    ctx.move_to(*pts[0])
    if curve:
        ctx.curve_to(*pts[1], *pts[2], *pts[3])
    else:
        ctx.line_to(*pts[1])
    ctx.stroke()


def _brow(ctx, hx, hy, expr):
    """Lông mày dày; góc nghiêng thể hiện cảm xúc (bên trái = trong, bên phải = đuôi)."""
    x0, x1 = hx + 1.6, hx + 8.0
    if expr == "angry":
        y0, y1 = hy - 4.6, hy - 2.2
    elif expr == "sad":
        y0, y1 = hy - 2.0, hy - 5.0
    elif expr == "fear":
        y0, y1 = hy - 5.8, hy - 5.8
    elif expr in ("determined", "shout"):
        y0, y1 = hy - 4.0, hy - 3.2
    else:
        y0, y1 = hy - 3.6, hy - 3.6
    _stroke(ctx, [(x0, y0), ((x0 + x1) / 2, min(y0, y1) - 0.8), (x1, min(y0, y1) - 0.2), (x1, y1)], 1.9, _DARK, curve=True)


def _eye(ctx, x, y, expr, big=1.0):
    """Mắt: lòng trắng nhỏ, lòng đen đậm, mí trên dày, điểm sáng để đọc được."""
    r = 1.8 * big
    if expr == "smile":
        _stroke(ctx, [(x - 2.2, y + 0.4), (x - 1.0, y - 1.9), (x + 1.0, y - 1.9), (x + 2.2, y + 0.4)], 1.5, _DARK, curve=True)
        return
    ry = r * 0.85
    if expr in ("angry", "determined", "shout"):
        ry = r * 0.6
    elif expr == "sad":
        ry = r * 0.8
    elif expr == "fear":
        ry = r * 1.2
    _ell(ctx, x, y, r * 1.2, ry, _WHITE)
    _ell(ctx, x + 0.3, y + (0.3 if expr == "sad" else 0.0), r * 0.6, r * 0.62, _DARK)
    _ell(ctx, x + 0.9, y - 0.5, 0.45, 0.45, _WHITE)
    # mí trên: đậm, nghiêng theo cảm xúc
    if expr in ("angry", "determined", "shout"):
        _stroke(ctx, [(x - 2.4, y - 1.0), (x + 2.2, y - 2.0)], 1.5, _LID)
    elif expr == "sad":
        _stroke(ctx, [(x - 2.2, y - 0.6), (x + 2.0, y - 1.8)], 1.4, _LID)
    else:
        _stroke(ctx, [(x - 2.2, y - 1.2), (x + 2.2, y - 1.4)], 1.2, _LID)


def _mouth(ctx, hx, hy, vis, expr):
    # miệng đặt trong khuôn mặt, cách mép hàm phải ~3 đơn vị
    mx, my = hx + 3.6, hy + 5.0
    w, h, kind = _VIS.get(vis, _VIS["X"])
    c = _CORNER.get(expr, 0.0)
    if vis == "X" and expr == "shout":
        w, h, kind = 3.2, 4.0, "round"
    elif vis == "X" and expr == "fear":
        w, h, kind = 2.2, 2.8, "round"
    elif expr == "shout":
        h *= 1.25
    if kind == "line":
        _stroke(ctx, [(mx - w / 2, my - c), (mx - w / 4, my + 0.6 * c), (mx + w / 4, my + 0.6 * c), (mx + w / 2, my - c)],
                1.3, _LIP, curve=True)
        if abs(c) > 0.3:
            _stroke(ctx, [(mx + w / 2, my - c), (mx + w / 2 + 1.0, my - c - 0.8 * c)], 0.9, _LIP)
        return
    cy = my - 0.3 * c
    ctx.save()
    ctx.translate(mx, cy)
    ctx.scale(w / 2, h / 2)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgb(*_MOUTH_IN)
    ctx.fill_preserve()
    ctx.set_line_width(0.8)
    ctx.set_source_rgb(*_LIP)
    ctx.stroke()
    if kind == "teeth":
        ctx.set_source_rgb(0.96, 0.95, 0.90)
        ctx.rectangle(mx - w / 2 + 0.3, cy - h / 2 + 0.1, w - 0.6, 0.9)
        ctx.fill()
        if vis == "T":
            _ell(ctx, mx + 0.4, cy - h / 2 + 1.3, 0.9, 0.55, (0.72, 0.36, 0.34))


def _face(ctx, hx, hy, skin, expr, vis, beard=False):
    """Mặt trong đơn vị rig (đầu bán kính 9.5 tại (hx, hy)), quay sang phải.
    Ánh sáng từ trên trái: highlight ở trán/má trái, bóng ở má phải."""
    dark = mix(skin, _SHADOW_FACE, 0.5)
    # mặt tối phía phải
    _ell(ctx, hx + 6.2, hy + 1.0, 3.2, 7.6, shade(skin, 0.80))
    # highlight trán và sống mũi
    _ell(ctx, hx - 1.2, hy - 5.0, 3.0, 1.6, mix(skin, (1, 1, 1), 0.22))
    _ell(ctx, hx - 3.0, hy + 0.5, 1.2, 2.2, mix(skin, (1, 1, 1), 0.15))
    # tai
    _circle(ctx, hx - 1.5, hy + 1.2, 2.2, shade(skin, 0.9), lw=0.7)
    # sống mũi, cánh mũi và đáy mũi
    _poly(ctx, [(hx + 6.8, hy - 1.4), (hx + 9.8, hy + 2.2), (hx + 7.4, hy + 3.0)], shade(skin, 0.9), outline=False)
    _seg(ctx, (hx + 6.8, hy - 1.4), (hx + 9.8, hy + 2.2), 0.7, shade(skin, 0.7), outline=False)
    _seg(ctx, (hx + 6.0, hy + 3.2), (hx + 8.2, hy + 3.4), 0.8, dark, outline=False)
    # cằm và đường hàm để nhận diện khuôn mặt
    _seg(ctx, (hx + 5.0, hy + 9.0), (hx + 2.0, hy + 8.2), 0.6, shade(skin, 0.7), outline=False)
    # má hồng khi vui, quát, quyết
    if expr in ("smile", "shout", "determined"):
        _ell(ctx, hx + 2.6, hy + 2.8, 1.8, 1.1, mix(skin, _CHEEK, 0.45))
    # nếp mũi-miệng
    nl = 0.9 if expr in ("sad", "angry") else 0.5
    _seg(ctx, (hx + 7.4, hy + 3.4), (hx + 6.0, hy + 6.8), nl, dark, outline=False)
    _brow(ctx, hx, hy, expr)
    _eye(ctx, hx + 4.8, hy - 1.2, expr)
    _eye(ctx, hx + 0.8, hy - 1.0, expr, big=0.8)
    if beard:
        # râu bám cằm, nằm trong đường hàm
        _poly(ctx, [(hx + 2.0, hy + 5.0), (hx + 7.4, hy + 4.6), (hx + 6.6, hy + 10.5),
                    (hx + 4.2, hy + 11.8), (hx + 2.0, hy + 8.0)], _HAIR, outline=False)
        _seg(ctx, (hx + 6.0, hy + 3.6), (hx + 9.4, hy + 3.8), 1.4, _HAIR, outline=False)
    _mouth(ctx, hx, hy, vis, expr)


def _head_local(hip, lean):
    """Đầu cách vai 42 đơn vị theo góc nghiêng, khớp _pt của rig."""
    l = math.radians(lean)
    return (hip[0] - 42 * math.sin(l), hip[1] - 42 * math.cos(l))


def _shadow(ctx, rx):
    ctx.save()
    ctx.translate(8, 0)
    ctx.scale(rx, 7)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.28)
    ctx.fill()


def _full(ctx, kit, anim, ph, expr, vis):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    if anim in ("die", "dead"):
        _shadow(ctx, 55)
        p = pose(anim, ph, "slash")
        draw_human(ctx, kit, "sword_shield", anim, ph, 1.0, beard=True)
        hip = (0, -50 - p["bob"])
        hx, hy = _head_local(hip, p["lean"])
        ctx.save()
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
        _circle(ctx, hx, hy, 9.6, skin, outline=False)
        _face(ctx, hx, hy, skin, "fear" if anim == "die" else "sad", vis, beard=True)
        _helmet(ctx, kit.get("mu", "pointed_iron"), hx, hy, kit)
        ctx.restore()
        return
    _shadow(ctx, 120)
    run = anim in ("run", "attack")
    hb = (6 if run else 2) * abs(math.sin(TAU * ph))
    horse_anim = anim if anim in ("idle", "walk", "run", "attack") else "idle"
    ra = "attack" if anim == "attack" else "idle"
    kit_h = dict(kit)
    kit_h["mau_co"] = META["mau"]
    draw_horse(ctx, kit_h, horse_anim, ph, rider_unit="sword_shield")
    p = pose(ra, ph, "slash")
    hx, hy = _head_local((0, -28), p["lean"])
    ctx.save()
    ctx.translate(-4, -70 - hb)
    _circle(ctx, hx, hy, 9.6, skin, outline=False)
    _face(ctx, hx, hy, skin, expr, vis, beard=False)
    _helmet(ctx, kit.get("mu", "pointed_iron"), hx, hy, kit)
    ctx.restore()


def _bust(ctx, kit, expr, vis):
    """Cận cảnh nửa người. Đơn vị rig nhân S = 2.8, gốc tại giữa ngực."""
    S = 2.8
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#757575"))
    trim = hex2rgb(kit.get("mau_vien", "#212121"))
    ctx.scale(S, S)
    _seg(ctx, (-14, -4), (-17, 8), 6, shade(cloth, 0.85), outline=False)
    _seg(ctx, (14, -4), (17, 8), 6, shade(cloth, 0.7), outline=False)
    _poly(ctx, [(-17, 14), (17, 14), (19, -2), (14, -9), (-14, -9), (-19, -2)], cloth, lw=0.8)
    _poly(ctx, [(5, -8), (17, -2), (17, 14), (5, 14)], shade(cloth, 0.72), outline=False)
    _poly(ctx, [(-13, -9), (13, -9), (14, 14), (-14, 14)], armor, lw=0.8)
    for y in (-3, 3, 9):
        _seg(ctx, (-13, y), (13, y), 0.6, shade(armor, 0.7), outline=False)
    _seg(ctx, (-14, 13), (14, 13), 1.2, trim, outline=False)
    _circle(ctx, -15, -8, 5, mix(armor, (1, 1, 1), 0.15), lw=0.8)
    _circle(ctx, 15, -8, 5, shade(armor, 0.75), lw=0.8)
    _poly(ctx, [(-5, -14), (5, -14), (6, -8), (-6, -8)], shade(skin, 0.95), lw=0.6)
    _poly(ctx, [(0, -14), (5, -14), (6, -8), (2, -8)], shade(skin, 0.75), outline=False)
    _poly(ctx, [(-14, -9), (-7, -10), (-9, 6), (-14, 6)], mix(armor, (1, 1, 1), 0.28), outline=False)
    _poly(ctx, [(10, -9), (14, -9), (14, 14), (10, 14)], shade(armor, 0.6), outline=False)
    _circle(ctx, 0, -22, 9.5, skin, lw=0.8)
    _face(ctx, 0, -22, skin, expr, vis, beard=False)
    _helmet(ctx, kit.get("mu", "pointed_iron"), 0, -22, kit)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Phương Chính. view: 'full' hoặc 'bust'; expr: neutral/smile/sad/angry/fear/determined/shout;
    mouth: một trong X, A, E, I, O, U, F, T, S, K."""
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
