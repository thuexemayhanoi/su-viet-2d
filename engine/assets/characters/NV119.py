# -*- coding: utf-8 -*-
"""NV119 - Trương Văn Hổ, tướng thuyền lương quân Nguyên (1287-1288).
Cutout 2D bằng cairo, chỉ dùng math và engine.rig (hàm tiện ích).
view="full": gốc tại điểm chạm đất giữa hai chân, quay mặt sang phải, 100 đơn vị = 1,8 m.
view="bust": gốc giữa ngực, đầu cao khoảng 70 đơn vị.
Ánh sáng: nguồn chính phía trên-trái, mặt tối ở bên phải, bóng đổ xuống đất lệch sang phải."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV119", "ten": "Trương Văn Hổ", "height": 1.0}

TAU = math.tau
ANIMS = ("idle", "walk", "run", "attack", "die", "dead")
MOUTH_DARK = (0.22, 0.07, 0.06)
HAIR = (0.08, 0.06, 0.05)
BOOT = (0.20, 0.14, 0.10)
IRON = (0.78, 0.80, 0.82)
WOOD = (0.40, 0.26, 0.14)
SPEC = (1.0, 0.98, 0.92)
GOLD = (0.92, 0.78, 0.35)

DEF_KIT = {"mau_ao": "#0E6251", "mau_giap": "#455A64", "mau_vien": "#80CBC4",
           "mau_da": "#D9B38C", "mau_co": "#0B4F44", "mu": "pointed_iron"}

# expr -> (lông mày trong, lông mày ngoài, độ mở mắt, độ cong khóe miệng)
EXPR = {
    "neutral":    (-0.30, -0.16, 0.95, -0.05),
    "angry":      (0.30, -0.26, 0.62, -0.40),
    "determined": (0.12, -0.20, 0.80, -0.12),
    "sad":        (-0.55, -0.02, 0.78, -0.58),
    "shout":      (-0.12, -0.36, 1.18, 0.0),
    "smile":      (-0.15, -0.20, 0.50, 0.62),
    "fear":       (-0.62, -0.48, 1.28, -0.22),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, lw=2.0, outline=True):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _ground_shadow(ctx, x, w, a=0.34):
    # bóng đổ xuống đất, lệch về phải theo nguồn sáng trái-trên
    ctx.save()
    ctx.translate(x, 0)
    ctx.scale(w, 5)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.04, 0.03, a)
    ctx.fill()


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    c = math.cos(TAU * ph)
    p = dict(bob=0.0, lean=0.0, rot=0.0, twist=0.0, legF=(0.0, 6.0), legB=(0.0, 6.0),
             armF=(14.0, 22.0), armB=(40.0, 50.0), hit=0.0)
    if anim == "idle":
        p["bob"] = 1.0 * s
        p["armF"] = (14.0 + 2 * s, 22.0)
    elif anim in ("walk", "run"):
        amp = 20.0 if anim == "walk" else 34.0
        lift = 10.0 if anim == "walk" else 26.0
        p["legF"] = (amp * s, 6 + lift * max(0.0, -c))
        p["legB"] = (-amp * s, 6 + lift * max(0.0, c))
        p["bob"] = 2.0 * abs(s)
        p["lean"] = 3.0 if anim == "walk" else 6.0
        p["armF"] = (14 - 12 * s, 26.0)
        p["armB"] = (40 + 10 * s, 40.0)
    elif anim == "attack":
        p["legF"] = (24.0, 8.0)
        p["legB"] = (-20.0, 6.0)
        if ph < 0.30:                            # kéo kiếm lùi, nén trọng tâm
            t = ph / 0.30
            a, e = 40 - 15 * t, 22.0
            p["lean"] = -2.0 * t
            p["twist"] = -4.0 * t
            p["bob"] = 2.0 * t
        elif ph < 0.40:                          # vung lên đỉnh
            t = (ph - 0.30) / 0.10
            a, e = 25 + 130 * t, 22.0 + 6 * t
            p["lean"] = -2.0 + 6 * t
            p["twist"] = -4.0 + 4 * t
            p["bob"] = 2.0 - 3.0 * t
        elif ph < 0.58:                          # bổ xuống có đà, thân đổ tới
            t = (ph - 0.40) / 0.18
            a, e = 155 - 125 * t, 28 - 22 * t
            p["lean"] = 4 + 14 * t
            p["twist"] = 6 * t
            p["bob"] = -1.0 * t
        else:                                    # thu kiếm, thân hồi lại
            u = (ph - 0.58) / 0.42
            a, e = 30 - 15 * u, 6.0
            p["lean"] = 18 - 14 * u
            p["twist"] = 6 - 6 * u
        p["hit"] = max(0.0, 1.0 - abs(ph - 0.5) * 12)   # nhấn ở pha chạm
        p["armF"] = (a, e)
        p["armB"] = (30.0 + 40 * (1 if 0.3 < ph < 0.6 else 0.0), 55.0)
    elif anim == "die":
        t = min(1.0, ph * 1.3)
        p["rot"] = -95 * t
        p["bob"] = -10 * t
        p["armF"] = (60 + 60 * ph, 30.0)
        p["armB"] = (80.0, 20.0)
        p["legF"] = (20 * ph, 20.0)
        p["legB"] = (-10.0, 10.0)
    elif anim == "dead":
        p["rot"] = -95.0
        p["bob"] = -10.0
        p["armF"] = (120.0, 30.0)
        p["armB"] = (90.0, 10.0)
        p["legF"] = (20.0, 20.0)
        p["legB"] = (-10.0, 10.0)
    return p


# ---------------------------------------------------------------- vũ khí
def _sword(ctx, h, ang, trim):
    """Kiếm: cầm tay, đốc vàng, chuôi gỗ, lưỡi thép có điểm sáng."""
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    grip = (h[0] - d[0] * 8, h[1] - d[1] * 8)
    tip = (h[0] + d[0] * 56, h[1] + d[1] * 56)
    _seg(ctx, grip, (h[0] + d[0] * 2, h[1] + d[1] * 2), 3.4, WOOD)
    _seg(ctx, (h[0] - n[0] * 8, h[1] - n[1] * 8), (h[0] + n[0] * 8, h[1] + n[1] * 8), 3.0, GOLD)
    _circle(ctx, grip[0], grip[1], 2.6, GOLD, lw=1.0)
    _seg(ctx, (h[0] + d[0] * 2, h[1] + d[1] * 2), tip, 3.6, IRON)
    _seg(ctx, (h[0] + d[0] * 6 + n[0] * 0.9, h[1] + d[1] * 6 + n[1] * 0.9),
         (tip[0] - d[0] * 4 + n[0] * 0.9, tip[1] - d[1] * 4 + n[1] * 0.9), 1.0, SPEC, outline=False)


# ---------------------------------------------------------------- mũ + mặt
def _helmet(ctx, cx, cy, r, k):
    """Mũ sắt chóp nhọn: vòm có điểm sáng trên-trái và khối tối bên phải."""
    metal = hex2rgb(k["mau_giap"])
    trim = hex2rgb(k["mau_vien"])
    lw = max(1.2, 0.16 * r)
    _poly(ctx, [(cx - 1.0 * r, cy - 0.1 * r), (cx - 0.9 * r, cy + 0.55 * r),
                (cx - 0.25 * r, cy + 0.45 * r), (cx - 0.6 * r, cy - 0.1 * r)],
          shade(metal, 0.8), lw=lw * 0.8)
    ctx.arc(cx, cy - 0.1 * r, 1.08 * r, math.pi, TAU)
    ctx.line_to(cx + 1.08 * r, cy - 0.1 * r)
    ctx.close_path()
    _c(ctx, metal)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _ell(ctx, cx + 0.75 * r, cy - 0.5 * r, 0.34 * r, 0.62 * r, shade(metal, 0.7), outline=False)
    _ell(ctx, cx - 0.42 * r, cy - 0.72 * r, 0.22 * r, 0.10 * r, mix(metal, SPEC, 0.55), outline=False)
    _seg(ctx, (cx - 0.95 * r, cy - 0.45 * r), (cx + 0.95 * r, cy - 0.5 * r), 0.12 * r, trim, outline=False)
    _seg(ctx, (cx, cy - 1.12 * r), (cx + 0.05 * r, cy - 1.7 * r), max(2.0, 0.2 * r), metal)
    _circle(ctx, cx + 0.05 * r, cy - 1.72 * r, 0.16 * r, trim, lw=lw * 0.6)


def _mouth(ctx, mx, my, u, shape, corner, shout):
    """Khẩu hình tiếng Việt: X ngậm, A, E, I, O, U, F. u >= 2.2 để đọc ở cỡ nhỏ."""
    u = max(u, 2.2)
    if shout and shape == "X":
        shape = "A"
    if shape == "X":
        ctx.set_line_cap(1)
        ctx.set_line_width(0.8 * u)
        _c(ctx, MOUTH_DARK)
        ctx.move_to(mx - 2.4 * u, my - corner * u)
        ctx.curve_to(mx - 1.0 * u, my + 0.6 * u, mx + 1.0 * u, my + 0.6 * u, mx + 2.4 * u, my - corner * u)
        ctx.stroke()
        return
    cy = my - 0.3 * corner * u
    if shape == "A":
        k = 1.25 if shout else 1.0
        _ell(ctx, mx, cy, 2.0 * u * k, 2.6 * u * k, MOUTH_DARK, outline=False)
        _ell(ctx, mx, cy + 1.3 * u * k, 1.1 * u * k, 0.6 * u * k, (0.72, 0.32, 0.30), outline=False)
    elif shape == "E":
        _ell(ctx, mx, cy, 2.6 * u, 1.4 * u, MOUTH_DARK, outline=False)
        _poly(ctx, [(mx - 2.2 * u, cy - 1.2 * u), (mx + 2.2 * u, cy - 1.2 * u),
                    (mx + 2.2 * u, cy - 0.5 * u), (mx - 2.2 * u, cy - 0.5 * u)],
              (0.96, 0.95, 0.90), outline=False)
    elif shape == "I":
        _ell(ctx, mx, cy, 3.0 * u, 0.8 * u, MOUTH_DARK, outline=False)
    elif shape == "O":
        _circle(ctx, mx, cy, 1.8 * u, (0.60, 0.30, 0.28))
        _circle(ctx, mx, cy, 1.1 * u, MOUTH_DARK, outline=False)
    elif shape == "U":
        _ell(ctx, mx, cy, 1.9 * u, 1.3 * u, (0.60, 0.33, 0.30))
        _ell(ctx, mx, cy, 1.0 * u, 0.7 * u, MOUTH_DARK, outline=False)
        _seg(ctx, (mx - 1.6 * u, cy - 1.4 * u), (mx + 1.6 * u, cy - 1.4 * u), 0.5 * u, (0.96, 0.95, 0.90), outline=False)
    elif shape == "F":
        _poly(ctx, [(mx - 1.9 * u, cy - 0.1 * u), (mx + 1.9 * u, cy - 0.1 * u),
                    (mx + 1.9 * u, cy + 0.5 * u), (mx - 1.9 * u, cy + 0.5 * u)],
              (0.96, 0.95, 0.90), outline=False)
        _ell(ctx, mx, cy + 0.9 * u, 2.0 * u, 0.9 * u, MOUTH_DARK, outline=False)


def _head(ctx, cx, cy, r, k, ex, mouth, expr, mu):
    skin = hex2rgb(k["mau_da"])
    lw = max(1.2, 0.16 * r)
    brow_in, brow_out, eye, corner = ex
    _ell(ctx, cx - 0.95 * r, cy + 0.1 * r, 0.24 * r, 0.30 * r, shade(skin, 0.9), lw=lw * 0.8)
    _circle(ctx, cx, cy, r, skin, outline=False)
    ctx.save()
    ctx.arc(cx, cy, r, 0, TAU)
    ctx.clip()
    _ell(ctx, cx + 1.05 * r, cy, 0.50 * r, 1.2 * r, shade(skin, 0.72), outline=False)
    ctx.restore()
    ctx.arc(cx, cy, r, 0, TAU)
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()
    # cằm đôi (người béo) và má
    _ell(ctx, cx + 0.22 * r, cy + 0.86 * r, 0.52 * r, 0.26 * r, skin, lw=lw * 0.8)
    ctx.arc(cx + 0.24 * r, cy + 0.80 * r, 0.40 * r, 0.35, math.pi - 0.35)
    ctx.set_line_width(max(0.8, 0.05 * r)); _c(ctx, shade(skin, 0.7)); ctx.stroke()
    _ell(ctx, cx + 0.30 * r, cy + 0.36 * r, 0.30 * r, 0.22 * r, mix(skin, (1, 0.6, 0.5), 0.22), outline=False)
    # râu cằm: chùm rõ, có viền, rủ xuống dưới cằm đôi
    _poly(ctx, [(cx + 0.18 * r, cy + 1.00 * r), (cx + 0.70 * r, cy + 0.96 * r),
                (cx + 0.58 * r, cy + 1.34 * r), (cx + 0.42 * r, cy + 1.56 * r), (cx + 0.28 * r, cy + 1.30 * r)],
          HAIR, lw=lw * 0.5)
    _seg(ctx, (cx + 0.40 * r, cy + 1.10 * r), (cx + 0.43 * r, cy + 1.42 * r), max(0.6, 0.03 * r),
         (0.32, 0.28, 0.25), outline=False)
    _helmet(ctx, cx, cy, r, k)
    # lông mày: hai đoạn ngắn trên từng mắt, nằm dưới vành mũ; đầu trong nâng lên khi lo lắng
    for dx in (0.12, 0.54):
        x0, x1 = cx + (dx - 0.17) * r, cx + (dx + 0.17) * r
        yb = cy - 0.33 * r
        y_in, y_out = yb + 0.35 * brow_in * r * 0.5, yb + 0.35 * brow_out * r * 0.5
        a, b = ((x0, y_out), (x1, y_in)) if dx < 0.3 else ((x0, y_in), (x1, y_out))
        _seg(ctx, a, b, max(1.6, 0.11 * r), HAIR, outline=False)
    for dx, dy in ((0.12, -0.12), (0.54, -0.11)):
        ex0, ey0 = cx + dx * r, cy + dy * r
        ew = 0.17 * r
        _ell(ctx, ex0, ey0, ew, 0.08 * r + 0.07 * r * eye, (0.97, 0.95, 0.90), lw=lw * 0.5)
        _circle(ctx, ex0 + 0.03 * r, ey0 + 0.01 * r, 0.085 * r, HAIR, outline=False)
        _circle(ctx, ex0 + 0.0 * r, ey0 - 0.035 * r, 0.035 * r, SPEC, outline=False)
        if expr in ("angry", "determined"):
            _seg(ctx, (ex0 - ew, ey0 - 0.10 * r), (ex0 + ew, ey0 - 0.02 * r), 0.07 * r, HAIR, outline=False)
        if expr in ("fear", "sad", "neutral"):   # bọng mắt: vẻ lo lắng
            ctx.arc(ex0, ey0 + 0.05 * r, 0.15 * r, 0.4, math.pi - 0.4)
            ctx.set_line_width(max(0.6, 0.03 * r)); _c(ctx, shade(skin, 0.68)); ctx.stroke()
    # mũi
    _poly(ctx, [(cx + 0.80 * r, cy - 0.05 * r), (cx + 1.08 * r, cy + 0.26 * r),
                (cx + 0.78 * r, cy + 0.30 * r)], shade(skin, 0.92), lw=lw * 0.7)
    # ria mép
    droop = max(0.0, -corner) * 0.14 * r
    ctx.set_line_cap(1)
    ctx.set_line_width(0.14 * r)
    _c(ctx, HAIR)
    ctx.move_to(cx + 0.48 * r, cy + 0.40 * r)
    ctx.curve_to(cx + 0.66 * r, cy + 0.34 * r, cx + 0.86 * r, cy + 0.34 * r, cx + 0.96 * r, cy + 0.42 * r + droop)
    ctx.stroke()
    _mouth(ctx, cx + 0.58 * r, cy + 0.64 * r, max(0.125 * r, 2.2), mouth, corner, expr == "shout")


# ---------------------------------------------------------------- toàn thân
def _arm(ctx, s0, a, col, skin, w=13):
    el = _pt(s0, a[0], 17)
    hn = _pt(el, a[0] + a[1], 15)
    _seg(ctx, s0, el, w, col)
    _seg(ctx, el, hn, w - 2, col)
    _circle(ctx, hn[0], hn[1], 4.2, skin, lw=1.2)
    return hn


def _full(ctx, k, anim, ph, ex, expr, mouth):
    p = _pose(anim, ph)
    cloth = hex2rgb(k["mau_ao"])
    armor = hex2rgb(k["mau_giap"])
    trim = hex2rgb(k["mau_vien"])
    skin = hex2rgb(k["mau_da"])
    sash = hex2rgb(k["mau_co"])
    pants = shade(cloth, 0.7)
    _ground_shadow(ctx, 16 if not p["rot"] else 34, 56 if not p["rot"] else 84, 0.34 if not p["rot"] else 0.26)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0.0, -54 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 38)
    hd = _pt(sh, 180 + lean, 19)
    # chân sau tối, chân trước sáng hơn
    for lg, col, hx in ((p["legB"], shade(pants, 0.8), -7.0), (p["legF"], pants, 7.0)):
        hp = (hip[0] + hx, hip[1] + 4)
        kn = _pt(hp, lg[0], 26)
        ft = _pt(kn, lg[0] - lg[1], 26)
        _seg(ctx, hp, kn, 16, col)
        _seg(ctx, kn, ft, 14, col)
        _poly(ctx, [(ft[0] - 4, ft[1] - 4), (ft[0] + 10, ft[1] - 3),
                    (ft[0] + 11, ft[1] + 3), (ft[0] - 4, ft[1] + 3)], BOOT, lw=1.2)
    shB = (sh[0] - 4, sh[1] + 3)
    shF = (sh[0] + 4, sh[1] + 3)
    _arm(ctx, shB, p["armB"], shade(cloth, 0.82), skin)
    # thân: vai rộng, bụng tròn nối hông
    belly = (hip[0] + 1, hip[1] - 13)
    _poly(ctx, [(sh[0] - 16, sh[1]), (sh[0] + 16, sh[1]), (hip[0] + 20, hip[1]), (hip[0] - 20, hip[1])], cloth)
    _ell(ctx, belly[0], belly[1], 23, 19, cloth)
    _ell(ctx, belly[0] - 9, belly[1] - 6, 6, 11, mix(cloth, (1, 1, 1), 0.20), outline=False)
    _ell(ctx, belly[0] + 14, belly[1] + 2, 8, 17, shade(cloth, 0.70), outline=False)
    _ell(ctx, (sh[0] + hip[0]) / 2 + 1, (sh[1] + hip[1]) / 2 - 4, 13, 16, armor, lw=1.5)
    _ell(ctx, (sh[0] + hip[0]) / 2 + 6, (sh[1] + hip[1]) / 2, 5, 13, shade(armor, 0.7), outline=False)
    _seg(ctx, (hip[0] - 18, hip[1] - 6), (hip[0] + 18, hip[1] - 6), 4, sash, outline=False)
    _seg(ctx, (hip[0] - 19, hip[1] - 2), (hip[0] + 20, hip[1] - 2), 4, trim)
    _seg(ctx, sh, hd, 9, skin)
    _head(ctx, hd[0], hd[1], 14.5, k, ex, mouth, expr, k.get("mu"))
    hF = _arm(ctx, shF, p["armF"], cloth, skin)
    _sword(ctx, hF, p["armF"][0] + p["armF"][1], trim)
    ctx.restore()


# ---------------------------------------------------------------- bán thân
def _bust(ctx, k, ph, ex, expr, mouth):
    cloth = hex2rgb(k["mau_ao"])
    armor = hex2rgb(k["mau_giap"])
    trim = hex2rgb(k["mau_vien"])
    skin = hex2rgb(k["mau_da"])
    sash = hex2rgb(k["mau_co"])
    b = 1.2 * math.sin(TAU * ph)
    nod = {"A": 1.4, "O": 1.0, "E": 0.7, "U": 0.5, "I": 0.3, "F": 0.3}.get(mouth, 0.0)
    # cổ ngắn mập nối liền vai (vẽ trước thân để vai che chân cổ)
    _poly(ctx, [(-12, -44 + b), (14, -44 + b), (15, -16 + b), (-13, -16 + b)], shade(skin, 0.85), lw=1.5)
    # thân béo: vai xuôi tròn, bụng phình, gọn trong ±56
    ctx.move_to(-54, 70 + b)
    ctx.curve_to(-56, 30 + b, -54, 0 + b, -44, -12 + b)
    ctx.curve_to(-34, -22 + b, -20, -26 + b, -8, -27 + b)
    ctx.line_to(12, -27 + b)
    ctx.curve_to(26, -26 + b, 40, -21 + b, 48, -10 + b)
    ctx.curve_to(56, 2 + b, 58, 34 + b, 55, 70 + b)
    ctx.close_path()
    _c(ctx, cloth); ctx.fill_preserve(); ctx.set_line_width(2.0); _c(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(30, -24 + b), (48, -10 + b), (56, 30 + b), (55, 70 + b), (34, 70 + b)], shade(cloth, 0.72), outline=False)
    _poly(ctx, [(-40, -14 + b), (-24, -22 + b), (-28, 40 + b), (-46, 40 + b)], mix(cloth, (1, 1, 1), 0.16), outline=False)
    # chỏm vai giáp
    _ell(ctx, -38, -10 + b, 15, 10, armor, lw=1.6)
    _ell(ctx, 42, -8 + b, 13, 9, shade(armor, 0.78), lw=1.6)
    # giáp ngực ôm bụng
    ctx.move_to(-30, -14 + b); ctx.line_to(32, -14 + b)
    ctx.curve_to(40, 8 + b, 38, 30 + b, 30, 42 + b)
    ctx.line_to(-28, 42 + b)
    ctx.curve_to(-36, 30 + b, -38, 8 + b, -30, -14 + b)
    ctx.close_path()
    _c(ctx, armor); ctx.fill_preserve(); ctx.set_line_width(1.8); _c(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (6, -10 + b), (5, 38 + b), 4, shade(armor, 0.7), outline=False)
    _ell(ctx, -16, 0 + b, 5, 9, mix(armor, SPEC, 0.35), outline=False)
    _ell(ctx, 22, 16 + b, 7, 16, shade(armor, 0.75), outline=False)
    # dải thắt lưng
    _seg(ctx, (-54, 50 + b), (55, 50 + b), 9, sash, outline=False)
    _seg(ctx, (-52, 61 + b), (54, 61 + b), 4, trim)
    # bóng cằm trên cổ áo
    _ell(ctx, 2, -26 + b, 16, 4.5, shade(skin, 0.6), outline=False)
    _head(ctx, 0, -52 + b + nod, 26, k, ex, mouth, expr, k.get("mu"))


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ NV119. kit: dict quân phục (thiếu trường thì dùng mặc định)."""
    k = dict(DEF_KIT)
    if kit:
        k.update(kit)
    ex = EXPR.get(expr, EXPR["neutral"])
    ph = ph % 1.0
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, k, ph, ex, expr, mouth)
    else:
        _full(ctx, k, anim if anim in ANIMS else "idle", ph, ex, expr, mouth)
    ctx.restore()
