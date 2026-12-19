# -*- coding: utf-8 -*-
"""V24 – Mộc ghép bọc rơm ướt (Ngọc Hồi, 1789, Tây Sơn).
Đạo cụ phòng thủ: tấm mộc ván ghép, bọc rơm ướt, khiêng theo nhóm bằng tre đòn.
Gốc (0,0) = điểm chạm đất. Hướng sang phải. 100 đơn vị = 1,8 m.
Chỉ dùng math, cairo và engine.rig; không đọc file, không ngẫu nhiên toàn cục."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V24", "ten": "Mộc ghép bọc rơm ướt", "length_m": 1.6, "kind": "prop"}

TAU = math.tau
W, H = 88.0, 84.0                     # ~1,58 m ngang x 1,5 m cao
WOOD = (0.50, 0.34, 0.19)
WOOD_D = shade(WOOD, 0.70)
STRAW = (0.74, 0.64, 0.36)            # rơm ướt: sẫm hơn rơm khô
STRAW_D = (0.50, 0.40, 0.19)
STRAW_L = (0.93, 0.87, 0.62)
ROPE = (0.38, 0.28, 0.16)
BAMBOO = (0.68, 0.62, 0.32)
HOLE = (0.08, 0.06, 0.05)
CARRIED = {"walk", "run", "advance", "carry", "attack"}
BULLET_HOLES = [(-22, -62), (10, -44), (-4, -20), (26, -70), (-30, -34)]


def _h(i):
    """Giá trị giả ngẫu nhiên xác định theo i (không dùng random toàn cục)."""
    return (math.sin(i * 12.9898 + 78.233) * 43758.5453) % 1.0


def _dot(ctx, x, y, r, rgb, a=1.0):
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _ln(ctx, p, q, w, rgb, a=1.0):
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    ctx.move_to(p[0], p[1])
    ctx.line_to(q[0], q[1])
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.stroke()


def _rect_path(ctx, x0, y0, x1, y1):
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)


def _shadow(ctx, carried, ph):
    """Bóng đổ trên mặt đất, lệch về phải vì nguồn sáng ở trên-trái."""
    ctx.save()
    cx = 30 + 3 * math.sin(TAU * ph) if carried else 26
    ctx.translate(cx, 1)
    ctx.scale(1.0, 0.14)
    ctx.arc(0, 0, 56 if carried else 62, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.22 if carried else 0.30)
    ctx.fill()
    if not carried:  # bóng tiếp xúc đậm dưới chân
        ctx.save()
        ctx.translate(0, 0.5)
        ctx.scale(1.0, 0.10)
        ctx.arc(0, 0, W / 2 + 2, 0, TAU)
        ctx.restore()
        ctx.set_source_rgba(0, 0, 0, 0.35)
        ctx.fill()


def _poles(ctx):
    """Hai thanh tre đòn sau mộc, lòi ra hai bên để người khiêng nắm."""
    for yy in (-H * 0.20, -H * 0.80):
        _seg(ctx, (-W / 2 - 16, yy), (W / 2 + 16, yy), 4, BAMBOO)
        for xx in (-W / 2 - 16, W / 2 + 16):
            _circle(ctx, xx, yy, 2.8, BAMBOO, lw=1.2)
        # đốt tre
        _dot(ctx, -W / 2 - 6, yy, 0.9, shade(BAMBOO, 0.7))
        _dot(ctx, W / 2 + 6, yy, 0.9, shade(BAMBOO, 0.7))


def _prop_stake(ctx):
    """Cây chống nghiêng phía trước khi đặt mộc xuống đất, kèm hòn kê."""
    _seg(ctx, (34, 0), (8, -H * 0.55), 4, WOOD)
    _poly(ctx, [(26, 0), (34, -4), (42, 0), (36, 2)], (0.45, 0.43, 0.40), lw=1.2)


def _panel(ctx, kit, state, ph, carried):
    x0, x1 = -W / 2, W / 2
    y0, y1 = -H, 0.0
    fx0, fy0, fx1, fy1 = x0 + 3, y0 + 3, x1 - 3, y1 - 3

    # 1. khung ván gỗ ngoài cùng
    _poly(ctx, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], WOOD_D, outline=False)

    # 2. lớp rơm ướt phủ mặt
    _poly(ctx, [(fx0, fy0), (fx1, fy0), (fx1, fy1), (fx0, fy1)], STRAW, outline=False)

    ctx.save()
    _rect_path(ctx, fx0, fy0, fx1, fy1)
    ctx.clip()

    # sợi rơm chéo, hai lớp để dày đặc
    for k in range(-6, 22):
        xs = fx0 + k * 5.0
        a = 0.30 + 0.25 * _h(k)
        _ln(ctx, (xs, fy1), (xs + 12, fy0), 1.1, STRAW_D, a)
    for k in range(-6, 22, 2):
        xs = fx0 + k * 5.0 + 2.5
        _ln(ctx, (xs, fy1), (xs + 9, fy0), 0.8, STRAW_L, 0.22)

    # vệt ướt bóng (rơm đẫm nước)
    for i in range(22):
        x = fx0 + _h(i) * (fx1 - fx0)
        y = fy0 + _h(i + 40) * (fy1 - fy0)
        _ln(ctx, (x, y), (x + 4, y + 6), 1.3, (1.0, 1.0, 0.9), 0.35)

    # hõm bóng phải và chân mộc (ánh sáng trên-trái)
    _rect_path(ctx, fx1 - 10, fy0, fx1, fy1)
    ctx.set_source_rgba(0, 0, 0, 0.22)
    ctx.fill()
    _rect_path(ctx, fx0, fy1 - 8, fx1, fy1)
    ctx.set_source_rgba(0, 0, 0, 0.18)
    ctx.fill()
    # ánh sáng mép trên-trái
    _rect_path(ctx, fx0, fy0, fx0 + 4, fy1)
    ctx.set_source_rgba(1, 1, 0.92, 0.12)
    ctx.fill()

    # trạng thái cháy: vết cháy xém dưới đáy, khói đen
    if state == "burning":
        grad = cairo.LinearGradient(0, y0, 0, y1)
        grad.add_color_stop_rgba(0.0, 0.0, 0.0, 0.0, 0.0)
        grad.add_color_stop_rgba(0.55, 0.10, 0.05, 0.0, 0.10)
        grad.add_color_stop_rgba(1.0, 0.12, 0.04, 0.0, 0.75)
        _rect_path(ctx, fx0, fy0, fx1, fy1)
        ctx.set_source(grad)
        ctx.fill()
        for i in range(7):
            x = -28 + i * 9 + 3 * _h(i + 90)
            y = -10 - 6 * _h(i + 100)
            _dot(ctx, x, y, 4 + 3 * _h(i + 110), (0.08, 0.05, 0.03), 0.55)
        for i in range(6):
            fl = 0.5 + 0.5 * math.sin(TAU * ph * 2 + i * 1.7)
            _dot(ctx, -24 + i * 10, -6 - 2 * fl, 1.6 + 0.8 * fl,
                 (1.0, 0.55 + 0.25 * fl, 0.1), 0.85)
    ctx.restore()

    # 3. mối ghép ván (đường ghép dọc, mờ)
    pw = W / 6.0
    for i in range(1, 6):
        xa = x0 + i * pw
        _ln(ctx, (xa, fy0), (xa, fy1), 1.0, WOOD_D, 0.55)

    # 4. dây buộc ngang (bốn đai)
    for b in range(1, 5):
        yb = y0 + b * H / 5.0
        ctx.save()
        _rect_path(ctx, fx0, fy0, fx1, fy1)
        ctx.clip()
        _ln(ctx, (fx0, yb + 0.5), (fx1, yb + 0.5), 3.0, shade(ROPE, 0.6), 0.5)
        _ln(ctx, (fx0, yb), (fx1, yb), 2.2, ROPE)
        ctx.restore()

    # 5. lỗ đạn (chỉ khi mộc bị bắn vỡ)
    if state == "broken":
        for i, (hx, hy) in enumerate(BULLET_HOLES):
            _dot(ctx, hx, hy, 4.6, STRAW_D, 0.9)
            _dot(ctx, hx, hy, 3.2, HOLE, 1.0)
            for j in range(3):
                ang = (i * 1.3 + j * 2.1) % TAU
                _ln(ctx, (hx + 4 * math.cos(ang), hy + 4 * math.sin(ang)),
                    (hx + 8 * math.cos(ang), hy + 8 * math.sin(ang)), 1.2, STRAW_L, 0.8)

    # 6. dải vải nhận diện buộc góc trên phải, theo màu kit
    mau_co = hex2rgb(kit.get("mau_co", "#B71C1C"))
    mau_vien = hex2rgb(kit.get("mau_vien", "#FFC107"))
    tx, ty = x1 - 9, y0 + 2
    _dot(ctx, tx, ty, 2.2, ROPE)
    for k, off in enumerate((-3, 0.0, 3)):
        sway = 2.5 * math.sin(TAU * ph + k * 0.9)
        tip = (tx + off + sway, ty + 14 + 2 * k)
        _seg(ctx, (tx + off * 0.3, ty), tip, 3.2, mau_co)
    _dot(ctx, tx - 3 + 2.5 * math.sin(TAU * ph), ty + 15, 1.4, mau_vien)

    # 7. viền đen cutout bao toàn bộ mộc
    ctx.rectangle(x0, y0, W, H)
    ctx.set_line_width(2.5)
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 1.0)
    ctx.stroke()


def _smoke(ctx, ph):
    """Khói xám bốc lên từ mép trên khi mộc cháy âm ỉ."""
    for i in range(5):
        life = (ph + i * 0.2) % 1.0
        x = -20 + 10 * i + 6 * math.sin(TAU * (ph + i * 0.3))
        y = -H - 4 - life * 55
        r = 5 + life * 12
        _dot(ctx, x, y, r, (0.55, 0.55, 0.55), 0.32 * (1 - life))


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ mộc. anim: idle/rest = đặt đất; walk/run/advance/carry = khiêng.
    state: normal | burning | broken. Gốc = điểm chạm đất."""
    kit = kit or {}
    carried = anim in CARRIED
    s = math.sin(TAU * ph)

    _shadow(ctx, carried, ph)

    ctx.save()
    by = (-16 - 3 * abs(s)) if carried else 0.0
    tilt = (4 + 2.5 * s) if carried else 0.0      # nghiêng tới theo nhịp bước
    ctx.translate(0, by)
    ctx.rotate(math.radians(tilt))
    if carried:
        _poles(ctx)
    _panel(ctx, kit, state, ph, carried)
    if not carried:
        _prop_stake(ctx)
    if state == "burning":
        _smoke(ctx, ph)
    ctx.restore()
