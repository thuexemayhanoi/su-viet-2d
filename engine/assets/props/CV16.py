# -*- coding: utf-8 -*-
"""CV16 – Thuyền độc mộc (phương tiện, nhà Trần, P07).
Gốc (0,0) = điểm chạm mặt nước ở giữa thân; mũi hướng sang phải; 100 đơn vị = 1,8 m.
Nguồn sáng cố định: phía trên bên trái -> bóng đổ lệch về phải và xuống dưới.
Chỉ dùng math + cairo + engine.rig (không đọc file, không mạng, không random toàn cục)."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, draw_human, show_text_upright

META = {"id": "CV16", "ten": "Thuyền độc mộc", "length_m": 4.7, "kind": "vehicle"}

TAU = math.tau
L = 260.0
HL = L / 2
WOOD = (0.46, 0.31, 0.18)
WOOD_IN = (0.27, 0.17, 0.09)
PLANK = (0.60, 0.42, 0.24)
ROPE = (0.80, 0.70, 0.45)
WATER = (0.20, 0.42, 0.52)
LIGHT = (1.0, 0.93, 0.78)
CREW_X = (-0.55, 0.0, 0.55)
ROWER_Y = 10.0
ROWER_SCALE = 0.85
FLOOR_Y = -20.0
BASKET = (0.68, 0.52, 0.28)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, a):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    ctx.fill()


# ---------------------------------------------------------------- hình học thân
def _yc(t):
    return -15 - 14 * t ** 4


def _th(t):
    return 16 * math.sqrt(max(0.0, 1 - t * t)) + 1


def _top(t):
    return _yc(t) - _th(t)


def _bot(t):
    return _yc(t) + _th(t)


def _hull_pts(n=28):
    top = [(t * HL, _top(t)) for t in (-1 + 2 * i / n for i in range(n + 1))]
    bot = [(t * HL, _bot(t)) for t in (1 - 2 * i / n for i in range(n + 1))]
    return top + bot


def _hull_path(ctx):
    pts = _hull_pts()
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _interior_pts(n=20):
    ts = [-0.9 + 1.8 * i / n for i in range(n + 1)]
    up = [(t * HL, _top(t) + 2.5) for t in ts]
    lo = [(t * HL, _top(t) + 2.5 + _th(t) * 0.85) for t in reversed(ts)]
    return up + lo


# ---------------------------------------------------------------- bóng đổ & mặt nước
def _shadow(ctx):
    _ell(ctx, 26, 5, HL + 34, 13, (0, 0, 0), 0.14)
    _ell(ctx, 18, 3.5, HL + 18, 8, (0, 0, 0), 0.20)
    _ell(ctx, 6, 1, HL - 4, 4.5, (0.02, 0.03, 0.04), 0.55)
    # bóng cột cờ đổ chéo xuống mặt nước, lệch phải
    _seg(ctx, (-HL + 24, 2), (-HL + 70, 9), 3, (0.02, 0.05, 0.07), outline=False)
    ctx.save()
    ctx.set_line_width(3)
    _c(ctx, (0.02, 0.05, 0.07), 0.25)
    ctx.move_to(-HL + 24, 2)
    ctx.line_to(-HL + 70, 9)
    ctx.stroke()
    ctx.restore()


def _ripples(ctx, ph):
    ctx.set_line_cap(1)
    for i, x in enumerate((-150, -55, 45, 150)):
        dx = 10 * math.sin(TAU * ph + i * 1.7)
        ctx.arc(x + dx, 9, 12, 0.25, math.pi - 0.25)
        ctx.set_line_width(1.4)
        _c(ctx, (1, 1, 1), 0.35)
        ctx.stroke()


def _waterline(ctx, ph):
    ctx.set_line_cap(1)
    ctx.set_line_width(1.6)
    _c(ctx, (0.92, 0.97, 1.0), 0.65)
    x = -HL - 10
    ctx.move_to(x, -4 + 1.4 * math.sin(x / 8 + TAU * ph))
    while x < HL + 10:
        x += 6
        ctx.line_to(x, -4 + 1.4 * math.sin(x / 8 + TAU * ph))
    ctx.stroke()


# ---------------------------------------------------------------- thân + ánh sáng
def _hull(ctx, wood):
    _poly(ctx, _hull_pts(), wood, lw=2.5)
    ctx.save()
    _hull_path(ctx)
    ctx.clip()
    # chuyển sáng -> tối theo chiều đứng (sáng ở mép trên, tối ở đáy)
    g = cairo.LinearGradient(0, -46, 0, 12)
    g.add_color_stop_rgba(0.0, LIGHT[0], LIGHT[1], LIGHT[2], 0.55)
    g.add_color_stop_rgba(0.28, LIGHT[0], LIGHT[1], LIGHT[2], 0.10)
    g.add_color_stop_rgba(0.55, 0.1, 0.05, 0.02, 0.18)
    g.add_color_stop_rgba(1.0, 0.06, 0.03, 0.01, 0.62)
    ctx.set_source(g)
    ctx.paint()
    # chuyển sáng -> tối theo chiều ngang (nguồn sáng bên trái)
    g2 = cairo.LinearGradient(-HL, 0, HL, 0)
    g2.add_color_stop_rgba(0.0, LIGHT[0], LIGHT[1], LIGHT[2], 0.22)
    g2.add_color_stop_rgba(0.5, 0, 0, 0, 0.0)
    g2.add_color_stop_rgba(1.0, 0.08, 0.04, 0.02, 0.40)
    ctx.set_source(g2)
    ctx.paint()
    # vệt vân gỗ theo thân
    for k, y in enumerate((-26, -18, -10)):
        _c(ctx, (0.15, 0.08, 0.03), 0.22)
        ctx.set_line_width(1.0)
        ctx.move_to(-HL + 20, y + 0.1 * k)
        ctx.curve_to(-40, y - 2, 40, y + 2, HL - 14, y - 3 - 3 * k)
        ctx.stroke()
    ctx.restore()


def _interior(ctx):
    _poly(ctx, _interior_pts(), WOOD_IN, lw=1.5)
    ctx.save()
    ctx.rectangle(-HL, -60, L, 60)
    ctx.clip()
    _c(ctx, (0.12, 0.07, 0.03), 0.6)
    ctx.rectangle(-HL, _top(0) + 2.5, L, 8)
    ctx.fill()
    # ánh sáng rọi vào lòng thuyền từ trái: vệt sáng trên sàn
    g = cairo.LinearGradient(-HL, 0, HL, 0)
    g.add_color_stop_rgba(0.0, LIGHT[0], LIGHT[1], LIGHT[2], 0.28)
    g.add_color_stop_rgba(0.6, LIGHT[0], LIGHT[1], LIGHT[2], 0.0)
    ctx.set_source(g)
    ctx.rectangle(-HL, -45, L, 40)
    ctx.fill()
    ctx.restore()
    # sườn thuyền (ribs) hai bên lòng thuyền
    for x in (-105, -36, 36, 105):
        t = x / HL
        y0 = _top(t) + 2.5
        _seg(ctx, (x, y0 + 1), (x + 3, y0 + _th(t) * 0.8), 2.2, shade(WOOD_IN, 1.5), outline=False)
        _seg(ctx, (x + 2, y0 + 1), (x + 5, y0 + _th(t) * 0.8), 1.0, (0.08, 0.04, 0.02), outline=False)
    _seg(ctx, (-HL + 14, FLOOR_Y - 2), (HL - 22, FLOOR_Y - 2), 1.2, mix(WOOD_IN, LIGHT, 0.25), outline=False)
    for t in CREW_X:
        _ell(ctx, t * HL + 10, FLOOR_Y + 3, 16, 3.2, (0.05, 0.03, 0.02), 0.45)
    for t in CREW_X:
        x = t * HL
        y0 = _top(t) + 2.5
        y1 = y0 + _th(t) * 0.85
        _poly(ctx, [(x - 4, y0), (x + 4, y0), (x + 4, y1), (x - 4, y1)], PLANK, lw=1.3)
        _seg(ctx, (x - 2, y0 + 1.5), (x - 2, y1 - 1.5), 1.0, mix(PLANK, LIGHT, 0.4), outline=False)
        _seg(ctx, (x + 2.5, y0 + 1.5), (x + 2.5, y1 - 1.5), 1.0, shade(PLANK, 0.55), outline=False)


def _cargo(ctx):
    """Đạo cụ: giỏ cá, gáo, bầu nước, lưới cuộn, dây thừng, sào tre — mỗi vật có mặt sáng/tối và bóng."""
    # sào tre gác ngang phía lái
    _seg(ctx, (-120, -30), (-68, -18), 3.8, (0.50, 0.47, 0.22))
    _seg(ctx, (-119, -31.2), (-70, -19.6), 1.1, (0.80, 0.78, 0.45), outline=False)
    for x, y in ((-100, -26), (-84, -22)):
        _circle(ctx, x, y, 1.6, (0.30, 0.28, 0.12), outline=False)
    # giỏ tre đựng cá
    _ell(ctx, -92, -15, 22, 3.5, (0, 0, 0), 0.4)
    basket = [(-108, -36), (-82, -36), (-79, -16), (-111, -16)]
    _poly(ctx, basket, BASKET, lw=1.8)
    _poly(ctx, [(-96, -36), (-82, -36), (-79, -16), (-93, -16)], shade(BASKET, 0.7), outline=False)
    _poly(ctx, [(-108, -36), (-103, -36), (-106, -16), (-111, -16)], mix(BASKET, LIGHT, 0.4), outline=False)
    for k in range(1, 5):
        y = -36 + k * 4.0
        _seg(ctx, (-110, y), (-80, y), 1.0, (0.38, 0.26, 0.12), outline=False)
    _seg(ctx, (-108, -36), (-82, -36), 2.2, (0.35, 0.24, 0.11))
    # cá thò đuôi
    _poly(ctx, [(-97, -37), (-90, -37), (-87, -44), (-96, -42)], (0.62, 0.70, 0.74), lw=1.2)
    _poly(ctx, [(-90, -37), (-84, -41), (-84, -35)], (0.50, 0.58, 0.62), lw=1.0)
    # gáo múc nước
    _ell(ctx, -58, -17, 9, 2.5, (0, 0, 0), 0.4)
    _circle(ctx, -62, -24, 6.5, (0.78, 0.62, 0.34), lw=1.6)
    ctx.arc(-60, -22, 5.2, -0.4, 1.9)
    ctx.set_line_width(2.2)
    _c(ctx, (0.50, 0.36, 0.16), 0.8)
    ctx.stroke()
    _circle(ctx, -64.5, -26.5, 1.8, (1, 0.95, 0.8), outline=False)
    _seg(ctx, (-62, -28), (-54, -38), 2.0, (0.40, 0.27, 0.14))
    # bầu nước (quả bầu khô) gần mũi
    _ell(ctx, 52, -15, 12, 2.8, (0, 0, 0), 0.4)
    _circle(ctx, 48, -22, 7, (0.74, 0.58, 0.28), lw=1.6)
    _circle(ctx, 50, -32, 4.6, (0.74, 0.58, 0.28), lw=1.6)
    _poly(ctx, [(50, -22), (55, -22), (53, -17), (50, -17)], shade((0.74, 0.58, 0.28), 0.7), outline=False)
    _circle(ctx, 45.5, -24, 1.8, (1, 0.95, 0.75), outline=False)
    _seg(ctx, (50, -36), (50, -38), 2, (0.30, 0.2, 0.1))
    # lưới cuộn
    _ell(ctx, 94, -15, 16, 3, (0, 0, 0), 0.4)
    _poly(ctx, [(82, -16), (86, -29), (102, -29), (108, -16)], (0.55, 0.50, 0.36), lw=1.6)
    for k in range(4):
        _seg(ctx, (84 + k * 6, -17), (88 + k * 5, -28), 0.9, (0.30, 0.26, 0.14), outline=False)
    _seg(ctx, (84, -22), (106, -22), 0.9, (0.30, 0.26, 0.14), outline=False)
    _seg(ctx, (86, -28), (101, -28), 1.8, mix((0.55, 0.50, 0.36), LIGHT, 0.45), outline=False)
    # cuộn dây thừng ở mũi
    ctx.arc(HL - 14, -26, 6, 0.3, TAU - 0.3)
    ctx.set_line_width(3)
    _c(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(1.6)
    _c(ctx, ROPE)
    ctx.stroke()
    _circle(ctx, HL - 14, -26, 2, shade(ROPE, 0.8), outline=False)


def _rest_oar(ctx):
    _seg(ctx, (-HL + 42, -18), (HL - 48, -12), 2.6, (0.50, 0.35, 0.20))
    _seg(ctx, (-HL + 46, -19.2), (HL - 52, -13.4), 0.9, mix((0.5, 0.35, 0.2), LIGHT, 0.5), outline=False)
    _poly(ctx, [(-HL + 36, -20), (-HL + 46, -21), (-HL + 46, -15), (-HL + 36, -14)],
          (0.58, 0.42, 0.24), lw=1.1)


def _bow_eye(ctx):
    """Mắt thuyền ở mũi: đặc trưng thuyền Việt."""
    x, y = HL - 18, _top(0.86) + 11
    _circle(ctx, x, y, 4.2, (0.95, 0.9, 0.75), lw=1.4)
    _circle(ctx, x + 0.8, y, 2.0, (0.08, 0.05, 0.04), outline=False)
    _circle(ctx, x - 0.6, y - 1.2, 0.8, (1, 1, 1), outline=False)


# ---------------------------------------------------------------- cờ lái
def _flag(ctx, kit, ph):
    x0 = -HL + 22
    top = (x0, -150)
    _seg(ctx, (x0, -22), top, 3.2, (0.40, 0.27, 0.14))
    _seg(ctx, (x0 - 0.8, -24), (x0 - 0.8, -148), 0.9, mix((0.4, 0.27, 0.14), LIGHT, 0.45), outline=False)
    w = 5 * math.sin(TAU * ph)
    flag = hex2rgb(kit.get("mau_co", "#B71C1C"))
    ctx.move_to(top[0], top[1])
    ctx.curve_to(top[0] - 18, top[1] + w, top[0] - 36, top[1] - w, top[0] - 52, top[1] + w)
    ctx.line_to(top[0] - 52, top[1] + 38 + w)
    ctx.curve_to(top[0] - 36, top[1] + 38 - w, top[0] - 18, top[1] + 38 + w, top[0], top[1] + 36)
    ctx.close_path()
    _c(ctx, flag)
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _c(ctx, LIGHT, 0.2)
    ctx.move_to(top[0] - 2, top[1] + 2)
    ctx.line_to(top[0] - 50, top[1] + 2 + w)
    ctx.line_to(top[0] - 50, top[1] + 11 + w)
    ctx.line_to(top[0] - 2, top[1] + 11)
    ctx.close_path()
    ctx.fill()
    _c(ctx, (0.1, 0.0, 0.0), 0.25)
    ctx.move_to(top[0] - 2, top[1] + 28)
    ctx.line_to(top[0] - 50, top[1] + 30 + w)
    ctx.line_to(top[0] - 50, top[1] + 38 + w)
    ctx.line_to(top[0] - 2, top[1] + 36)
    ctx.close_path()
    ctx.fill()
    txt = kit.get("chu_tren_co") or ""
    if txt:
        ctx.select_font_face("Noto Serif CJK SC", 0, 1)
        ctx.set_font_size(16 if len(txt) <= 2 else 11)
        ext = ctx.text_extents(txt)
        ctx.move_to(top[0] - 26 - ext.width / 2, top[1] + 24)
        _c(ctx, (1, 0.92, 0.55))
        show_text_upright(ctx, txt)


# ---------------------------------------------------------------- người chèo & mái chèo
def _hand_local(ph):
    s = math.sin(TAU * ph)
    lean = 10 * s
    a, b = 60 + 35 * s, 20
    sh = _pt((0, -28), 180 + lean, 30)
    e = _pt(sh, a, 15)
    return _pt(e, a + b, 15)


def _rowers(ctx, kit, anim, ph):
    kit_r = dict(kit, mu="headwrap")
    for i, t in enumerate(CREW_X):
        phi = (ph + i * 0.11) % 1 if anim == "row" else 0.0
        ctx.save()
        ctx.translate(t * HL, ROWER_Y)
        draw_human(ctx, kit_r, "civilian", "row", phi, ROWER_SCALE)
        ctx.restore()


def _oars(ctx, ph):
    for i, t in enumerate(CREW_X):
        phi = (ph + i * 0.11) % 1
        s = math.sin(TAU * phi)
        h = _hand_local(phi)
        hx = t * HL + ROWER_SCALE * h[0]
        hy = ROWER_Y + ROWER_SCALE * h[1]
        end = (hx - 6 + 34 * s, 8.0)
        dx, dy = end[0] - hx, end[1] - hy
        ln = math.hypot(dx, dy) or 1.0
        d = (dx / ln, dy / ln)
        n = (-d[1], d[0])
        _seg(ctx, (hx, hy), end, 2.8, (0.50, 0.35, 0.20))
        tip = (end[0] + d[0] * 12, end[1] + d[1] * 12)
        _poly(ctx, [(end[0] + n[0] * 4, end[1] + n[1] * 4), (tip[0] + n[0] * 5, tip[1] + n[1] * 5),
                    (tip[0] + d[0] * 4, tip[1] + d[1] * 4), (tip[0] - n[0] * 5, tip[1] - n[1] * 5),
                    (end[0] - n[0] * 4, end[1] - n[1] * 4)], (0.58, 0.42, 0.24), lw=1.3)


def _front_wall(ctx, wood):
    ctx.save()
    _hull_path(ctx)
    ctx.clip()
    _c(ctx, shade(wood, 0.92))
    ctx.rectangle(-HL - 5, -14, L + 10, 34)
    ctx.fill()
    g = cairo.LinearGradient(0, -14, 0, 12)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.0)
    g.add_color_stop_rgba(1, 0.05, 0.02, 0.01, 0.5)
    ctx.set_source(g)
    ctx.rectangle(-HL - 5, -14, L + 10, 34)
    ctx.fill()
    # bóng người chèo đổ lên mạn trước
    for t in CREW_X:
        _ell(ctx, t * HL + 12, -12, 14, 3, (0.04, 0.02, 0.01), 0.35)
    ctx.restore()
    _hull_path(ctx)
    ctx.set_line_width(2.5)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _seg(ctx, (-HL + 8, _top(-0.95) + 1), (HL - 8, _top(0.95) + 1), 2.6,
         mix(WOOD, LIGHT, 0.4), outline=False)


def _submerge(ctx):
    ctx.save()
    _hull_path(ctx)
    ctx.clip()
    _c(ctx, WATER, 0.45)
    ctx.rectangle(-HL - 5, -4, L + 10, 30)
    ctx.fill()
    ctx.restore()


def _burn(ctx, ph):
    ctx.save()
    _hull_path(ctx)
    ctx.clip()
    _c(ctx, (0.08, 0.04, 0.02), 0.35)
    ctx.paint()
    ctx.restore()
    for i in range(7):
        x = -95 + i * 30
        flick = math.sin(ph * TAU * 3 + i * 1.9)
        y = -36 - (i % 2) * 10 - 4 * abs(flick)
        r = 9 + 4 * abs(math.sin(i * 2.3 + ph * TAU))
        _circle(ctx, x, y, r, (1.0, 0.55 + 0.25 * (i % 2), 0.10), outline=False)
        _circle(ctx, x + 2, y - 3, r * 0.5, (1.0, 0.9, 0.5), outline=False)


def _broken(ctx):
    _seg(ctx, (-22, -34), (-12, -2), 2.2, (0.12, 0.07, 0.04), outline=False)
    _seg(ctx, (-12, -2), (-16, 6), 1.8, (0.12, 0.07, 0.04), outline=False)
    ctx.save()
    _hull_path(ctx)
    ctx.clip()
    _c(ctx, WATER, 0.5)
    ctx.rectangle(-60, -22, 40, 30)
    ctx.fill()
    ctx.restore()


# ---------------------------------------------------------------- vẽ chính
def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    kit = kit or {}
    s = math.sin(TAU * ph)
    bob = 1.2 * s if anim != "row" else 0.6 * abs(s)
    wood = WOOD
    if state == "burning":
        wood = mix(WOOD, (0.22, 0.10, 0.05), 0.45)
    elif state == "broken":
        wood = shade(WOOD, 0.85)

    ctx.save()
    ctx.translate(0, bob)
    ctx.rotate(0.02 * s if anim == "row" else 0.0)
    if state == "broken":
        ctx.rotate(0.06)

    _shadow(ctx)
    _ripples(ctx, ph)
    _hull(ctx, wood)
    _interior(ctx)
    _cargo(ctx)
    if anim != "row":
        _rest_oar(ctx)
    _rowers(ctx, kit, anim, ph)
    _front_wall(ctx, wood)
    _bow_eye(ctx)
    _submerge(ctx)
    _waterline(ctx, ph)
    if state == "burning":
        _burn(ctx, ph)
    elif state == "broken":
        _broken(ctx)
    _flag(ctx, kit, ph)
    if anim == "row":
        _oars(ctx, ph)
    ctx.restore()
