# -*- coding: utf-8 -*-
"""NV006 - Rùa vàng Kim Quy (linh vật, thần giúp nước).
Vẽ bằng cairo theo phong cách cắt giấy 2D: nét viền nâu sẫm, mảng màu phẳng,
một nguồn sáng từ trên-trái, mặt tối đổ về phía dưới-phải, bóng dưới chân.
Kim Quy không dùng quân phục (kit "-"); kit được nhận nhưng không ảnh hưởng hình dáng."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV006", "ten": "Rùa vàng Kim Quy", "height": 1.0}

TAU = math.tau
GOLD = hex2rgb("#FFD700")
BODY = hex2rgb("#E0A526")
BODY_DK = shade(BODY, 0.7)
OLIVE = hex2rgb("#6B4A12")
LIP = (0.55, 0.22, 0.16)
MOUTH_DK = (0.22, 0.06, 0.05)
TEETH = (0.98, 0.96, 0.88)
WHITE = (1.0, 0.98, 0.9)
EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")
VISEMES = ("X", "A", "E", "I", "O", "U", "F")
# biên độ mở miệng cho nguyên âm: (rx, ry) theo đơn vị w
OPEN = {"A": (0.75, 0.95), "E": (0.95, 0.5), "I": (1.1, 0.22), "O": (0.6, 0.65), "U": (0.38, 0.4)}
# độ nghiêng khóe miệng và chân mày theo biểu cảm
TILT = {"neutral": 0.0, "angry": -0.6, "determined": 0.0, "sad": -1.0, "shout": 0.0, "smile": 1.0, "fear": 0.0}
BROW = {"neutral": (0, 0), "angry": (6, -2), "determined": (3, 0), "sad": (-6, 2),
        "shout": (-5, -6), "smile": (-1, -2), "fear": (-6, -5)}


# ---------------------------------------------------------------- tiện ích nội bộ
def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell_path(ctx, cx, cy, rx, ry):
    """Thêm đường elip vào path; path được tính sẵn trong tọa độ thiết bị."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _ell(ctx, cx, cy, rx, ry, rgb, outline=True, lw=2.0, a=1.0):
    _ell_path(ctx, cx, cy, rx, ry)
    _rgba(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _rgba(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _hexpts(x, y, r):
    return [(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))) for a in range(0, 360, 60)]


def _glow(ctx, cx, cy, r, a):
    """Quầng sáng vàng phát ra từ mai và đầu (radial gradient)."""
    ctx.new_path()
    pat = cairo.RadialGradient(cx, cy, 0, cx, cy, r)
    for off, k in ((0.0, 1.0), (0.45, 0.5), (1.0, 0.0)):
        pat.add_color_stop_rgba(off, 1.0, 0.86, 0.3, max(0.0, a * k))
    ctx.set_source(pat)
    ctx.arc(cx, cy, r, 0, TAU)
    ctx.fill()
    ctx.new_path()


def _lit(ctx, cx, cy, rx, ry, base, pattern=False):
    """Khối được tô phẳng: phần tối đổ xuống dưới-phải, phần sáng trên-trái, viền nâu sẫm."""
    ctx.save()
    _ell_path(ctx, cx, cy, rx, ry)
    ctx.clip()
    _rgba(ctx, shade(base, 0.55))
    ctx.paint()
    _ell(ctx, cx - rx * 0.15, cy - ry * 0.22, rx * 0.82, ry * 0.72, mix(base, WHITE, 0.22), outline=False)
    if pattern:  # hoa văn mai: lưới lục giác, đường rãnh tối phía sau mỗi ô
        ctx.save()
        ctx.translate(cx, cy)
        ctx.scale(rx / 56.0, ry / 56.0)
        for j in range(-3, 4):
            for i in range(-3, 4):
                x = i * 24.0 + (12.0 if j % 2 else 0.0)
                y = j * 20.0
                if (x * x + y * y) / (56.0 * 56.0) > 1.15:
                    continue
                _poly(ctx, _hexpts(x, y, 11.5), shade(base, 0.7), outline=False)
                fill = mix(base, WHITE, 0.12) if (i + j) % 2 == 0 else base
                _poly(ctx, _hexpts(x, y, 9.0), fill, outline=False)
        ctx.restore()
    ctx.restore()
    _ell_path(ctx, cx, cy, rx, ry)
    _rgba(ctx, OUTLINE)
    ctx.set_line_width(2.0)
    ctx.stroke()


def _sparks(ctx, pts, ph):
    for i, (x, y) in enumerate(pts):
        a = 0.5 + 0.5 * math.sin(TAU * (ph + i * 0.2))
        ctx.new_path()
        ctx.arc(x, y, 1.6 + 1.4 * a, 0, TAU)
        _rgba(ctx, (1.0, 0.95, 0.6), 0.35 + 0.55 * a)
        ctx.fill()


# ---------------------------------------------------------------- miệng (khẩu hình)
def _mouth(ctx, mx, my, v, tilt, w):
    """Khẩu hình theo nhóm âm tiếng Việt. w: nửa bề rộng miệng."""
    t = tilt * 0.3 * w
    if v == "X":  # ngậm: m, b, p
        ctx.new_path()
        ctx.move_to(mx - w, my - t)
        ctx.curve_to(mx - w * 0.4, my + 0.25 * w, mx + w * 0.4, my + 0.25 * w, mx + w, my - t)
        ctx.set_line_width(max(1.6, w * 0.3))
        _rgba(ctx, LIP)
        ctx.stroke()
        return
    if v == "F":  # ph, v: răng trên chạm môi dưới
        _ell(ctx, mx, my + 0.4, w * 0.85, w * 0.28, MOUTH_DK, outline=False)
        _poly(ctx, [(mx - w * 0.7, my - 0.6), (mx + w * 0.7, my - 0.6),
                    (mx + w * 0.7, my + w * 0.22), (mx - w * 0.7, my + w * 0.22)], TEETH, outline=False)
        _ell(ctx, mx, my + w * 0.38, w * 0.9, w * 0.2, LIP, outline=False)
        return
    rx, ry = OPEN[v]
    rx, ry = w * rx, w * ry
    cy = my - t * 0.5
    if v == "U":  # u, ư: môi chu ra
        _ell(ctx, mx, cy, rx * 1.35, ry * 1.25, LIP, outline=False)
    else:
        _ell(ctx, mx, cy, rx * 1.12, ry * 1.1, LIP, outline=False)
    _ell(ctx, mx, cy, rx, ry, MOUTH_DK, outline=False)
    if v in ("A", "E"):  # lưỡi thấp
        ctx.new_path()
        ctx.arc(mx, cy + ry * 0.45, rx * 0.7, math.pi, 2 * math.pi)
        _rgba(ctx, (0.75, 0.3, 0.3))
        ctx.fill()


# ---------------------------------------------------------------- đầu (toạ độ cục bộ, tâm (0,-46))
def _head(ctx, expr, mouth, ph):
    _lit(ctx, 0, -46, 32, 29, BODY)
    # vảy trán
    for x, y in ((0, -70), (-11, -65), (11, -65)):
        _poly(ctx, _hexpts(x, y, 4.2), mix(BODY, GOLD, 0.5), outline=True, lw=1.0)
    # mắt
    for side in (-1, 1):
        ex, ey = side * 13.0, -50.0
        if expr == "smile":  # mắt cười hình vòm
            ctx.new_path()
            ctx.arc(ex, ey + 2, 6, math.pi * 1.15, math.pi * 1.85)
            ctx.set_line_width(2.4)
            _rgba(ctx, OUTLINE)
            ctx.stroke()
            continue
        if expr in ("shout", "fear"):  # mở to, lòng trắng hiện rõ
            _ell(ctx, ex, ey, 7.5, 7.5, WHITE, lw=1.4)
            _ell(ctx, ex, ey, 4.2, 4.2, (0.08, 0.05, 0.03), outline=False)
        else:
            _ell(ctx, ex, ey, 6.0, 6.0, (0.1, 0.07, 0.04), outline=False)
            if expr == "angry":  # mí sụp hình chéo
                ctx.new_path()
                ctx.move_to(ex - side * 8, ey - 6 + side * 2)
                ctx.line_to(ex + side * 7, ey - 1)
                ctx.set_line_width(3.2)
                _rgba(ctx, OUTLINE)
                ctx.stroke()
            elif expr == "sad":  # mí rũ xuống
                ctx.new_path()
                ctx.move_to(ex - side * 7, ey - 3)
                ctx.line_to(ex + side * 7, ey - 6)
                ctx.set_line_width(2.4)
                _rgba(ctx, OUTLINE)
                ctx.stroke()
        _circle(ctx, ex + 1.8, ey - 2.2, 1.6, WHITE, outline=False)
    # lông mày
    din, dout = BROW.get(expr, (0, 0))
    for side in (-1, 1):
        if side < 0:
            p, q = (-24, -62 + dout), (-6, -62 + din)
        else:
            p, q = (6, -62 + din), (24, -62 + dout)
        _seg(ctx, p, q, 3.2, OLIVE, outline=False)
    # mũi
    for x in (-3.5, 3.5):
        _circle(ctx, x, -36, 1.3, OLIVE, outline=False)
    # má hồng khi cười
    if expr == "smile":
        for x in (-20, 20):
            _ell(ctx, x, -34, 4.5, 3.0, (0.95, 0.45, 0.25), outline=False, a=0.35)
    # miệng
    if mouth == "X" and expr in ("sad", "angry", "smile"):
        _mouth(ctx, 0, -24, "X", TILT[expr], 9.0)
    else:
        _mouth(ctx, 0, -24, mouth, TILT.get(expr, 0.0), 9.0)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, anim, ph, expr, mouth):
    s = math.sin(TAU * ph)
    run = anim == "run"
    amp = {"walk": 14.0, "run": 22.0, "attack": 6.0}.get(anim, 0.0)
    rot, glow_a, bob, k = 0.0, 0.45 + 0.12 * s, 0.0, 0.0
    if anim in ("idle", "walk", "run"):
        bob = 1.5 * abs(s) * (1.6 if run else 1.0)
    if anim == "attack":
        k = math.sin(math.pi * min(1.0, ph / 0.6)) if ph < 0.6 else 0.0
        glow_a = 0.45 + 0.55 * k
    if anim == "die":
        rot = -90 * min(1.0, ph * 1.3)
        glow_a *= 1 - 0.7 * ph
    if anim == "dead":
        rot, glow_a = -90.0, 0.12

    _ell(ctx, 0, -1, 62, 7, (0, 0, 0), outline=False, a=0.3)  # bóng dưới chân
    ctx.save()
    if rot:
        ctx.rotate(math.radians(rot))
    _glow(ctx, 0, -50 - bob, 125, glow_a)
    # chân: chân xa sẫm trước, chân gần sau
    for x, off, far in ((-26, 0.5, True), (36, 0.5, True), (-38, 0.0, False), (26, 0.0, False)):
        col = BODY_DK if far else BODY
        a = amp * math.sin(TAU * (ph + off)) if amp else 0.0
        lift = max(0.0, -math.cos(TAU * (ph + off))) * (8 if run else 4 if amp else 0)
        top = (x, -30 - bob)
        foot = (x + a, -4 - lift)
        _seg(ctx, top, foot, 13, col)
        fx, fy = foot
        _poly(ctx, [(fx - 6, fy - 3), (fx + 10, fy - 2), (fx + 12, fy + 3), (fx - 6, fy + 4)], col, lw=1.6)
    # đuôi
    _poly(ctx, [(-54, -40 - bob), (-82, -36 - bob), (-56, -28 - bob)], BODY_DK)
    # mai
    _shell_bob = -46 - bob
    _lit(ctx, 0, _shell_bob, 56, 34, GOLD, pattern=True)
    # cổ và đầu
    hx = 70.0
    hy = -68 - bob
    if anim == "attack":
        hx += 12 * k
        for i in range(8):
            ang = math.radians(-20 + i * 360 / 8.0 * 0.5)
            r0 = 40
            r1 = 40 + 26 * k
            _seg(ctx, (hx + r0 * math.cos(ang), hy + r0 * math.sin(ang)),
                 (hx + r1 * math.cos(ang), hy + r1 * math.sin(ang)), 2.5, (1.0, 0.9, 0.4), outline=False)
    _seg(ctx, (44, -50 - bob), (hx - 6, hy + 4), 14, BODY)
    ctx.save()
    ctx.translate(hx, hy + 23)
    ctx.scale(0.5, 0.5)
    _head(ctx, expr, mouth, ph)
    ctx.restore()
    ctx.restore()
    if anim in ("idle", "walk", "run", "attack"):
        _sparks(ctx, [(-44, -92), (48, -100), (-70, -40), (12, -112), (84, -38)], ph)


def _bust(ctx, expr, mouth, ph):
    s = math.sin(TAU * ph)
    _glow(ctx, 0, -40, 110, 0.38 + 0.1 * s)
    _lit(ctx, 0, -2, 92, 50, GOLD, pattern=True)  # mai ló sau vai
    # cổ, vai
    _poly(ctx, [(-48, -6), (-20, -18), (20, -18), (48, -6), (44, 14), (-44, 14)], BODY)
    for x in (-10, 0, 10):
        _seg(ctx, (x - 4, -12), (x + 4, -6), 1.2, OLIVE, outline=False)
    # vây trước
    _poly(ctx, [(-44, 0), (-78, 12), (-72, 24), (-40, 16)], BODY)
    _poly(ctx, [(44, 0), (74, 12), (68, 24), (40, 16)], BODY_DK)
    _head(ctx, expr, mouth, ph)
    _sparks(ctx, [(-70, -70), (70, -80), (-58, -20), (62, -10), (0, -104)], ph)


# ---------------------------------------------------------------- API chính
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F. Tham số kit được nhận để đồng bộ API nhưng Kim Quy không mặc quân phục."""
    if expr not in EXPRS:
        expr = "neutral"
    if mouth not in VISEMES:
        mouth = "X"
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, expr, mouth, ph)
    else:
        _full(ctx, anim, ph, expr, mouth)
    ctx.restore()
