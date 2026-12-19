# -*- coding: utf-8 -*-
"""CV16 – Thuyền độc mộc (phương tiện, nhà Trần, P07).
Gốc (0,0) = điểm chạm mặt nước ở giữa thân; mũi hướng sang phải; 100 đơn vị = 1,8 m.
Chỉ dùng math + cairo + engine.rig (không đọc file, không mạng, không random toàn cục)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, draw_human

META = {"id": "CV16", "ten": "Thuyền độc mộc", "length_m": 4.7, "kind": "vehicle"}

TAU = math.tau
L = 260.0            # dài thân ≈ 4,7 m (2–4 người chèo)
HL = L / 2
WOOD = (0.46, 0.31, 0.18)
WOOD_IN = (0.27, 0.17, 0.09)
PLANK = (0.60, 0.42, 0.24)
ROPE = (0.80, 0.70, 0.45)
WATER = (0.20, 0.42, 0.52)
CREW_X = (-0.55, 0.0, 0.55)   # vị trí ghế (theo t = x / HL)
ROWER_Y = 10.0                # gốc người chèo nằm trong lòng thuyền
ROWER_SCALE = 0.85


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


# ---------------------------------------------------------------- hình học thân
def _yc(t):   # đường tâm: đuôi và mũi vểnh lên
    return -15 - 14 * t ** 4


def _th(t):   # nửa bề dày: dày ở giữa, thon ở hai đầu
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
    """Bóng đổ trên mặt nước: ánh sáng chính từ phía trên bên trái nên bóng lệch về bên phải."""
    ctx.save()
    ctx.translate(16, 3)
    ctx.scale(1.0, 0.09)
    ctx.arc(0, 0, HL + 24, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()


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


# ---------------------------------------------------------------- nội thất
def _interior(ctx):
    _poly(ctx, _interior_pts(), WOOD_IN, lw=1.5)
    # ghế ngang (thwart) đỡ người chèo
    for t in CREW_X:
        x = t * HL
        y0 = _top(t) + 2.5
        y1 = y0 + _th(t) * 0.85
        _poly(ctx, [(x - 3, y0), (x + 3, y0), (x + 3, y1), (x - 3, y1)], PLANK, lw=1.2)
        _seg(ctx, (x - 1, y0 + 2), (x - 1, y1 - 2), 0.8, shade(PLANK, 0.7), outline=False)


def _cargo(ctx):
    # sào tre gác ngang lòng thuyền phía lái
    _seg(ctx, (-112, -30), (-78, -20), 3.2, (0.55, 0.52, 0.25))
    _seg(ctx, (-110, -29), (-106, -29), 4, (0.35, 0.45, 0.2), outline=False)
    # giỏ đan tre
    basket = [(-104, -31), (-88, -31), (-85, -18), (-107, -18)]
    _poly(ctx, basket, (0.66, 0.52, 0.30), lw=1.6)
    for k in range(1, 4):
        y = -31 + k * 3.2
        _seg(ctx, (-105.5, y), (-86.5, y), 0.9, (0.42, 0.30, 0.15), outline=False)
    # lưới cuộn gọn
    _circle(ctx, -70, -20, 7, (0.55, 0.55, 0.52), lw=1.5)
    for r in (3.5,):
        ctx.arc(-70, -20, r, 0, TAU)
        ctx.set_line_width(0.8)
        _c(ctx, (0.30, 0.30, 0.28))
        ctx.stroke()
    # dây thừng cuộn ở mũi
    ctx.arc(HL - 16, -26, 5, 0.3, TAU - 0.3)
    ctx.set_line_width(2.2)
    _c(ctx, OUTLINE)
    ctx.stroke_preserve()
    ctx.set_line_width(1.1)
    _c(ctx, ROPE)
    ctx.stroke()


# ---------------------------------------------------------------- cờ lái
def _flag(ctx, kit, ph):
    x0 = -HL + 22
    top = (x0, -150)
    _seg(ctx, (x0, -22), top, 3.2, (0.40, 0.27, 0.14))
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
    txt = kit.get("chu_tren_co") or ""
    if txt:
        ctx.select_font_face("Noto Serif CJK SC", 0, 1)
        ctx.set_font_size(16 if len(txt) <= 2 else 11)
        ext = ctx.text_extents(txt)
        ctx.move_to(top[0] - 26 - ext.width / 2, top[1] + 24)
        _c(ctx, (1, 0.92, 0.55))
        ctx.show_text(txt)


# ---------------------------------------------------------------- người chèo & mái chèo
def _hand_local(ph):
    """Vị trí tay (tọa độ cục bộ người chèo) — khớp với pose('row') trong engine.rig."""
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


# ---------------------------------------------------------------- thân + ánh sáng
def _hull(ctx, wood):
    _poly(ctx, _hull_pts(), wood, lw=2.5)
    # ánh sáng từ trên trái: mép trên được sáng nhẹ
    ctx.save()
    _hull_path(ctx)
    ctx.clip()
    ctx.set_source_rgba(1, 0.92, 0.75, 0.12)
    ctx.rectangle(-HL - 5, -42, L + 10, 16)
    ctx.fill()
    ctx.restore()


def _front_wall(ctx, wood):
    """Mặt trước che phần chân người chèo, tạo cảm giác đang ngồi trong lòng thuyền."""
    ctx.save()
    _hull_path(ctx)
    ctx.clip()
    _c(ctx, shade(wood, 0.92))
    ctx.rectangle(-HL - 5, -14, L + 10, 34)
    ctx.fill()
    ctx.restore()
    _hull_path(ctx)
    ctx.set_line_width(2.5)
    _c(ctx, OUTLINE)
    ctx.stroke()
    # mép thuyền (gunwale) sáng hơn
    _seg(ctx, (-HL + 8, _top(-0.95) + 1), (HL - 8, _top(0.95) + 1), 2.6,
         mix(WOOD, (1, 1, 1), 0.25), outline=False)


def _submerge(ctx):
    """Phần đáy ngập nước: lớp nước xanh mờ phủ trong phạm vi thân."""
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
    _rowers(ctx, kit, anim, ph)
    _front_wall(ctx, wood)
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
