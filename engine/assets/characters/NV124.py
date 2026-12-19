# -*- coding: utf-8 -*-
"""NV124 - Hồ Hán Thương (Hoàng đế nhà Hồ, 1406–1407), kiểu cắt giấy 2D bằng cairo.
Chỉ dùng math, pycairo và engine.rig. Không đọc file, không ngẫu nhiên toàn cục."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

TAU = math.tau
META = {"id": "NV124", "ten": "Hồ Hán Thương", "height": 1.0}

ROBE = hex2rgb("#6C3483")
CAP = (0.09, 0.08, 0.10)
HAIR = (0.08, 0.06, 0.05)
IRON = (0.80, 0.82, 0.86)
BOOT = (0.12, 0.08, 0.06)
LIGHT_DX = 1.0          # nguồn sáng ở trên-trái -> bóng lệch sang phải

EXPR = {
    "neutral":    dict(open=1.00, lo=-2.2, li=-2.2, bo=-2.6, bi=-2.6, cd=0.0, lid=0.6, cheek=0.0),
    "angry":      dict(open=0.70, lo=-0.4, li=-1.8, bo=-4.2, bi=-0.6, cd=0.9, lid=1.2, cheek=0.0),
    "determined": dict(open=0.75, lo=-1.0, li=-1.4, bo=-3.4, bi=-2.0, cd=0.3, lid=0.9, cheek=0.2),
    "sad":        dict(open=1.05, lo=-1.6, li=-2.8, bo=-1.4, bi=-4.2, cd=1.5, lid=0.2, cheek=0.5),
    "shout":      dict(open=1.35, lo=-2.8, li=-2.8, bo=-4.0, bi=-4.0, cd=0.0, lid=0.4, cheek=0.0),
    "smile":      dict(open=0.45, lo=-1.0, li=-1.0, bo=-2.8, bi=-2.8, cd=-1.6, lid=0.8, cheek=0.8),
    "fear":       dict(open=1.30, lo=-2.8, li=-2.8, bo=-1.6, bi=-4.4, cd=0.6, lid=0.1, cheek=0.7),
}

# Khẩu hình (rx, ry, dx)
VISEME = {
    "A": (2.4, 2.9, 0.0),
    "E": (2.7, 1.5, 0.0),
    "I": (2.9, 0.8, 0.0),
    "O": (1.7, 2.0, 0.0),
    "U": (1.0, 1.1, 0.8),
}
LIP = (0.55, 0.22, 0.20)
TEETH = (0.97, 0.96, 0.92)


def _col(kit, key, default):
    return hex2rgb(kit.get(key) or default)


def _rgb(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=0.8):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgb(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _rgb(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, x, y, rx, ry):
    """Bóng đổ dưới chân: hai lớp, lệch sang phải theo nguồn sáng trên-trái."""
    for k, a in ((1.0, 0.16), (0.75, 0.20)):
        ctx.save()
        ctx.translate(x + LIGHT_DX * rx * 0.12 * (1 - k), y)
        ctx.scale(rx * k, ry * k)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        ctx.set_source_rgba(0.05, 0.03, 0.02, a)
        ctx.fill()


def _shaded(ctx, pts, rgb, lw=2.0):
    """Mảng màu: sáng trái-trên, tối phải-dưới, viền sáng (rim) ở mép phải."""
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ctx.save()
    _path(ctx, pts)
    grad = cairo.LinearGradient(min(xs), min(ys), max(xs), max(ys))
    hi = mix(rgb, (1, 1, 1), 0.24)
    lo = shade(rgb, 0.55)
    grad.add_color_stop_rgba(0.0, hi[0], hi[1], hi[2], 1)
    grad.add_color_stop_rgba(0.5, rgb[0], rgb[1], rgb[2], 1)
    grad.add_color_stop_rgba(1.0, lo[0], lo[1], lo[2], 1)
    ctx.set_source(grad)
    ctx.fill_preserve()
    ctx.restore()
    _path(ctx, pts)
    ctx.set_line_width(lw)
    _rgb(ctx, OUTLINE)
    ctx.stroke()


def _mouth(ctx, v, cd, skin):
    """Khẩu hình trong hệ đầu (đơn vị đầu = 10). Tâm miệng (mx, my)."""
    mx, my = 5.2, 4.2
    dark = (0.28, 0.06, 0.06)
    if v == "X":                        # m, b, p: môi khép, có đường môi trên
        _seg(ctx, (mx - 2.4, my + cd * 0.5), (mx + 2.4, my + cd * 0.2), 0.9, OUTLINE, outline=False)
        _ell(ctx, mx, my + 0.4, 2.4, 0.6, LIP)
        _ell(ctx, mx, my - 0.5, 2.0, 0.35, shade(LIP, 1.1))
        return
    if v == "F":                        # ph, v: răng trên chạm môi dưới
        _ell(ctx, mx, my + cd * 0.3, 2.3, 0.85, dark, outline=True, lw=0.6)
        _poly(ctx, [(mx - 1.7, my - 0.9), (mx + 1.7, my - 0.9), (mx + 1.7, my + 0.1), (mx - 1.7, my + 0.1)],
              TEETH, outline=False)
        _ell(ctx, mx, my + 1.0 + cd * 0.3, 2.0, 0.45, LIP)
        return
    rx, ry, dx = VISEME.get(v, (1.8, 0.8, 0.0))
    cy = my + cd * 0.3
    ry = max(0.5, ry * (1.0 - 0.12 * max(cd, 0.0)))
    cx = mx + dx
    if v == "U":                        # u: môi chu ra, lỗ tròn có viền
        _ell(ctx, cx, cy, rx + 0.8, ry + 0.7, LIP, outline=True, lw=0.6)
        _ell(ctx, cx, cy, rx, ry, dark)
        return
    _ell(ctx, cx, cy - 0.3, rx + 0.4, ry + 0.45, shade(LIP, 1.1), outline=True, lw=0.6)   # môi trên dày
    _ell(ctx, cx, cy + 0.2, rx + 0.35, ry + 0.35, LIP, outline=True, lw=0.6)
    _ell(ctx, cx, cy, rx, ry, dark)
    if v == "A":
        _ell(ctx, cx, cy + ry * 0.45, rx * 0.6, ry * 0.3, (0.72, 0.32, 0.30))
    if v == "E":
        _poly(ctx, [(cx - rx * 0.8, cy - ry * 0.9), (cx + rx * 0.8, cy - ry * 0.9),
                    (cx + rx * 0.8, cy - ry * 0.2), (cx - rx * 0.8, cy - ry * 0.2)], TEETH, outline=False)
    if v == "I":
        _poly(ctx, [(cx - rx * 0.8, cy - ry * 0.7), (cx + rx * 0.8, cy - ry * 0.7),
                    (cx + rx * 0.8, cy - ry * 0.1), (cx - rx * 0.8, cy - ry * 0.1)], TEETH, outline=False)
    if v == "O":
        _ell(ctx, cx, cy - ry * 0.4, rx * 0.5, ry * 0.2, (0.42, 0.10, 0.10))


def _face(ctx, cx, cy, r, expr, mouth, skin, gold):
    """Đầu 3/4 quay phải. Hệ đầu: bán kính 10. Có râu dê, tóc mai, mí mắt."""
    c = EXPR.get(expr, EXPR["neutral"])
    if mouth not in VISEME and mouth not in ("X", "F"):
        mouth = "X"
    skin_dark = shade(skin, 0.70)
    ctx.save()
    ctx.translate(cx, cy)
    k = r / 10.0
    ctx.scale(k, k)
    # cánh mũ sau đầu
    _poly(ctx, [(-5, -6), (-13.5, -11), (-14.5, -7.5), (-8, -2)], CAP, lw=0.9)
    _circle(ctx, 0, 0, 10, skin)
    ctx.save()
    ctx.arc(0, 0, 10, 0, TAU)
    ctx.clip()
    ctx.new_path()
    ctx.rectangle(3.5, -12, 12, 24)
    _rgb(ctx, shade(skin, 0.84))
    ctx.fill()
    _ell(ctx, -6.0, -8.0, 5.0, 3.0, mix(skin, (1, 1, 1), 0.25))   # sáng trán
    _ell(ctx, 5.5, 9.0, 6.5, 3.2, shade(skin, 0.68))              # tối cằm
    _ell(ctx, 6.5, -2.0, 2.2, 4.5, shade(skin, 0.78))             # tối má phải
    ctx.restore()
    # tóc mai và râu dê ngắn (riêng cho nhân vật)
    _poly(ctx, [(-4.5, -5.5), (-2.5, -6.2), (-2.0, 1.5), (-4.5, 0.5)], HAIR, lw=0.6)
    _poly(ctx, [(3.0, 6.0), (7.2, 6.4), (8.0, 9.2), (5.0, 12.5), (2.5, 9.5)], HAIR, lw=0.8)
    _ell(ctx, -1.2, 0.8, 1.8, 2.1, skin_dark, outline=True, lw=0.7)      # tai
    # nếp má khi biểu cảm
    if c["cheek"] > 0:
        _seg(ctx, (2.6, 2.0), (3.6, 4.6), 0.6 + c["cheek"] * 0.4, skin_dark, outline=False)
        _seg(ctx, (9.0, 1.8), (8.4, 4.4), 0.6 + c["cheek"] * 0.4, skin_dark, outline=False)
    # mắt: mí trên, lòng trắng, đồng tử, ánh sáng
    for ex in (1.8, 5.6):
        ey = 0.2
        _ell(ctx, ex, ey, 2.1, 1.4 * c["open"], (0.97, 0.95, 0.92), outline=True, lw=0.5)
        _ell(ctx, ex + 0.3, ey, 1.2, 1.3 * c["open"], (0.05, 0.03, 0.02))
        _circle(ctx, ex + 0.8, ey - 0.6, 0.4, (1, 1, 1), outline=False)
        _poly(ctx, [(ex - 2.5, ey - 3.4), (ex + 2.5, ey - 3.4), (ex + 2.5, ey + c["li"]),
                    (ex - 2.5, ey + c["lo"])], skin, outline=False)
        _seg(ctx, (ex - 2.3, ey + c["lo"] + c["lid"] * 0.2), (ex + 2.3, ey + c["li"] + c["lid"] * 0.2), 0.9, OUTLINE, outline=False)
    # lông mày dày
    for ex in (1.8, 5.6):
        _seg(ctx, (ex - 2.3, c["bo"]), (ex + 2.3, c["bi"]), 1.8, HAIR, outline=False)
    # mũi có sáng đầu mũi
    _seg(ctx, (6.8, -0.4), (7.7, 2.0), 1.1, skin_dark, outline=False)
    _seg(ctx, (6.2, 2.3), (7.8, 2.4), 0.8, skin_dark, outline=False)
    _circle(ctx, 7.0, 1.2, 0.35, mix(skin, (1, 1, 1), 0.5), outline=False)
    if expr == "smile":
        _ell(ctx, 4.0, 3.6, 1.4, 0.9, (0.85, 0.45, 0.35))
    _mouth(ctx, mouth, c["cd"], skin)
    # mũ cánh chuồn + dải vàng
    _poly(ctx, [(-10.6, -1.0), (-10.0, -6.5), (-4.0, -11.2), (4.0, -11.6), (9.6, -6.6),
                (10.8, -1.4), (6.0, -3.2), (-6.0, -3.6)], CAP, lw=1.2)
    _seg(ctx, (-9.0, -4.4), (9.0, -4.4), 1.3, gold, outline=False)
    ctx.restore()


def _sword(ctx, h, a, gold):
    d = (math.sin(math.radians(a)), math.cos(math.radians(a)))
    n = (-d[1], d[0])
    tip = (h[0] + d[0] * 46, h[1] + d[1] * 46)
    g = (h[0] + d[0] * 2, h[1] + d[1] * 2)
    _seg(ctx, g, tip, 3, IRON)
    _seg(ctx, (g[0] - n[0] * 7, g[1] - n[1] * 7), (g[0] + n[0] * 7, g[1] + n[1] * 7), 2.5, gold)
    _circle(ctx, h[0] - d[0] * 4, h[1] - d[1] * 4, 2.2, gold)


def _horse(ctx, kit, anim, ph):
    """Ngựa quay mặt phải: bóng lệch, chân có khớp gối, đầu có mõm và lỗ mũi."""
    x0 = -118
    coat = (0.36, 0.25, 0.17)
    dark = shade(coat, 0.70)
    mane = (0.12, 0.08, 0.06)
    walk = anim in ("walk", "run", "attack")
    bob = 2.0 * abs(math.sin(TAU * ph)) if walk else 0.0
    # chân xa (tối)
    for xs, off in ((x0 - 30, 0.0), (x0 + 30, 0.5)):
        a = 16 * math.sin(TAU * (ph + off)) if walk else 0.0
        top = (xs, -78 - bob)
        k = _pt(top, a * 0.5, 30)
        foot = _pt(k, a, 36)
        _seg(ctx, top, k, 9, dark)
        _seg(ctx, k, foot, 6.5, dark)
        _seg(ctx, (foot[0] - 3, foot[1] - 2), (foot[0] + 5, foot[1] - 2), 3.5, BOOT, outline=False)
    # đuôi
    ctx.move_to(x0 - 50, -102 - bob)
    ctx.curve_to(x0 - 78, -96, x0 - 84, -70, x0 - 74, -52 + 3 * math.sin(TAU * ph))
    ctx.set_line_width(6); _rgb(ctx, mane); ctx.stroke()
    # chân gần
    for xs, off in ((x0 - 14, 0.25), (x0 + 14, 0.75)):
        a = 16 * math.sin(TAU * (ph + off)) if walk else 0.0
        top = (xs, -78 - bob)
        k = _pt(top, a * 0.5, 30)
        foot = _pt(k, a, 36)
        _seg(ctx, top, k, 10, coat)
        _seg(ctx, k, foot, 7, coat)
        _seg(ctx, (foot[0] - 3, foot[1] - 2), (foot[0] + 5, foot[1] - 2), 4, BOOT, outline=False)
    # thân
    ctx.save()
    ctx.translate(x0, -100 - bob)
    ctx.rotate(math.radians(-6))
    ctx.scale(56, 24)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _shaded(ctx, [(x0 - 56, -100 - bob), (x0 - 20, -122 - bob), (x0 + 30, -122 - bob),
                  (x0 + 52, -100 - bob), (x0 + 26, -80 - bob), (x0 - 30, -78 - bob)], coat)
    # yên + vải yên
    _poly(ctx, [(x0 - 24, -122 - bob), (x0 + 22, -122 - bob), (x0 + 18, -102 - bob), (x0 - 20, -102 - bob)],
          _col(kit, "mau_co", "#4A148C"))
    _seg(ctx, (x0 - 22, -103 - bob), (x0 + 20, -103 - bob), 2.5, _col(kit, "mau_vien", "#FFD54F"), outline=False)
    # cổ và đầu
    neck = [(x0 + 30, -108 - bob), (x0 + 46, -162 - bob), (x0 + 64, -166 - bob), (x0 + 56, -116 - bob)]
    _poly(ctx, neck, coat)
    _seg(ctx, (x0 + 42, -160 - bob), (x0 + 30, -112 - bob), 5, mane, outline=False)
    head = [(x0 + 52, -170 - bob), (x0 + 76, -174 - bob), (x0 + 94, -150 - bob),
            (x0 + 92, -138 - bob), (x0 + 74, -140 - bob), (x0 + 60, -140 - bob)]
    _poly(ctx, head, coat)
    _poly(ctx, [(x0 + 56, -172 - bob), (x0 + 60, -184 - bob), (x0 + 66, -172 - bob)], dark)
    _circle(ctx, x0 + 70, -158 - bob, 2.0, (0.05, 0.03, 0.02), outline=False)
    _circle(ctx, x0 + 72, -158 - bob - 1, 0.6, (1, 1, 1), outline=False)
    _seg(ctx, (x0 + 88, -146 - bob), (x0 + 80, -142 - bob), 1.5, dark, outline=False)
    _circle(ctx, x0 + 91, -146 - bob, 0.9, (0.05, 0.03, 0.02), outline=False)   # lỗ mũi


def _foot(hip, lg):
    k = _pt(hip, lg[0], 25)
    return _pt(k, lg[0] - lg[1], 24)


def _draw_full(ctx, kit, anim, ph, expr, mouth):
    skin = _col(kit, "mau_da", "#C68E5A")
    gold = _col(kit, "mau_vien", "#FFD54F")
    atk = "slash" if anim == "attack" else "idle"
    p = pose(anim, ph, atk)
    _shadow(ctx, 0, 0, 46, 8)
    _horse(ctx, kit, anim, ph)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    bob, lean = p["bob"], p["lean"]
    hip = (0, -50 - bob)
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 14)
    nx = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    fF = _foot(hip, p["legF"])
    fB = _foot(hip, p["legB"])
    e = _pt(sh, p["armB"][0], 15)
    hB = _pt(e, p["armB"][0] + p["armB"][1], 15)
    sleeve_far = shade(ROBE, 0.72)
    _seg(ctx, sh, e, 9, sleeve_far)
    _seg(ctx, e, hB, 8, sleeve_far)
    _circle(ctx, hB[0], hB[1], 3.2, skin, lw=1)
    for f in (fB, fF):
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 9, f[1] - 3), (f[0] + 9, f[1] + 2), (f[0] - 4, f[1] + 2)], BOOT, lw=1)
    hem_y = -6
    hl = min(-22, fB[0] - 12)
    hr = max(22, fF[0] + 12)
    _shaded(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hr, hem_y), (hl, hem_y)], ROBE)
    _seg(ctx, (hl + 4, hem_y - 2), (hr - 4, hem_y - 2), 2.5, gold, outline=False)
    torso = [(hip[0] - 11 * nx[0], hip[1] - 11 * nx[1]), (hip[0] + 11 * nx[0], hip[1] + 11 * nx[1]),
             (sh[0] + 9 * nx[0], sh[1] + 9 * nx[1]), (sh[0] - 9 * nx[0], sh[1] - 9 * nx[1])]
    _shaded(ctx, torso, ROBE)
    _seg(ctx, (hip[0] - 12, hip[1] + 2), (hip[0] + 12, hip[1] + 2), 3.5, gold, outline=False)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    _circle(ctx, mid[0], mid[1], 3.5, gold, lw=1.2)
    _seg(ctx, (sh[0] - 8, sh[1] + 1), (sh[0] + 8, sh[1] + 1), 3, gold)
    _seg(ctx, sh, head, 6, shade(skin, 0.92), outline=False)
    _face(ctx, head[0], head[1], 12.5, expr, mouth, skin, gold)   # đầu lớn để đọc được ở cảnh toàn thân
    e = _pt(sh, p["armF"][0], 15)
    hF = _pt(e, p["armF"][0] + p["armF"][1], 15)
    _shaded(ctx, [(sh[0] - 2, sh[1]), (e[0] + 5, e[1]), (hF[0] + 3, hF[1]), (e[0] - 4, e[1] + 2)], ROBE, lw=1.2)
    _seg(ctx, e, hF, 8, ROBE)
    _circle(ctx, hF[0], hF[1], 3.2, skin, lw=1)
    _sword(ctx, hF, p["armF"][0] + p["armF"][1], gold)
    ctx.restore()


def _draw_bust(ctx, kit, ph, expr, mouth):
    skin = _col(kit, "mau_da", "#C68E5A")
    gold = _col(kit, "mau_vien", "#FFD54F")
    b = 1.2 * math.sin(TAU * ph)
    ctx.save()
    _shadow(ctx, 0, 16, 62, 6)
    ctx.translate(0, b)
    _seg(ctx, (0, -26), (0, -44), 15, shade(skin, 0.80), outline=False)     # cổ
    _ell(ctx, 3, -28, 16, 4, shade(skin, 0.60))                             # bóng cằm
    _shaded(ctx, [(-66, 14), (-64, -10), (-52, -28), (-30, -36), (0, -33),
                  (30, -36), (52, -28), (64, -10), (66, 14)], ROBE)
    _seg(ctx, (-22, 2), (-16, -20), 1.5, shade(ROBE, 0.7), outline=False)
    _seg(ctx, (22, 2), (18, -18), 1.5, shade(ROBE, 0.7), outline=False)
    _seg(ctx, (-28, -35), (0, -8), 3, gold)
    _seg(ctx, (28, -35), (0, -8), 3, gold)
    _circle(ctx, -40, -10, 6.5, gold, lw=1.5)
    _circle(ctx, 40, -10, 6.5, gold, lw=1.5)
    _seg(ctx, (-62, 8), (62, 8), 4, gold, outline=False)
    _face(ctx, 0, -66, 30, expr, mouth, skin, gold)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead; ph: pha 0..1.
    expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X | A | E | I | O | U | F."""
    kit = kit or {}
    if view == "bust":
        _draw_bust(ctx, kit, ph, expr, mouth)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth)
