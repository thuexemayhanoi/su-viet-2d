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

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → vẽ không cầm vũ khí

TAU = math.tau
META = {"id": "NV159", "ten": "Phương Chính", "height": 1.0,
        "mau": "#943126", "phe": "Minh", "thoi_ky": "năm 1424"}

_DARK = (0.12, 0.08, 0.06)
_HAIR = (0.12, 0.10, 0.09)
_LIP = (0.50, 0.24, 0.20)
_MOUTH_IN = (0.22, 0.06, 0.05)
_WHITE = (0.97, 0.95, 0.92)
_CHEEK = (0.86, 0.42, 0.36)
_SHADOW_FACE = (0.50, 0.32, 0.22)
_LID = (0.14, 0.08, 0.06)

# khẩu hình: (rộng, cao, kiểu). Kích thước lớn để đọc ở cỡ nhỏ; O và U tách hẳn về hình dạng.
_VIS = {
    "X": (4.0, 0.9, "line"),
    "A": (4.2, 5.2, "open"),
    "E": (5.2, 3.2, "open"),
    "I": (5.0, 1.8, "open"),
    "O": (3.0, 3.6, "round"),
    "U": (2.0, 2.2, "pout"),
    "F": (3.8, 2.0, "teeth"),
    "T": (3.4, 2.4, "teeth"),
    "S": (4.2, 1.6, "teeth"),
    "K": (3.0, 2.8, "open"),
}
_CORNER = {"smile": 2.0, "sad": -2.0, "angry": -1.2, "fear": -0.4,
           "determined": -0.4, "shout": 0.0, "neutral": 0.0}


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
    """Lông mày dày 2.4; trong (trái) và đuôi (phải) lệch theo cảm xúc."""
    x0, x1 = hx + 1.2, hx + 8.4
    if expr == "angry":
        y0, y1 = hy - 3.4, hy - 6.0      # trong sụp xuống
    elif expr == "sad":
        y0, y1 = hy - 6.2, hy - 3.0      # trong nhướn lên
    elif expr == "fear":
        y0, y1 = hy - 6.8, hy - 6.4      # cả hai nhướn cao
    elif expr in ("determined", "shout"):
        y0, y1 = hy - 4.2, hy - 4.8
    else:
        y0, y1 = hy - 4.2, hy - 4.2
    mid = (x0 + x1) / 2
    _stroke(ctx, [(x0, y0), (mid, min(y0, y1) - 0.9), (x1, min(y0, y1) - 0.2), (x1, y1)], 2.4, _DARK, curve=True)


def _eye(ctx, x, y, expr, big=1.0):
    """Mắt lớn: lòng trắng rõ, lòng đen đậm, điểm sáng, mí và đuôi mắt đậm."""
    r = 2.3 * big
    if expr == "smile":
        _stroke(ctx, [(x - 2.6, y + 0.6), (x - 1.2, y - 2.4), (x + 1.2, y - 2.4), (x + 2.6, y + 0.6)], 1.8, _DARK, curve=True)
        return
    ry = r * 0.9
    if expr in ("angry", "determined", "shout"):
        ry = r * 0.62
    elif expr == "sad":
        ry = r * 0.75
    elif expr == "fear":
        ry = r * 1.25
    _ell(ctx, x, y, r * 1.25, ry, _WHITE, outline=_DARK, lw=0.5)
    _ell(ctx, x + 0.4, y + (0.5 if expr == "sad" else 0.0), r * 0.62, r * 0.66, _DARK)
    _ell(ctx, x + 1.1, y - 0.6, 0.55, 0.55, _WHITE)
    # mí trên đậm
    if expr in ("angry", "determined", "shout"):
        _stroke(ctx, [(x - 2.8, y - 0.8), (x + 2.6, y - 2.4)], 1.9, _LID)
    elif expr == "sad":
        _stroke(ctx, [(x - 2.6, y - 0.4), (x + 2.4, y - 2.2)], 1.7, _LID)
    else:
        _stroke(ctx, [(x - 2.6, y - 1.4), (x + 2.6, y - 1.6)], 1.5, _LID)


def _mouth(ctx, hx, hy, vis, expr):
    mx, my = hx + 3.6, hy + 5.0
    w, h, kind = _VIS.get(vis, _VIS["X"])
    c = _CORNER.get(expr, 0.0)
    if vis == "X" and expr == "shout":
        w, h, kind = 3.4, 4.4, "round"
    elif vis == "X" and expr == "fear":
        w, h, kind = 2.4, 3.0, "round"
    elif expr == "shout":
        h *= 1.2
    if kind == "line":
        _stroke(ctx, [(mx - w / 2, my - c), (mx - w / 4, my + 0.8 * c), (mx + w / 4, my + 0.8 * c), (mx + w / 2, my - c)],
                1.6, _LIP, curve=True)
        if abs(c) > 0.3:
            _stroke(ctx, [(mx + w / 2, my - c), (mx + w / 2 + 1.2, my - c - 1.0 * c)], 1.0, _LIP)
        return
    if kind == "pout":
        # môi chu ra, hình tròn hẹp
        _ell(ctx, mx, my, w / 2 + 0.6, h / 2 + 0.6, _LIP)
        _ell(ctx, mx, my, w / 2 - 0.2, h / 2 - 0.3, _MOUTH_IN)
        return
    cy = my - 0.4 * c
    ctx.save()
    ctx.translate(mx, cy)
    ctx.scale(w / 2, h / 2)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgb(*_MOUTH_IN)
    ctx.fill_preserve()
    ctx.set_line_width(1.0)
    ctx.set_source_rgb(*_LIP)
    ctx.stroke()
    if kind == "teeth":
        ctx.set_source_rgb(0.96, 0.95, 0.90)
        ctx.rectangle(mx - w / 2 + 0.4, cy - h / 2 + 0.2, w - 0.8, 1.0)
        ctx.fill()
        if vis == "T":
            _ell(ctx, mx + 0.4, cy - h / 2 + 1.4, 0.9, 0.55, (0.72, 0.36, 0.34))


def _face(ctx, hx, hy, skin, expr, vis, beard=False):
    """Mặt trong đơn vị rig (đầu bán kính 9.5 tại (hx, hy)), quay sang phải.
    Ánh sáng từ trên trái: highlight trán/má trái, mặt tối và bóng hàm bên phải."""
    dark = mix(skin, _SHADOW_FACE, 0.5)
    # mặt tối phía phải, đậm hơn để đổ khối
    _ell(ctx, hx + 6.0, hy + 1.0, 3.6, 7.8, shade(skin, 0.70))
    # terminator: đường tối rõ hơn dọc má phải
    _ell(ctx, hx + 8.2, hy + 2.0, 1.2, 5.0, shade(skin, 0.58))
    # highlight trán và gò má trái
    _ell(ctx, hx - 1.2, hy - 5.2, 3.2, 1.6, mix(skin, (1, 1, 1), 0.25))
    _ell(ctx, hx - 3.2, hy + 0.5, 1.3, 2.4, mix(skin, (1, 1, 1), 0.16))
    # tai
    _circle(ctx, hx - 1.5, hy + 1.2, 2.2, shade(skin, 0.9), lw=0.7)
    # sống mũi, cánh mũi, đáy mũi
    _poly(ctx, [(hx + 6.6, hy - 1.6), (hx + 10.0, hy + 2.2), (hx + 7.4, hy + 3.2)], shade(skin, 0.88), outline=False)
    _seg(ctx, (hx + 6.6, hy - 1.6), (hx + 10.0, hy + 2.2), 0.7, shade(skin, 0.66), outline=False)
    _seg(ctx, (hx + 6.0, hy + 3.4), (hx + 8.4, hy + 3.6), 0.9, dark, outline=False)
    # má hồng khi vui, quát, quyết
    if expr in ("smile", "shout", "determined"):
        _ell(ctx, hx + 2.4, hy + 2.8, 2.0, 1.2, mix(skin, _CHEEK, 0.5))
    # nếp mũi-miệng (đậm khi buồn/giận)
    nl = 1.2 if expr in ("sad", "angry") else 0.6
    _seg(ctx, (hx + 7.6, hy + 3.4), (hx + 6.0, hy + 7.0), nl, dark, outline=False)
    _brow(ctx, hx, hy, expr)
    _eye(ctx, hx + 4.6, hy - 1.2, expr)
    _eye(ctx, hx + 0.6, hy - 1.0, expr, big=0.85)
    if beard:
        # râu cằm: nằm dưới miệng, không che khẩu hình
        _poly(ctx, [(hx + 2.0, hy + 7.2), (hx + 7.6, hy + 6.8), (hx + 6.8, hy + 11.8),
                    (hx + 4.2, hy + 13.2), (hx + 1.8, hy + 9.6)], _HAIR, outline=False)
        _seg(ctx, (hx + 5.4, hy + 6.6), (hx + 9.2, hy + 6.8), 1.6, _HAIR, outline=False)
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
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.32)
    ctx.fill()


def _full(ctx, kit, anim, ph, expr, vis):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    if anim in ("die", "dead"):
        _shadow(ctx, 55)
        p = pose(anim, ph, "slash")
        draw_human(ctx, kit, ("sword_shield" if _ARMED[0] else "civilian"), anim, ph, 1.0, beard=True)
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
    _face(ctx, hx, hy, skin, expr, vis, beard=True)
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
    # tay áo và thân áo
    _seg(ctx, (-14, -4), (-17, 8), 6, shade(cloth, 0.85), outline=False)
    _seg(ctx, (14, -4), (17, 8), 6, shade(cloth, 0.68), outline=False)
    _poly(ctx, [(-17, 14), (17, 14), (19, -2), (14, -9), (-14, -9), (-19, -2)], cloth, lw=0.8)
    _poly(ctx, [(5, -8), (17, -2), (17, 14), (5, 14)], shade(cloth, 0.70), outline=False)
    # cổ áo tròn để tách đầu khỏi thân
    _poly(ctx, [(-6, -10), (6, -10), (4, -5), (-4, -5)], shade(cloth, 0.62), outline=False)
    # giáp ngực
    _poly(ctx, [(-13, -9), (13, -9), (14, 14), (-14, 14)], armor, lw=0.8)
    for y in (-3, 3, 9):
        _seg(ctx, (-13, y), (13, y), 0.6, shade(armor, 0.7), outline=False)
    _seg(ctx, (-14, 13), (14, 13), 1.2, trim, outline=False)
    _circle(ctx, -15, -8, 5, mix(armor, (1, 1, 1), 0.15), lw=0.8)
    _circle(ctx, 15, -8, 5, shade(armor, 0.7), lw=0.8)
    # cổ
    _poly(ctx, [(-5, -14), (5, -14), (6, -8), (-6, -8)], shade(skin, 0.95), lw=0.6)
    _poly(ctx, [(0, -14), (5, -14), (6, -8), (2, -8)], shade(skin, 0.70), outline=False)
    # bóng sáng bên trái giáp, bóng tối bên phải giáp
    _poly(ctx, [(-14, -9), (-7, -10), (-9, 6), (-14, 6)], mix(armor, (1, 1, 1), 0.30), outline=False)
    _poly(ctx, [(10, -9), (14, -9), (14, 14), (10, 14)], shade(armor, 0.55), outline=False)
    # đầu, mặt, mũ
    _circle(ctx, 0, -22, 9.5, skin, lw=0.8)
    _face(ctx, 0, -22, skin, expr, vis, beard=True)
    _helmet(ctx, kit.get("mu", "pointed_iron"), 0, -22, kit)


def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Phương Chính. view: 'full' hoặc 'bust'; expr: neutral/smile/sad/angry/fear/determined/shout;
    mouth: một trong X, A, E, I, O, U, F, T, S, K."""
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
