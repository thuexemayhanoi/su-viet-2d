# -*- coding: utf-8 -*-
"""CV10 - Cá sấu đầm lầy (đầm Dạ Trạch). Vẽ kiểu cắt giấy 2D bằng cairo.
Nhìn sang phải, gốc = điểm mặt nước dưới thân. Tư thế bơi, thân chìm một phần trong nước.
Nguồn sáng từ trên-trái: gradient sáng phía trên, dải tối ở bụng, bóng đổ lệch về phải, bóng tiếp xúc dưới chân.
Chỉ dùng math, cairo (pycairo) và engine.rig; không đọc file, không random toàn cục."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

TAU = math.tau
META = {"id": "CV10", "ten": "Cá sấu đầm lầy", "height_m": 0.9}

BODY = (0.30, 0.36, 0.22)
LIGHT = mix(BODY, (0.85, 0.88, 0.55), 0.35)
BELLY = mix(BODY, (0.80, 0.74, 0.50), 0.40)
DARK = shade(BODY, 0.62)
DEEP = shade(BODY, 0.45)
TEETH = (0.96, 0.94, 0.86)
EYE = (0.92, 0.78, 0.22)
MOUTH = (0.42, 0.13, 0.11)
WATER = (0.16, 0.33, 0.34)
YC = -26.0
WATER_Y = -14.0

PROF = [(-140, 4, 3.5), (-110, 12, 10), (-70, 21, 17), (-30, 24, 19),
        (10, 25, 19), (50, 22, 16), (78, 18, 12)]
BODY_XS = list(range(-140, 71, 10)) + [78]
HEAD_TOP = [(70, -44), (88, -52), (104, -57), (120, -51), (140, -44), (160, -38), (172, -33)]
HEAD_BOT = [(172, -24), (150, -22), (120, -21), (100, -20), (80, -16), (70, -14)]
SNOUT_TIP = (177, -28)
JAW = [(88, -19), (150, -21), (170, -23), (168, -17), (150, -14), (100, -12), (84, -14)]
JAW_PIVOT = (88, -19)
TEETH_X = (110, 122, 134, 146, 158)
HEAD_WAVE = 0.6


def _prof(x):
    for (x0, t0, b0), (x1, t1, b1) in zip(PROF, PROF[1:]):
        if x <= x1:
            u = (x - x0) / (x1 - x0)
            return t0 + (t1 - t0) * u, b0 + (b1 - b0) * u
    return PROF[-1][1], PROF[-1][2]


def _wave(x, ph, amp):
    """Sóng bơi: biên độ tăng về phía đuôi, pha truyền từ đuôi lên đầu."""
    k = min(1.0, max(0.0, -x / 140.0))
    return amp * (0.2 + 0.8 * k) * math.sin(TAU * ph - 0.025 * x)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _grad_poly(ctx, pts, stops, y0, y1, lw=2.2):
    pat = cairo.LinearGradient(0, y0, 0, y1)
    for t, c in stops:
        pat.add_color_stop_rgb(t, *c)
    _path(ctx, pts)
    ctx.set_source(pat)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()


def _body_pts(ph, amp):
    top, bot, mid = [], [], []
    for x in BODY_XS:
        th, bh = _prof(x)
        o = _wave(x, ph, amp)
        top.append((x, YC + o - th))
        bot.append((x, YC + o + bh))
        mid.append((x, YC + o + bh * 0.2))
    return top, bot, mid


def _tail_pts(ph, tamp):
    """Đuôi thuôn đều: bề rộng giảm tuyến tính về mút, sóng tăng dần về phía mút."""
    n = 11
    cs = []
    for i in range(n):
        t = i / (n - 1)
        x = -128 - 100 * t
        y = YC + tamp * (t ** 1.2) * math.sin(TAU * ph - 2.4 * t)
        cs.append((x, y))
    L, R = [], []
    for i, (x, y) in enumerate(cs):
        a = cs[max(0, i - 1)]
        b = cs[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        t = i / (n - 1)
        w = 9.0 * (1 - t) ** 0.9 + 0.8
        L.append((x + nx * w, y + ny * w))
        R.append((x - nx * w, y - ny * w))
    return L, R


def _head_pts(hd):
    top = [(x, y + hd) for x, y in HEAD_TOP]
    bot = [(x, y + hd) for x, y in HEAD_BOT]
    return top + [(SNOUT_TIP[0], SNOUT_TIP[1] + hd)] + bot


def _leg(ctx, hip, ang, foot_ang, col):
    """Đùi, cẳng có đầu gối; bàn chân có màng (fan ba ngón) và vuốt. Trả về điểm bàn chân."""
    k = _pt(hip, ang, 24)
    f = _pt(k, foot_ang, 20)
    _seg(ctx, hip, k, 15, col)
    _seg(ctx, k, f, 10, col)
    _circle(ctx, k[0], k[1], 7.5, col, lw=1.6)           # đầu gối
    dark = shade(col, 0.6)
    fx, fy = f
    toes = [_pt(f, foot_ang + da, 15) for da in (-38, 0, 38)]
    # màng bàn chân: nối các đầu ngón với gốc
    _poly(ctx, [(fx - 3, fy - 4), toes[0], (toes[1][0], toes[1][1]), toes[2], (fx + 3, fy + 4)], col, lw=1.4)
    for t in toes:
        _seg(ctx, (fx, fy), t, 2.2, dark, outline=False)
        c = _pt(t, foot_ang, 3)
        _circle(ctx, c[0], c[1], 1.3, (0.92, 0.9, 0.8), outline=False)   # vuốt
    return f


def _params(anim, ph):
    base = {"idle": (1.2, 3.0, 6.0), "walk": (6.0, 8.0, 22.0), "run": (12.0, 14.0, 36.0),
            "attack": (7.0, 10.0, 30.0), "die": (3.0, 6.0, 10.0), "dead": (0.5, 2.0, 0.0)}
    amp, tamp, legs = base.get(anim, base["walk"])
    P = dict(amp=amp, tamp=tamp, legs=legs, lunge=0.0, dy=0.0, rot=0.0,
             open=0.0, splash=0.0, closed_eye=False, bob=0.0)
    if anim == "idle":
        P["open"] = 2.0 * math.sin(TAU * ph)
        P["closed_eye"] = 0.46 < ph < 0.52
    elif anim in ("walk", "run"):
        P["bob"] = (2.0 if anim == "walk" else 4.0) * abs(math.sin(TAU * ph))
        P["splash"] = 1.0 if anim == "run" else 0.0
    elif anim == "attack":
        P["splash"] = 1.0
        if ph < 0.4:
            P["lunge"] = 30.0 * ph / 0.4
            P["open"] = 36.0 * ph / 0.4
        elif ph < 0.5:
            P["lunge"] = 30.0
            P["open"] = 36.0 * (1 - (ph - 0.4) / 0.1)
        else:
            P["lunge"] = 30.0 * max(0.0, 1 - (ph - 0.5) / 0.4)
    elif anim == "die":
        P["rot"] = 0.45 * min(1.0, ph * 1.3)
        P["dy"] = 6.0 * ph
        P["open"] = 12.0 * ph
        P["closed_eye"] = ph > 0.6
    elif anim == "dead":
        P["rot"] = 0.7
        P["dy"] = 6.0
        P["open"] = 18.0
        P["closed_eye"] = True
    return P


def _shadow(ctx, lunge):
    """Bóng đổ lệch về phải (nguồn trên-trái): lõi đậm + quầng nhạt."""
    for sc, a, dx in ((1.0, 0.14, 26), (0.72, 0.22, 18)):
        ctx.save()
        ctx.translate(dx + lunge * 0.2, -8)
        ctx.scale(1.0, 0.075)
        ctx.arc(0, 0, 170 * sc, 0, TAU)
        ctx.restore()
        ctx.set_source_rgba(0.05, 0.07, 0.04, a)
        ctx.fill()


def _contact(ctx, x, y):
    ctx.save()
    ctx.translate(x + 3, y + 2)
    ctx.scale(1.0, 0.3)
    ctx.arc(0, 0, 9, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.07, 0.04, 0.30)
    ctx.fill()


def _head(ctx, hd, open_deg, closed_eye):
    _poly(ctx, [(88, -22 + hd), (170, -24 + hd), (168, -17 + hd), (92, -14 + hd)], MOUTH, outline=False)
    _grad_poly(ctx, _head_pts(hd), [(0, LIGHT), (0.5, BODY), (1, DARK)], -58 + hd, -14 + hd, lw=2.2)
    _seg(ctx, (96, -46 + hd), (166, -35 + hd), 1.6, DARK, outline=False)
    _circle(ctx, 173, -33 + hd, 1.8, DARK, outline=False)
    _poly(ctx, [(100, -51 + hd), (120, -51 + hd), (118, -44 + hd), (104, -44 + hd)], DARK, outline=False)
    _circle(ctx, 110, -48 + hd, 4.2, EYE, lw=1.2)
    if closed_eye:
        _seg(ctx, (105, -48 + hd), (115, -48 + hd), 1.8, DARK, outline=False)
    else:
        _poly(ctx, [(110, -52.5 + hd), (111.6, -48 + hd), (110, -43.5 + hd), (108.4, -48 + hd)],
              (0.05, 0.04, 0.02), outline=False)
    px, py = JAW_PIVOT
    ctx.save()
    ctx.translate(px, py + hd)
    ctx.rotate(math.radians(open_deg))
    rel = [(x - px, y - py) for x, y in JAW]
    _poly(ctx, rel, shade(BODY, 1.08), lw=2.0)
    _seg(ctx, (rel[1][0], rel[1][1] + 1), (rel[4][0], rel[4][1] + 1), 1.4, DARK, outline=False)
    for x in TEETH_X:
        bx = x - px
        _poly(ctx, [(bx - 2.6, -1.0), (bx + 2.6, -1.0), (bx, -7.0)], TEETH, lw=0.8)
    ctx.restore()
    for x in TEETH_X:
        y0 = -22.0 + hd
        _poly(ctx, [(x - 2.6, y0), (x + 2.6, y0), (x, y0 + 5.5)], TEETH, lw=0.8)


def _splash(ctx, ph, lunge):
    """Bọt nước sát mặt nước, vẽ TRƯỚC thân để không chồng lên lưng."""
    for i in range(6):
        t = (ph + i / 6.0) % 1.0
        x = -90 + i * 38 + lunge * 0.5
        y = WATER_Y + 2 - 14 * math.sin(math.pi * t)
        _circle(ctx, x, y, 2.2, (0.86, 0.92, 0.88), lw=0.8)


def draw(ctx, kit=None, anim="walk", ph=0.0, rider=None):
    """gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1. rider: hàm vẽ người cưỡi hoặc None."""
    ph = ph % 1.0
    P = _params(anim, ph)
    amp, tamp, legs = P["amp"], P["tamp"], P["legs"]
    ctx.save()

    ctx.translate(P["lunge"], 0)
    _shadow(ctx, P["lunge"])
    if P["splash"]:
        _splash(ctx, ph, P["lunge"])

    ctx.translate(0, P["dy"] - P["bob"])
    if P["rot"]:
        ctx.translate(0, -20)
        ctx.rotate(P["rot"])
        ctx.translate(0, 20)

    hd = _wave(78, ph, amp) * HEAD_WAVE + 2.0 * math.sin(TAU * ph + 0.6) * (1.0 if anim in ("run", "attack") else 0.3)

    # chân xa: đối pha, tối hơn, sau thân; bước lệch pha với sóng thân
    for hx, a0, f0, off in ((40, 35, 60, math.pi), (-80, -40, -70, 0.0)):
        _, bh = _prof(hx)
        hip = (hx, YC + _wave(hx, ph, amp) + bh * 0.5)
        a = legs * math.sin(TAU * ph + off)
        _leg(ctx, hip, a0 + a, f0 + a * 0.9, shade(BODY, 0.7))

    # đuôi
    L, R = _tail_pts(ph, tamp)
    _grad_poly(ctx, L + R[::-1], [(0, LIGHT), (0.6, BODY), (1, DARK)], YC - 14, YC + 14)
    for i in (3, 6, 9):
        _seg(ctx, L[i], R[i], 2.0, DARK, outline=False)

    # gai sống lưng
    for x in (-118, -96, -74, -52, -30, -8, 14, 36, 56):
        th, _ = _prof(x)
        base = YC + _wave(x, ph, amp) - th
        _poly(ctx, [(x - 3.5, base + 2), (x + 3.5, base + 2), (x, base - 7)], DARK, lw=1.2)

    # thân: gradient sáng trên -> bụng tối; dải sáng mép trên; dải tối bụng tạo khối
    top, bot, mid = _body_pts(ph, amp)
    _grad_poly(ctx, top + bot[::-1], [(0, LIGHT), (0.35, BODY), (0.8, DARK), (1, DEEP)], YC - 26, YC + 26)
    hi = [(x, y + 4.5) for x, y in top]
    _poly(ctx, top[:-1] + hi[:-1][::-1], LIGHT, outline=False)
    belly = [(x, y - 5) for x, y in bot]
    _poly(ctx, bot[:-1] + belly[:-1][::-1], shade(BODY, 0.5), outline=False)
    for x in range(-120, 60, 18):
        th, bh = _prof(x)
        o = _wave(x, ph, amp)
        off = 9 if (x // 18) % 2 else 0
        _circle(ctx, x + off, YC + o - th * 0.35, 2.0, DARK, outline=False)
        _circle(ctx, x + off, YC + o + bh * 0.25, 1.6, shade(BODY, 0.5), outline=False)

    # cổ: dải nối thân và đầu
    tx, tyt = top[-1]
    bx, byb = bot[-1]
    neck = [(tx, tyt), (tx + 8, tyt - 1 + hd * 0.5), (70, -44 + hd), (70, -14 + hd), (bx + 8, byb + hd * 0.5), (bx, byb)]
    _grad_poly(ctx, neck, [(0, LIGHT), (0.5, BODY), (1, DARK)], -50, -10, lw=1.8)

    _head(ctx, hd, P["open"], P["closed_eye"])

    # chân gần: sáng, trước thân
    for hx, a0, f0, off in ((40, 35, 60, 0.0), (-80, -40, -70, math.pi)):
        _, bh = _prof(hx)
        hip = (hx, YC + _wave(hx, ph, amp) + bh * 0.5)
        a = legs * math.sin(TAU * ph + off)
        f = _leg(ctx, hip, a0 + a, f0 + a * 1.1, BODY)
        if f[1] > WATER_Y - 4:
            _contact(ctx, f[0], WATER_Y)

    if rider is not None:
        th, _ = _prof(-8)
        seat_y = YC + _wave(-8, ph, amp) - th
        ctx.save()
        ctx.translate(-8, seat_y)
        rider(ctx)
        ctx.restore()

    # phần chìm: phủ màu nước
    ctx.save()
    ctx.rectangle(-260, WATER_Y, 520, 40)
    ctx.clip()
    ctx.set_source_rgba(WATER[0], WATER[1], WATER[2], 0.45)
    _path(ctx, top + bot[::-1])
    ctx.fill()
    _path(ctx, L + R[::-1])
    ctx.fill()
    _path(ctx, _head_pts(hd))
    ctx.fill()
    ctx.restore()

    # mặt nước: vạch mảnh và gợn
    shift = 4.0 * math.sin(TAU * ph)
    _seg(ctx, (-150, WATER_Y), (-140, WATER_Y), 0.8, (0.70, 0.78, 0.70), outline=False)
    _seg(ctx, (150, WATER_Y), (190, WATER_Y), 0.8, (0.70, 0.78, 0.70), outline=False)
    for i, x in enumerate((-96, 6, 118)):
        xx = x + shift * (1 if i % 2 == 0 else -1)
        ctx.set_source_rgba(0.72, 0.80, 0.70, 0.45)
        ctx.set_line_width(1.0)
        ctx.move_to(xx - 18, WATER_Y + 3)
        ctx.line_to(xx + 18, WATER_Y + 3)
        ctx.stroke()

    ctx.restore()
