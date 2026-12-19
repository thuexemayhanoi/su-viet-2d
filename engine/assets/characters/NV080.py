# -*- coding: utf-8 -*-
"""NV080 Tô Giám - Tri châu Ung Châu (1075-1076), tướng nhà Tống.
Vẽ cắt giấy 2D bằng cairo. Chỉ dùng math, pycairo và engine.rig (hàm tiện ích)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV080", "ten": "Tô Giám", "height": 1.0}

TAU = math.tau
IRON = (0.80, 0.82, 0.85)
GREY = (0.84, 0.84, 0.82)
BROW = (0.30, 0.24, 0.21)
INK = (0.10, 0.07, 0.05)
NAVY = hex2rgb("#17202A")
MOUTH_IN = (0.28, 0.08, 0.07)
TEETH = (0.95, 0.94, 0.90)
DEF = {"mau_ao": "#37474F", "mau_giap": "#546E7A", "mau_vien": "#E53935",
       "mau_da": "#D9B38C", "mau_co": "#B71C1C", "mu": "pointed_iron"}

# khẩu hình: (nửa rộng, nửa mở, chu môi). E: rộng, mở vừa; I: rất hẹp; O: tròn mở; U: chu môi
VIS = {"X": (2.8, 0.0, 0), "A": (2.8, 4.2, 0), "E": (4.2, 1.6, 0), "I": (3.0, 0.7, 0),
       "O": (1.8, 3.4, 0), "U": (1.3, 1.2, 1), "F": (2.8, 1.0, 0)}
# biểu cảm: (độ hạ đuôi mày trong, độ mở mắt, độ nhếch khóe miệng, mở miệng thêm, độ hạ mí ngoài)
EXPR = {"neutral": (0.0, 1.0, 0.0, 0.0, 0.0), "angry": (2.8, 0.40, -2.4, 0.0, 0.0),
        "determined": (1.4, 0.7, -0.6, 0.0, 0.0), "sad": (-2.2, 0.9, -2.0, 0.0, 1.4),
        "shout": (-0.8, 1.6, 0.0, 2.6, 0.0), "smile": (-0.2, 0.4, 2.0, 0.0, 0.0),
        "fear": (-2.4, 1.7, 0.0, 1.8, 0.0)}

LIGHT = (-0.62, -0.78)   # hướng ánh sáng (từ trên-trái), dùng để nghiêng đường bóng


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _mk(pts):
    def f(c):
        c.move_to(*pts[0])
        for q in pts[1:]:
            c.line_to(*q)
        c.close_path()
    return f


def _circ(cx, cy, r):
    def f(c):
        c.new_sub_path()
        c.arc(cx, cy, r, 0, TAU)
        c.close_path()
    return f


def _lit(ctx, path, base, sx, sh=0.78, lw=2.0, slant=0.5):
    """Tô hình với bóng đổ theo hướng ánh sáng trên-trái: vùng tối nằm phía phải-dưới,
    đường biên nghiêng (slant) thay vì thẳng đứng; tách vùng sáng/tối bằng một đường chéo."""
    path(ctx); _c(ctx, base); ctx.fill()
    ctx.save(); path(ctx); ctx.clip()
    ctx.move_to(sx, -900); ctx.line_to(sx + 1800, -900)
    ctx.line_to(sx + 1800, 1800); ctx.line_to(sx - 900 * slant, 1800)
    ctx.close_path(); _c(ctx, shade(base, sh)); ctx.fill()
    # dải sáng mỏng dọc mép trái-trên (phản xạ nhẹ)
    ctx.move_to(sx - 1800 * 0.3, -900); ctx.line_to(sx - 1800 * 0.3 + 120, -900)
    ctx.line_to(sx - 1800 * 0.3 - 500, 1800); ctx.line_to(sx - 1800 * 0.3 - 620, 1800)
    ctx.close_path(); _c(ctx, mix(base, (1, 1, 1), 0.18), 0.5); ctx.fill()
    ctx.restore()
    path(ctx); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _kit_colors(kit):
    g = lambda k: kit.get(k, DEF[k])
    return (hex2rgb(g("mau_ao")), hex2rgb(g("mau_giap")), hex2rgb(g("mau_vien")),
            hex2rgb(g("mau_da")), hex2rgb(g("mau_co")))


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    c = math.cos(TAU * ph)
    p = dict(lean=0.0, bob=0.0, legF=(0.0, 4.0), legB=(0.0, 4.0),
             armF=(12.0, 22.0), armB=(-8.0, 18.0), rot=0.0)
    if anim == "idle":
        p["bob"] = 0.7 * s
        p["armF"] = (16.0, 30.0)
    elif anim in ("walk", "run"):
        run = anim == "run"
        amp = 36.0 if run else 22.0
        lift = 30.0 if run else 14.0
        p["legF"] = (amp * s, 6 + lift * max(0.0, -c))
        p["legB"] = (-amp * s, 6 + lift * max(0.0, c))
        p["bob"] = 2.2 * abs(s) * (1.6 if run else 1.0)
        p["lean"] = 12.0 if run else 4.0
        p["armF"] = (10 - (30 if run else 16) * s, 45 if run else 20)
        p["armB"] = (-8 + (30 if run else 16) * s, 40)
    elif anim == "attack":
        # chuẩn bị (lùi, giơ kiếm) -> bổ xuống với đà dồn người tới -> thu về, có nhún sau cú chém
        if ph < 0.30:
            k = ph / 0.30
            k2 = k * k * (3 - 2 * k)
            p["armF"] = (20 + 150 * k2, 25 - 15 * k2)
            p["legF"] = (20.0, 8.0); p["legB"] = (-16.0, 6.0)
            p["bob"] = 2.0 * k
            p["lean"] = -6 * k
        elif ph < 0.52:
            t = (ph - 0.30) / 0.22
            t3 = t * t * t
            p["armF"] = (170 - 175 * t3, 10 + 10 * t3)
            p["lean"] = -6 + 24 * t3
            p["legF"] = (20 + 8 * t, 8 + 10 * t); p["legB"] = (-16 - 8 * t, 6)
            p["bob"] = 2.0 - 9 * t3
        else:
            r = (ph - 0.52) / 0.48
            ease = 1 - (1 - r) ** 2
            p["armF"] = (-5 + 25 * ease, 20 + 2 * ease)
            p["lean"] = 18 * (1 - ease)
            p["legF"] = (28 - 8 * ease, 18 - 10 * ease); p["legB"] = (-24 + 8 * ease, 6)
            p["bob"] = -7 * (1 - ease)
        p["armB"] = (-30, 30)
    elif anim == "die":
        k = min(1.0, ph * 1.3)
        p["rot"] = -95 * k
        p["armF"] = (60 + 60 * ph, 30); p["armB"] = (80, 20)
        p["legF"] = (20 * ph, 20); p["legB"] = (-10, 10)
    elif anim == "dead":
        p["rot"] = -95
        p["armF"] = (120, 30); p["armB"] = (90, 10)
        p["legF"] = (20, 20); p["legB"] = (-10, 10)
    return p


# ---------------------------------------------------------------- mặt
def _brow(ctx, x0, y0, x1, y1, u):
    """Lông mày đen nâu, dày gốc và thuôn dần về đuôi."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    w0, w1 = 1.8 * u, 0.7 * u
    _poly(ctx, [(x0 + nx * w0, y0 + ny * w0), (x1 + nx * w1, y1 + ny * w1),
                (x1 - nx * w1, y1 - ny * w1), (x0 - nx * w0, y0 - ny * w0)], BROW, outline=False)


def _eye(ctx, x, y, u, eo, tin, outer, skin):
    """Mắt: lòng trắng, tròng đen có điểm sáng, mí trên tô bóng và mí dưới nhạt."""
    ry = 0.62 * u * max(eo, 0.25)
    ctx.save(); ctx.translate(x, y); ctx.scale(1.0, ry / u)
    ctx.arc(0, 0, 1.15 * u, 0, TAU); ctx.restore()
    _c(ctx, (0.97, 0.95, 0.91)); ctx.fill_preserve()
    ctx.set_line_width(1.0); _c(ctx, INK); ctx.stroke()
    _circle(ctx, x + 0.25 * u, y + 0.05 * u, 0.55 * u, (0.07, 0.05, 0.04), outline=False)
    _circle(ctx, x + 0.05 * u, y - 0.15 * u, 0.18 * u, (1, 1, 1), outline=False)
    # mí trên: dải tối dày, hạ theo biểu cảm
    lid_y = y - ry * 0.9
    _poly(ctx, [(x - 1.3 * u, lid_y + 0.2 * u * outer), (x + 1.3 * u, lid_y - 0.2 * u * tin),
                (x + 1.3 * u, lid_y - 0.9 * u), (x - 1.3 * u, lid_y - 0.9 * u)], INK, outline=False)
    _seg(ctx, (x - 0.9 * u, y + 1.2 * u), (x + 0.9 * u, y + 1.2 * u), 0.5 * u, shade(skin, 0.6), outline=False)


def _face(ctx, cx, cy, u, expr, mouth, skin):
    """Mặt quay sang phải. u = đơn vị mặt."""
    tin, eo, corner, extra, outer = EXPR.get(expr, EXPR["neutral"])
    # lông mày: đuôi trong hạ khi giận, nhướng khi sợ/buồn
    _brow(ctx, cx - 4.4 * u, cy - 3.6 * u + outer * u, cx - 0.8 * u, cy - 3.4 * u + tin * u, u)
    _brow(ctx, cx + 4.2 * u, cy - 3.6 * u + outer * u, cx + 1.8 * u, cy - 3.4 * u + tin * u, u)
    for ex in (-2.6, 3.0):
        _eye(ctx, cx + ex * u, cy - 0.8 * u, u, eo, tin, outer, skin)
    # nếp nhăn trán khi giận
    if tin > 1.0:
        for k in (-1.0, 1.0):
            _seg(ctx, (cx + k * 0.8 * u, cy - 6.6 * u), (cx + k * 0.4 * u, cy - 5.6 * u), 0.6 * u, shade(skin, 0.6), outline=False)
    # sống mũi sáng (mặt nhận ánh sáng trên-trái) + cánh mũi tối
    _seg(ctx, (cx + 0.2 * u, cy - 0.8 * u), (cx + 1.2 * u, cy + 1.8 * u), 1.1 * u, mix(skin, (1, 1, 1), 0.25), outline=False)
    _seg(ctx, (cx + 0.9 * u, cy - 0.5 * u), (cx + 1.8 * u, cy + 2.2 * u), 1.4 * u, shade(skin, 0.72), outline=False)
    _seg(ctx, (cx + 0.5 * u, cy + 2.4 * u), (cx + 1.9 * u, cy + 2.5 * u), 0.8 * u, INK, outline=False)
    # nếp mũi-má (nasolabial): đậm hơn khi cười/giận/hò hét
    nl = 0.6 + 0.4 * abs(corner) / 2.4 + 0.3 * extra / 2.6
    _seg(ctx, (cx - 0.6 * u, cy + 2.8 * u), (cx - 2.4 * u, cy + 5.6 * u), 0.8 * u * nl, shade(skin, 0.55), outline=False)
    _seg(ctx, (cx + 2.6 * u, cy + 2.8 * u), (cx + 3.8 * u, cy + 5.6 * u), 0.8 * u * nl, shade(skin, 0.55), outline=False)
    # ria mép đen mảnh
    _seg(ctx, (cx - 0.8 * u, cy + 3.9 * u), (cx + 2.8 * u, cy + 3.7 * u), 1.0 * u, BROW, outline=False)
    _mouth(ctx, cx, cy, u, mouth, corner, extra)


def _mouth(ctx, cx, cy, u, vis, corner, extra):
    w, h, pout = VIS.get(vis, VIS["X"])
    mx, my = cx + 0.8 * u, cy + 6.4 * u
    if vis == "X":
        y = my - corner * 0.5 * u
        _seg(ctx, (mx - 2.6 * u, y), (mx + 2.6 * u, y), 1.6 * u, (0.40, 0.16, 0.12), outline=False)
        _seg(ctx, (mx - 2.2 * u, y + 1.0 * u), (mx + 2.2 * u, y + 1.0 * u), 1.1 * u, (0.75, 0.48, 0.38), outline=False)
        return
    h = h + extra
    if pout:
        # U: môi chu ra, lỗ tròn nhỏ tối, viền môi sáng
        _circle(ctx, mx + 0.6 * u, my, 1.3 * u, MOUTH_IN, lw=1.2)
        _seg(ctx, (mx - 1.6 * u, my - 1.9 * u), (mx + 1.8 * u, my - 1.9 * u), 0.9 * u, (0.75, 0.48, 0.38), outline=False)
        _seg(ctx, (mx - 1.4 * u, my + 1.6 * u), (mx + 1.6 * u, my + 1.6 * u), 0.8 * u, (0.75, 0.48, 0.38), outline=False)
        return
    lc = (mx - w * u, my - corner * u)
    rc = (mx + w * u, my - corner * u)
    top = (mx, my - 0.3 * u)
    bot = (mx, my + 0.3 * u + h * u)
    if vis == "O":
        # O: miệng tròn-dọc, không có khóe ngang
        _circle(ctx, mx + 0.3 * u, my + 0.6 * u, 1.9 * u, MOUTH_IN, lw=1.3)
        if h > 1.0:
            _seg(ctx, (mx - 0.9 * u, my - 0.6 * u), (mx + 1.2 * u, my - 0.6 * u), 0.8 * u, TEETH, outline=False)
        _seg(ctx, (mx - 1.2 * u, my + 2.6 * u), (mx + 1.2 * u, my + 2.6 * u), 0.5 * u, (0.70, 0.42, 0.34), outline=False)
        return
    _poly(ctx, [lc, top, rc, bot], MOUTH_IN, lw=1.3)
    if h > 1.0:
        # răng trên (chỉ khi mở đủ rộng)
        _poly(ctx, [(mx - w * 0.7 * u, top[1] + 0.05 * u), (mx + w * 0.7 * u, top[1] + 0.05 * u),
                    (mx + w * 0.7 * u, top[1] + 0.9 * u), (mx - w * 0.7 * u, top[1] + 0.9 * u)],
              TEETH, outline=False)
    if vis == "E":
        # E: khóe miệng kéo ngang, răng nghiến lộ ra
        _seg(ctx, (mx - w * 1.1 * u, my - 0.2 * u), (mx - w * 0.8 * u, my + 0.4 * u), 0.7 * u, INK, outline=False)
        _seg(ctx, (mx - w * 0.3 * u, bot[1] - 0.5 * u), (mx + w * 0.6 * u, bot[1] - 0.5 * u), 0.5 * u, TEETH, outline=False)
    if vis == "F":
        # môi dưới chạm răng trên
        _poly(ctx, [(mx - 2.0 * u, my - 0.1 * u), (mx + 2.0 * u, my - 0.1 * u),
                    (mx + 2.0 * u, my + 0.6 * u), (mx - 2.0 * u, my + 0.6 * u)], TEETH, outline=False)
        _seg(ctx, (mx - 2.4 * u, my - 0.3 * u), (mx + 2.4 * u, my - 0.3 * u), 0.9 * u, INK, outline=False)
    # môi dưới sáng để tách khỏi nền đen trong
    _seg(ctx, (mx - w * 0.5 * u, bot[1] - 0.7 * u), (mx + w * 0.5 * u, bot[1] - 0.7 * u), 0.6 * u, (0.70, 0.42, 0.34), outline=False)


def _head(ctx, cx, cy, u, kit, expr, mouth, skin, cap_col, trim):
    R = 10.0 * u
    beard = [(cx - 5.5 * u, cy + 10.0 * u), (cx + 5.5 * u, cy + 10.2 * u),
             (cx + 4.0 * u, cy + 14.5 * u), (cx + 0.5 * u, cy + 16.0 * u), (cx - 3.5 * u, cy + 14.2 * u)]
    _lit(ctx, _mk(beard), GREY, cx + 2 * u, 0.82, lw=1.8)
    # tai
    _circle(ctx, cx - 9.8 * u, cy - 0.5 * u, 2.0 * u, shade(skin, 0.9))
    _circle(ctx, cx + 9.6 * u, cy - 0.5 * u, 2.0 * u, shade(skin, 0.9))
    # đầu: bóng theo hướng sáng trên-trái
    _lit(ctx, _circ(cx, cy, R), skin, cx + 3.0 * u, 0.80, slant=0.6)
    _seg(ctx, (cx - 6.5 * u, cy - 7.0 * u), (cx - 8.6 * u, cy - 1.0 * u), 1.0 * u, (0.97, 0.90, 0.80), outline=False)
    # tóc bạc hai bên thái dương
    _seg(ctx, (cx - 8.8 * u, cy - 3.0 * u), (cx - 9.4 * u, cy + 4.0 * u), 2.6 * u, GREY, outline=False)
    # mũ sắt mũi nhọn + dải lót đỏ
    ctx.arc(cx, cy - 4.6 * u, 10.6 * u, math.pi, TAU); ctx.close_path()
    _c(ctx, cap_col); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (cx - 0.5 * u, cy - 15.0 * u), (cx, cy - 23.0 * u), 2.4 * u, IRON)
    _circle(ctx, cx, cy - 23.5 * u, 1.8 * u, trim, outline=False)
    _poly(ctx, [(cx - 10.8 * u, cy - 4.6 * u), (cx + 10.8 * u, cy - 4.6 * u),
                (cx + 10.0 * u, cy - 2.6 * u), (cx - 10.0 * u, cy - 2.6 * u)], trim, lw=1)
    _seg(ctx, (cx - 9.0 * u, cy - 3.0 * u), (cx - 10.0 * u, cy + 5 * u), 1.3 * u, NAVY, outline=False)
    _face(ctx, cx, cy, u, expr, mouth, skin)


# ---------------------------------------------------------------- vũ khí
def _sword(ctx, hand, ang, trim, flash=0.0):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 58, hand[1] + d[1] * 58)
    if flash > 0:
        _seg(ctx, hand, (hand[0] + d[0] * 30 + n[0] * 14, hand[1] + d[1] * 30 + n[1] * 14), 5, (1, 1, 0.9), outline=False)
    _seg(ctx, (hand[0] - d[0] * 6, hand[1] - d[1] * 6), hand, 2.6, (0.30, 0.20, 0.12))
    _seg(ctx, (hand[0] - n[0] * 6, hand[1] - n[1] * 6), (hand[0] + n[0] * 6, hand[1] + n[1] * 6), 2.4, trim)
    _seg(ctx, hand, tip, 3.4, IRON)


# ---------------------------------------------------------------- toàn thân
def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 14)
    _seg(ctx, sh, e, 7.5, col)
    _seg(ctx, e, h, 6.5, col)
    _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
    return h, a[0] + a[1]


def _leg(ctx, hip, lg, col, boot):
    k = _pt(hip, lg[0], 25)
    f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 9.5, col)
    _seg(ctx, k, f, 8.5, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], boot, lw=1)


def _full(ctx, kit, anim, ph, expr, mouth):
    cloth, armor, trim, skin, cof = _kit_colors(kit)
    p = _pose(anim, ph)
    pants = shade(cloth, 0.6)
    boot = (0.15, 0.10, 0.07)
    if anim not in ("die", "dead"):
        ctx.save(); ctx.translate(4, 1); ctx.scale(1, 0.13); ctx.arc(0, 0, 58, 0, TAU); ctx.restore()
        _c(ctx, (0.05, 0.04, 0.03), 0.35); ctx.fill()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    lean = p["lean"]
    hip = (0.0, -50 - p["bob"])
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)
    n = (math.cos(math.radians(lean)), -math.sin(math.radians(lean)))
    _leg(ctx, hip, p["legB"], shade(pants, 0.85), boot)
    hB, aB = _arm(ctx, sh, p["armB"], shade(cloth, 0.8), skin)
    # áo choàng: hai nếp gấp đổ xuống, tầng tối phía sau
    cloak = [(sh[0] - 9, sh[1]), (sh[0] + 7, sh[1]), (hip[0] + 16, hip[1] + 34), (hip[0] - 26, hip[1] + 36)]
    _poly(ctx, cloak, shade(cloth, 0.62), lw=2)
    _seg(ctx, (hip[0] - 8, hip[1] + 4), (hip[0] - 14, hip[1] + 34), 1.4, shade(cloth, 0.45), outline=False)
    _seg(ctx, (hip[0] - 26, hip[1] + 36), (hip[0] + 16, hip[1] + 34), 3.5, NAVY, outline=False)
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _lit(ctx, _mk(torso), cloth, hip[0] + 4, 0.78, lw=2)
    vest = [(hip[0] - 10 * n[0], hip[1] - 9 * n[1]), (hip[0] + 10 * n[0], hip[1] + 9 * n[1]),
            (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    for i in range(1, 4):
        t = i / 4.0
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1.1, shade(armor, 0.65), outline=False)
    _seg(ctx, (sh[0] - 7 * n[0], sh[1] - 2), (sh[0] + 7 * n[0], sh[1] - 2), 2.2, trim, outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)
    _leg(ctx, hip, p["legF"], pants, boot)
    _seg(ctx, sh, head, 7, shade(skin, 0.85), outline=False)
    _head(ctx, head[0], head[1], 0.95, kit, expr, mouth, skin, armor, trim)
    hF, aF = _arm(ctx, sh, p["armF"], cloth, skin)
    flash = 1.0 if (anim == "attack" and 0.30 < ph < 0.40) else 0.0
    _sword(ctx, hF, aF, trim, flash)


# ---------------------------------------------------------------- bán thân
def _bust(ctx, kit, expr, mouth, ph):
    cloth, armor, trim, skin, cof = _kit_colors(kit)
    s = math.sin(TAU * ph)
    body = [(-44, 60), (-46, 6), (-40, -6), (-18, -12), (18, -12), (40, -6), (46, 6), (52, 60)]
    _lit(ctx, _mk(body), cloth, 4, 0.78, lw=2.5)
    _poly(ctx, [(-30, -10), (30, -10), (34, 14), (-34, 14)], armor, lw=2)
    for i in range(1, 4):
        y = -10 + i * 8
        _seg(ctx, (-32, y), (32, y), 1.2, shade(armor, 0.65), outline=False)
    _seg(ctx, (-40, -3), (40, -3), 3, trim, outline=False)
    _seg(ctx, (-36, 8), (-36, 60), 3, NAVY, outline=False)
    _poly(ctx, [(-13, -22), (13, -22), (14, -8), (-14, -8)], shade(skin, 0.9), lw=1.5)
    _seg(ctx, (38, -4), (46, 22 + 2 * s), 12, cloth)
    _circle(ctx, 47, 25 + 2 * s, 5, skin, lw=1.2)
    _sword(ctx, (47, 25 + 2 * s), 150, trim)
    _head(ctx, 0, -40, 3.0, kit, expr, mouth, skin, armor, trim)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất (100 đơn vị = 1,8 m), quay mặt sang phải.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
    anim: idle | walk | run | attack | die | dead; expr: neutral | angry | determined | sad | shout | smile | fear;
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VIS:
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit or {}, expr, mouth, ph % 1.0)
    else:
        _full(ctx, kit or {}, anim, ph % 1.0, expr, mouth)
    ctx.restore()
