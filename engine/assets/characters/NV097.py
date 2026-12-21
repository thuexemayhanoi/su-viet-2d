# -*- coding: utf-8 -*-
"""NV097 - Trần Khánh Dư, phó tướng thủy quân nhà Trần (1287–1288).
Cutout 2D bằng cairo. Toàn thân: gốc ở điểm chạm đất; cận cảnh: gốc ở giữa ngực."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, pose, OUTLINE, show_text_upright

META = {"id": "NV097", "ten": "Trần Khánh Dư", "height": 1.0}

TAU = math.tau
BLUE = hex2rgb("#1F618D")
STRAW = (0.80, 0.67, 0.38)
STRAW_D = (0.52, 0.40, 0.20)
IRON = (0.80, 0.80, 0.82)
WOOD = (0.42, 0.28, 0.16)
PANTS = (0.24, 0.18, 0.13)
HAIR = (0.08, 0.06, 0.05)
DARK = (0.12, 0.08, 0.06)
WHITE = (0.96, 0.94, 0.88)
MOUTH_IN = (0.28, 0.06, 0.06)
GOLD_TXT = (0.42, 0.04, 0.04)
LIGHT_DIR = (-0.6, -0.8)          # nguồn sáng: trên-trái; bóng đổ lệch về phải
MOUTHS = ("X", "A", "E", "I", "O", "U", "F")
MOUTH_SCALE = 1.2                 # phóng khẩu hình để đọc được ở cỡ nhỏ

# bin/bout: lệch y mày trong/ngoài; bh: nâng mày; eye: mở mắt; mc: khóe miệng;
# mo: há miệng; curl: độ cong đuôi mày; hd: ép mày xuống giữa (giận/sợ)
EXPR = {
    "neutral":    dict(bin=0.00, bout=0.00, bh=0.00, eye=1.00, mc=0.00, mo=0.0, curl=0.0, hd=0.0),
    "angry":      dict(bin=0.38, bout=-0.04, bh=-0.04, eye=0.70, mc=-1.00, mo=0.0, curl=1.0, hd=0.5),
    "determined": dict(bin=0.14, bout=0.00, bh=0.02, eye=0.90, mc=-0.25, mo=0.0, curl=0.4, hd=0.2),
    "sad":        dict(bin=-0.30, bout=-0.04, bh=0.04, eye=0.80, mc=-1.00, mo=0.0, curl=-0.9, hd=0.0),
    "shout":      dict(bin=-0.08, bout=-0.20, bh=0.14, eye=1.35, mc=0.00, mo=1.0, curl=0.0, hd=0.0),
    "smile":      dict(bin=-0.06, bout=0.00, bh=0.00, eye=0.50, mc=1.00, mo=0.0, curl=0.0, hd=0.0),
    "fear":       dict(bin=-0.34, bout=-0.26, bh=0.18, eye=1.50, mc=-0.45, mo=0.4, curl=-0.6, hd=0.0),
}

# Khẩu hình (nửa rộng, nửa cao) theo r
VIS = {
    "A": (0.22, 0.26),
    "E": (0.30, 0.14),
    "I": (0.36, 0.07),
    "O": (0.15, 0.18),
    "U": (0.11, 0.11),
    "F": (0.24, 0.05),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, a=1.0, outline=False, lw=1.5):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _shade_clip(ctx, pts, strength):
    """Bóng khối: gradient từ phía sáng (trên-trái) sang phía tối (dưới-phải)."""
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)
    ctx.save()
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.clip()
    gx0 = x0 + (x1 - x0) * 0.30
    gy0 = y0 + (y1 - y0) * 0.20
    gx1 = x1 + (x1 - x0) * 0.25
    gy1 = y1 + (y1 - y0) * 0.25
    g = cairo.LinearGradient(gx0, gy0, gx1, gy1)
    g.add_color_stop_rgba(0.0, 0.10, 0.04, 0.02, 0.0)
    g.add_color_stop_rgba(0.50, 0.10, 0.04, 0.02, 0.0)
    g.add_color_stop_rgba(1.0, 0.10, 0.04, 0.02, strength)
    ctx.set_source(g)
    ctx.paint()
    ctx.restore()


# ---------------------------------------------------------------- mặt
def _eye(ctx, x, y, r, op, lw):
    hw = 0.17 * r
    hh = max(0.04 * r, 0.16 * r * op)
    if op < 0.25:
        _seg(ctx, (x - hw, y), (x + hw, y + 0.02 * r), max(1.2, r * 0.12), DARK, outline=False)
        return
    _ell(ctx, x, y, hw, hh, WHITE, outline=True, lw=lw)
    _ell(ctx, x + 0.04 * r, y + 0.01 * r, 0.09 * r, min(hh, 0.11 * r), DARK)
    _seg(ctx, (x - hw, y - hh * 0.75), (x + hw, y - hh * 0.75), max(1.4, r * 0.12), DARK, outline=False)


def _brow(ctx, x, y, r, s, dy_in, dy_out, curl):
    """s=+1: mày trái (trong ở +x)."""
    bi = (x + s * 0.18 * r, y + dy_in * r)
    bo = (x - s * 0.18 * r, y + dy_out * r)
    mid = ((bi[0] + bo[0]) / 2, (bi[1] + bo[1]) / 2 - 0.08 * r * curl)
    ctx.move_to(*bo)
    ctx.curve_to(mid[0], mid[1], mid[0], mid[1], *bi)
    ctx.set_line_width(max(1.8, r * 0.15))
    _c(ctx, HAIR)
    ctx.set_line_cap(1)
    ctx.stroke()


def _mouth(ctx, mx, my, r, vis, e, skin):
    k_s = MOUTH_SCALE
    if vis == "X":
        w, h = 0.26, (0.14 if e["mo"] > 0.5 else 0.0)
    else:
        w, h = VIS.get(vis, VIS["A"])
        w *= k_s
        h = h * k_s + 0.12 * e["mo"]
    ln = max(1.0, r * 0.08)
    if vis == "F":  # răng trên cắn môi dưới: dải răng + đường môi
        ctx.move_to(mx - 0.24 * r, my - 0.05 * r)
        ctx.curve_to(mx - 0.1 * r, my + 0.04 * r, mx + 0.1 * r, my + 0.04 * r, mx + 0.24 * r, my - 0.05 * r)
        ctx.set_line_width(max(1.4, r * 0.11))
        ctx.set_line_cap(1)
        _c(ctx, DARK)
        ctx.stroke()
        _poly(ctx, [(mx - 0.12 * r, my - 0.07 * r), (mx + 0.12 * r, my - 0.07 * r),
                    (mx + 0.11 * r, my + 0.02 * r), (mx - 0.11 * r, my + 0.02 * r)], WHITE, lw=0.7)
        return
    if h <= 0.0:  # ngậm: đường môi cong theo cảm xúc
        k = e["mc"]
        ctx.move_to(mx - w * r, my - 0.12 * r * k)
        ctx.curve_to(mx - 0.1 * r, my + 0.08 * r * k, mx + 0.1 * r, my + 0.08 * r * k,
                     mx + w * r, my - 0.12 * r * k)
        ctx.set_line_width(max(1.4, r * 0.11))
        ctx.set_line_cap(1)
        _c(ctx, DARK)
        ctx.stroke()
        return
    if vis == "U":  # môi chu ra
        _ell(ctx, mx, my, (w + 0.05) * r, (h + 0.05) * r, shade(skin, 0.8), outline=True, lw=ln)
    _ell(ctx, mx, my, w * r, h * r, MOUTH_IN, outline=True, lw=ln)
    if vis in ("A", "E", "I") and h > 0.08:  # hàm trên
        tw = w * 0.7 * r
        _poly(ctx, [(mx - tw, my - h * 0.75 * r), (mx + tw, my - h * 0.75 * r),
                    (mx + tw, my - h * 0.35 * r), (mx - tw, my - h * 0.35 * r)], WHITE, outline=False)
    if vis == "A" and h > 0.14:
        _ell(ctx, mx, my + h * 0.45 * r, w * 0.45 * r, h * 0.28 * r, (0.70, 0.30, 0.30))


def _hair(ctx, cx, cy, r):
    """Tóc: khối sau đầu và tóc mai hai bên, vẽ trước nón."""
    _ell(ctx, cx - 0.35 * r, cy - 0.40 * r, 0.80 * r, 0.62 * r, HAIR, outline=False)
    _poly(ctx, [(cx - 0.92 * r, cy - 0.10 * r), (cx - 0.64 * r, cy - 0.22 * r),
                (cx - 0.70 * r, cy + 0.22 * r), (cx - 0.95 * r, cy + 0.34 * r)], HAIR, outline=False)


def _face(ctx, cx, cy, r, kit, expr, mouth):
    e = EXPR.get(expr, EXPR["neutral"])
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    lw = max(1.0, r * 0.09)
    _ell(ctx, cx - 0.92 * r, cy + 0.05 * r, 0.20 * r, 0.28 * r, shade(skin, 0.85), outline=True, lw=lw * 0.7)
    _circle(ctx, cx, cy, r, skin, lw=lw)
    # khối mặt: bóng mềm phía phải-dưới theo nguồn sáng
    ctx.save()
    ctx.arc(cx, cy, r * 0.98, 0, TAU)
    ctx.clip()
    g = cairo.RadialGradient(cx - 0.35 * r, cy - 0.35 * r, 0.2 * r, cx, cy, 1.2 * r)
    g.add_color_stop_rgba(0.0, 0, 0, 0, 0.0)
    g.add_color_stop_rgba(0.6, 0.22, 0.10, 0.05, 0.0)
    g.add_color_stop_rgba(1.0, 0.22, 0.10, 0.05, 0.32)
    ctx.set_source(g)
    ctx.paint()
    ctx.restore()
    ey = cy - 0.08 * r
    lw_e = max(0.8, r * 0.06)
    by = cy - 0.36 * r - e["bh"] * r + e["hd"] * 0.06 * r
    x1, x2 = cx - 0.14 * r, cx + 0.34 * r
    _eye(ctx, x1, ey, r, e["eye"], lw_e)
    _eye(ctx, x2, ey, r, e["eye"], lw_e)
    _brow(ctx, x1, by, r, +1, e["bin"], e["bout"], e["curl"])
    _brow(ctx, x2, by, r, -1, e["bin"], e["bout"], e["curl"])
    # mũi: sống mũi có bóng và cánh mũi
    _seg(ctx, (cx + 0.22 * r, cy - 0.02 * r), (cx + 0.30 * r, cy + 0.20 * r), max(1.2, r * 0.09),
         shade(skin, 0.6), outline=False)
    _ell(ctx, cx + 0.22 * r, cy + 0.24 * r, 0.09 * r, 0.05 * r, shade(skin, 0.55))
    # ria mép: đường cung mảnh dưới mũi
    ctx.move_to(cx + 0.04 * r, cy + 0.36 * r)
    ctx.curve_to(cx + 0.16 * r, cy + 0.44 * r, cx + 0.30 * r, cy + 0.44 * r, cx + 0.40 * r, cy + 0.34 * r)
    ctx.set_line_width(max(1.2, r * 0.09))
    ctx.set_line_cap(1)
    _c(ctx, HAIR)
    ctx.stroke()
    # chòm cằm nhỏ
    _poly(ctx, [(cx + 0.19 * r, cy + 0.78 * r), (cx + 0.27 * r, cy + 0.78 * r),
                (cx + 0.25 * r, cy + 0.98 * r), (cx + 0.21 * r, cy + 0.98 * r)], HAIR, outline=False)
    _mouth(ctx, cx + 0.22 * r, cy + 0.56 * r, r, mouth, e, skin)


def _hat(ctx, cx, cy, r):
    """Nón lá: chóp nhọn, vành rộng, dây cằm theo đường hàm."""
    ax, ay = cx + 0.05 * r, cy - 2.0 * r
    lx, rx_, yb = cx - 0.9 * r, cx + 0.9 * r, cy - 0.55 * r
    _poly(ctx, [(lx, yb), (ax, ay), (rx_, yb)], STRAW, lw=max(1.0, r * 0.08))
    for t in (0.33, 0.66):
        ly = yb + (ay - yb) * t
        _seg(ctx, (lx + (ax - lx) * t, ly), (rx_ + (ax - rx_) * t, ly), max(1.0, r * 0.05),
             STRAW_D, outline=False)
    _poly(ctx, [(cx - 0.8 * r, cy - 0.58 * r), (cx + 0.8 * r, cy - 0.58 * r),
                (cx + 0.8 * r, cy - 0.40 * r), (cx - 0.8 * r, cy - 0.40 * r)], (0.25, 0.15, 0.06), outline=False)
    _ell(ctx, cx, cy - 0.6 * r, 1.9 * r, 0.22 * r, STRAW, outline=True, lw=max(1.0, r * 0.08))
    ctx.save()
    ctx.set_line_cap(1)
    ctx.arc(cx, cy, 1.06 * r, 2.35, 1.35)
    ctx.set_line_width(max(1.0, r * 0.06))
    _c(ctx, DARK)
    ctx.stroke()
    ctx.restore()


# ---------------------------------------------------------------- kiếm
def _sword(ctx, hand, ang, trim):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    tip = (hand[0] + d[0] * 44, hand[1] + d[1] * 44)
    _seg(ctx, (hand[0] - d[0] * 6, hand[1] - d[1] * 6), hand, 3.0, WOOD)
    _seg(ctx, (hand[0] - d[1] * 5, hand[1] + d[0] * 5), (hand[0] + d[1] * 5, hand[1] - d[0] * 5), 2.2, trim)
    _seg(ctx, hand, tip, 2.6, IRON)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    # bóng đổ: đặt dưới chân, lệch về phía phải (ngược nguồn sáng trái); co khi nhảy/ngã
    shw = (1.0 - min(0.5, abs(p["bob"]) * 0.05)) if not p["rot"] else 0.6
    _ell(ctx, 6 * shw, 2, 36 * shw, 5.5 * shw, (0, 0, 0), a=0.28)
    _ell(ctx, 0, 1.5, 14 * shw, 2.5 * shw, (0, 0, 0), a=0.35)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    sit = p["sit"]
    hip = (0, -28) if sit else (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        if sit:
            k = (hip[0] + 20, hip[1]); f = (hip[0] + 26, hip[1] + 22)
        else:
            k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 10, col)
        _seg(ctx, k, f, 9, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    def arm(a, col, w=7):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, w + 2, col)
        _seg(ctx, e, h, w - 1, col)
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
        return h, a[0] + a[1]

    hB, _ = arm(p["armB"], shade(cloth, 0.75))
    leg(p["legB"], shade(PANTS, 0.8))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    # thân: vai rộng hơn hông, có độ vát
    tor = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
           (sh[0] + 12 * n[0], sh[1] + 12 * n[1]), (sh[0] - 12 * n[0], sh[1] - 12 * n[1])]
    _poly(ctx, tor, cloth)
    _shade_clip(ctx, tor, 0.30)
    vest = [(hip[0] - 10, hip[1] - 10), (hip[0] + 10, hip[1] - 10), (sh[0] + 10, sh[1] + 3), (sh[0] - 10, sh[1] + 3)]
    _poly(ctx, vest, armor, lw=1.5)
    _seg(ctx, (hip[0] - 11, hip[1] - 4), (hip[0] + 11, hip[1] - 12), 4, BLUE)
    _seg(ctx, (sh[0] - 9, sh[1] + 4), (sh[0] + 9, sh[1] + 4), 1.5, trim, outline=False)
    skirt = [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)]
    _poly(ctx, skirt, shade(cloth, 0.9), lw=1.5)
    _shade_clip(ctx, skirt, 0.25)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)
    leg(p["legF"], PANTS)
    _hair(ctx, head[0], head[1], 9.5)
    _face(ctx, head[0], head[1], 9.5, kit, expr, mouth)
    _hat(ctx, head[0], head[1], 9.5)
    hF, aF = arm(p["armF"], cloth)
    _sword(ctx, hF, aF, trim)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    cy, r = -62, 30
    neck = [(-16, -30), (16, -30), (14, -14), (-14, -14)]
    _poly(ctx, neck, shade(skin, 0.85), lw=1.5)
    _shade_clip(ctx, neck, 0.35)
    tor = [(-66, 150), (-64, 0), (-46, -26), (-14, -38), (14, -38), (46, -26), (64, 0), (66, 150)]
    _poly(ctx, tor, cloth)
    _shade_clip(ctx, tor, 0.30)
    vest = [(-42, 150), (-32, -20), (0, -24), (32, -20), (42, 150)]
    _poly(ctx, vest, armor, lw=2)
    _seg(ctx, (-40, -22), (0, -18), 3, trim)
    _seg(ctx, (0, -18), (40, -22), 3, trim)
    _seg(ctx, (-44, -4), (40, 56), 9, BLUE)
    _poly(ctx, [(-66, 10), (-40, 4), (-39, 46), (-65, 52)], trim, lw=1.5)
    ctx.select_font_face("Noto Serif CJK SC", 0, 1)
    ctx.set_font_size(18)
    _c(ctx, GOLD_TXT)
    cxs = -52.5
    for i, ch in enumerate(("殺", "韃")):
        ext = ctx.text_extents(ch)
        ctx.move_to(cxs - ext.width / 2 - ext.x_bearing, 20 + i * 22)
        show_text_upright(ctx, ch)
    _hair(ctx, 0, cy, r)
    _face(ctx, 0, cy, r, kit, expr, mouth)
    _hat(ctx, 0, cy, r)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân (gốc = chạm đất, 100 đơn vị = 1,8 m).
    view="bust": cận cảnh (gốc giữa ngực, đầu cao ~60 đơn vị).
    anim: idle | walk | run | attack | die | dead ; ph: 0..1
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in MOUTHS:
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
    else:
        _full(ctx, kit, anim, ph % 1.0, expr, mouth)
    ctx.restore()
