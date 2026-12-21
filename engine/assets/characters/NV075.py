# -*- coding: utf-8 -*-
"""NV075 Lý Kế Nguyên: tướng thủy quân Đại Việt (1076–1077), giáp lam, cầm giáo, đứng trên thuyền chiến.
Quân phục K14 (áo đỏ, viền vàng, mũ đồng). Ánh sáng chính từ trên trái (buổi trưa), bóng đổ ở phải và dưới chân."""
import math
from engine.rig import pose, _seg, _poly, _circle, _pt, _weapon, OUTLINE, hex2rgb, shade, mix

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

META = {"id": "NV075", "ten": "Lý Kế Nguyên", "height": 1.0}

TAU = math.tau
BLUE = hex2rgb("#1F618D")
BLUE_DARK = shade(BLUE, 0.7)
FEATURE = (0.10, 0.07, 0.05)
MOUTH_IN = (0.62, 0.16, 0.13)
MOUTH_RIM = (0.30, 0.08, 0.06)
TEETH = (0.97, 0.95, 0.88)
BRONZE = (0.62, 0.48, 0.24)
EYE_WHITE = (0.96, 0.94, 0.88)
LIGHT_DIR = (-0.6, -0.8)   # nguồn sáng từ trên trái

BROW = {"neutral": (0.0, -0.2), "angry": (1.7, -1.2), "determined": (0.7, 0.3),
        "sad": (-1.6, 0.3), "shout": (-1.2, -2.2), "smile": (-0.3, -0.7), "fear": (-2.2, -2.6)}
EYE = {"neutral": 1.0, "angry": 0.6, "determined": 0.75, "sad": 0.7,
       "shout": 1.25, "smile": 0.25, "fear": 1.35}
MOUTH_DY = {"neutral": 0.0, "angry": 0.6, "determined": 0.2, "sad": 1.4,
            "shout": 0.0, "smile": -1.4, "fear": 0.4}
MOUTH_OPEN = {"neutral": 1.0, "angry": 1.0, "determined": 0.6, "sad": 1.0,
              "shout": 1.6, "smile": 1.0, "fear": 1.3}
VIS = {"X": (1.3, 0.0), "A": (1.5, 2.2), "E": (1.6, 1.0), "I": (2.1, 0.5),
       "O": (0.9, 1.4), "U": (0.7, 0.7), "F": (1.4, 0.35)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _wash(ctx, pts, a=0.22):
    """Lớp tối phủ lên mặt khuất sáng."""
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.set_source_rgba(0.05, 0.03, 0.02, a)
    ctx.fill()


def _shadow(ctx, cx=0.0, w=58.0, y=0.0, lean=0.0):
    """Bóng đổ dẹt dưới chân/đáy bán thân; lệch về phải theo nguồn sáng trái-trên."""
    ctx.save()
    ctx.translate(cx + 6 + lean, y)
    ctx.scale(1.0, 0.13)
    ctx.arc(0, 0, w, 0, TAU)
    ctx.set_source_rgba(0, 0, 0, 0.32)
    ctx.fill()
    ctx.restore()


def _head_shade(ctx, hx, hy, r, skin):
    """Đầu: nền da, mảng tối phía phải-dưới (ngược hướng sáng), có đường bóng sáng trên trái."""
    _circle(ctx, hx, hy, r, skin)
    ctx.move_to(hx, hy)
    ctx.arc(hx, hy, r * 0.98, -1.2, 1.5)
    ctx.close_path()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.24)
    ctx.fill()
    ctx.save()
    ctx.translate(hx - 0.35 * r, hy - 0.4 * r)
    ctx.scale(1.0, 0.7)
    ctx.arc(0, 0, r * 0.28, 0, TAU)
    ctx.restore()
    _c(ctx, mix(skin, (1, 1, 1), 0.35), 0.55)
    ctx.fill()


def _cap(ctx, hx, hy, k, trim):
    """Nón đồng chóp nhọn; k nhỏ ở toàn thân để không che mắt; điểm sáng bên trái."""
    _poly(ctx, [(hx - 8.5 * k, hy - 4 * k), (hx + 8.5 * k, hy - 4 * k), (hx + 1 * k, hy - 17 * k)], BRONZE, lw=1.5 * k)
    _poly(ctx, [(hx + 1 * k, hy - 17 * k), (hx + 8.5 * k, hy - 4 * k), (hx + 3 * k, hy - 4 * k)],
          shade(BRONZE, 0.72), outline=False)
    _seg(ctx, (hx - 9 * k, hy - 4 * k), (hx + 9 * k, hy - 4 * k), 2.4 * k, trim, outline=False)
    _seg(ctx, (hx - 4 * k, hy - 6 * k), (hx - 1.5 * k, hy - 14 * k), 0.8 * k, mix(BRONZE, (1, 1, 1), 0.4), outline=False)


def _mouth(ctx, mx, my, k, vis, expr, skin, bearded):
    """Khẩu hình tiếng Việt; biểu cảm chỉnh độ chùng khóe miệng và độ mở."""
    w, h = VIS.get(vis, VIS["X"])
    dy = MOUTH_DY.get(expr, 0.0) * k
    w *= k
    h *= k * MOUTH_OPEN.get(expr, 1.0)
    L = (mx - w, my + dy)
    R = (mx + w, my + dy)
    if bearded:
        ctx.save()
        ctx.translate(mx, my + dy * 0.5)
        ctx.scale(1.0, 0.8)
        ctx.arc(0, 0, w + 1.6 * k, 0, TAU)
        ctx.restore()
        _c(ctx, shade(skin, 0.97))
        ctx.fill()
    if h < 0.15 * k:
        ctx.move_to(*L)
        ctx.curve_to(mx - w * 0.5, my, mx + w * 0.5, my, *R)
        ctx.set_line_width(max(1.0, 0.8 * k))
        ctx.set_line_cap(1)
        _c(ctx, MOUTH_RIM)
        ctx.stroke()
        return
    ctx.move_to(*L)
    ctx.curve_to(mx - w * 0.5, my - h, mx + w * 0.5, my - h, *R)
    ctx.curve_to(mx + w * 0.5, my + h, mx - w * 0.5, my + h, *L)
    ctx.close_path()
    _c(ctx, MOUTH_IN)
    ctx.fill_preserve()
    ctx.set_line_width(max(0.9, 0.5 * k))
    _c(ctx, MOUTH_RIM)
    ctx.stroke()
    if vis in ("F", "E", "I") and h > 0.6 * k:
        _poly(ctx, [(mx - w * 0.75, my - h * 0.7), (mx + w * 0.75, my - h * 0.7),
                    (mx + w * 0.75, my - h * 0.1), (mx - w * 0.75, my - h * 0.1)], TEETH, outline=False)


def _face(ctx, hx, hy, k, expr, vis, frontal, beard, skin):
    """Mặt: lông mày, mắt (có lòng trắng khi k đủ lớn), mũi, râu, miệng. k = tỉ lệ nét mặt."""
    br_in, br_out = BROW.get(expr, BROW["neutral"])
    eo = EYE.get(expr, 1.0)
    y0 = hy - 2.6 * k
    if frontal:
        eyes = [(hx - 3.4 * k, 1), (hx + 3.4 * k, -1)]
    else:
        eyes = [(hx + 3.0 * k, 1)]
    for ex, s in eyes:
        inner = (ex + s * 2.2 * k, y0 + br_in * k)
        outer = (ex - s * 2.2 * k, y0 + br_out * k)
        _seg(ctx, inner, outer, max(2.0, 1.4 * k), FEATURE, outline=False)
        ew = max(1.0, 1.0 * k)
        if k >= 1.2:
            ctx.save()
            ctx.translate(ex, hy - 1.2 * k)
            ctx.scale(1.0, eo)
            ctx.arc(0, 0, ew * 1.35, 0, TAU)
            ctx.restore()
            _c(ctx, EYE_WHITE)
            ctx.fill()
        ctx.save()
        ctx.translate(ex, hy - 1.2 * k)
        ctx.scale(1.0, eo)
        ctx.arc(0, 0, ew, 0, TAU)
        ctx.restore()
        _c(ctx, FEATURE)
        ctx.fill()
        if k > 2:
            _circle(ctx, ex + 0.3 * k, hy - 1.7 * k, 0.28 * k, (1, 1, 1), outline=False)
        if k > 2 and expr in ("sad", "fear"):
            _seg(ctx, (ex - 0.8 * k, hy - 0.1 * k), (ex + 0.8 * k, hy - 0.1 * k), 0.4 * k,
                 mix(skin, (0.8, 0.4, 0.4), 0.4), outline=False)
    mx = hx if frontal else hx + 4.5 * k
    my = hy + 5.0 * k
    if frontal:
        _seg(ctx, (hx, hy - 1 * k), (hx - 0.6 * k, hy + 2.6 * k), 0.9 * k, shade(skin, 0.72), outline=False)
    else:
        _poly(ctx, [(hx + 7.6 * k, hy - 1.2 * k), (hx + 9.6 * k, hy + 2.2 * k), (hx + 7.2 * k, hy + 2.8 * k)],
              shade(skin, 0.92), lw=1.0)
    if beard:
        if frontal:
            _poly(ctx, [(hx - 5.5 * k, hy + 7.0 * k), (hx + 5.5 * k, hy + 7.0 * k),
                        (hx + 4 * k, hy + 9.6 * k), (hx, hy + 11 * k), (hx - 4 * k, hy + 9.6 * k)], FEATURE, lw=1.0)
            _seg(ctx, (hx - 3 * k, hy + 8.0 * k), (hx - 1.5 * k, hy + 9.6 * k), 0.6 * k,
                 mix(FEATURE, (1, 1, 1), 0.3), outline=False)
            _poly(ctx, [(hx - 5 * k, hy + 2.6 * k), (hx + 5 * k, hy + 2.6 * k),
                        (hx + 4.2 * k, hy + 4.0 * k), (hx - 4.2 * k, hy + 4.0 * k)], FEATURE, outline=False)
        else:
            _poly(ctx, [(hx + 1 * k, hy + 3 * k), (hx + 6.5 * k, hy + 3.5 * k), (hx + 5 * k, hy + 9.5 * k),
                        (hx - 1 * k, hy + 8.5 * k)], FEATURE, lw=1.0)
    _seg(ctx, (mx - 2.6 * k, my - 1.6 * k), (mx + 2.6 * k, my - 1.6 * k), 1.3 * k, FEATURE, outline=False)
    _mouth(ctx, mx, my, k, vis, expr, skin, beard and frontal)


def _arm_hand(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, col)
    _seg(ctx, e, h, 6, col)
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
    return h, a[0] + a[1]


def _draw_bust(ctx, kit, ph, expr, vis, cloth, trim, skin):
    k = 3.15
    bob = 1.2 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, bob)
    _shadow(ctx, 0, 66, 7, 4)
    _poly(ctx, [(-62, 6), (62, 6), (56, -30), (-56, -30)], cloth)
    _circle(ctx, -50, -30, 14, BLUE)
    _circle(ctx, 50, -30, 14, BLUE)
    _seg(ctx, (0, -36), (0, -54), 15, skin, outline=False)
    _wash(ctx, [(4, -36), (4, -54), (14, -54), (14, -36)], 0.28)   # bóng cổ đổ từ đầu
    _poly(ctx, [(-46, 0), (46, 0), (44, -36), (-44, -36)], BLUE, lw=2)
    for y in (-8, -17, -26):
        _seg(ctx, (-44, y), (44, y), 1.2, BLUE_DARK, outline=False)
    _poly(ctx, [(-14, -36), (14, -36), (0, -22)], cloth, lw=1.2)
    _seg(ctx, (-56, 4), (56, 4), 5, trim, outline=False)
    _wash(ctx, [(18, 0), (46, 0), (44, -36), (18, -36)], 0.28)
    _wash(ctx, [(20, 6), (62, 6), (56, -30), (46, -30)], 0.24)
    _seg(ctx, (-30, -22), (-38, -4), 2.2, mix(BLUE, (1, 1, 1), 0.35), outline=False)
    hx, hy = 0.0, -70.0
    _head_shade(ctx, hx, hy, 9.5 * k, skin)
    _face(ctx, hx, hy, k, expr, vis, True, True, skin)
    _cap(ctx, hx, hy, k, trim)
    ctx.restore()


def _draw_full(ctx, kit, anim, ph, expr, vis, cloth, trim, skin):
    if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
        anim = "idle"
    p = pose(anim, ph, "thrust")
    pants = shade(cloth, 0.55)
    _shadow(ctx, 0, 78 if p["rot"] else 62, 0, 6)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 14)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k_ = _pt(hip, lg[0], 25)
        f = _pt(k_, lg[0] - lg[1], 24)
        _seg(ctx, hip, k_, 9, col)
        _seg(ctx, k_, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    hB, aB = _arm_hand(ctx, sh, p["armB"], shade(cloth, 0.8), skin)
    _weapon_if(ctx, "spear", hB, aB, kit, 0.0, ph)
    leg(p["legB"], shade(pants, 0.8))
    _poly(ctx, [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
                (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])], cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, BLUE, lw=1.5)
    for i in range(1, 3):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, BLUE_DARK, outline=False)
    _wash(ctx, [mid, (mid[0] + 10 * n[0], mid[1] + 10 * n[1]), (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), sh], 0.26)
    _seg(ctx, (sh[0] - 9 * n[0] + 1, sh[1] - 9 * n[1] + 2), (mid[0] - 8 * n[0] + 1, mid[1] - 8 * n[1] + 2),
         1.6, mix(BLUE, (1, 1, 1), 0.35), outline=False)
    _seg(ctx, (sh[0] - 8 * n[0], sh[1] - 8 * n[1] - 1), (sh[0] + 8 * n[0], sh[1] + 8 * n[1] - 1), 3,
         cloth, outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(BLUE, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)
    leg(p["legF"], pants)
    _seg(ctx, sh, head, 5, skin)
    hx, hy = head
    _head_shade(ctx, hx, hy, 9.5, skin)
    # toàn thân: nét mặt phóng đại để đọc được ở cỡ nhỏ
    _face(ctx, hx, hy, 1.5, expr, vis, False, True, skin)
    _cap(ctx, hx, hy, 0.8, trim)
    _circle(ctx, sh[0], sh[1], 6.5, BLUE)
    _arm_hand(ctx, sh, p["armF"], cloth, skin)
    ctx.restore()


def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Lý Kế Nguyên.
    view="full": toàn thân, gốc chạm đất, quay mặt phải, 100 đơn vị = 1,8 m.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    if expr not in BROW:
        expr = "neutral"
    vis = mouth if mouth in VIS else "X"
    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD600"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit, ph % 1.0, expr, vis, cloth, trim, skin)
    else:
        _draw_full(ctx, kit, anim, ph % 1.0, expr, vis, cloth, trim, skin)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
