# -*- coding: utf-8 -*-
"""NV187 - Nguyễn Ánh (1771–1777), Chúa Nguyễn cầu viện.
Vẽ kiểu cắt giấy (cutout) bằng cairo. Gốc: view="full" là điểm chạm đất,
view="bust" là giữa ngực. Nguồn sáng chính ở phía trên-trái (buổi sáng), mặt tối đổ về phải."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV187", "ten": "Nguyễn Ánh", "height": 1.0}

TAU = math.tau
SERIES = hex2rgb("#2471A3")
INK = (0.16, 0.09, 0.06)
HAIR = (0.10, 0.07, 0.05)
WHITE = (0.97, 0.96, 0.92)
STEEL = (0.80, 0.82, 0.86)
WOOD = (0.40, 0.27, 0.15)
DARKMOUTH = (0.24, 0.05, 0.05)
MOUTH_RIM = (0.45, 0.20, 0.18)

# (rộng, cao, kiểu) — rộng tối đa được giới hạn trong _face để không vượt mặt
MOUTH = {
    "X": (3.0, 0.0, "closed"),
    "A": (3.4, 5.4, "open"),
    "E": (3.6, 3.2, "open"),
    "I": (3.6, 1.4, "open"),
    "O": (2.6, 4.6, "round"),
    "U": (2.0, 2.4, "round"),
    "F": (3.2, 2.2, "teeth"),
}
CORNER = {"neutral": 0.0, "angry": 1.0, "determined": 0.3, "sad": 1.8,
          "shout": 0.0, "smile": -2.0, "fear": 0.6}
# lông mày: (đầu trong, đầu ngoài) — y âm là cao hơn
BROW = {"neutral": (-7.4, -7.2), "angry": (-9.2, -5.0), "determined": (-8.2, -6.8),
        "sad": (-5.4, -9.6), "shout": (-10.0, -9.4), "smile": (-7.2, -7.6), "fear": (-9.8, -9.2)}
EYE_OPEN = {"neutral": 1.0, "angry": 0.6, "determined": 0.8, "sad": 0.7,
            "shout": 1.3, "smile": 0.35, "fear": 1.45}
LID = {"angry": 1.4, "sad": -1.0, "determined": 0.6, "smile": 0.2, "neutral": 0.3,
       "shout": 0.0, "fear": -0.3}


def _clamp(c):
    return tuple(min(1.0, max(0.0, v)) for v in c)


def _sh(c, f):
    return _clamp(shade(c, f))


def _palette(kit):
    g = lambda key, d: hex2rgb(kit.get(key, d))
    cloth = g("mau_ao", "#1E88E5")
    return dict(cloth=cloth, armor=g("mau_giap", "#37474F"), trim=g("mau_vien", "#FFFFFF"),
                skin=g("mau_da", "#C68E5A"), flag=g("mau_co", "#1565C0"),
                wrap=_sh(cloth, 0.9), pants=_sh(cloth, 0.5),
                text=kit.get("chu_tren_co", ""), khien=kit.get("khien", "rattan_round"))


# ---------------------------------------------------------------- chiếu sáng
def _lit_poly(ctx, pts, col, lw=2.0):
    """Mặt tối đậm bên phải; lớp sáng co về phía trên-trái để tạo khối."""
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    inner = [(cx + (x - cx) * 0.78 - 2.4, cy + (y - cy) * 0.78 - 1.8) for x, y in pts]
    _poly(ctx, pts, _sh(col, 0.6), lw=lw)
    _poly(ctx, inner, col, outline=False)


def _lit_circle(ctx, x, y, r, col, lw=2.0):
    _circle(ctx, x, y, r, _sh(col, 0.6), lw=lw)
    _circle(ctx, x - r * 0.2, y - r * 0.22, r * 0.78, col, outline=False)


def _limb(ctx, p, q, w, col):
    _seg(ctx, p, q, w, _sh(col, 0.6))
    o = w * 0.22
    _seg(ctx, (p[0] - o, p[1] - o * 0.6), (q[0] - o, q[1] - o * 0.6), w * 0.5, col, outline=False)


def _shadow(ctx, x=0.0, y=0.0, rx=62.0, ry=7.0, a=0.32):
    ctx.save()
    ctx.translate(x + 6, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, a)
    ctx.fill()


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, P, expr, mouth):
    """Hệ tọa độ cục bộ: đầu bán kính 10, mặt hướng sang phải."""
    skin = P["skin"]
    # hốc mắt và má bóng (tối bên phải)
    _circle(ctx, -1.0, 0.8, 2.2, _sh(skin, 0.7), outline=False)
    _circle(ctx, 2.2, 3.6, 2.6, _sh(skin, 0.8), outline=False)
    # mũi: sống mũi sáng + cánh mũi tối, đặt xa mắt
    _seg(ctx, (6.2, -0.8), (8.4, 1.8), 1.3, _sh(skin, 0.78), outline=False)
    _poly(ctx, [(6.8, 0.6), (9.2, 2.8), (6.9, 3.2)], _sh(skin, 0.86), lw=0.8)
    _seg(ctx, (6.9, 3.2), (6.0, 3.4), 0.9, INK, outline=False)
    # mắt hạnh: lòng trắng, lòng đen, mí trên đậm
    ex, ey = 3.4, -2.4
    op = EYE_OPEN[expr]
    _poly(ctx, [(ex - 2.5, ey + 0.2), (ex, ey - 1.9 * op), (ex + 2.3, ey), (ex, ey + 1.1 * op)], WHITE, lw=0.6)
    _circle(ctx, ex + 0.8, ey + 0.1, min(1.5, 0.8 * op + 0.5), INK, outline=False)
    _circle(ctx, ex + 1.3, ey - 0.4, 0.45, WHITE, outline=False)
    lid = LID[expr]
    ctx.set_line_cap(1)
    ctx.set_line_width(1.4)
    ctx.set_source_rgb(*INK)
    ctx.move_to(ex - 2.8, ey - 0.2 + lid * 0.2)
    ctx.curve_to(ex - 1.0, ey - 2.4 * op - 0.2, ex + 1.2, ey - 2.2 * op - 0.2, ex + 2.7, ey - 0.6 + lid)
    ctx.stroke()
    # lông mày dày, tách khỏi mí, có bóng sáng để đọc ở cỡ nhỏ
    bo, bi = BROW[expr]
    _seg(ctx, (ex - 3.6, bo), (ex + 3.2, bi), 2.2, HAIR, outline=False)
    _seg(ctx, (ex - 3.6, bo - 0.6), (ex + 3.2, bi - 0.6), 0.7, _sh(skin, 0.6), outline=False)
    # miệng: chiều rộng bị kẹp để mép không vượt đường viền mặt
    w, h, kind = MOUTH.get(mouth, MOUTH["X"])
    ca = CORNER[expr]
    if expr == "shout":
        h, w = max(h, 5.0), w + 0.4
    if expr == "fear":
        h = max(h, 2.4)
    w = min(w, 3.2)
    mx, my = 4.6, 5.8
    L, R = (mx - w, my + ca), (mx + w, my + ca)
    if kind == "closed":
        ctx.set_line_cap(1)
        ctx.set_line_width(1.8)
        ctx.set_source_rgb(*OUTLINE)
        ctx.move_to(*L)
        ctx.curve_to(L[0] + w * 0.6, my + ca * 0.3 + 0.8, R[0] - w * 0.6, my + ca * 0.3 + 0.8, *R)
        ctx.stroke()
        return
    top = my - h * 0.45 + ca * 0.5
    bot = my + h * 0.55 + ca * 0.5
    cy = my + ca * 0.5
    if kind == "round":
        ctx.save()
        ctx.translate(mx, cy)
        ctx.scale(w * 0.95, h * 0.5 + 0.5)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        ctx.set_source_rgb(*DARKMOUTH)
        ctx.fill_preserve()
        ctx.set_line_width(1.1)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
        # môi dưới sáng để lòng miệng có khối
        _seg(ctx, (mx - w * 0.5, cy + h * 0.35), (mx + w * 0.5, cy + h * 0.35), 0.8, MOUTH_RIM, outline=False)
    else:
        _poly(ctx, [L, (mx, top), R, (mx, bot)], DARKMOUTH, lw=1.0)
        _seg(ctx, (mx - w * 0.5, bot - 0.5), (mx + w * 0.5, bot - 0.5), 0.8, MOUTH_RIM, outline=False)
        if kind == "teeth" or h > 1.5:
            _poly(ctx, [(mx - w * 0.7, top + 0.2), (mx + w * 0.7, top + 0.2),
                        (mx + w * 0.65, top + 1.4), (mx - w * 0.65, top + 1.4)], WHITE, outline=False)


def _head(ctx, cx, cy, s, P, expr, mouth, tilt=0.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(math.radians(tilt))
    ctx.scale(s, s)
    # búi tóc: khối tóc đen phía sau đầu, nối với đường tóc
    _lit_circle(ctx, -7.4, -9.6, 3.6, HAIR, lw=1.0)
    _lit_circle(ctx, 0.0, 0.0, 10.0, P["skin"])
    # tóc mai phủ trán phía trên
    hair = [(-9.8, -1.0), (-8.4, -6.8), (-3.0, -10.4), (3.0, -10.0), (7.8, -7.0), (9.8, -3.6),
            (5.8, -6.2), (0.0, -6.2), (-5.4, -5.0), (-8.6, -2.6)]
    _lit_poly(ctx, hair, HAIR, lw=1.0)
    band = [(-10.6, -1.8), (-7.8, -7.6), (0.0, -10.2), (7.6, -8.4), (9.6, -4.6),
            (6.0, -6.0), (-1.0, -5.8), (-7.0, -4.0)]
    _lit_poly(ctx, band, P["wrap"], lw=1.2)
    _seg(ctx, (-8.0, -5.5), (-16.5, -2.5), 2.8, P["wrap"])
    _seg(ctx, (-16.5, -2.5), (-14.5, 3.5), 2.4, _sh(P["wrap"], 0.8))
    _face(ctx, P, expr, mouth)
    ctx.restore()


# ---------------------------------------------------------------- kiếm
def _sword(ctx, h, ang):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    tip = (h[0] + d[0] * 44, h[1] + d[1] * 44)
    _seg(ctx, (h[0] - d[0] * 7, h[1] - d[1] * 7), h, 2.6, WOOD)
    _seg(ctx, (h[0] - d[0] * 7, h[1] - d[1] * 7), (h[0] - d[0] * 11, h[1] - d[1] * 11),
         2.8, SERIES, outline=False)
    g1 = (h[0] + n[0] * 5, h[1] + n[1] * 5)
    g2 = (h[0] - n[0] * 5, h[1] - n[1] * 5)
    _seg(ctx, g1, g2, 2.0, (0.80, 0.65, 0.25))
    b1 = (h[0] + d[0] * 3 + n[0] * 1.8, h[1] + d[1] * 3 + n[1] * 1.8)
    b2 = (h[0] + d[0] * 3 - n[0] * 1.8, h[1] + d[1] * 3 - n[1] * 1.8)
    _poly(ctx, [b1, tip, b2], STEEL, lw=1.0)
    _seg(ctx, (h[0] + d[0] * 5, h[1] + d[1] * 5), (tip[0] - d[0] * 3, tip[1] - d[1] * 3),
         0.8, WHITE, outline=False)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, P, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash" if anim == "attack" else "thrust")
    if anim not in ("die", "dead"):
        _shadow(ctx)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"] + (4 if anim == "attack" else 0)   # thân nghiêng tới theo đà tấn công
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col, boot):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 8, col)
        _limb(ctx, k, f, 7, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              boot, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 6, col)
        _limb(ctx, e, h, 5.5, col)
        _circle(ctx, h[0], h[1], 3.0, P["skin"], lw=1)
        return h, a[0] + a[1]

    # cờ hiệu: chữ co vừa lá cờ
    if P["text"] and anim not in ("die", "dead"):
        base = (sh[0] - 4, sh[1] + 6)
        top = (sh[0] - 14, sh[1] - 70)
        _seg(ctx, base, top, 2.2, WOOD)
        w = math.sin(TAU * ph) * 4
        _poly(ctx, [top, (top[0] - 30, top[1] + 2 + w), (top[0] - 30, top[1] + 24 + w), (top[0], top[1] + 22)],
              P["flag"], lw=1.2)
        ctx.select_font_face("Noto Serif CJK SC", 0, 1)
        fs = 9.0
        ctx.set_font_size(fs)
        ext = ctx.text_extents(P["text"])
        if ext.width > 24:
            fs = fs * 24 / ext.width
            ctx.set_font_size(fs)
            ext = ctx.text_extents(P["text"])
        ctx.move_to(top[0] - 15 - ext.width / 2, top[1] + 15 + w)
        ctx.set_source_rgb(*WHITE)
        ctx.show_text(P["text"])

    hB, aB = arm(p["armB"], _sh(P["cloth"], 0.7))
    _sword(ctx, hB, aB)
    leg(p["legB"], _sh(P["pants"], 0.8), INK)
    _lit_poly(ctx, [(hip[0] - 11, hip[1] - 2), (hip[0] + 11, hip[1] - 2),
                    (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)], _sh(P["cloth"], 0.92), lw=1.5)
    torso = [(hip[0] - 10 * n[0], hip[1] - 10 * n[1]), (hip[0] + 10 * n[0], hip[1] + 10 * n[1]),
             (sh[0] + 8 * n[0], sh[1] + 8 * n[1]), (sh[0] - 8 * n[0], sh[1] - 8 * n[1])]
    _lit_poly(ctx, torso, P["cloth"])
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 9 * n[0] - 3 * n[1], mid[1] - 9 * n[1] + 3 * n[0]),
            (mid[0] + 9 * n[0] - 3 * n[1], mid[1] + 9 * n[1] + 3 * n[0]),
            (sh[0] + 8 * n[0] + 2 * n[1], sh[1] + 8 * n[1]), (sh[0] - 8 * n[0], sh[1] - 8 * n[1])]
    _poly(ctx, vest, P["armor"], lw=1.4)
    _seg(ctx, vest[0], vest[3], 0.9, P["trim"], outline=False)
    _seg(ctx, vest[1], vest[2], 0.9, P["trim"], outline=False)
    # dải lưng màu series: có bóng và nếp gấp
    s0 = (sh[0] - 6 * n[0], sh[1] - 6 * n[1])
    s1 = (hip[0] + 8 * n[0], hip[1] - 2)
    _seg(ctx, s0, s1, 4.4, _sh(SERIES, 0.6))
    _seg(ctx, (s0[0] - 0.8, s0[1] - 0.8), (s1[0] - 0.8, s1[1] - 0.8), 2.6, SERIES, outline=False)
    _seg(ctx, (s0[0] + 3, s0[1] + 3), (s1[0] + 3, s1[1] + 3), 0.7, _sh(SERIES, 0.45), outline=False)
    _seg(ctx, (sh[0] - 6 * n[0], sh[1] - 2), (sh[0] + 6 * n[0], sh[1] - 2), 2.2, P["trim"], outline=False)
    leg(p["legF"], P["pants"], INK)
    _head(ctx, head[0], head[1], 1.1, P, expr, mouth, tilt=0.0)
    hF, aF = arm(p["armF"], P["cloth"])
    if anim != "attack" and P["khien"] != "none":
        cx, cy = hF[0] + 2, hF[1] - 6
        _circle(ctx, cx, cy, 15, (0.62, 0.48, 0.25))
        for r in (11, 6):
            ctx.arc(cx, cy, r, 0, TAU)
            ctx.set_line_width(1.1)
            ctx.set_source_rgb(0.40, 0.28, 0.12)
            ctx.stroke()
        _circle(ctx, cx, cy, 3, P["trim"], outline=False)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, P, ph, expr, mouth):
    breathe = 1.2 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, breathe)
    # vai bo tròn, có khối
    torso = [(-50, 62), (-48, 8), (-40, -12), (-22, -25), (0, -29), (22, -25), (40, -12), (48, 8), (50, 62)]
    _lit_poly(ctx, torso, P["cloth"], lw=2.5)
    _poly(ctx, [(-8, -32), (8, -32), (9, -18), (-9, -18)], _sh(P["skin"], 0.8), lw=1.5)
    _poly(ctx, [(-26, -18), (26, -18), (22, 34), (-22, 34)], P["armor"], lw=2)
    for yy in (-6, 6, 18):
        _seg(ctx, (-24 + abs(yy) * 0.05, yy), (24 - abs(yy) * 0.05, yy), 1.1, _sh(P["armor"], 0.7), outline=False)
    _seg(ctx, (-24, -16), (-22, 32), 1.2, P["trim"], outline=False)
    _seg(ctx, (24, -16), (22, 32), 1.2, P["trim"], outline=False)
    _seg(ctx, (-20, -24), (-4, -18), 2.2, P["trim"], outline=False)
    _seg(ctx, (20, -24), (4, -18), 2.2, P["trim"], outline=False)
    # bóng đổ dưới vai phải để tách lớp vải
    _seg(ctx, (30, -10), (44, 8), 4, _sh(P["cloth"], 0.45), outline=False)
    # dải lưng chéo có bóng
    _seg(ctx, (-40, 26), (30, 40), 7, _sh(SERIES, 0.6))
    _seg(ctx, (-40, 24.5), (30, 38.5), 4.5, SERIES, outline=False)
    _head(ctx, 0, -64, 3.0, P, expr, mouth, tilt=-2.0)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực.
    anim: idle | walk | run | attack | die | dead ; expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    if expr not in CORNER:
        expr = "neutral"
    if mouth not in MOUTH:
        mouth = "X"
    P = _palette(kit)
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, P, ph % 1.0, expr, mouth)
    else:
        _full(ctx, P, anim, ph % 1.0, expr, mouth)
    ctx.restore()
