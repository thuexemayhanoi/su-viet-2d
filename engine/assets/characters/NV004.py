# -*- coding: utf-8 -*-
"""NV004 Trọng Thủy: hoàng tử Nam Việt, gián điệp (cutout 2D bằng cairo).

Áo Hán phục xanh (#4A6FA5), cổ áo và viền đỏ lấy từ kit K02, mũ Hán, kiếm, mặt có mắt
mí hơi sụp (vẻ "hai lòng"). Ánh sáng chính chiếu từ phía trên bên trái, phần bóng ở bên phải.
"""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, draw_human, pose

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → vẽ không cầm vũ khí

META = {"id": "NV004", "ten": "Trọng Thủy", "height": 1.0}

ROBE = "#4A6FA5"
TAU = math.tau
INK = (0.12, 0.08, 0.06)
MOUTH_IN = (0.22, 0.12, 0.10)
TEETH = (0.96, 0.95, 0.90)
HAIR = (0.07, 0.06, 0.05)
EYE_WHITE = (0.96, 0.94, 0.90)
IRIS = (0.07, 0.05, 0.04)
SHADOW = (0.10, 0.05, 0.10)
LIGHT = (1.0, 0.95, 0.85)

# Biểu cảm: eo = độ mở mắt, lid = độ nghiêng mí, brow = (dy đuôi mày trong, dy đuôi mày ngoài),
# mouth = (rộng, cao miệng mở, độ cong khóe miệng; dương = khóe lên)
EXPR = {
    "neutral":    dict(eo=2.8, lid=0.0,  brow=(0.0, 0.0),   mouth=(6.0, 0.0, 0.0)),
    "angry":      dict(eo=2.2, lid=-0.8, brow=(4.5, -2.5),  mouth=(7.0, 0.0, -1.0)),
    "determined": dict(eo=2.6, lid=0.0,  brow=(2.5, 0.5),   mouth=(7.0, 0.0, -0.5)),
    "sad":        dict(eo=2.6, lid=1.2,  brow=(-4.0, 0.5),  mouth=(6.0, 0.0, -3.0)),
    "shout":      dict(eo=4.0, lid=0.0,  brow=(-2.5, -4.5), mouth=(7.0, 12.0, 0.0)),
    "smile":      dict(eo=1.5, lid=0.5,  brow=(-1.0, -1.5), mouth=(8.0, 0.0, 4.0)),
    "fear":       dict(eo=4.2, lid=0.0,  brow=(-4.0, -5.0), mouth=(5.5, 8.0, -1.0)),
}

# Khẩu hình tiếng Việt: (rộng, cao, độ cong khóe). Miệng lớn hơn để đọc được ở cỡ nhỏ.
VIS = {
    "A": (8.5, 15.0, 0.0),
    "E": (10.5, 7.5, 1.0),
    "I": (12.0, 3.5, 3.0),
    "O": (6.0, 12.0, 0.0),
    "U": (4.0, 6.5, -0.5),
    "F": (9.0, 5.0, -1.0),
}

EYES = ((-7.0, -4.0), (10.0, -4.0))   # mắt xa (trái) và mắt gần (phải), mặt quay sang phải
FACE_DY = 4.0                          # dời các chi tiết khuôn mặt xuống để tránh tóc mái


def _fill(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _fill(ctx, rgb, a)
    ctx.fill()


def _quad(p0, p1, p2, n=8):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
                    u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]))
    return out


def _mouth(ctx, w, h, c, teeth=False):
    """Vẽ miệng trong toạ độ mặt (gốc tâm đầu, đơn vị r=28)."""
    my = 13.0
    cy = my - c
    top, bot = my - h / 2, my + h / 2
    L, R = (-w, cy), (w, cy)
    if h < 0.6:                      # môi khép
        pts = _quad(L, (0, 2 * my - cy), R)
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.set_line_width(1.2)
        _fill(ctx, INK)
        ctx.stroke()
        return
    up = _quad(L, (0, 2 * top - cy), R)
    lo = _quad(R, (0, 2 * bot - cy), L)
    _poly(ctx, up + lo[1:], MOUTH_IN, outline=False)     # khoang miệng nâu sẫm, không đỏ máu
    # răng trên: luôn có khi mở đủ rộng, để khẩu hình đọc được
    if teeth or h >= 5.0:
        t_h = min(3.5, h * 0.35)
        ctx.save()
        ctx.move_to(*up[0])
        for p in up[1:]:
            ctx.line_to(*p)
        ctx.close_path()
        ctx.clip()
        _poly(ctx, [(-w * 0.9, top - 0.5), (w * 0.9, top - 0.5),
                    (w * 0.9, top + t_h), (-w * 0.9, top + t_h)], TEETH, outline=False)
        ctx.restore()
    ctx.move_to(*up[0])
    for p in up[1:]:
        ctx.line_to(*p)
    ctx.set_line_width(1.2)
    _fill(ctx, INK)
    ctx.stroke()


def _face(ctx, cx, cy, r, expr, mouth, skin, dy=0.0, boost=1.0):
    """Vẽ mắt, mày, mũi, miệng. Gốc (cx, cy) là tâm đầu, bán kính đầu r.
    boost: phóng to chi tiết (dùng ở cảnh toàn thân để đọc được)."""
    e = EXPR.get(expr, EXPR["neutral"])
    k = r / 28.0 * boost
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(k, k)
    ctx.translate(0, dy)

    eo = e["eo"] * 0.95
    lid = e["lid"] + 0.4
    for ex, ey in EYES:
        _ell(ctx, ex, ey, 5.2, eo, EYE_WHITE)
        ir = min(2.4, eo * 0.75)
        _ell(ctx, ex + 0.8, ey + 0.3, ir, ir, IRIS)
        _seg(ctx, (ex - 5.4, ey - eo + lid), (ex + 5.4, ey - eo - lid * 0.3), 2.2, INK, outline=False)
        _seg(ctx, (ex - 3.2, ey + eo * 0.9), (ex + 3.2, ey + eo * 0.9), 0.7, mix(skin, INK, 0.5), outline=False)

    dyi, dyo = e["brow"]
    _seg(ctx, (-2.0, -10 + dyi), (-16.0, -10 + dyo), 2.8, INK, outline=False)
    _seg(ctx, (6.0, -10 + dyi), (18.0, -10 + dyo), 2.8, INK, outline=False)

    _seg(ctx, (3.0, -2.0), (1.0, 7.0), 1.4, shade(skin, 0.65), outline=False)
    _seg(ctx, (0.0, 8.5), (4.0, 8.5), 1.3, shade(skin, 0.6), outline=False)

    if expr == "smile":
        _ell(ctx, -13, 4, 3.0, 1.6, mix(skin, (0.8, 0.3, 0.25), 0.4))

    if mouth in VIS:
        w, h, c = VIS[mouth]
        _mouth(ctx, w, h, c, teeth=(mouth == "F"))
    else:
        w, h, c = e["mouth"]
        _mouth(ctx, w, h, c)
    ctx.restore()


def _clip(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.clip()


def _soft_shade(ctx, x0, x1, a, y0=-130, hgt=200):
    """Bóng mềm theo gradient ngang: trong suốt ở x0, tối dần tới x1 (ánh sáng từ trái)."""
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgba(0.0, SHADOW[0], SHADOW[1], SHADOW[2], 0.0)
    g.add_color_stop_rgba(1.0, SHADOW[0], SHADOW[1], SHADOW[2], a)
    ctx.set_source(g)
    ctx.rectangle(-90, y0, 180, hgt)
    ctx.fill()


def _sleeve(ctx, robe, side):
    """Tay áo Hán: rủ từ vai xuống cổ tay, liền với thân (side = -1 trái, +1 phải)."""
    s = side
    pts = [(s * 40, -26), (s * 56, -16), (s * 70, 4), (s * 76, 26), (s * 66, 44),
           (s * 48, 44), (s * 42, 20), (s * 38, -4)]
    _poly(ctx, pts, shade(robe, 0.9))
    # nếp gấp dọc tay áo (phía tối bên ngoài)
    _seg(ctx, (s * 56, -10), (s * 66, 36), 2, shade(robe, 0.65), outline=False)


def _bust(ctx, kit, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#D2A679"))
    robe = hex2rgb(ROBE)
    trim = hex2rgb(kit.get("mau_vien", "#B71C1C"))
    dark = shade(robe, 0.6)
    torso = [(-66, 44), (-66, -8), (-50, -22), (-24, -30), (0, -27),
             (24, -30), (50, -22), (66, -8), (66, 44)]

    # tay áo rủ (trước thân để mép trong bị thân che)
    _sleeve(ctx, robe, -1)
    _sleeve(ctx, robe, 1)
    # cổ
    _poly(ctx, [(-11, -44), (11, -44), (11, -24), (-11, -24)], shade(skin, 0.92))
    # thân áo
    _poly(ctx, torso, robe)
    # viền cổ áo đỏ, khoét chữ V để lộ ngực
    _seg(ctx, (-26, -31), (0, 6), 4, trim)
    _seg(ctx, (26, -31), (0, 6), 4, trim)
    _poly(ctx, [(-12, -31), (12, -31), (0, -6)], skin, outline=False)
    # thắt lưng và nếp áo
    _seg(ctx, (-66, 10), (66, 10), 5, trim, outline=False)
    _seg(ctx, (-30, 20), (-38, 44), 2, dark, outline=False)
    _seg(ctx, (30, 20), (38, 44), 2, dark, outline=False)

    # đầu
    _circle(ctx, 0, -62, 28, skin)
    hair = []
    for i in range(17):
        a = math.pi + (math.pi * i / 16)
        hair.append((29 * math.cos(a), -62 + 29 * math.sin(a)))
    hair += [(26, -68), (18, -79), (6, -77), (-6, -83), (-18, -78), (-27, -70)]
    _poly(ctx, hair, HAIR, lw=1.5)
    _poly(ctx, [(-14, -90), (14, -90), (11, -102), (-11, -102)], (0.10, 0.10, 0.10))
    _seg(ctx, (-12, -94), (12, -94), 2, trim, outline=False)

    _face(ctx, 0, -62, 28, expr, mouth, skin, dy=FACE_DY)

    # ánh sáng: nguồn phía trên trái
    ctx.save()
    ctx.new_path()
    ctx.arc(0, -62, 28, 0, TAU)
    ctx.clip()
    _soft_shade(ctx, 0, 28, 0.40, -90, 60)          # bóng má phải
    _ell(ctx, -12, -78, 9, 5, LIGHT, 0.35)           # vệt sáng trên trán trái
    ctx.restore()
    # bóng cằm đổ xuống cổ (từ nguồn trên trái)
    ctx.save()
    _clip(ctx, [(-11, -44), (11, -44), (11, -24), (-11, -24)])
    _soft_shade(ctx, -11, 11, 0.45, -44, 22)
    ctx.restore()
    # bóng đầu đổ xuống ngực
    ctx.save()
    _clip(ctx, torso)
    _soft_shade(ctx, 0, 66, 0.28)
    _ell(ctx, 0, -33, 26, 5, SHADOW, 0.25)
    ctx.restore()


def _full(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#D2A679"))
    H = META["height"]
    known = ("idle", "walk", "run", "attack", "die", "dead")
    a = anim if anim in known else "idle"
    ctx.save()
    ctx.scale(H, H)
    # bóng đổ dưới chân
    ctx.save()
    ctx.translate(0, 3)
    ctx.scale(46, 6)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _fill(ctx, (0, 0, 0), 0.28)
    ctx.fill()
    draw_human(ctx, kit, ("sword_shield" if _ARMED[0] else "civilian"), a, ph, 1.0)
    p = pose(a, ph, "slash")
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    sh = _pt(hip, 180 + p["lean"], 30)
    head = _pt(sh, 180 + p["lean"], 12)
    # đầu đã vẽ ở draw_human: phủ lại đầu da + tóc để mặt không lộ nét cũ
    _circle(ctx, head[0], head[1], 9.5, skin)
    _circle(ctx, head[0], head[1] - 4.0, 8.4, HAIR, outline=False)
    _circle(ctx, head[0] + 0.5, head[1] + 0.5, 7.6, skin, outline=False)
    # mặt phóng to 1.3 để đọc được ở cỡ toàn thân
    _face(ctx, head[0], head[1], 9.5, expr, mouth, skin, dy=0.0, boost=1.3)
    ctx.restore()
    ctx.restore()


def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X | A | E | I | O | U | F."""
    kit = dict(kit)
    kit["mau_ao"] = ROBE          # Trọng Thủy mặc Hán phục xanh
    kit["khien"] = "none"         # không có khiên
    kit["mu"] = "han_cap"         # mũ Hán đen, đồng nhất giữa các cảnh
    if view == "bust":
        ctx.save()
        _bust(ctx, kit, expr, mouth)
        ctx.restore()
    else:
        _full(ctx, kit, anim, ph, expr, mouth)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
