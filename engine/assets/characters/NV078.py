# -*- coding: utf-8 -*-
"""NV078 – Thân Cảnh Phúc (Đại Việt, Lý), phò mã và tù trưởng Lạng Châu, 1076–1077.

Trang phục: khăn chàm, áo thổ cẩm nâu đỏ (#6E2C00) có họa tiết vàng, thắt lưng viền vàng kit.
Vũ khí: đao (saber). Ngựa là đạo cụ riêng, không vẽ trong module này.
Hệ tọa độ full: gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
Hệ tọa độ bust: gốc ở giữa ngực, đầu cao khoảng 60 đơn vị.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose, _weapon

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

META = {"id": "NV078", "ten": "Thân Cảnh Phúc", "height": 1.0}

TAU = math.tau
ROBE = hex2rgb("#6E2C00")
ROBE_HI = mix(ROBE, (1, 0.85, 0.6), 0.18)   # tay áo sáng hơn thân để tách hình
INDIGO = (0.12, 0.17, 0.36)
INDIGO_HI = mix(INDIGO, (0.6, 0.7, 1.0), 0.22)
PANTS = (0.14, 0.18, 0.30)
BOOT = (0.15, 0.10, 0.07)
HAIR = (0.08, 0.06, 0.05)
GOLD = hex2rgb("#FFD600")
CREAM = (0.95, 0.90, 0.78)
DARK = (0.10, 0.07, 0.05)
LIP = (0.62, 0.28, 0.24)
TEETH = (0.96, 0.94, 0.88)
EXPR_SET = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")
MOUTH_SET = ("X", "A", "E", "I", "O", "U", "F")


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, cx, cy, rx, ry, rgb):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb); ctx.fill()


def _shadow(ctx, rx=40.0):
    """Bóng đổ dưới chân lệch về phía đối diện nguồn sáng (trên-trái)."""
    ctx.save(); ctx.translate(4, 1.5); ctx.scale(rx, 0.16 * rx / 3)
    ctx.arc(0, 0, 3, 0, TAU); ctx.restore()
    _c(ctx, (0.0, 0.0, 0.0), 0.30); ctx.fill()


def _light(ctx, x0, y0, w, h):
    """Nguồn sáng trên-trái: nửa phải tối, dải sáng mỏng sát mép trái, cạnh sáng dọc."""
    ctx.rectangle(x0 + w * 0.5, y0, w * 0.5 + 1, h)
    _c(ctx, (0, 0, 0), 0.28); ctx.fill()
    ctx.rectangle(x0, y0, w * 0.40, h)
    _c(ctx, (1, 0.95, 0.85), 0.12); ctx.fill()
    ctx.rectangle(x0, y0, 2.5, h)
    _c(ctx, (1, 0.9, 0.6), 0.45); ctx.fill()


def _pattern(ctx, o, u, w, L, half):
    """Họa tiết thổ cẩm: hàng trám vàng xen điểm kem, có viền tối để nổi trên nền."""
    step = 9.0
    for r, t in enumerate((0.12, 0.36, 0.60, 0.84)):
        off = 0.0 if r % 2 == 0 else step / 2
        x = -half + 5 + off
        while x <= half - 4:
            cx = o[0] + u[0] * L * t + w[0] * x
            cy = o[1] + u[1] * L * t + w[1] * x
            k = 3.4
            pts = [(cx + u[0] * k, cy + u[1] * k), (cx + w[0] * k * 0.8, cy + w[1] * k * 0.8),
                   (cx - u[0] * k, cy - u[1] * k), (cx - w[0] * k * 0.8, cy - w[1] * k * 0.8)]
            _poly(ctx, pts, GOLD, outline=False)
            _circle(ctx, cx, cy, 0.9, CREAM, outline=False)
            x += step


def _eye(ctx, hx, hy, R, x, y, expr):
    P = lambda a, b: (hx + a * R, hy + b * R)
    lw = 0.06 * R
    if expr == "smile":                         # mắt cười: vòng cung ngược
        _seg(ctx, P(x - 0.12, y + 0.03), P(x, y - 0.07), lw, DARK, outline=False)
        _seg(ctx, P(x, y - 0.07), P(x + 0.12, y + 0.03), lw, DARK, outline=False)
        return
    rr = (0.12 if expr != "fear" else 0.15) * R
    _ell(ctx, hx + x * R, hy + y * R, rr, rr * 0.82, CREAM)
    _circle(ctx, *P(x + 0.02, y + 0.01), (0.06 if expr != "fear" else 0.045) * R, DARK, outline=False)
    _circle(ctx, *P(x + 0.04, y - 0.02), 0.022 * R, (1, 1, 1), outline=False)
    _seg(ctx, P(x - 0.14, y - 0.08), P(x + 0.13, y - 0.08), lw, DARK, outline=False)   # mí trên
    if expr == "angry":
        _seg(ctx, P(x - 0.14, y - 0.12), P(x + 0.12, y - 0.03), lw * 1.2, DARK, outline=False)
    elif expr == "determined":
        _seg(ctx, P(x - 0.13, y - 0.10), P(x + 0.13, y - 0.10), lw * 1.2, DARK, outline=False)
    elif expr == "sad":
        _seg(ctx, P(x - 0.13, y - 0.02), P(x + 0.12, y - 0.11), lw, DARK, outline=False)
        _seg(ctx, P(x - 0.10, y + 0.08), P(x + 0.08, y + 0.14), 0.02 * R, DARK, outline=False)
    elif expr == "fear":
        _seg(ctx, P(x - 0.14, y - 0.14), P(x + 0.12, y - 0.12), lw * 0.7, DARK, outline=False)


def _mouth(ctx, hx, hy, R, mouth, expr):
    P = lambda a, b: (hx + a * R, hy + b * R)
    mx, my = 0.28, 0.44
    k = 1.3 if expr == "shout" else 1.0
    if mouth == "X":                      # môi khép: m, b, p
        tl = {"smile": -0.06, "sad": 0.06, "angry": 0.02}.get(expr, 0.0)
        _ell(ctx, *P(mx, my + 0.01 + tl * 0.5), 0.17 * R, 0.045 * R, LIP)
        _seg(ctx, P(mx - 0.17, my + tl), P(mx + 0.17, my + tl), 0.045 * R, DARK, outline=False)
    elif mouth == "A":                    # a, ă, â: há to
        _ell(ctx, *P(mx, my), 0.15 * R, 0.19 * k * R, DARK)
        _ell(ctx, *P(mx, my + 0.12), 0.09 * R, 0.05 * R, LIP)
    elif mouth == "E":                    # e, ê
        _ell(ctx, *P(mx, my), 0.20 * R, 0.10 * k * R, DARK)
        _ell(ctx, *P(mx, my + 0.05), 0.15 * R, 0.03 * R, LIP)
    elif mouth == "I":                    # i, y: môi kéo ngang
        _ell(ctx, *P(mx + 0.02, my), 0.23 * R, 0.05 * k * R, DARK)
        _ell(ctx, *P(mx + 0.02, my - 0.03), 0.19 * R, 0.022 * R, TEETH)
    elif mouth == "O":                    # o, ô, ơ: môi tròn
        _ell(ctx, *P(mx, my), 0.12 * R, 0.14 * k * R, LIP)
        _ell(ctx, *P(mx, my), 0.07 * R, 0.09 * k * R, DARK)
    elif mouth == "U":                    # u, ư: môi chu ra
        _ell(ctx, *P(mx + 0.05, my), 0.10 * R, 0.08 * R, LIP)
        _ell(ctx, *P(mx + 0.05, my), 0.05 * R, 0.045 * R, DARK)
    elif mouth == "F":                    # ph, v: răng trên chạm môi dưới
        _ell(ctx, *P(mx, my + 0.05), 0.17 * R, 0.05 * R, DARK)
        _poly(ctx, [P(mx - 0.14, my - 0.04), P(mx + 0.14, my - 0.04),
                    P(mx + 0.14, my + 0.02), P(mx - 0.14, my + 0.02)], TEETH, outline=False)
        _ell(ctx, *P(mx, my + 0.11), 0.12 * R, 0.035 * R, LIP)


def _head(ctx, hx, hy, R, expr, mouth, skin):
    """Tâm đầu = (hx, hy), bán kính R. Hệ đơn vị P(a, b) theo R."""
    P = lambda a, b: (hx + a * R, hy + b * R)
    lw = max(1.0, 0.1 * R)
    skin_sh = shade(skin, 0.78)
    # râu quai nón
    _poly(ctx, [P(-0.58, 0.20), P(-0.25, 0.72), P(0.25, 0.96), P(0.62, 0.55),
                P(0.64, 0.34), P(0.42, 0.62), P(0.18, 0.64), P(-0.10, 0.58), P(-0.42, 0.44)],
          HAIR, outline=False)
    # tai
    _circle(ctx, *P(0.95, 0.05), 0.20 * R, skin_sh, lw=lw * 0.8)
    _circle(ctx, *P(0.98, 0.05), 0.09 * R, shade(skin, 0.6), outline=False)
    # đầu + bóng má
    _circle(ctx, hx, hy, R, skin, lw=lw)
    _circle(ctx, *P(-0.45, 0.22), 0.26 * R, mix(skin, (1, 0.8, 0.6), 0.25), outline=False)
    _circle(ctx, *P(0.55, 0.20), 0.30 * R, skin_sh, outline=False)
    # khăn chàm bọc trán + đuôi khăn
    _poly(ctx, [P(-1.12, 0.10), P(-1.00, -0.62), P(-0.50, -1.02), P(0.20, -1.10), P(0.82, -0.82),
                P(1.04, -0.46), P(1.00, -0.40), P(0.62, -0.58), P(-0.30, -0.56), P(-0.92, -0.18),
                P(-1.06, 0.24)], INDIGO, lw=lw)
    _seg(ctx, P(-0.95, -0.80), P(0.70, -0.92), 0.07 * R, INDIGO_HI, outline=False)
    _poly(ctx, [P(-1.00, -0.22), P(-1.62, 0.02), P(-1.52, 0.34), P(-1.00, 0.14)], INDIGO, lw=lw)
    _poly(ctx, [P(-1.52, 0.34), P(-1.46, 0.62), P(-1.24, 0.46)], INDIGO, lw=lw)
    for a, b in ((-0.62, -0.82), (-0.10, -0.86), (0.40, -0.74), (-1.25, -0.05)):
        _circle(ctx, *P(a, b), 0.07 * R, GOLD, outline=False)
    # lông mày dày, nghiêng theo cảm xúc
    bi = {"angry": 0.16, "sad": -0.12, "fear": -0.14, "shout": -0.10,
          "determined": 0.06, "smile": -0.02}.get(expr, 0.0)
    _seg(ctx, P(-0.44, -0.36), P(-0.08, -0.34 + bi), 0.09 * R, HAIR, outline=False)
    _seg(ctx, P(0.10, -0.34 + bi), P(0.46, -0.36), 0.09 * R, HAIR, outline=False)
    _eye(ctx, hx, hy, R, -0.22, -0.12, expr)
    _eye(ctx, hx, hy, R, 0.26, -0.12, expr)
    # mũi: sống, đầu mũi, lỗ mũi
    _seg(ctx, P(0.10, -0.06), P(0.22, 0.20), 0.06 * R, shade(skin, 0.7), outline=False)
    _seg(ctx, P(0.06, 0.24), P(0.24, 0.24), 0.07 * R, shade(skin, 0.55), outline=False)
    _circle(ctx, *P(0.10, 0.22), 0.025 * R, DARK, outline=False)
    # ria mép và râu cằm
    _poly(ctx, [P(0.12, 0.32), P(0.44, 0.28), P(0.50, 0.36), P(0.30, 0.36), P(0.12, 0.38)], HAIR, outline=False)
    _mouth(ctx, hx, hy, R, mouth, expr)


def _robe_torso_full(hip, sh, lean):
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    return [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
            (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]


def _draw_full(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    p = pose(anim, ph, "slash")
    _shadow(ctx, 44 if not p["rot"] else 60)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    R = 11.0

    def leg(lg, col):
        k = _pt(hip, lg[0], 26)
        f = _pt(k, lg[0] - lg[1], 25)
        _seg(ctx, hip, k, 11, col); _seg(ctx, k, f, 9, col)
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 3), (f[0] + 10, f[1] + 3), (f[0] - 4, f[1] + 3)],
              BOOT, lw=1)

    def arm(a, col, cuff=False):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 8, col); _seg(ctx, e, h, 7, col)
        if cuff:
            _seg(ctx, e, _pt(e, a[0] + a[1], 6), 9, GOLD, outline=False)
        _circle(ctx, h[0], h[1], 3.4, skin, lw=1)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], shade(ROBE, 0.72))
    _weapon_if(ctx, "saber", hB, aB, kit, 0.0, ph)
    leg(p["legB"], shade(PANTS, 0.8))
    torso = _robe_torso_full(hip, sh, lean)
    _poly(ctx, torso, ROBE)
    ctx.save()
    ctx.move_to(*torso[0])
    for q in torso[1:]:
        ctx.line_to(*q)
    ctx.close_path(); ctx.clip()
    u = ((sh[0] - hip[0]) / 30.0, (sh[1] - hip[1]) / 30.0)
    _pattern(ctx, hip, u, (-u[1], u[0]), 30.0, 10.0)
    _light(ctx, -14, -90, 28, 100)
    ctx.restore()
    _poly(ctx, [(sh[0] - 4, sh[1] + 2), (sh[0] + 6, sh[1] + 1), (sh[0] + 4, sh[1] + 8)], shade(skin, 0.9), lw=1)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    _seg(ctx, (mid[0] - 11, mid[1] + 3), (mid[0] + 11, mid[1] + 3), 3.5, GOLD)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 18),
                (hip[0] - 15, hip[1] + 18)], shade(ROBE, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 14, hip[1] + 17), (hip[0] + 14, hip[1] + 17), 2, GOLD, outline=False)
    leg(p["legF"], PANTS)
    _head(ctx, head[0], head[1], R, expr, mouth, skin)
    arm(p["armF"], ROBE_HI, cuff=True)
    ctx.restore()


def _draw_bust(ctx, kit, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    R = 30.0
    head = (0.0, -52.0)
    _poly(ctx, [(-13, -34), (13, -34), (14, -16), (-14, -16)], shade(skin, 0.8), outline=False)
    # vai tròn, thân cắt dưới ngang 60
    torso = [(-14, -20), (14, -20), (50, -14), (74, -4), (84, 20), (86, 60),
             (-86, 60), (-84, 20), (-74, -4), (-50, -14)]
    _poly(ctx, torso, ROBE, lw=2.2)
    ctx.save()
    ctx.move_to(*torso[0])
    for q in torso[1:]:
        ctx.line_to(*q)
    ctx.close_path(); ctx.clip()
    _pattern(ctx, (0.0, 60.0), (0.0, -1.0), (1.0, 0.0), 68.0, 80.0)
    _light(ctx, -86, -20, 172, 90)
    ctx.restore()
    # tay áo hai bên (tách khối với thân)
    _poly(ctx, [(-74, -4), (-84, 20), (-86, 46), (-70, 46), (-62, 8)], ROBE_HI, lw=2)
    _poly(ctx, [(74, -4), (84, 20), (86, 46), (70, 46), (62, 8)], shade(ROBE_HI, 0.85), lw=2)
    _poly(ctx, [(-86, 40), (-70, 40), (-70, 46), (-86, 46)], GOLD, lw=1)
    _poly(ctx, [(70, 40), (86, 40), (86, 46), (70, 46)], GOLD, lw=1)
    # cổ áo chữ V viền vàng
    _poly(ctx, [(-13, -20), (13, -20), (0, 8)], shade(skin, 0.95), lw=1.2)
    _seg(ctx, (-13, -20), (0, 8), 3.5, GOLD, outline=False)
    _seg(ctx, (13, -20), (0, 8), 3.5, GOLD, outline=False)
    _seg(ctx, (-84, 52), (84, 52), 6, GOLD)
    _head(ctx, head[0], head[1], R, expr, mouth, skin)


def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ NV078.

    view="full": toàn thân, gốc tại điểm chạm đất, quay mặt sang phải.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead.
    expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X (m, b, p) | A (a, ă, â) | E (e, ê) | I (i, y) | O (o, ô, ơ) | U (u, ư) | F (ph, v).
    """
    if expr not in EXPR_SET:
        expr = "neutral"
    if mouth not in MOUTH_SET:
        mouth = "X"
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit, ph, expr, mouth)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
