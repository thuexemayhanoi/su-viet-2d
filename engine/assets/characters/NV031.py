# -*- coding: utf-8 -*-
"""NV031 – Lý Phật Tử, tướng họ Lý, quân Vạn Xuân (545–550).
Vẽ cutout 2D bằng cairo: toàn thân (view="full") và cận cảnh (view="bust")."""
import math
import cairo
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix,
                        OUTLINE, pose, draw_human, UNIT_TYPES)

META = {"id": "NV031", "ten": "Lý Phật Tử", "height": 1.0}

TAU = math.tau
HAIR = (0.08, 0.06, 0.05)
EYE_WHITE = (0.95, 0.93, 0.88)
MOUTH_IN = (0.28, 0.08, 0.07)
TEETH = (0.96, 0.94, 0.86)
TONGUE = (0.66, 0.30, 0.28)
UNIT = "sword_shield"
ATTACK = UNIT_TYPES[UNIT][2]
FACE_SCALE_FULL = 1.55         # cụm mặt phóng lớn ở toàn thân để đọc được ở cỡ nhỏ
CLOAK_RED = (0.63, 0.16, 0.06)
CLOAK_EDGE = (1.0, 0.84, 0.31)

# Biểu cảm: (độ nhếch khóe miệng, lông mày trong, lông mày ngoài, mắt)
EXPR = {
    "neutral":    (0.2, -3.6, -3.6, "open"),
    "angry":      (-1.4, -0.4, -6.2, "narrow"),
    "determined": (-0.4, -2.2, -4.2, "narrow"),
    "sad":        (-2.2, -6.4, -1.6, "sad"),
    "shout":      (0.4, -5.6, -5.6, "wide"),
    "smile":      (2.2, -3.8, -3.8, "smile"),
    "fear":       (-0.6, -7.0, -7.0, "wide"),
}

# Khẩu hình: (nửa rộng, độ mở, có răng) – tăng biên độ để đọc ở cỡ nhỏ
VISEME = {
    "X": (2.8, 0.0, False),   # m, b, p – môi ngậm
    "A": (2.6, 6.0, False),   # a, ă, â – mở rộng, hàm dưới hạ
    "E": (3.2, 3.2, False),   # e, ê
    "I": (4.0, 0.9, False),   # i, y – môi bẹt, kéo ngang
    "O": (1.6, 4.8, False),   # o, ô, ơ – tròn, mở rõ
    "U": (1.3, 2.4, False),   # u, ư – môi chu nhỏ
    "F": (3.0, 1.4, True),    # ph, v – răng trên chạm môi dưới
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _poly_alpha(ctx, pts, rgb, a):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb, a)
    ctx.fill()


def _terminator(ctx, cx, cy, R, dx, dy, a=0.22):
    """Bóng đổ khối: tối phần ngoài một đĩa lệch về phía trước-trên (nguồn sáng trên-trái)."""
    ctx.save()
    ctx.arc(cx, cy, R, 0, TAU)
    ctx.clip()
    ctx.new_path()
    ctx.rectangle(cx - R * 3, cy - R * 3, R * 6, R * 6)
    ctx.new_sub_path()
    ctx.arc(cx + dx, cy + dy, R, 0, TAU)
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    _c(ctx, (0.12, 0.05, 0.04), a)
    ctx.fill()
    ctx.restore()


def _ground_shadow(ctx, a=0.42):
    """Bóng đổ dưới chân; ánh sáng từ trên-trái nên bóng dài về bên phải, có lõi đậm."""
    ctx.save()
    ctx.translate(8, 0)
    ctx.scale(56, 7)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, (0.10, 0.06, 0.04), a)
    ctx.fill()
    ctx.save()
    ctx.translate(4, 0)
    ctx.scale(30, 4)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, (0.05, 0.03, 0.02), a * 0.6)
    ctx.fill()


def _brow(ctx, x0, y0, x1, y1, w=1.8):
    _seg(ctx, (x0, y0), (x1, y1), w, HAIR, outline=False)


def _eyes(ctx, cx, cy, expr, closed):
    """Hai mắt (mặt 3/4 hướng phải). Mắt trước gần sống mũi hơn."""
    _, _, _, eye = EXPR.get(expr, EXPR["neutral"])
    eyes = [(cx + 4.4, cy - 0.6), (cx + 1.3, cy - 0.8)]
    for i, (ex, ey) in enumerate(eyes):
        if closed:
            _seg(ctx, (ex - 1.5, ey), (ex + 1.5, ey + 0.5), 1.1, HAIR, outline=False)
            continue
        if eye == "smile":
            ctx.set_line_width(1.2)
            _c(ctx, HAIR)
            ctx.arc(ex, ey + 0.8, 1.5, math.pi + 0.35, TAU - 0.35)
            ctx.stroke()
            continue
        r = {"open": 1.9, "wide": 2.3, "narrow": 1.4, "sad": 1.7}.get(eye, 1.9)
        _circle(ctx, ex, ey, r, EYE_WHITE, outline=False)
        _circle(ctx, ex + 0.35, ey + 0.2, 1.2, HAIR, outline=False)
        _circle(ctx, ex + 0.9, ey - 0.4, 0.4, EYE_WHITE, outline=False)
        if eye == "narrow":   # mí trên sụp: nhìn gắt
            tilt = 1.1 if expr == "angry" else 0.0
            _seg(ctx, (ex - r - 0.4, ey - r + 0.2 - tilt * (1 if i == 0 else -1)),
                 (ex + r + 0.4, ey - r + 0.2 + tilt * (1 if i == 0 else -1)), 1.6, HAIR, outline=False)
        elif eye == "sad":    # mí trên xệ về phía trong
            _seg(ctx, (ex - r - 0.4, ey - r + 0.2 + 0.7),
                 (ex + r + 0.4, ey - r + 0.2 - 0.4), 1.2, HAIR, outline=False)


def _mouth(ctx, cx, cy, vis, expr):
    corner, _, _, _ = EXPR.get(expr, EXPR["neutral"])
    w, h, teeth = VISEME.get(vis, VISEME["X"])
    if expr == "shout":
        h = max(h, 4.2)
        w = max(w, 2.4)
    if expr == "fear" and h < 1.0:
        h = 2.0
    if expr == "angry" and h < 0.3:
        corner = -1.2
    lx, ly = cx - w, cy - corner
    rx, ry = cx + w, cy - corner
    top, bot = cy - h * 0.5, cy + h * 0.5
    if h < 0.3:   # môi ngậm (m, b, p)
        ctx.set_line_cap(1)
        ctx.move_to(lx, ly)
        ctx.curve_to(cx - w * 0.4, cy + 0.6, cx + w * 0.4, cy + 0.6, rx, ry)
        ctx.set_line_width(1.5)
        _c(ctx, HAIR)
        ctx.stroke()
        return
    ctx.move_to(lx, ly)
    ctx.curve_to(cx - w * 0.4, top, cx + w * 0.4, top, rx, ry)
    ctx.curve_to(cx + w * 0.4, bot, cx - w * 0.4, bot, lx, ly)
    ctx.close_path()
    _c(ctx, MOUTH_IN)
    ctx.fill_preserve()
    ctx.set_line_width(1.0)
    _c(ctx, HAIR)
    ctx.stroke()
    if teeth:   # răng trên chạm môi dưới (ph, v)
        ctx.rectangle(cx - w * 0.7, cy - 0.7, w * 1.4, 1.3)
        _c(ctx, TEETH)
        ctx.fill()
    elif h > 2.5:   # lưỡi ở đáy khi mở lớn
        _circle(ctx, cx + 0.2, bot - 0.3, w * 0.45, TONGUE, outline=False)


def _face(ctx, cx, cy, skin, expr, vis, closed):
    """Khuôn mặt trong hệ tọa độ đầu (tâm đầu = (cx, cy), bán kính đầu 9,5)."""
    sk = shade(skin, 0.78)
    _circle(ctx, cx - 1.2, cy + 1.3, 2.0, sk, lw=0.8)                      # tai
    _seg(ctx, (cx + 6.2, cy + 0.2), (cx + 7.7, cy + 2.7), 1.4, sk, outline=False)  # sống mũi
    _seg(ctx, (cx + 7.7, cy + 2.7), (cx + 6.4, cy + 3.2), 1.0, sk, outline=False)  # cánh mũi
    _eyes(ctx, cx, cy, expr, closed)
    _, brow_in, brow_out, _ = EXPR.get(expr, EXPR["neutral"])
    _brow(ctx, cx + 1.0, cy + brow_out, cx + 4.4, cy + brow_in, 1.8)
    _brow(ctx, cx + 4.6, cy + brow_in, cx + 7.0, cy + brow_in - 0.5, 1.8)
    _mouth(ctx, cx + 4.2, cy + 5.0, vis, expr)


def _hair_back(ctx, cx, cy):
    """Tóc đen gọn phía sau đầu: mép tóc mai và đuôi tóc gáy."""
    _poly(ctx, [(cx - 8.8, cy - 3.2), (cx - 4.0, cy - 5.6), (cx - 2.0, cy - 1.0),
                (cx - 2.8, cy + 3.8), (cx - 7.8, cy + 4.8), (cx - 9.6, cy + 0.6)], HAIR, outline=False)
    _seg(ctx, (cx - 6.0, cy - 4.2), (cx - 1.6, cy - 5.8), 1.2, (0.22, 0.18, 0.15), outline=False)
    _seg(ctx, (cx - 7.6, cy - 1.0), (cx - 3.4, cy - 2.2), 0.8, (0.30, 0.25, 0.20), outline=False)


def _cap_bust(ctx, kit):
    """Mũ đồng chóp cho cận cảnh. Viền ở y=-7 để lông mày nằm dưới viền."""
    metal = mix(hex2rgb(kit.get("mau_giap", "#B8860B")), (0.8, 0.6, 0.2), 0.45)
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    _poly(ctx, [(-10.5, -7.0), (10.5, -7.0), (0.5, -18.0)], metal, lw=0.9)
    _seg(ctx, (-11.0, -7.6), (11.0, -7.6), 1.1, trim, outline=False)


def _cloak(ctx, kit):
    """Áo choàng đỏ viền vàng, vẽ sau thân (tọa độ gốc chân, cao ~80)."""
    red = hex2rgb(kit.get("mau_ao", "#A1371B"))
    red = mix(red, CLOAK_RED, 0.6)
    _poly(ctx, [(-7, -84), (7, -84), (-24, -40), (-38, -6), (-16, -4), (-10, -40)], red, lw=1.8)
    _seg(ctx, (-7, -84), (-38, -8), 2.0, CLOAK_EDGE, outline=False)
    _poly_alpha(ctx, [(-12, -80), (-22, -44), (-30, -12), (-20, -10)], (1.0, 0.9, 0.7), 0.10)


def _draw_full(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    closed = anim == "dead" or (anim == "die" and ph > 0.75)
    ctx.save()
    _ground_shadow(ctx, 0.42 if anim != "dead" else 0.30)
    if anim not in ("dead",):
        _cloak(ctx, kit)
    draw_human(ctx, kit, UNIT, anim, ph, 1.0, cape=False)   # kiếm, khiên mây
    p = pose(anim, ph, ATTACK)
    hip = (0, -50 - p["bob"])
    sh = _pt(hip, 180 + p["lean"], 30)
    head = _pt(sh, 180 + p["lean"], 12)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    # đầu: tóc sau -> bóng khối -> khuôn mặt phóng lớn (che hẳn đầu do rig vẽ)
    _circle(ctx, head[0], head[1], 9.5, skin, outline=False)
    _hair_back(ctx, head[0], head[1])
    _terminator(ctx, head[0], head[1], 9.5, -3.0, -3.0, 0.22)
    ctx.save()
    ctx.translate(head[0], head[1])
    ctx.scale(FACE_SCALE_FULL, FACE_SCALE_FULL)
    _face(ctx, 0, 0, skin, expr, mouth, closed)
    ctx.restore()
    ctx.restore()
    ctx.restore()


def _draw_bust(ctx, kit, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    cloth = mix(hex2rgb(kit.get("mau_ao", "#A1371B")), CLOAK_RED, 0.5)
    armor = hex2rgb(kit.get("mau_giap", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    k, hy = 2.8, -40.0
    breathe = 1.2 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, breathe)
    # cổ
    _poly(ctx, [(-8, -32), (8, -32), (9, -16), (-9, -16)], shade(skin, 0.9), lw=1.5)
    # áo choàng đỏ, cổ áo chữ V vàng
    _poly(ctx, [(-14, -24), (14, -24), (58, -8), (74, 30), (78, 80), (-78, 80), (-74, 30), (-58, -8)],
          cloth, lw=2.5)
    _poly(ctx, [(-22, -24), (22, -24), (0, 6)], shade(cloth, 1.15), lw=1.2)
    _poly(ctx, [(-48, -2), (48, -2), (58, 40), (58, 80), (-58, 80), (-58, 40)], armor, lw=2)
    _seg(ctx, (-48, 2), (48, 2), 3, trim, outline=False)
    _seg(ctx, (-14, -22), (0, -6), 4, trim)
    _seg(ctx, (14, -22), (0, -6), 4, trim)
    # ánh sáng trên-trái: dải sáng vai trái, bóng tối bên phải
    for i in range(3):
        _poly_alpha(ctx, [(-72 + i * 4, 30), (-58 + i * 6, -8), (-40 + i * 5, -4), (-50 + i * 4, 40)],
                    (1.0, 0.9, 0.7), 0.07)
    for i in range(3):
        _poly_alpha(ctx, [(34 + i * 6, -4), (58, -4), (58, 80), (40 + i * 6, 80)], (0.10, 0.04, 0.03), 0.08)
    _poly_alpha(ctx, [(40, -8), (74, 30), (78, 80), (50, 80)], (0.10, 0.04, 0.03), 0.12)
    # đầu: da -> tóc sau -> bóng đổ -> mũ -> nét mặt
    ctx.save()
    ctx.translate(0, hy)
    ctx.scale(k, k)
    _circle(ctx, 0, 0, 9.5, skin, lw=1.2)
    _hair_back(ctx, 0, 0)
    _terminator(ctx, 0, 0, 9.5, -3.0, -3.0, 0.22)
    _cap_bust(ctx, kit)
    _face(ctx, 0, 0, skin, expr, mouth, False)
    ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1 của chu kỳ động tác.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 40 đơn vị.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    kit = kit or {}
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VISEME:
        mouth = "X"
    ph = float(ph) % 1.0
    if view == "bust":
        _draw_bust(ctx, kit, ph, expr, mouth)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth)
