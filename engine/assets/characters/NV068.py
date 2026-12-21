# -*- coding: utf-8 -*-
"""NV068 - Lưu Trừng, tướng thủy quân nhà Tống (năm 981).
Vẽ kiểu cắt giấy 2D bằng cairo. Gốc tọa độ = điểm chạm đất (view full) hoặc giữa ngực (view bust).
Nguồn sáng chính ở phía trên bên trái (buổi chiều), mặt tối đổ về phải và bóng dưới chân."""
import math
from engine.rig import (pose, _seg, _poly, _circle, _pt, _weapon, _shield, _helmet,
                        hex2rgb, shade, mix, OUTLINE)

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

META = {"id": "NV068", "ten": "Lưu Trừng", "height": 1.0, "mau": "#283747"}

TAU = math.tau
INK = (0.12, 0.07, 0.05)
LIP = (0.55, 0.22, 0.18)
MOUTH_DARK = (0.24, 0.07, 0.06)
TEETH = (0.95, 0.94, 0.90)
BEARD = (0.16, 0.16, 0.18)
BUST_SCALE = 3.1
NAVY_DEFAULT = META["mau"]


def _kc(kit, key, default):
    return hex2rgb(kit.get(key, default)) if kit else hex2rgb(default)


def _navy():
    return hex2rgb(META.get("mau", NAVY_DEFAULT))


def _fill(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _line(ctx, pts, rgb, w, cap=1):
    ctx.set_line_cap(cap)
    ctx.set_line_width(w)
    _fill(ctx, rgb)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _ellipse(ctx, x, y, rx, ry, rgb, outline=False, lw=0.7):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _fill(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _fill(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _shade_clip(ctx, pts, alpha=0.24):
    """Bóng mặt tối: tô tối phần bên phải (xa nguồn sáng) bên trong đa giác."""
    ctx.save()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.clip()
    ctx.rectangle(3, -400, 400, 800)
    ctx.set_source_rgba(0.05, 0.03, 0.08, alpha)
    ctx.fill()
    ctx.restore()


def _light_strip(ctx, pts, rgb, alpha=0.22):
    """Mảng sáng phía trái (hướng nguồn sáng) trong đa giác."""
    ctx.save()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.clip()
    ctx.rectangle(-400, -400, 400 + min(p[0] for p in pts) + 4.5 + (max(p[0] for p in pts) - min(p[0] for p in pts)) * 0.0, 800)
    ctx.set_source_rgba(min(1, rgb[0] + 0.35), min(1, rgb[1] + 0.35), min(1, rgb[2] + 0.35), alpha)
    ctx.fill()
    ctx.restore()


# ---------------------------------------------------------------- khuôn mặt
BROW = {
    "neutral": (-2.6, -2.2), "angry": (-2.4, 0.6), "determined": (-1.6, -1.4),
    "sad": (-2.0, -4.0), "shout": (-3.8, -3.6), "smile": (-2.8, -2.8), "fear": (-3.6, -4.6),
}
EYE_RY = {"neutral": 1.2, "angry": 0.8, "determined": 0.95, "sad": 1.0,
          "shout": 1.7, "smile": 0.0, "fear": 1.8}


def _brows(ctx, hx, hy, expr):
    yo, yi = BROW.get(expr, BROW["neutral"])
    w = 1.7 if expr in ("angry", "determined") else 1.1
    for x0, x1 in ((hx - 0.4, hx + 2.9), (hx + 3.4, hx + 6.8)):
        _line(ctx, [(x0, hy + yo), (x1, hy + yi)], INK, w)


def _eye(ctx, x, y, expr):
    if expr == "smile":
        ctx.set_line_width(1.0)
        _fill(ctx, INK)
        ctx.new_path()
        ctx.arc(x, y + 0.7, 1.6, math.pi * 1.12, math.pi * 1.88)
        ctx.stroke()
        return
    ry = EYE_RY.get(expr, 1.2)
    # tròng trắng để đọc được ở cỡ nhỏ
    _ellipse(ctx, x, y, 1.75, ry + 0.55, (0.96, 0.95, 0.90), outline=True, lw=0.45)
    _ellipse(ctx, x + 0.5, y, 0.95, max(ry, 0.7), INK)
    if ry > 1.1:
        _circle(ctx, x + 0.8, y - 0.5, 0.3, (1, 1, 1), outline=False)
    if expr in ("sad", "determined", "angry"):  # mí trên sụp xuống
        _line(ctx, [(x - 1.9, y - ry - 0.5), (x + 1.9, y - ry + 0.1 + (0.7 if expr == "sad" else 0.0))],
              INK, 0.9)


def _mouth(ctx, mx, my, vis, expr):
    """Khẩu hình tiếng Việt: X ngậm | A | E | I | O | U | F."""
    big = 1.2 if expr == "shout" else 1.0
    if vis == "A":
        _ellipse(ctx, mx, my + 0.8, 2.5 * big, 3.0 * big, MOUTH_DARK, outline=True, lw=0.6)
        _ellipse(ctx, mx + 0.2, my + 2.4 * big, 1.5 * big, 0.8 * big, (0.78, 0.38, 0.34))
        _line(ctx, [(mx - 1.8 * big, my - 1.4 * big), (mx + 1.8 * big, my - 1.4 * big)], TEETH, 0.6)
    elif vis == "E":
        _ellipse(ctx, mx, my, 3.4 * big, 1.7 * big, MOUTH_DARK, outline=True, lw=0.6)
        _line(ctx, [(mx - 2.8, my - 1.4 * big), (mx + 2.8, my - 1.4 * big)], TEETH, 0.7)
    elif vis == "I":
        _line(ctx, [(mx - 3.4, my), (mx + 3.4, my)], LIP, 2.0 * big)
        _line(ctx, [(mx - 2.6, my), (mx + 2.6, my)], MOUTH_DARK, 1.0 * big)
        _line(ctx, [(mx - 2.4, my - 0.4), (mx + 2.4, my - 0.4)], TEETH, 0.5)
    elif vis == "O":
        _ellipse(ctx, mx, my + 0.4, 2.7 * big, 2.5 * big, LIP, outline=True, lw=0.6)
        _ellipse(ctx, mx, my + 0.4, 1.6 * big, 1.5 * big, MOUTH_DARK)
    elif vis == "U":
        _ellipse(ctx, mx, my + 0.2, 1.9, 1.7, LIP, outline=True, lw=0.5)
        _ellipse(ctx, mx, my + 0.2, 0.9, 0.8, MOUTH_DARK)
    elif vis == "F":
        _poly(ctx, [(mx - 2.8, my - 1.2), (mx + 2.8, my - 1.2), (mx + 2.6, my + 0.2), (mx - 2.6, my + 0.2)],
              TEETH, outline=True, lw=0.5)
        _poly(ctx, [(mx - 2.4, my + 0.2), (mx + 2.4, my + 0.2), (mx + 2.2, my + 1.5), (mx - 2.2, my + 1.5)],
              LIP, outline=True, lw=0.5)
    else:  # X: ngậm môi (m, b, p)
        _line(ctx, [(mx - 3.0, my), (mx + 3.0, my)], INK, 1.1)
        _line(ctx, [(mx - 2.0, my + 0.9), (mx + 2.0, my + 0.9)], LIP, 0.7, cap=0)
    corner = {"smile": -1.4, "sad": 1.4, "angry": 1.1, "fear": 0.9}.get(expr, 0.0)
    if corner and vis in ("X", "I", "F"):
        _line(ctx, [(mx - 3.0, my), (mx - 3.4, my + corner)], INK, 0.8)
        _line(ctx, [(mx + 3.0, my), (mx + 3.4, my + corner)], INK, 0.8)


def _head(ctx, hx, hy, kit, expr, mouth):
    skin = _kc(kit, "mau_da", "#D9B38C")
    # khối đầu: nền tối bên phải, mặt sáng lệch trái (nguồn sáng trên-trái)
    _circle(ctx, hx, hy, 9.5, shade(skin, 0.74), lw=1.6)
    _circle(ctx, hx - 1.2, hy - 0.8, 8.6, skin, outline=False)
    # búi tóc sau gáy
    _circle(ctx, hx - 8.6, hy - 4.5, 3.4, BEARD, outline=True, lw=1.2)
    # tai: lùi về phía sau, không viền để không giống con mắt
    _ellipse(ctx, hx - 5.6, hy + 2.6, 1.3, 2.2, shade(skin, 0.82))
    _line(ctx, [(hx - 5.6, hy + 1.4), (hx - 5.4, hy + 3.6)], shade(skin, 0.6), 0.6)
    # lông mày, mắt
    _brows(ctx, hx, hy, expr)
    _eye(ctx, hx + 1.6, hy + 2.6, expr)
    _eye(ctx, hx + 5.4, hy + 2.5, expr)
    # sống mũi
    _line(ctx, [(hx + 6.6, hy + 3.4), (hx + 8.2, hy + 5.2), (hx + 6.9, hy + 5.6)], shade(skin, 0.68), 0.9, cap=0)
    # râu cằm (bên dưới miệng) và ria mép
    _poly(ctx, [(hx + 1.2, hy + 8.2), (hx + 6.4, hy + 7.8), (hx + 5.4, hy + 13.2), (hx + 1.4, hy + 12.6)],
          BEARD, outline=False)
    _line(ctx, [(hx + 1.2, hy + 5.8), (hx + 3.4, hy + 4.9), (hx + 5.8, hy + 5.6)], BEARD, 1.1)
    # miệng
    _mouth(ctx, hx + 3.5, hy + 6.9, mouth, expr)
    # mũ thủy quân (kit)
    _helmet(ctx, kit.get("mu", "pointed_iron") if kit else "pointed_iron", hx, hy, kit or {})


# ---------------------------------------------------------------- chân, tay, thân
def _leg(ctx, hip, lg, col, boot):
    k = _pt(hip, lg[0], 25)
    f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 9, col)
    _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], boot, lw=1)


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, col)
    _seg(ctx, e, h, 6, col)
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
    return h, a[0] + a[1]


def _torso(ctx, hip, sh, lean, cloth, armor, navy, trim):
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    body = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
            (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, body, cloth)
    _shade_clip(ctx, body, 0.20)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    for i in range(1, 4):
        t = i / 4
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(armor, 0.68), outline=False)
    _shade_clip(ctx, vest, 0.22)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2),
                (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3.2, navy, outline=False)
    _seg(ctx, (hip[0] - 12, hip[1] - 3.8), (hip[0] + 12, hip[1] - 3.8), 1.0, trim, outline=False)
    _shade_clip(ctx, [(hip[0] - 15, hip[1] + 16), (hip[0] + 15, hip[1] + 16),
                      (hip[0] + 12, hip[1] - 2), (hip[0] - 12, hip[1] - 2)], 0.18)


# ---------------------------------------------------------------- chế độ toàn thân
def _draw_full(ctx, kit, anim, ph, expr, mouth):
    cloth = _kc(kit, "mau_ao", "#37474F")
    armor = _kc(kit, "mau_giap", "#546E7A")
    trim = _kc(kit, "mau_vien", "#E53935")
    skin = _kc(kit, "mau_da", "#D9B38C")
    navy = _navy()
    pants = shade(navy, 0.95)
    boot = (0.12, 0.10, 0.09)
    p = pose(anim, ph, "slash")
    ctx.save()
    ctx.translate(8, 0)
    ctx.scale(1.0, 0.16)
    ctx.new_path()
    ctx.arc(0, 0, 46, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    hB, aB = _arm(ctx, sh, p["armB"], shade(cloth, 0.8), skin)
    _shield(ctx, kit.get("khien", "rect_wood") if kit else "rect_wood", hB, kit or {})
    _leg(ctx, hip, p["legB"], shade(pants, 0.85), boot)
    _torso(ctx, hip, sh, lean, cloth, armor, navy, trim)
    _leg(ctx, hip, p["legF"], pants, boot)
    _head(ctx, head[0], head[1], kit or {}, expr, mouth)
    hF, aF = _arm(ctx, sh, p["armF"], cloth, skin)
    if anim not in ("die", "dead"):
        _weapon_if(ctx, "saber", hF, aF, kit or {}, 0.0, ph)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh nửa người
def _draw_bust(ctx, kit, expr, mouth, ph):
    cloth = _kc(kit, "mau_ao", "#37474F")
    armor = _kc(kit, "mau_giap", "#546E7A")
    trim = _kc(kit, "mau_vien", "#E53935")
    skin = _kc(kit, "mau_da", "#D9B38C")
    navy = _navy()
    ctx.save()
    ctx.scale(BUST_SCALE, BUST_SCALE)
    breath = 0.5 * math.sin(TAU * ph)
    # cổ
    _poly(ctx, [(-4, -15), (4, -15), (4.5, -6), (-4.5, -6)], shade(skin, 0.9), lw=1)
    # vai: vai phải (xa sáng) tối hơn
    _circle(ctx, -15, -6, 8, cloth)
    _circle(ctx, 15, -6, 8, shade(cloth, 0.82))
    torso = [(-20, 30), (20, 30), (19, -6), (-19, -6)]
    _poly(ctx, torso, cloth)
    _shade_clip(ctx, torso, 0.2)
    # giáp vảy và dây lưng
    vest = [(-14, 30), (14, 30), (14, -4), (-14, -4)]
    _poly(ctx, vest, armor, lw=1.2)
    for y in (2, 10, 18, 26):
        _seg(ctx, (-14, y), (14, y), 0.9, shade(armor, 0.68), outline=False)
    # mảng sáng bên trái giáp
    _poly(ctx, [(-13, 29), (-9, 29), (-9, -3), (-13, -3)], mix(armor, (1, 1, 1), 0.18), outline=False)
    _shade_clip(ctx, vest, 0.22)
    _seg(ctx, (-20, 26), (20, 26), 4, navy, outline=False)
    _seg(ctx, (-19, 24.6), (19, 24.6), 0.9, trim, outline=False)
    _head(ctx, 0, -22 + breath, kit or {}, expr, mouth)
    ctx.restore()


# ---------------------------------------------------------------- điểm vào
def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
       view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X | A | E | I | O | U | F."""
    ph = float(ph) % 1.0
    if expr not in BROW:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    if view == "bust":
        _draw_bust(ctx, kit, expr, mouth, ph)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
