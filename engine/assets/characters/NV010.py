# -*- coding: utf-8 -*-
"""NV010 - Thi Sách, lạc tướng Chu Diên, chồng Trưng Trắc. Cutout 2D bằng cairo.

view="full": gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
view="bust": cận cảnh nửa người, gốc giữa ngực, đầu bán kính 30.
Chỉ dùng math, cairo và các hàm tiện ích của engine.rig (không đọc file, không random toàn cục)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose, _weapon

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

META = {"id": "NV010", "ten": "Thi Sách", "height": 1.0}

TAU = math.tau
GREY = hex2rgb("#7F8C8D")          # màu đặc trưng nhân vật: dải thắt lưng, dải khăn
HAIR = (0.07, 0.06, 0.05)
BEARD = (0.20, 0.15, 0.12)         # râu nâu nhạt hơn để không lẫn với khoang miệng
MOUTH_IN = (0.22, 0.07, 0.06)
LIP = (0.66, 0.36, 0.30)
TEETH = (0.96, 0.94, 0.88)
EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")
MOUTHS = ("X", "A", "E", "I", "O", "U", "F")

# độ mở mắt, hai đầu lông mày (trái, phải), độ cong miệng (+ cười, - buồn), độ dày lông mày, độ nheo mí
EXPR_P = {
    "neutral":    dict(eye=3.4, bl=-12, br=-12, c=0.0, bw=1.6, lid=0.0),
    "angry":      dict(eye=2.0, bl=-16, br=-5,  c=-0.5, bw=2.6, lid=1.2),
    "determined": dict(eye=2.0, bl=-11, br=-11, c=0.0, bw=2.8, lid=0.8),
    "sad":        dict(eye=3.0, bl=-6,  br=-18, c=-1.2, bw=1.4, lid=0.3),
    "shout":      dict(eye=4.4, bl=-19, br=-19, c=0.0, bw=2.0, lid=0.0),
    "smile":      dict(eye=1.2, bl=-13, br=-13, c=1.2, bw=1.4, lid=1.0),
    "fear":       dict(eye=4.8, bl=-20, br=-20, c=0.0, bw=1.2, lid=0.0),
}
# Khẩu hình tiếng Việt: (rx, ry) lỗ miệng; mã X = môi khép
VISEME = {"A": (4.8, 6.2), "E": (6.2, 3.8), "I": (7.2, 2.0), "O": (3.4, 3.8),
          "U": (2.8, 3.0), "F": (5.8, 2.2)}
MX, MY = 19.0, 13.0                # tâm miệng trong hệ đầu (r = 30)


def _ell(ctx, x, y, rx, ry, rgb):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgb(*rgb); ctx.fill()


def _lit(ctx, pts, base, lw):
    """Đa giác có khối: mép phải-dưới tối, phần trên-trái sáng (nguồn sáng trên-trái)."""
    n = len(pts)
    cx = sum(p[0] for p in pts) / n; cy = sum(p[1] for p in pts) / n
    _poly(ctx, pts, shade(base, 0.74), outline=False)
    lit = [(cx + (x - cx) * 0.86 - 1.6, cy + (y - cy) * 0.86 - 1.6) for x, y in pts]
    _poly(ctx, lit, base, outline=False)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()


def _lit_circle(ctx, x, y, r, base, lw):
    _circle(ctx, x, y, r, shade(base, 0.74), outline=False)
    _circle(ctx, x - 1.2, y - 1.2, r * 0.9, base, outline=False)
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()


def _ground(ctx, rx=38):
    """Bóng đổ dưới chân, lệch về phải vì nguồn sáng ở trên-trái."""
    ctx.save(); ctx.translate(6, 0); ctx.scale(1, 0.16)
    ctx.arc(0, 0, rx, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.30); ctx.fill()


# ---------------------------------------------------------------- đầu (hệ cục bộ, r = 30)
def _headwrap(ctx, cloth, lw):
    """Khăn đầu rìu: dải ngang trán, đỉnh loe như lưỡi rìu, đuôi khăn buông sau gáy."""
    _poly(ctx, [(-26, -40), (-46, -10), (-52, 2), (-38, -2), (-30, -14)], shade(cloth, 0.8), lw=lw)
    _lit(ctx, [(-31, -20), (31, -20), (30, -10), (-31, -11)], cloth, lw)
    _lit(ctx, [(-31, -22), (-40, -42), (-24, -58), (4, -62), (26, -56), (36, -38), (31, -22)], cloth, lw)
    _seg(ctx, (-30, -16), (29, -16), 2.6, GREY, outline=False)     # dải màu nhân vật
    _seg(ctx, (-22, -50), (-8, -34), 1.6, shade(cloth, 0.65), outline=False)   # nếp gấp
    _seg(ctx, (6, -52), (16, -36), 1.4, shade(cloth, 0.65), outline=False)


def _brows(ctx, P):
    _seg(ctx, (4, P["bl"]), (24, P["br"]), P["bw"], HAIR, outline=False)


def _eyes(ctx, P, expr):
    ey = -5 + (1.0 if expr == "sad" else 0.0)
    for ex in (8, 19):
        _ell(ctx, ex, ey, 2.8, P["eye"] * 0.5 + 0.4, HAIR)
        _ell(ctx, ex - 0.8, ey - P["eye"] * 0.25, 0.8, 0.8, (0.95, 0.95, 0.95))
        if P["lid"] > 0:   # mí sụp nửa trên khi giận, cười, quyết
            _seg(ctx, (ex - 3.2, ey - 0.6), (ex + 3.2, ey - 0.6), 1.2 + P["lid"] * 0.6, shade((0.8, 0.6, 0.5), 0.6), outline=False)


def _mouth(ctx, mouth, expr, P):
    mx, my = MX, MY
    c = P["c"]
    if expr == "shout":
        my += 1.0
    if mouth in VISEME:
        rx, ry = VISEME[mouth]
        if expr == "shout":
            rx *= 1.1; ry *= 1.4
        if expr == "fear":
            ry *= 1.25
        _ell(ctx, mx, my, rx + 1.2, ry + 1.2, LIP)              # môi viền sáng
        if mouth == "F":   # răng trên chạm môi dưới
            _poly(ctx, [(mx - 4, my - ry - 0.5), (mx + 4, my - ry - 0.5), (mx + 4, my - ry + 1.8), (mx - 4, my - ry + 1.8)],
                  TEETH, outline=False)
        _ell(ctx, mx, my, rx, ry, MOUTH_IN)
        if mouth == "U":   # môi chu ra
            ctx.arc(mx, my, rx + 1.2, 0, TAU); ctx.set_line_width(1.0); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
        if ry > 2.6:
            _ell(ctx, mx + 1.2, my + ry * 0.45, rx * 0.5, ry * 0.3, (0.75, 0.35, 0.3))
    else:          # X: môi khép (m, b, p), chỉ đường cong khóe miệng
        ctx.move_to(mx - 7, my - 2 * c)
        ctx.curve_to(mx - 2, my + 2.5 * c, mx + 2, my + 2.5 * c, mx + 7, my - 2 * c)
        ctx.set_line_width(1.6); ctx.set_source_rgb(*OUTLINE); ctx.stroke()


def _head(ctx, skin, cloth, expr, mouth, lw):
    P = EXPR_P.get(expr, EXPR_P["neutral"])
    _circle(ctx, -26, 1, 5.5, shade(skin, 0.8), lw=lw * 0.6)        # tai ở mép profile
    _lit_circle(ctx, 0, 0, 30, skin, lw)
    _circle(ctx, -25.5, 1, 2.2, shade(skin, 0.6), outline=False)    # lỗ tai
    # râu cằm: chỉ dưới đường hàm, không phủ khoang miệng
    _poly(ctx, [(6, 22), (24, 22), (22, 33), (15, 39), (8, 31)], BEARD, lw=1.2)
    _seg(ctx, (9, 19), (22, 19), 2.0, BEARD, outline=False)          # ria mép
    _eyes(ctx, P, expr)
    _brows(ctx, P)
    # sống mũi và cánh mũi
    _seg(ctx, (22, -2), (28, 7), 1.8, shade(skin, 0.68), outline=False)
    _circle(ctx, 27.5, 8, 1.6, shade(skin, 0.68), outline=False)
    _mouth(ctx, mouth, expr, P)
    _headwrap(ctx, cloth, lw)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth, cloth, armor, trim, skin):
    p = pose(anim, ph, "slash")
    lw = 2.0
    hip = (0, -50 - p["bob"]); lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    pants = shade(cloth, 0.6)
    _ground(ctx)
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
        _seg(ctx, mix(k, f, 0.15), mix(k, f, 0.6), 9.5, armor, outline=False)   # xà cạp
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col); _seg(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], shade(cloth, 0.8))
    _weapon_if(ctx, "saber", hB, aB, kit, p["flash"], ph)      # kiếm ở tay sau
    leg(p["legB"], shade(pants, 0.85))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _lit(ctx, torso, cloth, lw)
    _seg(ctx, (sh[0] - 4 * n[0], sh[1] - 4 * n[1]), (sh[0] + 4 * n[0], sh[1] + 4 * n[1]), 3, trim, outline=False)
    _seg(ctx, (hip[0] - 11 * n[0], hip[1] - 6 * n[1]), (hip[0] + 11 * n[0], hip[1] - 6 * n[1]), 4, GREY, outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)],
          shade(cloth, 0.9), lw=1.5)
    leg(p["legF"], pants)
    # bóng đầu đổ xuống cổ (nguồn sáng trên-trái)
    _ellshade = (0, 0, 0, 0.22)
    ctx.set_source_rgba(*_ellshade); ctx.arc(head[0] + 4, sh[1] - 4, 9, 0, TAU); ctx.fill()
    kf = 9.5 / 30.0
    ctx.save(); ctx.translate(*head); ctx.scale(kf, kf)
    _head(ctx, skin, cloth, expr, mouth, 2.0 / kf)
    ctx.restore()
    arm(p["armF"], cloth)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, expr, mouth, cloth, armor, trim, skin):
    lw = 2.0
    # thân: vai tròn, rộng ở vai
    _lit(ctx, [(-50, 2), (-56, -22), (-46, -42), (-20, -50), (20, -50), (46, -42), (56, -22), (50, 2)], cloth, lw)
    # cổ áo chữ V màu viền (kit) và cổ
    _poly(ctx, [(-20, -50), (0, -26), (20, -50), (14, -54), (0, -38), (-14, -54)], trim, lw=1.5)
    _poly(ctx, [(-13, -54), (13, -54), (12, -66), (-12, -66)], shade(skin, 0.9), lw=lw)
    # dải thắt lưng màu nhân vật ở đáy khung
    _seg(ctx, (-52, -6), (52, -6), 7, GREY, outline=False)
    _seg(ctx, (-52, -6), (52, -6), 1.2, OUTLINE, outline=False)
    # tay: vai -> khuỷu -> cổ tay, có khuỷu gập tự nhiên
    _seg(ctx, (-44, -40), (-60, -24), 11, shade(cloth, 0.85))
    _seg(ctx, (-60, -24), (-58, -8), 10, shade(cloth, 0.85))
    _seg(ctx, (44, -40), (60, -26), 11, cloth)
    _seg(ctx, (60, -26), (58, -10), 10, cloth)
    _circle(ctx, -58, -6, 6, skin, lw=1.5)
    _circle(ctx, 58, -8, 6, skin, lw=1.5)
    # bóng đầu đổ xuống cổ
    ctx.set_source_rgba(0, 0, 0, 0.22); ctx.arc(4, -64, 16, 0, TAU); ctx.fill()
    ctx.save(); ctx.translate(0, -88)
    _head(ctx, skin, cloth, expr, mouth, lw)
    ctx.restore()


# ---------------------------------------------------------------- API
def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    if expr not in EXPRS:
        expr = "neutral"
    if mouth not in MOUTHS:
        mouth = "X"
    ph = ph % 1.0
    cloth = hex2rgb(kit.get("mau_ao", "#8D4925"))      # áo nâu theo kit
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))    # xà cạp
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))     # viền đỏ
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth, cloth, armor, trim, skin)
    else:
        if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
            anim = "idle"
        _full(ctx, kit, anim, ph, expr, mouth, cloth, armor, trim, skin)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
