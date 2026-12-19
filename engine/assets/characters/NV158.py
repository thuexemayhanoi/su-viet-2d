# -*- coding: utf-8 -*-
"""NV158 - Thôi Tụ, tướng nhà Minh (1427–1428). Cắt giấy 2D bằng cairo.
Giáp đỏ (giáp xích), kiếm, cưỡi ngựa. Nguồn sáng chính ở trên-trái."""
import math
import engine.rig as _rig
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        pose, _weapon, _shield, draw_horse)

META = {"id": "NV158", "ten": "Thôi Tụ", "height": 1.0,
        "mau": "#78281F", "phe": "Minh", "vu_khi": "Kiếm"}

TAU = math.tau
BUST_SCALE = 3.0
HEAD_R = 10.0
LIP = (0.55, 0.22, 0.20)
LIP_DARK = (0.30, 0.09, 0.08)
BROW = (0.12, 0.08, 0.06)
BEARD = (0.16, 0.12, 0.10)
EYE_WHITE = (0.95, 0.93, 0.88)
TEETH = (0.97, 0.95, 0.88)
HELM_CY = -5.6
BROW_BASE = -3.5
LIGHT_HI = (1.0, 0.97, 0.9)
SHADOW = (0.08, 0.04, 0.03)

# bi/bo: lông mày trong/ngoài; lid: mí trên cụp (0 mở, 1 nửa kín); curve: khóe miệng
EXPR = {
    "neutral":    dict(bi=0.0,  bo=0.0,  eye=0.90, lid=0.0,  curve=0.0,  open=0.0,  wrinkle=0.0, blush=0.0),
    "angry":      dict(bi=1.9,  bo=-0.8, eye=0.70, lid=0.35, curve=-1.2, open=0.0,  wrinkle=1.0, blush=0.0),
    "determined": dict(bi=1.0,  bo=0.0,  eye=0.75, lid=0.20, curve=-0.4, open=0.0,  wrinkle=0.5, blush=0.0),
    "sad":        dict(bi=-1.6, bo=1.2,  eye=0.60, lid=0.30, curve=-1.5, open=0.0,  wrinkle=0.2, blush=0.0),
    "shout":      dict(bi=1.2,  bo=-1.0, eye=1.15, lid=0.0,  curve=0.0,  open=0.95, wrinkle=0.9, blush=0.3),
    "smile":      dict(bi=-0.4, bo=-0.6, eye=0.40, lid=0.25, curve=1.6,  open=0.0,  wrinkle=0.6, blush=0.7),
    "fear":       dict(bi=-2.0, bo=-1.6, eye=1.40, lid=0.0,  curve=-0.3, open=0.6,  wrinkle=0.3, blush=0.2),
}

# (độ mở, chiều rộng miệng, dịch x, có răng)
VISEME = {
    "X": (0.00, 3.8, 0.0, False),
    "A": (1.00, 4.8, 0.0, True),
    "E": (0.45, 5.8, 0.0, True),
    "I": (0.20, 6.4, 0.0, False),
    "O": (0.95, 3.2, 0.0, True),
    "U": (0.45, 2.4, 0.6, False),
    "F": (0.22, 4.2, 0.0, True),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _lines(ctx, pts, w, rgb):
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _c(ctx, rgb)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _blob(ctx, cx, cy, rx, ry, rgb, lw=0.6, n=14, outline=True):
    pts = [(cx + rx * math.cos(TAU * i / n), cy + ry * math.sin(TAU * i / n)) for i in range(n)]
    _poly(ctx, pts, rgb, outline=outline, lw=lw)


def _ellipse(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    ctx.fill()


def _shadow_ground(ctx, rx, ry, a=0.28):
    """Bóng đổ dưới chân, lệch sang phải theo nguồn sáng trên-trái."""
    _ellipse(ctx, 8, 0, rx, ry, SHADOW, a)


# ---------------------------------------------------------------- mặt
def _face(ctx, expr, mouth, skin, ph):
    e = EXPR.get(expr, EXPR["neutral"])
    skin_sh = shade(skin, 0.74)
    skin_lit = mix(skin, LIGHT_HI, 0.14)
    _circle(ctx, -9.3, 0.8, 2.2, skin_sh, outline=False)          # tai
    _circle(ctx, 0, 0, HEAD_R, skin_sh, outline=True, lw=0.6)
    _circle(ctx, -1.6, -1.4, HEAD_R - 1.6, skin_lit, outline=False)  # mảng sáng trên-trái
    _circle(ctx, -1.2, -1.0, HEAD_R - 2.6, skin, outline=False)
    # bóng cạnh phải (lõi tối) và viền sáng rim trái
    ctx.arc(2.8, 1.0, HEAD_R - 2.0, -0.9, 0.9)
    ctx.set_line_width(2.4)
    _c(ctx, shade(skin, 0.6), 0.55)
    ctx.stroke()
    ctx.arc(-1.0, -0.5, HEAD_R - 0.8, math.pi * 1.1, math.pi * 1.35)
    ctx.set_line_width(0.8)
    _c(ctx, LIGHT_HI, 0.35)
    ctx.stroke()
    if e["blush"] > 0:
        _ellipse(ctx, 4.6, 2.4, 1.9, 1.2, (0.85, 0.40, 0.35), 0.10 + 0.25 * e["blush"])

    # bóng vành mũ đổ xuống trán và mắt
    _poly(ctx, [(-9.0, -4.7), (9.0, -4.7), (9.0, -3.3), (-9.0, -3.3)], shade(skin, 0.55), outline=False)
    _poly(ctx, [(-9.0, -3.3), (9.0, -3.3), (9.0, -2.6), (-9.0, -2.6)], (0.0, 0.0, 0.0), outline=False)
    _ellipse(ctx, 0.0, -2.0, 1.2, 1.2, (0, 0, 0), 0.0)

    # chớp mắt theo ph (một nhịp ngắn)
    blink = 1.0 if 0.93 < (ph % 1.0) < 0.97 else 0.0

    # mắt
    for ex, ey in ((2.6, -2.2), (6.4, -2.0)):
        o = e["eye"] * (0.15 if blink else 1.0)
        ry = max(0.25, 1.1 * o)
        _ellipse(ctx, ex, ey, 1.8, ry, EYE_WHITE)
        if o > 0.4:
            _circle(ctx, ex + 0.5, ey + 0.1, 0.85, (0.07, 0.05, 0.04), outline=False)
            _circle(ctx, ex + 0.2, ey - 0.3, 0.25, (1, 1, 1), outline=False)
        # mí trên cụp
        lid = e["lid"]
        if lid > 0:
            _poly(ctx, [(ex - 2.0, ey - ry - 0.2), (ex + 2.0, ey - ry - 0.2),
                        (ex + 2.0, ey - ry + 0.9 * lid * 2), (ex - 2.0, ey - ry + 0.9 * lid * 2)],
                  shade(skin, 0.9), outline=False)
        _lines(ctx, [(ex - 1.9, ey - 0.4 * o - 0.3), (ex, ey - ry - 0.4), (ex + 1.9, ey - 0.5 * o - 0.3)], 0.7, OUTLINE)
        # túi mắt nhỏ dưới mắt
        _lines(ctx, [(ex - 1.2, ey + ry + 0.6), (ex + 1.2, ey + ry + 0.6)], 0.35, shade(skin, 0.6))

    # lông mày dày, đuôi nhọn
    _lines(ctx, [(1.0, BROW_BASE + e["bo"]), (4.0, BROW_BASE + e["bi"])], 1.3, BROW)
    _lines(ctx, [(4.8, BROW_BASE + e["bi"]), (8.4, BROW_BASE + e["bo"])], 1.3, BROW)

    # nếp nhăn trán và má
    if e["wrinkle"] > 0.4:
        _lines(ctx, [(3.2, -6.4), (6.2, -6.6)], 0.4, shade(skin, 0.6))
        _lines(ctx, [(2.8, -5.6), (6.8, -5.8)], 0.3, shade(skin, 0.65))
    _lines(ctx, [(5.0, -0.8), (7.6, 2.6), (5.8, 3.6)], 0.5, shade(skin, 0.6))
    _lines(ctx, [(4.2, 3.8), (5.6, 3.6)], 0.4, shade(skin, 0.6))
    if e["wrinkle"] > 0.3 or e["curve"] > 0.5:
        _lines(ctx, [(7.0, 3.6), (8.0, 6.0), (7.6, 8.2)], 0.5, shade(skin, 0.55))

    # râu: chòm dưới cằm, viền sáng bên trái
    _poly(ctx, [(0.8, 8.4), (3.2, 7.8), (6.4, 7.6), (8.4, 8.2), (7.0, 12.0), (4.0, 13.2), (1.6, 11.2)],
          BEARD, lw=0.5)
    _lines(ctx, [(2.2, 9.6), (4.4, 12.0)], 0.35, mix(BEARD, (0.45, 0.4, 0.35), 0.5))
    _lines(ctx, [(3.4, 4.8), (5.4, 5.0), (7.8, 4.4)], 0.7, shade(BEARD, 1.3))

    _draw_mouth(ctx, e, mouth)


def _draw_mouth(ctx, e, mouth):
    vopen, w, dx, teeth = VISEME.get(mouth, VISEME["X"])
    open_ = max(vopen, e["open"])
    cx, cy = 5.8 + dx, 6.4
    yc = cy - e["curve"] * 0.7
    L, R = (cx - w / 2, yc), (cx + w / 2, yc)
    oh = open_ * 2.2
    if oh < 0.25:
        ctx.move_to(*L)
        ctx.curve_to(cx - w / 4, cy + e["curve"] * 0.6, cx + w / 4, cy + e["curve"] * 0.6, *R)
        ctx.set_line_width(1.3)
        ctx.set_line_cap(1)
        _c(ctx, LIP_DARK)
        ctx.stroke()
        if mouth == "X":
            _lines(ctx, [(cx - w / 3, cy + 1.1), (cx + w / 3, cy + 1.1)], 0.5, shade(LIP, 0.7))
        return
    ctx.move_to(*L)
    ctx.curve_to(cx - w / 4, cy - oh * 1.2, cx + w / 4, cy - oh * 1.2, *R)
    ctx.curve_to(cx + w / 4, cy + oh * 1.3, cx - w / 4, cy + oh * 1.3, *L)
    _c(ctx, (0.25, 0.07, 0.07))
    ctx.fill_preserve()
    ctx.set_line_width(0.6)
    _c(ctx, OUTLINE)
    ctx.stroke()
    if teeth and oh > 0.8:
        _poly(ctx, [(cx - w / 3, cy - oh * 0.9), (cx + w / 3, cy - oh * 0.9),
                    (cx + w / 3, cy - oh * 0.3), (cx - w / 3, cy - oh * 0.3)], TEETH, outline=False)
    if mouth == "F":
        _poly(ctx, [(cx - w / 2 + 0.4, cy - 0.7), (cx + w / 2 - 0.4, cy - 0.7),
                    (cx + w / 2 - 0.4, cy + 0.2), (cx - w / 2 + 0.4, cy + 0.2)], TEETH, lw=0.3)
    if mouth == "O" or mouth == "U":
        _ellipse(ctx, cx, cy + oh * 0.4, w * 0.15, oh * 0.25, (0.12, 0.03, 0.03), 0.6)
    _lines(ctx, [(cx - w / 2, yc + 0.2), (cx + w / 2, yc + 0.2)], 0.35, LIP)


def _helmet(ctx, kit):
    """Mũ sắt nhọn; sáng trên-trái, cạnh phải tối, bóng vành đổ xuống."""
    metal = hex2rgb(kit.get("mau_giap", "#757575"))
    trim = hex2rgb(kit.get("mau_vien", "#212121"))
    ctx.arc(0, HELM_CY, 10.8, math.pi, TAU)
    ctx.close_path()
    _c(ctx, metal)
    ctx.fill_preserve()
    ctx.set_line_width(0.7)
    _c(ctx, OUTLINE)
    ctx.stroke()
    # mảng tối bên phải mũ
    ctx.arc(3.2, HELM_CY + 0.6, 8.6, math.pi * 1.85, math.pi * 2.25)
    ctx.set_line_width(2.2)
    _c(ctx, shade(metal, 0.55), 0.6)
    ctx.stroke()
    _poly(ctx, [(-11.4, HELM_CY - 0.4), (11.4, HELM_CY - 0.4), (11.4, HELM_CY + 1.0), (-11.4, HELM_CY + 1.0)], trim, lw=0.5)
    _poly(ctx, [(-10.8, HELM_CY + 0.4), (-11.2, 0.8), (-7.4, 1.2), (-8.2, HELM_CY + 0.4)], shade(metal, 0.8), lw=0.5)
    _poly(ctx, [(-1.0, HELM_CY - 10.6), (1.0, HELM_CY - 10.6), (0, HELM_CY - 15.6)], metal, lw=0.5)
    _circle(ctx, 0, HELM_CY - 16.0, 1.1, trim, outline=False)
    ctx.arc(-3.5, HELM_CY + 0.6, 5.0, math.pi * 1.12, math.pi * 1.42)
    ctx.set_line_width(1.0)
    _c(ctx, (1, 1, 1), 0.5)
    ctx.stroke()
    # bóng vành mũ đổ lên trán
    _poly(ctx, [(-10.5, HELM_CY + 1.0), (10.5, HELM_CY + 1.0), (10.5, HELM_CY + 2.4), (-10.5, HELM_CY + 2.4)],
          shade(metal, 0.4), outline=False)


def _head(ctx, kit, expr, mouth, centre, k, tilt=0.0, ph=0.0):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    ctx.save()
    ctx.translate(*centre)
    ctx.rotate(math.radians(tilt))
    ctx.scale(k, k)
    _face(ctx, expr, mouth, skin, ph)
    _helmet(ctx, kit)
    ctx.restore()


# ---------------------------------------------------------------- thân (cận cảnh)
def _lamellar(ctx, cloth, armor, y0, y1, half):
    _poly(ctx, [(-half, y0), (half, y0), (half, y1), (-half, y1)], cloth, lw=0.6)
    y = y0 + 4
    while y < y1 - 2:
        _lines(ctx, [(-half + 1, y), (half - 1, y + 0.8)], 0.8, shade(armor, 0.55))
        _lines(ctx, [(-half + 1, y - 0.6), (half - 1, y + 0.2)], 0.4, mix(armor, LIGHT_HI, 0.3))
        y += 4.2


def _bust_body(ctx, kit, expr, mouth, anim, ph):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#757575"))
    trim = hex2rgb(kit.get("mau_vien", "#212121"))
    sash = hex2rgb(META["mau"])
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    s = math.sin(TAU * ph)
    breathe = 0.6 * s
    # chuyển động theo anim: vai, đầu, nghiêng
    lean_x = {"attack": 2.5, "shout": 1.5, "fear": -1.0}.get(anim, 0.0)
    tilt = {"attack": -4.0, "shout": -4.5 + 2.0 * s, "idle": 1.2 * s, "sad": 4.0}.get(anim, 0.8 * s)
    shrug = 1.4 * max(0.0, math.sin(TAU * min(1.0, ph * 2))) if anim == "shout" else 0.0
    # bóng đổ của thân lên nền (lệch phải, nguồn trên-trái)
    _blob(ctx, 4.0, 30, 22, 4, SHADOW, outline=False)
    # vai giáp lamellar, đổ bóng về phải
    for sx in (-1, 1):
        cx = sx * 16 + lean_x * 0.5
        vy = -7 + breathe - (shrug if sx < 0 else shrug * 0.6)
        _blob(ctx, cx, vy, 6.0, 4.6, shade(armor, 0.85), lw=0.7)
        _blob(ctx, cx - 1.0, vy - 1.4, 3.6, 2.0, mix(armor, LIGHT_HI, 0.45), outline=False)
        _blob(ctx, cx + 2.4, vy + 1.6, 3.0, 2.2, shade(armor, 0.55), outline=False)
        _lines(ctx, [(cx - 4, vy + 2), (cx + 4, vy + 2)], 0.5, shade(armor, 0.55))
    torso = [(-17, -7 + breathe), (-6, -10), (6, -10), (17, -7 + breathe), (19, 30), (-19, 30)]
    _poly(ctx, torso, shade(cloth, 0.75), lw=0.8)
    _poly(ctx, [(-17, -7), (-6, -10), (-3, 30), (-19, 30)], mix(cloth, LIGHT_HI, 0.10), outline=False)
    _poly(ctx, [(7, -6), (17, -7), (19, 30), (10, 30)], shade(cloth, 0.55), outline=False)
    _lamellar(ctx, cloth, armor, -4, 26, 16)
    # bóng cằm đổ xuống cổ, cổ áo
    _poly(ctx, [(-4, -14), (4, -14), (5, -8), (-5, -8)], shade(skin, 0.55), outline=False)
    _poly(ctx, [(-6, -10), (6, -10), (4, -4), (-4, -4)], trim, lw=0.6)
    _poly(ctx, [(-4, -14), (4, -14), (4, -9), (-4, -9)], shade(skin, 0.85), lw=0.6)
    _poly(ctx, [(-19, 18), (19, 18), (19, 22), (-19, 22)], sash, lw=0.6)
    _lines(ctx, [(-19, 22.5), (19, 22.5)], 0.6, trim)
    _lines(ctx, [(10, 22), (22, 36)], 4.0, trim)
    _lines(ctx, [(10, 22), (22, 36)], 1.6, (0.78, 0.78, 0.80))
    _head(ctx, kit, expr, mouth, (lean_x, -24 + breathe * 0.4 - shrug), 1.0, tilt, ph)


# ---------------------------------------------------------------- toàn thân
def _limb(ctx, sh, a, col, w1=7, w2=6):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, w1, col)
    _seg(ctx, e, h, w2, col)
    return h, a[0] + a[1]


def _rider_figure(ctx, kit, p, hip, seated, expr, mouth, ph):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#757575"))
    sash = hex2rgb(META["mau"])
    pants = shade(cloth, 0.6)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        if seated:
            k = (hip[0] + 20, hip[1]); f = (hip[0] + 26, hip[1] + 22)
        else:
            k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col)
        _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    hB, aB = _limb(ctx, sh, p["armB"], shade(cloth, 0.8))
    _weapon(ctx, "saber", hB, aB, kit, 0.0, ph)
    leg(p["legB"], shade(pants, 0.85))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, shade(cloth, 0.8), lw=1.5)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.2)
    for i in range(1, 4):
        t = i / 4
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(armor, 0.6), outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, sash, outline=False)
    leg(p["legF"], pants)
    _head(ctx, kit, expr, mouth, head, 0.95, 0.0, ph)
    hF, _ = _limb(ctx, sh, p["armF"], cloth)
    _shield(ctx, "rect_wood", hF, kit)


def _horse_kit(kit):
    k = dict(kit)
    k["mu"] = "none"
    return k


def _draw_horse_only(ctx, kit, h_anim, ph):
    """Gọi draw_horse nhưng tạm vô hiệu draw_human để không vẽ người thừa."""
    saved = _rig.draw_human
    _rig.draw_human = lambda *a, **k: None
    try:
        draw_horse(ctx, _horse_kit(kit), h_anim, ph, rider_unit="civilian")
    finally:
        _rig.draw_human = saved


def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    dying = anim in ("die", "dead")
    if not dying:
        h_anim = anim if anim in ("walk", "run", "attack") else "idle"
        _shadow_ground(ctx, 118, 10, 0.25)
        _draw_horse_only(ctx, kit, h_anim, ph)
        run = h_anim in ("run", "attack")
        bob = (6 if run else 2) * abs(math.sin(TAU * ph))
        hip = (-4, -104 - bob)
        ps = dict(p)
        ps["sit"] = True
        _rider_figure(ctx, kit, ps, hip, True, expr, mouth, ph)
    else:
        _shadow_ground(ctx, 60, 7, 0.25)
        if p["rot"]:
            ctx.translate(-10, 0)
            ctx.rotate(math.radians(p["rot"]))
        _rider_figure(ctx, kit, p, (0, -50 - p["bob"]), False, expr, mouth, ph)


# ---------------------------------------------------------------- điểm vào
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
       view="bust": cận cảnh, gốc giữa ngực, đầu cao ~60 đơn vị."""
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VISEME:
        mouth = "X"
    ctx.save()
    try:
        if view == "bust":
            ctx.save()
            ctx.scale(BUST_SCALE, BUST_SCALE)
            _bust_body(ctx, kit, expr, mouth, anim, ph)
            ctx.restore()
        else:
            _full(ctx, kit, anim, ph, expr, mouth)
    finally:
        ctx.restore()
