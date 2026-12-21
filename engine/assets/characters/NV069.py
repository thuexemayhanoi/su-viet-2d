# -*- coding: utf-8 -*-
"""NV069 - Trần Khâm Tộ, tướng nhà Tống (năm 981).
Cưỡi ngựa trắng, cầm giáo, giáp sắt xám, mũ sắt nhọn, cờ đỏ.
Mặt vẽ riêng: mày, mắt, mũi, râu mép và râu cằm màu #2C3E50.
Ánh sáng: một nguồn từ trái trên; nửa phải khuôn mặt và thân tối đi,
có bóng cằm đổ xuống ngực, bóng vành mũ trên trán và viền sáng cạnh trái."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        draw_human, draw_horse, pose)

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → vẽ không cầm vũ khí

TAU = math.tau
META = {"id": "NV069", "ten": "Trần Khâm Tộ", "height": 1.0}

HAIR = hex2rgb("#2C3E50")
LIP = (0.55, 0.25, 0.22)
DARK = (0.22, 0.06, 0.07)
TEETH = (0.95, 0.93, 0.88)
IRIS = (0.12, 0.08, 0.06)
WHITE = (0.98, 0.97, 0.94)
WOOD = (0.42, 0.28, 0.16)
IRON = (0.75, 0.75, 0.78)
VISEMES = ("X", "A", "E", "I", "O", "U", "F")
K_FULL = 0.46          # tỉ lệ đầu khi vẽ toàn thân (lớn hơn để mắt, miệng đọc được)

# h = độ mở mắt, t = độ nghiêng mí (dương = giận), bi/bo = lệch mày trong/ngoài (dương = hạ),
# cd = khóe miệng (dương = sụp), ry = hệ số mở miệng
EXPR = {
    "neutral":    dict(h=5.0, t=0.0, bi=0.0, bo=0.0, cd=0.0, ry=1.0),
    "angry":      dict(h=3.4, t=1.0, bi=4.0, bo=-2.0, cd=2.5, ry=1.0),
    "determined": dict(h=3.0, t=0.5, bi=2.0, bo=-1.0, cd=0.5, ry=1.0),
    "sad":        dict(h=4.2, t=-1.0, bi=-4.0, bo=0.0, cd=2.5, ry=1.0),
    "shout":      dict(h=6.0, t=1.0, bi=3.0, bo=-3.0, cd=1.5, ry=1.5),
    "smile":      dict(h=0.0, t=0.0, bi=-1.0, bo=-1.0, cd=-2.0, ry=1.0, arc=True),
    "fear":       dict(h=7.0, t=-0.6, bi=-5.0, bo=-5.0, cd=0.5, ry=0.8),
}


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell_path(ctx, cx, cy, rx, ry):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _E(ctx, cx, cy, rx, ry, rgb, lw=1.8):
    """Ellipse tô màu có viền nâu sẫm."""
    _ell_path(ctx, cx, cy, rx, ry)
    _rgba(ctx, rgb)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _rgba(ctx, OUTLINE)
    ctx.stroke()


def _soft(ctx, cx, cy, rx, ry, rgb, a):
    """Vệt bóng/sáng mờ, không viền."""
    _ell_path(ctx, cx, cy, rx, ry)
    _rgba(ctx, rgb, a)
    ctx.fill()


def _shadow(ctx, cx=-5.0, rx=95.0):
    """Bóng đổ dưới chân (nguồn sáng trên cao)."""
    _soft(ctx, cx, 0, rx, 10, (0, 0, 0), 0.30)


def _helmet(ctx, metal, trim):
    """Mũ sắt nhọn: chỏm, vành, má che, đuôi tua đỏ, viền sáng và bóng vành."""
    ctx.move_to(-28, -14)
    ctx.curve_to(-30, -50, 30, -50, 28, -14)
    ctx.close_path()
    _rgba(ctx, metal)
    ctx.fill_preserve()
    ctx.set_line_width(2.0)
    _rgba(ctx, OUTLINE)
    ctx.stroke()
    _soft(ctx, -10, -33, 8, 4, mix(metal, (1, 1, 1), 0.55), 0.9)   # ánh sáng trên chỏm
    _poly(ctx, [(-29, -14), (29, -14), (27, -9), (-27, -9)], shade(metal, 0.7), lw=1.4)
    _soft(ctx, 10, -14, 18, 2.6, (0, 0, 0), 0.30)                  # bóng vành mũ hắt xuống trán
    for sx in (-1, 1):
        _poly(ctx, [(sx * 26, -12), (sx * 30, 8), (sx * 16, 10), (sx * 20, -8)], shade(metal, 0.8), lw=1.6)
    _poly(ctx, [(-4, -38), (4, -38), (0, -62)], mix(metal, (1, 1, 1), 0.15), lw=1.6)   # mũi nhọn
    _seg(ctx, (0, -40), (7, -30), 3.4, trim, outline=False)          # tua đỏ
    _circle(ctx, 0, -62, 2.6, trim, outline=True, lw=1.0)


def _eyes(ctx, e, expr):
    for side in (-1, 1):
        x, y = side * 10.0, 2.0
        if e.get("arc"):                         # mắt cười: vòng cung đậm
            ctx.move_to(x - 5, y + 1)
            ctx.curve_to(x - 2, y - 6, x + 2, y - 6, x + 5, y + 1)
            ctx.set_line_width(2.4)
            _rgba(ctx, OUTLINE)
            ctx.stroke()
            continue
        h = e["h"]
        _E(ctx, x, y, 5.6, h, WHITE, lw=1.5)
        r = min(3.0, h * 0.85)
        _circle(ctx, x - side * 1.0, y + 0.5, r, IRIS, outline=False)
        _circle(ctx, x - side * 1.0 - 1.0, y - 0.8, 0.9, WHITE, outline=False)   # điểm sáng mắt
        t = e["t"]
        _seg(ctx, (x + side * 5.5, y - h * 0.9 - t * 2), (x - side * 5.5, y - h * 0.9 + t * 2), 2.2,
             OUTLINE, outline=False)                                          # mí trên đậm
        _seg(ctx, (x - side * 5.5, y + h * 0.9), (x + side * 5.5, y + h * 0.9), 0.9,
             mix(OUTLINE, WHITE, 0.4), outline=False)                         # mí dưới nhạt


def _brows(ctx, e, side_list=(-1, 1)):
    for side in side_list:
        x = side * 10.0
        _seg(ctx, (x - side * 7, -10 + e["bi"]), (x + side * 8, -10 + e["bo"]), 3.4, HAIR, outline=False)


def _mouth(ctx, v, expr, e):
    y = 19.0
    cd = e["cd"]
    ryk = e["ry"]
    if v == "X":                                  # m, b, p: môi ngậm
        _seg(ctx, (-6, y + cd), (6, y + cd), 3.0, LIP, outline=False)
    elif v == "I":                                # i, y: cười ngang
        ctx.move_to(-8, y + cd - 1)
        ctx.curve_to(-4, y + cd + 2.5, 4, y + cd + 2.5, 8, y + cd - 1)
        ctx.set_line_width(2.6)
        _rgba(ctx, DARK)
        ctx.stroke()
    elif v == "F":                                # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(-5, y - 1), (5, y - 1), (5, y + 1.8), (-5, y + 1.8)], TEETH, outline=False)
        _E(ctx, 0, y + 2.8, 6, 2.4, LIP, lw=1.2)
    elif v == "U":                                # u, ư: môi chu tròn
        cy = y + 1 + cd * 0.4
        _E(ctx, 0, cy, 5, 4.5, LIP, lw=1.3)
        _E(ctx, 0, cy, 2.8, 2.4, DARK, lw=1.0)
    else:                                          # A, E, O
        rx, ry = {"A": (7, 8), "E": (8, 4.5), "O": (4.5, 6)}[v]
        cy = y + 1 + cd * 0.4
        ry *= ryk
        _E(ctx, 0, cy, rx, ry, DARK, lw=1.8)
        if ryk > 1.0:                             # hét: có răng trên
            _poly(ctx, [(-rx + 1.2, cy - ry * 0.7), (rx - 1.2, cy - ry * 0.7),
                        (rx - 1.2, cy - ry * 0.35), (-rx + 1.2, cy - ry * 0.35)], TEETH, outline=False)


def _head(ctx, kit, expr, v):
    """Đầu vẽ quanh tâm (0,0), bán kính ngang 26, dọc 32 (đơn vị cận cảnh)."""
    e = EXPR.get(expr, EXPR["neutral"])
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    metal = hex2rgb(kit.get("mau_giap", "#546E7A"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    if expr == "shout" and v == "X":
        v = "A"
    for sx in (-1, 1):                            # tai
        _circle(ctx, sx * 25, 3, 5, shade(skin, 0.9), lw=1.6)
    _E(ctx, 0, -2, 27, 33, HAIR, lw=1.4)          # tóc sau, lộ hai bên
    ctx.save()                                    # mặt: sáng trái, tối phải
    _ell_path(ctx, 0, 0, 26, 32)
    ctx.clip()
    _rgba(ctx, shade(skin, 0.7))
    ctx.paint()
    _ell_path(ctx, -3, -2, 24, 30)
    _rgba(ctx, skin)
    ctx.fill()
    _soft(ctx, -13, -4, 6, 9, WHITE, 0.22)         # ánh sáng má trái
    _soft(ctx, 22, 4, 6, 24, (0, 0, 0), 0.18)      # bóng má phải
    _poly(ctx, [(-30, -22), (30, -22), (30, -17), (-30, -17)], (0, 0, 0), outline=False)
    ctx.restore()
    _soft(ctx, 0, -18, 24, 5, (0, 0, 0), 0.0)
    _ell_path(ctx, 0, 0, 26, 32)
    ctx.set_line_width(1.8)
    _rgba(ctx, OUTLINE)
    ctx.stroke()
    _eyes(ctx, e, expr)
    _brows(ctx, e)
    _seg(ctx, (0, -1), (2, 8), 2.2, shade(skin, 0.6), outline=False)     # sống mũi
    _seg(ctx, (2, 8), (-2, 8.5), 1.6, shade(skin, 0.5), outline=False)   # cánh mũi
    _soft(ctx, -2, 3, 3, 2, WHITE, 0.25)                                 # sáng đầu mũi
    _poly(ctx, [(-10, 15), (10, 15), (8, 28), (0, 35), (-8, 28)], HAIR, outline=False)   # râu cằm
    _soft(ctx, -3, 22, 2.5, 5, mix(HAIR, WHITE, 0.25), 0.8)               # sợi râu sáng
    _poly(ctx, [(-9, 12), (-2, 9.5), (0, 11), (2, 9.5), (9, 12), (3, 14.5), (0, 13.5), (-3, 14.5)],
          HAIR, outline=False)                                             # râu mép
    _mouth(ctx, v, expr, e)
    _helmet(ctx, metal, trim)


def _torso_path(ctx):
    ctx.move_to(-70, 6)
    ctx.curve_to(-72, -18, -60, -36, -34, -40)
    ctx.line_to(34, -40)
    ctx.curve_to(60, -36, 72, -18, 70, 6)
    ctx.close_path()


def _bust_body(ctx, kit):
    """Nửa thân cận cảnh, gốc giữa ngực: vai bo, bóng cằm, giáp vảy, viền sáng."""
    cloth = hex2rgb(kit.get("mau_ao", "#37474F"))
    armor = hex2rgb(kit.get("mau_giap", "#546E7A"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    _seg(ctx, (-80, -130), (-56, -6), 5, WOOD)                               # giáo cắm sau vai
    _poly(ctx, [(-80, -130), (-86, -112), (-74, -112)], IRON, lw=1.5)
    _poly(ctx, [(-14, -48), (14, -48), (16, -22), (-16, -22)], shade(skin, 0.85))   # cổ
    _soft(ctx, 0, -40, 26, 9, (0, 0, 0), 0.35)     # bóng cằm đổ xuống cổ và ngực
    for sx in (-1, 1):                             # pauldron (vai giáp)
        _circle(ctx, sx * 58, -28, 15, shade(armor, 0.95), lw=2.2)
        _soft(ctx, sx * 58 - 4, -33, 5, 3, WHITE, 0.25)
    _torso_path(ctx)
    _rgba(ctx, armor)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()                                     # bóng tối nửa phải, sáng trái
    _soft(ctx, 52, -10, 30, 60, (0, 0, 0), 0.30)
    _soft(ctx, -46, -26, 14, 8, WHITE, 0.22)
    for y in (-16, -4):                            # vảy giáp
        _seg(ctx, (-72, y), (72, y), 1.6, shade(armor, 0.7), outline=False)
    for x in range(-48, 49, 24):
        _seg(ctx, (x, -30), (x, -18), 1.2, shade(armor, 0.7), outline=False)
    ctx.restore()
    _torso_path(ctx)
    ctx.set_line_width(2.5)
    _rgba(ctx, OUTLINE)
    ctx.stroke()
    _poly(ctx, [(-30, -42), (30, -42), (22, -24), (-22, -24)], cloth, lw=2)   # cổ áo
    _seg(ctx, (-66, -20), (-44, -32), 4, trim)
    _seg(ctx, (66, -20), (44, -32), 4, trim)


def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    v = (mouth or "X").upper()
    if v not in VISEMES:
        v = "X"
    ph = ph % 1.0
    if view == "bust":
        ctx.save()
        _bust_body(ctx, kit)
        ctx.translate(0, -72)
        _head(ctx, kit, expr, v)
        ctx.restore()
        return

    ctx.save()
    if anim in ("die", "dead"):
        # ngã ngựa: thân do rig vẽ đổ; đầu neo vào cùng hệ xoay (translate -10, rotate, cổ y -92)
        p = pose(anim, ph)
        _shadow(ctx, cx=-10.0, rx=70.0)
        draw_human(ctx, kit, ("spear" if _ARMED[0] else "civilian"), anim, ph, 1.0, cape=True, beard=True)
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
        ctx.translate(0, -92)
        ctx.scale(K_FULL, K_FULL)
        _head(ctx, kit, expr if anim == "die" else "sad", v)
    else:
        # cưỡi ngựa trắng
        _shadow(ctx)
        draw_horse(ctx, kit, anim, ph, rider_unit="spear", general=True)
        rider_anim = "attack" if anim == "attack" else "idle"
        run = anim in ("run", "attack")
        lean = pose(rider_anim, ph, "thrust")["lean"]
        bob = (6 if run else 2) * abs(math.sin(TAU * ph))
        lr = math.radians(lean)
        hx = -4 - 42 * math.sin(lr)
        hy = -98 - bob - 42 * math.cos(lr)
        ctx.translate(hx, hy)
        ctx.scale(K_FULL, K_FULL)
        _head(ctx, kit, expr, v)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
