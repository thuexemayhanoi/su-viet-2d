# -*- coding: utf-8 -*-
"""CV15 - Thuyền nhẹ Việt (boat_light), đạo cụ phương tiện thủy chiến, kiểu cắt giấy 2D bằng cairo.

Gốc tọa độ = điểm đường nước giữa thân thuyền. Thuyền quay mũi sang phải.
Đơn vị: 100 = 1,8 m. Ánh sáng: mặt trời phía trên-trái, bóng đổ về phải-dưới.
Chỉ dùng cairo, math và các hàm tiện ích của engine.rig."""
import math
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE, draw_human, show_text_upright

META = {"id": "CV15", "ten": "Thuyền nhẹ Việt", "length_m": 9.7, "kind": "vehicle"}

TAU = math.tau
CREW = 14
HULL_WOOD = (0.50, 0.34, 0.20)
INNER_WOOD = (0.24, 0.16, 0.09)
INNER_DEEP = (0.12, 0.08, 0.05)
MAST_WOOD = (0.42, 0.28, 0.15)
OAR_WOOD = (0.66, 0.50, 0.30)
BURNT = (0.12, 0.09, 0.07)
SUN_RIM = (1.0, 0.90, 0.66)
SHADOW_RGB = (0.0, 0.03, 0.05)
THWARTS = (-200, -130, -60, 10, 80, 150, 210)
HAN_NUM = {"Trần": "陳", "Lý": "李", "Lê": "黎", "Đinh": "丁", "Ngô": "吳", "Hồ": "胡"}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _hull_path(ctx):
    """Đường bao thân thuyền: đuôi thấp, mũi vểnh cao, mạn hơi cong."""
    ctx.new_path()
    ctx.move_to(-262, -52)
    ctx.curve_to(-258, -10, -200, 8, -120, 10)
    ctx.curve_to(0, 12, 120, 10, 200, -8)
    ctx.curve_to(240, -18, 262, -40, 282, -74)
    ctx.line_to(266, -72)
    ctx.curve_to(252, -56, 236, -50, 210, -48)
    ctx.curve_to(120, -42, -100, -42, -248, -46)
    ctx.close_path()


def _ellipse(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.new_path()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    ctx.fill()


def _shadow(ctx, sink, state):
    """Bóng đổ mặt nước: lệch phải-dưới theo nắng; tiếp xúc sát đáy đậm nhất."""
    k = 0.6 if state == "broken" else 1.0
    _ellipse(ctx, 30, 9 + sink * 0.3, 300 * k, 12, SHADOW_RGB, 0.20)
    _ellipse(ctx, 14, 6 + sink * 0.2, 240 * k, 6, SHADOW_RGB, 0.30)
    _ellipse(ctx, -4, 4 + sink * 0.2, 258, 3.5, (0.02, 0.03, 0.04), 0.55)


def _reflection(ctx, state):
    """Phản chiếu mờ, lật qua mặt nước và cắt trong dải nước."""
    if state == "broken":
        return
    ctx.save()
    ctx.new_path()
    ctx.rectangle(-300, 10, 600, 22)
    ctx.clip()
    ctx.translate(0, 12)
    ctx.scale(1, -0.25)
    _hull_path(ctx)
    _c(ctx, HULL_WOOD, 0.20)
    ctx.fill()
    ctx.restore()


def _surface(ctx, ph):
    """Gợn sóng: đường sáng và vệt tối xen kẽ, mờ dần ở hai đầu."""
    x = -290.0
    while x <= 290.0:
        y = 2.2 * math.sin(TAU * (x / 420.0 + ph))
        a = max(0.0, 0.6 * (1 - abs(x) / 320.0))
        ctx.new_path()
        ctx.set_line_width(1.8)
        _c(ctx, (0.90, 0.97, 1.0), a)
        ctx.move_to(x, y + 1.0)
        ctx.line_to(x + 34, 2.2 * math.sin(TAU * ((x + 34) / 420.0 + ph)) + 1.0)
        ctx.stroke()
        ctx.new_path()
        _c(ctx, (0.05, 0.14, 0.20), a * 0.6)
        ctx.set_line_width(1.2)
        ctx.move_to(x + 12, y + 4.0)
        ctx.line_to(x + 40, y + 4.0)
        ctx.stroke()
        x += 46.0


def _hull_shade(ctx, base):
    """Dải nắng trên mạn, dải giữa, terminator sắc và khe ván."""
    ctx.save()
    _hull_path(ctx)
    ctx.clip()
    ctx.new_path()
    ctx.move_to(-300, -62); ctx.line_to(300, -86); ctx.line_to(300, -66); ctx.line_to(-300, -40)
    ctx.close_path()
    _c(ctx, mix(base, SUN_RIM, 0.38), 0.95)
    ctx.fill()
    ctx.new_path()
    ctx.move_to(-300, -26); ctx.line_to(300, -44); ctx.line_to(300, 30); ctx.line_to(-300, 30)
    ctx.close_path()
    _c(ctx, shade(base, 0.58), 0.92)
    ctx.fill()
    for i in range(1, 4):
        y0 = -42 + i * 9
        ctx.new_path()
        ctx.move_to(-260, y0 + 2); ctx.line_to(270, y0 - 4)
        ctx.set_line_width(1.1); _c(ctx, shade(base, 0.45), 0.85); ctx.stroke()
        ctx.new_path()
        ctx.move_to(-260, y0 + 3); ctx.line_to(270, y0 - 3)
        ctx.set_line_width(0.8); _c(ctx, SUN_RIM, 0.22); ctx.stroke()
    ctx.restore()


def _hull(ctx, kit, state):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    base = HULL_WOOD if state != "burning" else mix(HULL_WOOD, BURNT, 0.45)
    _hull_path(ctx)
    _c(ctx, base)
    ctx.fill()
    _hull_shade(ctx, base)
    _hull_path(ctx)
    ctx.set_line_width(2.5)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _seg(ctx, (-248, -46), (266, -71), 3.2, trim)
    _seg(ctx, (-236, -49), (250, -66), 1.4, SUN_RIM, outline=False)
    _poly(ctx, [(-262, -54), (-250, -54), (-248, -30), (-262, -34)], shade(base, 0.8), lw=1.5)
    _circle(ctx, 270, -70, 4, trim, lw=1)
    if state == "burning":
        for k, x in enumerate((-190, -90, 10, 120, 200)):
            cy = -30 - (6 * k) % 14
            _c(ctx, (0.08, 0.05, 0.03), 0.35)
            ctx.new_path()
            ctx.arc(x, cy, 16, 0, TAU); ctx.fill()
    elif state == "broken":
        _poly(ctx, [(58, -30), (84, -34), (80, -14), (56, -16)], (0.08, 0.05, 0.03), outline=False)
        _seg(ctx, (-30, -34), (14, -8), 2, (0.06, 0.04, 0.02), outline=False)


def _interior(ctx):
    """Lòng thuyền: mạn xa nhận nắng, đáy sâu tối, băng ngang có mặt sáng và bóng đổ."""
    ctx.save()
    _hull_path(ctx)
    ctx.clip()
    ctx.new_path()
    ctx.move_to(-250, -44); ctx.line_to(-100, -40); ctx.line_to(100, -39)
    ctx.line_to(240, -50); ctx.line_to(214, -24); ctx.line_to(0, -20)
    ctx.line_to(-200, -26); ctx.line_to(-244, -30)
    ctx.close_path()
    _c(ctx, INNER_WOOD)
    ctx.fill()
    # đáy sâu: dải tối ở gần sàn thuyền, bóng đổ từ mạn gần
    ctx.new_path()
    ctx.move_to(-250, -30); ctx.line_to(240, -32); ctx.line_to(214, -20); ctx.line_to(-244, -22)
    ctx.close_path()
    _c(ctx, INNER_DEEP, 0.75)
    ctx.fill()
    # mạn xa: nhận nắng từ trên-trái
    ctx.new_path()
    ctx.move_to(-250, -46); ctx.line_to(240, -52); ctx.line_to(240, -43); ctx.line_to(-250, -38)
    ctx.close_path()
    _c(ctx, mix(HULL_WOOD, SUN_RIM, 0.18), 0.85)
    ctx.fill()
    # bóng mạn gần đổ xuống lòng
    ctx.new_path()
    ctx.move_to(-250, -40); ctx.line_to(240, -44); ctx.line_to(240, -30); ctx.line_to(-250, -30)
    ctx.close_path()
    _c(ctx, (0.0, 0.0, 0.0), 0.30)
    ctx.fill()
    for x in THWARTS:
        ctx.new_path()
        _c(ctx, (0, 0, 0), 0.38)
        ctx.rectangle(x - 12, -26, 30, 4); ctx.fill()
        _poly(ctx, [(x - 15, -35), (x + 15, -36), (x + 15, -29), (x - 15, -28)], (0.60, 0.44, 0.27), lw=1.2)
        _seg(ctx, (x - 14, -35.2), (x + 14, -36.2), 1.2, SUN_RIM, outline=False)
        _seg(ctx, (x - 14, -29.4), (x + 14, -29.6), 1.0, shade((0.6, 0.44, 0.27), 0.5), outline=False)
    ctx.restore()


def _props(ctx, kit):
    """Bầu nước, bao gạo, cuộn dây mũi thuyền; rim light từ trên-trái."""
    gourd = (0.62, 0.48, 0.24)
    _ellipse(ctx, -230, -30, 9, 3, (0, 0, 0), 0.30)
    _circle(ctx, -238, -42, 8, gourd, lw=1.5)
    _circle(ctx, -238, -53, 3.6, gourd, lw=1.2)
    _seg(ctx, (-236, -40), (-232, -36), 1.2, SUN_RIM, outline=False)
    sack = (0.84, 0.76, 0.56)
    _ellipse(ctx, -173, -28, 11, 3, (0, 0, 0), 0.30)
    _poly(ctx, [(-190, -33), (-171, -33), (-168, -46), (-174, -52), (-188, -50), (-192, -44)], sack, lw=1.4)
    _seg(ctx, (-186, -49), (-173, -49), 1.2, shade(sack, 0.6), outline=False)
    _seg(ctx, (-184, -42), (-178, -40), 1.4, SUN_RIM, outline=False)
    for r in (8, 5):
        ctx.save()
        ctx.new_path()
        ctx.translate(222, -40)
        ctx.scale(1, 0.45)
        ctx.arc(0, 0, r, 0, TAU)
        ctx.restore()
        ctx.set_line_width(2)
        _c(ctx, (0.78, 0.64, 0.38))
        ctx.stroke()
    _ellipse(ctx, 230, -34, 10, 2.5, (0, 0, 0), 0.28)


def _crew_x(i):
    return -205 + i * (395.0 / (CREW - 1))


def _crew(ctx, kit, anim, ph, state):
    rowing = anim in ("row", "turn") and state != "broken"
    for i in range(CREW):
        x = _crew_x(i)
        phase = ph + i * 0.07
        if anim == "turn" and i % 2 == 1:
            phase = (-ph + i * 0.07) % 1.0
        if state == "broken":
            phase = 0.25
        _ellipse(ctx, x + 12, -29, 12, 3, (0, 0, 0), 0.30)
        ctx.save()
        ctx.translate(x, -34)
        draw_human(ctx, kit, "civilian", "row", (phase % 1.0) if rowing else 0.25, 0.92)
        ctx.restore()


def _oars(ctx, anim, ph, state):
    rowing = anim in ("row", "turn") and state != "broken"
    for i in range(CREW):
        ox = _crew_x(i) + 4
        oy = -44
        phase = ph + i * 0.07
        if anim == "turn" and i % 2 == 1:
            phase = (-ph + i * 0.07) % 1.0
        if rowing:
            pull = math.cos(TAU * phase)
            end = (ox + 20 + 28 * pull, 6 if pull > -0.3 else -18)
        else:
            end = (ox + 16, -66 - 3 * math.sin(TAU * ph))
        _seg(ctx, (ox, oy), end, 2.8, OAR_WOOD)
        bx, by = end
        _poly(ctx, [(bx - 7, by + 1), (bx + 8, by - 1), (bx + 6, by + 5), (bx - 5, by + 6)],
              shade(OAR_WOOD, 0.85), lw=1.2)


def _mast_flag(ctx, kit, ph):
    flag_rgb = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    base_x, base_y = -140, -24
    top_x, top_y = -140, -208
    # bóng cột buồm đổ về phải-dưới
    _seg(ctx, (base_x + 8, base_y + 2), (top_x + 14, top_y + 4), 5, (0.0, 0.0, 0.0), outline=False)
    _seg(ctx, (base_x, base_y), (top_x, top_y), 6, MAST_WOOD)
    _seg(ctx, (top_x - 1.5, top_y), (top_x - 1.5, base_y), 1.4, SUN_RIM, outline=False)
    _seg(ctx, (top_x - 8, top_y + 14), (top_x + 8, top_y + 14), 3, MAST_WOOD)
    _seg(ctx, (top_x, top_y + 6), (262, -68), 0.9, (0.25, 0.18, 0.10), outline=False)
    _seg(ctx, (top_x, top_y + 6), (-262, -54), 0.9, (0.25, 0.18, 0.10), outline=False)
    w = 6 * math.sin(TAU * ph)
    fw, fh = 70, 48
    ctx.new_path()
    ctx.move_to(top_x, top_y)
    ctx.curve_to(top_x - 22, top_y + w, top_x - 44, top_y - w, top_x - fw, top_y + w)
    ctx.line_to(top_x - fw, top_y + fh + w)
    ctx.curve_to(top_x - 44, top_y + fh - w, top_x - 22, top_y + fh + w, top_x, top_y + fh)
    ctx.close_path()
    _c(ctx, flag_rgb)
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _seg(ctx, (top_x - fw + 2, top_y + fh + w - 1), (top_x - 2, top_y + fh - 1), 2.5, trim, outline=False)
    han = HAN_NUM.get(kit.get("chu_tren_co") or "", "")
    if han:
        ctx.select_font_face("Noto Serif CJK SC", 0, 1)
        ctx.set_font_size(28)
        ext = ctx.text_extents(han)
        cx = top_x - fw / 2 + 2 + w * 0.2
        cy = top_y + fh / 2 + w * 0.3
        ctx.move_to(cx - ext.width / 2 - ext.x_bearing, cy - ext.height / 2 - ext.y_bearing)
        _c(ctx, (1.0, 0.92, 0.55))
        show_text_upright(ctx, han)
    _poly(ctx, [(200, -72), (226, -68 + 2 * math.sin(TAU * ph)), (200, -62)], flag_rgb, lw=1)


def _fire(ctx, ph):
    for k, x in enumerate((-190, -80, 20, 130, 200)):
        flick = math.sin(TAU * ph * 2 + k * 1.7)
        r = 12 + 5 * flick
        _c(ctx, (1.0, 0.45, 0.1), 0.85)
        ctx.new_path(); ctx.arc(x, -62 - 3 * flick, r + 4, 0, TAU); ctx.fill()
        _c(ctx, (1.0, 0.85, 0.3), 0.95)
        ctx.new_path(); ctx.arc(x, -58 - 3 * flick, r * 0.5, 0, TAU); ctx.fill()
    for k in range(6):
        t = (ph + k / 6.0) % 1.0
        x = -120 + 40 * k + 18 * math.sin(TAU * t)
        y = -120 - 170 * t
        _c(ctx, (0.35, 0.33, 0.32), 0.45 * (1 - t))
        ctx.new_path(); ctx.arc(x, y, 10 + 22 * t, 0, TAU); ctx.fill()


def _splash(ctx, ph, state):
    if state == "broken":
        for k in range(5):
            t = (ph + k / 5.0) % 1.0
            x = 230 + 15 * k * t
            y = -4 - 20 * math.sin(math.pi * t)
            _c(ctx, (0.95, 0.98, 1.0), 0.8 * (1 - t))
            ctx.new_path(); ctx.arc(x, y, 4 - 2 * t, 0, TAU); ctx.fill()
    else:
        off = 30 * ph
        ctx.new_path()
        ctx.set_line_width(2)
        _c(ctx, (0.92, 0.97, 1.0), 0.55)
        ctx.move_to(-282 - off, 4)
        ctx.curve_to(-310 - off, 8, -330 - off, 2, -352 - off, 4)
        ctx.stroke()


def _water_tint(ctx):
    """Phần thân ngập nước bị ánh xanh làm mờ dần xuống."""
    ctx.save()
    ctx.new_path()
    ctx.rectangle(-300, 4, 600, 18)
    ctx.clip()
    _hull_path(ctx)
    ctx.clip()
    ctx.new_path()
    ctx.rectangle(-300, 4, 600, 18)
    _c(ctx, (0.16, 0.34, 0.46), 0.42)
    ctx.fill()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ thuyền nhẹ Việt. Gốc = điểm đường nước giữa thân.
    anim: idle | row | turn ; state: normal | burning | broken."""
    kit = kit or {}
    ph = ph % 1.0
    bob = 0.0 if state == "broken" else 1.2 * math.sin(TAU * ph)
    sink = 10.0 if state == "broken" else 0.0
    tilt = 4.5 if state == "broken" else (2.0 * math.sin(TAU * ph) if anim == "turn" else 0.0)

    ctx.save()
    _shadow(ctx, sink, state)
    _reflection(ctx, state)
    _surface(ctx, ph)
    ctx.translate(0, bob + sink)
    ctx.rotate(math.radians(tilt))

    _splash(ctx, ph, state if state == "broken" else anim)
    _hull(ctx, kit, state)
    _interior(ctx)
    _props(ctx, kit)
    _mast_flag(ctx, kit, ph)
    _crew(ctx, kit, anim, ph, state)
    _seg(ctx, (-246, -44), (262, -64), 5, shade(HULL_WOOD, 0.9))
    _seg(ctx, (-244, -38), (258, -57), 1.4, SUN_RIM, outline=False)
    _oars(ctx, anim, ph, state)
    _water_tint(ctx)
    if state == "burning":
        _fire(ctx, ph)
    ctx.restore()
