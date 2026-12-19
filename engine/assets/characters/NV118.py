# -*- coding: utf-8 -*-
"""NV118 - Tích Lệ Cơ: hoàng thân tướng Nguyên Mông (1288), áo lông, mũ lông, kiếm cong.
Cutout 2D bằng pycairo. Quay mặt sang phải. Không random, không I/O.
Ánh sáng: nguồn chính trên-trái; mặt tối ở cạnh phải (+w) và dưới vạt áo."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV118", "ten": "Tích Lệ Cơ", "height": 1.0}

TAU = math.tau
ACCENT = hex2rgb("#148F77")
FUR = (0.88, 0.84, 0.76)
FUR_DK = (0.55, 0.46, 0.36)
LIP = (0.62, 0.32, 0.28)
MOUTH_IN = (0.18, 0.03, 0.03)
TEETH = (0.97, 0.96, 0.93)
EYE_W = (0.97, 0.95, 0.92)
HAIR = (0.06, 0.05, 0.04)
BOOT = (0.16, 0.11, 0.08)
IRON = (0.80, 0.82, 0.86)
LIGHT = (1.0, 0.97, 0.88)

# (độ nhướng mày: âm = nhíu/buồn đảo, dương = giận hạ đầu trong, độ mở mắt, độ nhếch miệng)
EXPR = {
    "neutral":    (0.0, 1.0, 0.0),
    "angry":      (2.6, 0.6, -1.2),
    "determined": (1.4, 0.85, 0.0),
    "sad":        (-2.0, 0.9, -2.4),
    "shout":      (1.8, 1.3, -0.5),
    "smile":      (-0.4, 0.5, 2.8),
    "fear":       (-1.8, 1.5, -1.0),
}
# khẩu hình: (rộng, cao) lớn hơn để đọc ở cỡ nhỏ
OPEN = {"A": (3.6, 4.4), "E": (4.0, 2.8), "I": (4.6, 1.8), "O": (2.6, 3.2), "U": (2.0, 2.2)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.8, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _band(ctx, pts, rgb, a=1.0):
    """Mảng bóng/sáng không viền, dùng để đổ khối."""
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path(); _c(ctx, rgb, a); ctx.fill()


def _ground(ctx, a=1.0):
    """Bóng dưới chân + bóng đổ về phía phải (ánh sáng chính từ trên-trái)."""
    ctx.move_to(-9, 0); ctx.line_to(9, 0); ctx.line_to(80, -3); ctx.line_to(72, 3); ctx.close_path()
    _c(ctx, (0.05, 0.04, 0.03), 0.26 * a); ctx.fill()
    _ell(ctx, 0, 0, 30, 5, (0.05, 0.04, 0.03), outline=False, a=0.42 * a)


def _pose(anim, ph):
    s, c = math.sin(TAU * ph), math.cos(TAU * ph)
    p = dict(lean=3.0, bob=0.0, legF=(0, 6), legB=(0, 6), armF=(12, 26), armB=(30, 44), rot=0.0)
    if anim == "idle":
        p.update(bob=0.8 * s, armF=(10 + 2 * s, 24), armB=(28, 42))
    elif anim in ("walk", "run"):
        run = anim == "run"
        amp, lift = (38, 30) if run else (22, 14)
        p["legF"] = (amp * s, 6 + lift * max(0.0, -c))
        p["legB"] = (-amp * s, 6 + lift * max(0.0, c))
        p["bob"] = (3 if run else 1.5) * abs(s)
        p["lean"] = 10 if run else 4
        sw = (30 if run else 16) * s
        p["armF"] = (10 - sw, 40 if run else 22)
        p["armB"] = (30 + sw, 40)
    elif anim == "attack":
        # chuẩn bị (0–0.2) -> chém (0.2–0.5) -> thu về (0.5–1)
        p["legF"], p["legB"] = (22, 10), (-18, 6)
        if ph < 0.2:
            k = ph / 0.2
            p["armB"] = (40 + 70 * k, 30 + 25 * k)
            p["lean"] = 3 - 4 * k
        elif ph < 0.5:
            k = (ph - 0.2) / 0.3
            p["armB"] = (110 - 95 * k, 55 - 40 * k)
            p["lean"] = -1 + 12 * k
        else:
            k = (ph - 0.5) / 0.5
            p["armB"] = (15 + 15 * k, 15 + 20 * k)
            p["lean"] = 11 - 8 * k
        p["armF"] = (46, 78)
    elif anim == "die":
        t = min(1.0, ph * 1.3)
        p.update(rot=-95 * t, armF=(60 + 60 * ph, 30), armB=(80, 20), legF=(20 * ph, 20), legB=(-10, 10))
    elif anim == "dead":
        p.update(rot=-95, armF=(120, 30), armB=(90, 10), legF=(20, 20), legB=(-10, 10))
    return p


def _leg(ctx, hip, ang, bend, col, boot_col):
    # hông -> gối -> cổ chân; đoạn đùi và cẳng nối đều để không đứt khớp
    k = _pt(hip, ang, 24)
    f = _pt(k, ang - bend, 22)
    _seg(ctx, hip, k, 9.5, col)
    _seg(ctx, k, f, 8.5, col)
    _band(ctx, [(k[0] + 2, k[1]), (f[0] + 1, f[1]), (f[0] + 4, f[1] + 2), (k[0] + 4, k[1] + 3)], shade(col, 0.55), 0.6)
    _poly(ctx, [(f[0] - 3, f[1] - 4), (f[0] + 8, f[1] - 3), (f[0] + 9, f[1] + 3), (f[0] - 4, f[1] + 3)],
          boot_col, lw=1.2)


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 14)
    _seg(ctx, sh, e, 8, col)
    _seg(ctx, e, h, 7, col)
    _seg(ctx, (e[0] - 1, e[1] - 1), (e[0] + (h[0] - e[0]) * 0.4, e[1] + (h[1] - e[1]) * 0.4), 2, LIGHT, outline=False)
    _seg(ctx, (e[0] + (h[0] - e[0]) * 0.72, e[1] + (h[1] - e[1]) * 0.72),
         (e[0] + (h[0] - e[0]) * 0.95, e[1] + (h[1] - e[1]) * 0.95), 8.5, FUR, outline=False)
    _circle(ctx, h[0], h[1], 3.6, skin, lw=1)
    return h


def _saber(ctx, h, ang, trim):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (h[0] + d[0] * 44, h[1] + d[1] * 44)
    c1 = (h[0] + d[0] * 20 + n[0] * 6, h[1] + d[1] * 20 + n[1] * 6)
    ctx.move_to(*h); ctx.curve_to(c1[0], c1[1], c1[0], c1[1], *tip)
    ctx.set_line_cap(1); ctx.set_line_width(5); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(3); _c(ctx, IRON); ctx.stroke()
    ctx.move_to(h[0] + n[0] * 0.8, h[1] + n[1] * 0.8)
    ctx.curve_to(c1[0] + n[0] * 0.8, c1[1] + n[1] * 0.8, c1[0] + n[0] * 0.8, c1[1] + n[1] * 0.8,
                 tip[0] + n[0] * 0.8, tip[1] + n[1] * 0.8)
    ctx.set_line_width(0.9); _c(ctx, (1, 1, 1), 0.75); ctx.stroke()
    _seg(ctx, (h[0] - n[0] * 6, h[1] - n[1] * 6), (h[0] + n[0] * 6, h[1] + n[1] * 6), 2.5, trim)
    _seg(ctx, (h[0] - d[0] * 7, h[1] - d[1] * 7), h, 3.5, ACCENT)


def _hat(ctx, kit):
    giap = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    _poly(ctx, [(-9, -5), (9, -5), (7, -15), (0, -18), (-7, -15)], shade(giap, 0.95))
    _band(ctx, [(3, -5), (9, -5), (7, -15), (2, -17)], shade(giap, 0.55), 0.8)
    _poly(ctx, [(-12, -4), (12, -4), (12, 0), (-12, 0)], FUR)
    for i in range(6):
        _circle(ctx, -10 + i * 4, 0.5, 1.8, FUR_DK, outline=False)
    _poly(ctx, [(-11, -2), (-8, -2), (-9, 8), (-12, 7)], FUR, lw=1.2)
    _seg(ctx, (-1, -18), (-6, -14), 2.0, ACCENT, outline=False)
    _circle(ctx, 0, -19, 2.4, ACCENT, lw=1.0)


def _head(ctx, kit, expr, mouth):
    """Đầu ở gốc (0,0), bán kính ~10. Mắt, mày, miệng phóng to để đọc ở cỡ nhỏ."""
    skin = hex2rgb(kit.get("mau_da", "#C9A27A"))
    brow_t, eye_o, smile = EXPR.get(expr, EXPR["neutral"])
    _seg(ctx, (-7, -4), (-12, 6), 3.8, HAIR)
    _seg(ctx, (-12, 6), (-10, 19), 3.4, HAIR)
    _seg(ctx, (-10, 19), (-11, 21), 2.4, ACCENT, outline=False)
    _ell(ctx, -6.5, 1.0, 2.2, 3.2, shade(skin, 0.85), lw=1.2)
    _ell(ctx, 0, 0, 9.5, 10, skin, lw=1.8)
    _ell(ctx, -3.5, -4.5, 3.4, 2.4, LIGHT, outline=False, a=0.30)
    # khối tối bên phải mặt (nguồn sáng trên-trái)
    _band(ctx, [(5, -6), (9.3, -2), (8.5, 6), (4, 8), (6, 2)], shade(skin, 0.5), 0.6)
    _ell(ctx, 4.8, 3.2, 3.2, 4.0, shade(skin, 0.72), outline=False, a=0.40)
    # mày dày: đầu trong hạ khi giận (brow_t>0), nâng khi buồn (brow_t<0)
    _seg(ctx, (1.0, -4.6 + 1.1 * brow_t), (8.4, -5.8 - 0.5 * brow_t), 2.8, HAIR, outline=False)
    # mắt to, xếch
    ex, ey = 4.6, -1.2
    if expr == "smile":
        _seg(ctx, (ex - 3.0, ey + 0.6), (ex - 0.4, ey - 1.4), 2.0, HAIR, outline=False)
        _seg(ctx, (ex - 0.4, ey - 1.4), (ex + 3.0, ey + 0.1), 2.0, HAIR, outline=False)
    else:
        h = 1.7 * eye_o
        _poly(ctx, [(ex - 3.0, ey + 0.7), (ex - 0.4, ey - h), (ex + 3.2, ey - h * 0.6 - 0.5), (ex + 0.5, ey + h * 0.9)],
              EYE_W, lw=0.9)
        _circle(ctx, ex + 0.7, ey - 0.1, 1.3 if eye_o > 0.8 else 1.0, HAIR, outline=False)
        _seg(ctx, (ex - 3.0, ey + 0.7), (ex + 3.2, ey - h * 0.6 - 0.5), 1.8, HAIR, outline=False)
    _seg(ctx, (3.4, -2.8), (6.0, 1.2), 1.4, shade(skin, 0.6), outline=False)
    _circle(ctx, 5.4, 1.7, 0.8, shade(skin, 0.45), outline=False)
    # miệng (khẩu hình tiếng Việt)
    mx, my = 5.0, 5.2
    shape = mouth if mouth in OPEN or mouth in ("X", "F", "U") else "X"
    if shape == "X":
        ctx.move_to(mx - 3.4, my - smile * 0.5)
        ctx.curve_to(mx - 1.5, my + 1.0 - smile * 0.25, mx + 1.5, my + 1.0 - smile * 0.25, mx + 3.4, my - smile * 0.5)
        ctx.set_line_cap(1); ctx.set_line_width(2.8); _c(ctx, LIP); ctx.stroke_preserve()
        ctx.set_line_width(0.8); _c(ctx, OUTLINE); ctx.stroke()
    elif shape == "F":
        _poly(ctx, [(mx - 2.6, my - 0.8), (mx + 2.0, my - 0.8), (mx + 2.0, my + 0.7), (mx - 2.6, my + 0.7)], TEETH, lw=0.8)
        _ell(ctx, mx - 0.2, my + 1.6, 2.8, 1.3, LIP, lw=1.0)
    elif shape == "U":
        _ell(ctx, mx + 0.8, my, 2.0, 2.0, MOUTH_IN, lw=1.1)
    else:
        rw, rh = OPEN[shape]
        k = 1.35 if expr in ("shout", "fear") else 1.0
        _ell(ctx, mx, my, rw, rh * k, MOUTH_IN, lw=1.4)
        if shape in ("A", "E", "I"):
            _ell(ctx, mx, my - rh * k * 0.4, rw * 0.72, rh * k * 0.28, TEETH, outline=False, a=0.95)
        if smile:
            _seg(ctx, (mx - rw, my - smile * 0.5), (mx - rw - 1.2, my - smile * 0.5 - 0.7), 1.1, OUTLINE, outline=False)
            _seg(ctx, (mx + rw, my - smile * 0.5), (mx + rw + 1.2, my - smile * 0.5 - 0.7), 1.1, OUTLINE, outline=False)
    _hat(ctx, kit)


def _torso_and_legs(ctx, kit, p, expr, mouth):
    coat = hex2rgb(kit.get("mau_ao", "#1F3A5F"))
    trim = hex2rgb(kit.get("mau_vien", "#90CAF9"))
    skin = hex2rgb(kit.get("mau_da", "#C9A27A"))
    cape = hex2rgb(kit.get("mau_co", "#0D2A4A"))
    coat_far = shade(coat, 0.7)
    pants = shade(coat, 0.5)
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 - lean, 30)
    head = _pt(sh, 180 - lean, 13)
    u = ((sh[0] - hip[0]) / 30, (sh[1] - hip[1]) / 30)
    w = (-u[1], u[0])
    hip_r = (hip[0] + 13 * w[0], hip[1] + 13 * w[1])

    _poly(ctx, [(sh[0] - 4, sh[1] - 4), (sh[0] + 4, sh[1]), (hip[0] - 16, hip[1] + 34), (hip[0] - 40, hip[1] + 26)],
          shade(cape, 0.85))
    _seg(ctx, (hip[0] - 16, hip[1] + 34), (hip[0] - 40, hip[1] + 26), 3.5, FUR)
    _leg(ctx, hip, p["legB"][0], p["legB"][1], pants, shade(BOOT, 0.8))
    torso = [(hip[0] - 13 * w[0], hip[1] - 13 * w[1]), hip_r,
             (sh[0] + 14 * w[0], sh[1] + 14 * w[1]), (sh[0] - 14 * w[0], sh[1] - 14 * w[1])]
    _poly(ctx, torso, coat)
    _band(ctx, [(sh[0] + 14 * w[0], sh[1] + 14 * w[1]), hip_r,
                (hip_r[0] - 8 * w[0], hip_r[1] - 8 * w[1]), (sh[0] + 5 * w[0], sh[1] + 5 * w[1])],
          shade(coat, 0.5), 0.9)
    _seg(ctx, (sh[0] - 9 * w[0], sh[1] - 9 * w[1]), (hip[0] - 9 * w[0], hip[1] - 9 * w[1]), 2.5, LIGHT, outline=False)
    _poly(ctx, [(hip[0] - 13 * w[0], hip[1] - 1), (hip_r[0], hip_r[1] - 1),
                (hip_r[0], hip[1] + 26), (hip[0] - 15, hip[1] + 26)], shade(coat, 0.92), lw=1.5)
    _band(ctx, [(hip_r[0], hip[1] + 26), (hip_r[0] - 7 * w[0], hip[1] + 26), (hip_r[0] - 8 * w[0], hip_r[1])],
          shade(coat, 0.45), 0.7)
    for i in range(7):
        t = -12 + i * 4
        _circle(ctx, sh[0] + w[0] * t - u[0] - 0, sh[1] + w[1] * t - u[1] - 2.5, 3.4, FUR, lw=1.1)
    _seg(ctx, (sh[0] + 6 * w[0], sh[1] + 6 * w[1]), (hip[0] + 6 * w[0] + 4, hip[1] + 6 * w[1] + 8), 2.2, trim)
    _seg(ctx, (hip[0] - 13 * w[0], hip[1] - 2 * w[1]), (hip_r[0], hip_r[1] - 2), 3.8, ACCENT)
    _seg(ctx, (hip_r[0] - 3, hip_r[1] + 1), (hip_r[0] - 1, hip_r[1] + 10), 2.0, ACCENT, outline=False)
    hB = _arm(ctx, sh, p["armB"], coat_far, shade(skin, 0.8))
    _saber(ctx, hB, p["armB"][0] + p["armB"][1], trim)
    _seg(ctx, sh, head, 6.5, shade(skin, 0.9))
    ctx.save(); ctx.translate(*head); _head(ctx, kit, expr, mouth); ctx.restore()
    _leg(ctx, hip, p["legF"][0], p["legF"][1], pants, BOOT)
    _arm(ctx, sh, p["armF"], coat, skin)


def _bust(ctx, kit, expr, mouth):
    coat = hex2rgb(kit.get("mau_ao", "#1F3A5F"))
    trim = hex2rgb(kit.get("mau_vien", "#90CAF9"))
    skin = hex2rgb(kit.get("mau_da", "#C9A27A"))
    cape = hex2rgb(kit.get("mau_co", "#0D2A4A"))
    _poly(ctx, [(-58, -18), (-30, -26), (-40, 60), (-70, 50)], shade(cape, 0.85))
    _seg(ctx, (-40, 60), (-70, 50), 4, FUR, outline=False)
    _poly(ctx, [(-46, 70), (-36, -4), (-14, -14), (14, -14), (36, -4), (46, 70)], coat)
    _ell(ctx, -26, -6, 12, 9, coat, lw=1.6)
    _ell(ctx, 26, -6, 12, 9, shade(coat, 0.55), lw=1.6)
    _band(ctx, [(20, -14), (40, -6), (46, 70), (28, 70), (32, 20)], shade(coat, 0.45), 0.9)
    _seg(ctx, (-34, -10), (-40, 30), 3.0, LIGHT, outline=False)
    for i in range(7):
        _circle(ctx, -18 + i * 6, -14 + abs(i - 3) * 0.6, 3.7, FUR, lw=1.1)
    _seg(ctx, (8, -12), (12, 40), 2.8, trim)
    _seg(ctx, (-38, 22), (38, 22), 5.5, ACCENT)
    _seg(ctx, (30, 22), (34, 34), 3.0, ACCENT, outline=False)
    _seg(ctx, (30, -4), (38, 40), 11, shade(coat, 0.8))
    _circle(ctx, 39, 46, 5, skin, lw=1.2)
    _seg(ctx, (0, -16), (0, -6), 11, shade(skin, 0.8))
    _band(ctx, [(4, -14), (9, -14), (9, -6), (4, -6)], shade(skin, 0.5), 0.7)
    ctx.save(); ctx.translate(0, -38); ctx.scale(2.4, 2.4); _head(ctx, kit, expr, mouth); ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view='full': toàn thân, gốc chạm đất, 100 đơn vị = 1,8 m.
    view='bust': nửa người cho cảnh thoại, gốc giữa ngực, đầu ~60 đơn vị."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
    else:
        p = _pose(anim, ph)
        _ground(ctx, 1.0 if anim != "dead" else 0.7)
        if p["rot"]:
            ctx.translate(-10, 0)
            ctx.rotate(math.radians(p["rot"]))
        _torso_and_legs(ctx, kit, p, expr, mouth)
    ctx.restore()
