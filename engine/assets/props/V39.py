# -*- coding: utf-8 -*-
"""V39 - Trống trận (prop, chỉ huy), vẽ bằng cairo theo phong cách cắt giấy "Sử Việt 2D".

Gốc tọa độ = điểm chạm đất ở giữa giá trống. Hướng y đi xuống. 100 đơn vị = 1,8 m.
Ánh sáng chính từ phía trên-trái: mặt trái sáng, mặt phải tối, bóng đổ lệch sang phải."""
import math
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

TAU = math.tau
META = {"id": "V39", "ten": "Trống trận", "length_m": 1.2, "kind": "prop"}

WOOD = (0.42, 0.28, 0.16)
WOOD_DARK = (0.27, 0.17, 0.09)
ROPE = (0.36, 0.23, 0.11)
STICK = (0.52, 0.35, 0.18)
HEAD = (0.93, 0.88, 0.74)
HEAD_LIT = (0.97, 0.94, 0.84)
HEAD_EDGE = (0.70, 0.62, 0.45)
FLAME_O = (1.0, 0.55, 0.12)
FLAME_Y = (1.0, 0.92, 0.45)
SMOKE = (0.28, 0.27, 0.26)
SHADOW_INK = (0.05, 0.03, 0.02)

DRUM_X = 52        # bán kính thân trống
TOP_Y = -100       # tâm mặt trống
BOT_Y = -52        # đáy thân trống
PIVOT_Y = -138     # trục dùi (giữ trong khung hình)
PIVOT_X = 56
STICK_L = 44


def _ell(ctx, cx, cy, rx, ry, rgb, outline=True, lw=2.0, fill=True, a=1.0):
    """Elip đặt bằng biến đổi tạm; nét vẽ không bị co giãn theo tỉ lệ."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    if fill:
        ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
        if outline:
            ctx.fill_preserve()
            ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], a)
            ctx.set_line_width(lw)
            ctx.stroke()
        else:
            ctx.fill()
    else:
        ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
        ctx.set_line_width(lw)
        ctx.stroke()


def _half_ell_bottom(ctx, cx, cy, rx, ry, rgb):
    """Nửa dưới của elip (phần đáy thân trống phình ra)."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, math.pi)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], 1.0)
    ctx.fill_preserve()
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 1.0)
    ctx.set_line_width(2.2)
    ctx.stroke()


def _shadow(ctx, state):
    """Bóng đổ dưới đất: thu hẹp lại, lệch về phải vì nguồn sáng ở trên-trái."""
    k = 0.42 if state != "broken" else 0.32
    _ell(ctx, 12, 0, 80, 7.5, SHADOW_INK, outline=False, fill=True, a=k)
    _ell(ctx, 8, 0, 50, 3.6, SHADOW_INK, outline=False, fill=True, a=0.38)


def _contact(ctx, pts):
    """Bóng tiếp xúc tối dưới mỗi chân giá (ambient occlusion)."""
    for x, y in pts:
        _ell(ctx, x + 2, y + 1, 10, 3.2, SHADOW_INK, outline=False, fill=True, a=0.55)


def _back_legs(ctx):
    _seg(ctx, (-24, BOT_Y + 4), (-34, -2), 6, WOOD_DARK)
    _seg(ctx, (24, BOT_Y + 4), (34, -2), 6, WOOD_DARK)
    _ell(ctx, -34, -1, 7, 2.6, WOOD_DARK, outline=False)
    _ell(ctx, 34, -1, 7, 2.6, WOOD_DARK, outline=False)


def _front_legs(ctx, broken):
    lx, rx = (-66, -2), (66, -2)
    if broken:
        rx = (88, -2)  # chân phải bị xô xệch
    _seg(ctx, (-46, BOT_Y + 6), lx, 7, WOOD)
    _seg(ctx, (46, BOT_Y + 6), rx, 7, WOOD)
    _seg(ctx, (-40, -18), (40, -18), 3.5, WOOD_DARK, outline=False)
    _seg(ctx, (-38, -15), (42, -15), 1.2, shade(WOOD, 0.6), outline=False)
    _ell(ctx, lx[0], -1, 8, 2.8, WOOD_DARK, outline=False)
    _ell(ctx, rx[0], -1, 8, 2.8, WOOD_DARK, outline=False)
    _contact(ctx, [(lx[0], 0), (rx[0], 0), (-34, 0), (34, 0)])


def _cradle(ctx):
    """Thanh đỡ thân trống dưới đáy, có dải sáng trên và bóng dưới."""
    _seg(ctx, (-58, BOT_Y + 4), (58, BOT_Y + 4), 6, WOOD)
    _seg(ctx, (-54, BOT_Y + 2), (30, BOT_Y + 2), 1.6, shade(WOOD, 1.35), outline=False)
    _seg(ctx, (-30, BOT_Y + 7), (58, BOT_Y + 7), 1.6, shade(WOOD, 0.55), outline=False)


def _body(ctx, body, trim):
    # đáy phình ra trước, thân che phần trên
    _half_ell_bottom(ctx, 0, BOT_Y, DRUM_X, 9, shade(body, 0.72))
    pts = [(-DRUM_X, TOP_Y), (DRUM_X, TOP_Y), (DRUM_X, BOT_Y), (-DRUM_X, BOT_Y)]
    _poly(ctx, pts, body, lw=2.5)
    # ánh sáng trái: dải sáng đậm + viền sáng sát mép
    _poly(ctx, [(-DRUM_X + 4, TOP_Y + 2), (-22, TOP_Y + 2), (-22, BOT_Y - 2), (-DRUM_X + 4, BOT_Y - 2)],
          mix(body, (1.0, 0.85, 0.6), 0.42), outline=False)
    _poly(ctx, [(-DRUM_X + 4, TOP_Y + 2), (-36, TOP_Y + 2), (-36, BOT_Y - 2), (-DRUM_X + 4, BOT_Y - 2)],
          mix(body, (1.0, 0.92, 0.75), 0.32), outline=False)
    _seg(ctx, (-DRUM_X + 6, TOP_Y + 14), (-DRUM_X + 6, BOT_Y - 14), 3.4,
         mix(body, (1.0, 0.92, 0.75), 0.6), outline=False)
    # bóng tối bên phải (hai lớp để chuyển sắc)
    _poly(ctx, [(14, TOP_Y), (DRUM_X, TOP_Y), (DRUM_X, BOT_Y), (14, BOT_Y)],
          shade(body, 0.66), outline=False)
    _poly(ctx, [(32, TOP_Y), (DRUM_X, TOP_Y), (DRUM_X, BOT_Y), (32, BOT_Y)],
          shade(body, 0.48), outline=False)
    # cạnh tối đáy thân (ambient)
    _poly(ctx, [(-DRUM_X + 1, BOT_Y - 6), (DRUM_X - 1, BOT_Y - 6), (DRUM_X - 1, BOT_Y - 1), (-DRUM_X + 1, BOT_Y - 1)],
          shade(body, 0.45), outline=False)
    # bóng vành đầu trống hắt xuống thân (lệch phải)
    _ell(ctx, 6, TOP_Y + 12, DRUM_X - 4, 3.2, (0.05, 0.02, 0.02), outline=False, a=0.38)
    # vành vàng trên và dưới
    _poly(ctx, [(-DRUM_X + 1, TOP_Y + 6), (DRUM_X - 1, TOP_Y + 6), (DRUM_X - 1, TOP_Y + 11), (-DRUM_X + 1, TOP_Y + 11)],
          trim, outline=False)
    _poly(ctx, [(-DRUM_X + 1, BOT_Y - 11), (DRUM_X - 1, BOT_Y - 11), (DRUM_X - 1, BOT_Y - 6), (-DRUM_X + 1, BOT_Y - 6)],
          trim, outline=False)
    _seg(ctx, (14, TOP_Y + 11), (DRUM_X - 1, TOP_Y + 11), 2, shade(trim, 0.6), outline=False)
    # dây buộc da (zigzag), dây bên phải tối hơn
    y0, y1 = TOP_Y + 13, BOT_Y - 13
    for i in range(9):
        x = -44 + i * 11
        rc = ROPE if x < 14 else shade(ROPE, 0.6)
        _seg(ctx, (x, y0), (x + 8, y1), 1.8, rc, outline=False)
        _seg(ctx, (x + 8, y0), (x, y1), 1.8, rc, outline=False)
        _circle(ctx, x, y0, 1.8, trim, outline=False)
        _circle(ctx, x + 8, y1, 1.8, trim, outline=False)
    # hoa văn thoi đỏ sẫm trên thân
    for x in (-30, 0, 30):
        _ell(ctx, x, (TOP_Y + BOT_Y) / 2, 6, 3.2, shade(body, 0.55), outline=False, lw=0.8)


def _head(ctx, state, trim, hit_k):
    col = HEAD
    if state == "burning":
        col = (0.20, 0.14, 0.10)
    elif state == "broken":
        col = (0.56, 0.47, 0.35)
    _ell(ctx, 0, TOP_Y, DRUM_X, 10, shade(col, 0.82), lw=2.2)          # nửa tối
    _ell(ctx, -6, TOP_Y - 1, DRUM_X - 6, 8.6, mix(col, HEAD_LIT, 0.5 if state == "normal" else 0.2), outline=False)
    _ell(ctx, 0, TOP_Y, DRUM_X - 3, 8.2, HEAD_EDGE, outline=False, fill=False, lw=1.2, a=0.9)
    _ell(ctx, 0, TOP_Y, 30, 5.2, HEAD_EDGE, outline=False, fill=False, lw=1.0, a=0.7)
    _circle(ctx, 0, TOP_Y, 4, trim, lw=1.2)
    if hit_k > 0:  # đầu trống sáng lên khi bị đánh
        _ell(ctx, 0, TOP_Y, DRUM_X - 2, 9, (1, 1, 0.9), outline=False, a=0.38 * hit_k)
    if state == "burning":
        _ell(ctx, 0, TOP_Y, DRUM_X, 10, FLAME_O, outline=False, fill=False, lw=2.6, a=0.9)
    if state == "broken":
        _ell(ctx, 10, TOP_Y + 1, 8, 3, (0.10, 0.07, 0.04), outline=False)
        _seg(ctx, (4, TOP_Y - 2), (18, TOP_Y + 4), 1.8, (0.20, 0.14, 0.08), outline=False)
        _seg(ctx, (18, TOP_Y + 4), (24, TOP_Y - 3), 1.4, (0.20, 0.14, 0.08), outline=False)


def _ribbons(ctx, co, trim):
    """Dải lụa đỏ rủ hai bên thân, đuôi vàng; mặt phải tối hơn."""
    for x, dx in ((-46, -1), (46, 1)):
        top = TOP_Y + 12
        c = co if dx < 0 else shade(co, 0.7)
        _poly(ctx, [(x - 3, top), (x + 3, top), (x + 5 + dx * 2, BOT_Y + 14), (x - 5 + dx * 2, BOT_Y + 14)],
              c, lw=1.4)
        _circle(ctx, x + dx * 2, BOT_Y + 16, 3, trim, lw=1.0)


def _stroke_angle(t):
    """Góc dùi theo t trong [0,1) của một nhịp đánh.
    0..0.3 vung xuống (từ -30 đến 36 độ); 0.3..0.42 chạm mặt trống; còn lại thu về."""
    if t < 0.3:
        k = (t / 0.3) ** 2
        return -30 + 66 * k
    if t < 0.42:
        return 36.0
    return 36 - 66 * ((t - 0.42) / 0.58)


def _stick(ctx, pivot, ang, side, trim):
    s = math.sin(math.radians(ang)) * side
    c = math.cos(math.radians(ang))
    tip = (pivot[0] + STICK_L * s, pivot[1] + STICK_L * c)
    _seg(ctx, pivot, tip, 4.2, STICK)
    _seg(ctx, (pivot[0] + 1.5, pivot[1] + 1), (tip[0] + 1.5, tip[1] + 1), 1.4, shade(STICK, 1.3), outline=False)
    _circle(ctx, tip[0], tip[1], 4.2, (0.30, 0.20, 0.10), lw=1.2)
    _circle(ctx, pivot[0], pivot[1], 2.6, trim, lw=1.0)
    return tip


def _ripple(ctx, x, y, k):
    """Vòng sóng lan ra từ điểm đánh; k trong [0,1]."""
    r = 6 + 22 * k
    _ell(ctx, x, y, r, r * 0.22, (1.0, 0.97, 0.75), outline=False, fill=False, lw=2.0, a=(1 - k) * 1.0)


def _stick_shadow(ctx, tip, k):
    """Bóng dùi đổ xuống mặt trống (lệch phải theo nguồn sáng trên-trái)."""
    if k <= 0:
        return
    _ell(ctx, tip[0] + 5, TOP_Y + 3, 6, 2.2, (0.05, 0.02, 0.02), outline=False, a=0.45 * k)


def _burn_fx(ctx, ph):
    """Lửa ở chân giá và khói bốc lên."""
    for i in range(5):
        x = -42 + i * 21
        h = 20 + 8 * math.sin(TAU * ph + i * 1.3)
        _poly(ctx, [(x - 7, -4), (x + 7, -4), (x + 1, -4 - h)], FLAME_O, outline=False)
        _poly(ctx, [(x - 3, -4), (x + 3, -4), (x, -4 - h * 0.55)], FLAME_Y, outline=False)
    for i in range(4):
        t = (ph + i * 0.25) % 1.0
        x = -20 + i * 14 + 10 * math.sin(TAU * t)
        y = TOP_Y - 14 - 70 * t
        r = 7 + 12 * t
        _circle(ctx, x, y, r, SMOKE, outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ trống trận. Gốc = điểm chạm đất giữa giá. state: normal | burning | broken."""
    if state not in ("normal", "burning", "broken"):
        state = "normal"
    ao = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    co = hex2rgb(kit.get("mau_co", "#B71C1C"))
    body = mix(ao, (0.22, 0.04, 0.03), 0.25)
    if state == "burning":
        body = mix(body, (0.12, 0.08, 0.06), 0.35)  # sơn cháy xỉn màu

    striking = anim in ("attack", "hit", "play", "strike")
    ph = ph % 1.0
    hit_k, ripple_k, hit_side = 0.0, -1.0, None
    shadow_k = 0.0
    if striking:
        active = 0 if ph < 0.5 else 1
        local = (ph * 2) % 1.0 if active == 0 else ((ph - 0.5) * 2) % 1.0
        hit_side = active
        ang_act = _stroke_angle(local)
        if 0.3 <= local < 0.42:
            hit_k = 1.0
        if 0.3 <= local < 0.6:
            ripple_k = min(1.0, (local - 0.3) / 0.3)
            shadow_k = 1.0 - (local - 0.3) / 0.3
        ang_l = ang_act if active == 0 else -20.0
        ang_r = ang_act if active == 1 else -20.0
    else:
        wob = 2.0 * math.sin(TAU * ph)
        ang_l = -20 + wob
        ang_r = -20 - wob

    ctx.save()
    _shadow(ctx, state)
    _back_legs(ctx)
    _body(ctx, body, trim)
    _cradle(ctx)
    _ribbons(ctx, co, trim)
    _front_legs(ctx, state == "broken")
    _head(ctx, state, trim, hit_k)
    if ripple_k >= 0:
        hx = -30 if hit_side == 0 else 30
        _ripple(ctx, hx, TOP_Y + 2, ripple_k)
        _stick_shadow(ctx, (hx, TOP_Y), shadow_k)
    # dùi trống: trục ở hai bên phía trên, đầu dùi chạm mặt trống khi đánh
    _stick(ctx, (-PIVOT_X, PIVOT_Y), ang_l, 1, trim)
    _stick(ctx, (PIVOT_X, PIVOT_Y), ang_r, -1, trim)
    if state == "burning":
        _burn_fx(ctx, ph)
    ctx.restore()
