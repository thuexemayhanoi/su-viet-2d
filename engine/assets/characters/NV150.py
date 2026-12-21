# -*- coding: utf-8 -*-
"""NV150 - Trần Lựu, tướng Lam Sơn nhử địch ở Chi Lăng (1427).
Cutout 2D bằng cairo. Quân phục K22 (lục đậm, mũ đồng, khiên mây, đao).
Gốc tọa độ: view full ở chân người/ngựa; view bust ở giữa ngực.
Ánh sáng: một nguồn từ trên-trái; mặt tối ở bên phải và dưới cằm."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        draw_human, draw_horse, pose, _helmet)

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → vẽ không cầm vũ khí

META = {"id": "NV150", "ten": "Trần Lựu", "height": 1.0}

TAU = math.tau
_BROW = (0.10, 0.07, 0.05)
_TEETH = (0.97, 0.95, 0.90)
_LIGHT = (1.0, 0.97, 0.90)
_MOUTH_DARK = (0.16, 0.05, 0.05)

# (dy lông mày trong, dy lông mày ngoài, độ mở mắt, độ dày lông mày, dy khóe miệng)
_EXPR = {
    "neutral":    (0.0, 0.0, 1.3, 1.3, 0.0),
    "angry":      (2.8, -2.2, 0.7, 2.6, 0.6),
    "determined": (1.2, -0.8, 0.9, 2.2, 0.0),
    "sad":        (-2.4, 1.0, 1.0, 1.3, 1.4),
    "shout":      (-1.8, -1.8, 2.0, 2.0, 0.0),
    "smile":      (-0.6, -0.6, 0.6, 1.3, -1.2),
    "fear":       (-3.0, -2.4, 2.2, 1.3, 0.0),
}

# Khẩu hình: (rx, ry, dịch x) cho nguyên âm
_VISEME = {
    "A": (3.0, 3.6, 0.0),
    "E": (3.8, 2.2, 0.0),
    "I": (4.0, 1.3, 0.0),
    "O": (2.5, 2.8, 0.0),
    "U": (1.9, 1.9, 1.4),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _ell(ctx, x, y, rx, ry, rgb, stroke=None, lw=0.6):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if stroke is not None:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, stroke)
        ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, rx, a=0.30):
    """Bóng đổ dưới chân: nguồn sáng trên-trái nên bóng lệch nhẹ sang phải."""
    ctx.save()
    ctx.translate(4, 0)
    ctx.scale(1.0, 0.16)
    ctx.arc(0, 0, rx, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, a)
    ctx.fill()


def _blink_factor(ph):
    """Chớp mắt ngắn trong khoảng 0.62-0.67 của chu kỳ; còn lại mở đầy đủ."""
    f = ph % 1.0
    if 0.62 < f < 0.67:
        return 0.12
    return 1.0


def _face(ctx, hx, hy, expr="neutral", mouth="X", beard=True, skin=(0.69, 0.48, 0.31), blink=1.0):
    """Mặt tướng, tọa độ cục bộ quanh (hx, hy). Lông mày hạ thấp để không bị vành mũ che."""
    idi, odo, lid, th, mouth_dy = _EXPR.get(expr, _EXPR["neutral"])
    ex, ey = hx + 4.2, hy + 1.6
    lid_eff = lid * blink

    # bóng mặt bên phải (ánh sáng từ trái)
    _ell(ctx, hx + 5.5, hy + 2.0, 3.2, 6.5, shade(skin, 0.82))

    # lông mày: hạ xuống dưới mép vành mũ
    by = hy - 3.6
    _seg(ctx, (hx + 0.6, by + idi), (hx + 8.0, by + odo), th, _BROW, outline=False)

    # mắt: lòng trắng, con ngươi, mí trên
    _ell(ctx, ex, ey, 2.7, max(0.3, lid_eff + 0.6), (0.97, 0.94, 0.86), stroke=_BROW, lw=0.6)
    if blink > 0.5:
        _ell(ctx, ex + 0.9, ey + 0.2, 1.1, min(1.1, lid), _BROW)
        _ell(ctx, ex + 0.5, ey - 0.4, 0.35, 0.35, (1, 1, 1))
    else:
        _seg(ctx, (ex - 2.6, ey), (ex + 2.6, ey), 0.9, _BROW, outline=False)
    if expr in ("angry", "determined", "sad"):
        _seg(ctx, (ex - 2.8, ey - lid * 0.9), (ex + 2.8, ey - lid * 0.9 + (0.9 if expr == "sad" else -0.6)),
             1.2, _BROW, outline=False)

    # sống mũi và cánh mũi
    _seg(ctx, (hx + 6.4, hy + 2.5), (hx + 8.2, hy + 6.8), 0.9, shade(skin, 0.7), outline=False)
    _seg(ctx, (hx + 5.4, hy + 7.4), (hx + 8.6, hy + 7.0), 0.8, shade(skin, 0.6), outline=False)

    # nếp cười hoặc nếp giận
    if expr in ("smile", "determined"):
        _seg(ctx, (hx + 3.0, hy + 5.6), (hx + 5.2, hy + 9.5), 0.8, shade(skin, 0.7), outline=False)
    if expr == "angry":
        _seg(ctx, (hx + 1.2, hy - 6.0), (hx + 4.0, hy - 4.8), 0.7, shade(skin, 0.6), outline=False)
    if expr == "fear":
        _circle(ctx, hx + 2.2, hy - 6.8, 1.2, (0.75, 0.88, 0.95), outline=True, lw=0.6)

    # râu: ria mép và chòm cằm
    if beard:
        _poly(ctx, [(hx + 1.0, hy + 9.0), (hx + 7.5, hy + 8.2), (hx + 8.0, hy + 12.5), (hx + 3.5, hy + 18.5)],
              (0.10, 0.08, 0.07), outline=False)
        _seg(ctx, (hx + 4.4, hy + 4.4), (hx + 10.0, hy + 4.7), 1.8, (0.10, 0.08, 0.07), outline=False)

    _mouth(ctx, hx, hy + mouth_dy * 0.5, mouth, expr)


def _mouth(ctx, hx, hy, mouth, expr):
    """Khẩu hình tiếng Việt: X (m, b, p), A, E, I, O, U, F (ph, v)."""
    mx, my = hx + 6.6, hy + 12.4
    lip = (0.42, 0.18, 0.16)
    if expr in ("shout", "fear") and mouth == "X":
        mouth = "A"
    if mouth == "X":
        # môi khép: nét đậm hơn, có bóng môi dưới để đọc được ở cỡ nhỏ
        ce = {"smile": -1.2, "sad": 1.4, "angry": 0.5}.get(expr, 0.0)
        ctx.set_line_cap(1)
        ctx.set_line_width(2.2)
        _c(ctx, _MOUTH_DARK)
        ctx.move_to(mx - 3.6, my + ce)
        ctx.curve_to(mx - 1.2, my + ce * 0.5, mx + 1.2, my + ce * 0.5, mx + 3.6, my + ce)
        ctx.stroke()
        _seg(ctx, (mx - 2.0, my + 1.4 + ce * 0.3), (mx + 2.0, my + 1.4 + ce * 0.3), 0.9,
             shade(lip, 0.7), outline=False)
    elif mouth == "F":
        # răng trên chạm môi dưới
        _poly(ctx, [(mx - 3.0, my - 1.2), (mx + 3.0, my - 1.2), (mx + 3.0, my + 0.6), (mx - 3.0, my + 0.6)],
              _TEETH, outline=False)
        _seg(ctx, (mx - 3.4, my + 1.8), (mx + 3.4, my + 1.8), 2.0, lip, outline=False)
        _poly(ctx, [(mx - 1.6, my + 1.2), (mx + 1.6, my + 1.2), (mx + 1.2, my + 2.6), (mx - 1.2, my + 2.6)],
              _TEETH, outline=False)
    else:
        rx, ry, dx = _VISEME.get(mouth, _VISEME["A"])
        if expr == "shout":
            rx *= 1.2
            ry *= 1.3
        elif expr == "fear":
            ry *= 1.2
        elif expr == "smile":
            rx *= 1.15
        _ell(ctx, mx + dx, my, rx, ry, _MOUTH_DARK, stroke=lip, lw=0.8)
        if ry > 1.2:
            _seg(ctx, (mx + dx - rx * 0.7, my - ry * 0.5), (mx + dx + rx * 0.7, my - ry * 0.5),
                 1.0, _TEETH, outline=False)


def _draw_bust(ctx, kit, expr, mouth, ph=0.0):
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    COAT = [(-32, 34), (-33, -8), (-26, -17), (-14, -22), (14, -22), (26, -17), (33, -8), (32, 34)]
    s = math.sin(TAU * ph)
    breathe = 0.6 * s
    blink = _blink_factor(ph) if expr != "shout" else 1.0

    # bóng đổ dưới bust (nguồn sáng trên-trái)
    ctx.save()
    ctx.translate(0, 35)
    ctx.scale(1.0, 0.12)
    ctx.arc(0, 0, 44, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()

    ctx.save()
    ctx.scale(1.5, 1.5)  # đơn vị cục bộ giống rig: đầu ở (0,-40)
    ctx.translate(0, breathe)  # nhịp thở

    # vai
    _circle(ctx, -26, -14, 8, cloth, lw=2.0)
    _circle(ctx, 26, -14, 8, cloth, lw=2.0)

    # tay: nắm đấm rung khi hô/giận; buông khi bình thản
    raised = expr in ("shout", "determined", "angry", "fear")
    if raised:
        shake = 2.2 * s if expr == "shout" else 0.0
        _seg(ctx, (24, -14), (34 + shake * 0.5, -38), 10, cloth)
        _circle(ctx, 35 + shake * 0.5, -42, 5.8, skin)
    else:
        _seg(ctx, (24, -14), (28, 16), 10, cloth)
        _circle(ctx, 28, 21, 5.4, skin)

    # áo
    _path(ctx, COAT)
    _c(ctx, cloth)
    ctx.fill_preserve()
    ctx.set_line_width(2.0)
    _c(ctx, OUTLINE)
    ctx.stroke()
    # ánh sáng và bóng: nửa phải tối, nửa trái sáng nhẹ
    ctx.save()
    _path(ctx, COAT)
    ctx.clip()
    _path(ctx, [(6, -30), (40, -30), (40, 40), (6, 40)])
    ctx.set_source_rgba(0, 0, 0, 0.26)
    ctx.fill()
    _path(ctx, [(-40, -30), (-12, -30), (-18, 40), (-40, 40)])
    ctx.set_source_rgba(1, 1, 1, 0.08)
    ctx.fill()
    ctx.restore()

    # giáp lá đồng
    _poly(ctx, [(-19, -21), (19, -21), (20, 34), (-20, 34)], armor, lw=1.5)
    for y in range(-13, 34, 7):
        _seg(ctx, (-19, y), (19, y + 1.0), 1.0, shade(armor, 0.7), outline=False)
    _seg(ctx, (-23, -22), (23, -22), 2.4, trim, outline=False)

    # cổ và bóng cổ dưới cằm
    _poly(ctx, [(-5, -32), (6, -32), (6, -20), (-5, -20)], skin, lw=1.2)
    _poly(ctx, [(-5, -25), (6, -25), (6, -20), (-5, -20)], shade(skin, 0.75), outline=False)

    # đầu: phóng to 1.3 quanh tâm để biểu cảm đọc được ở cỡ nhỏ
    ctx.save()
    ctx.translate(0, -40)
    ctx.rotate(math.radians(-1.5 * s))
    ctx.scale(1.3, 1.3)
    ctx.arc(0, 0, 9.5, 0, TAU)
    _c(ctx, skin)
    ctx.fill_preserve()
    ctx.set_line_width(1.6)
    _c(ctx, OUTLINE)
    ctx.stroke()
    ctx.save()
    ctx.arc(0, 0, 9.5, 0, TAU)
    ctx.clip()
    _ell(ctx, -3.5, -4.0, 4.5, 3.0, mix(skin, _LIGHT, 0.35))
    ctx.restore()
    _circle(ctx, -2.0, -1.0, 2.4, shade(skin, 0.9), lw=1.0)
    _helmet(ctx, kit.get("mu", "conical_bronze"), 0, 0, kit)
    _face(ctx, 0, 0, expr, mouth, beard=True, skin=skin, blink=blink)
    ctx.restore()
    ctx.restore()


def _head_local(anim, ph):
    """Vị trí đầu của tướng cưỡi ngựa, khớp với draw_human(seated=True) trong rig."""
    ra = "attack" if anim == "attack" else "idle"
    p = pose(ra, ph, "slash")
    lean = p["lean"]
    hip = (0, -28)
    sh = _pt(hip, 180 + lean, 30)
    return _pt(sh, 180 + lean, 12)


def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân cưỡi ngựa, gốc ở chân ngựa, quay mặt sang phải.
    view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị."""
    if view == "bust":
        _draw_bust(ctx, kit, expr, mouth, ph)
        return

    ctx.save()
    if anim in ("die", "dead"):
        _shadow(ctx, 60)
        draw_human(ctx, kit, ("general" if _ARMED[0] else "civilian"), anim, ph, 1.0, beard=True)
        ctx.restore()
        return

    run = anim in ("run", "attack")
    bob_h = (6 if run else 2) * abs(math.sin(TAU * ph))
    _shadow(ctx, 115)
    draw_horse(ctx, kit, anim, ph, rider_unit="general")

    # mặt tướng: phóng to 1.5 để đọc được ở cỡ nhỏ, cùng tọa độ với draw_horse
    hx, hy = _head_local(anim, ph)
    ctx.translate(-4, -70 - bob_h)
    ctx.save()
    ctx.translate(hx, hy)
    ctx.scale(1.5, 1.5)
    blink = _blink_factor(ph) if expr != "shout" else 1.0
    _face(ctx, 0, 0, expr, mouth, beard=True, blink=blink)
    ctx.restore()
    ctx.restore()


META_NOTE = "NV150 Trần Lựu: tướng Lam Sơn giả thua dụ địch vào Chi Lăng."


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
