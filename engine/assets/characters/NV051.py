# -*- coding: utf-8 -*-
"""NV051 Lý Tiến: Thứ sử Nam Hán (931–937), quan văn, mũ cánh chuồn, kit K29.

Vẽ bằng pycairo theo phong cách cắt giấy 2D: viền nâu sẫm, mảng màu phẳng,
một nguồn sáng từ trên-trái. Không đọc file, không mạng, không random toàn cục."""
import math
from engine.rig import _seg, _poly, _circle, _pt, pose, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV051", "ten": "Lý Tiến", "height": 1.0}

TAU = math.tau
LIGHT = (-0.6, -0.8)          # hướng nguồn sáng (từ trên-trái)
INK = (0.12, 0.08, 0.06)
IVORY = (0.93, 0.88, 0.72)
LIP = (0.58, 0.30, 0.26)      # lòng miệng hồng nâu, không đỏ máu
SCLERA = (0.97, 0.95, 0.90)

EXPR = {
    "neutral":    dict(eye=(1.4, 1.5), lid=0.0, brow=(-4.4, 0.0), c=0.0, ms=1.0, curve=False),
    "angry":      dict(eye=(1.5, 0.9), lid=0.25, brow=(-4.9, 2.8), c=-0.9, ms=1.0, curve=False),
    "determined": dict(eye=(1.4, 1.0), lid=0.1, brow=(-4.7, 1.1), c=-0.4, ms=1.0, curve=False),
    "sad":        dict(eye=(1.4, 1.3), lid=0.35, brow=(-4.0, -2.6), c=-1.5, ms=1.0, curve=False),
    "shout":      dict(eye=(1.8, 1.7), lid=0.0, brow=(-5.4, 0.0), c=-0.3, ms=1.6, curve=False),
    "smile":      dict(eye=(1.3, 0.6), lid=0.0, brow=(-4.1, 0.3), c=1.6, ms=1.0, curve=True),
    "fear":       dict(eye=(1.9, 1.9), lid=0.0, brow=(-5.1, -1.4), c=0.0, ms=0.8, curve=False),
}

VISEME = {
    "X": (0.5, 2.6, 0.0),   # m, b, p: ngậm môi
    "A": (3.2, 3.2, 0.6),   # a, ă, â
    "E": (2.0, 3.4, 0.0),   # e, ê
    "I": (0.9, 3.8, 0.0),   # i, y
    "O": (2.8, 1.8, 1.0),   # o, ô, ơ
    "U": (1.6, 1.4, 1.0),   # u, ư
    "F": (1.2, 3.0, 0.0),   # ph, v: răng trên chạm môi dưới
}


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _lit(ctx, build, rgb, k=3.0, lw=2.0, dark=0.5):
    """Mảng phẳng có mặt tối: tô tối trong hình, rồi tô hình dịch về phía sáng."""
    ctx.save()
    build(ctx)
    ctx.clip()
    _c(ctx, shade(rgb, dark))
    ctx.paint()
    ctx.translate(LIGHT[0] * k, LIGHT[1] * k)
    build(ctx)
    _c(ctx, rgb)
    ctx.fill()
    ctx.restore()
    build(ctx)
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _lit_poly(ctx, pts, rgb, k=3.0, lw=2.0, dark=0.5):
    _lit(ctx, lambda c: _path(c, pts), rgb, k, lw, dark)


def _lit_circle(ctx, x, y, r, rgb, k=2.5, lw=2.0, dark=0.6):
    _lit(ctx, lambda c: c.arc(x, y, r, 0, TAU), rgb, k, lw, dark)


def _ground_shadow(ctx, w, dx=8.0, a=0.38):
    """Bóng dưới chân lệch phải (nguồn sáng trên-trái)."""
    ctx.save()
    ctx.translate(dx, 1.0)
    ctx.scale(w, 5.0)
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.restore()
    _c(ctx, (0.05, 0.04, 0.03), a)
    ctx.fill()


def _badge(ctx, cx, cy, s, trim, robe):
    """Bổ tử cấp bậc quan văn: hình vuông viền vàng, hình thoi ở giữa."""
    half = 11 * s
    _poly(ctx, [(cx - half, cy - half), (cx + half, cy - half), (cx + half, cy + half), (cx - half, cy + half)],
          trim, lw=max(1.2, 1.2 * s))
    _poly(ctx, [(cx - half * 0.7, cy - half * 0.7), (cx + half * 0.7, cy - half * 0.7),
                (cx + half * 0.7, cy + half * 0.7), (cx - half * 0.7, cy + half * 0.7)], robe, lw=0.8)
    _poly(ctx, [(cx, cy - half * 0.45), (cx + half * 0.4, cy), (cx, cy + half * 0.45), (cx - half * 0.4, cy)],
          trim, lw=0.8)


# ---------------------------------------------------------------- mặt
def _face(ctx, hx, hy, s, kit, expr, mouth, skin, hat, trim, beard=True):
    """Đầu, mũ cánh chuồn và khuôn mặt. Cục bộ: x sang phải, y xuống, bán kính đầu = 10."""
    E = EXPR.get(expr, EXPR["neutral"])
    V = VISEME.get(mouth, VISEME["X"])

    def P(x, y):
        return (hx + x * s, hy + y * s)

    lw = max(1.0, 1.0 * s)
    skin_dark = shade(skin, 0.78)
    # tai và búi tóc sau gáy
    _circle(ctx, *P(-9.3, 0.8), 2.3 * s, shade(skin, 0.9), lw=lw)
    _circle(ctx, *P(-8.5, -3.5), 3.2 * s, hat, lw=lw)
    # đầu, sáng trên-trái, mặt tối bên phải
    _lit_circle(ctx, hx, hy, 10 * s, skin, k=1.4 * s, lw=max(1.5, 1.6 * s), dark=0.66)
    # cánh chuồn: bản rộng, phẳng, mép viền vàng, bóng sáng trên-trái
    wing = mix(hat, (1, 1, 1), 0.16)
    for sg in (-1, 1):
        base_o = P(sg * 6.0, -10.5)
        pts = [P(sg * 6.0, -10.5), P(sg * 17.5, -16.5), P(sg * 19.0, -13.0), P(sg * 17.0, -10.0), P(sg * 6.0, -6.5)]
        _lit_poly(ctx, pts, wing, k=1.2 * s, lw=lw, dark=0.6)
        _seg(ctx, P(sg * 17.5, -16.5), P(sg * 19.0, -13.0), max(1.2, 0.9 * s), trim, outline=False)
        _seg(ctx, P(sg * 8.0, -9.0), P(sg * 15.0, -12.5), max(0.8, 0.5 * s), shade(wing, 0.7), outline=False)
    # bóng mũ đổ lên trán
    _poly(ctx, [P(-8.0, -7.4), P(8.0, -7.4), P(8.0, -5.6), P(-8.0, -5.6)], shade(skin, 0.7), outline=False)
    # mũ han_cap: thân đen gạc, viền vàng
    _poly(ctx, [P(-8.2, -7.5), P(8.2, -7.5), P(7.0, -14.5), P(-7.0, -14.5)], hat, lw=lw * 1.2)
    _seg(ctx, P(-8.4, -7.5), P(8.4, -7.5), max(1.3, 1.2 * s), trim, outline=False)
    _seg(ctx, P(-6.8, -12.8), P(6.8, -12.8), max(0.9, 0.8 * s), trim, outline=False)
    # mày dày, nghiêng theo biểu cảm
    by, tilt = E["brow"]
    bw = max(1.5, 1.5 * s) if expr not in ("angry", "shout") else max(1.9, 1.9 * s)
    for ex in (-2.3, 3.6):
        _seg(ctx, P(ex - 1.8, by - tilt * 0.3), P(ex + 1.8, by + tilt), bw, INK, outline=False)
    # mắt: có lòng trắng để đọc ở cỡ nhỏ
    ew, eh = E["eye"]
    for ex in (-2.3, 3.6):
        ey = -1.4
        if E["curve"]:
            ctx.move_to(*P(ex - 1.2, ey))
            ctx.curve_to(*P(ex - 0.6, ey - 1.3), *P(ex + 0.6, ey - 1.3), *P(ex + 1.2, ey))
            ctx.set_line_width(max(1.2, 1.1 * s)); _c(ctx, INK); ctx.stroke()
            continue
        ctx.save(); ctx.translate(*P(ex, ey)); ctx.scale(ew * s, eh * s)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, SCLERA); ctx.fill_preserve()
        ctx.set_line_width(lw * 0.6); _c(ctx, OUTLINE); ctx.stroke()
        _circle(ctx, *P(ex + 0.2, ey + 0.2), 0.75 * ew * s * 0.6, INK, outline=False)
        _circle(ctx, *P(ex - 0.2, ey - 0.4), 0.3 * s, (1, 1, 1), outline=False)
        if E["lid"] > 0:   # mí sụp phủ phần trên mắt
            t = E["lid"]
            _poly(ctx, [P(ex - ew - 1.2, ey - eh - 1.2), P(ex + ew + 1.2, ey - eh - 1.2),
                        P(ex + ew + 1.2, ey - eh + t * 2 * eh), P(ex - ew - 1.2, ey - eh + t * 2 * eh)],
                  skin, outline=False)
    # sống mũi và đầu mũi
    _seg(ctx, P(4.6, -1.0), P(7.6, 1.2), max(1.0, 0.8 * s), skin_dark, outline=False)
    _circle(ctx, *P(7.8, 1.4), 0.9 * s, skin_dark, outline=False)
    # miệng: kích thước tối thiểu để đọc ở cỡ nhỏ, viền đậm
    cx, cy = P(4.2, 4.8)
    h, w, rd = V
    h *= E["ms"]
    c = E["c"] * s
    ww = max(w * s, 2.6)
    hh = max(h * s, 1.3)
    if mouth == "X":
        ctx.move_to(cx - ww / 2, cy - c)
        ctx.curve_to(cx - ww / 4, cy + 0.6 * s, cx + ww / 4, cy + 0.6 * s, cx + ww / 2, cy - c)
        ctx.set_line_width(max(1.4, 1.2 * s)); _c(ctx, INK); ctx.stroke()
    else:
        ctx.move_to(cx - ww / 2, cy - c)
        ctx.curve_to(cx - ww / 3, cy - hh - c * 0.4, cx + ww / 3, cy - hh - c * 0.4, cx + ww / 2, cy - c)
        ctx.curve_to(cx + ww / 3, cy + hh + c * 0.2, cx - ww / 3, cy + hh + c * 0.2, cx - ww / 2, cy - c)
        ctx.close_path()
        _c(ctx, LIP); ctx.fill_preserve()
        ctx.set_line_width(max(1.3, 1.2 * s)); _c(ctx, INK); ctx.stroke()
        if mouth == "F":   # răng trên chạm môi dưới
            _poly(ctx, [(cx - ww * 0.3, cy - hh * 0.5 - c * 0.2), (cx + ww * 0.3, cy - hh * 0.5 - c * 0.2),
                        (cx + ww * 0.3, cy - hh * 0.5 + 0.9 * s), (cx - ww * 0.3, cy - hh * 0.5 + 0.9 * s)],
                  (0.96, 0.94, 0.88), outline=False)
    # ria mép và râu dê nhỏ nối cằm, có viền
    if beard:
        _seg(ctx, P(2.6, 2.6), P(3.4, 3.2), max(1.2, 1.2 * s), INK, outline=False)
        _seg(ctx, P(6.2, 2.4), P(7.0, 3.2), max(1.2, 1.2 * s), INK, outline=False)
        _poly(ctx, [P(4.8, 7.6), P(6.9, 7.4), P(6.2, 10.4), P(5.4, 10.6)], (0.16, 0.12, 0.10), lw=0.8)
    return P


# ---------------------------------------------------------------- toàn thân
def _figure(ctx, kit, anim, ph, expr, mouth):
    robe = hex2rgb(kit.get("mau_ao", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    hat = shade(robe, 0.45)
    p = pose(anim, ph, "wave")
    dropped = anim in ("die", "dead")
    _ground_shadow(ctx, 34 if not dropped else 46, a=0.38 if not dropped else 0.25)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def arm(a, col, sleeve=True):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 14)
        if sleeve:   # ống tay rộng của áo quan, cổ tay viền vàng
            _seg(ctx, sh, e, 14, col)
            _seg(ctx, e, h, 11, col)
            _seg(ctx, mix(e, h, 0.7), mix(e, h, 0.85), 12, trim, outline=False)
        else:
            _seg(ctx, sh, e, 11, col)
            _seg(ctx, e, h, 9, col)
        _circle(ctx, h[0], h[1], 3.6, skin, lw=1.2)
        return h, a[0] + a[1]

    def leg(lg, col, shoe=True):
        k = _pt(hip, lg[0], 24)
        f = _pt(k, lg[0] - lg[1], 22)
        _seg(ctx, hip, k, 13, col)
        _seg(ctx, k, f, 11, col)
        if shoe:   # hia giày đen, mũi hơi hếch
            _poly(ctx, [(f[0] - 4, f[1] - 2), (f[0] + 9, f[1] - 2), (f[0] + 11, f[1] + 2), (f[0] - 4, f[1] + 3)],
                  INK, lw=1)

    # tay xa và chân xa (sau thân, tối hơn)
    arm(p["armB"], shade(robe, 0.66))
    leg(p["legB"], shade(robe, 0.55))
    # thân áo: khối sáng-tối, mặt tối rõ hơn
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _lit_poly(ctx, torso, robe, k=4.5, lw=2.0, dark=0.36)
    # cổ áo viền vàng chữ V
    a1 = (sh[0] - 9 * n[0], sh[1] - 9 * n[1])
    a2 = (sh[0] + 3 * n[0], sh[1] + 3 * n[1] + 7)
    a3 = (sh[0] + 9 * n[0], sh[1] + 9 * n[1])
    _seg(ctx, a1, a2, 2.4, trim, outline=False)
    _seg(ctx, a2, a3, 2.4, trim, outline=False)
    # bóng cằm đổ xuống cổ áo
    _poly(ctx, [(sh[0] - 6 * n[0], sh[1] - 3), (sh[0] + 6 * n[0], sh[1] - 3), (sh[0] + 4, sh[1] + 5), (sh[0] - 4, sh[1] + 5)],
          shade(robe, 0.5), outline=False)
    mid = ((hip[0] + sh[0]) / 2 + 4, (hip[1] + sh[1]) / 2)
    _badge(ctx, mid[0], mid[1], 0.8, trim, robe)
    # váy áo dài có mặt tối
    skirt = [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 17, hip[1] + 22), (hip[0] - 17, hip[1] + 22)]
    _lit_poly(ctx, skirt, robe, k=4.5, lw=1.8, dark=0.36)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)
    leg(p["legF"], robe)
    # cổ và đầu
    _seg(ctx, sh, head, 6, shade(skin, 0.85), outline=False)
    _face(ctx, head[0], head[1], 1.0, kit, expr, mouth, skin, hat, trim, beard=True)
    # tay gần cầm hốt
    hF, aF = arm(p["armF"], robe)
    if not dropped:
        ctx.save()
        ctx.translate(hF[0], hF[1])
        ctx.rotate(-math.radians(aF) * 0.25)
        _poly(ctx, [(-3, -12), (3, -12), (3.5, 6), (-3.5, 6)], IVORY, lw=1.1)
        ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    robe = hex2rgb(kit.get("mau_ao", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    hat = shade(robe, 0.45)
    breath = 1.2 * math.sin(TAU * ph)
    body = [(-64, 70), (-58, -10 + breath), (-44, -24 + breath), (-16, -28 + breath),
            (16, -28 + breath), (44, -24 + breath), (58, -10 + breath), (64, 70)]
    _lit_poly(ctx, body, robe, k=7.0, lw=2.5, dark=0.36)
    _seg(ctx, (-34, -24 + breath), (0, -2 + breath), 5, trim, outline=False)
    _seg(ctx, (0, -2 + breath), (34, -24 + breath), 5, trim, outline=False)
    _badge(ctx, 30, 24, 1.3, trim, robe)
    # hốt ngà và hai bàn tay
    _poly(ctx, [(-22, -6), (-6, -8), (-4, 38), (-20, 40)], IVORY, lw=2.0)
    _seg(ctx, (-14, -2), (-12, 34), 1.2, (0.7, 0.62, 0.45), outline=False)
    _circle(ctx, -22, 30, 7.5, skin, lw=2.0)
    _circle(ctx, 4, 28, 7.5, skin, lw=2.0)
    # cổ (bóng cằm) và đầu (s = 3)
    _seg(ctx, (0, -26 + breath), (0, -40), 22, shade(skin, 0.7), outline=False)
    _face(ctx, 0, -56 + breath, 3.0, kit, expr, mouth, skin, hat, trim, beard=True)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Lý Tiến. view='full' gốc ở chân; view='bust' gốc giữa ngực."""
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VISEME:
        mouth = "X"
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        _figure(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
