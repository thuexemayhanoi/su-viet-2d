# -*- coding: utf-8 -*-
"""NV106 Triệu Trung: gia tướng người Tống lưu vong (1285), mặc áo Tống xanh #1A5276,
đội mũ Hán, đeo kiếm, cưỡi ngựa. Cắt giấy 2D bằng cairo, nguồn sáng trên-trái."""
import math
from engine.rig import _seg, _poly, _pt, _weapon, pose, hex2rgb, shade, mix, OUTLINE, show_text_upright

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

META = {"id": "NV106", "ten": "Triệu Trung", "height": 1.0}

TAU = math.tau
ROBE = hex2rgb("#1A5276")
HAIR = (0.08, 0.07, 0.07)
BEARD = (0.66, 0.64, 0.61)
HORSE = (0.36, 0.25, 0.16)
LX, LY = -5.0, -4.0
CAP_BLACK = (0.10, 0.10, 0.12)
RIM = (0.88, 0.94, 0.99)
SKIN_LINE = (0.42, 0.22, 0.10)
LIP = (0.56, 0.34, 0.30)
MOUTH_IN = (0.22, 0.10, 0.08)
TEETH = (0.97, 0.95, 0.88)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _pathpts(ctx, pts, ox, oy):
    ctx.move_to(pts[0][0] + ox, pts[0][1] + oy)
    for x, y in pts[1:]:
        ctx.line_to(x + ox, y + oy)
    ctx.close_path()


def _solid(ctx, pts, base, dark, lw=2.0, rim=False):
    _pathpts(ctx, pts, 0, 0); _c(ctx, dark); ctx.fill()
    ctx.save(); _pathpts(ctx, pts, 0, 0); ctx.clip()
    _pathpts(ctx, pts, LX, LY); _c(ctx, base); ctx.fill()
    if rim:
        _poly(ctx, [(pts[0][0] - 3, pts[0][1] - 2), (pts[0][0] + 3, pts[0][1] - 2),
                    (pts[0][0] + 1, pts[0][1] + 40), (pts[0][0] - 3, pts[0][1] + 40)], RIM, outline=False)
    ctx.restore()
    _pathpts(ctx, pts, 0, 0); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _ball(ctx, x, y, r, base, dark, lw=2.0):
    ctx.arc(x, y, r, 0, TAU); _c(ctx, dark); ctx.fill()
    ctx.save(); ctx.arc(x, y, r, 0, TAU); ctx.clip()
    ctx.arc(x + LX * 0.35, y + LY * 0.35, r * 0.98, 0, TAU); _c(ctx, base); ctx.fill()
    ctx.restore()
    ctx.arc(x, y, r, 0, TAU); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _ground_shadow(ctx, w, a=0.40):
    ctx.save(); ctx.translate(6, 0); ctx.scale(1, 0.12)
    ctx.arc(0, 0, w, 0, TAU); ctx.restore()
    _c(ctx, (0.05, 0.04, 0.03), a); ctx.fill()


def _ellipse(ctx, x, y, rx, ry, rgb):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb); ctx.fill()


# ---------------------------------------------------------------- khuôn mặt
BROW = {
    "neutral": (0.0, 0.0), "smile": (-0.12, -0.14), "angry": (0.42, -0.14),
    "determined": (0.22, 0.04), "sad": (-0.34, 0.22), "shout": (0.22, -0.34),
    "fear": (-0.40, -0.44),
}


def _mouth(ctx, mx, my, s, v, expr):
    """X ngậm, A mở lớn, E dẹt rộng, I khe hẹp có răng, O tròn, U chu môi nhỏ, F môi dưới chạm răng."""
    k = {"shout": 1.3, "angry": 0.8, "fear": 1.1}.get(expr, 1.0)
    curl = {"smile": -0.7, "sad": 0.8, "angry": 0.4}.get(expr, 0.0) * s
    if v == "X":
        ctx.move_to(mx - 1.8 * s, my)
        ctx.curve_to(mx - 0.5 * s, my + curl, mx + 0.5 * s, my + curl, mx + 1.8 * s, my)
        ctx.set_line_width(max(2.0, 0.45 * s)); _c(ctx, MOUTH_IN); ctx.stroke()
        return
    if v == "F":
        _poly(ctx, [(mx - 1.6 * s, my - 0.6 * s), (mx + 1.6 * s, my - 0.6 * s),
                    (mx + 1.6 * s, my + 0.05 * s), (mx - 1.6 * s, my + 0.05 * s)], TEETH, lw=0.6)
        _poly(ctx, [(mx - 1.5 * s, my + 0.05 * s), (mx + 1.5 * s, my + 0.05 * s),
                    (mx + 1.1 * s, my + 1.0 * s), (mx - 1.1 * s, my + 1.0 * s)], LIP, lw=1.0)
        return
    if v == "U":
        _ellipse(ctx, mx, my, 1.0 * s, 1.0 * s, LIP)
        _ellipse(ctx, mx, my, 0.5 * s, 0.5 * s, MOUTH_IN)
        return
    ew, eh = {"A": (1.5, 1.9), "E": (2.0, 0.8), "I": (2.0, 0.45), "O": (1.0, 1.4)}.get(v, (1.2, 0.6))
    ew, eh = ew * s, eh * s * k
    _ellipse(ctx, mx, my, ew + 0.8, eh + 0.8, LIP)
    _ellipse(ctx, mx, my, ew, eh, MOUTH_IN)
    if v in ("E", "I", "A") and eh > 0.5 * s:
        _poly(ctx, [(mx - ew * 0.8, my - eh * 0.7), (mx + ew * 0.8, my - eh * 0.7),
                    (mx + ew * 0.8, my - eh * 0.1), (mx - ew * 0.8, my - eh * 0.1)], TEETH, lw=0)
    if expr in ("smile", "sad"):
        _seg(ctx, (mx + ew, my - eh * 0.2), (mx + ew + 2.0, my - eh * 1.6 + curl * 0.4), 1.4, OUTLINE, outline=False)


def _face(ctx, hx, hy, R, skin, expr, mouth, beard):
    dk = shade(skin, 0.78)
    lw_b = max(2.6, 0.26 * R)
    ex, ey = hx + 0.36 * R, hy - 0.12 * R
    _ball(ctx, hx - 0.22 * R, hy + 0.05 * R, 0.22 * R, skin, dk, 1.5)
    _poly(ctx, [(hx + 0.74 * R, hy - 0.02 * R), (hx + 0.94 * R, hy + 0.30 * R),
                (hx + 0.68 * R, hy + 0.36 * R)], dk, lw=1.0)
    _seg(ctx, (hx + 0.58 * R, hy + 0.38 * R), (hx + 0.70 * R, hy + 0.40 * R), 1.4, SKIN_LINE, outline=False)
    inner, outer = BROW.get(expr, (0, 0))
    by = ey - 0.30 * R
    _seg(ctx, (ex - 0.26 * R, by + inner * R), (ex + 0.26 * R, by + outer * R), lw_b, HAIR, outline=False)
    er = 0.17 * R
    if expr == "fear":
        _ball(ctx, ex, ey, er * 1.3, (0.98, 0.97, 0.93), dk, 1.0)
        _ball(ctx, ex + 0.02 * R, ey, 0.07 * R, (0.05, 0.03, 0.02), dk, 0.6)
    else:
        _ball(ctx, ex, ey, er, (0.97, 0.96, 0.92), dk, 1.0)
        _ball(ctx, ex + 0.03 * R, ey + 0.02 * R, 0.09 * R, (0.05, 0.03, 0.02), dk, 0.4)
        lid = {"angry": 0.7, "determined": 0.6, "shout": 0.2, "sad": 0.5, "smile": 0.6}.get(expr, 0.0)
        if lid:
            tilt = -1.0 if expr in ("angry", "determined") else 0.8
            y0 = ey - er * 1.05
            _poly(ctx, [(ex - er * 1.3, y0 - 0.2), (ex + er * 1.3, y0 + tilt * er * lid - 0.2),
                        (ex + er * 1.3, ey - er * 1.5), (ex - er * 1.3, ey - er * 1.5)], skin, outline=False)
            _seg(ctx, (ex - er * 1.3, y0 - 0.2), (ex + er * 1.3, y0 + tilt * er * lid - 0.2), 1.8, OUTLINE, outline=False)
    mx, my = hx + 0.46 * R, hy + 0.60 * R
    s = max(3.0, 0.22 * R)
    _mouth(ctx, mx, my, s, mouth, expr)
    if beard:   # ria mép mảnh nằm trên miệng, trong mặt; râu dê ngắn dưới cằm
        ctx.move_to(mx - 0.30 * R, my - 0.95 * s)
        ctx.curve_to(mx - 0.1 * R, my - 1.5 * s, mx + 0.2 * R, my - 1.5 * s, mx + 0.38 * R, my - 0.9 * s)
        ctx.set_line_width(max(1.8, 0.11 * R)); ctx.set_line_cap(1); _c(ctx, BEARD); ctx.stroke()
        _poly(ctx, [(hx + 0.28 * R, hy + 0.92 * R), (hx + 0.70 * R, hy + 0.86 * R),
                    (hx + 0.56 * R, hy + 1.30 * R), (hx + 0.42 * R, hy + 1.42 * R)], BEARD, lw=1.4)


def _head(ctx, hx, hy, R, kit, expr, mouth, beard):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    _ball(ctx, hx - 0.9 * R, hy - 0.5 * R, 0.42 * R, HAIR, shade(HAIR, 0.7), 1.2)
    _ball(ctx, hx, hy, R, skin, shade(skin, 0.78), 2.0)
    _face(ctx, hx, hy, R, skin, expr, mouth, beard)
    ctx.move_to(hx - 1.2 * R, hy - 0.45 * R)
    ctx.curve_to(hx - 1.1 * R, hy - 1.7 * R, hx + 1.0 * R, hy - 1.75 * R, hx + 1.15 * R, hy - 0.5 * R)
    ctx.close_path(); _c(ctx, CAP_BLACK); ctx.fill_preserve()
    ctx.set_line_width(1.8); _c(ctx, OUTLINE); ctx.stroke()
    _seg(ctx, (hx - 1.25 * R, hy - 0.9 * R), (hx - 2.0 * R, hy - 0.55 * R), max(2.0, 0.2 * R), CAP_BLACK)
    _seg(ctx, (hx - 1.2 * R, hy - 0.44 * R), (hx + 1.15 * R, hy - 0.48 * R), max(2.0, 0.14 * R), trim, outline=False)


# ---------------------------------------------------------------- thân & tay
def _arm(ctx, sh, a, robe, skin, w=8.0):
    e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 14)
    _seg(ctx, sh, e, w + 2, shade(robe, 0.8)); _seg(ctx, e, h, w, robe)
    _ball(ctx, h[0], h[1], 3.4, skin, shade(skin, 0.78), 1.2)
    return e, h, a[0] + a[1]


def _leg(ctx, hip, k, f, col, w=11):
    _seg(ctx, hip, k, w, col); _seg(ctx, k, f, w - 1, col)
    _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 4, f[1] + 3)],
          (0.12, 0.08, 0.06), lw=1)


def _armband(ctx, e, h, trim):
    m = mix(e, h, 0.45)
    _seg(ctx, (m[0] - 5, m[1] - 3), (m[0] + 5, m[1] + 3), 6, trim, outline=False)
    ctx.select_font_face("Noto Serif CJK SC", 0, 1)
    ctx.set_font_size(7)
    ext = ctx.text_extents("殺韃")
    ctx.move_to(m[0] - ext.width / 2, m[1] + 2.5)
    _c(ctx, (0.1, 0.05, 0.03)); show_text_upright(ctx, "殺韃")


def _torso(ctx, hip, lean, armor, trim, sh_scale=1.0):
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    sh = _pt(hip, 180 + lean, 30 * sh_scale)
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _solid(ctx, torso, ROBE, shade(ROBE, 0.55), 2.0, rim=True)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _solid(ctx, vest, armor, shade(armor, 0.55), 1.5)
    _seg(ctx, (sh[0] - 8 * n[0], sh[1] - 8 * n[1] + 1), (sh[0] + 8 * n[0], sh[1] + 8 * n[1] + 1),
         2.5, trim, outline=False)
    _seg(ctx, (hip[0] - 12 * n[0], hip[1] - 2), (hip[0] + 12 * n[0], hip[1] - 2), 3, trim, outline=False)
    return sh


# ---------------------------------------------------------------- ngựa
def _horse(ctx, kit, anim, ph):
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (5 if run else 2) * abs(s)
    amp = 30 if run else 14
    nod = 4 * s if run else 0
    dk = shade(HORSE, 0.62)
    HOOF = (0.10, 0.07, 0.05)
    mane = (0.14, 0.09, 0.06)

    def leg(x, off, col, w=13):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -68 - bob); k = _pt(top, a, 34); f = _pt(k, a - (25 if a > 0 else 4), 30)
        _seg(ctx, top, k, w, col); _seg(ctx, k, f, w - 3, col)
        _seg(ctx, (f[0] - 5, f[1] + 2), (f[0] + 7, f[1] + 2), 5, HOOF, outline=False)

    leg(-45, 0.5, dk); leg(40, 0.0, dk)
    ctx.move_to(-62, -88 - bob); ctx.curve_to(-94, -80, -96, -50 + 5 * s, -86, -34 + 5 * s)
    ctx.set_line_width(9); _c(ctx, mane); ctx.stroke()
    cy = -84 - bob
    # thân: elip tối, vùng sáng cắt theo elip (không còn khối chữ nhật)
    ctx.save(); ctx.translate(-5, cy); ctx.scale(1.0, 0.44); ctx.arc(0, 0, 66, 0, TAU); ctx.restore()
    _c(ctx, dk); ctx.fill()
    ctx.save()
    ctx.translate(-5, cy); ctx.scale(1.0, 0.44); ctx.arc(0, 0, 66, 0, TAU); ctx.restore()
    ctx.save()
    ctx.translate(-5, cy); ctx.scale(1.0, 0.44); ctx.arc(0, 0, 66, 0, TAU)
    ctx.restore()
    ctx.save(); ctx.translate(-5, cy); ctx.scale(1.0, 0.44); ctx.arc(0, 0, 66, 0, TAU); ctx.restore()
    ctx.clip_preserve() if False else None
    ctx.save()
    ctx.translate(-5, cy); ctx.scale(1.0, 0.44); ctx.arc(0, 0, 66, 0, TAU); ctx.restore()
    ctx.new_path()
    ctx.save(); ctx.translate(-5, cy); ctx.scale(1.0, 0.44); ctx.arc(0, 0, 66, 0, TAU)
    ctx.restore()
    ctx.new_path()
    # vùng sáng trên-trái (clip bằng elip)
    ctx.save()
    ctx.save(); ctx.translate(-5, cy); ctx.scale(1.0, 0.44); ctx.arc(0, 0, 66, 0, TAU); ctx.restore()
    ctx.clip()
    _ellipse(ctx, -5 + LX * 2.2, cy + LY * 1.6, 64, 27, HORSE)
    _ellipse(ctx, -5 + LX, cy - 12, 38, 8, mix(HORSE, (1, 1, 1), 0.12))
    ctx.restore()
    ctx.save(); ctx.translate(-5, cy); ctx.scale(1.0, 0.44); ctx.arc(0, 0, 66, 0, TAU); ctx.restore()
    ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    _solid(ctx, [(30, -104 - bob), (56, -146 - bob + nod), (78, -140 - bob + nod), (62, -84 - bob)], HORSE, dk, 2)
    _seg(ctx, (32, -102 - bob), (60, -146 - bob + nod), 7, mane, outline=False)
    _solid(ctx, [(58, -150 - bob + nod), (98, -130 - bob + nod), (92, -112 - bob + nod), (62, -122 - bob + nod)], HORSE, dk, 2)
    _poly(ctx, [(64, -152 - bob + nod), (68, -162 - bob + nod), (74, -150 - bob + nod)], dk, lw=1.5)
    _ball(ctx, 88, -126 - bob + nod, 2.4, (0.05, 0.03, 0.02), (0.05, 0.03, 0.02), 0.2)
    leg(-30, 0.0, HORSE); leg(42, 0.5, HORSE)
    rc = hex2rgb(kit.get("mau_co", "#B71C1C"))
    _solid(ctx, [(-28, -108 - bob), (22, -108 - bob), (17, -92 - bob), (-23, -92 - bob)], rc, shade(rc, 0.6), 1.5)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    dead = anim in ("die", "dead")
    mounted = not dead
    ak = anim if anim in ("attack", "die", "dead") else "idle"
    p = pose(ak, ph, "slash")
    if mounted:
        _ground_shadow(ctx, 96)
        _horse(ctx, kit, anim, ph)
        hip = (-4, -100 - p["bob"])
    else:
        _ground_shadow(ctx, 55)
        hip = (0, -50 - p["bob"])
    ctx.save()
    if dead:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)
    eB, hB, aB = _arm(ctx, sh, p["armB"], ROBE, skin, 9)
    if not dead:
        _weapon_if(ctx, "sword", hB, aB, kit, 0, ph)
    if mounted:
        knee = (hip[0] + 22, hip[1] + 20)
        _leg(ctx, hip, knee, (knee[0] + 2, knee[1] + 22), shade(ROBE, 0.5))
        _seg(ctx, (knee[0] - 2, knee[1] + 24), (knee[0] + 8, knee[1] + 24), 3, (0.25, 0.18, 0.08))
    else:
        k = _pt(hip, p["legB"][0], 25); f = _pt(k, p["legB"][0] - p["legB"][1], 24)
        _leg(ctx, hip, k, f, shade(ROBE, 0.5))
    _solid(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2),
                 (hip[0] + 16, hip[1] + 18), (hip[0] - 16, hip[1] + 18)], shade(ROBE, 0.9), shade(ROBE, 0.55), 1.5)
    sh = _torso(ctx, hip, lean, armor, trim)
    if mounted:
        knee = (hip[0] + 28, hip[1] + 18)
        _leg(ctx, hip, knee, (knee[0] + 2, knee[1] + 24), ROBE)
    else:
        k = _pt(hip, p["legF"][0], 25); f = _pt(k, p["legF"][0] - p["legF"][1], 24)
        _leg(ctx, hip, k, f, shade(ROBE, 0.8))
    _head(ctx, head[0], head[1], 11.5, kit, expr, mouth, True)
    eF, hF, aF = _arm(ctx, sh, p["armF"], ROBE, skin, 9)
    if not dead and "Sát Thát" in (kit.get("ghi_chu") or ""):
        _armband(ctx, eF, hF, trim)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    _solid(ctx, [(-70, 70), (-66, -22), (-30, -36), (30, -36), (66, -22), (70, 70)], ROBE, shade(ROBE, 0.55), 2.5, rim=True)
    _solid(ctx, [(-40, -34), (40, -34), (34, 20), (-34, 20)], armor, shade(armor, 0.55), 2.0)
    _seg(ctx, (-30, -34), (30, -34), 4, trim, outline=False)
    _poly(ctx, [(-14, -36), (14, -36), (0, -12)], shade(ROBE, 1.1), lw=1.5)
    _seg(ctx, (-36, 6), (36, 6), 5, trim, outline=False)
    _poly(ctx, [(-18, -44), (-6, -44), (-10, -30)], skin, lw=1)
    _poly(ctx, [(6, -44), (18, -44), (10, -30)], skin, lw=1)
    _head(ctx, 0, -58, 30, kit, expr, mouth, True)


# ---------------------------------------------------------------- API
def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, cưỡi ngựa; view="bust": cận cảnh.
    expr: neutral|angry|determined|sad|shout|smile|fear; mouth: X|A|E|I|O|U|F."""
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
