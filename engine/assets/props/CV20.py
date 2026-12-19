# -*- coding: utf-8 -*-
"""CV20 - Thuyền chiến Xiêm (engine_type boat_thai).

Thuyền chèo dài, mũi chạm khắc đầu rắn naga, đuôi cong, trướng đỏ che lái có vị chỉ huy.
Gốc tọa độ = điểm chạm mặt nước ở giữa thân thuyền, hướng sang phải. 100 đơn vị = 1,8 m.
Kit không dùng để tô màu (phương tiện Xiêm); bảng màu cố định. Không chữ Latin, không máu.
Ánh sáng: mặt trời trên-trái (hướng LIGHT_DIR); mặt phải và đáy tối; bóng đổ về phải lên boong và nước.
state: normal | burning | broken.  anim: idle | row | sink (chèo rồi nghiêng và chìm).
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "CV20", "ten": "Thuyền chiến Xiêm", "length_m": 11.0, "kind": "vehicle"}

TAU = math.tau
LACQUER = (0.36, 0.11, 0.08)
LACQUER_LIT = (0.52, 0.22, 0.15)
GOLD = (0.85, 0.63, 0.18)
GOLD_LIT = (0.98, 0.84, 0.40)
WOOD = (0.55, 0.38, 0.22)
WOOD_DARK = (0.30, 0.20, 0.12)
SKIN = (0.74, 0.52, 0.32)
SKIN_SHADE = (0.52, 0.34, 0.20)
CLOTH_W = (0.92, 0.90, 0.84)
FLAG_RED = (0.78, 0.12, 0.10)
HAIR = (0.08, 0.06, 0.05)
WATER = (0.20, 0.42, 0.50)
SMOKE = (0.25, 0.25, 0.27)
SHADOW = (0.05, 0.04, 0.03)
INK = (0.08, 0.05, 0.03)

ROWING_ANIMS = ("row", "attack", "run", "walk")
LIGHT_DIR = (-0.7, -0.7)  # hướng tới nguồn sáng (trên-trái)

HULL = [(-262, -54), (240, -54), (280, -60), (310, -84), (334, -128),
        (302, -82), (276, -34), (262, 8), (-250, 8), (-282, -18), (-300, -96), (-288, -100)]
N_ROWERS = 16


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _curve(ctx, pts, w, rgb):
    def path():
        ctx.move_to(*pts[0])
        ctx.curve_to(pts[1][0], pts[1][1], pts[2][0], pts[2][1], pts[3][0], pts[3][1])
    ctx.set_line_cap(1)
    ctx.set_line_width(w + 3)
    path(); _c(ctx, OUTLINE); ctx.stroke()
    ctx.set_line_width(w)
    path(); _c(ctx, rgb); ctx.stroke()


def _shadow_poly(ctx, pts, a=0.32):
    """Bóng đổ phẳng (đa giác đen trong suốt)."""
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, SHADOW, a)
    ctx.fill()


def _face(ctx, x, y, r, mood=0):
    """Khuôn mặt nhìn nghiêng sang phải: mắt, lông mày, miệng. mood: -1 nghiêm, 0 bình thường, 1 quát."""
    _circle(ctx, x + 0.2 * r, y - 0.15 * r, 0.75, INK, outline=False)
    _seg(ctx, (x + 0.05 * r, y - 0.45 * r), (x + 0.6 * r, y - 0.5 * r + 0.25 * r * mood), 1.0, INK, outline=False)
    _seg(ctx, (x + 0.2 * r, y + 0.45 * r), (x + 0.65 * r, y + 0.42 * r + 0.15 * r * mood), 0.9, INK, outline=False)


def _flag(ctx, x, y0, ph, limp):
    """Cờ đỏ phất theo ph, mặt đuôi cờ tối; limp=True khi cột gãy."""
    w = math.sin(TAU * ph) * (2 if limp else 7)
    L = 24 if limp else 80
    H = 28 if limp else 36
    ctx.move_to(x, y0)
    ctx.curve_to(x - L * 0.33, y0 + w, x - L * 0.66, y0 - w, x - L, y0 + w)
    ctx.line_to(x - L, y0 + H + w)
    ctx.curve_to(x - L * 0.66, y0 + H - w, x - L * 0.33, y0 + H + w, x, y0 + H)
    ctx.close_path()
    _c(ctx, FLAG_RED); ctx.fill_preserve()
    ctx.set_line_width(1.5); _c(ctx, OUTLINE); ctx.stroke()
    # mảng tối đuôi cờ (bóng gió, ánh sáng từ trái)
    _poly(ctx, [(x - L * 0.5, y0 + w * 0.5), (x - L, y0 + w), (x - L, y0 + H + w), (x - L * 0.5, y0 + H * 0.9)],
          shade(FLAG_RED, 0.72), outline=False)
    cx, cy = x - L * 0.5, y0 + H * 0.5 + w * 0.3
    _circle(ctx, cx, cy, 6 if not limp else 4, CLOTH_W, lw=1.2)
    _circle(ctx, cx, cy, 2.5 if not limp else 1.5, GOLD, outline=False)


def _naga_prow(ctx):
    """Mũi rắn naga: cổ cong, đầu gục ra trước, mào vàng, mặt phải tối."""
    _curve(ctx, [(318, -112), (326, -150), (340, -170), (352, -190)], 20, LACQUER_LIT)
    _curve(ctx, [(330, -112), (336, -146), (346, -166), (354, -184)], 6, shade(LACQUER, 0.7))
    for k in range(5):
        t = k / 4.0
        x = 318 + (352 - 318) * t + 3 * math.sin(t * math.pi)
        y = -112 + (-190 + 112) * t
        _circle(ctx, x, y, 2.6, GOLD, outline=False)
    _poly(ctx, [(342, -212), (322, -246), (358, -222)], GOLD, lw=1.2)
    _poly(ctx, [(350, -214), (338, -236), (364, -220)], GOLD_LIT, outline=False)
    _poly(ctx, [(338, -206), (362, -222), (398, -206), (390, -194), (354, -186), (338, -196)], LACQUER, lw=1.8)
    _poly(ctx, [(360, -194), (386, -192), (378, -188), (358, -186)], GOLD, lw=1)
    _circle(ctx, 362, -206, 3.6, GOLD_LIT, lw=1)
    _circle(ctx, 363, -206, 1.6, INK, outline=False)
    _seg(ctx, (352, -214), (358, -218), 1.0, INK, outline=False)  # lông mày rắn
    _poly(ctx, [(396, -204), (408, -200), (396, -198)], FLAG_RED, lw=1)


def _stern(ctx):
    _seg(ctx, (-288, -100), (-300, -142), 7, LACQUER)
    _curve(ctx, [(-296, -120), (-318, -132), (-318, -150), (-304, -158)], 5, LACQUER_LIT)
    _circle(ctx, -304, -158, 7, GOLD, lw=1.5)
    _circle(ctx, -306, -160, 2.5, GOLD_LIT, outline=False)


def _shields(ctx):
    """Khiên tròn treo mạn: đỏ và vàng xen kẽ, có vành và đinh."""
    for i in range(9):
        x = -200 + i * 46
        col = FLAG_RED if i % 2 == 0 else GOLD
        _circle(ctx, x, -70, 9, col, lw=1.2)
        _circle(ctx, x, -70, 4, CLOTH_W if i % 2 == 0 else LACQUER, outline=False)
        _circle(ctx, x - 3, -73, 2, GOLD_LIT, outline=False)  # sáng trái-trên


def _drum(ctx, x):
    """Trống phlong: thân gỗ, hai mặt da, dây buộc."""
    _poly(ctx, [(x - 10, -62), (x + 10, -62), (x + 8, -46), (x - 8, -46)], WOOD, lw=1.5)
    _seg(ctx, (x - 9, -56), (x + 9, -56), 1.2, GOLD, outline=False)
    _seg(ctx, (x - 9, -50), (x + 9, -50), 1.2, GOLD, outline=False)
    _poly(ctx, [(x - 10, -62), (x + 10, -62), (x + 10, -60), (x - 10, -60)], (0.75, 0.6, 0.35), outline=False)


def _lantern(ctx, x, y, ph):
    _seg(ctx, (x, y - 14), (x, y - 22), 1.5, WOOD_DARK, outline=False)
    glow = 0.6 + 0.2 * math.sin(TAU * ph + x)
    _circle(ctx, x, y, 0.5 * 9 + 3, (1.0, 0.7, 0.3), glow * 0.2 + 0.0)
    _poly(ctx, [(x - 5, y - 6), (x + 5, y - 6), (x + 4, y + 6), (x - 4, y + 6)], mix(GOLD_LIT, (1, 0.5, 0.2), 0.3), lw=1)


def _pavilion(ctx, ph):
    """Trướng đỏ viền vàng, rèm hai bên, vị chỉ huy có mũ và quạt."""
    # vách sau tối với họa tiết vàng chấm
    _poly(ctx, [(-176, -54), (-56, -54), (-56, -100), (-176, -100)], shade(LACQUER, 0.42), outline=False)
    for i in range(5):
        for j in range(2):
            _circle(ctx, -170 + i * 24, -94 + j * 14, 1.6, GOLD, outline=False)
    # nệm đỏ ngồi và chỉ huy
    _poly(ctx, [(-128, -58), (-100, -58), (-101, -54), (-127, -54)], FLAG_RED, outline=False)
    _seg(ctx, (-116, -58), (-116, -80), 11, CLOTH_W)
    _seg(ctx, (-116, -58), (-125, -62), 4, shade(CLOTH_W, 0.8))
    _seg(ctx, (-116, -74), (-101, -67), 4, SKIN)
    _seg(ctx, (-101, -67), (-94, -62), 3.5, SKIN)  # tay cầm quạt
    _poly(ctx, [(-100, -66), (-88, -80), (-82, -74), (-95, -60)], CLOTH_W, lw=1)
    _seg(ctx, (-100, -66), (-89, -60), 1.2, GOLD, outline=False)
    _circle(ctx, -114, -90, 6.5, SKIN, lw=1.2)
    _face(ctx, -114, -90, 6.5, 0)
    _seg(ctx, (-120, -86), (-108, -87), 1.2, INK, outline=False)  # ria mép
    # mũ chỉ huy: nhiều tầng vàng
    _poly(ctx, [(-123, -94), (-106, -94), (-108, -102), (-121, -102)], GOLD, lw=1.2)
    _poly(ctx, [(-120, -102), (-110, -102), (-114, -116)], GOLD_LIT, lw=1.2)
    _seg(ctx, (-121, -96), (-107, -96), 1, GOLD_LIT, outline=False)
    # cột
    _seg(ctx, (-178, -54), (-178, -104), 4, WOOD)
    _seg(ctx, (-54, -54), (-54, -104), 4, WOOD)
    # rèm hai bên viền vàng
    _poly(ctx, [(-178, -102), (-168, -102), (-168, -62), (-178, -62)], shade(FLAG_RED, 0.85), lw=1)
    _poly(ctx, [(-64, -102), (-54, -102), (-54, -62), (-64, -62)], shade(FLAG_RED, 0.85), lw=1)
    _seg(ctx, (-178, -62), (-168, -62), 1.5, GOLD, outline=False)
    _seg(ctx, (-64, -62), (-54, -62), 1.5, GOLD, outline=False)
    # mái: tầng dưới rộng, tầng trên nhọn; mặt trái sáng, mặt phải tối
    _poly(ctx, [(-202, -100), (-30, -100), (-44, -108), (-186, -108)], FLAG_RED, lw=2)
    _poly(ctx, [(-186, -108), (-44, -108), (-115, -150)], FLAG_RED, lw=2)
    _poly(ctx, [(-186, -108), (-115, -150), (-115, -108)], mix(FLAG_RED, (1, 0.6, 0.4), 0.25), outline=False)
    _poly(ctx, [(-115, -150), (-44, -108), (-115, -108)], shade(FLAG_RED, 0.62), outline=False)
    _seg(ctx, (-202, -100), (-30, -100), 3, GOLD, outline=False)
    _seg(ctx, (-186, -108), (-44, -108), 3, GOLD, outline=False)
    _circle(ctx, -115, -152, 4.5, GOLD, lw=1.2)
    _lantern(ctx, -200, -102, ph)
    _lantern(ctx, -30, -102, ph + 0.3)


def _rower(ctx, x, s, rowing, idx):
    """Người chèo: thân trần, khố trắng, búi tóc, mặt có biểu cảm, tay xa tối hơn."""
    lean = 3 * s if rowing else 0.0
    hip = (x, -56)
    sh = (x + lean, -74)
    far = idx % 2 == 0
    skin = SKIN_SHADE if far else SKIN
    _seg(ctx, hip, sh, 9, skin, outline=False)
    _poly(ctx, [(x - 6, -50), (x + 6, -50), (x + 5, -61), (x - 6, -61)], CLOTH_W, lw=1)
    head = (x + lean + 2, -86)
    _circle(ctx, head[0], head[1], 6, skin, lw=1.2)
    _circle(ctx, head[0] - 2, head[1] - 7, 3, HAIR, outline=False)  # búi tóc
    _face(ctx, head[0], head[1], 6, 1 if rowing and s > 0.5 else 0)
    if rowing:
        hand = (x + 14 + 10 * s, -66)
        blade = (x + 18 + 34 * s, 12)
    else:
        hand = (x + 14, -76)
        blade = (x + 22, -18)
    _seg(ctx, sh, hand, 3.5, skin, outline=False)
    _seg(ctx, hand, blade, 2.5, WOOD, outline=False)
    _poly(ctx, [(blade[0] - 6, blade[1] - 2), (blade[0] + 6, blade[1] - 2),
                (blade[0] + 8, blade[1] + 5), (blade[0] - 4, blade[1] + 5)], WOOD_DARK, lw=1)


def _hull(ctx, state, sun_ph):
    _poly(ctx, HULL, LACQUER)
    # mặt sáng trên mép và mặt tối phải/đáy
    _seg(ctx, (-240, -46), (226, -46), 3, LACQUER_LIT, outline=False)
    _poly(ctx, [(-250, -2), (262, -2), (262, 8), (-250, 8)], shade(LACQUER, 0.55), outline=False)
    _poly(ctx, [(276, -34), (310, -84), (334, -128), (302, -40)], shade(LACQUER, 0.7), outline=False)
    # vệt tối ngay dưới lan can (lan can đổ bóng xuống thân)
    _poly(ctx, [(-250, -50), (238, -50), (238, -44), (-250, -44)], shade(LACQUER, 0.6), outline=False)
    _seg(ctx, (-255, -30), (262, -30), 3.5, GOLD, outline=False)
    _seg(ctx, (-255, -36), (262, -36), 1.2, GOLD_LIT, outline=False)
    _seg(ctx, (-262, -54), (240, -54), 6, WOOD)
    _seg(ctx, (-258, -56), (236, -56), 1.2, mix(WOOD, (1, 0.9, 0.7), 0.4), outline=False)
    for i in range(N_ROWERS):
        x = -220 + i * (420 / (N_ROWERS - 1))
        _circle(ctx, x, -38, 2.2, INK, outline=False)
    if state == "broken":
        for (hx, hy, r) in ((-40, -12, 7), (60, -20, 5), (-150, -8, 4)):
            _circle(ctx, hx, hy, r, INK, lw=1.2)
            _seg(ctx, (hx - r, hy + 2), (hx - r * 1.8, hy + 12), 2, (0.1, 0.07, 0.05), outline=False)


def _deck_shadows(ctx, ph, rowing, state):
    """Bóng đổ lên boong: trướng, cột, khiên, người chèo (mặt trời trên-trái -> bóng về phải)."""
    _shadow_poly(ctx, [(-176, -54), (-54, -54), (-30, -56), (-150, -56)], 0.30)  # trướng
    _shadow_poly(ctx, [(-176, -54), (-170, -54), (-150, -60), (-156, -60)], 0.15)
    _shadow_poly(ctx, [(150, -54), (168, -54), (168, -48), (150, -48)], 0.28)    # cột buồm
    for i in range(N_ROWERS):
        x = -220 + i * (420 / (N_ROWERS - 1))
        _shadow_poly(ctx, [(x - 6, -54), (x + 14, -54), (x + 10, -50), (x - 6, -50)], 0.22)
    for i in range(9):
        x = -200 + i * 46
        _shadow_poly(ctx, [(x - 6, -62), (x + 16, -62), (x + 14, -58), (x - 8, -58)], 0.10)


def _mast(ctx, ph, state):
    x = 150
    if state == "broken":
        top = -172
        _seg(ctx, (x, -54), (x, top), 5, WOOD)
        _poly(ctx, [(x - 3, top), (x + 3, top), (x + 1, top - 10), (x - 4, top - 4)], WOOD_DARK, lw=1)
        _flag(ctx, x, top + 8, ph, limp=True)
    else:
        top = -292
        _seg(ctx, (x, -54), (x, top), 5, WOOD)
        _seg(ctx, (x + 1.5, -54), (x + 1.5, top), 1.5, shade(WOOD, 0.7), outline=False)  # mặt tối cột
        _flag(ctx, x, top, ph, limp=False)


def _flames(ctx, ph):
    for k in range(9):
        fx = -210 + k * 52
        fy = -62 - (k % 3) * 14
        r = 13 + 6 * math.sin(TAU * ph + k * 0.9)
        col = mix((1.0, 0.85, 0.3), (0.9, 0.25, 0.05), k / 9.0)
        _circle(ctx, fx, fy, r, col, outline=False)
        _circle(ctx, fx + 2, fy + 4, r * 0.5, (1.0, 0.95, 0.6), outline=False)


def _smoke(ctx, ph):
    for k in range(4):
        t = (ph + k * 0.25) % 1.0
        x = -150 + 60 * k + 20 * math.sin(TAU * (ph + k * 0.2))
        y = -160 - 170 * t
        r = 18 + 26 * t + 4 * k
        ctx.arc(x, y, r, 0, TAU)
        _c(ctx, SMOKE, 0.30 * (1 - t))
        ctx.fill()


def draw(ctx, kit=None, anim="idle", ph=0.0, state="normal"):
    """Vẽ thuyền chiến Xiêm. Gốc = điểm chạm mặt nước giữa thân, hướng phải.
    kit không dùng. ph trong [0, 1). state: normal | burning | broken."""
    ph = ph % 1.0
    sinking = anim == "sink"
    k_sink = max(0.0, (ph - 0.35) / 0.65) if sinking else 0.0
    rowing = anim in ROWING_ANIMS or (sinking and k_sink == 0.0)

    ctx.save()

    # bóng đổ trên mặt nước (về phải)
    ctx.save()
    ctx.translate(40, 12)
    ctx.scale(1.0, 0.06)
    ctx.arc(0, 0, 330, 0, TAU)
    ctx.restore()
    _c(ctx, (0.02, 0.05, 0.06), 0.35)
    ctx.fill()

    ctx.save()
    if sinking:
        ctx.translate(0, 46 * k_sink)
        ctx.rotate(math.radians(7 * k_sink))

    if state == "burning":
        _smoke(ctx, ph)

    _stern(ctx)
    _hull(ctx, state, ph)
    _naga_prow(ctx)
    _shields(ctx)
    _drum(ctx, -40)
    _pavilion(ctx, ph)
    _deck_shadows(ctx, ph, rowing, state)
    _mast(ctx, ph, state)

    for i in range(N_ROWERS):
        x = -220 + i * (420 / (N_ROWERS - 1))
        s_i = math.sin(TAU * ph - i * 0.12) if rowing else 0.0
        _rower(ctx, x, s_i, rowing, i)

    if state == "burning":
        _flames(ctx, ph)
    ctx.restore()

    # mặt nước phía trước phủ đáy thân
    _c(ctx, WATER, 0.55)
    ctx.rectangle(-340, 0, 700, 14)
    ctx.fill()
    _c(ctx, (0.75, 0.9, 0.95), 0.35)
    for k in range(4):
        x0 = -300 + k * 160 + (ph * 40) % 30
        ctx.move_to(x0, 4 + k % 2 * 3)
        ctx.line_to(x0 + 60, 4 + k % 2 * 3)
        ctx.set_line_width(1.5)
        ctx.stroke()
    # bóng mái chèo dưới nước
    if rowing:
        for i in range(0, N_ROWERS, 2):
            x = -220 + i * (420 / (N_ROWERS - 1))
            _c(ctx, SHADOW, 0.18)
            ctx.rectangle(x + 16, 4, 14, 3)
            ctx.fill()
    if sinking and k_sink > 0:
        for r0 in (1.0, 0.6):
            rad = (30 + 90 * k_sink) * r0
            ctx.arc(20, 2, rad, 0, TAU)
            _c(ctx, (0.85, 0.95, 1.0), 0.35 * (1 - k_sink * 0.5))
            ctx.set_line_width(2)
            ctx.stroke()

    ctx.restore()
