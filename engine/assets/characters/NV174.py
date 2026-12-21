# -*- coding: utf-8 -*-
"""NV174 - Đô đốc Tuyết (Tây Sơn, Tết Kỷ Dậu 1789).
Cutout 2D bằng cairo. Gốc full: điểm chạm đất, quay mặt sang phải. Bust: gốc giữa ngực."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, _weapon, pose, OUTLINE

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

META = {"id": "NV174", "ten": "Đô đốc Tuyết", "height": 1.0}

TAU = math.tau
CHAR_RED = hex2rgb("#B03A2E")
DARK = (0.12, 0.08, 0.06)
HAIR = (0.07, 0.05, 0.04)
LIP = (0.62, 0.24, 0.20)
LIP_EDGE = (0.14, 0.04, 0.03)
MOUTH_IN = (0.10, 0.03, 0.02)
TEETH = (0.97, 0.95, 0.90)
SCLERA = (0.97, 0.95, 0.90)
TROUSER = (0.30, 0.22, 0.20)
VISEMES = ("X", "A", "E", "I", "O", "U", "F")
EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")
LIGHT_DIR = (-0.6, -0.8)  # nguồn sáng trên-trái


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _stroke(ctx, pts, w, rgb):
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _c(ctx, rgb)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _curve(ctx, p0, p1, p2, p3, w, rgb):
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _c(ctx, rgb)
    ctx.move_to(*p0)
    ctx.curve_to(*p1, *p2, *p3)
    ctx.stroke()


def _pf(ctx, pts, rgba):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(*rgba)
    ctx.fill()


def _ell(ctx, x, y, rx, ry, rgb, a=1.0, edge=None, ew=0.35):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    if edge is not None:
        ctx.fill_preserve()
        ctx.set_line_width(ew)
        _c(ctx, edge)
        ctx.stroke()
    else:
        ctx.fill()


def _lit_poly(ctx, pts, base, x0, x1, lw=2.0):
    """Đa giác có gradient theo nguồn sáng trái (sáng) sang phải (tối), viền OUTLINE."""
    pat = cairo.LinearGradient(x0, 0, x1, 0)
    pat.add_color_stop_rgb(0.0, *mix(base, (1, 1, 1), 0.22))
    pat.add_color_stop_rgb(0.5, *base)
    pat.add_color_stop_rgb(1.0, *shade(base, 0.6))
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source(pat)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _palette(kit):
    return {
        "skin": hex2rgb(kit.get("mau_da", "#B07A4F")),
        "ao": hex2rgb(kit.get("mau_ao", "#C62828")),
        "robe": hex2rgb(kit.get("mau_giap", "#3A2E2A")),
        "vien": hex2rgb(kit.get("mau_vien", "#FFEB3B")),
        "armor": CHAR_RED,
        "kit": kit,
    }


# ---------------------------------------------------------------- khẩu hình
def _mouth(ctx, vis, expr):
    """Khẩu hình trong hệ mặt (bán kính đầu = 10). Viền sáng + răng để đọc ở cỡ nhỏ."""
    cx, cy = 3.5, 5.6
    cor = {"smile": -0.9, "sad": 0.9, "fear": 0.5, "angry": 0.4, "determined": 0.1}.get(expr, 0.0)
    big = 1.35 if expr in ("shout", "fear") else 1.0
    k = 1.35
    if vis == "X":          # m, b, p: môi ép kín, vạch đậm và viền sáng nhỏ
        _curve(ctx, (cx - 2.8, cy + cor), (cx - 1.0, cy + 1.0 + cor * 0.5),
               (cx + 1.0, cy + 1.0 + cor * 0.5), (cx + 2.8, cy + cor), 1.5, LIP_EDGE)
        _curve(ctx, (cx - 2.4, cy - 0.4 + cor), (cx - 1.0, cy + 0.2 + cor * 0.5),
               (cx + 1.0, cy + 0.2 + cor * 0.5), (cx + 2.4, cy - 0.4 + cor), 0.6, (0.92, 0.6, 0.5))
    elif vis == "A":        # a, ă, â: há rộng, răng trên và lưỡi tối
        _ell(ctx, cx, cy + 0.2, 2.4 * k, 2.8 * big * k, LIP, edge=LIP_EDGE, ew=0.5)
        _ell(ctx, cx, cy + 0.5, 1.9 * k, 2.2 * big * k, MOUTH_IN)
        _stroke(ctx, [(cx - 1.5, cy - 0.8), (cx + 1.5, cy - 0.8)], 0.8, TEETH)
        _ell(ctx, cx, cy + 1.8, 1.0 * k, 0.5 * big * k, (0.55, 0.2, 0.2))
    elif vis == "E":        # e, ê: vừa, răng trên lộ
        _ell(ctx, cx, cy, 2.9 * k, 1.8 * big * k, LIP, edge=LIP_EDGE, ew=0.5)
        _ell(ctx, cx, cy + 0.1, 2.3 * k, 1.1 * big * k, MOUTH_IN)
        _stroke(ctx, [(cx - 1.5, cy - 0.6), (cx + 1.5, cy - 0.6)], 0.6, TEETH)
    elif vis == "I":        # i, y: dẹt, căng ngang, răng lộ
        _ell(ctx, cx, cy, 3.4 * k, 0.9 * big * k, LIP, edge=LIP_EDGE, ew=0.5)
        _ell(ctx, cx, cy, 2.8 * k, 0.45 * big * k, MOUTH_IN)
        _stroke(ctx, [(cx - 2.0, cy - 0.3), (cx + 2.0, cy - 0.3)], 0.5, TEETH)
    elif vis == "O":        # o, ô, ơ: tròn lớn, viền sáng
        _ell(ctx, cx, cy, 2.0 * big * k, 2.0 * big * k, LIP, edge=LIP_EDGE, ew=0.5)
        _ell(ctx, cx, cy, 1.3 * big * k, 1.3 * big * k, MOUTH_IN)
        _ell(ctx, cx - 0.4, cy - 0.7, 0.5, 0.35, (0.9, 0.7, 0.6), 0.6)
    elif vis == "U":        # u, ư: chu môi, nhô ra
        _ell(ctx, cx + 0.6, cy, 1.5 * k, 1.2 * big * k, LIP, edge=LIP_EDGE, ew=0.5)
        _ell(ctx, cx + 0.6, cy, 0.9 * k, 0.6 * big * k, MOUTH_IN)
    elif vis == "F":        # ph, v: răng trên chạm môi dưới
        _ell(ctx, cx, cy + 0.3, 2.5, 1.0, LIP, edge=LIP_EDGE, ew=0.45)
        ctx.rectangle(cx - 1.8, cy - 1.0, 3.6, 1.1)
        _c(ctx, TEETH)
        ctx.fill()
        _stroke(ctx, [(cx - 1.8, cy - 1.0), (cx + 1.8, cy - 1.0)], 0.4, LIP_EDGE)
        _stroke(ctx, [(cx - 1.8, cy + 0.1), (cx + 1.8, cy + 0.1)], 0.4, LIP_EDGE)


def _head(ctx, cx, cy, s, expr, vis, C):
    """Đầu tại (cx, cy), tỉ lệ s. Nét vẽ trong hệ cục bộ (bán kính 10)."""
    skin = C["skin"]
    _circle(ctx, cx, cy, 10 * s, skin, lw=1.5 + 0.5 * s)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(s, s)
    # tóc sau gáy (phía trái, ngược mặt) và tóc hai bên
    _poly(ctx, [(-9.6, -5.0), (-3.0, -9.2), (1.0, -9.0), (-2.5, -4.5), (-8.0, 1.5), (-10.2, -1.5)], HAIR, lw=0.8)
    # tai có khối sáng
    _ell(ctx, -9.3, 0.8, 2.0, 2.5, shade(skin, 0.85), edge=OUTLINE, ew=0.4)
    _ell(ctx, -9.5, 0.6, 0.9, 1.3, shade(skin, 0.7), 0.7)
    # nguồn sáng trên-trái: nửa phải tối, vệt sáng trán và gò má
    ctx.arc(0, 0, 10, -math.pi / 2, math.pi / 2)
    ctx.close_path()
    ctx.set_source_rgba(0.2, 0.08, 0.04, 0.24)
    ctx.fill()
    _ell(ctx, -3.5, -4.0, 3.2, 2.0, (1, 0.95, 0.85), 0.22)
    _ell(ctx, -2.5, 3.5, 1.8, 1.2, (1, 0.9, 0.8), 0.12)
    # khăn đỏ và đuôi khăn
    _poly(ctx, [(-8.4, -6.0), (-9.6, -4.4), (-14.8, 0.2), (-13.2, 1.6), (-7.8, -4.2)], C["ao"], outline=False)
    _poly(ctx, [(-9.6, -4.6), (9.6, -5.4), (9.0, -9.2), (-8.4, -9.2)], C["ao"], outline=False)
    _stroke(ctx, [(-9.4, -4.7), (9.4, -5.5)], 0.7, C["vien"])
    # lông mày dày, nghiêng theo biểu cảm
    din = {"angry": 2.2, "determined": 1.2, "sad": -1.6, "fear": -1.4, "shout": 1.0, "smile": -0.3}.get(expr, 0.0)
    dout = {"angry": -1.2, "sad": 0.8, "fear": -1.4, "shout": -1.0, "smile": -0.5}.get(expr, 0.0)
    by = -3.7
    _stroke(ctx, [(0.0, by + dout), (2.6, by + din)], 1.8, HAIR)
    _stroke(ctx, [(4.4, by + din), (7.0, by + dout)], 1.8, HAIR)
    # mắt: lòng trắng lớn, đồng tử, mi trên đậm theo cảm xúc
    hh = {"fear": 1.4, "sad": 0.75, "angry": 0.6, "determined": 0.7, "smile": 0.25, "shout": 1.2}.get(expr, 1.0)
    for ex in (1.4, 5.6):
        _ell(ctx, ex, -1.5, 1.7, 1.5 * hh, SCLERA, edge=DARK, ew=0.35)
        _ell(ctx, ex + 0.2, -1.5, 1.0, 1.05 * hh, DARK)
        _ell(ctx, ex + 0.5, -1.9 - 0.2 * hh, 0.35, 0.35, (1, 1, 1), 0.9)
        if expr in ("angry", "determined"):
            _stroke(ctx, [(ex - 1.7, -2.9), (ex + 1.7, -2.0)], 1.2, DARK)
        elif expr == "sad":
            _stroke(ctx, [(ex - 1.6, -2.0), (ex + 1.6, -2.9)], 0.9, DARK)
        elif expr == "smile":
            _curve(ctx, (ex - 1.5, -1.2), (ex - 0.5, -2.6), (ex + 0.5, -2.6), (ex + 1.5, -1.2), 0.7, DARK)
    # mũi và nếp nhăn
    _stroke(ctx, [(3.6, -1.2), (3.9, 1.6), (3.1, 2.0)], 0.8, shade(skin, 0.6))
    if expr in ("angry", "determined", "sad"):
        _curve(ctx, (2.0, 0.6), (1.4, 2.4), (1.6, 3.8), (2.4, 4.4), 0.7, shade(skin, 0.5))
        _curve(ctx, (7.4, 0.6), (8.0, 2.4), (7.8, 3.8), (6.8, 4.4), 0.7, shade(skin, 0.5))
    if expr == "smile":
        _curve(ctx, (1.6, 1.6), (1.0, 3.0), (1.2, 4.0), (1.8, 4.6), 0.7, shade(skin, 0.55))
        _curve(ctx, (7.2, 1.6), (7.8, 3.0), (7.6, 4.0), (7.0, 4.6), 0.7, shade(skin, 0.55))
    # râu mép, râu cằm có khối
    _poly(ctx, [(1.6, 4.0), (3.5, 3.3), (5.5, 4.0), (6.1, 4.9), (3.5, 4.3), (0.9, 4.9)], HAIR, outline=False)
    _poly(ctx, [(2.2, 7.2), (4.8, 7.2), (3.5, 10.2)], HAIR, outline=False)
    _mouth(ctx, vis, expr)
    ctx.restore()


# ---------------------------------------------------------------- toàn thân
def _full(ctx, C, anim, ph, expr, vis):
    p = pose(anim, ph, "slash")
    kit = C["kit"]
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]) if not p["sit"] else (0, -28)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 26)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 13, col)
        _seg(ctx, k, f, 11, shade(col, 0.9))
        _circle(ctx, k[0], k[1], 5.5, col, lw=1)
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 12, f[1] - 3), (f[0] + 13, f[1] + 3), (f[0] - 4, f[1] + 3)],
              (0.10, 0.07, 0.05), lw=1.2)

    def arm(a, col):
        e = _pt(sh, a[0], 16)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 10, col)
        _seg(ctx, e, h, 9, col)
        _circle(ctx, h[0], h[1], 4, C["skin"], lw=1)
        return h, a[0] + a[1]

    # bóng đổ của thân lên nền (lệch phải)
    _ell(ctx, hip[0] + 14, 2, 22, 5, (0.05, 0.03, 0.02), 0.18)
    leg(p["legB"], shade(TROUSER, 0.8))
    hB, aB = arm(p["armB"], shade(C["ao"], 0.8))
    _weapon_if(ctx, "glaive", hB, aB, kit, p["flash"], ph)

    _poly(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2),
                (hip[0] + 16, hip[1] + 18), (hip[0] - 16, hip[1] + 18)], C["robe"], lw=1.5)
    torso = [(hip[0] - 13 * n[0], hip[1] - 13 * n[1]), (hip[0] + 13 * n[0], hip[1] + 13 * n[1]),
             (sh[0] + 12 * n[0], sh[1] + 12 * n[1]), (sh[0] - 12 * n[0], sh[1] - 12 * n[1])]
    _lit_poly(ctx, torso, C["armor"], -14, 14, lw=2)
    for t in (0.25, 0.5, 0.75):
        _seg(ctx, mix(torso[0], torso[3], t), mix(torso[1], torso[2], t), 1.0, shade(C["armor"], 0.65), outline=False)
    _pf(ctx, [mix(torso[0], torso[1], 0.35), torso[1], torso[2], mix(torso[3], torso[2], 0.35)],
        (0.10, 0.03, 0.02, 0.28))
    _stroke(ctx, [mix(torso[0], torso[3], 0.1), mix(torso[0], torso[3], 0.9)], 1.2, (1, 0.75, 0.65))
    _seg(ctx, (sh[0] - 12 * n[0], sh[1] - 12 * n[1]), (sh[0] + 12 * n[0], sh[1] + 12 * n[1]), 3, C["vien"], outline=False)
    _seg(ctx, (hip[0] - 13 * n[0], hip[1] - 1), (hip[0] + 13 * n[0], hip[1] - 1), 3.5, C["vien"], outline=False)
    _circle(ctx, sh[0] - 2 * n[0], sh[1] - 3, 9, shade(C["armor"], 1.05), lw=1.5)
    leg(p["legF"], TROUSER)
    _head(ctx, head[0], head[1], 1.15, expr, vis, C)
    arm(p["armF"], C["ao"])
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, C, expr, vis):
    armor = C["armor"]
    ctx.save()
    # bóng đổ của bust lên nền, lệch phải-dưới
    _ell(ctx, 10, 66, 74, 9, (0.05, 0.03, 0.02), 0.22)
    _poly(ctx, [(-11, -52), (11, -52), (12, -36), (-12, -36)], shade(C["skin"], 0.9), lw=1.5)
    _pf(ctx, [(-11, -52), (11, -52), (12, -44), (-12, -44)], (0.15, 0.05, 0.02, 0.35))
    _lit_poly(ctx, [(-46, -38), (46, -38), (66, 64), (-66, 64)], armor, -66, 66, lw=2.2)
    for y in (-14, 6, 26, 46):
        hw = 46 + (y + 38) * 0.196
        _stroke(ctx, [(-hw, y), (hw, y)], 1.3, shade(armor, 0.65))
    _pf(ctx, [(0, -38), (46, -38), (66, 64), (0, 64)], (0.10, 0.03, 0.02, 0.24))
    _stroke(ctx, [(-46, -36), (-64, 60)], 1.5, (1, 0.75, 0.65))
    _poly(ctx, [(-26, -40), (26, -40), (0, -8)], C["robe"], lw=1.5)
    _stroke(ctx, [(-26, -40), (0, -8), (26, -40)], 1.5, C["vien"])
    _stroke(ctx, [(-64, 42), (64, 42)], 3, C["vien"])
    # vai: khối tròn có sáng trái, tối phải, bóng đổ phía dưới
    for vx in (-50, 50):
        _ell(ctx, vx + 3, -26, 17, 17, (0.05, 0.03, 0.02), 0.25)
        _circle(ctx, vx, -32, 17, shade(armor, 1.0), lw=2)
        _ell(ctx, vx - 5, -38, 7, 5, (1, 0.8, 0.7), 0.25)
        _ell(ctx, vx + 6, -26, 8, 8, shade(armor, 0.6), 0.35)
    _head(ctx, 0, -66, 2.7, expr, vis, C)
    ctx.restore()


# ---------------------------------------------------------------- API
def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    kit = kit or {}
    C = _palette(kit)
    ph = ph % 1.0
    expr = expr if expr in EXPRS else "neutral"
    vis = mouth if mouth in VISEMES else "X"
    if view == "bust":
        _bust(ctx, C, expr, vis)
        return
    # bóng tiếp đất lệch phải theo nguồn sáng trên-trái, hai lớp đậm dần ở tâm
    for sx, sy in ((46, 7), (26, 4)):
        ctx.save()
        ctx.translate(8, 0)
        ctx.scale(sx, sy)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        ctx.set_source_rgba(0.05, 0.03, 0.02, 0.22)
        ctx.fill()
    _full(ctx, C, anim, ph, expr, vis)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
