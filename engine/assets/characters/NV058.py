# -*- coding: utf-8 -*-
"""NV058 - Trinh sát Bạch Đằng (938). Hoạt hình cắt giấy 2D, vẽ bằng cairo.

Trang phục: áo ngắn tông lam (kit K10), nón đồng, khiên mây, dao.
Gốc view="full": điểm chạm đất; view="bust": gốc giữa ngực, đầu cao ~60 đơn vị.
"""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        pose, _helmet, _weapon, _shield, UNIT_TYPES)

META = {"id": "NV058", "ten": "Trinh sát Bạch Đằng", "height": 1.0}

TAU = math.tau
R = 9.5                      # bán kính đầu (đơn vị toàn thân)
INK = (0.12, 0.07, 0.05)
LIP = (0.50, 0.20, 0.17)
BUST_K = 3.1                 # đầu cận cảnh: 9.5 * 3.1 ≈ 29.5 -> cao ~60


# ---------------------------------------------------------------- tiện ích nội bộ
def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _ell(ctx, x, y, rx, ry, rgb, outline=None):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if outline is None:
        ctx.fill()
    else:
        ctx.fill_preserve()
        ctx.set_line_width(0.6)
        _c(ctx, outline)
        ctx.stroke()


def _light(ctx, cx, cy, r, amt=0.20):
    """Ánh sáng trên-trái: nửa phải của khối tròn chìm vào bóng."""
    ctx.save()
    ctx.arc(cx, cy, r, 0, TAU)
    ctx.clip()
    ctx.rectangle(cx + r * 0.10, cy - r, r * 2, r * 2)
    _c(ctx, (0.12, 0.05, 0.02), amt)
    ctx.fill()
    ctx.restore()


def _ground(ctx):
    """Bóng đổ dưới chân."""
    ctx.save()
    ctx.translate(0, 1)
    ctx.scale(42, 6)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, (0, 0, 0), 0.22)
    ctx.fill()


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, col)
    _seg(ctx, e, h, 6, col)
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1.0)
    return h, a[0] + a[1]


def _leg(ctx, hip, lg, col):
    k = _pt(hip, lg[0], 25)
    f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 9, col)
    _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
          (0.15, 0.10, 0.07), lw=1.0)


# ---------------------------------------------------------------- khuôn mặt
# Toạ độ cục bộ đơn vị R; mặt hướng sang phải, tâm đầu = (0,0).
BROW = {  # (y đầu trong, y đầu ngoài, độ dày)
    "neutral": (-0.7, -0.8, 1.0), "angry": (-0.2, -1.6, 1.5),
    "determined": (-0.8, -0.9, 1.6), "sad": (-1.6, -0.4, 1.0),
    "shout": (-1.6, -1.6, 1.1), "smile": (-1.1, -1.1, 1.0),
    "fear": (-1.9, -1.4, 1.0),
}


def _eye(ctx, ex, ey, r, expr, big=False):
    rr = r * (0.9 if big else 1.0)
    _ell(ctx, ex, ey, rr, rr * 1.05, INK)
    _ell(ctx, ex + 0.35 * rr, ey - 0.35 * rr, 0.35, 0.35, (0.96, 0.95, 0.90))
    ctx.set_line_width(0.9)
    _c(ctx, INK)
    if expr == "angry":
        ctx.move_to(ex - 1.5, ey - 1.0); ctx.line_to(ex + 1.5, ey - 0.3)
    elif expr == "sad":
        ctx.move_to(ex - 1.5, ey - 0.2); ctx.line_to(ex + 1.5, ey - 0.9)
    elif expr == "determined":
        ctx.move_to(ex - 1.5, ey - 0.9); ctx.line_to(ex + 1.5, ey - 0.9)
    else:
        return
    ctx.stroke()


def _mouth(ctx, shape, expr):
    cx, cy = 5.0, 6.2
    lift = {"smile": -0.7, "sad": 0.7, "angry": 0.3, "fear": 0.2}.get(expr, 0.0)
    if shape == "X" and expr == "shout":
        shape = "A"
    if shape == "X":                       # ngậm: m, b, p
        ctx.move_to(cx - 2.1, cy + lift)
        ctx.curve_to(cx - 0.8, cy + lift + 0.9, cx + 0.8, cy + lift + 0.9, cx + 2.1, cy + lift)
        ctx.set_line_width(1.3); _c(ctx, LIP); ctx.stroke()
        ctx.move_to(cx - 1.0, cy + lift + 1.5)
        ctx.curve_to(cx, cy + lift + 1.9, cx + 0.8, cy + lift + 1.9, cx + 1.4, cy + lift + 1.5)
        ctx.set_line_width(0.5); _c(ctx, mix(LIP, (1, 1, 1), 0.25)); ctx.stroke()
    elif shape == "A":                     # a, ă, â: há to
        _ell(ctx, cx + 0.2, cy + 0.5, 1.9, 2.4, LIP, OUTLINE)
        _ell(ctx, cx + 0.3, cy + 0.6, 1.3, 1.9, (0.22, 0.06, 0.05))
    elif shape == "E":                     # e, ê: há vừa, bẹt
        _ell(ctx, cx, cy + 0.2, 2.5, 1.4, LIP, OUTLINE)
        _ell(ctx, cx, cy + 0.2, 1.8, 0.9, (0.22, 0.06, 0.05))
    elif shape == "I":                     # i, y: khe hẹp, môi kéo ngang
        ctx.move_to(cx - 2.4, cy + lift * 0.5 - 0.4)
        ctx.line_to(cx + 2.4, cy - 0.2 + lift * 0.5 - 0.6)
        ctx.set_line_width(1.5); _c(ctx, INK); ctx.stroke()
    elif shape == "O":                     # o, ô, ơ: tròn
        _ell(ctx, cx - 0.2, cy + 0.4, 1.5, 1.6, LIP, OUTLINE)
        _ell(ctx, cx - 0.2, cy + 0.4, 0.9, 1.0, (0.22, 0.06, 0.05))
    elif shape == "U":                     # u, ư: chu môi nhô ra
        _ell(ctx, cx + 0.8, cy + 0.4, 1.3, 1.2, LIP, OUTLINE)
        _ell(ctx, cx + 0.8, cy + 0.4, 0.6, 0.5, INK)
    elif shape == "F":                     # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(cx - 1.8, cy - 0.6), (cx + 1.9, cy - 0.6), (cx + 1.9, cy + 0.2), (cx - 1.8, cy + 0.2)],
              (0.96, 0.95, 0.90), outline=False)
        _ell(ctx, cx + 0.1, cy + 0.9, 1.9, 0.9, LIP, OUTLINE)


def _face(ctx, hx, hy, k, skin, expr, mouth):
    """Vẽ đầu + mặt tại (hx,hy), tỉ lệ k so với đơn vị R."""
    ctx.save()
    ctx.translate(hx, hy)
    ctx.scale(k, k)
    lw = 2.0 / k
    _circle(ctx, 0, 0, R, skin, lw=lw)
    # tai và tóc mai
    _circle(ctx, -1.3, 1.9, 1.7, shade(skin, 0.88), lw=1.0 / k)
    _seg(ctx, (-7.6, -2.0), (-7.9, 3.4), 2.2, (0.08, 0.06, 0.05), outline=False)
    _light(ctx, 0, 0, R, 0.20)                 # bóng bên phải
    # mắt (mắt xa nhỏ hơn)
    big = expr in ("fear", "shout")
    base_r = 1.5 if expr == "fear" else 1.1
    _eye(ctx, 3.2, 1.2, base_r, expr, big)
    _eye(ctx, -0.6, 1.4, base_r * 0.9, expr, False)
    # lông mày
    iy, oy, th = BROW.get(expr, BROW["neutral"])
    ctx.set_line_cap(1)
    for ex, sc in ((3.2, 1.0), (-0.6, 0.85)):
        ctx.move_to(ex + 1.8, iy); ctx.line_to(ex - 1.8, oy)
        ctx.set_line_width(th * sc); _c(ctx, INK); ctx.stroke()
    # mũi
    _seg(ctx, (6.3, 1.8), (7.1, 4.0), 0.9, shade(skin, 0.72), outline=False)
    # má ửng nhẹ khi cười
    if expr == "smile":
        _ell(ctx, 3.8, 4.6, 1.3, 0.8, mix(skin, (0.85, 0.35, 0.25), 0.35))
    _mouth(ctx, mouth, expr)
    ctx.restore()


# ---------------------------------------------------------------- toàn thân
def _draw_full(ctx, kit, anim, ph, expr, mouth, cloth, pants, trim, skin, sash, armor):
    wpn, has_shield, atk = UNIT_TYPES["sword_shield"]
    p = pose(anim, ph, atk)
    _ground(ctx)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    # tay xa + dao (sau thân)
    hB, aB = _arm(ctx, sh, p["armB"], shade(cloth, 0.78), skin)
    _weapon(ctx, wpn, hB, aB, kit, p["flash"], ph)
    _leg(ctx, hip, p["legB"], shade(pants, 0.85))

    # áo ngắn tối màu
    tun = [(sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (sh[0] + 9 * n[0], sh[1] + 9 * n[1]),
           (hip[0] + 13, hip[1] + 12), (hip[0] - 13, hip[1] + 12)]
    _poly(ctx, tun, cloth)
    ctx.save(); _path(ctx, tun); ctx.clip()
    ctx.rectangle(hip[0] + 2, sh[1] - 40, 60, 120)
    _c(ctx, (0.08, 0.04, 0.02), 0.22); ctx.fill()
    ctx.restore()
    _seg(ctx, (hip[0] - 8, hip[1] + 4), (sh[0] - 6, sh[1] + 6), 2, mix(cloth, (1, 1, 1), 0.18), outline=False)
    _seg(ctx, (sh[0] - 9 * n[0], sh[1] - 9 * n[1] + 1), (sh[0] + 9 * n[0], sh[1] + 9 * n[1] + 1),
         1.6, trim, outline=False)                                   # viền cổ
    _seg(ctx, (hip[0] - 13, hip[1] + 1), (hip[0] + 13, hip[1] + 1), 3.2, sash, outline=False)  # đai

    _leg(ctx, hip, p["legF"], pants)
    _seg(ctx, sh, head, 6, skin, outline=False)                      # cổ
    _face(ctx, head[0], head[1], 1.0, skin, expr, mouth)
    _helmet(ctx, kit.get("mu", "conical_bronze"), head[0], head[1], kit)

    # tay gần + khiên mây
    hF, aF = _arm(ctx, sh, p["armF"], cloth, skin)
    if has_shield:
        _shield(ctx, kit.get("khien", "rattan_round"), hF, kit)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _draw_bust(ctx, kit, ph, expr, mouth, cloth, trim, skin, sash, armor):
    k = BUST_K
    bob = 1.0 * math.sin(TAU * ph)
    ctx.save()
    ctx.rectangle(-90, -150, 180, 220)          # khung cảnh thoại
    ctx.clip()
    ctx.translate(0, bob)
    # tay hai bên (dưới thân áo)
    _seg(ctx, (-42, -16), (-50, 14), 17, shade(cloth, 0.8))
    _seg(ctx, (42, -16), (50, 14), 17, cloth)
    # cổ và thân áo
    _poly(ctx, [(-9, -36), (9, -36), (10, -22), (-10, -22)], shade(skin, 0.9), outline=False)
    torso = [(-12, -30), (12, -30), (42, -20), (50, 30), (-50, 30), (-42, -20)]
    _poly(ctx, torso, cloth, lw=2.2)
    ctx.save(); _path(ctx, torso); ctx.clip()
    ctx.rectangle(12, -40, 80, 120); _c(ctx, (0.08, 0.04, 0.02), 0.22); ctx.fill()
    ctx.restore()
    _poly(ctx, [(-10, -30), (10, -30), (0, -8)], skin, lw=1.2)           # cổ áo hở
    _seg(ctx, (-12, -31), (0, -8), 3, trim, outline=False)
    _seg(ctx, (12, -31), (0, -8), 3, trim, outline=False)
    _seg(ctx, (-46, -14), (-14, -26), 6, armor)                          # vai giáp
    _seg(ctx, (46, -14), (14, -26), 6, armor)
    # đầu + mặt cận cảnh
    hc = (0, -54)
    _face(ctx, hc[0], hc[1], k, skin, expr, mouth)
    ctx.save(); ctx.translate(hc[0], hc[1]); ctx.scale(k, k)
    _helmet(ctx, kit.get("mu", "conical_bronze"), 0, 0, kit)
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    if expr not in BROW and expr not in ("neutral",):
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    cloth = shade(hex2rgb(kit.get("mau_ao", "#1565C0")), 0.85)
    pants = shade(cloth, 0.55)
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    sash = hex2rgb(kit.get("mau_co", "#0D47A1"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    if view == "bust":
        _draw_bust(ctx, kit, ph, expr, mouth, cloth, trim, skin, sash, armor)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth, cloth, pants, trim, skin, sash, armor)
