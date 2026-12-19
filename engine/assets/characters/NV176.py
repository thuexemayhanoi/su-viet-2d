# -*- coding: utf-8 -*-
"""NV176 - La Sơn Phu Tử (Nguyễn Thiếp): ông đồ già núi Thiên Nhẫn, ẩn sĩ hiến kế Tây Sơn.
Vẽ cutout bằng cairo. Không vũ khí, không mũ; cầm quạt lông. Áo the nâu viền vàng nhạt (kit K28)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV176", "ten": "La Sơn Phu Tử (Nguyễn Thiếp)", "height": 0.95}

TAU = math.tau
HAIR = (0.86, 0.85, 0.82)      # tóc bạc
BEARD = (0.93, 0.92, 0.89)     # râu bạc
GREY = (0.62, 0.62, 0.60)      # tóc mai, bóng râu
BROW = (0.30, 0.28, 0.26)      # lông mày xám đậm (đọc được trên da)
INK = (0.12, 0.08, 0.06)       # nét đen nâu
PAPER = (0.96, 0.93, 0.84)     # giấy quạt
EYE_W = (0.96, 0.94, 0.90)

# Biểu cảm: độ mở mắt, (y đầu lông mày, y đuôi lông mày), độ cong miệng c (+ cười, - buồn), độ nhắm mí
EXPR = {
    "neutral":    dict(open=0.80, brow=(-5.0, -5.2), c=0.0, lid=0.00),
    "angry":      dict(open=0.60, brow=(-3.0, -6.0), c=-0.3, lid=0.35),
    "determined": dict(open=0.55, brow=(-4.2, -4.4), c=-0.1, lid=0.30),
    "sad":        dict(open=0.70, brow=(-6.2, -3.9), c=-0.9, lid=0.15),
    "shout":      dict(open=1.10, brow=(-6.4, -6.6), c=0.0, lid=0.00),
    "smile":      dict(open=0.15, brow=(-5.6, -5.0), c=0.9, lid=0.00),
    "fear":       dict(open=1.30, brow=(-7.0, -6.8), c=-0.4, lid=0.00),
}

# Khẩu hình tiếng Việt: (nửa bề rộng, nửa độ mở)
VISEME = {
    "X": (1.6, 0.0),   # ngậm: m, b, p
    "A": (2.2, 3.2),   # a, ă, â
    "E": (3.0, 1.6),   # e, ê
    "I": (3.4, 0.7),   # i, y
    "O": (1.3, 2.6),   # o, ô, ơ
    "U": (1.0, 1.2),   # u, ư
    "F": (2.4, 0.6),   # ph, v (răng trên chạm môi dưới)
}

MOUTH_Y = 4.2     # tâm miệng: nằm giữa mũi và râu
BEARD_TOP = 7.0   # mép trên râu, thấp hơn miệng


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _fs(ctx, rgb, lw=2.0):
    """Tô màu rồi viền nâu đậm."""
    _c(ctx, rgb)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _pal(kit):
    cloth = hex2rgb(kit.get("mau_ao", "#795548"))
    return dict(cloth=cloth, dark=shade(cloth, 0.55), trim=hex2rgb(kit.get("mau_vien", "#FFE082")),
                skin=hex2rgb(kit.get("mau_da", "#C68E5A")))


# ---------------------------------------------------------------- mặt
def _face(ctx, cx, cy, k, pal, expr, vis):
    """Đầu, tóc, tai, râu, mắt, mày, mũi, miệng. Đầu bán kính 10, mặt hướng phải."""
    e = EXPR.get(expr, EXPR["neutral"])
    R = 10 * k
    lw = max(1.1, 0.9 * k)

    def P(x, y):
        return (cx + x * k, cy + y * k)

    skin = pal["skin"]
    # đầu + mảng tối bên phải (ánh sáng từ trái)
    ctx.save()
    ctx.arc(cx, cy, R, 0, TAU)
    ctx.clip()
    _c(ctx, skin); ctx.paint()
    _c(ctx, shade(skin, 0.80), 0.85)
    ctx.rectangle(cx + 3 * k, cy - R, R, 2 * R); ctx.fill()
    ctx.restore()
    ctx.new_path(); ctx.arc(cx, cy, R, 0, TAU)
    _c(ctx, OUTLINE); ctx.set_line_width(lw); ctx.stroke()

    # tóc: chỉ phủ đỉnh và gáy, mép dưới ở trên lông mày
    ctx.new_path()
    ctx.arc(cx, cy, R * 1.03, math.pi * 0.88, math.pi * 1.95)
    ctx.line_to(*P(4.6, -8.8)); ctx.line_to(*P(-2.0, -7.6)); ctx.close_path()
    _fs(ctx, HAIR, lw)
    # tóc mai xám ở thái dương
    ctx.new_path(); ctx.move_to(*P(-7.5, -6.0)); ctx.line_to(*P(-5.5, -2.0)); ctx.line_to(*P(-8.5, -1.0)); ctx.close_path()
    _fs(ctx, GREY, max(0.8, 0.5 * k))
    # tai (phía sau, lộ ra dưới tóc mai)
    _circle(ctx, *P(-8.2, -0.4), 2.2 * k, shade(skin, 0.9), lw=lw)
    _seg(ctx, P(-8.0, -1.6), P(-8.0, 0.6), max(0.7, 0.4 * k), shade(skin, 0.55), outline=False)
    # búi tóc sau đỉnh đầu + trâm
    _circle(ctx, *P(-7.2, -10.2), 4.0 * k, HAIR, lw=lw)
    _seg(ctx, P(-9.6, -12.8), P(-4.8, -8.6), max(1.2, 1.1 * k), pal["trim"])

    # lông mày bạc xám đậm, nghiêng theo biểu cảm
    yi, yo = e["brow"]
    _seg(ctx, P(-1.2, yi), P(-6.0, yo), max(1.4, 1.5 * k), BROW, outline=False)
    _seg(ctx, P(3.6, yi), P(7.6, yo), max(1.4, 1.5 * k), BROW, outline=False)

    # mắt: lòng trắng, con ngươi, mí che theo độ nhắm
    for ex in (-3.6, 2.8):
        rx, ry = 1.9 * k, max(0.25, 1.0 * e["open"]) * k
        ctr = P(ex, -1.6)
        if expr == "smile":
            ctx.new_path(); ctx.move_to(ctr[0] - rx, ctr[1] + 0.2 * k)
            ctx.curve_to(ctr[0] - rx * 0.3, ctr[1] - 1.8 * k, ctr[0] + rx * 0.3, ctr[1] - 1.8 * k,
                         ctr[0] + rx, ctr[1] + 0.2 * k)
            _c(ctx, INK); ctx.set_line_width(max(1.0, 0.8 * k)); ctx.stroke()
            continue
        ctx.new_path(); ctx.save(); ctx.translate(ctr[0], ctr[1]); ctx.scale(rx, ry)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _fs(ctx, EYE_W, max(0.8, 0.6 * k))
        _circle(ctx, ctr[0] + 0.3 * k, ctr[1] + 0.1 * k, 0.8 * k, INK, outline=False)
        if e["lid"] > 0:
            ctx.new_path(); ctx.save(); ctx.translate(ctr[0], ctr[1] - ry)
            ctx.scale(rx * 1.25, max(0.3, ry * 2 * e["lid"]))
            ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); _c(ctx, skin); ctx.fill()
        # nếp đuôi mắt (già)
        _seg(ctx, P(ex + 2.2 * (1 if ex > 0 else -1), -2.4), P(ex + 3.2 * (1 if ex > 0 else -1), -3.2),
             max(0.8, 0.5 * k), shade(skin, 0.55), outline=False)

    # nếp nhăn trán, nhăn mũi má
    for dy in (-7.6, -9.4):
        _seg(ctx, P(-2.5, dy), P(2.8, dy - 0.2), max(0.8, 0.5 * k), shade(skin, 0.6), outline=False)
    _seg(ctx, P(3.0, 1.8), P(4.6, 6.0), max(0.8, 0.6 * k), shade(skin, 0.6), outline=False)

    # mũi
    _seg(ctx, P(1.2, -1.2), P(2.4, 2.4), max(1.0, 0.8 * k), shade(skin, 0.7), outline=False)
    _seg(ctx, P(1.2, 2.4), P(2.4, 2.6), max(1.0, 0.9 * k), INK, outline=False)

    # râu: cằm dài, mép dưới thấp hơn miệng
    beard_pts = [P(-6.2, 6.0), P(-2.6, BEARD_TOP), P(1.0, BEARD_TOP + 0.2), P(4.6, 6.4), P(6.4, 6.0),
                 P(6.6, 8.8), P(4.2, 13.0), P(1.2, 18.0), P(-2.2, 17.0), P(-5.0, 12.0), P(-6.2, 8.8)]
    _poly(ctx, beard_pts, BEARD, lw=max(1.0, 0.9 * k))
    _seg(ctx, P(-1.0, 10.0), P(1.6, 15.2), max(0.8, 0.5 * k), GREY, outline=False)
    _seg(ctx, P(-4.2, 11.4), P(-3.2, 14.5), max(0.8, 0.5 * k), GREY, outline=False)

    _mouth(ctx, P, k, vis, expr)


def _mouth(ctx, P, k, vis, expr):
    """Khẩu hình tiếng Việt + biểu cảm miệng, đặt trong khoảng da giữa mũi và râu."""
    e = EXPR.get(expr, EXPR["neutral"])
    w, h = VISEME.get(vis, VISEME["X"])
    c = e["c"]
    if expr == "shout":
        w, h = max(w, 2.6), max(h, 3.2)
    elif expr == "fear":
        w, h = w * 0.8, max(h, 2.0) + 0.4
    x, y = 1.6, MOUTH_Y
    L = P(x - w, y - c * 1.0)
    R = P(x + w, y - c * 1.0)
    lwm = max(1.0, 0.8 * k)
    if vis == "F" and h <= 0.6:
        # răng trên cắn môi dưới
        _poly(ctx, [P(x - w * 0.6, y - 0.4), P(x + w * 0.6, y - 0.4), P(x + w * 0.6, y + 0.5), P(x - w * 0.6, y + 0.5)],
              (0.98, 0.97, 0.93), outline=False)
        ctx.new_path(); ctx.move_to(*L)
        ctx.curve_to(*P(x - w * 0.4, y + 1.1), *P(x + w * 0.4, y + 1.1), *R)
        _c(ctx, INK); ctx.set_line_width(lwm); ctx.stroke()
        return
    if h < 0.3:  # môi khép (ngậm)
        ctx.new_path(); ctx.move_to(*L)
        ctx.curve_to(*P(x - w * 0.4, y + c * 0.9), *P(x + w * 0.4, y + c * 0.9), *R)
        _c(ctx, INK); ctx.set_line_width(max(1.2, 1.1 * k)); ctx.stroke()
        return
    ctx.new_path(); ctx.move_to(*L)
    ctx.curve_to(*P(x - w * 0.5, y - h * 0.9), *P(x + w * 0.5, y - h * 0.9), *R)
    ctx.curve_to(*P(x + w * 0.5, y + h * 1.1), *P(x - w * 0.5, y + h * 1.1), *L)
    ctx.close_path()
    _c(ctx, (0.30, 0.10, 0.08)); ctx.fill_preserve()
    ctx.set_line_width(lwm); _c(ctx, INK); ctx.stroke()
    if h > 1.2:  # hàm trên, răng
        _poly(ctx, [P(x - w * 0.6, y - h * 0.75), P(x + w * 0.6, y - h * 0.75),
                    P(x + w * 0.6, y - h * 0.35), P(x - w * 0.6, y - h * 0.35)], (0.98, 0.97, 0.93), outline=False)


# ---------------------------------------------------------------- áo the
def _robe_halves(ctx, pal, left, right):
    """Áo the: nửa trái sáng, nửa phải đổ bóng (nguồn sáng từ trên-trái)."""
    _poly(ctx, left, pal["cloth"], lw=2.0)
    _poly(ctx, right, shade(pal["cloth"], 0.72), lw=2.0)


def _fan(ctx, hand, ang, pal, sway=0.0):
    """Quạt lông xòe, cầm ở tay, quay theo góc ang (độ, 0 = xuống)."""
    a = math.radians(ang)
    fa = a + sway
    ctx.new_path(); ctx.move_to(*hand)
    ctx.arc(hand[0], hand[1], 15, fa - 0.42, fa + 0.42)
    ctx.close_path()
    _fs(ctx, PAPER, 1.4)
    for i in range(-1, 2):
        t = math.radians(ang + i * 14) + sway
        _seg(ctx, hand, (hand[0] + 14 * math.sin(t), hand[1] + 14 * math.cos(t)), 0.9, shade(PAPER, 0.6), outline=False)
    _seg(ctx, hand, (hand[0] + 5 * math.sin(a), hand[1] + 5 * math.cos(a)), 2.2, (0.35, 0.22, 0.12))


# ---------------------------------------------------------------- toàn thân
def _draw_full(ctx, pal, kit, anim, ph, expr, vis):
    s = math.sin(TAU * ph)
    bob, lean, stride, rot = 0.6 * s, 5.0, 0.0, 0.0
    hand_f, ang_fan, sway = (14.0, -12.0), -0.5, 0.12 * s
    hand_b = (-12.0, -8.0)
    fan_drop = 0.0
    if anim == "walk":
        stride, bob, lean = 9 * s, 1.2 * abs(s), 8.0
        hand_f = (13 - 3 * s, -8.0); hand_b = (-12 + 3 * s, -6.0)
    elif anim == "run":
        stride, bob, lean = 16 * s, 2.5 * abs(s), 12.0
        hand_f = (12 - 4 * s, -10.0); hand_b = (-12 + 4 * s, -6.0)
    elif anim == "attack":   # giơ quạt chỉ trỏ, dạy học trò / quát
        lean = 8.0 + 2 * s
        hand_f = (28 + 3 * s, -36.0); ang_fan = -70.0
        hand_b = (-6, -26.0)
    elif anim == "die":
        rot = -95 * min(1.0, ph * 1.3); expr = "fear" if expr == "neutral" else expr
        hand_f = (14 + 10 * ph, -16.0)
        fan_drop = min(1.0, ph * 1.5)
    elif anim == "dead":
        rot = -95.0; hand_f = (22.0, -4.0); fan_drop = 1.0

    cloth, dark, trim, skin = pal["cloth"], pal["dark"], pal["trim"], pal["skin"]
    hip_y = -46 - bob
    ctx.save()
    # bóng đổ dưới chân (nguồn sáng trên-trái nên bóng lệch sang phải)
    if anim not in ("dead", "die"):
        ctx.save(); ctx.translate(4, 0); ctx.scale(40, 6.5); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, (0, 0, 0), 0.28); ctx.fill()
    if rot:
        ctx.rotate(math.radians(rot))
    # chân dưới áo (quần)
    for fx, sx in ((-4, -stride), (4, stride)):
        hip = (fx, hip_y)
        foot = (fx + sx, -2.0)
        _seg(ctx, hip, foot, 8.5, dark)
        _poly(ctx, [(foot[0] - 2, foot[1] - 2), (foot[0] + 7, foot[1] - 2), (foot[0] + 7, foot[1] + 2),
                    (foot[0] - 2, foot[1] + 2)], (0.12, 0.08, 0.06), lw=1.0)

    ctx.save()
    ctx.translate(0, hip_y)
    ctx.rotate(math.radians(lean))
    # tay xa (sau thân)
    _seg(ctx, (-9, -32), hand_b, 7.5, shade(cloth, 0.7))
    # thân áo the + dải sáng mép trái (ánh sáng từ trái)
    left = [(0, -37), (-11, -34), (-13, -10), (-17, 40), (0, 40)]
    right = [(0, -37), (11, -34), (13, -10), (17, 40), (0, 40)]
    _robe_halves(ctx, pal, left, right)
    _seg(ctx, (-11, -30), (-14, 30), 1.6, mix(cloth, (1, 1, 1), 0.35), outline=False)
    _seg(ctx, (-16, 36), (16, 36), 2.6, trim, outline=False)           # viền gấu
    _poly(ctx, [(-14, -6), (14, -6), (14, 0), (-14, 0)], shade(trim, 0.85), lw=1.2)  # thắt lưng
    _poly(ctx, [(-5, -38), (0, -23), (5, -38)], trim, lw=1.2)          # cổ áo
    # tay gần + quạt (quạt rơi khi chết)
    _seg(ctx, (9, -32), hand_f, 8.5, cloth)
    _circle(ctx, hand_f[0], hand_f[1], 3.0, skin, lw=1.0)
    fan_ang = ang_fan + 80 * fan_drop
    _fan(ctx, hand_f, fan_ang, pal, sway * (1 - fan_drop))
    # cổ + đầu
    _poly(ctx, [(-3, -44), (3, -44), (3, -36), (-3, -36)], shade(skin, 0.85), lw=1.0)
    _face(ctx, 1.0, -47, 0.95, pal, expr, vis)
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _draw_bust(ctx, pal, expr, vis, ph):
    s = math.sin(TAU * ph)
    cloth, trim, skin = pal["cloth"], pal["trim"], pal["skin"]
    # cổ
    _poly(ctx, [(-13, -26), (13, -26), (14, -10), (-14, -10)], shade(skin, 0.88), lw=2.0)
    # thân áo the (nửa người)
    left = [(0, -20), (-24, -16), (-60, -6), (-64, 90), (0, 90)]
    right = [(0, -20), (24, -16), (60, -6), (64, 90), (0, 90)]
    _robe_halves(ctx, pal, left, right)
    _poly(ctx, [(-16, -19), (0, 14), (16, -19), (8, -22), (0, -8), (-8, -22)], trim, lw=2.0)  # cổ áo chữ V
    _seg(ctx, (-62, 58), (62, 58), 3.0, trim, outline=False)                                # viền ngang
    # tay gần cầm quạt ở góc dưới phải
    hand = (46 + 2 * s, 40.0)
    _seg(ctx, (52, -4), hand, 16, cloth)
    _circle(ctx, hand[0], hand[1], 6.0, skin, lw=2.0)
    _fan(ctx, hand, -40, pal, 0.1 * s)
    # đầu lớn
    _face(ctx, 0.0, -40, 2.6, pal, expr, vis)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead; expr: neutral | angry | determined | sad | shout | smile | fear;
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    pal = _pal(kit)
    vis = mouth if mouth in VISEME else "X"
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, pal, expr, vis, ph % 1.0)
    else:
        _draw_full(ctx, pal, kit, anim, ph % 1.0, expr, vis)
    ctx.restore()
