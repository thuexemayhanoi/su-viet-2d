# -*- coding: utf-8 -*-
"""NV072 - Tông Đản, tướng đạo bộ binh nhà Lý (năm 1075).
Khăn chàm, cầm đao, cưỡi ngựa. Vẽ bằng cairo theo kiểu cắt giấy (cutout).
Ánh sáng: nguồn chính từ phía trên-trái. Chỉ dùng math và engine.rig. Không chữ Latin trên trang phục."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV072", "ten": "Tông Đản", "height": 1.0}
CAPE_HEX = "#7B241C"          # màu áo choàng theo series bible

TAU = math.tau
CHAM = (0.16, 0.20, 0.36)     # khăn chàm
CHAM_HI = (0.30, 0.37, 0.56)  # ánh sáng trên khăn (phía nguồn sáng)
HORSE = (0.40, 0.27, 0.17)
MANE = (0.10, 0.07, 0.05)
STEEL = (0.80, 0.80, 0.82)
WOOD = (0.42, 0.28, 0.15)
DARK = (0.12, 0.08, 0.06)
BROW = (0.08, 0.05, 0.03)
TEETH = (0.96, 0.94, 0.86)
MOUTH_IN = (0.28, 0.06, 0.05)
SHADOW_SK = (0.0, 0.0, 0.0)
EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")
VISEMES = ("X", "A", "E", "I", "O", "U", "F")


def _cols(kit):
    ao = hex2rgb(kit.get("mau_ao", "#C62828"))
    return {
        "ao": ao,
        "ao_hi": mix(ao, (1, 0.95, 0.85), 0.18),   # vùng được chiếu sáng
        "ao_lo": shade(ao, 0.72),                  # vùng khuất sáng
        "giap": hex2rgb(kit.get("mau_giap", "#8D6E63")),
        "vien": hex2rgb(kit.get("mau_vien", "#FFD600")),
        "da": hex2rgb(kit.get("mau_da", "#C68E5A")),
        "cape": shade(hex2rgb(CAPE_HEX), 0.80),    # tối hơn áo để tách lớp
        "cape_lo": shade(hex2rgb(CAPE_HEX), 0.55),
    }


def _ell(ctx, x, y, rx, ry, rgb, lw=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    if lw:
        ctx.set_source_rgb(*rgb); ctx.fill_preserve()
        ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    else:
        ctx.set_source_rgb(*rgb); ctx.fill()


def _shadow(ctx, x, y, rx, ry, a=0.30):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.0, 0.0, 0.0, a); ctx.fill()


def _bob(anim, ph):
    if anim in ("walk", "run", "attack"):
        return (5 if anim != "walk" else 2) * abs(math.sin(TAU * ph))
    return 1.0 * math.sin(TAU * ph) if anim == "idle" else 0.0


# ---------------------------------------------------------------- mặt
def _mouth(ctx, x, y, vis, expr):
    """Khẩu hình tiếng Việt (cỡ lớn hơn để đọc ở kích thước nhỏ)."""
    corner = {"smile": -1.6, "sad": 1.4, "angry": 0.5, "fear": 0.2}.get(expr, 0.0)
    if vis == "A":   # mở rộng, lộ răng trên
        _ell(ctx, x, y, 3.2, 3.8, MOUTH_IN, lw=0.7)
        _poly(ctx, [(x - 2.6, y - 2.8), (x + 2.6, y - 2.8), (x + 2.2, y - 1.2), (x - 2.2, y - 1.2)], TEETH, outline=False)
    elif vis == "E":
        _ell(ctx, x, y, 4.2, 2.0, MOUTH_IN, lw=0.6)
        _seg(ctx, (x - 3.8, y), (x + 3.8, y), 0.8, TEETH, outline=False)
    elif vis == "I":
        _poly(ctx, [(x - 4.4, y - 1.6 + corner * 0.3), (x + 4.4, y - 2.0 + corner * 0.3),
                    (x + 3.0, y + 1.2), (x - 3.0, y + 1.2)], MOUTH_IN, lw=0.6)
    elif vis == "O":
        _ell(ctx, x, y, 2.8, 3.2, MOUTH_IN, lw=0.7)
    elif vis == "U":
        _ell(ctx, x, y, 1.8, 1.9, MOUTH_IN, lw=0.9)
    elif vis == "F":   # răng trên chạm môi dưới
        _poly(ctx, [(x - 3.0, y - 2.0), (x + 3.0, y - 2.0), (x + 3.0, y - 0.2), (x - 3.0, y - 0.2)], TEETH, lw=0.6)
        _poly(ctx, [(x - 2.6, y - 0.2), (x + 2.6, y - 0.2), (x + 2.2, y + 1.3), (x - 2.2, y + 1.2)], (0.70, 0.35, 0.28), lw=0.6)
    else:  # X: ngậm môi (m, b, p) - khép kín có độ dày
        _poly(ctx, [(x - 3.8, y + corner * 0.5), (x, y - 0.6), (x + 3.8, y + corner * 0.7), (x, y + 0.9)], (0.55, 0.22, 0.18), lw=0.6)


def _brows(ctx, expr):
    ex = (2.6, 6.4)
    if expr == "angry":
        pts = [((ex[0] - 2.0, -6.2), (ex[0] + 2.0, -4.4)), ((ex[1] - 2.0, -4.4), (ex[1] + 2.0, -6.2))]
    elif expr in ("sad", "fear"):
        pts = [((ex[0] - 2.0, -4.8), (ex[0] + 2.0, -6.8)), ((ex[1] - 2.0, -6.8), (ex[1] + 2.0, -4.8))]
    elif expr == "shout":
        pts = [((ex[0] - 2.0, -7.0), (ex[0] + 2.0, -7.2)), ((ex[1] - 2.0, -7.2), (ex[1] + 2.0, -7.0))]
    else:
        pts = [((ex[0] - 2.0, -5.8), (ex[0] + 2.0, -6.0)), ((ex[1] - 2.0, -6.0), (ex[1] + 2.0, -5.8))]
    for p, q in pts:
        _seg(ctx, p, q, 1.5, BROW, outline=False)


def _eyes(ctx, expr):
    for x in (2.6, 6.4):
        y = -1.0
        if expr == "smile":
            ctx.arc(x, y + 0.5, 1.2, math.pi * 1.1, math.pi * 1.9)
            ctx.set_line_width(0.8); ctx.set_source_rgb(*DARK); ctx.stroke()
        elif expr == "angry":
            _ell(ctx, x, y + 0.2, 1.5, 0.8, DARK)
        elif expr in ("shout", "fear"):
            _ell(ctx, x, y, 2.0, 2.0, (0.98, 0.96, 0.92), lw=0.5)
            _ell(ctx, x, y, 1.0, 1.1, DARK)
        else:
            _ell(ctx, x, y, 1.0, 1.1, DARK)


def _head(ctx, cx, cy, u, skin, expr, vis):
    """Đầu quay 3/4 sang phải; tâm đầu = gốc nội bộ, bán kính 10. Ánh sáng từ trên-trái."""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(u, u)
    ctx.set_line_width(1.6)
    _circle(ctx, 0, 0, 10, skin, lw=1.6)
    _poly(ctx, [(-7.5, -6.0), (-2.0, -8.6), (-3.0, -5.0), (-6.5, -3.0)], mix(skin, (1, 1, 0.9), 0.35), outline=False)  # vùng sáng trán
    _poly(ctx, [(2.0, 2.0), (9.0, 2.6), (9.4, 8.0), (4.0, 8.4), (-1.0, 6.5)], shade(skin, 0.86), outline=False)  # bóng má phải
    _circle(ctx, -8.5, 1.5, 2.4, skin, lw=1.0)                     # tai
    _seg(ctx, (-8.0, 0.8), (-8.6, 2.6), 0.6, shade(skin, 0.6), outline=False)
    # khăn chàm: vòm đầu + dải trán + hai đuôi buông sau gáy
    _poly(ctx, [(-10.0, -0.5), (-10.4, -5.0), (-4.0, -9.8), (4.0, -10.0), (10.4, -5.0), (10.0, -0.5), (6.0, -4.6), (-6.0, -4.6)],
          CHAM, lw=1.4)
    _poly(ctx, [(-9.6, -3.0), (-6.0, -6.6), (2.0, -8.0), (9.4, -5.4), (9.8, -3.6), (2.0, -6.0), (-6.0, -4.5)], CHAM_HI, lw=0.6)
    _poly(ctx, [(-8.0, -6.0), (-16.0, -4.0), (-20.0, 2.0), (-16.5, 4.5), (-8.5, -1.0)], CHAM, lw=1.2)
    _seg(ctx, (-9.5, -2.5), (-17.0, 0.5), 0.8, CHAM_HI, outline=False)
    _brows(ctx, expr)
    _eyes(ctx, expr)
    _seg(ctx, (5.0, -0.2), (8.0, 2.0), 1.0, shade(skin, 0.70), outline=False)   # sống mũi
    _poly(ctx, [(3.8, 3.4), (9.0, 3.0), (8.6, 4.8), (4.2, 4.6)], DARK, outline=False)   # râu mép
    _poly(ctx, [(5.2, 6.8), (7.8, 6.6), (6.9, 10.0)], DARK, outline=False)              # râu cằm
    _mouth(ctx, 6.0, 5.8, vis, expr)
    ctx.restore()


# ---------------------------------------------------------------- ngựa
def _horse(ctx, c, anim, ph):
    run = anim in ("run", "attack")
    amp = 30 if run else (14 if anim == "walk" else 0)
    bob = _bob("run" if run else anim, ph)
    s = math.sin(TAU * ph)
    dark = shade(HORSE, 0.68)
    body_y = -100 - bob            # tâm thân
    hip_y = body_y + 18            # mép dưới thân (chân bắt đầu từ đây)

    def leg(x, off, col):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, hip_y - 6)
        knee = (x + a * 0.5, -46 - bob * 0.5)
        hoof = (x + a, -3 + 4 * max(0.0, -math.sin(TAU * (ph + off))) * (amp / 30 if amp else 0))
        _seg(ctx, top, knee, 11, col); _seg(ctx, knee, hoof, 8, col)
        _poly(ctx, [(hoof[0] - 5, hoof[1] - 2), (hoof[0] + 7, hoof[1] - 2), (hoof[0] + 7, hoof[1] + 2), (hoof[0] - 5, hoof[1] + 2)],
              DARK, lw=0.8)

    leg(-40, 0.5, dark); leg(40, 0.0, dark)                        # chân xa (tối hơn)
    ctx.move_to(-62, body_y - 6); ctx.curve_to(-90, body_y - 12, -94, body_y + 18 + 4 * s, -86, body_y + 36 + 6 * s)  # đuôi
    ctx.set_line_width(8); ctx.set_source_rgb(*MANE); ctx.stroke()
    _ell(ctx, 0, body_y, 64, 26, HORSE, lw=2.0)                    # thân
    _ell(ctx, -18, body_y - 12, 30, 9, shade(HORSE, 1.12), lw=0)   # ánh sáng lưng
    _poly(ctx, [(34, body_y - 12), (58, body_y - 56), (76, body_y - 50), (60, body_y)], HORSE, lw=2.0)    # cổ
    _poly(ctx, [(58, body_y - 58), (96, body_y - 40), (98, body_y - 26), (74, body_y - 28)], HORSE, lw=2.0)  # đầu
    _poly(ctx, [(56, body_y - 60), (60, body_y - 70), (66, body_y - 58)], HORSE, lw=1.2)                  # tai
    _circle(ctx, 86, body_y - 38, 2.0, DARK, outline=False)        # mắt
    _seg(ctx, (42, body_y - 20), (62, body_y - 56), 6, MANE)       # bờm
    _seg(ctx, (60, body_y - 52), (50, body_y - 40), 3, MANE, outline=False)
    leg(-34, 0.0, HORSE); leg(46, 0.5, HORSE)                      # chân gần
    # yên và vải yên màu choàng
    _poly(ctx, [(-28, body_y - 22), (22, body_y - 22), (18, body_y - 8), (-24, body_y - 8)], c["cape"], lw=1.2)
    _seg(ctx, (-28, body_y - 12), (22, body_y - 12), 2.5, c["vien"], outline=False)


# ---------------------------------------------------------------- người cưỡi (gốc = hông)
def _rider(ctx, c, anim, ph, expr, vis, hip):
    run = anim in ("run", "attack")
    lean = 8 if run else 0
    bounce = 2.0 * abs(math.sin(TAU * ph)) if run else 0.0
    sh = _pt(hip, 180 - lean, 30)
    head = _pt(sh, 180 - lean, 13)
    n = (sh[0] - hip[0], sh[1] - hip[1]); ln = math.hypot(*n); n = (n[0] / ln, n[1] / ln)
    perp = (-n[1], n[0])
    pants = shade(c["ao"], 0.55)

    def leg(k, f, col):
        _seg(ctx, hip, k, 10, col); _seg(ctx, k, f, 9, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 7, f[1] - 2), (f[0] + 7, f[1] + 3), (f[0] - 3, f[1] + 3)], DARK, lw=0.8)

    leg((hip[0] + 15, hip[1] + 12), (hip[0] + 24, hip[1] + 30), shade(pants, 0.7))   # chân xa (khuất sáng)
    # tay xa + cánh choàng
    _poly(ctx, [(sh[0] - 6, sh[1]), (sh[0] + 2, sh[1] + 2), (hip[0] - 4, hip[1] + 20), (hip[0] - 26, hip[1] + 14)], c["cape"], lw=1.4)
    _seg(ctx, (sh[0] - 3, sh[1] + 6), (sh[0] - 8, sh[1] + 22), 6, c["ao_lo"])
    # thân: phần sáng bên trái, khuất sáng bên phải
    torso = [(hip[0] - 10 * perp[0], hip[1] - 10 * perp[1]), (hip[0] + 10 * perp[0], hip[1] + 10 * perp[1]),
             (sh[0] + 9 * perp[0], sh[1] + 9 * perp[1]), (sh[0] - 9 * perp[0], sh[1] - 9 * perp[1])]
    _poly(ctx, torso, c["ao"], lw=1.6)
    _poly(ctx, [(sh[0] - 9 * perp[0], sh[1] - 9 * perp[1]), (sh[0], sh[1] + 1), (hip[0] - 8 * perp[0], hip[1] - 8 * perp[1]),
                (hip[0] - 4 * n[0], hip[1] - 4 * n[1])], c["ao_hi"], outline=False)         # vùng sáng
    _poly(ctx, [(sh[0] + 9 * perp[0], sh[1] + 9 * perp[1]), (sh[0], sh[1] + 1), (hip[0] + 10 * perp[0], hip[1] + 10 * perp[1]),
                (hip[0] + 4 * n[0], hip[1] + 4 * n[1])], c["ao_lo"], outline=False)         # bóng khuất
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    _poly(ctx, [(mid[0] - 9 * perp[0] + 2, mid[1] - 9 * perp[1]), (mid[0] + 9 * perp[0] + 2, mid[1] + 9 * perp[1]),
                (sh[0] + 8 * perp[0], sh[1] + 8 * perp[1]), (sh[0] - 8 * perp[0], sh[1] - 8 * perp[1])], c["giap"], lw=1.2)
    _seg(ctx, (mid[0] - 8 * perp[0], mid[1] - 8 * perp[1] + 4), (mid[0] + 8 * perp[0], mid[1] + 8 * perp[1] + 4),
         2.0, c["vien"], outline=False)
    _poly(ctx, [(hip[0] - 11, hip[1] - 1), (hip[0] + 11, hip[1] - 1), (hip[0] + 13, hip[1] + 9), (hip[0] - 13, hip[1] + 9)],
          shade(c["ao"], 0.9), lw=1.2)
    _seg(ctx, (hip[0] - 11, hip[1] - 1), (hip[0] + 11, hip[1] - 1), 3, c["vien"], outline=False)
    leg((hip[0] + 17, hip[1] + 13), (hip[0] + 26, hip[1] + 30), pants)                  # chân gần
    _head(ctx, head[0], head[1] - bounce, 1.0, c["da"], expr, vis)
    # tay gần + đao
    ang = 205.0
    if anim == "attack":
        if ph < 0.35:
            ang = 205.0
        elif ph < 0.65:
            t = (ph - 0.35) / 0.30; t = t * t * (3 - 2 * t)
            ang = 205.0 - 120.0 * t
        else:
            t = (ph - 0.65) / 0.35
            ang = 85.0 + 120.0 * t
    elif run:
        ang = 205.0 + 6.0 * math.sin(TAU * ph)
    hand = (sh[0] + 12, sh[1] + 18)
    elbow = (sh[0] + 9, sh[1] + 10)
    _seg(ctx, sh, elbow, 8, c["ao"]); _seg(ctx, elbow, hand, 7, c["ao"])
    _circle(ctx, hand[0], hand[1], 3.4, c["da"], lw=1.0)
    _glaive(ctx, hand, ang, c)


def _glaive(ctx, hand, w, c):
    a = math.radians(w)
    d = (math.sin(a), math.cos(a)); nrm = (-d[1], d[0])
    butt = (hand[0] - d[0] * 40, hand[1] - d[1] * 40)
    tip = (hand[0] + d[0] * 64, hand[1] + d[1] * 64)
    _seg(ctx, butt, tip, 3.4, WOOD)
    b0 = (hand[0] + d[0] * 46, hand[1] + d[1] * 46)
    _circle(ctx, b0[0], b0[1], 2.6, c["vien"], outline=False)     # vòng đồng vàng
    _poly(ctx, [(b0[0] + nrm[0] * 2.5, b0[1] + nrm[1] * 2.5),
                (b0[0] + nrm[0] * 14 + d[0] * 14, b0[1] + nrm[1] * 14 + d[1] * 14),
                (b0[0] + d[0] * 40 + nrm[0] * 4, b0[1] + d[1] * 40 + nrm[1] * 4),
                (b0[0] - nrm[0] * 1.5, b0[1] - nrm[1] * 1.5)], STEEL, lw=1.4)
    _seg(ctx, (b0[0] + nrm[0] * 3, b0[1] + nrm[1] * 3), (b0[0] + nrm[0] * 10 + d[0] * 12, b0[1] + nrm[1] * 10 + d[1] * 12),
         1.0, (0.95, 0.95, 0.98), outline=False)    # sống sáng trên lưỡi


# ---------------------------------------------------------------- nửa người (cận cảnh)
def _bust(ctx, c, anim, ph, expr, vis):
    br = 1.2 * math.sin(TAU * ph) if anim == "idle" else 0.0
    # bóng đổ xuống nền (nguồn sáng trên-trái -> bóng lệch phải, dưới)
    _shadow(ctx, 14, 60, 82, 9, 0.25)
    _poly(ctx, [(-74, -18), (-44, -46), (44, -46), (74, -18), (76, 52), (-76, 52)], c["cape"], lw=2.5)   # cánh choàng
    _poly(ctx, [(-74, -18), (-44, -46), (-30, -40), (-62, 8)], shade(c["cape"], 1.2), outline=False)     # ánh sáng cạnh choàng
    # cổ + bóng dưới cằm (đầu che một phần)
    _poly(ctx, [(-11, -44), (11, -44), (13, -18), (-13, -18)], c["da"], lw=2.0)
    _poly(ctx, [(-11, -44), (11, -44), (11, -36), (-11, -36)], shade(c["da"], 0.70), outline=False)
    _poly(ctx, [(-56, -22 + br), (-22, -40), (-10, -44), (10, -44), (22, -40), (56, -22 + br), (60, 52), (-60, 52)], c["ao"], lw=2.5)
    _poly(ctx, [(-56, -22 + br), (-22, -40), (-14, -34), (-40, -14 + br)], c["ao_hi"], outline=False)  # vai sáng
    _poly(ctx, [(30, -22 + br), (58, -22 + br), (60, 52), (34, 52)], c["ao_lo"], outline=False)        # bóng phải
    _poly(ctx, [(-34, -24 + br), (0, -8), (34, -24 + br), (30, 14), (0, 22), (-30, 14)], c["giap"], lw=2.2)  # giáp ngực
    _seg(ctx, (-34, -24 + br), (0, -8), 3.4, c["vien"], outline=False)
    _seg(ctx, (34, -24 + br), (0, -8), 3.4, c["vien"], outline=False)
    _poly(ctx, [(-30, 12), (-10, 16), (-26, 6)], mix(c["giap"], (1, 1, 1), 0.25), outline=False)     # ánh sáng trên giáp
    # vai giáp (dẹt, ôm theo vai)
    _poly(ctx, [(-66, -34 + br), (-40, -44 + br), (-38, -20 + br), (-62, -14 + br)], c["giap"], lw=2.2)
    _poly(ctx, [(66, -34 + br), (40, -44 + br), (38, -20 + br), (62, -14 + br)], c["giap"], lw=2.2)
    _seg(ctx, (-60, -30 + br), (-42, -22 + br), 2.4, c["vien"], outline=False)
    _seg(ctx, (60, -30 + br), (42, -22 + br), 2.4, c["vien"], outline=False)
    # bàn tay cầm chuôi đao (cận cảnh chỉ thấy cẳng tay ở đáy)
    _seg(ctx, (-48, 20), (-40, 46), 9, c["ao"]); _circle(ctx, -40, 46, 4.2, c["da"], lw=1.2)
    _head(ctx, 0, -62, 2.6, c["da"], expr, vis)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân trên ngựa, gốc = điểm chạm đất. view="bust": cận cảnh nửa người, gốc = giữa ngực."""
    if expr not in EXPRS:
        expr = "neutral"
    if mouth not in VISEMES:
        mouth = "X"
    c = _cols(kit)
    ctx.save()
    if view == "bust":
        _bust(ctx, c, anim, ph, expr, mouth)
        ctx.restore()
        return
    bob = _bob(anim if anim not in ("die", "dead") else "idle", ph)
    _shadow(ctx, 0, 0, 112, 10, 0.32)
    if anim in ("die", "dead"):
        _horse(ctx, c, "idle", 0.0)
        if anim == "die":
            t = min(1.0, ph * 1.3)
            ctx.translate(-4 - 30 * t, -124 + 60 * t * t)
            ctx.rotate(math.radians(-95 * t))
            _rider(ctx, c, "idle", 0.0, "sad", mouth, (0, 0))
        else:
            ctx.translate(-78, -12)
            ctx.rotate(math.radians(-90))
            _rider(ctx, c, "idle", 0.0, "sad", mouth, (0, 0))
    else:
        _horse(ctx, c, anim, ph)
        _rider(ctx, c, anim, ph, expr, mouth, (-4, -124 - bob))
    ctx.restore()
