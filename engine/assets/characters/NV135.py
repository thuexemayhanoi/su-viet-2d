# -*- coding: utf-8 -*-
"""NV135 - Nguyễn Biểu, sứ thần Hậu Trần (1409-1414).
Văn nhân khẳng khái: áo the nâu viền vàng nhạt, đai xám xanh, búi tóc, râu dài.
Vẽ bằng cairo theo phong cách cắt giấy 2D. Không máu me, không chữ Latin trên trang phục."""
import math
import cairo
from engine.rig import _seg, _poly, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV135", "ten": "Nguyễn Biểu", "height": 1.0}

TAU = math.tau
CHAR_COLOR = "#5D6D7E"          # màu nhận diện nhân vật: đai lưng
BEARD = (0.74, 0.72, 0.69)      # râu bạc nhạt, đọc rõ trên áo nâu
BEARD_HI = (0.92, 0.91, 0.88)
HAIR = (0.08, 0.07, 0.07)
HAIR_HI = (0.36, 0.36, 0.40)
INK = (0.12, 0.08, 0.05)
NOSE = (0.52, 0.34, 0.20)
TOOTH = (0.96, 0.94, 0.88)
MOUTH_DARK = (0.22, 0.07, 0.06)
PANTS = (0.22, 0.17, 0.14)
SHOE = (0.12, 0.09, 0.07)
VISEMES = ("A", "E", "I", "O", "U", "F", "X")

# bh: độ cao mày; t: nghiêng mày; eo: độ mở mắt; lid: mí sập; mc: cong miệng; mo: mở miệng
EXPR = {
    "neutral":    dict(bh=0.0, t=0.0, eo=1.0, lid=0.0, mc=0.0, mo=0.0),
    "angry":      dict(bh=0.6, t=1.6, eo=0.8, lid=0.35, mc=-0.9, mo=0.0),
    "determined": dict(bh=0.3, t=0.6, eo=0.9, lid=0.2, mc=-0.15, mo=0.0),
    "sad":        dict(bh=-0.7, t=-1.3, eo=0.85, lid=0.25, mc=-0.7, mo=0.0),
    "shout":      dict(bh=-0.6, t=0.6, eo=1.2, lid=0.0, mc=0.0, mo=1.0),
    "smile":      dict(bh=0.1, t=-0.2, eo=0.5, lid=0.3, mc=1.0, mo=0.0),
    "fear":       dict(bh=-1.1, t=-1.1, eo=1.45, lid=0.0, mc=-0.3, mo=0.4),
}


# ---------------------------------------------------------------- tiện ích nhỏ
def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()


def _ell(ctx, cx, cy, rx, ry, rgb):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    ctx.fill()


def _disc(ctx, x, y, r, rgb, outline=True, lw=1.4):
    ctx.arc(x, y, r, 0, TAU)
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


# ---------------------------------------------------------------- mặt
def _brow_eye(ctx, hx, hy, E, big):
    """Hai mắt và hai mày. big=True: nét dày hơn cho cảnh toàn thân."""
    yb = hy - 3.4 + E["bh"]
    ey = hy - 0.6
    bw = 1.9 if big else 1.4
    for ex in (hx + 2.8, hx + 6.0):
        rx, ry = 2.1, 2.4 * max(0.2, E["eo"])
        _ell(ctx, ex, ey, rx, ry, INK)
        _disc(ctx, ex + 0.7, ey - 0.8, 0.7, (1, 1, 1), outline=False)
        if E["lid"] > 0:   # mí sập: dải da phủ phần trên mắt
            lid_y = ey - ry + 2.6 * E["lid"]
            _seg(ctx, (ex - 2.3, lid_y - 0.2), (ex + 2.3, lid_y + 0.3 * E["t"]), 1.3, OUTLINE, outline=False)
        _seg(ctx, (ex - 2.3, yb - E["t"] * 0.8), (ex + 2.3, yb + E["t"] * 0.8), bw, INK, outline=False)
    _seg(ctx, (hx + 8.4, hy - 1.0), (hx + 9.2, hy + 0.4), 0.5, mix(NOSE, (1, 1, 1), 0.2), outline=False)


def _curve_mouth(ctx, mx, my, mc):
    mid = my + 0.4 * mc
    ctx.set_line_cap(1)
    ctx.move_to(mx - 2.4, my - mc)
    ctx.curve_to(mx - 1.2, mid, mx + 1.2, mid, mx + 2.4, my - mc)
    ctx.set_line_width(1.5)
    _c(ctx, INK)
    ctx.stroke()


def _mouth(ctx, mx, my, expr, mouth, sc0):
    """Khẩu hình: X ngậm (m,b,p); A (a,ă,â); E (e,ê); I (i,y); O (o,ô,ơ); U (u,ư); F (ph,v)."""
    E = EXPR.get(expr, EXPR["neutral"])
    v = mouth if mouth in VISEMES else "X"
    if v == "X" and E["mo"] > 0:
        v, sc = "O", 1.4
    else:
        sc = (1.25 if expr == "shout" else 1.15) * sc0
    if v == "X":
        _curve_mouth(ctx, mx, my, E["mc"] * sc0)
    elif v == "A":
        _ell(ctx, mx, my + 0.4, 1.9 * sc, 2.4 * sc, MOUTH_DARK)
    elif v == "E":
        _ell(ctx, mx, my, 2.6 * sc, 1.6 * sc, MOUTH_DARK)
        _seg(ctx, (mx - 2.4, my - 0.4), (mx - 1.9, my - 1.0), 0.6, INK, outline=False)
    elif v == "I":
        _seg(ctx, (mx - 2.3 * sc, my), (mx + 2.3 * sc, my), 1.5 * sc, MOUTH_DARK, outline=False)
    elif v == "O":
        _ell(ctx, mx, my + 0.2, 1.6 * sc, 1.9 * sc, MOUTH_DARK)
        _ell(ctx, mx, my + 0.0, 0.9 * sc, 0.9 * sc, INK)
    elif v == "U":
        _ell(ctx, mx, my, 1.2 * sc, 1.4 * sc, INK)
        _ell(ctx, mx, my, 0.6 * sc, 0.8 * sc, MOUTH_DARK)
    elif v == "F":
        ctx.rectangle(mx - 1.8, my - 1.2, 3.6, 1.2)
        _c(ctx, TOOTH)
        ctx.fill()
        _seg(ctx, (mx - 2.0, my + 0.2), (mx + 2.0, my + 0.2), 1.2, MOUTH_DARK, outline=False)


def _face(ctx, hx, hy, expr, mouth, big):
    E = EXPR.get(expr, EXPR["neutral"])
    sc0 = 1.25 if big else 1.0
    _seg(ctx, (hx + 5.0, hy + 0.5), (hx + 6.8, hy + 4.0), 0.7, mix(NOSE, (1, 1, 1), 0.15), outline=False)
    _brow_eye(ctx, hx, hy, E, big)
    _seg(ctx, (hx + 7.8, hy - 0.5), (hx + 8.6, hy + 3.0), 0.9, NOSE, outline=False)
    _seg(ctx, (hx + 7.2, hy + 3.3), (hx + 8.8, hy + 3.4), 0.7, NOSE, outline=False)
    _mouth(ctx, hx + 5.8, hy + 6.0, expr, mouth, sc0)


# ---------------------------------------------------------------- bàn tay
def _hand(ctx, h, ang, skin):
    """Nắm tay nhìn từ bên: lòng bàn tay, ba ngón gập và ngón cái, hướng theo cánh tay."""
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    nrm = (-d[1], d[0])
    palm = (h[0] + d[0] * 1.5, h[1] + d[1] * 1.5)
    _disc(ctx, palm[0], palm[1], 2.9, skin, lw=0.9)
    for k in (-1.0, 0.0, 1.0):   # ba ngón gập: nét ngắn đậm tối
        f0 = (palm[0] + nrm[0] * 1.2 * k + d[0] * 1.0, palm[1] + nrm[1] * 1.2 * k + d[1] * 1.0)
        f1 = (f0[0] + d[0] * 1.6, f0[1] + d[1] * 1.6)
        _seg(ctx, f0, f1, 0.6, shade(skin, 0.75), outline=False)
    thumb = (palm[0] + d[0] * 2.4 - nrm[0] * 2.6, palm[1] + d[1] * 2.4 - nrm[1] * 2.6)
    _seg(ctx, (palm[0], palm[1]), thumb, 1.5, skin, outline=True)


# ---------------------------------------------------------------- nhân vật
def _figure(ctx, kit, anim, ph, bust, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    sash = hex2rgb(CHAR_COLOR)

    p = pose("idle", ph) if bust else pose(anim, ph, "wave")
    hip = (0.0, -50.0 - p["bob"])
    hem_y = 0.0 if bust else -24.0

    def foot(lg):
        k = _pt(hip, lg[0], 25)
        return _pt(k, lg[0] - lg[1], 24)

    if not bust:
        ground = max(foot(p["legB"])[1], foot(p["legF"])[1])
        ctx.translate(0, -ground)
        ctx.save()                           # bóng đổ dưới chân, lệch phải theo nguồn sáng trên-trái
        ctx.translate(7, ground + 1)
        ctx.scale(1.0, 0.16)
        ctx.arc(0, 0, 36, 0, TAU)
        ctx.restore()
        ctx.set_source_rgba(0, 0, 0, 0.3)
        ctx.fill()
        for lg, col, scol in ((p["legB"], shade(PANTS, 0.7), SHOE), (p["legF"], PANTS, SHOE)):
            k = _pt(hip, lg[0], 25)
            f = foot(lg)
            _seg(ctx, (hip[0], hip[1] + 6), k, 8.5, col)
            _seg(ctx, k, (f[0] - 1, f[1] - 2), 7.5, col)
            _poly(ctx, [(f[0] - 7, f[1] - 2), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 7, f[1] + 3)],
                  scol, lw=1.2)

    lean = p["lean"]
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    sh = _pt(hip, 180 + lean, 30)
    hx, hy = _pt(sh, 180 + lean, 12)

    def arm(a, col, w=6.8):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 13)
        _seg(ctx, sh, e, w, col)
        _seg(ctx, e, h, w - 1.2, col)
        cuff = mix(e, h, 0.78)                # cổ tay: dải viền vàng mảnh, không phình
        _seg(ctx, cuff, h, w - 1.6, trim, outline=True)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], shade(cloth, 0.66))   # tay xa: tối hơn, tách khỏi thân
    _hand(ctx, hB, aB, shade(skin, 0.78))

    # áo the: thân hình thang, rộng dần về gấu
    robe = [(sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (sh[0] + 9 * n[0], sh[1] + 9 * n[1]),
            (hip[0] + 12 * n[0], hip[1] + 12 * n[1]), (hip[0] + 19, hem_y),
            (hip[0] - 19, hem_y), (hip[0] - 12 * n[0], hip[1] - 12 * n[1])]
    _poly(ctx, robe, cloth, lw=2.0)

    # ánh sáng trái trên: sáng cạnh trái, tối dần về phải và đáy
    ctx.save()
    _path(ctx, robe)
    ctx.clip()
    g = cairo.LinearGradient(-22, 0, 22, 0)
    g.add_color_stop_rgba(0.0, 1.0, 1.0, 0.92, 0.18)
    g.add_color_stop_rgba(0.45, 0.0, 0.0, 0.0, 0.0)
    g.add_color_stop_rgba(0.80, 0.05, 0.02, 0.02, 0.24)
    g.add_color_stop_rgba(1.0, 0.05, 0.02, 0.02, 0.40)
    ctx.set_source(g)
    ctx.paint()
    if not bust:                              # bóng đáy gấu áo đổ xuống đất
        gy = cairo.LinearGradient(0, hem_y - 14, 0, hem_y)
        gy.add_color_stop_rgba(0.0, 0, 0, 0, 0.0)
        gy.add_color_stop_rgba(1.0, 0, 0, 0, 0.22)
        ctx.set_source(gy)
        ctx.paint()
    ctx.restore()
    _seg(ctx, (sh[0] - 7 * n[0], sh[1] - 7 * n[1]), (hip[0] - 16, hem_y - 1.5),
         1.0, mix(cloth, (1, 1, 0.95), 0.45), outline=False)

    # cổ áo chữ V vàng nhạt
    collar = [(sh[0] - 5 * n[0], sh[1] - 5 * n[1]), (sh[0] + 5 * n[0], sh[1] + 5 * n[1]),
              (sh[0] + 3 * n[0], sh[1] + 3 * n[1] + 14)]
    _poly(ctx, collar, mix(cloth, trim, 0.55), lw=1.2)
    _seg(ctx, (sh[0] + 2 * n[0], sh[1] + 2 * n[1] + 1), (sh[0] + 2 * n[0], sh[1] + 2 * n[1] + 13),
         0.8, trim, outline=False)

    # đai lưng màu nhân vật, dải tua rủ xuống
    _seg(ctx, (hip[0] - 12 * n[0], hip[1] - 12 * n[1] + 0.5), (hip[0] + 12 * n[0], hip[1] + 12 * n[1] + 0.5),
         4.0, sash, outline=False)
    _seg(ctx, (hip[0] + 10 * n[0], hip[1] + 10 * n[1] + 2), (hip[0] + 11 * n[0] + 1, hip[1] + 20),
         1.8, sash, outline=False)
    _seg(ctx, (hip[0] - 19, hem_y), (hip[0] + 19, hem_y), 2.2, trim, outline=False)

    # tay gần
    hF, aF = arm(p["armF"], cloth)
    _hand(ctx, hF, aF, skin)

    # đầu: mặt, tai, tóc, búi, râu
    _disc(ctx, hx, hy, 9.5, skin)
    _disc(ctx, hx - 1.6, hy + 1.0, 2.0, shade(skin, 0.9), lw=0.8)
    ctx.arc(hx - 0.6, hy - 5.0, 9.4, math.pi, TAU)
    ctx.close_path()
    _c(ctx, HAIR)
    ctx.fill_preserve()
    ctx.set_line_width(1.2)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _seg(ctx, (hx - 4, hy - 9.0), (hx + 3, hy - 6.8), 1.1, HAIR_HI, outline=False)
    _seg(ctx, (hx - 7, hy - 7.5), (hx - 3, hy - 5.5), 0.8, HAIR_HI, outline=False)
    _disc(ctx, hx - 8.6, hy - 7.0, 4.0, HAIR, lw=1.0)
    _seg(ctx, (hx - 10.5, hy - 9.5), (hx - 7.0, hy - 5.0), 1.0, sash, outline=False)

    # râu bạc: chòm dài dưới cằm, viền tối mảnh
    beard = [(hx + 1.6, hy + 8.6), (hx + 8.0, hy + 8.6), (hx + 6.6, hy + 14.0), (hx + 4.0, hy + 19.5),
             (hx + 1.8, hy + 14.0)]
    _poly(ctx, beard, BEARD, lw=0.9)
    _seg(ctx, (hx + 3.6, hy + 11.0), (hx + 3.2, hy + 16.5), 0.6, BEARD_HI, outline=False)
    _seg(ctx, (hx + 6.4, hy + 10.0), (hx + 6.0, hy + 13.5), 0.6, BEARD_HI, outline=False)

    _face(ctx, hx, hy, expr if expr in EXPR else "neutral", mouth, bust)


# ---------------------------------------------------------------- điểm vào
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m, quay mặt sang phải.
       view="bust": cận cảnh nửa người, đầu cao khoảng 60 đơn vị."""
    ctx.save()
    if view == "bust":
        ctx.scale(3.0, 3.0)
        ctx.translate(0, 68)
        ctx.rectangle(-40, -112, 80, 92)
        ctx.clip()
        _figure(ctx, kit, "idle", ph, True, expr, mouth)
    else:
        a = anim
        if a == "dead":
            ctx.translate(-10, 0)
            ctx.rotate(math.radians(-95))
        elif a == "die":
            p = pose("die", ph)
            ctx.translate(-10, 0)
            ctx.rotate(math.radians(p["rot"]))
        if a in ("die", "dead"):
            a = "idle"
        _figure(ctx, kit, a, ph, False, expr, mouth)
    ctx.restore()
