# -*- coding: utf-8 -*-
"""NV031 - Lý Phật Tử, tướng họ Lý (Vạn Xuân, thế kỷ 6). Cưỡi ngựa, cầm kiếm.
Phong cách cutout: nét viền nâu sẫm, mảng màu phẳng, bóng đổ từ nguồn sáng trên-trái.
Gốc tọa độ view="full": điểm chạm đất. view="bust": giữa ngực."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV031", "ten": "Lý Phật Tử", "height": 1.0}

TAU = math.tau
ACCENT = hex2rgb("#943126")          # áo choàng, dải lưng
IRON = (0.78, 0.78, 0.80)
SKIN_DARK = (0.45, 0.28, 0.16)
INK = (0.18, 0.08, 0.05)
LIGHT = (-0.16, -0.18)               # nguồn sáng trên-trái: vùng sáng lệch lên-trái

# expr -> (độ cao lông mày, độ nghiêng [+ = đầu trong xuống], độ mở mắt, độ cong khóe miệng [+ = xuống])
EXPR = {
    "neutral":    (-4.2, 0.0, 1.00, 0.0),
    "angry":      (-4.8, 1.6, 0.70, 0.9),
    "determined": (-4.1, 0.7, 0.85, 0.2),
    "sad":        (-4.3, -1.2, 0.80, 1.3),
    "shout":      (-5.0, 0.9, 1.30, 0.2),
    "smile":      (-4.5, -0.3, 0.45, -1.2),
    "fear":       (-5.2, -1.4, 1.45, 0.4),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell_path(ctx, cx, cy, rx, ry):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _ell(ctx, cx, cy, rx, ry, rgb, dark=None, lw=2.0, outline=True):
    """Elip: nền tối (dark) phủ toàn bộ, vùng sáng (rgb) lệch về nguồn sáng trên-trái.
    Phần tối còn lại tự tạo thành lưỡi liềm ở dưới-phải, khớp một nguồn sáng duy nhất."""
    if dark is not None:
        _ell_path(ctx, cx, cy, rx, ry); _c(ctx, dark); ctx.fill()
        k = 0.82
        _ell_path(ctx, cx + LIGHT[0] * rx, cy + LIGHT[1] * ry, rx * k, ry * k)
        _c(ctx, rgb); ctx.fill()
    else:
        _ell_path(ctx, cx, cy, rx, ry); _c(ctx, rgb); ctx.fill()
    if outline:
        _ell_path(ctx, cx, cy, rx, ry)
        ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _ground_shadow(ctx, x, w):
    _ell(ctx, x, 0, w, w * 0.08, (0.12, 0.09, 0.06), outline=False)


# ---------------------------------------------------------------- đầu & mặt
def _helmet(ctx):
    """Mũ đồng chóp + dải vàng, trong hệ đơn vị đầu (r ≈ 10)."""
    bronze = mix(hex2rgb("#795548"), (0.8, 0.6, 0.2), 0.45)
    gold = hex2rgb("#FFD54F")
    _circle(ctx, -4.5, -8.5, 4.2, (0.08, 0.06, 0.05), outline=False)          # búi tóc
    _poly(ctx, [(-10.5, -6.5), (10.5, -6.5), (0.5, -23.5)], bronze, lw=1.6)
    _poly(ctx, [(0.5, -23.5), (10.5, -6.5), (2.0, -6.5)], shade(bronze, 0.7), outline=False)
    _seg(ctx, (-11.5, -6.5), (11.5, -6.5), 2.0, gold, outline=False)
    _seg(ctx, (-6.5, -13.0), (5.5, -13.0), 1.2, gold, outline=False)


def _brow(ctx, x0, y0, x1, y1, w):
    _seg(ctx, (x0, y0), (x1, y1), w, INK, outline=False)


def _features(ctx, expr, mouth):
    brow_y, tilt, eye_o, curve = EXPR.get(expr, EXPR["neutral"])
    # mũi
    _seg(ctx, (5.6, -1.2), (6.8, 2.1), 0.7, SKIN_DARK, outline=False)
    _seg(ctx, (6.8, 2.1), (5.2, 2.6), 0.6, SKIN_DARK, outline=False)
    # mắt gần (lớn) và mắt xa (nhỏ hơn)
    for ex, ey, er in ((3.4, -1.3, 1.25), (0.2, -1.1, 0.9)):
        o = max(0.25, eye_o if er > 1 else eye_o * 0.95)
        ctx.save(); ctx.translate(ex, ey); ctx.scale(1.0, o)
        ctx.arc(0, 0, er, 0, TAU); ctx.restore(); _c(ctx, (0.96, 0.94, 0.90)); ctx.fill()
        ctx.save(); ctx.translate(ex + 0.3, ey + 0.05); ctx.scale(1.0, o)
        ctx.arc(0, 0, er * 0.55, 0, TAU); ctx.restore(); _c(ctx, INK); ctx.fill()
        if expr == "smile":
            _seg(ctx, (ex - 1.3, ey - 0.6), (ex + 1.3, ey - 1.1), 0.5, INK, outline=False)
    # lông mày gần (đầu trong ở x lớn) và xa
    _brow(ctx, 2.0, brow_y - tilt, 5.0, brow_y + tilt, 0.7)
    _brow(ctx, -0.6, brow_y - tilt * 0.6, 1.6, brow_y + tilt * 0.6, 0.5)
    if expr in ("smile", "angry"):
        _ell(ctx, 4.5, 2.6, 1.8, 1.0, mix(hex2rgb("#C68E5A"), (0.9, 0.35, 0.3), 0.35), lw=0, outline=False)
    _mouth(ctx, mouth, curve, expr)


def _mouth(ctx, mo, curve, expr):
    cx, cy, w = 4.8, 5.0, 2.4
    dark = (0.28, 0.08, 0.06)
    lip = mix(hex2rgb("#A0522D"), (0.6, 0.2, 0.15), 0.4)
    big = 1.3 if expr in ("shout", "fear") else 1.0
    if mo == "X":      # ngậm môi: m, b, p
        ctx.move_to(cx - w, cy + curve * 0.8)
        ctx.curve_to(cx - w / 2, cy - 0.2, cx + w / 2, cy - 0.2, cx + w, cy + curve * 0.8)
        ctx.set_line_width(0.8); _c(ctx, dark); ctx.stroke()
    elif mo == "A":    # a, ă, â: há rộng
        _ell(ctx, cx, cy + 0.2, 2.0, 3.0 * big, dark, lw=0.7)
        _ell(ctx, cx + 0.2, cy + 1.8, 1.1, 0.8, (0.75, 0.35, 0.35), lw=0, outline=False)
    elif mo == "E":    # e, ê: mở ngang vừa
        _ell(ctx, cx, cy, 2.8, 1.7 * big, dark, lw=0.7)
    elif mo == "I":    # i, y: khe ngang, môi kéo rộng
        _ell(ctx, cx, cy, 3.0, 0.7 * big, dark, lw=0.6)
    elif mo == "O":    # o, ô, ơ: tròn
        _ell(ctx, cx, cy, 1.7, 2.1 * big, dark, lw=0.8)
    elif mo == "U":    # u, ư: môi chu nhô ra
        _ell(ctx, cx + 0.6, cy, 2.2, 2.2 * big, lip, lw=0.9)
        _ell(ctx, cx + 0.7, cy, 1.0, 0.8, dark, lw=0.4)
    elif mo == "F":    # ph, v: răng trên chạm môi dưới
        _ell(ctx, cx, cy + 0.6, 2.2, 1.1 * big, lip, lw=0.7)
        _seg(ctx, (cx - 1.9, cy - 0.7), (cx + 1.9, cy - 0.7), 1.2, (0.96, 0.94, 0.88), outline=False)
        _seg(ctx, (cx - 1.9, cy - 0.2), (cx + 1.9, cy - 0.2), 0.5, dark, outline=False)


def _head(ctx, cx, cy, s, expr, mouth, skin):
    """Đầu + mặt + mũ, trong hệ đơn vị đầu (r = 10), scale s."""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    _ell(ctx, 0, 0, 10, 10, skin, dark=shade(skin, 0.72), lw=2.0 / s)
    _ell(ctx, -1.2, 0.8, 1.6, 2.0, shade(skin, 0.88), lw=0.6, outline=False)   # tai
    _features(ctx, expr, mouth)
    _helmet(ctx)
    ctx.restore()


# ---------------------------------------------------------------- kiếm
def _sword(ctx, hand, ang, kit):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 58, hand[1] + d[1] * 58)
    gold = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    _seg(ctx, (hand[0] - d[0] * 8, hand[1] - d[1] * 8), (hand[0] + d[0] * 6, hand[1] + d[1] * 6), 3.0, (0.25, 0.14, 0.08))
    g = (hand[0] + d[0] * 6, hand[1] + d[1] * 6)
    _seg(ctx, (g[0] + n[0] * 6, g[1] + n[1] * 6), (g[0] - n[0] * 6, g[1] - n[1] * 6), 2.2, gold)
    _seg(ctx, g, tip, 2.6, IRON)
    _seg(ctx, (g[0] + d[0] * 2, g[1] + d[1] * 2), (tip[0] - d[0] * 2, tip[1] - d[1] * 2), 0.6,
         (0.92, 0.92, 0.95), outline=False)


# ---------------------------------------------------------------- ngựa
def _horse(ctx, kit, anim, ph):
    coat = (0.45, 0.27, 0.15)
    dark = shade(coat, 0.7)
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (5 if run else 2) * abs(s)
    amp = 32 if run else 16

    def legs(xs, col, offs):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -70 - bob); k = _pt(top, a, 36); f = _pt(k, a - (28 if a > 0 else 5), 34)
            _seg(ctx, top, k, 9, col); _seg(ctx, k, f, 6, col)
            _poly(ctx, [(f[0] - 4, f[1] - 2), (f[0] + 6, f[1] - 2), (f[0] + 6, f[1] + 3), (f[0] - 4, f[1] + 3)],
                  (0.12, 0.09, 0.07), lw=0.8)

    legs((-48, 40), dark, (0.5, 0.0))
    ctx.move_to(-70, -92 - bob); ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7); _c(ctx, (0.12, 0.08, 0.05)); ctx.stroke()
    _ell(ctx, -5, -88 - bob, 68, 31, coat, dark=shade(coat, 0.7))
    nod = 4 * s if run else 0
    _poly(ctx, [(40, -100 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], coat)
    _poly(ctx, [(60, -146 - bob + nod), (96, -126 - bob + nod), (94, -113 - bob + nod), (66, -124 - bob + nod)], coat)
    _seg(ctx, (60, -144 - bob + nod), (36, -102 - bob), 6, (0.1, 0.07, 0.05), outline=False)   # bờm
    _circle(ctx, 84, -131 - bob + nod, 1.8, (0.05, 0.03, 0.02), outline=False)
    legs((-38, 50), coat, (0.0, 0.5))
    # yên và thảm yên
    _poly(ctx, [(-30, -110 - bob), (22, -110 - bob), (18, -94 - bob), (-26, -94 - bob)],
          hex2rgb(kit.get("mau_co", "#B71C1C")))
    _seg(ctx, (-30, -96 - bob), (22, -96 - bob), 3, hex2rgb(kit.get("mau_vien", "#FFD54F")), outline=False)


# ---------------------------------------------------------------- người
def _torso(ctx, kit, hip, lean):
    cloth = hex2rgb(kit.get("mau_ao", "#A1371B"))
    armor = hex2rgb(kit.get("mau_giap", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    sh = _pt(hip, 180 + lean, 30)
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    _seg(ctx, mix(vest[0], vest[3], 0.5), mix(vest[1], vest[2], 0.5), 1, shade(armor, 0.65), outline=False)
    _poly(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hip[0] + 16, hip[1] + 16),
               (hip[0] - 16, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), 3, trim, outline=False)   # dải lưng
    return sh


def _limb(ctx, a0, a1, root, col, skin):
    e = _pt(root, a0, 15); h = _pt(e, a0 + a1, 15)
    _seg(ctx, root, e, 7, col); _seg(ctx, e, h, 6, col)
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
    return h, a0 + a1


def _rider_legs(ctx, hip, col):
    """Đùi vắt ngang yên, cẳng chân rủ bên hông ngựa."""
    k = (hip[0] + 18, hip[1] + 8)
    f = (k[0] + 3, k[1] + 30)
    _seg(ctx, hip, k, 10, col); _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 8, f[1] - 2), (f[0] + 8, f[1] + 3), (f[0] - 4, f[1] + 3)],
          (0.15, 0.10, 0.07), lw=1)


def _rider(ctx, kit, anim, ph, expr, mouth):
    """Người cưỡi ngựa; hông ngồi trên yên, trong hệ ngựa."""
    cloth = hex2rgb(kit.get("mau_ao", "#A1371B"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = shade(cloth, 0.6)
    p = pose(anim if anim in ("idle", "attack") else "idle", ph, "slash")
    bob = 2 * abs(math.sin(TAU * ph)) if anim in ("run", "walk") else 0.5 * math.sin(TAU * ph)
    hip = (-6, -114 - bob)
    lean = p["lean"]
    hB, aB = _limb(ctx, p["armB"][0], p["armB"][1], _pt(hip, 180 + lean, 30), shade(cloth, 0.8), skin)
    _sword(ctx, hB, aB, kit)
    _rider_legs(ctx, hip, shade(pants, 0.85))
    sh = _torso(ctx, kit, hip, lean)
    head = _pt(sh, 180 + lean, 12)
    _head(ctx, head[0], head[1], 1.25, expr, mouth, skin)
    _limb(ctx, 60, 30, sh, cloth, skin)   # tay cầm cương
    _rider_legs_front(ctx, hip, pants)


def _rider_legs_front(ctx, hip, col):
    # đùi gần: nét viền phủ lên thân ngựa để tạo chiều sâu
    k = (hip[0] + 22, hip[1] + 10)
    f = (k[0] + 2, k[1] + 28)
    _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 7, col)


def _bust_body(ctx, kit, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#A1371B"))
    armor = hex2rgb(kit.get("mau_giap", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    _poly(ctx, [(-8, -30), (8, -30), (8, -44), (-8, -44)], shade(skin, 0.85), lw=1.5)     # cổ
    _poly(ctx, [(-36, 2), (-30, -26), (-14, -36), (14, -36), (30, -26), (36, 2)], cloth, lw=2.5)
    _poly(ctx, [(-24, 0), (-22, -28), (22, -28), (24, 0)], armor, lw=2)
    for i in range(3):
        _seg(ctx, (-20, -22 + i * 8), (20, -22 + i * 8), 1.1, shade(armor, 0.65), outline=False)
    _poly(ctx, [(-8, -36), (8, -36), (0, -26)], shade(cloth, 0.8), outline=False)   # cổ áo
    _poly(ctx, [(-40, -20), (-32, -34), (-26, -38), (-30, 2), (-44, 4)], ACCENT, lw=2)   # áo choàng
    _seg(ctx, (-22, -36), (-30, -32), 0.8, trim, outline=False)
    _head(ctx, 0, -62, 2.8, expr, mouth, skin)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Lý Phật Tử. view full: toàn thân cưỡi ngựa; view bust: cận cảnh nửa người."""
    ctx.save()
    if view == "bust":
        _bust_body(ctx, kit, expr, mouth)
    else:
        _ground_shadow(ctx, 0, 95)
        _horse(ctx, kit, anim, ph)
        _rider(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
