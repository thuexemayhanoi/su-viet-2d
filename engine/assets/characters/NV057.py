# -*- coding: utf-8 -*-
"""NV057 - Lão ngư Bạch Đằng (938): ông già nón lá, áo the nâu, gánh sào tre.
Cutout 2D bằng cairo. Nguồn sáng cố định từ trái-trên, bóng đổ lệch về phải-dưới."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV057", "ten": "Lão ngư Bạch Đằng", "height": 0.95}

TAU = math.tau
HAIR = (0.62, 0.60, 0.58)
HAIR_D = (0.40, 0.39, 0.38)
BEARD = (0.88, 0.87, 0.84)
HAT = (0.90, 0.80, 0.52)
HAT_DARK = (0.66, 0.52, 0.30)
BAMBOO = (0.66, 0.64, 0.36)
BAMBOO_D = (0.42, 0.40, 0.20)
LIP = (0.42, 0.20, 0.16)
MOUTH_IN = (0.22, 0.08, 0.06)
EYE = (0.08, 0.05, 0.04)
SCLERA = (0.97, 0.96, 0.92)
SANDAL = (0.36, 0.25, 0.14)


# ---------------------------------------------------------------- tiện ích
def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _lit_poly(ctx, pts, rgb, lw=2.0, outline=True):
    """Mảng sáng lệch về trái-trên; phần còn lại là bóng tối đổ khối bên phải-dưới."""
    ctx.save()
    _path(ctx, pts); ctx.clip()
    _c(ctx, shade(rgb, 0.62)); ctx.paint()
    _path(ctx, [(x - 3.0, y - 2.5) for x, y in pts]); _c(ctx, rgb); ctx.fill()
    ctx.restore()
    if outline:
        _path(ctx, pts); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _lit_circle(ctx, x, y, r, rgb, lw=1.8):
    ctx.save()
    ctx.arc(x, y, r, 0, TAU); ctx.clip()
    _c(ctx, shade(rgb, 0.68)); ctx.paint()
    ctx.arc(x - 1.5, y - 1.2, r, 0, TAU); _c(ctx, rgb); ctx.fill()
    ctx.restore()
    ctx.arc(x, y, r, 0, TAU); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=1.0, a=1.0):
    ctx.save()
    ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _stroke(ctx, pts, w, rgb):
    ctx.set_line_cap(1); ctx.set_line_width(w); _c(ctx, rgb)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _colors(kit):
    cloth = hex2rgb(kit.get("mau_ao", "#795548"))
    return dict(
        cloth=cloth,
        pants=shade(cloth, 0.6),
        trim=hex2rgb(kit.get("mau_vien", "#FFE082")),
        skin=hex2rgb(kit.get("mau_da", "#C68E5A")),
    )


# ---------------------------------------------------------------- mặt
EYE_OPEN = {"neutral": 1.0, "angry": 0.55, "determined": 0.6, "sad": 0.8,
            "shout": 1.35, "smile": 0.3, "fear": 1.45}
# (nghiêng lông mày: dương = đuôi mày hạ xuống phía mũi ... ; nâng lông mày)
BROW = {
    "neutral": (0.0, 0.0), "angry": (3.6, -0.3), "determined": (2.0, 0.2),
    "sad": (-3.0, 1.2), "shout": (0.2, -1.4), "smile": (-0.4, 0.5), "fear": (-2.2, 1.8),
}
MOUTH_CORNER = {"neutral": 0.0, "smile": -1.6, "sad": 1.8, "angry": 0.9,
                "determined": 0.4, "shout": 0.0, "fear": 0.6}
MX, MY = 3.4, 5.6   # tâm khẩu hình: giữa vùng miệng-cằm


def _eye(ctx, ex, expr, eo):
    """Mắt có lòng trắng, đồng tử, mí trên; biểu cảm đổi hình mí."""
    if expr == "smile":   # mắt cười: vòng cung ngược
        _stroke(ctx, [(ex - 1.4, -0.3), (ex, -2.1), (ex + 1.4, -0.3)], 1.1, EYE)
        return
    ry = max(0.5, 1.8 * eo)
    _ell(ctx, ex, -1.0, 1.7, ry, SCLERA, outline=True, lw=0.5)
    _ell(ctx, ex + 0.25, -0.9, 0.85, min(ry, 1.2), EYE)
    if eo > 0.9:
        _ell(ctx, ex + 0.5, -1.6, 0.35, 0.35, (1, 1, 1))
    # mí trên đậm hơn, nghiêng theo cảm xúc
    lid = -1.0 - ry - 0.2
    droop = 0.8 if expr in ("sad", "determined") else 0.0
    _stroke(ctx, [(ex - 1.9, lid + droop), (ex + 1.9, lid - droop * 0.3)], 0.9, EYE)


def _face(ctx, expr, mouth):
    eo = EYE_OPEN.get(expr, 1.0)
    tilt, lift = BROW.get(expr, (0.0, 0.0))
    for ex in (2.4, -1.4):
        _eye(ctx, ex, expr, eo)
        ly = -4.2 + lift
        # lông mày bạc: nghiêng theo tilt (dương = phía mũi xuống)
        _stroke(ctx, [(ex - 2.2, ly - 0.9 * tilt), (ex + 2.2, ly + 1.2 * tilt)], 1.4, HAIR)
    # nếp mũi và cánh mũi
    _stroke(ctx, [(3.4, -1.0), (4.6, 1.2), (3.6, 2.0)], 1.0, shade((0.78, 0.55, 0.36), 0.55))
    # nếp nhăn má (lão nhân)
    _stroke(ctx, [(-3.4, 0.8), (-2.8, 3.4)], 0.6, shade((0.78, 0.55, 0.36), 0.6))
    _ell(ctx, 1.5, 3.0, 1.6, 1.0, (0.85, 0.42, 0.32), a=0.35)
    _mouth(ctx, mouth, expr)
    _poly(ctx, [(MX - 3.8, MY + 1.4), (MX + 3.8, MY + 1.4), (MX + 2.6, MY + 7.8),
                (MX, MY + 9.6), (MX - 2.6, MY + 7.8)], BEARD, lw=0.9)
    _stroke(ctx, [(MX - 3.0, MY + 2.6), (MX + 3.0, MY + 2.6)], 0.6, shade(BEARD, 0.7))


def _mouth(ctx, v, expr):
    cx, cy = MX, MY
    c = MOUTH_CORNER.get(expr, 0.0)
    big = 1.3 if expr == "shout" else 1.0   # khẩu hình lớn hơn khi hô để đọc ở cỡ nhỏ
    if v == "X":   # m, b, p: hai môi ngậm
        _stroke(ctx, [(cx - 2.4, cy + c * 0.6), (cx, cy + c * 0.2), (cx + 2.4, cy + c * 0.6)], 1.4, LIP)
    elif v == "A":  # a: mở rộng theo chiều dọc
        _ell(ctx, cx, cy, 2.2 * big, 3.0 * big, MOUTH_IN, outline=True, lw=0.8)
        _ell(ctx, cx, cy + 1.2 * big, 1.2 * big, 0.8 * big, (0.75, 0.35, 0.3), a=0.8)
    elif v == "E":  # e: mở ngang
        _ell(ctx, cx, cy, 2.9 * big, 1.7 * big, MOUTH_IN, outline=True, lw=0.8)
    elif v == "I":  # i: khe hẹp, môi kéo ngang
        _ell(ctx, cx, cy - c * 0.4, 3.0, 0.9, MOUTH_IN)
        _stroke(ctx, [(cx - 3.2, cy + c * 0.2), (cx + 3.2, cy + c * 0.2)], 0.5, LIP)
    elif v == "O":  # o: tròn, môi chu
        _ell(ctx, cx, cy, 1.9, 2.4, MOUTH_IN, outline=True, lw=0.9)
        _stroke(ctx, [(cx - 2.6, cy - 1.8), (cx + 2.6, cy - 1.8)], 0.5, LIP)
    elif v == "U":  # u: chu nhỏ, lệch
        _ell(ctx, cx + 0.8, cy, 1.1, 1.3, MOUTH_IN, outline=True, lw=0.7)
    elif v == "F":  # ph, v: răng trên chạm môi dưới
        ctx.rectangle(cx - 2.2, cy - 0.8, 3.8, 1.3); _c(ctx, (0.97, 0.95, 0.9)); ctx.fill()
        _stroke(ctx, [(cx - 2.4, cy + 0.8), (cx + 2.0, cy + 0.8)], 1.1, LIP)


def _head(ctx, cols, expr, mouth):
    """Đầu quanh gốc hiện tại. Bán kính mặt 9.5."""
    skin = cols["skin"]
    # tóc bạc phía sau: nối từ gáy lên dưới nón, không tách rời
    _stroke(ctx, [(-6, -6), (-9.5, -2), (-8.5, 3)], 6.5, HAIR)
    _circle(ctx, -9.2, -4.2, 3.6, HAIR, lw=1.2)
    _circle(ctx, -9.6, -5.2, 1.2, HAIR_D, outline=False)
    _lit_circle(ctx, 0, 0, 9.5, skin)
    _ell(ctx, -0.8, 0.6, 1.5, 2.0, shade(skin, 0.85), outline=True, lw=0.6)  # tai
    _face(ctx, expr, mouth)
    # bóng nón lá đổ xuống trán
    ctx.save()
    ctx.arc(0, 0, 9.5, 0, TAU); ctx.clip()
    ctx.translate(1.8, -4.6); ctx.scale(8.5, 2.2)
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.restore()
    _c(ctx, shade(skin, 0.45), 0.55); ctx.fill()
    # nón lá
    hat = [(-18, -6.5), (-3, -26), (3, -26), (18, -6.5), (9, -4.2), (-9, -4.2)]
    _lit_poly(ctx, hat, HAT, lw=1.6)
    _stroke(ctx, [(0, -26), (-12, -6)], 0.8, HAT_DARK)
    _stroke(ctx, [(0, -26), (12, -6)], 0.8, HAT_DARK)
    _stroke(ctx, [(0, -26), (0, -6)], 0.7, HAT_DARK)
    _stroke(ctx, [(-3.5, -20.5), (3.5, -20.5)], 1.6, cols["trim"])
    _stroke(ctx, [(4, -5), (9, 4)], 0.8, (0.40, 0.30, 0.20))  # dây quai nón


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(bob=0.0, lean=14.0, legF=(0, 6), legB=(0, 6), theta=72.0, rot=0.0)
    if anim in ("walk", "run"):
        amp = 16 if anim == "walk" else 26
        lift = 12 if anim == "walk" else 22
        p["legF"] = (amp * s, 6 + lift * max(0.0, -math.cos(TAU * ph)))
        p["legB"] = (-amp * s, 6 + lift * max(0.0, math.cos(TAU * ph)))
        p["bob"] = 1.8 * abs(s)
        p["lean"] = 16
        p["theta"] = 72 + 8 * s
    elif anim == "idle":
        p["bob"] = 0.8 * s
        p["theta"] = 72 + 2 * s
    elif anim == "attack":   # nâng sào lên vai rồi đập xuống, không vượt đầu
        if ph < 0.45:
            k = ph / 0.45
            p["theta"] = 72 + 50 * k
            p["lean"] = 14 - 6 * k
            p["bob"] = 3 * k
        else:
            k = (ph - 0.45) / 0.55
            p["theta"] = 122 - 50 * (k ** 0.6)
            p["lean"] = 8 + 20 * k
            p["bob"] = 3 * (1 - k)
        p["legF"] = (18, 8); p["legB"] = (-14, 6)
    elif anim == "die":
        p["rot"] = -90 * min(1.0, ph * 1.3)
        p["theta"] = 72
    elif anim == "dead":
        p["rot"] = -90; p["theta"] = 80; p["legF"] = (20, 14)
    return p


# ---------------------------------------------------------------- toàn thân
def _full(ctx, cols, anim, ph, expr, mouth):
    p = _pose(anim, ph)
    cloth, pants, trim, skin = cols["cloth"], cols["pants"], cols["trim"], cols["skin"]
    ctx.save()
    if p["rot"] == 0:   # bóng đổ lệch về phải-dưới
        _ell(ctx, 8, 2, 40, 5.5, (0, 0, 0), a=0.85)
        _ell(ctx, 2, 1, 30, 4.0, (0, 0, 0), a=0.6)
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0.0, -50 - p["bob"])
    L = p["lean"]
    sh = _pt(hip, 180 - L, 30)
    hc = _pt(sh, 180 - L - 14, 13)

    def leg(lg, col, foot_col=None):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _stroke(ctx, [hip, k], 11, col); _stroke(ctx, [k, f], 9.5, col)
        # bàn chân và dép cỏ
        _poly(ctx, [(f[0] - 4, f[1] - 2), (f[0] + 9, f[1] - 2), (f[0] + 10, f[1] + 3), (f[0] - 4, f[1] + 3)],
              foot_col or SANDAL, lw=1)

    leg(p["legB"], shade(pants, 0.78), shade(SANDAL, 0.8))   # chân xa

    # đòn gánh: điểm cầm hai đầu sào
    th = math.radians(p["theta"])
    d = (math.sin(th), math.cos(th))
    c = (sh[0] + 7, sh[1] + 11)
    P0 = (c[0] - d[0] * 58, c[1] - d[1] * 58)
    P1 = (c[0] + d[0] * 72, c[1] + d[1] * 72)
    hB = (c[0] - d[0] * 16, c[1] - d[1] * 16)
    hF = c
    mB = mix(sh, hB, 0.5); mF = mix(sh, hF, 0.5)
    _stroke(ctx, [sh, (mB[0] - 3, mB[1] + 6), hB], 7.5, shade(cloth, 0.7))   # tay xa
    _circle(ctx, hB[0], hB[1], 3.2, shade(skin, 0.85), lw=1)

    # thân áo the: vai, eo, gấu
    robe = [(sh[0] - 10, sh[1] + 1), (sh[0] + 9, sh[1] + 2),
            (hip[0] + 15, hip[1] + 30), (hip[0] - 15, hip[1] + 30)]
    _lit_poly(ctx, robe, cloth, lw=2.0)
    _stroke(ctx, [(sh[0] - 1, sh[1] + 1), (sh[0] + 5, sh[1] + 9), (sh[0] + 9, sh[1] + 2)], 2.2, trim)  # cổ áo
    _stroke(ctx, [(hip[0] - 15, hip[1] + 29), (hip[0] + 15, hip[1] + 29)], 3, trim)                   # gấu áo
    _stroke(ctx, [(hip[0] + 5, hip[1] + 2), (hip[0] + 6, hip[1] + 26)], 0.9, shade(cloth, 0.55))     # nếp áo tối
    _stroke(ctx, [(hip[0] - 11, hip[1] + 4), (hip[0] + 11, hip[1] + 4)], 2.2, shade(cloth, 0.5))     # dây lưng
    _stroke(ctx, [(sh[0] - 7, sh[1] + 12), (sh[0] - 3, sh[1] + 22)], 1.0, shade(cloth, 0.6))         # nếp tay áo

    _stroke(ctx, [sh, _pt(sh, 180 - L - 14, 6)], 6.5, skin)   # cổ

    leg(p["legF"], pants)                                      # chân gần

    # sào tre: vẽ TRƯỚC đầu để không che mặt
    _stroke(ctx, [P0, P1], 4.4, BAMBOO_D)
    _stroke(ctx, [P0, P1], 2.7, BAMBOO)
    for t in (0.2, 0.5, 0.8):
        q = (P0[0] + (P1[0] - P0[0]) * t, P0[1] + (P1[1] - P0[1]) * t)
        _stroke(ctx, [(q[0] - d[1] * 2.5, q[1] + d[0] * 2.5), (q[0] + d[1] * 2.5, q[1] - d[0] * 2.5)], 1.0, BAMBOO_D)

    ctx.save()                                                 # đầu
    ctx.translate(hc[0], hc[1])
    ctx.rotate(math.radians(-6))
    _head(ctx, cols, expr, mouth)
    ctx.restore()

    # tay trước cầm sào
    _stroke(ctx, [sh, (mF[0] + 2, mF[1] + 6), hF], 7.8, cloth)
    _stroke(ctx, [sh, (mF[0] + 2, mF[1] + 6)], 9.5, shade(cloth, 0.9))
    _circle(ctx, hF[0], hF[1], 3.4, skin, lw=1)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, cols, ph, expr, mouth):
    cloth, trim, skin = cols["cloth"], cols["trim"], cols["skin"]
    br = 1.0 + 0.6 * math.sin(TAU * ph)          # nhịp thở nhẹ
    _ell(ctx, 6, 62, 52, 7, (0, 0, 0), a=0.85)
    # vai có độ dốc, thân áo rộng dần xuống
    torso = [(-46, 62), (-44, -2), (-36, -12 - br), (-20, -18 - br), (0, -14 - br),
             (20, -18 - br), (36, -12 - br), (44, -2), (46, 62)]
    _lit_poly(ctx, torso, cloth, lw=2.2)
    _stroke(ctx, [(-14, -15), (2, 10), (18, -16)], 4, trim)            # cổ áo chữ V
    _stroke(ctx, [(-46, 56), (46, 56)], 3, trim)                        # gấu áo
    _stroke(ctx, [(-20, 40), (20, 40)], 3, shade(cloth, 0.5))           # dây lưng
    _stroke(ctx, [(10, -10), (14, 40)], 1.2, shade(cloth, 0.5))         # nếp áo tối bên phải
    _stroke(ctx, [(0, -16), (0, -24 - br)], 14, skin)                   # cổ
    ctx.save()
    ctx.translate(0, -40 - br)
    ctx.scale(2.0, 2.0)
    _head(ctx, cols, expr, mouth)
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ NV057. view='full' theo anim; view='bust' cận cảnh khẩu hình/biểu cảm."""
    cols = _colors(kit)
    ctx.save()
    if view == "bust":
        _bust(ctx, cols, ph, expr, mouth)
    else:
        _full(ctx, cols, anim, ph, expr, mouth)
    ctx.restore()
