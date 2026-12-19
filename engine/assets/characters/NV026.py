# -*- coding: utf-8 -*-
"""NV026 Tinh Thiều – văn thần Vạn Xuân (542–544).
Áo the nâu (kit K28) với dải lưng và cổ áo lam; búi tóc, trán cao, râu mép mảnh; bút ở tay, kiếm bên hông.
Ánh sáng: nguồn chính từ trên-trái; bóng đổ hắt sang phải. Chỉ dùng cairo, math và engine.rig. Không random, không I/O."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV026", "ten": "Tinh Thiều", "height": 1.0}

TAU = math.tau
CHAR_MAU = hex2rgb("#5D6D7E")
IRON = (0.78, 0.80, 0.84)
WOOD = (0.36, 0.24, 0.14)
INK = (0.08, 0.065, 0.05)
LIP = (0.52, 0.22, 0.20)
LIGHT_RIM = (1.0, 0.93, 0.80)

# khẩu hình: (nửa độ rộng miệng, độ mở, lệch ngang)
VISEME = {
    "X": (2.2, 0.0, 0.0),   # m, b, p: ngậm môi (vạch môi rõ)
    "A": (2.6, 3.6, 0.0),   # a, ă, â: há rộng
    "E": (2.9, 1.9, 0.0),   # e, ê
    "I": (3.4, 0.5, 0.0),   # i, y: môi kéo ngang
    "O": (1.4, 3.1, -0.4),  # o, ô, ơ: tròn đứng
    "U": (1.0, 1.7, 1.0),   # u, ư: chúm mạnh
    "F": (2.5, 0.9, 0.0),   # ph, v: răng trên chạm môi dưới
}

# brow: nâng (+) / nhíu (-); brow_in: hạ đầu trong (+ = giận); eye: mở mắt; corner: khóe miệng; tear
EXPR = {
    "neutral":    dict(brow=0.0, brow_in=0.0, eye=1.0, corner=0.0, tear=False),
    "angry":      dict(brow=-0.8, brow_in=3.6, eye=0.45, corner=-1.4, tear=False),
    "determined": dict(brow=-0.3, brow_in=1.8, eye=0.7, corner=-0.2, tear=False),
    "sad":        dict(brow=1.0, brow_in=-3.0, eye=0.75, corner=-2.4, tear=True),
    "shout":      dict(brow=1.8, brow_in=0.0, eye=1.4, corner=0.0, tear=False),
    "smile":      dict(brow=0.4, brow_in=-0.4, eye=0.38, corner=2.4, tear=False),
    "fear":       dict(brow=2.6, brow_in=-2.2, eye=1.6, corner=-0.8, tear=False),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _palette(kit):
    ao = hex2rgb(kit.get("mau_ao", "#795548"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    return dict(ao=ao, trim=hex2rgb(kit.get("mau_vien", "#FFE082")), skin=skin,
                skin_sh=shade(skin, 0.78), pants=shade(ao, 0.6), shoe=(0.13, 0.10, 0.08), hair=INK)


# ---------------------------------------------------------------- mặt (toạ độ cục bộ, bán kính đầu 9.5)
def _face(ctx, pal, expr, mv, blink):
    E = EXPR.get(expr, EXPR["neutral"])
    skin, sk, hair = pal["skin"], pal["skin_sh"], pal["hair"]
    _circle(ctx, -7.6, -9.4, 4.0, hair)
    _seg(ctx, (-10.0, -11.0), (-4.5, -14.2), 1.0, pal["trim"], outline=False)
    pat = cairo.RadialGradient(-3.5, -4.5, 1.0, 0, 0, 10.5)
    pat.add_color_stop_rgb(0, *mix(skin, (1, 1, 1), 0.22))
    pat.add_color_stop_rgb(0.75, *skin)
    pat.add_color_stop_rgb(1, *sk)
    ctx.arc(0, 0, 9.5, 0, TAU)
    ctx.set_source(pat); ctx.fill_preserve()
    ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    # ánh sáng cạnh trái (nguồn trên-trái)
    ctx.arc(-0.2, 0, 9.0, math.radians(200), math.radians(250))
    ctx.set_line_width(0.9); _c(ctx, LIGHT_RIM, 0.55); ctx.stroke()
    _circle(ctx, -0.8, 0.8, 2.2, sk, outline=False)
    # tóc chải ngược, trán cao
    ctx.new_path()
    ctx.arc(0, 0, 9.9, math.radians(160), math.radians(292))
    ctx.line_to(2.0, -5.2)
    ctx.curve_to(-1.5, -4.0, -5.5, -3.0, -9.3, 3.4)
    ctx.close_path()
    _c(ctx, hair); ctx.fill_preserve(); ctx.set_line_width(1.6); _c(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (-6.0, -6.0), (-1.5, -8.2), 0.7, mix(hair, (1, 1, 1), 0.2), outline=False)
    # lông mày: hai đầu tách riêng, dày để đọc ở cỡ nhỏ
    inner_y = -5.0 + E["brow_in"] * 0.5 + E["brow"] * 0.2
    outer_y = -5.0 - E["brow"] * 0.8 - E["brow_in"] * 0.2
    _seg(ctx, (1.6, inner_y), (6.8, outer_y), 2.3, hair, outline=False)
    # mắt: lòng trắng + đồng tử đậm, mí trên rõ
    dark = (0.10, 0.07, 0.05)
    for x, y, s in ((4.6, -1.0, 1.35), (1.6, -1.3, 0.95)):
        if blink:
            _seg(ctx, (x - 1.5 * s, y), (x + 1.5 * s, y), 1.1, dark, outline=False)
        else:
            ey = E["eye"]
            _poly(ctx, [(x - 1.8 * s, y), (x, y - 1.2 * ey * s), (x + 1.8 * s, y), (x, y + 0.9 * s)],
                  (0.97, 0.95, 0.92), outline=False)
            _circle(ctx, x + 0.3 * s, y + 0.2 * s, 0.85 * s, dark, outline=False)
            _seg(ctx, (x - 1.9 * s, y - 0.4 * s + E["brow_in"] * 0.14),
                 (x + 1.9 * s, y - 1.0 * s * ey), 1.0, dark, outline=False)
    # mũi
    _poly(ctx, [(6.8, -1.6), (8.2, 1.6), (6.9, 2.2)], sk, lw=0.9)
    # râu mép hai sợi và chòm cằm
    _seg(ctx, (5.6, 4.3), (8.0, 3.8), 0.9, hair, outline=False)
    _seg(ctx, (5.4, 4.9), (5.9, 7.4), 0.6, hair, outline=False)
    _poly(ctx, [(6.0, 8.2), (7.2, 7.9), (6.6, 9.0)], hair, outline=False)
    _mouth(ctx, mv, expr)
    if E["tear"]:
        _circle(ctx, 4.4, 2.8, 1.1, (0.72, 0.88, 1.0), lw=0.7)
        _circle(ctx, 4.1, 2.5, 0.35, (1, 1, 1), outline=False)


def _mouth(ctx, mv, expr):
    w, h, dx = mv
    c = EXPR.get(expr, EXPR["neutral"])["corner"]
    if expr == "shout":
        w = max(w, 2.6); h = max(h, 3.8)
    elif expr == "fear":
        h = max(h, 2.2)
    elif expr == "smile":
        w += 0.5
    mx, my = 6.0 + dx, 5.4
    L = (mx - w, my - c * 0.7)
    R = (mx + w, my - c)
    if h < 0.3:  # ngậm môi: vạch môi rõ, môi trên và dưới
        _seg(ctx, L, R, 1.1, LIP, outline=False)
        _seg(ctx, (L[0] + 0.5, L[1] + 0.9), (R[0] - 0.5, R[1] + 0.9), 0.5, shade(LIP, 0.8), outline=False)
        return
    ctx.move_to(*L)
    ctx.curve_to(mx - w * 0.4, my - h * 0.5 - 0.3, mx + w * 0.4, my - h * 0.5 - 0.3, *R)
    ctx.curve_to(mx + w * 0.45, my + h * 0.5 + 0.5, mx - w * 0.45, my + h * 0.5 + 0.5, *L)
    ctx.close_path()
    _c(ctx, (0.36, 0.12, 0.12) if h > 0.7 else LIP)
    ctx.fill_preserve(); ctx.set_line_width(0.7); _c(ctx, OUTLINE); ctx.stroke()
    if h > 1.2:  # răng trên
        top = my - h * 0.45
        _poly(ctx, [(mx - w * 0.6, top), (mx + w * 0.6, top), (mx + w * 0.6, top + h * 0.3), (mx - w * 0.6, top + h * 0.3)],
              (0.96, 0.94, 0.86), outline=False)
    if h <= 1.0 and w > 2.2:  # F: răng trên chạm môi dưới
        _poly(ctx, [(mx - w * 0.5, my - 0.6), (mx + w * 0.5, my - 0.6), (mx + w * 0.5, my + 0.2), (mx - w * 0.5, my + 0.2)],
              (0.96, 0.94, 0.86), outline=False)
    if h > 2.5 and w < 1.8:  # O/U: môi chúm tối đậm
        ctx.arc(mx, my, 0.6, 0, TAU); _c(ctx, INK); ctx.fill()


# ---------------------------------------------------------------- phần thân
def _shadow(ctx):
    # nguồn sáng trên-trái nên bóng hắt sang phải
    ctx.save(); ctx.translate(8, 0); ctx.scale(1, 0.16); ctx.arc(0, 0, 40, 0, TAU); ctx.restore()
    _c(ctx, (0.05, 0.04, 0.03), 0.32); ctx.fill()


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 9.5, col)
    _seg(ctx, e, h, 8.5, col)
    m = mix(sh, e, 0.5)
    _seg(ctx, (m[0] - 2, m[1]), (m[0] + 2, m[1] + 3), 1.0, shade(col, 0.7), outline=False)
    mouth = mix(e, h, 0.8)
    _seg(ctx, (mouth[0] - 3, mouth[1]), (mouth[0] + 3, mouth[1]), 1.6, shade(col, 0.72), outline=False)
    _circle(ctx, h[0], h[1], 3.0, skin, lw=1)
    return h, a[0] + a[1]


def _leg(ctx, hip, lg, col, shoe):
    k = _pt(hip, lg[0], 25)
    f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 9, col)
    _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], shoe, lw=1)


def _robe(ctx, pal, sh, hip, hy, p):
    ao = pal["ao"]
    # vạt áo bị kẹp để không biến dạng khi chân đung đưa
    sw = max(-2.5, min(2.5, p["legF"][0] * 0.10))
    sw2 = max(-2.5, min(2.5, -p["legB"][0] * 0.10))
    pts = [(sh[0] - 11, sh[1] + 3), (sh[0] - 7, sh[1] - 1), (sh[0] + 7, sh[1] - 1), (sh[0] + 11, sh[1] + 3),
           (hip[0] + 12, hip[1] + 6), (hip[0] + 19 + sw, hy + 2), (hip[0] - 19 + sw2, hy + 2), (hip[0] - 12, hip[1] + 6)]
    _poly(ctx, pts, ao, lw=2)
    # mảng tối phía phải (đối diện nguồn sáng)
    _poly(ctx, [(sh[0] + 1, sh[1]), (sh[0] + 11, sh[1] + 3), (hip[0] + 12, hip[1] + 6),
                (hip[0] + 19 + sw, hy + 2), (hip[0] + 2, hy + 2)], shade(ao, 0.70), outline=False)
    # viền sáng cạnh trái (nguồn trên-trái)
    _seg(ctx, (sh[0] - 9, sh[1] + 3), (hip[0] - 13, hip[1] + 6), 1.6, mix(ao, LIGHT_RIM, 0.35), outline=False)
    _seg(ctx, (sh[0] - 7, sh[1] + 4), (hip[0] - 10, hip[1] + 4), 2.0, mix(ao, (1, 1, 1), 0.22), outline=False)
    _seg(ctx, (hip[0] - 4, hip[1] + 8), (hip[0] - 7 + sw2, hy), 1.0, shade(ao, 0.6), outline=False)
    _seg(ctx, (hip[0] - 9 + sw2, hy + 1), (hip[0] + 12 + sw, hy + 1), 2.0, pal["trim"], outline=False)
    # cổ áo chữ V
    _poly(ctx, [(sh[0] - 8, sh[1] + 0.5), (sh[0] + 8, sh[1] + 0.5), (sh[0] + 1, sh[1] + 15)], pal["trim"], outline=False)
    _poly(ctx, [(sh[0] - 4.5, sh[1] + 0.5), (sh[0] + 4.5, sh[1] + 0.5), (sh[0] + 0.5, sh[1] + 10)], CHAR_MAU, outline=False)
    _seg(ctx, (hip[0] - 13, hip[1] + 6), (hip[0] + 13, hip[1] + 6), 4, CHAR_MAU, outline=False)
    _seg(ctx, (hip[0] + 10, hip[1] + 8), (hip[0] + 14, hip[1] + 19), 2.2, CHAR_MAU, outline=False)


def _sheath(ctx, hip, pal):
    _seg(ctx, (hip[0] - 8, hip[1] - 4), (hip[0] - 27, hip[1] + 22), 3.6, WOOD)
    _seg(ctx, (hip[0] - 8, hip[1] - 4), (hip[0] - 12, hip[1] - 10), 2.6, pal["trim"])


def _sword(ctx, h, ang, pal):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (math.cos(a), -math.sin(a))
    guard = (h[0] - d[0] * 3, h[1] - d[1] * 3)
    tip = (h[0] + d[0] * 44, h[1] + d[1] * 44)
    _seg(ctx, guard, tip, 3.0, IRON)
    _seg(ctx, (guard[0] + n[0] * 5, guard[1] + n[1] * 5), (guard[0] - n[0] * 5, guard[1] - n[1] * 5), 2.5, pal["trim"])


def _brush(ctx, h, ang):
    tip = _pt(h, ang, 26)
    _seg(ctx, h, tip, 2.4, (0.55, 0.38, 0.20))
    _seg(ctx, _pt(h, ang, 19), tip, 2.4, INK, outline=False)


def _full(ctx, pal, anim, ph, expr, mv):
    p = pose(anim, ph, "slash")
    blink = anim == "idle" and 0.92 < (ph % 1.0) < 0.96
    skin, ao = pal["skin"], pal["ao"]
    _shadow(ctx)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    hy = hip[1] + 42
    hB, aB = _arm(ctx, sh, p["armB"], shade(ao, 0.8), skin)
    if anim == "attack":
        _sword(ctx, hB, aB, pal)
    else:
        _sheath(ctx, hip, pal)
    _leg(ctx, hip, p["legB"], shade(pal["pants"], 0.85), pal["shoe"])
    _leg(ctx, hip, p["legF"], pal["pants"], pal["shoe"])
    _robe(ctx, pal, sh, hip, hy, p)
    neck = [(head[0] - 3.2, head[1] + 6), (head[0] + 3.2, head[1] + 6), (sh[0] + 3.4, sh[1] + 2), (sh[0] - 3.4, sh[1] + 2)]
    _poly(ctx, neck, pal["skin_sh"], outline=False)
    ctx.save()
    ctx.translate(*head)
    _face(ctx, pal, expr, mv, blink)
    ctx.restore()
    hF, aF = _arm(ctx, sh, p["armF"], ao, skin)
    _brush(ctx, hF, aF)
    ctx.restore()


def _bust(ctx, pal, ph, expr, mv):
    ao = pal["ao"]
    blink = 0.92 < (ph % 1.0) < 0.96
    ctx.save()
    ctx.translate(0, 1.2 * math.sin(TAU * ph))
    body = [(-40, 40), (-40, 6), (-34, -12), (-20, -22), (0, -24), (20, -22), (34, -12), (40, 6), (40, 40)]
    _poly(ctx, body, ao, lw=2.5)
    _poly(ctx, [(4, -22), (20, -22), (34, -12), (40, 6), (40, 40), (10, 40)], shade(ao, 0.70), outline=False)
    _poly(ctx, [(-34, -12), (-26, -18), (-28, 8), (-36, 4)], mix(ao, LIGHT_RIM, 0.3), outline=False)
    _poly(ctx, [(-22, -22), (22, -22), (0, -2)], pal["trim"], outline=False)
    _poly(ctx, [(-12, -22), (12, -22), (0, -6)], CHAR_MAU, outline=False)
    _seg(ctx, (-40, 14), (40, 14), 5, CHAR_MAU, outline=False)
    _poly(ctx, [(-7, -36), (7, -36), (8, -20), (-8, -20)], pal["skin_sh"], outline=False)
    # tay phải cầm bút: áo phồng sát thân, bút chúc xuống-phải
    _seg(ctx, (24, -18), (28, 0), 13, ao)
    _seg(ctx, (25, -6), (31, -6), 2, shade(ao, 0.7), outline=False)
    _circle(ctx, 28, 3, 4.2, pal["skin"], lw=1.2)
    _brush(ctx, (28, 3), 115)
    ctx.translate(0, -42)
    ctx.scale(2.9, 2.9)
    _face(ctx, pal, expr, mv, blink)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất. view="bust": cận cảnh, gốc giữa ngực."""
    pal = _palette(kit)
    mv = VISEME.get(mouth, VISEME["X"])
    if expr not in EXPR:
        expr = "neutral"
    ctx.save()
    if view == "bust":
        _bust(ctx, pal, ph, expr, mv)
    else:
        _full(ctx, pal, anim, ph, expr, mv)
    ctx.restore()
