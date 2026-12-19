# -*- coding: utf-8 -*-
"""CV16 - Thuyền độc mộc (phương tiện, phim P07), rev 2. Vẽ bằng cairo theo kiểu cắt giấy 2D.

Gốc tọa độ = điểm chạm mặt nước ở giữa thuyền. Hướng mũi sang phải. 100 đơn vị = 1,8 m.
Thân thuyền dài ~276 đơn vị (~5 m). Nguồn sáng chính từ phía trên bên trái: mạn trái sáng,
mạn phải tối, bóng đổ lệch về phải. Chỉ dùng math, random (Random cố định), cairo và engine.rig."""
import math
import random
import cairo
from engine.rig import draw_human, hex2rgb, shade, mix, OUTLINE

TAU = math.tau
META = {"id": "CV16", "ten": "Thuyền độc mộc", "length_m": 4.97, "kind": "vehicle"}

WOOD = (0.50, 0.34, 0.19)
WOOD_LIT = mix(WOOD, (1.0, 0.92, 0.72), 0.32)
WOOD_DARK = shade(WOOD, 0.58)
INNER = (0.27, 0.18, 0.11)
INNER_LIT = mix(INNER, (1.0, 0.85, 0.6), 0.22)
WATER_TINT = (0.20, 0.42, 0.48)
ROW_SPACING = 60


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _line(ctx, p, q, w, rgb, outline=True):
    ctx.set_line_cap(1)
    if outline:
        ctx.set_line_width(w + 2.5)
        _c(ctx, OUTLINE)
        ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    ctx.set_line_width(w)
    _c(ctx, rgb)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _fillp(ctx, pts, rgb, lw=1.8):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb)
    ctx.fill_preserve()
    _c(ctx, OUTLINE)
    ctx.set_line_width(lw)
    ctx.stroke()


def _ellipse(ctx, x, y, rx, ry, rgb, a=1.0):
    """Bóng và chi tiết phẳng, không viền."""
    ctx.save()
    ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    ctx.fill()


def _oellipse(ctx, x, y, rx, ry, rgb, lw=1.4):
    """Ellipse có viền nâu sẫm, dùng cho đạo cụ."""
    ctx.save()
    ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb); ctx.fill_preserve()
    _c(ctx, OUTLINE); ctx.set_line_width(lw); ctx.stroke()


def _disc(ctx, x, y, r, rgb, a=1.0):
    ctx.arc(x, y, r, 0, TAU)
    _c(ctx, rgb, a)
    ctx.fill()


def _odisc(ctx, x, y, r, rgb, lw=1.5):
    ctx.arc(x, y, r, 0, TAU)
    _c(ctx, rgb); ctx.fill_preserve()
    _c(ctx, OUTLINE); ctx.set_line_width(lw); ctx.stroke()


def _sil(ctx):
    """Đường bao thân thuyền độc mộc: mép trên hơi cong, mũi và lái vểnh."""
    ctx.new_path()
    ctx.move_to(-138, -40)
    ctx.curve_to(-100, -29, -50, -23, 0, -22)
    ctx.curve_to(50, -23, 100, -29, 138, -42)
    ctx.curve_to(120, -16, 80, 8, 0, 8)
    ctx.curve_to(-80, 8, -120, -16, -138, -40)
    ctx.close_path()


def _gradient():
    """Khối sáng: trái-trên sáng, phải-dưới tối."""
    lg = cairo.LinearGradient(-110, -30, 110, 8)
    lg.add_color_stop_rgb(0.0, *WOOD_LIT)
    lg.add_color_stop_rgb(0.35, *WOOD)
    lg.add_color_stop_rgb(1.0, *WOOD_DARK)
    return lg


def _rim(ctx):
    ctx.move_to(-138, -40)
    ctx.curve_to(-100, -29, -50, -23, 0, -22)
    ctx.curve_to(50, -23, 100, -29, 138, -42)


def _planks(ctx):
    """Vân ván dọc thân, lệch theo đường cong mạn."""
    for k, yy in enumerate((-17, -11, -5, 1)):
        _line(ctx, (-130, yy - 2), (130, yy - 2 - 0.5 * k), 0.9, WOOD_DARK, outline=False)


def _seat_x(i, n):
    return (i - (n - 1) / 2) * ROW_SPACING


def _interior(ctx):
    """Lòng thuyền: vách trong sáng bên trái, tối bên phải, có ván sàn."""
    ctx.rectangle(-200, -60, 400, 58); _c(ctx, INNER); ctx.fill()
    # vách trong bên trái nhận sáng từ trên trái
    lg = cairo.LinearGradient(-140, 0, 140, 0)
    lg.add_color_stop_rgba(0.0, INNER_LIT[0], INNER_LIT[1], INNER_LIT[2], 0.75)
    lg.add_color_stop_rgba(0.5, 0, 0, 0, 0.0)
    lg.add_color_stop_rgba(1.0, 0, 0, 0, 0.55)
    ctx.rectangle(-200, -60, 400, 58); ctx.set_source(lg); ctx.fill()
    # ván sàn: các đường ván song song mạn
    for yy in (-44, -36, -30):
        _line(ctx, (-132, yy), (132, yy + 1), 0.9, shade(INNER, 0.6), outline=False)
    # mép trên hắt bóng xuống lòng thuyền
    lg2 = cairo.LinearGradient(0, -22, 0, -6)
    lg2.add_color_stop_rgba(0.0, 0, 0, 0, 0.7)
    lg2.add_color_stop_rgba(1.0, 0, 0, 0, 0.0)
    ctx.rectangle(-200, -22, 400, 16); ctx.set_source(lg2); ctx.fill()


def _props(ctx, ph):
    """Đạo cụ có viền rõ, đặt ở lái (x<-90) và mũi (x>90), đổ bóng sang phải."""
    # bóng đổ của đạo cụ lên sàn (nguồn trái-trên nên bóng lệch phải)
    _ellipse(ctx, -98, -8, 14, 3, (0, 0, 0), 0.35)
    _ellipse(ctx, -80, -6, 13, 3, (0, 0, 0), 0.35)
    _ellipse(ctx, 118, -6, 20, 3.5, (0, 0, 0), 0.35)
    # bầu nước bằng vỏ bầu khô, buộc dây
    _oellipse(ctx, -106, -17, 9, 8, (0.80, 0.66, 0.36))
    _disc(ctx, -109, -21, 2.6, (1, 0.95, 0.78), 0.8)
    _line(ctx, (-114, -24), (-100, -24), 1.8, (0.30, 0.22, 0.12), outline=False)
    # cuộn dây thừng: nhiều vòng có viền
    _oellipse(ctx, -84, -9, 12, 6, (0.66, 0.56, 0.32))
    _oellipse(ctx, -84, -9, 7.5, 3.4, (0.45, 0.34, 0.18), lw=1.0)
    _oellipse(ctx, -84, -9, 3.5, 1.5, (0.66, 0.56, 0.32), lw=1.0)
    # gàu tát nước bằng gỗ, hình bán nguyệt
    ctx.arc(-66, -14, 8, 0, math.pi)
    ctx.close_path()
    _c(ctx, WOOD_LIT); ctx.fill_preserve(); _c(ctx, OUTLINE); ctx.set_line_width(1.5); ctx.stroke()
    _line(ctx, (-74, -14), (-58, -14), 1.2, WOOD_DARK, outline=False)
    # mái chèo phụ gác ngang sàn, đầu nhô qua mạn trái
    _line(ctx, (-134, -15), (-78, -12), 4.0, (0.42, 0.30, 0.16))
    _fillp(ctx, [(-80, -16), (-68, -12), (-80, -8), (-86, -11)], WOOD_LIT, lw=1.2)
    # giỏ đan cá ở mũi: thân giỏ có ô đan
    _fillp(ctx, [(96, -26), (128, -26), (124, -6), (100, -6)], (0.62, 0.48, 0.26), lw=1.6)
    for k in range(1, 4):
        _line(ctx, (96 + k * 8, -26), (100 + k * 8, -6), 0.9, (0.36, 0.26, 0.14), outline=False)
    for k in range(1, 3):
        _line(ctx, (99, -26 + k * 7), (125, -26 + k * 7), 0.9, (0.36, 0.26, 0.14), outline=False)
    _line(ctx, (96, -26), (128, -26), 1.2, WOOD_LIT, outline=False)
    # cá trong giỏ: hai đốm bạc
    _oellipse(ctx, 108, -17, 4.5, 2.2, (0.78, 0.80, 0.82), lw=1.0)
    _oellipse(ctx, 118, -14, 4.0, 2.0, (0.70, 0.74, 0.76), lw=1.0)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal", crew=3):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    flag = hex2rgb(kit.get("mau_co", "#B71C1C"))
    rowing = anim in ("row", "paddle", "walk", "run", "attack")
    n = max(2, min(4, int(crew)))
    if state == "broken":
        n = min(n, 3)
    s = math.sin(TAU * ph)

    # ---- bóng đổ trên mặt nước: lệch phải (ánh sáng trái)
    _ellipse(ctx, 14, 7, 150, 9, (0.05, 0.06, 0.07), 0.28)
    _ellipse(ctx, -2, 6, 116, 6.5, (0.03, 0.04, 0.05), 0.36)
    _ellipse(ctx, 0, 7, 128, 3.5, (0.02, 0.03, 0.04), 0.38)
    for x0, x1, yy, a in ((-120, -92, 11, 0.22), (96, 118, 11, 0.20), (-60, -30, 13, 0.14)):
        _ellipse(ctx, (x0 + x1) / 2, yy, (x1 - x0) / 2, 1.1, (1, 1, 1), a)

    # ---- nhún và lắc theo nước
    bob = (1.6 if rowing else 0.8) * s
    roll = math.radians((0.6 if rowing else 1.2) * math.sin(TAU * ph * (2 if rowing else 1)))
    ctx.save()
    ctx.translate(0, bob)
    ctx.rotate(roll)
    if state == "broken":
        ctx.rotate(math.radians(8))
        ctx.translate(-6, 4)

    # ---- lòng thuyền, ván, ván ngang, đạo cụ
    ctx.save()
    _sil(ctx); ctx.clip()
    ctx.set_source(_gradient()); ctx.paint()
    _interior(ctx)
    _planks(ctx)
    for i in range(n):
        x = _seat_x(i, n)
        # bóng ván ngang đổ xuống sàn, lệch phải
        _ellipse(ctx, x + 10, -4, 24, 4, (0, 0, 0), 0.45)
        _fillp(ctx, [(x - 26, -18), (x + 26, -18), (x + 26, -13), (x - 26, -13)], WOOD_LIT, lw=1.2)
        _line(ctx, (x - 24, -16.5), (x + 24, -16.5), 0.9, (1, 0.97, 0.85), outline=False)
    _props(ctx, ph)
    ctx.restore()

    # ---- mép trên (gunwale) sáng ở phía nguồn sáng
    ctx.new_path(); _rim(ctx)
    _c(ctx, WOOD_LIT); ctx.set_line_width(4.5); ctx.stroke()
    ctx.new_path(); ctx.move_to(-136, -41); ctx.curve_to(-100, -31, -50, -25, 0, -24)
    _c(ctx, (1, 0.97, 0.85), 0.55); ctx.set_line_width(1.2); ctx.stroke()

    # ---- người chèo ngồi trong lòng thuyền, đổ bóng lên sàn
    anim_r = "row" if rowing else "idle"
    for i in range(n):
        x = _seat_x(i, n)
        _ellipse(ctx, x + 12, 4, 12, 2.5, (0, 0, 0), 0.30)
        ctx.save()
        ctx.translate(x, 8)
        draw_human(ctx, kit, "civilian", anim_r, (ph + i * 0.17) % 1, 0.8, seated=True)
        ctx.restore()

    # ---- thân gần (che chân người chèo) + dải màu kit
    ctx.save()
    _sil(ctx); ctx.clip()
    ctx.rectangle(-200, -10, 400, 40); ctx.clip()
    ctx.set_source(_gradient()); ctx.paint()
    lg3 = cairo.LinearGradient(0, -12, 0, 8)
    lg3.add_color_stop_rgba(0.0, 0, 0, 0, 0.0)
    lg3.add_color_stop_rgba(1.0, 0.03, 0.02, 0.01, 0.45)
    ctx.rectangle(-200, -10, 400, 40); ctx.set_source(lg3); ctx.fill()
    ctx.rectangle(-200, -8, 400, 4); _c(ctx, trim); ctx.fill()
    ctx.restore()

    # ---- viền ngoài
    _sil(ctx); _c(ctx, OUTLINE); ctx.set_line_width(2.5); ctx.stroke()

    # ---- phần chìm dưới nước
    ctx.save()
    _sil(ctx); ctx.clip()
    ctx.rectangle(-200, 0, 400, 40); _c(ctx, WATER_TINT, 0.35); ctx.fill()
    ctx.restore()

    # ---- mái chèo: cán có tay nắm, lưỡi có viền, bóng trên nước
    for i in range(n):
        x = _seat_x(i, n)
        th_deg = (62 + 10 * math.sin(TAU * ph + i * 0.6)) if rowing else 100
        th = math.radians(th_deg)
        d = (math.sin(th), math.cos(th))
        nrm = (-d[1], d[0])
        p0 = (x + 10, -20)
        tip = (p0[0] + 48 * d[0], p0[1] + 48 * d[1])
        _ellipse(ctx, tip[0] + 6, 9, 7, 1.6, (0, 0, 0), 0.25)
        _line(ctx, p0, tip, 3, WOOD)
        _fillp(ctx, [(tip[0] + d[0] * 8, tip[1] + d[1] * 8), (tip[0] + nrm[0] * 5, tip[1] + nrm[1] * 5),
                     (tip[0] - d[0] * 4, tip[1] - d[1] * 4), (tip[0] - nrm[0] * 5, tip[1] - nrm[1] * 5)],
               WOOD_LIT, lw=1.2)
        # tay nắm ở đầu trong cán (điểm chạm tay người chèo)
        grip = (p0[0] - d[0] * 14, p0[1] - d[1] * 14)
        _odisc(ctx, grip[0], grip[1], 2.8, (0.85, 0.70, 0.45), lw=1.0)
        if rowing and math.cos(th) < 0.45 and s > -0.2:
            for k, (dx, dy) in enumerate(((-6, -4), (6, -6), (0, -10))):
                _disc(ctx, tip[0] + dx, 4 + dy * 0.3, 2 + k * 0.4, (1, 1, 1), 0.5)

    # ---- cờ hiệu trên lái + bóng cột cờ
    wv = 4 * s
    _ellipse(ctx, -120, -6, 5, 1.5, (0, 0, 0), 0.28)
    _line(ctx, (-126, -34), (-126, -100), 3, WOOD)
    ctx.move_to(-126, -100)
    ctx.curve_to(-142, -100 + wv, -158, -100 - wv, -176, -100 + wv)
    ctx.line_to(-176, -66 + wv)
    ctx.curve_to(-158, -66 - wv, -142, -66 + wv, -126, -66)
    ctx.close_path()
    _c(ctx, flag); ctx.fill_preserve()
    _c(ctx, OUTLINE); ctx.set_line_width(1.5); ctx.stroke()
    _ellipse(ctx, -140, -34, 16, 2.5, (0, 0, 0), 0.18)
    chu = kit.get("chu_tren_co") or ""
    if chu:
        ctx.select_font_face("Noto Serif CJK SC", 0, 1)
        ctx.set_font_size(15 if len(chu) <= 2 else 10)
        ext = ctx.text_extents(chu)
        ctx.move_to(-151 - ext.width / 2, -81 + wv * 0.4)
        _c(ctx, trim); ctx.show_text(chu)

    # ---- trạng thái: cháy
    if state == "burning":
        rng = random.Random(16)
        for i in range(16):
            x = -128 + i * 16 + rng.uniform(-3, 3)
            hgt = rng.uniform(14, 30)
            fl = math.sin(TAU * ph * 2 + i * 1.7)
            base = -20
            top = base - hgt * (0.8 + 0.2 * fl)
            _disc(ctx, x, top + 6, 5 + hgt * 0.22, (1.0, 0.45, 0.10), 0.9)
            _disc(ctx, x, top + 10, 3 + hgt * 0.10, (1.0, 0.9, 0.35), 0.95)
        for j in range(4):
            yy = -60 - ((ph * 40 + j * 18) % 60)
            _disc(ctx, -60 + j * 40 + 6 * math.sin(TAU * ph + j), yy, 8 + j,
                  (0.25, 0.25, 0.27), 0.35 * (1 - (yy + 60) / -60 * 0.5))

    # ---- trạng thái: vỡ
    if state == "broken":
        _line(ctx, (34, -16), (24, 2), 1.8, INNER, outline=False)
        _line(ctx, (24, 2), (18, -4), 1.2, INNER, outline=False)
        for dx, dy, r in ((118, 6, 7), (132, 2, 5), (106, 9, 4)):
            _disc(ctx, dx, dy, r, (1, 1, 1), 0.6)

    ctx.restore()
