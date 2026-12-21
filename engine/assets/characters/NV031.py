# -*- coding: utf-8 -*-
"""NV031 - Lý Phật Tử (Vạn Xuân, năm 545–550): tướng họ Lý trẻ, đầy tham vọng.
Cưỡi ngựa hồng, cầm kiếm, áo choàng màu #943126. Vẽ bằng cairo theo kiểu cắt giấy 2D.
Quy ước: gốc = điểm chạm đất (full) hoặc giữa ngực (bust); quay mặt sang phải."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix,
                        OUTLINE, pose, _helmet, _weapon)

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

META = {"id": "NV031", "ten": "Lý Phật Tử", "height": 1.0}

TAU = math.tau
MAU = hex2rgb("#943126")
LIGHT = (1.0, 0.96, 0.85)         # nguồn sáng chính từ trên trái
INK = (0.12, 0.07, 0.05)
SHADOW_A = 0.22

MOUTH = {"X": "closed", "A": "open", "E": "mid", "I": "wide",
         "O": "round", "U": "pout", "F": "teeth"}

EXPR = {
    "neutral":    dict(lift=0.0, brow_in=0.0, eye=1.0, corner=0.0),
    "angry":      dict(lift=-0.2, brow_in=1.8, eye=0.6, corner=-0.9),
    "determined": dict(lift=0.0, brow_in=0.9, eye=0.8, corner=-0.3),
    "sad":        dict(lift=0.2, brow_in=-1.5, eye=0.85, corner=-0.9),
    "shout":      dict(lift=0.9, brow_in=-0.3, eye=1.3, corner=0.2, mouth_k=1.4),
    "smile":      dict(lift=0.0, brow_in=-0.4, eye=0.45, corner=1.0),
    "fear":       dict(lift=1.0, brow_in=-1.3, eye=1.35, corner=-0.2, mouth_k=0.9),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    ctx.fill()


def _palette(kit):
    cloth = hex2rgb(kit.get("mau_ao", "#A1371B"))
    return dict(cloth=cloth, pants=shade(cloth, 0.6),
                armor=hex2rgb(kit.get("mau_giap", "#795548")),
                trim=hex2rgb(kit.get("mau_vien", "#FFD54F")),
                skin=hex2rgb(kit.get("mau_da", "#C68E5A")),
                saddle=hex2rgb(kit.get("mau_co", "#B71C1C")), cloak=MAU)


def _shadow(ctx, w):
    ctx.save()
    ctx.translate(8, 0)
    ctx.scale(1, 0.16)
    ctx.arc(0, 0, w, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, SHADOW_A)
    ctx.fill()


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, col)
    _seg(ctx, e, h, 6, col)
    _seg(ctx, sh, e, 2, shade(col, 1.25), outline=False)       # mảng sáng phía trên
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
    return h, a[0] + a[1]


def _leg(ctx, hip, lg, col, sit):
    if sit:
        k = (hip[0] + 18, hip[1] + 10)
        f = (hip[0] + 20, hip[1] + 34)
    else:
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 9, col)
    _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
          (0.15, 0.10, 0.07), lw=1)


# ---------------------------------------------------------------- ngựa hồng
def _horse(ctx, kit, anim, ph):
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (6 if run else 2) * abs(s)
    amp = 34 if run else 18
    coat = MAU
    dark = shade(MAU, 0.72)
    mane = (0.16, 0.08, 0.05)
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))

    def legs(xs, col, offs):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -70 - bob)
            k = _pt(top, a, 36)
            f = _pt(k, a - (30 if a > 0 else 5), 34)
            _seg(ctx, top, k, 9, col)
            _seg(ctx, k, f, 6, col)
            _poly(ctx, [(f[0] - 4, f[1] - 2), (f[0] + 5, f[1] - 2), (f[0] + 5, f[1] + 3), (f[0] - 4, f[1] + 3)],
                  (0.1, 0.07, 0.05), lw=1)

    legs((-48, 40), dark, (0.5, 0.0))
    ctx.move_to(-70, -92 - bob)
    ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7)
    _c(ctx, mane)
    ctx.stroke()
    ctx.save()
    ctx.translate(-5, -88 - bob)
    ctx.scale(1.0, 0.45)
    ctx.arc(0, 0, 68, 0, TAU)
    ctx.restore()
    _c(ctx, coat)
    ctx.fill_preserve()
    ctx.set_line_width(2)
    _c(ctx, OUTLINE)
    ctx.stroke()
    # bụng tối (mặt khuất sáng) và ánh sáng lưng
    ctx.save()
    ctx.translate(-5, -88 - bob)
    ctx.scale(1.0, 0.45)
    ctx.arc(0, 0, 66, 0, TAU)
    ctx.restore()
    ctx.save()
    ctx.clip()
    _ell(ctx, 8, -62 - bob + 40, 80, 22, (0.35, 0.08, 0.05), 0.45)
    ctx.restore()
    _seg(ctx, (-55, -112 - bob), (-10, -118 - bob), 3, mix(MAU, LIGHT, 0.35), outline=False)
    nod = 4 * s if run else 0
    _poly(ctx, [(40, -100 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], coat)
    _poly(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)], coat)
    _poly(ctx, [(70, -146 - bob + nod), (66, -160 - bob + nod), (77, -148 - bob + nod)], dark, lw=1.2)  # tai
    _seg(ctx, (60, -144 - bob + nod), (36, -102 - bob), 6, mane, outline=False)
    _circle(ctx, 74, -136 - bob + nod, 2.2, (0, 0, 0), outline=False)
    _circle(ctx, 92, -119 - bob + nod, 1.4, dark, outline=False)                    # mũi ngựa
    _seg(ctx, (90, -122 - bob + nod), (60, -100 - bob), 1.2, (0.3, 0.2, 0.1), outline=False)  # cương
    legs((-38, 50), coat, (0.0, 0.5))
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)], cloth)
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, trim, outline=False)
    _seg(ctx, (-2, -94 - bob), (2, -76 - bob), 1.5, (0.3, 0.2, 0.1), outline=False)  # dây bàn đạp
    return bob


# ---------------------------------------------------------------- mặt
def _mouth(ctx, shape, x, y, c, k):
    lip = (0.58, 0.26, 0.20)
    dark = (0.22, 0.05, 0.04)
    k *= 1.3
    if shape == "closed":
        ctx.move_to(x - 2.2, y - 0.7 * c)
        ctx.curve_to(x - 0.8, y + 0.6 * c + 0.3, x + 0.8, y + 0.6 * c + 0.3, x + 2.2, y - 0.7 * c)
        ctx.set_line_width(0.9)
        _c(ctx, lip)
        ctx.stroke()
        return
    if shape == "open":
        _ell(ctx, x, y + 0.3, 1.9 * k, 2.3 * k, lip)
        _ell(ctx, x, y + 0.4, 1.5 * k, 1.9 * k, dark)
        _ell(ctx, x, y + 1.3 * k, 0.9 * k, 0.6 * k, (0.75, 0.3, 0.3))
    elif shape == "mid":
        _ell(ctx, x, y, 2.6 * k, 1.5 * k, lip)
        _ell(ctx, x, y, 2.2 * k, 1.1 * k, dark)
        _poly(ctx, [(x - 1.8, y - 1.0 * k), (x + 1.8, y - 1.0 * k), (x + 1.5, y - 0.2), (x - 1.5, y - 0.2)],
              (0.97, 0.95, 0.9), outline=False)
    elif shape == "wide":
        _ell(ctx, x, y, 3.3 * k, 1.0 * k, lip)
        _ell(ctx, x, y, 2.9 * k, 0.6 * k, (0.97, 0.95, 0.9))
        _seg(ctx, (x - 2.9 * k, y), (x + 2.9 * k, y), 0.4, dark, outline=False)
    elif shape == "round":
        _ell(ctx, x, y, 1.9 * k, 2.0 * k, lip)
        _ell(ctx, x, y, 1.2 * k, 1.3 * k, dark)
    elif shape == "pout":
        _ell(ctx, x + 0.8, y, 1.7 * k, 1.7 * k, lip)
        _ell(ctx, x + 0.8, y, 0.8 * k, 0.9 * k, dark)
    elif shape == "teeth":
        _poly(ctx, [(x - 2.2, y - 0.8), (x + 2.2, y - 0.8), (x + 2.2, y + 0.3), (x - 2.2, y + 0.3)],
              (0.98, 0.96, 0.92), outline=False)
        _poly(ctx, [(x - 2.3, y + 0.3), (x + 2.3, y + 0.3), (x + 2.0, y + 1.5), (x - 2.0, y + 1.5)],
              lip, outline=False)


def _face(ctx, expr, mouth):
    e = EXPR.get(expr, EXPR["neutral"])
    lift = e.get("lift", 0.0)
    inn = e.get("brow_in", 0.0)
    ctx.set_line_cap(1)
    by = max(-1.8 - lift, -3.4)
    ctx.set_line_width(1.35)
    _c(ctx, INK)
    ctx.move_to(1.4, by + inn)            # lông mày gần: đầu trong gần sống mũi
    ctx.line_to(5.8, by - 0.2 * inn)
    ctx.stroke()
    ctx.move_to(-1.5, by - 0.1 * inn)
    ctx.line_to(1.2, by + 0.8 * inn)
    ctx.stroke()
    for ex, ey in ((4.3, 0.9), (0.2, 0.9)):
        if expr == "smile":
            ctx.arc(ex, ey + 0.7, 1.2, math.pi * 1.1, math.pi * 1.9)
            ctx.set_line_width(0.8)
            _c(ctx, INK)
            ctx.stroke()
        else:
            ry = 1.35 * e.get("eye", 1.0)
            _ell(ctx, ex, ey, 1.4, ry, (0.97, 0.95, 0.9))
            _ell(ctx, ex + 0.45, ey, 0.85, min(ry, 0.95), INK)
            ctx.set_line_width(0.6)
            _c(ctx, INK)
            ctx.arc(ex, ey, 1.4, math.pi * 1.05, math.pi * 1.95)
            ctx.stroke()
    _c(ctx, INK)                           # mũi
    ctx.set_line_width(0.8)
    ctx.move_to(5.9, 1.2)
    ctx.line_to(6.9, 3.1)
    ctx.line_to(6.0, 3.3)
    ctx.stroke()
    _ell(ctx, 2.4, 3.7, 1.6, 1.0, (0.80, 0.40, 0.32), 0.7)   # má
    # ria mép mỏng của chàng trai trẻ + chút râu cằm
    ctx.set_line_width(0.8)
    _c(ctx, (0.1, 0.07, 0.05))
    ctx.move_to(5.9, 3.9)
    ctx.curve_to(4.8, 4.0, 3.6, 4.3, 2.6, 4.9)
    ctx.stroke()
    _mouth(ctx, MOUTH.get(mouth, "closed"), 4.6, 6.0, e.get("corner", 0.0), e.get("mouth_k", 1.0))
    _poly(ctx, [(3.6, 8.3), (5.6, 8.0), (4.8, 9.6)], (0.1, 0.07, 0.05), outline=False)


def _head(ctx, hx, hy, kit, skin, expr, mouth):
    _circle(ctx, hx, hy, 9.5, skin)
    ctx.save()                                       # mặt tối đổ khối (dưới phải)
    ctx.arc(hx, hy, 9.5, 0, TAU)
    ctx.clip()
    _ell(ctx, hx + 4.5, hy + 5.5, 10.5, 8.5, shade(skin, 0.7), 0.5)
    ctx.restore()
    _circle(ctx, hx - 8.5, hy + 2.5, 4.2, (0.08, 0.06, 0.05), lw=1.2)      # búi tóc sau gáy
    _circle(ctx, hx - 3.3, hy + 2.0, 2.0, shade(skin, 0.85), lw=1)           # tai
    _helmet(ctx, kit.get("mu", "conical_bronze"), hx, hy, kit)
    ctx.save()
    ctx.translate(hx, hy)
    _face(ctx, expr, mouth)
    ctx.restore()


# ---------------------------------------------------------------- toàn thân
def _draw_full(ctx, kit, anim, ph, expr, mouth):
    pal = _palette(kit)
    mounted = anim in ("idle", "walk", "run", "attack")
    p = pose("attack" if anim == "attack" else "idle", ph, "slash") if mounted else pose(anim, ph, "slash")
    _shadow(ctx, 110 if mounted else 58)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    if mounted:
        hb = _horse(ctx, kit, anim, ph)
        hip = (0, -118 - hb)
    else:
        hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    cloth, pants, skin = pal["cloth"], pal["pants"], pal["skin"]

    hB, aB = _arm(ctx, sh, p["armB"], shade(cloth, 0.8), skin)
    _weapon_if(ctx, "saber", hB, aB, kit, 0.0, ph)
    _leg(ctx, hip, p["legB"], shade(pants, 0.85), mounted)

    flutter = 3 * math.sin(TAU * ph) if anim in ("walk", "run") else 0.0
    _poly(ctx, [(sh[0] - 3, sh[1] - 2), (sh[0] + 4, sh[1]),
                (hip[0] - 14, hip[1] + 36), (hip[0] - 36, hip[1] + 30 + flutter)], pal["cloak"], lw=1.6)
    _seg(ctx, (hip[0] - 14, hip[1] + 35), (hip[0] - 36, hip[1] + 29 + flutter), 2, pal["trim"], outline=False)

    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, pal["armor"], lw=1.5)
    for i in (1, 2):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(pal["armor"], 0.7), outline=False)
    _seg(ctx, vest[0], vest[3], 1.8, mix(cloth, LIGHT, 0.3), outline=False)
    _seg(ctx, vest[1], vest[2], 3, shade(pal["armor"], 0.6), outline=False)      # mặt tối bên phải
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2),
                (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, pal["trim"], outline=False)
    _leg(ctx, hip, p["legF"], pants, mounted)

    _head(ctx, head[0], head[1], kit, skin, expr, mouth)
    _arm(ctx, sh, p["armF"], cloth, skin)
    ctx.restore()


# ---------------------------------------------------------------- bán thân
def _draw_bust(ctx, kit, expr, mouth):
    pal = _palette(kit)
    cloth, skin, armor, trim = pal["cloth"], pal["skin"], pal["armor"], pal["trim"]
    ctx.save()
    ctx.scale(3.0, 3.0)
    _poly(ctx, [(-17, -10), (17, -10), (19, 20), (-19, 20)], pal["cloak"], lw=0.8)
    _poly(ctx, [(-3.5, -16), (3.5, -16), (3.5, -9), (-3.5, -9)], skin, outline=False)
    _poly(ctx, [(-13, -10), (13, -10), (15, 20), (-15, 20)], cloth, lw=0.8)
    _poly(ctx, [(-10, -8), (10, -8), (11, 20), (-11, 20)], armor, lw=0.8)
    for xx in (-4, 0, 4):
        _seg(ctx, (xx * 0.9, -6), (xx * 1.05, 18), 0.6, shade(armor, 0.7), outline=False)
    _seg(ctx, (-12, -9), (12, -9), 2.2, trim, outline=False)
    _seg(ctx, (-10, -7), (-11, 18), 1.0, mix(cloth, LIGHT, 0.3), outline=False)
    _seg(ctx, (9.5, -7), (10.5, 18), 2.0, shade(armor, 0.6), outline=False)
    _ell(ctx, 0.5, -10, 5, 2.2, (0.2, 0.08, 0.05), 0.45)                      # bóng cằm trên cổ
    _circle(ctx, 12.5, -7, 4.2, shade(cloth, 1.1), lw=0.8)                    # vai giáp
    _seg(ctx, (12, -3), (16, 12), 4.5, cloth, outline=False)
    _circle(ctx, 16.5, 13, 2.0, skin, lw=0.6)
    _seg(ctx, (16.5, 13), (16.5, 4), 1.6, (0.25, 0.12, 0.08))                  # chuôi kiếm
    _seg(ctx, (14, 5), (19, 5), 1.2, trim, outline=False)
    _head(ctx, 0, -22, kit, skin, expr, mouth)
    ctx.restore()


def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full" | "bust"; anim: idle|walk|run|attack|die|dead; ph 0..1;
    expr: neutral|angry|determined|sad|shout|smile|fear; mouth: X|A|E|I|O|U|F."""
    kit = kit or {}
    ph = float(ph) % 1.0
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in MOUTH:
        mouth = "X"
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _draw_bust(ctx, kit, expr, mouth)
    else:
        if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
            anim = "idle"
        _draw_full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
