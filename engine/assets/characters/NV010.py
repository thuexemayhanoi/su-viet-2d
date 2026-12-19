# -*- coding: utf-8 -*-
"""NV010 - Thi Sách (Lạc tướng Chu Diên, chồng Trưng Trắc), năm 34–40.

Cắt giấy 2D bằng cairo: nét viền nâu sẫm, mảng màu phẳng, một nguồn sáng từ
phía trên-trái (mặt tối ở phải-dưới), bóng đổ dưới chân.
view="full": toàn thân, gốc tại điểm chạm đất, quay mặt sang phải (100 đv = 1,8 m).
view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đv.
Chỉ dùng math, cairo và engine.rig (hàm tiện ích + pose)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV010", "ten": "Thi Sách", "height": 1.0}

TAU = math.tau
IDENT = (0.498, 0.549, 0.553)          # #7F8C8D: màu nhận diện (chuôi kiếm, tua thắt lưng)
HAIR = (0.07, 0.05, 0.04)
INK = (0.22, 0.10, 0.08)
IRON = (0.80, 0.80, 0.84)
LIGHT = (-0.7, -0.7)                   # hướng ánh sáng (trên-trái)
LIPC = (0.62, 0.30, 0.26)

BROW = {
    "neutral": (-3.0, -5.6), "angry": (-1.6, -8.0), "determined": (-2.6, -6.8),
    "sad": (-7.0, -3.4), "fear": (-7.6, -9.0), "shout": (-6.4, -7.6), "smile": (-4.4, -6.2),
}
TILT = {"neutral": 0.0, "smile": 1.0, "determined": -0.2, "sad": -1.0,
        "angry": -0.6, "fear": 0.0, "shout": 0.0}
# Khẩu hình mở: (rx, ry, lệch u)
OPEN = {"A": (2.0, 3.4, 0.0), "E": (3.4, 1.3, 0.0), "I": (3.8, 0.7, 0.0),
        "O": (1.4, 2.3, 0.0), "U": (1.0, 1.1, 1.0)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()


def _lit_poly(ctx, pts, col, lw=2.0, d=3.5, dark=0.45):
    """Đa giác có khối: mép phải-dưới tối đậm, lớp sáng dịch về trên-trái."""
    ctx.save()
    _path(ctx, pts); ctx.clip()
    _c(ctx, shade(col, dark)); ctx.paint()
    ctx.translate(LIGHT[0] * d, LIGHT[1] * d)
    _path(ctx, pts); _c(ctx, col); ctx.fill()
    ctx.restore()
    _path(ctx, pts); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _lit_circle(ctx, x, y, r, col, lw=2.0):
    d = r * 0.22
    ctx.save()
    ctx.new_path(); ctx.arc(x, y, r, 0, TAU); ctx.clip()
    _c(ctx, shade(col, 0.5)); ctx.paint()
    ctx.translate(LIGHT[0] * d, LIGHT[1] * d)
    ctx.new_path(); ctx.arc(x, y, r, 0, TAU); _c(ctx, col); ctx.fill()
    ctx.restore()
    ctx.new_path(); ctx.arc(x - r * 0.4, y - r * 0.45, r * 0.18, 0, TAU)
    _c(ctx, mix(col, (1, 1, 1), 0.45), 0.7); ctx.fill()
    ctx.new_path(); ctx.arc(x, y, r, 0, TAU)
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _ell(ctx, x, y, rx, ry, col, lw=1.5, outline=True):
    ctx.new_path()
    ctx.save(); ctx.translate(x, y); ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, col)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, rx):
    """Bóng đổ dưới chân: vệt đậm ở giữa, nhạt dần ra mép."""
    ctx.new_path()
    ctx.save(); ctx.translate(6, 0); ctx.scale(rx, 8); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, (0.0, 0.0, 0.0), 0.38); ctx.fill()


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 16)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 10, col)
    _seg(ctx, e, h, 8, col)
    _seg(ctx, e, h, 3.5, shade(col, 0.6), outline=False)     # bóng cẳng tay phải
    _seg(ctx, sh, e, 3, mix(col, (1, 1, 1), 0.15), outline=False)  # sáng vai-khuỷu
    _circle(ctx, h[0], h[1], 4.2, skin, lw=1.2)
    return h, a[0] + a[1]


def _sword(ctx, hand, ang, trim):
    """Kiếm: chuôi có tua nhận diện lớn, lưỡi thép dày để đọc ở cỡ nhỏ."""
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    tip = (hand[0] + d[0] * 48, hand[1] + d[1] * 48)
    mid = (hand[0] + d[0] * 24 + d[1] * 3, hand[1] + d[1] * 24 - d[0] * 3)
    ctx.set_line_cap(1)
    ctx.move_to(*hand); ctx.curve_to(mid[0], mid[1], mid[0], mid[1], *tip)
    ctx.set_line_width(6.5); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(4.2); _c(ctx, IRON); ctx.stroke()
    ctx.set_line_width(1.2); _c(ctx, mix(IRON, (1, 1, 1), 0.6)); ctx.stroke()
    n = (-d[1], d[0])
    # chắn kiếm (tsuba) rộng để đọc ở cỡ nhỏ
    _seg(ctx, (hand[0] - n[0] * 10, hand[1] - n[1] * 10), (hand[0] + n[0] * 10, hand[1] + n[1] * 10), 4.5, OUTLINE, outline=False)
    _seg(ctx, (hand[0] - n[0] * 9, hand[1] - n[1] * 9), (hand[0] + n[0] * 9, hand[1] + n[1] * 9), 3.0, IDENT)
    _seg(ctx, (hand[0] - d[0] * 6, hand[1] - d[1] * 6), hand, 4.0, (0.35, 0.22, 0.12))
    # tua nhận diện: dải dài có viền để nổi trên nền nâu
    t0 = (hand[0] - d[0] * 2 - n[0] * 4, hand[1] - d[1] * 2 - n[1] * 4)
    t1 = (t0[0] - n[0] * 12 + d[0] * 7, t0[1] - n[1] * 12 + d[1] * 7)
    _seg(ctx, t0, t1, 5.6, OUTLINE, outline=False)
    _seg(ctx, t0, t1, 3.4, IDENT, outline=False)


def _eye(ctx, P, k, eu, ev, r, expr):
    if expr == "smile":
        # mắt cười: vòng cung lõm xuống, có viền đen đậm
        _seg(ctx, P(eu - 1.3, ev + 0.6), P(eu, ev - 0.8), 1.4 * k, INK, outline=False)
        _seg(ctx, P(eu, ev - 0.8), P(eu + 1.3, ev + 0.6), 1.4 * k, INK, outline=False)
        return
    # lòng trắng hình hạnh nhân + đồng tử + điểm sáng
    _ell(ctx, *P(eu, ev), r * 1.25, r * 0.95, (0.98, 0.97, 0.94), lw=max(0.7, 0.6 * k))
    _circle(ctx, *P(eu + 0.2, ev + 0.15), r * 0.62, INK, outline=False)
    _circle(ctx, *P(eu - 0.2, ev - 0.2), r * 0.26, (1, 1, 1), outline=False)
    # mí trên: đậm, nghiêng theo cảm xúc; đuôi mắt kéo ngắn về phía sau
    tilt = {"angry": 1.0, "determined": 0.5, "sad": -0.8, "fear": -0.3}.get(expr, 0.0)
    _seg(ctx, P(eu - 1.6, ev - 0.9 - tilt * 0.4), P(eu + 1.6, ev - 0.9 + tilt * 0.6), 1.5 * k, HAIR, outline=False)
    _seg(ctx, P(eu - 1.6, ev - 0.9 - tilt * 0.4), P(eu - 2.2, ev - 0.2), 0.8 * k, HAIR, outline=False)


def _head(ctx, cx, cy, k, kit, expr, mouth, skin, trim, wrap_col):
    """Đầu vẽ trong hệ đơn vị đầu (R = 10 đv), nhân với k. Mặt quay sang phải."""
    def P(u, v):
        return (cx + u * k, cy + v * k)

    R = 10 * k
    _circle(ctx, *P(-1.5, 0.8), 2.8 * k, shade(skin, 0.8), lw=max(1.0, 1.1 * k))   # búi tóc sau
    _circle(ctx, *P(-8.2, -1.2), 3.0 * k, HAIR, outline=False)
    _lit_circle(ctx, cx, cy, R, skin, lw=max(1.2, 1.5 * k))
    # tóc đen phủ đỉnh đầu, cao hơn lông mày để không đè lên mắt
    ctx.new_path(); ctx.arc(cx - 1.5 * k, cy - 3.0 * k, 9.6 * k, math.pi * 1.0, math.pi * 1.9)
    ctx.set_line_width(max(1.0, 1.4 * k)); _c(ctx, HAIR); ctx.stroke()
    _seg(ctx, P(-6.5, -8.4), P(3.5, -9.8), 1.2 * k, mix(HAIR, (1, 1, 1), 0.2), outline=False)  # ánh tóc
    # tai
    _ell(ctx, *P(-1.0, 0.4), 1.9 * k, 2.5 * k, shade(skin, 0.75), lw=max(0.8, 0.9 * k))
    # bóng hắt cằm và má phải
    _seg(ctx, P(2.5, 7.9), P(7.8, 3.6), 2.0 * k, shade(skin, 0.6), outline=False)

    if kit.get("mu") == "headwrap":
        # dải khăn cao trên trán (không che lông mày), hai tua xoè ra sau
        _poly(ctx, [P(-7.5, -8.2), P(-17, -13), P(-21, -6), P(-14, -3), P(-8.5, -5)], wrap_col, lw=max(1.0, 1.1 * k))
        _seg(ctx, P(-15, -7), P(-19, -4), 0.9 * k, shade(wrap_col, 0.55), outline=False)
        _poly(ctx, [P(-9.0, -6.2), P(9.5, -6.8), P(8.0, -11.0), P(-8.5, -11.2)], wrap_col, lw=max(1.0, 1.2 * k))
        _seg(ctx, P(-7, -9.8), P(8.0, -10.2), 1.0 * k, mix(wrap_col, (1, 1, 1), 0.35), outline=False)
        _seg(ctx, P(-7, -6.9), P(8.5, -7.4), 0.8 * k, shade(wrap_col, 0.55), outline=False)
        _circle(ctx, *P(-6.5, -7.9), 1.3 * k, shade(wrap_col, 0.6), outline=False)

    brow_in, brow_out = BROW.get(expr, BROW["neutral"])
    wide = expr in ("fear", "shout")
    eye_r = (1.35 if wide else 1.12) * k
    for eu in (3.4, 6.7):
        _eye(ctx, P, k, eu, -2.0, eye_r, expr)
    bw = 1.4 * k if expr in ("angry", "determined", "shout") else 1.0 * k
    _seg(ctx, P(2.0, brow_in), P(8.2, brow_out), bw, HAIR, outline=False)
    # sống mũi và cánh mũi
    _seg(ctx, P(5.6, -2.4), P(7.4, 1.0), 1.0 * k, shade(skin, 0.65), outline=False)
    _seg(ctx, P(6.2, 1.6), P(8.6, 1.4), 1.0 * k, shade(skin, 0.6), outline=False)
    if expr in ("angry", "determined"):
        _seg(ctx, P(1.2, -8.2), P(3.0, -7.0), 0.8 * k, shade(skin, 0.55), outline=False)
    _mouth(ctx, P, k, mouth, expr)


def _mouth(ctx, P, k, m, expr):
    t = TILT.get(expr, 0.0)
    cu, cv = 6.0, 4.6
    lw = max(0.8, 0.9 * k)
    if m in OPEN:
        rx, ry, du = OPEN[m]
        f = 1.4 if expr == "shout" else (1.2 if expr == "fear" else 1.0)
        ry *= f
        c = P(cu + du, cv - 0.3 * t)
        if m == "U":
            # môi chu ra: vòng môi tròn đậm, lỗ tối, không răng
            _ell(ctx, c[0], c[1], (rx + 1.4) * k, (ry + 1.2) * k, LIPC, lw=lw)
            _ell(ctx, c[0], c[1], rx * k, ry * k, (0.16, 0.05, 0.05), lw=lw * 0.6)
            return
        # môi tối bao quanh, lòng miệng thẫm
        _ell(ctx, c[0], c[1], (rx + 0.8) * k, (ry + 0.8) * k, LIPC, lw=lw)
        _ell(ctx, c[0], c[1], rx * k, ry * k, (0.26, 0.07, 0.07), lw=lw * 0.6)
        if ry >= 1.2:
            # hàm răng trên và lưỡi
            _ell(ctx, *P(cu + du, cv - ry * 0.5), rx * 0.75 * k, 0.6 * k, (0.97, 0.95, 0.9), lw=0.5, outline=False)
            _ell(ctx, *P(cu + du, cv + ry * 0.6), rx * 0.6 * k, 0.5 * k, (0.80, 0.38, 0.38), lw=0.5, outline=False)
        return
    if m == "F":
        # răng trên chạm môi dưới: dải răng trắng rõ, môi dưới bặm
        _poly(ctx, [P(4.2, 3.6), P(7.8, 3.6), P(7.8, 5.0), P(4.2, 5.0)], (0.96, 0.94, 0.90), lw=0.7)
        _ell(ctx, *P(cu, 5.6), 2.1 * k, 0.9 * k, LIPC, lw=lw)
        return
    # X: môi khép, khóe miệng theo cảm xúc
    corner = P(8.0, cv - 0.9 * t)
    _seg(ctx, P(3.9, cv), P(cu, cv + 0.2), lw * 1.6, INK, outline=False)
    _seg(ctx, P(cu, cv + 0.2), corner, lw * 1.6, INK, outline=False)
    _seg(ctx, P(4.4, cv + 1.2), P(7.4, cv + 1.0 - 0.6 * t), lw * 1.0, LIPC, outline=False)  # môi dưới


def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#8D4925"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    flag = hex2rgb(kit.get("mau_co", "#C62828"))
    pants = shade(cloth, 0.55)

    p = pose(anim, ph, "slash")
    _shadow(ctx, 50)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    # nhún hông theo nhịp bước: trọng tâm đổi bên
    sway = 2.0 * math.sin(math.tau * ph) if anim in ("walk", "run") else 0.0
    hip = (sway, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 32)
    hd = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        k = _pt(hip, lg[0], 26)
        f = _pt(k, lg[0] - lg[1], 25)
        _seg(ctx, hip, k, 13, col)
        _seg(ctx, k, f, 11, col)
        _seg(ctx, k, f, 4, shade(col, 0.6), outline=False)
        dx, dy = f[0] - k[0], f[1] - k[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        for t in (0.35, 0.7):
            m = _lerp(k, f, t)
            _seg(ctx, (m[0] - nx * 6, m[1] - ny * 6), (m[0] + nx * 6, m[1] + ny * 6), 3.6, armor, outline=False)
        # bàn chân: hướng về phía trước, có mũi giày đen
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 12, f[1] - 2), (f[0] + 12, f[1] + 4), (f[0] - 4, f[1] + 4)],
              (0.15, 0.10, 0.07), lw=1)

    hB, aB = _arm(ctx, sh, p["armB"], shade(cloth, 0.7), skin)
    if anim not in ("die", "dead"):
        _sword(ctx, hB, aB, trim)
    leg(p["legB"], shade(pants, 0.8))

    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 13 * n[0], hip[1] - 13 * n[1]), (hip[0] + 13 * n[0], hip[1] + 13 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _lit_poly(ctx, torso, cloth, lw=2.2, d=3.5)
    mid = _lerp(hip, sh, 0.5)
    vest = [(mid[0] - 12 * n[0] - 4 * n[1], mid[1] - 12 * n[1] + 4 * n[0]),
            (mid[0] + 12 * n[0] - 4 * n[1], mid[1] + 12 * n[1] + 4 * n[0]),
            (sh[0] + 11 * n[0] + 2 * n[1], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _lit_poly(ctx, vest, armor, lw=1.5, d=2.5)
    for t in (0.33, 0.66):
        _seg(ctx, _lerp(vest[0], vest[3], t), _lerp(vest[1], vest[2], t), 1.2, shade(armor, 0.6), outline=False)
    _poly(ctx, [(hip[0] - 14, hip[1] - 2), (hip[0] + 14, hip[1] - 2), (hip[0] + 17, hip[1] + 18),
                (hip[0] - 17, hip[1] + 18)], shade(cloth, 0.85), lw=1.5)
    # đai: khớp trong vạt áo, không vượt chiều rộng thân
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), 4, trim, outline=False)
    _seg(ctx, (hip[0] + 11, hip[1] + 1), (hip[0] + 14, hip[1] + 13), 2.6, IDENT, outline=False)
    leg(p["legF"], pants)

    _head(ctx, hd[0], hd[1], 1.05, kit, expr, mouth, skin, trim, flag)

    _arm(ctx, sh, p["armF"], cloth, skin)
    ctx.restore()


def _bust(ctx, kit, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#8D4925"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    flag = hex2rgb(kit.get("mau_co", "#C62828"))

    # bóng đổ dưới nửa người
    ctx.new_path(); ctx.save(); ctx.translate(6, 70); ctx.scale(70, 8); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, (0, 0, 0), 0.3); ctx.fill()
    torso = [(-62, 70), (-68, 26), (-58, -4), (-32, -20), (-14, -24), (14, -24), (32, -20), (58, -4), (68, 26), (62, 70)]
    _lit_poly(ctx, torso, cloth, lw=2.5, d=4, dark=0.42)
    _poly(ctx, [(-14, -24), (14, -24), (0, 8)], shade(cloth, 1.08), lw=1.5)          # vạt cổ chéo sáng
    _seg(ctx, (-14, -24), (0, 8), 1.4, shade(cloth, 0.6), outline=False)
    _seg(ctx, (14, -24), (0, 8), 1.4, shade(cloth, 0.6), outline=False)
    for x in (-48, 48):
        _seg(ctx, (x, 4), (x * 0.9, 60), 1.8, shade(cloth, 0.6), outline=False)
    # ngực giáp
    _poly(ctx, [(-40, -6), (40, -6), (36, 58), (-36, 58)], armor, lw=2.0)
    for x in (-24, 24):
        _seg(ctx, (x, -2), (x * 1.05, 56), 1.6, shade(armor, 0.6), outline=False)
    _poly(ctx, [(-18, -22), (18, -22), (0, 6)], trim, lw=1.5)
    # đai đỏ: cắt theo đúng biên thân áo để không vượt ra ngoài
    ctx.save()
    _path(ctx, torso); ctx.clip()
    _seg(ctx, (-70, 36), (70, 36), 10, trim)
    ctx.restore()
    # tua nhận diện buông từ thắt lưng
    _seg(ctx, (30, 40), (36, 66), 6, OUTLINE, outline=False)
    _seg(ctx, (30, 40), (36, 66), 3.6, IDENT, outline=False)
    # cổ có bóng cằm đổ xuống áo
    _poly(ctx, [(-12, -42), (12, -42), (14, -20), (-14, -20)], shade(skin, 0.75), lw=1.5)
    _poly(ctx, [(-16, -26), (16, -26), (14, -18), (-14, -18)], shade(cloth, 0.5), outline=False)
    _head(ctx, 0, -62, 3.0, kit, expr, mouth, skin, trim, flag)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Thi Sách. Xem chú thích đầu module về các tham số."""
    if expr not in TILT:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
    else:
        _full(ctx, kit, anim, ph % 1.0, expr, mouth)
    ctx.restore()
