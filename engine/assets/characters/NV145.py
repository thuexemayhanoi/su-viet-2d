# -*- coding: utf-8 -*-
"""NV145 – Lê Văn An, tướng Lam Sơn (1427).
Cưỡi ngựa trắng, mặc giáp lục, đội mũ đồng nón, cầm giáo có cờ "Lê".
Cutout 2D bằng cairo. Chỉ dùng math, cairo và engine.rig (hàm tiện ích)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV145", "ten": "Lê Văn An", "height": 1.0}

TAU = math.tau
SASH = hex2rgb("#28B463")            # màu đặc trưng nhân vật: dải lụa, tua giáo
DARK = (0.22, 0.06, 0.05)
TEETH = (0.96, 0.95, 0.90)
IRON = (0.74, 0.74, 0.77)
WOOD = (0.42, 0.28, 0.15)
HORSE = (0.93, 0.91, 0.87)

# brow_in, brow_out (theo R), độ mở mắt, mí sụp, khóe miệng (+ cười / - nhăn)
EXPR = {
    "neutral":    (0.00, 0.00, 1.00, 0.00, 0.00),
    "angry":      (0.13, -0.05, 0.85, 0.30, -0.45),
    "determined": (0.08, 0.00, 0.80, 0.18, -0.12),
    "sad":        (-0.14, 0.04, 0.90, 0.05, -0.55),
    "shout":      (-0.12, -0.10, 1.25, 0.00, -0.10),
    "smile":      (-0.02, -0.02, 0.70, 0.10, 0.65),
    "fear":       (-0.18, -0.12, 1.30, 0.00, -0.30),
}
# khẩu hình có mở: (rộng, cao) theo R
VISEME = {"A": (0.34, 0.30), "E": (0.30, 0.16), "O": (0.18, 0.20), "U": (0.12, 0.12)}


# ---------------------------------------------------------------- tiện ích
def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.8):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _tone(ctx, pts, base, cx, lw=2.0):
    """Mảng phẳng có bóng: nửa phải (phía tối, ánh sáng từ trái-trên) đổ tối hơn."""
    _path(ctx, pts)
    _c(ctx, base); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    ctx.rectangle(cx, -600, 600, 700); _c(ctx, shade(base, 0.74)); ctx.fill()
    ctx.restore()
    _path(ctx, pts)
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _shadow(ctx, x, y, rx):
    """Bóng đổ dưới chân (ellipse mờ)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, rx * 0.14); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28); ctx.fill()


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, col)
    _seg(ctx, e, h, 6, col)
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
    return h


# ---------------------------------------------------------------- mặt
def _face(ctx, cx, cy, R, expr, mouth, skin, boost=1.0):
    brow_in, brow_out, opn, lid, corner = EXPR.get(expr, EXPR["neutral"])
    lwf = max(0.8, R * 0.09)
    # tai
    _ell(ctx, cx - 0.92 * R, cy + 0.05 * R, 0.22 * R, 0.30 * R, shade(skin, 0.92), lw=lwf)
    # mặt tròn + bóng phải
    ctx.arc(cx, cy, R, 0, TAU); _c(ctx, skin); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    _ell(ctx, cx + 0.42 * R, cy, 0.7 * R, 1.15 * R, shade(skin, 0.78), outline=False)
    ctx.restore()
    ctx.arc(cx, cy, R, 0, TAU); ctx.set_line_width(lwf * 1.1); _c(ctx, OUTLINE); ctx.stroke()
    # râu quai nón và râu cằm (tướng trung niên)
    _poly(ctx, [(cx - 0.62 * R, cy + 0.05 * R), (cx - 0.2 * R, cy + 0.62 * R), (cx + 0.25 * R, cy + 0.88 * R),
                (cx + 0.66 * R, cy + 0.5 * R), (cx + 0.62 * R, cy + 0.22 * R), (cx + 0.3 * R, cy + 0.5 * R),
                (cx - 0.1 * R, cy + 0.5 * R)], (0.14, 0.10, 0.08), lw=lwf * 0.6)
    # mắt, mí, lông mày
    ey = cy - 0.1 * R
    for ex, dr in ((cx - 0.18 * R, 1), (cx + 0.48 * R, -1)):
        ry = 0.13 * R * opn
        _ell(ctx, ex, ey, 0.17 * R, ry, TEETH, outline=False)
        _circle(ctx, ex + 0.04 * R, ey + 0.01 * R, 0.09 * R, (0.07, 0.05, 0.04), outline=False)
        ly = ey - ry + 2 * lid * ry
        _poly(ctx, [(ex - 0.22 * R, ey - 0.3 * R), (ex + 0.22 * R, ey - 0.3 * R),
                    (ex + 0.22 * R, ly), (ex - 0.22 * R, ly)], skin, outline=False)
        _seg(ctx, (ex - 0.19 * R, ly), (ex + 0.19 * R, ly), lwf * 0.8, DARK, outline=False)
        bi = cy - 0.32 * R + brow_in * R
        bo = cy - 0.32 * R + brow_out * R
        _seg(ctx, (ex + dr * 0.2 * R, bi), (ex - dr * 0.22 * R, bo), lwf * 1.4, (0.12, 0.08, 0.05), outline=False)
    # mũi
    _seg(ctx, (cx + 0.5 * R, cy + 0.02 * R), (cx + 0.72 * R, cy + 0.24 * R), lwf, shade(skin, 0.7), outline=False)
    _seg(ctx, (cx + 0.72 * R, cy + 0.24 * R), (cx + 0.52 * R, cy + 0.3 * R), lwf * 0.8, shade(skin, 0.7), outline=False)
    # ria mép
    mx, my = cx + 0.35 * R, cy + 0.55 * R
    _seg(ctx, (mx - 0.26 * R, my - 0.16 * R), (mx + 0.3 * R, my - 0.16 * R), R * 0.12, (0.12, 0.08, 0.06), outline=False)
    _mouth(ctx, mx, my, R, mouth, corner, lwf, boost * opn if mouth in VISEME else 1.0, skin)


def _mouth(ctx, mx, my, R, mouth, corner, lwf, boost, skin):
    c = corner * 0.35 * R
    if mouth in VISEME:                       # nguyên âm mở: a ă â, e ê, o ô ơ, u ư
        w, h = VISEME[mouth]
        w *= R; h *= R * boost
        _ell(ctx, mx, my, w / 2, h / 2, DARK, lw=lwf * 0.6)
        if mouth in ("A", "E"):
            _poly(ctx, [(mx - w * 0.38, my - h * 0.5), (mx + w * 0.38, my - h * 0.5),
                        (mx + w * 0.38, my - h * 0.15), (mx - w * 0.38, my - h * 0.15)], TEETH, outline=False)
    elif mouth == "F":                        # môi dưới chạm răng trên: ph, v
        _poly(ctx, [(mx - 0.16 * R, my - 0.06 * R), (mx + 0.16 * R, my - 0.06 * R),
                    (mx + 0.16 * R, my + 0.02 * R), (mx - 0.16 * R, my + 0.02 * R)], TEETH, lw=lwf * 0.5)
        _poly(ctx, [(mx - 0.16 * R, my + 0.02 * R), (mx + 0.16 * R, my + 0.02 * R),
                    (mx + 0.12 * R, my + 0.12 * R), (mx - 0.12 * R, my + 0.12 * R)], mix(skin, DARK, 0.55), lw=lwf * 0.5)
    else:                                     # X (m b p), I (i y) và biểu cảm miệng khép
        w = 0.42 * R if mouth == "I" else 0.22 * R
        ctx.move_to(mx - w / 2, my - c)
        ctx.curve_to(mx - w / 4, my + 0.04 * R, mx + w / 4, my + 0.04 * R, mx + w / 2, my - c)
        ctx.set_line_cap(1); ctx.set_line_width(lwf * 1.2); _c(ctx, DARK); ctx.stroke()


def _head(ctx, cx, cy, R, expr, mouth, kit, skin, hat=True):
    """Đầu + râu + mũ đồng nón (kit mu = conical_bronze) + dải lụa."""
    metal = hex2rgb(kit.get("mau_giap", "#5D4037"))
    bronze = mix(metal, (0.85, 0.65, 0.25), 0.35)
    gold = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    cloth = hex2rgb(kit.get("mau_co", "#1B5E20"))
    lwf = max(0.8, R * 0.09)
    if hat:
        # dải lụa sau gáy bay theo gió
        sway = 0.12 * R * math.sin(TAU * 0.0)
        _seg(ctx, (cx - 0.95 * R, cy - 0.3 * R), (cx - 1.5 * R, cy + 0.2 * R), R * 0.22, SASH)
        _seg(ctx, (cx - 1.5 * R, cy + 0.2 * R), (cx - 1.35 * R + sway, cy + 0.95 * R), R * 0.22, SASH)
    _face(ctx, cx, cy, R, expr, mouth, skin)
    if hat:
        # nón: thân côn, vành, dải viền vàng
        _tone(ctx, [(cx - 1.05 * R, cy - 0.45 * R), (cx + 0.1 * R, cy - 1.85 * R), (cx + 1.1 * R, cy - 0.45 * R)],
              bronze, cx, lw=max(1.4, lwf := R * 0.12))
        _ell(ctx, cx, cy - 0.5 * R, 1.12 * R, 0.24 * R, bronze, lw=lwf)
        _seg(ctx, (cx - 1.0 * R, cy - 0.5 * R), (cx + 1.0 * R, cy - 0.5 * R), R * 0.08, gold, outline=False)
        _seg(ctx, (cx + 0.1 * R, cy - 1.8 * R), (cx + 0.1 * R, cy - 1.95 * R), R * 0.1, gold)


# ---------------------------------------------------------------- giáp & áo
def _torso(ctx, hip, sh, cloth, armor, gold):
    """Áo lục + giáp lục (ô vảy ngang) + váy áo viền vàng."""
    tor = [(hip[0] - 12, hip[1]), (hip[0] + 12, hip[1]), (sh[0] + 11, sh[1]), (sh[0] - 11, sh[1])]
    _tone(ctx, tor, cloth, hip[0])
    armor_pts = [(hip[0] - 11, hip[1] - 4), (hip[0] + 11, hip[1] - 4), (sh[0] + 10, sh[1] + 4), (sh[0] - 10, sh[1] + 4)]
    _tone(ctx, armor_pts, armor, hip[0], lw=1.5)
    for i in range(1, 5):                 # hàng ô vảy giáp lục
        t = i / 5
        y = mix((0, hip[1] - 4), (0, sh[1] + 4), t)[1]
        _seg(ctx, (hip[0] - 11 + 0.6 * i, y), (hip[0] + 11 - 0.6 * i, y), 1.0, shade(armor, 0.6), outline=False)
        for k in range(-2, 3):
            xx = hip[0] + k * 5 + (2.5 if i % 2 else 0)
            _seg(ctx, (xx, y), (xx, y + 4), 0.8, shade(armor, 0.55), outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)],
          shade(cloth, 0.92), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, gold, outline=False)


# ---------------------------------------------------------------- giáo
def _spear(ctx, hand, ang, kit, ph):
    """Giáo: cán gỗ, mũi sắt, tua lụa xanh, cờ 'Lê' (kit chu_tren_co)."""
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    butt = _pt(hand, ang + 180, 40)
    tip = _pt(hand, ang, 102)
    base = _pt(hand, ang, 84)
    _seg(ctx, butt, base, 3.2, WOOD)
    _poly(ctx, [tip, (base[0] + n[0] * 5, base[1] + n[1] * 5), (base[0] - n[0] * 5, base[1] - n[1] * 5)], IRON, lw=1.2)
    b2 = _pt(hand, ang, 80)
    _seg(ctx, b2, (b2[0] + n[0] * 9, b2[1] + n[1] * 9), 4, SASH)
    # cờ đuôi nheo
    s = _pt(hand, ang, 62)
    w = 2.5 * math.sin(TAU * ph)
    cf = hex2rgb(kit.get("mau_co", "#1B5E20"))
    p1 = (s[0] + n[0] * 22, s[1] + n[1] * 22)
    p2 = (p1[0] - d[0] * 16 + w * n[0], p1[1] - d[1] * 16 + w * n[1])
    p3 = (s[0] - d[0] * 16, s[1] - d[1] * 16)
    _poly(ctx, [s, p1, p2, p3], cf, lw=1.2)
    txt = kit.get("chu_tren_co") or ""
    if txt:
        ctx.select_font_face("Noto Serif CJK SC", 0, 1)
        ctx.set_font_size(8)
        ctx.move_to(s[0] + n[0] * 10 - 4, s[1] + n[1] * 10 + 3)
        _c(ctx, hex2rgb(kit.get("mau_vien", "#FFD54F")))
        ctx.show_text(txt)


# ---------------------------------------------------------------- ngựa trắng
def _horse(ctx, kit, ph, anim):
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    amp = 34 if run else (14 if anim == "walk" else 0)
    bob = (5 if run else 1.5) * abs(s)
    dark = shade(HORSE, 0.74)
    for x, off in ((-52, 0.5), (46, 0.25)):        # chân xa
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -72 - bob); k = _pt(top, a, 34); f = _pt(k, a * 0.4, 30)
        _seg(ctx, top, k, 9, dark); _seg(ctx, k, f, 6, dark)
    _seg(ctx, (-68, -100 - bob), (-96, -88 - bob + 6 * s), 6, (0.85, 0.83, 0.80))   # đuôi
    _ell(ctx, 0, -92 - bob, 70, 30, HORSE)                                           # thân
    _tone(ctx, [(40, -105 - bob), (62, -150 - bob), (78, -146 - bob), (62, -100 - bob)], HORSE, 60, lw=2)
    _tone(ctx, [(62, -152 - bob), (98, -136 - bob), (94, -122 - bob), (64, -128 - bob)], HORSE, 80, lw=2)
    _circle(ctx, 80, -137 - bob, 2, (0, 0, 0), outline=False)
    _seg(ctx, (60, -150 - bob), (36, -104 - bob), 6, (0.4, 0.36, 0.32), outline=False)  # bờm
    for x, off in ((-38, 0.0), (52, 0.5)):         # chân gần
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -70 - bob); k = _pt(top, a, 36); f = _pt(k, a * 0.4, 34)
        _seg(ctx, top, k, 10, HORSE); _seg(ctx, k, f, 7, HORSE)
    _poly(ctx, [(-30, -118 - bob), (26, -118 - bob), (22, -98 - bob), (-26, -98 - bob)], hex2rgb(kit.get("mau_co", "#1B5E20")))
    _seg(ctx, (-30, -99 - bob), (22, -99 - bob), 3, hex2rgb(kit.get("mau_vien", "#FFD54F")), outline=False)


# ---------------------------------------------------------------- nhân vật toàn thân
def _figure(ctx, kit, anim, ph, expr, mouth, mounted):
    atk = "thrust" if anim == "attack" else "idle"
    p = pose(anim, ph, atk)
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    gold = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    pants = shade(cloth, 0.6)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    base_y = -112 if mounted else -50
    hip = (0, base_y - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 - lean, 30)
    head = _pt(sh, 180 - lean, 12)
    # tay xa (sau thân)
    hB = _arm(ctx, sh, p["armB"], shade(cloth, 0.8), skin)
    # chân xa
    _seg(ctx, hip, (hip[0] + 16, hip[1] + 18), 9, shade(pants, 0.85))
    _seg(ctx, (hip[0] + 16, hip[1] + 18), (hip[0] + 13, hip[1] + 42), 8, shade(pants, 0.85))
    if mounted:
        # chân gần (ôm yên)
        _seg(ctx, hip, (hip[0] + 20, hip[1] + 20), 9, pants)
        _seg(ctx, (hip[0] + 20, hip[1] + 20), (hip[0] + 17, hip[1] + 44), 8, pants)
    else:
        _seg(ctx, hip, (hip[0] - 14, hip[1] + 30), 9, pants)
        _seg(ctx, (hip[0] - 14, hip[1] + 30), (hip[0] - 12, hip[1] + 54), 8, pants)
    _torso(ctx, hip, sh, cloth, armor, gold)
    _head(ctx, head[0], head[1], 9.5, expr, mouth, kit, skin)
    # tay gần + giáo
    hF = _arm(ctx, sh, p["armF"], cloth, skin)
    if anim == "attack":
        spear_ang = p["armF"][0] + p["armF"][1] * 0.3
    else:
        spear_ang = 180 - 6 * math.sin(TAU * ph)
    _spear(ctx, hF, spear_ang, kit, ph)
    ctx.restore()


# ---------------------------------------------------------------- bán thân cảnh thoại
def _bust(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    gold = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    s = math.sin(TAU * ph)
    bob = 1.5 * s if anim == "idle" else 0
    # vai và thân áo (cắt ở đáy khung)
    torso = [(-62, 70), (-62, -6 + bob), (-40, -18 + bob), (0, -22 + bob), (40, -18 + bob), (62, -6 + bob), (62, 70)]
    _tone(ctx, torso, cloth, 0, lw=2.5)
    _tone(ctx, [(-50, -10 + bob), (50, -10 + bob), (48, 22), (-48, 22)], armor, 0, lw=2)
    for i in range(1, 5):
        y = -10 + bob + i * 8
        _seg(ctx, (-48, y), (48, y), 1.4, shade(armor, 0.6), outline=False)
        for k in range(-4, 5):
            xx = k * 10 + (5 if i % 2 else 0)
            _seg(ctx, (xx, y), (xx, y + 7), 1.1, shade(armor, 0.55), outline=False)
    _seg(ctx, (-62, 56), (62, 56), 4, gold, outline=False)
    # cổ
    _poly(ctx, [(-14, -26 + bob), (14, -26 + bob), (14, -8 + bob), (-14, -8 + bob)], shade(skin, 0.85), lw=2)
    # tay nắm tay (chỉ hiện khi quát/quyết)
    if expr in ("shout", "determined", "angry"):
        h = _pt((48, -4 + bob), 60 - 20 * s, 60)
        _seg(ctx, (48, -4 + bob), h, 14, cloth)
        _circle(ctx, h[0], h[1], 9, skin)
    _head(ctx, 0, -55 + bob, 30, expr, mouth, kit, skin)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, anim, ph, expr, mouth)
    else:
        mounted = anim not in ("die", "dead")
        if anim == "dead":
            _shadow(ctx, 40, 0, 70)
            _figure(ctx, kit, "dead", 0.0, expr, mouth, False)
        else:
            _shadow(ctx, 0, 0, 80 if mounted else 30)
            if mounted:
                off = 150 * ph if anim == "die" else 0
                ctx.save(); ctx.translate(off, 0)
                if anim == "die":
                    ctx.set_source_rgba(0, 0, 0, 1)
                _horse(ctx, kit, ph, anim)
                ctx.restore()
                _figure(ctx, kit, anim, ph, expr, mouth, True)
            else:
                _figure(ctx, kit, anim, ph, expr, mouth, False)
    ctx.restore()
