# -*- coding: utf-8 -*-
"""V22 - Khiên gỗ chữ nhật (Phương Bắc). Prop cutout bằng cairo (bản 4).

Gốc tọa độ = tâm khiên (chỗ cầm tay). Riêng anim="wall" thì đáy khiên đặt tại gốc (chạm đất).
Ánh sáng: một nguồn từ trên-trái (buổi sáng), bóng đổ về phía phải-dưới.
Đơn vị: 100 = 1,8 m. Chỉ dùng math, cairo và engine.rig (hàm vẽ cutout)."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V22", "ten": "Khiên gỗ chữ nhật", "length_m": 1.2, "kind": "prop"}

TAU = math.tau
HW, HH = 20.0, 36.0          # nửa bề rộng, nửa chiều cao khiên
RAD = 4.0                    # bán kính bo góc
WOOD = (0.58, 0.40, 0.23)
WOOD_DARK = (0.34, 0.22, 0.12)
IRON = (0.42, 0.42, 0.45)
SLOT = (0.12, 0.08, 0.05)
HILITE = (1.0, 0.95, 0.85)
SHADOW_RGB = (0.05, 0.03, 0.02)
CHAR_RGB = (0.10, 0.06, 0.03)
FIRE_RGB = (1.0, 0.55, 0.15)
PLANK_TONES = (0.96, 1.04, 0.99)   # sắc độ ván cố định
GRIP_Y = 25.0
STRAP_Y = (-30.0, 30.0)


def _fill(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _rrect(ctx, x0, y0, x1, y1, r=RAD):
    ctx.new_path()
    ctx.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi)
    ctx.arc(x1 - r, y0 + r, r, 1.5 * math.pi, TAU)
    ctx.arc(x1 - r, y1 - r, r, 0.0, 0.5 * math.pi)
    ctx.arc(x0 + r, y1 - r, r, 0.5 * math.pi, math.pi)
    ctx.close_path()


def _shape(ctx, broken):
    """Đường bao khiên; khi broken thì góc trên-phải bị gãy lởm chởm."""
    if broken:
        pts = [(-HW, -HH), (HW - 15, -HH), (HW - 10, -HH + 8), (HW - 17, -HH + 14),
               (HW, -HH + 22), (HW, HH), (-HW, HH)]
        ctx.new_path()
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.close_path()
    else:
        _rrect(ctx, -HW, -HH, HW, HH)


def _rect(ctx, x0, y0, x1, y1, rgb, a=1.0):
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    _fill(ctx, rgb, a)
    ctx.fill()


def _ellipse(ctx, x, y, rx, ry, a, rgb=SHADOW_RGB):
    """Vệt elip (bóng đổ hoặc vệt sáng), alpha a."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _fill(ctx, rgb, a)
    ctx.fill()


def _lin(x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for off, rgb in stops:
        g.add_color_stop_rgb(off, rgb[0], rgb[1], rgb[2])
    return g


def _ground_contact(ctx, strength):
    """Bóng tiếp xúc đất: lớp mềm rộng và lớp đậm sát chân khiên."""
    _ellipse(ctx, 4, 0.5, 42, 6.5, 0.18 * strength)
    _ellipse(ctx, 1, 0, 30, 4.2, 0.38 * strength)
    _ellipse(ctx, -1, 0, 16, 2.2, 0.45 * strength)


def _panel(ctx, paint, trim):
    """Ô sơn giữa: nhô lên khỏi ván (bevel) với khung kim cương đồng tâm."""
    x0, y0, x1, y1 = -12, -21, 12, 21
    # bóng đổ của ô nhô (phải-dưới)
    _rrect(ctx, x0 + 1.6, y0 + 1.6, x1 + 1.6, y1 + 1.6, 2.5)
    _fill(ctx, SHADOW_RGB, 0.50)
    ctx.fill()
    _rrect(ctx, x0, y0, x1, y1, 2.5)
    ctx.set_source(_lin(x0, y0, x1, y1, [(0, mix(paint, HILITE, 0.22)), (1, shade(paint, 0.70))]))
    ctx.fill_preserve()
    ctx.set_line_width(1.8)
    _fill(ctx, trim)
    ctx.stroke()
    # cạnh sáng trên-trái của ô nhô (mờ dần, không cứng)
    _seg(ctx, (x0 + 1.2, y0 + 2.5), (x0 + 1.2, y1 - 3), 0.9, mix(paint, HILITE, 0.55), outline=False)
    _seg(ctx, (x0 + 2.5, y0 + 1.2), (x1 - 3, y0 + 1.2), 0.9, mix(paint, HILITE, 0.55), outline=False)
    # hai vòng kim cương đồng tâm
    for r, w, col in ((12.5, 1.7, trim), (7.5, 1.1, mix(trim, paint, 0.35))):
        d = [(0, -r), (r * 0.62, 0), (0, r), (-r * 0.62, 0)]
        ctx.move_to(*d[0])
        for p in d[1:]:
            ctx.line_to(*p)
        ctx.close_path()
        _fill(ctx, col)
        ctx.set_line_width(w)
        ctx.stroke()
    # lõi kim cương sơn tối và chấm vàng tâm
    _poly(ctx, [(0, -4.5), (2.8, 0), (0, 4.5), (-2.8, 0)], shade(paint, 0.55), outline=False)
    _circle(ctx, 0, 0, 1.3, trim, outline=False)
    # đinh góc của ô
    for x, y in ((-9.5, -17.5), (9.5, -17.5), (-9.5, 17.5), (9.5, 17.5)):
        _circle(ctx, x, y, 1.1, shade(trim, 0.85), outline=False)
        _circle(ctx, x - 0.3, y - 0.3, 0.5, HILITE, outline=False)


def _straps(ctx):
    """Đai sắt ngang và đinh tán có bóng và điểm sáng (vẽ trước giá cầm nắm)."""
    for y in STRAP_Y:
        _rect(ctx, -HW, y - 2, HW, y + 2, IRON)
        _rect(ctx, -HW, y - 2, HW, y - 1.2, mix(IRON, HILITE, 0.45))
        _rect(ctx, -HW, y + 1.2, HW, y + 2, shade(IRON, 0.6))
        for x in (-14, 0, 14):
            _circle(ctx, x + 0.6, y + 0.6, 1.6, shade(IRON, 0.45), outline=False)
            _circle(ctx, x, y, 1.4, mix(IRON, (1, 1, 1), 0.45), outline=False)


def _grip(ctx):
    """Tay cầm: khe tối, thanh gỗ, giá sắt hai đầu, bóng đổ dưới khe (vẽ sau đai sắt)."""
    gy = GRIP_Y
    _rrect(ctx, -9.5, gy - 3.0, 10.5, gy + 4.0, 1.5)
    _fill(ctx, SHADOW_RGB, 0.40)
    ctx.fill()
    _rrect(ctx, -10, gy - 3.5, 10, gy + 3.5, 1.5)
    _fill(ctx, SLOT)
    ctx.fill()
    _rrect(ctx, -8, gy - 1.8, 8, gy + 1.8, 0.9)
    ctx.set_source(_lin(0, gy - 1.8, 0, gy + 1.8, [(0, mix(WOOD, HILITE, 0.4)), (1, WOOD_DARK)]))
    ctx.fill()
    _seg(ctx, (-7, gy - 1.0), (7, gy - 1.0), 0.6, mix(WOOD, HILITE, 0.7), outline=False)
    for x in (-9.5, 7.5):
        _rect(ctx, x, gy - 4.2, x + 2.0, gy + 4.2, IRON)
        _rect(ctx, x, gy - 4.2, x + 0.7, gy + 4.2, mix(IRON, HILITE, 0.45))


def _planks(ctx):
    """Ba tấm ván có sắc độ khác nhau, vân gỗ và mắt gỗ cố định (không random)."""
    seams = (-HW / 3, HW / 3)
    edges = [-HW] + list(seams) + [HW]
    for i in range(3):
        x0, x1 = edges[i], edges[i + 1]
        tone = PLANK_TONES[i]
        base = (min(1, WOOD[0] * tone), min(1, WOOD[1] * tone), min(1, WOOD[2] * tone))
        _rect(ctx, x0, -HH, x1, HH, base)
        grain = mix(base, WOOD_DARK, 0.5)
        for j in range(6):
            y = -HH + 5 + j * 12.5
            off = 1.6 * math.sin(i * 1.7 + j * 1.3)
            wave = 0.9 * math.sin(i * 2.1 + j * 0.7)
            _seg(ctx, (x0 + 2, y + off * 0.3), (x1 - 2, y + off + wave), 0.7, grain, outline=False)
        kx = x0 + (x1 - x0) * (0.35 + 0.25 * (i % 2))
        ky = -HH + 22 + i * 24
        _circle(ctx, kx, ky, 1.9, mix(base, WOOD_DARK, 0.8), outline=False)
        _circle(ctx, kx, ky, 0.8, mix(base, WOOD_DARK, 0.6), outline=False)
    for x in seams:
        _seg(ctx, (x, -HH), (x, HH), 1.5, WOOD_DARK, outline=False)
        _seg(ctx, (x + 1.3, -HH), (x + 1.3, HH), 0.6, mix(WOOD, HILITE, 0.4), outline=False)


def _lighting(ctx):
    """Một nguồn trên-trái: dải sáng ở trái/trên, dải tối ở phải/dưới; chuyển tiếp mềm."""
    _rect(ctx, -HW, -HH, -HW + 6, HH, HILITE, 0.30)
    _rect(ctx, -HW + 6, -HH, -HW + 9, HH, HILITE, 0.12)
    _rect(ctx, -HW, -HH, HW, -HH + 4, HILITE, 0.40)
    _rect(ctx, HW - 7, -HH, HW, HH, (0.10, 0.06, 0.03), 0.45)
    _rect(ctx, -HW, HH - 7, HW, HH, (0.10, 0.06, 0.03), 0.35)


def _frame(ctx, broken):
    """Khung gỗ tối bao quanh; cạnh trên-trái có viền sáng để tạo độ dày."""
    if not broken:
        _rrect(ctx, -HW + 2.5, -HH + 2.5, HW - 2.5, HH - 2.5, RAD - 1.5)
        ctx.set_line_width(2.5)
        _fill(ctx, WOOD_DARK)
        ctx.stroke()
        _rrect(ctx, -HW + 1.5, -HH + 1.5, HW - 1.5, HH - 1.5, RAD - 0.5)
        ctx.set_line_width(0.9)
        _fill(ctx, mix(WOOD, HILITE, 0.55), 0.8)
        ctx.stroke()


def _fire_light(ctx, ph):
    """Lửa hắt ánh sáng ấm từ mép trên xuống ván (không làm tối), kèm vệt cháy sém phải-dưới."""
    g = cairo.RadialGradient(-HW * 0.2, -HH, 2, -HW * 0.2, -HH, 46)
    g.add_color_stop_rgba(0, FIRE_RGB[0], FIRE_RGB[1], FIRE_RGB[2], 0.50)
    g.add_color_stop_rgba(1, FIRE_RGB[0], FIRE_RGB[1], FIRE_RGB[2], 0.0)
    ctx.set_source(g)
    ctx.paint_with_alpha(1.0)
    flick = 0.5 + 0.5 * math.sin(TAU * ph * 2)
    _ellipse(ctx, HW - 2, HH - 2, 16, 14, 0.30 + 0.05 * flick, CHAR_RGB)
    _ellipse(ctx, HW - 4, -HH + 6, 9, 8, 0.25, CHAR_RGB)


def _burn_tongues(ctx, ph):
    """Lưỡi lửa nhấp nháy ở mép trên, vẽ ngoài khiên."""
    for i in range(5):
        x = -HW + 6 + i * 9
        h = 9 + 6 * abs(math.sin(TAU * ph * 2 + i * 1.3))
        _circle(ctx, x, -HH - h * 0.5, 4.5, (1.0, 0.55, 0.10), outline=False)
        _circle(ctx, x, -HH - h * 0.3, 2.5, (1.0, 0.92, 0.35), outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))     # viền sơn, đinh vàng
    paint = hex2rgb(kit.get("mau_co", "#B71C1C"))      # ô sơn giữa khiên
    broken = state == "broken"
    burning = state == "burning"
    wall = anim == "wall"
    s = math.sin(TAU * ph)

    rot, dx, dy = 0.0, 0.0, 0.0
    if anim == "block":
        k = math.sin(math.pi * min(1.0, ph))
        dx, rot = 7.0 * k, -10.0 * k
    elif anim == "idle":
        dy, rot = 1.0 * s, 1.5 * s

    # bóng tiếp xúc đất: chỉ khi khiên dựng trên đất
    if wall:
        _ground_contact(ctx, 1.0)
    elif anim == "idle" and state == "normal":
        # khiên cầm nghiêng sát đất: bóng mờ dưới chân (vị trí cố định)
        _ground_contact(ctx, 0.35)

    ctx.save()
    if wall:
        ctx.rotate(math.radians(-3))
        ctx.translate(0, -HH)
    else:
        ctx.translate(dx, dy)
        ctx.rotate(math.radians(rot))
        # bóng đổ hai lớp theo hướng ánh sáng trên-trái
        for off, a in (((9, 8), 0.12), ((5, 4), 0.26)):
            ctx.save()
            ctx.translate(*off)
            _shape(ctx, broken)
            _fill(ctx, SHADOW_RGB, a)
            ctx.fill()
            ctx.restore()

    # thân khiên: gradient theo nguồn sáng trên-trái
    _shape(ctx, broken)
    ctx.set_source(_lin(-HW, -HH, HW, HH,
                        [(0, mix(WOOD, HILITE, 0.30)), (0.5, WOOD), (1, shade(WOOD, 0.50))]))
    ctx.fill_preserve()
    ctx.set_line_width(2.0)
    _fill(ctx, OUTLINE)
    ctx.stroke()

    # chi tiết cắt theo đường bao khiên
    ctx.save()
    _shape(ctx, broken)
    ctx.clip()
    _planks(ctx)
    _panel(ctx, paint, trim)
    _straps(ctx)          # đai trước, giá cầm nắm nằm trên
    _grip(ctx)
    _frame(ctx, broken)
    _lighting(ctx)
    if burning:
        _fire_light(ctx, ph)
    ctx.restore()

    # viền ngoài
    _shape(ctx, broken)
    ctx.set_line_width(2.0)
    _fill(ctx, OUTLINE)
    ctx.stroke()

    # trạng thái gãy: mảnh gỗ văng ra, có viền và bóng đổ cùng hướng sáng
    if broken:
        splint = mix(WOOD, HILITE, 0.3)
        for p, q, w in (((HW - 12, -HH + 4), (HW + 5, -HH - 4), 1.8),
                        ((HW - 2, -HH + 10), (HW + 7, -HH + 8), 1.6)):
            _seg(ctx, (p[0] + 1.5, p[1] + 1.5), (q[0] + 1.5, q[1] + 1.5), w, SHADOW_RGB, outline=False)
            _seg(ctx, p, q, w, splint)

    if burning:
        _burn_tongues(ctx, ph)

    ctx.restore()
