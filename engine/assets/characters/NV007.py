# -*- coding: utf-8 -*-
"""NV007 - Lạc tướng Cổ Loa (Âu Lạc, khoảng 208–179 TCN).
Vẽ bằng cairo theo kiểu cắt giấy: viền nâu sẫm, mảng màu phẳng, ánh sáng từ trên-trái.
Toàn thân: gốc = điểm chạm đất, mặt quay sang phải. Cận cảnh: gốc = giữa ngực."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV007", "ten": "Lạc tướng Cổ Loa", "height": 1.0}

TAU = math.tau
BRONZE = (0.78, 0.60, 0.26)
HAIR = (0.10, 0.08, 0.06)
BEARD = (0.46, 0.44, 0.42)
TEETH = (0.95, 0.94, 0.90)
MOUTH_IN = (0.25, 0.08, 0.08)
LIP = (0.62, 0.36, 0.32)
LIGHT_SHADE = 0.66   # độ tối mảng bóng (không dùng đen đặc)

# Biểu cảm: eh = độ mở mắt, t = độ nghiêng mày (dương: đuôi trong xuống),
# by = độ cao mày, lid = độ sụp mí trên, corner = kéo khóe miệng (dương: cười)
EX = {
    "neutral":    dict(eh=0.12, t=0.00, by=-0.36, lid=0.00, corner=0.00),
    "angry":      dict(eh=0.09, t=0.30, by=-0.36, lid=0.30, corner=-0.08),
    "determined": dict(eh=0.10, t=0.16, by=-0.38, lid=0.15, corner=-0.02),
    "sad":        dict(eh=0.10, t=-0.26, by=-0.34, lid=0.20, corner=-0.16),
    "shout":      dict(eh=0.18, t=0.12, by=-0.46, lid=0.00, corner=0.00),
    "smile":      dict(eh=0.06, t=0.00, by=-0.38, lid=0.45, corner=0.18),
    "fear":       dict(eh=0.22, t=-0.16, by=-0.48, lid=0.00, corner=-0.03),
}

# Khẩu hình tiếng Việt: (rộng, cao) theo đơn vị r; mở rộng để đọc được ở cỡ nhỏ
VIS = {
    "X": (0.40, 0.00),   # ngậm: m, b, p
    "A": (0.42, 0.52),   # a, ă, â
    "E": (0.52, 0.26),   # e, ê
    "I": (0.62, 0.08),   # i, y
    "O": (0.30, 0.42),   # o, ô, ơ
    "U": (0.24, 0.30),   # u, ư
    "F": (0.40, 0.14),   # ph, v
}


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.5, alpha=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.05), max(ry, 0.05))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], alpha)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 1.0)
        ctx.stroke()
    else:
        ctx.fill()


def _headdress(ctx, hx, hy, r, kit, feather_len=2.4):
    """Mũ lông chim: dải băng màu cờ và chùm lông chim ngả về sau (bên trái)."""
    band = hex2rgb(kit.get("mau_co", "#FFB300"))
    plume = hex2rgb(kit.get("mau_vien", "#FFB300"))
    _poly(ctx, [(hx - 1.05 * r, hy - 0.55 * r), (hx + 1.0 * r, hy - 0.62 * r),
                (hx + 0.95 * r, hy - 0.36 * r), (hx - 1.0 * r, hy - 0.30 * r)], band, lw=1.2)
    for i, a in enumerate((12, 24, 36, 48, 60)):
        base = (hx - 0.55 * r + i * 0.22 * r, hy - 0.7 * r)
        L = r * feather_len * (0.9 + 0.1 * (i % 2))
        tip = _pt(base, 180 + a, L)
        _seg(ctx, base, tip, 0.24 * r + 1.5, plume, outline=True)
        mid = _pt(base, 180 + a, L * 0.6)
        _seg(ctx, mid, tip, 0.08 * r + 0.5, mix(plume, (1, 1, 1), 0.45), outline=False)


def _mouth(ctx, cx, cy, r, mouth, expr):
    """Vẽ miệng theo khẩu hình và biểu cảm (khóe miệng cong theo corner)."""
    e = EX.get(expr, EX["neutral"])
    mx, my = cx + 0.05 * r, cy + 0.45 * r
    w, h = VIS.get(mouth, VIS["X"])
    if expr == "shout":
        h = min(0.6, h * 1.3 + 0.12)
        w = max(w, 0.34)
    c = e["corner"] * r
    W, H = w * r, h * r
    if mouth == "F":
        _poly(ctx, [(mx - W * 0.42, my - 0.07 * r), (mx + W * 0.42, my - 0.07 * r),
                    (mx + W * 0.42, my - 0.01 * r), (mx - W * 0.42, my - 0.01 * r)], TEETH, outline=False)
        _ell(ctx, mx, my + 0.03 * r, W / 2, 0.08 * r, LIP, lw=1.0)
        return
    if H < 0.02 * r:
        # ngậm môi: đường môi cong theo khóe miệng
        _seg(ctx, (mx - W / 2, my - c), (mx, my - c * 0.5), max(1.3, 0.08 * r), LIP, outline=False)
        _seg(ctx, (mx, my - c * 0.5), (mx + W / 2, my - c), max(1.3, 0.08 * r), LIP, outline=False)
        _seg(ctx, (mx - W / 2 - 0.6, my - c), (mx + W / 2 + 0.6, my - c), 0.6, OUTLINE, outline=False)
        return
    cy2 = my - c * 0.5
    _ell(ctx, mx, cy2, W / 2, H / 2, MOUTH_IN, lw=max(1.0, 0.07 * r))
    if H > 0.15 * r:
        _poly(ctx, [(mx - W * 0.4, cy2 - H * 0.42), (mx + W * 0.4, cy2 - H * 0.42),
                    (mx + W * 0.4, cy2 - H * 0.28), (mx - W * 0.4, cy2 - H * 0.28)], TEETH, outline=False)
    if mouth in ("A", "E") and H > 0.2 * r:
        _ell(ctx, mx, cy2 + H * 0.25, W * 0.28, H * 0.2, (0.78, 0.42, 0.42), outline=False)


def _head(ctx, cx, cy, r, expr, mouth, blink, skin):
    """Đầu: khuôn mặt có bóng phải, tóc búi, râu, mắt có mí, mày, mũi, miệng."""
    e = EX.get(expr, EX["neutral"])
    # mặt: nửa tối bên phải (ánh sáng từ trên-trái), nửa sáng đè lên
    _circle(ctx, cx, cy, r, shade(skin, LIGHT_SHADE), outline=False)
    _circle(ctx, cx - 0.10 * r, cy, 0.92 * r, skin, outline=False)
    # tóc: nền tối phía sau, búi phía sau đầu
    ctx.arc(cx, cy, r * 1.02, math.pi * 1.02, math.pi * 1.98)
    ctx.close_path()
    ctx.set_source_rgba(HAIR[0], HAIR[1], HAIR[2], 1.0)
    ctx.fill()
    _circle(ctx, cx - 0.92 * r, cy - 0.35 * r, 0.42 * r, HAIR, outline=False)
    _circle(ctx, cx - 0.92 * r, cy - 0.35 * r, 0.14 * r, shade(HAIR, 1.8), outline=False)
    _ell(ctx, cx + 0.05 * r, cy - 0.05 * r, 0.80 * r, 0.62 * r, skin, outline=False)
    if r > 15:
        for k in (-0.5, -0.3):
            _seg(ctx, (cx - 0.3 * r, cy + k * r), (cx + 0.4 * r, cy + k * r + 0.03 * r),
                 0.035 * r, shade(skin, 0.78), outline=False)
    # râu cằm bạc
    _poly(ctx, [(cx - 0.42 * r, cy + 0.20 * r), (cx - 0.20 * r, cy + 0.62 * r), (cx + 0.05 * r, cy + 0.98 * r),
                (cx + 0.30 * r, cy + 0.62 * r), (cx + 0.46 * r, cy + 0.20 * r), (cx + 0.30 * r, cy + 0.40 * r),
                (cx + 0.05 * r, cy + 0.50 * r), (cx - 0.20 * r, cy + 0.40 * r)], BEARD, lw=max(1.0, 0.05 * r))
    # mắt: lòng trắng lớn, lòng đen, mí trên che theo lid
    bx = cx + 0.05 * r
    ey = cy - 0.12 * r
    for sgn in (-1, 1):
        ex = bx + sgn * 0.33 * r
        if blink:
            _seg(ctx, (ex - 0.2 * r, ey), (ex + 0.2 * r, ey), max(1.2, 0.06 * r), HAIR, outline=False)
        else:
            ry = max(0.05 * r, e["eh"] * r * 1.2)
            _ell(ctx, ex, ey, 0.22 * r, ry, TEETH, lw=max(0.8, 0.04 * r))
            _circle(ctx, ex + 0.03 * r, ey + 0.01 * r, min(0.11 * r, ry * 0.85), HAIR, outline=False)
            _circle(ctx, ex + 0.06 * r, ey - 0.02 * r, 0.03 * r, TEETH, outline=False)
            if e["lid"] > 0:   # mí trên sụp xuống, vẽ bằng da
                lid_y = ey - ry + 2 * ry * e["lid"]
                _poly(ctx, [(ex - 0.26 * r, ey - ry * 1.2), (ex + 0.26 * r, ey - ry * 1.2),
                            (ex + 0.26 * r, lid_y), (ex - 0.26 * r, lid_y)], skin, outline=False)
                _seg(ctx, (ex - 0.24 * r, lid_y), (ex + 0.24 * r, lid_y), max(1.0, 0.04 * r), OUTLINE, outline=False)
        # mày: đuôi trong theo t, độ cao theo by
        inner = ex - sgn * 0.22 * r
        outer = ex + sgn * 0.22 * r
        by_abs = cy + e["by"] * r
        _seg(ctx, (inner, by_abs + e["t"] * r * 0.6), (outer, by_abs - e["t"] * r * 0.3),
             max(1.3, 0.10 * r), HAIR, outline=False)
    # mũi: sống mũi sáng trái, cánh mũi tối phải
    _seg(ctx, (bx + 0.02 * r, cy - 0.05 * r), (bx + 0.12 * r, cy + 0.20 * r), max(0.9, 0.07 * r),
         shade(skin, 0.82), outline=False)
    _circle(ctx, bx + 0.08 * r, cy + 0.22 * r, 0.05 * r, shade(skin, 0.55), outline=False)
    # ria mép
    mx, my = bx, cy + 0.45 * r
    _seg(ctx, (mx - 0.28 * r, my - 0.12 * r), (mx + 0.28 * r, my - 0.12 * r), max(1.0, 0.13 * r), HAIR, outline=False)
    _mouth(ctx, cx, cy, r, mouth, expr)
    ctx.arc(cx, cy, r, 0, TAU)
    ctx.set_line_width(max(1.0, 0.09 * r))
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 1.0)
    ctx.stroke()


def _body_full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#8D6E63"))
    armor = hex2rgb(kit.get("mau_giap", "#A1887F"))
    trim = hex2rgb(kit.get("mau_vien", "#FFB300"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    loin = shade(cloth, 0.62)
    p = pose(anim, ph, "thrust")
    _ell(ctx, 0, 2, 38, 5, (0, 0, 0), outline=False, alpha=0.22)   # bóng dưới chân
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col)
        _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              shade(OUTLINE, 1.5), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7.5, col)
        _seg(ctx, e, h, 6, skin)
        _circle(ctx, h[0], h[1], 3.6, skin, lw=1)          # bàn tay
        _seg(ctx, h, _pt(h, a[0] + a[1], 4), 2.2, shade(skin, 0.7), outline=False)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], shade(cloth, 0.75))
    leg(p["legB"], shade(skin, 0.72))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    # nửa phải giáp tối (bóng đổ), không dùng màu đen
    _poly(ctx, [mix(vest[0], vest[1], 0.5), vest[1], vest[2], mix(vest[2], vest[3], 0.5)],
          shade(armor, LIGHT_SHADE), outline=False)
    dc = mix(mid, sh, 0.55)
    _circle(ctx, dc[0], dc[1], 4.2, trim, outline=False)
    _circle(ctx, dc[0], dc[1], 2.0, shade(trim, 0.6), outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 10, hip[1] + 14), (hip[0] - 10, hip[1] + 14)],
          loin, lw=1.5)
    _poly(ctx, [(hip[0] - 3, hip[1] + 12), (hip[0] + 3, hip[1] + 12), (hip[0] + 4, hip[1] + 26), (hip[0] - 4, hip[1] + 26)],
          loin, lw=1.2)
    _seg(ctx, (hip[0] - 11, hip[1] - 1), (hip[0] + 11, hip[1] - 1), 2.5, trim, outline=False)
    leg(p["legF"], skin)
    _head(ctx, head[0], head[1], 9.5, expr, mouth, False, skin)
    _headdress(ctx, head[0], head[1], 9.5, kit, 2.4)
    hF, aF = arm(p["armF"], cloth)
    if p["flash"] > 0 or anim == "attack":
        spear_dir = 100 + (6 if anim == "attack" else 0)
        back = _pt(hF, spear_dir + 180, 32)
        tip = _pt(hF, spear_dir, 90)
        _seg(ctx, back, tip, 2.8, (0.45, 0.30, 0.15))
        blade = _pt(tip, spear_dir, 14)
        _poly(ctx, [blade, _pt(tip, spear_dir - 80, 4), _pt(tip, spear_dir + 80, 4)], BRONZE, lw=1.1)
        _seg(ctx, _pt(tip, spear_dir + 180, 3), _pt(tip, spear_dir + 180, 10), 2.2, trim, outline=False)


def _bust(ctx, kit, expr, mouth, ph, anim):
    cloth = hex2rgb(kit.get("mau_ao", "#8D6E63"))
    armor = hex2rgb(kit.get("mau_giap", "#A1887F"))
    trim = hex2rgb(kit.get("mau_vien", "#FFB300"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    breath = 1.8 * math.sin(TAU * ph)
    blink = (ph % 0.5) > 0.47 and anim == "idle"
    # áo ngắn và vai
    _poly(ctx, [(-60, 62), (-54, -4 + breath), (-30, -20 + breath), (0, -16), (30, -20 + breath),
                (54, -4 + breath), (60, 62)], cloth, lw=2.5)
    # giáp: nửa sáng bên trái, nửa tối bên phải (chuyển sắc, không đen đặc)
    _poly(ctx, [(-46, 62), (-42, -2 + breath), (-18, -12 + breath), (0, -6), (18, -12 + breath),
                (42, -2 + breath), (46, 62)], armor, lw=2)
    _poly(ctx, [(0, -6), (18, -12 + breath), (42, -2 + breath), (46, 62), (0, 62)],
          shade(armor, LIGHT_SHADE), outline=False)
    # bóng cổ đổ xuống ngực từ đầu (nguồn sáng trên-trái)
    _poly(ctx, [(-12, -22 + breath), (12, -22 + breath), (14, -6), (-10, -6)], shade(skin, 0.6), outline=False)
    _seg(ctx, (-46, 40), (46, 40), 1.4, shade(armor, 0.6), outline=False)
    # hoa văn trống đồng ở ngực
    _circle(ctx, 0, 24, 15, trim, lw=2)
    ctx.arc(0, 24, 9.5, 0, TAU)
    ctx.set_line_width(1.6)
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 1.0)
    ctx.stroke()
    _circle(ctx, 0, 24, 3.5, shade(trim, 0.6), outline=False)
    for k in range(8):
        a = math.radians(k * 45)
        _seg(ctx, (16 * math.cos(a), 24 + 16 * math.sin(a)), (22 * math.cos(a), 24 + 22 * math.sin(a)),
             1.6, trim, outline=False)
    # cổ và đầu
    _poly(ctx, [(-11, -24 + breath), (11, -24 + breath), (12, -8), (-12, -8)], shade(skin, 0.9), lw=1.5)
    _head(ctx, 0, -42 + breath * 0.3, 26, expr, mouth, blink, skin)
    _headdress(ctx, 0, -42, 26, kit, 1.6)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ NV007.
    view="full": toàn thân, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead. expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X | A | E | I | O | U | F."""
    if mouth not in VIS:
        mouth = "X"
    if expr not in EX:
        expr = "neutral"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth, ph, anim)
    else:
        if anim in ("walk", "run", "attack", "idle", "die", "dead"):
            _body_full(ctx, kit, anim, ph, expr, mouth)
        else:
            _body_full(ctx, kit, "idle", ph, expr, mouth)
    ctx.restore()
