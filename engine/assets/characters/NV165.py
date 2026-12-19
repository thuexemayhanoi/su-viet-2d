# -*- coding: utf-8 -*-
"""NV165 - Nguyễn Lữ (Đông Định vương, Tây Sơn). Vẽ kiểu cắt giấy 2D bằng pycairo.
Chỉ dùng math và cairo. Không đọc file, không mạng, không random toàn cục.
Ánh sáng: nguồn chính phía trên-bên trái; phần tối đổ về phải-dưới, nhất quán cho đầu, thân và bóng đất."""
import math

META = {"id": "NV165", "ten": "Nguyễn Lữ", "height": 1.0}
TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
PERSONAL = (0x2C / 255.0, 0x3E / 255.0, 0x50 / 255.0)
IRON = (0.78, 0.80, 0.82)
PANTS = (0.16, 0.12, 0.11)
DARK_INK = (0.12, 0.08, 0.06)
SHADE_A = 0.32


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def shade(c, k):
    return tuple(max(0.0, min(1.0, x * k)) for x in c)


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _seg(ctx, p, q, w, rgb, outline=True):
    if outline:
        ctx.set_line_cap(1)
        ctx.set_line_width(w + 2.5)
        _c(ctx, OUTLINE)
        ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    ctx.set_line_cap(1)
    ctx.set_line_width(max(0.6, w))
    _c(ctx, rgb)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _poly(ctx, pts, rgb, outline=True, lw=1.8, alpha=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, rgb, alpha)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.8, alpha=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, alpha)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _dot(ctx, x, y, r, rgb):
    ctx.arc(x, y, max(r, 0.3), 0, TAU)
    _c(ctx, rgb)
    ctx.fill()


def _pt(o, ang_deg, length):
    a = math.radians(ang_deg)
    return (o[0] + length * math.sin(a), o[1] + length * math.cos(a))


def _arc_pts(cx, cy, rx, ry, a0, a1, n=12):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n),
             cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


# expr: (mày trong, mày ngoài, độ mở mắt, lệch khóe miệng, mở miệng thêm, mí trên cụp)
EXPR = {
    "neutral":    (0.00, -0.02, 0.13, 0.00, 0.00, 0.00),
    "angry":      (0.16, -0.14, 0.07, 0.08, 0.00, 0.12),
    "determined": (0.06, 0.00, 0.10, 0.02, 0.00, 0.05),
    "sad":        (-0.18, 0.04, 0.11, 0.12, 0.00, 0.02),
    "shout":      (0.10, -0.06, 0.16, 0.00, 0.30, 0.00),
    "smile":      (-0.03, -0.05, 0.00, -0.10, 0.00, 0.00),
    "fear":       (-0.24, -0.26, 0.20, 0.03, 0.10, 0.00),
}

# viseme: (nửa rộng khóe miệng, độ mở, độ cong, độ hạ cằm, có răng)
VISEME = {
    "X": (0.22, 0.00, 0.03, 0.00, False),
    "A": (0.26, 0.46, 0.08, 0.07, True),
    "E": (0.34, 0.20, 0.02, 0.03, True),
    "I": (0.34, 0.08, 0.06, 0.00, True),
    "O": (0.16, 0.40, 0.04, 0.08, False),
    "U": (0.12, 0.26, 0.00, 0.04, False),
    "F": (0.27, 0.10, 0.00, 0.02, True),
}


def _head(ctx, cx, cy, r, expr, mouth, kit, sway=0.0):
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    brow_in, brow_out, eh_k, corner, extra, lid = EXPR.get(expr, EXPR["neutral"])
    dark_skin = shade(skin, 0.62)

    # khối đầu: nền tối; vùng sáng lệch trên-trái tạo khối tròn (nguồn sáng trên-trái)
    _ell(ctx, cx, cy, r * 0.92, r, shade(skin, 0.72), lw=1.8)
    _ell(ctx, cx - 0.14 * r, cy - 0.12 * r, r * 0.72, r * 0.76, skin, outline=False)
    _ell(ctx, cx - 0.88 * r, cy + 0.08 * r, 0.16 * r, 0.22 * r, shade(skin, 0.85), lw=1.0)  # tai

    # khăn đỏ: đuôi bay + vành; bóng khăn ở phía phải (tối)
    tails = [(cx - 0.85 * r, cy - 0.50 * r), (cx - 1.9 * r, cy - 0.35 * r + sway),
             (cx - 2.2 * r, cy + 0.25 * r + sway * 1.2), (cx - 1.1 * r, cy - 0.15 * r)]
    _poly(ctx, tails, shade(cloth, 0.85), lw=1.2)
    outer = _arc_pts(cx, cy, 1.05 * r, 1.05 * r, math.pi * 1.02, math.pi * 1.98)
    inner = _arc_pts(cx, cy - 0.05 * r, 0.62 * r, 0.62 * r, math.pi * 1.98, math.pi * 1.02)
    _poly(ctx, outer + inner, cloth, lw=max(1.0, 0.09 * r))
    _poly(ctx, _arc_pts(cx, cy, 1.0 * r, 1.0 * r, math.pi * 1.55, math.pi * 1.98, 6)
          + _arc_pts(cx, cy - 0.05 * r, 0.66 * r, 0.66 * r, math.pi * 1.98, math.pi * 1.55, 6),
          (0, 0, 0), outline=False, alpha=0.22)
    band = _arc_pts(cx, cy - 0.05 * r, 0.62 * r, 0.62 * r, math.pi * 1.1, math.pi * 1.9, 8)
    ctx.move_to(*band[0])
    for p in band[1:]:
        ctx.line_to(*p)
    ctx.set_line_width(max(1.0, 0.10 * r)); _c(ctx, trim); ctx.stroke()

    # bóng đổ phải của khuôn mặt (cắt theo hình tròn đầu)
    ctx.save()
    ctx.arc(cx, cy, 0.92 * r, 0, TAU); ctx.clip()
    _ell(ctx, cx + 0.55 * r, cy + 0.10 * r, 0.6 * r, 1.0 * r, (0, 0, 0), outline=False, alpha=SHADE_A)
    ctx.restore()

    # lông mày
    by = cy - 0.36 * r
    for ex, ins in ((-0.32, 1), (0.30, -1)):
        ex_r = cx + ex * r
        if ins > 0:
            a, b = (ex_r - 0.2 * r, by + brow_out * r), (ex_r + 0.2 * r, by + brow_in * r)
        else:
            a, b = (ex_r - 0.2 * r, by + brow_in * r), (ex_r + 0.2 * r, by + brow_out * r)
        _seg(ctx, a, b, 0.14 * r + 0.9, DARK_INK, outline=False)

    # mắt
    for ex in (-0.32, 0.30):
        ex_r, ey = cx + ex * r, cy - 0.10 * r
        if expr == "smile":
            ctx.arc(ex_r, ey + 0.04 * r, 0.13 * r, math.pi * 1.15, math.pi * 1.85)
            ctx.set_line_width(max(1.2, 0.12 * r)); _c(ctx, DARK_INK); ctx.stroke()
            continue
        rx, ry = 0.18 * r, max(eh_k, 0.05) * r
        _ell(ctx, ex_r, ey, rx, ry, (0.97, 0.95, 0.92), lw=1.0)
        pr = min(0.10 * r, ry * 0.9)
        _dot(ctx, ex_r + 0.03 * r, ey + 0.01 * r, pr, DARK_INK)
        _dot(ctx, ex_r + 0.01 * r, ey - 0.02 * r, pr * 0.3, (1, 1, 1))
        _seg(ctx, (ex_r - rx, ey - ry + lid * r), (ex_r + rx, ey - ry + lid * r),
             max(1.2, 0.12 * r), DARK_INK, outline=False)

    # mũi (sống mũi tối về phải)
    _seg(ctx, (cx + 0.05 * r, cy - 0.02 * r), (cx + 0.15 * r, cy + 0.18 * r), max(1.0, 0.09 * r),
         dark_skin, outline=False)
    _seg(ctx, (cx, cy + 0.19 * r), (cx + 0.16 * r, cy + 0.19 * r), max(0.9, 0.07 * r), dark_skin, outline=False)
    # ria mép
    _seg(ctx, (cx - 0.06 * r, cy + 0.33 * r), (cx + 0.34 * r, cy + 0.31 * r), max(1.0, 0.09 * r),
         DARK_INK, outline=False)

    # khẩu hình
    w_k, op, curv, jaw, teeth = VISEME.get(mouth, VISEME["X"])
    op = max(op, extra)
    if expr == "fear" and mouth == "X":
        op = max(op, 0.10)
    mx, my = cx + 0.05 * r, cy + 0.54 * r
    cy_c = my + corner * r
    w = w_k * r
    L, R = (mx - w, cy_c), (mx + w, cy_c)
    if jaw > 0:
        _ell(ctx, cx + 0.05 * r, cy + 0.80 * r + jaw * r * 0.5, 0.36 * r, 0.10 * r, shade(skin, 0.7), outline=False)
    if op < 0.03:
        ctx.move_to(*L)
        ctx.curve_to(mx - w * 0.4, cy_c + curv * r, mx + w * 0.4, cy_c + curv * r, *R)
        ctx.set_line_width(max(1.3, 0.11 * r)); _c(ctx, (0.25, 0.08, 0.08)); ctx.stroke()
    else:
        top = cy_c - op * r * 0.95 - curv * r
        bot = cy_c + op * r * 0.95 + curv * r
        ctx.move_to(*L)
        ctx.curve_to(mx - w * 0.5, top, mx + w * 0.5, top, *R)
        ctx.curve_to(mx + w * 0.5, bot, mx - w * 0.5, bot, *L)
        ctx.close_path()
        _c(ctx, (0.30, 0.05, 0.06)); ctx.fill_preserve()
        ctx.set_line_width(max(1.0, 0.08 * r)); _c(ctx, OUTLINE); ctx.stroke()
        if teeth and op > 0.10:
            ctx.move_to(mx - w * 0.85, top + 0.02 * r)
            ctx.line_to(mx + w * 0.85, top + 0.02 * r)
            ctx.line_to(mx + w * 0.75, top + 0.24 * r)
            ctx.line_to(mx - w * 0.75, top + 0.24 * r)
            ctx.close_path()
            _c(ctx, (0.97, 0.95, 0.92)); ctx.fill()
            _seg(ctx, (mx, top + 0.02 * r), (mx, top + 0.22 * r), max(0.6, 0.05 * r), OUTLINE, outline=False)


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(lean=0.0, bob=0.0, legF=(0, 4), legB=(0, 4), armF=(15, 28), armB=(28, 45),
             spear=168.0, rot=0.0)
    if anim == "idle":
        p["bob"] = 0.8 * s
        p["armF"] = (12, 24); p["spear"] = 165.0
    elif anim in ("walk", "run"):
        run = anim == "run"
        amp = 36 if run else 22
        lift = 30 if run else 15
        p["legF"] = (amp * s, 8 + lift * max(0.0, -math.cos(TAU * ph)))
        p["legB"] = (-amp * s, 8 + lift * max(0.0, math.cos(TAU * ph)))
        p["bob"] = 2.5 * abs(s) * (1.6 if run else 1.0)
        p["lean"] = 9 if run else 3
        sw = (30 if run else 16) * s
        p["armF"] = (10 - sw, 30); p["armB"] = (30 + sw, 45)
        p["spear"] = 160.0 if run else 168.0
    elif anim == "attack":
        # chuẩn bị -> lao đâm (smoothstep) -> giữ -> rút; cổ tay giữ theo cánh tay trước
        p["legF"] = (24, 12); p["legB"] = (-22, 4)
        if ph < 0.25:
            k = ph / 0.25
            p["armF"] = (20 - 12 * k, 40 + 5 * k); p["lean"] = -6 * k; p["spear"] = 165 - 10 * k
        elif ph < 0.42:
            k = (ph - 0.25) / 0.17
            k = k * k * (3 - 2 * k)
            p["armF"] = (8 + 80 * k, 45 - 40 * k); p["lean"] = -6 + 22 * k
            p["bob"] = 3 * k; p["spear"] = 155 - 72 * k
        elif ph < 0.55:
            p["armF"] = (88, 5); p["lean"] = 16; p["bob"] = 3; p["spear"] = 83
        else:
            k = (ph - 0.55) / 0.45
            k = k * k * (3 - 2 * k)
            p["armF"] = (88 - 76 * k, 5 + 40 * k); p["lean"] = 16 * (1 - k); p["spear"] = 83 + 85 * k
        p["armB"] = (35, 20)
    elif anim == "die":
        t = min(1.0, ph * 1.3)
        p["rot"] = -95 * t
        p["armF"] = (60 + 60 * ph, 30); p["armB"] = (80, 20)
        p["legF"] = (20 * ph, 20); p["legB"] = (-10, 10)
        p["spear"] = 90 - 40 * t
    elif anim == "dead":
        p["rot"] = -95
        p["armF"] = (120, 30); p["armB"] = (90, 10)
        p["legF"] = (20, 20); p["legB"] = (-10, 10)
        p["spear"] = 60
    return p


def _spear(ctx, hand, ang):
    d = _pt((0.0, 0.0), ang, 1.0)
    back = (hand[0] - d[0] * 40, hand[1] - d[1] * 40)
    tip = (hand[0] + d[0] * 105, hand[1] + d[1] * 105)
    _seg(ctx, back, tip, 2.8, (0.42, 0.28, 0.15))
    nrm = (-d[1], d[0])
    t0 = (tip[0] - d[0] * 14, tip[1] - d[1] * 14)
    _poly(ctx, [(tip[0] + d[0] * 16, tip[1] + d[1] * 16),
                (t0[0] + nrm[0] * 5, t0[1] + nrm[1] * 5), (t0[0] - nrm[0] * 5, t0[1] - nrm[1] * 5)],
          IRON, lw=1.1)
    m = (tip[0] - d[0] * 22, tip[1] - d[1] * 22)
    _seg(ctx, m, (m[0] + nrm[0] * 7 - d[0] * 8, m[1] + nrm[1] * 7 - d[1] * 8), 2.6, PERSONAL, outline=False)


def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    giap = hex2rgb(kit.get("mau_giap", "#212121"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    p = _pose(anim, ph)

    # bóng đổ dưới chân lệch phải (nguồn sáng trên-trái)
    _c(ctx, (0, 0, 0), 0.20)
    ctx.save(); ctx.translate(8, 1); ctx.scale(46, 7); ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); ctx.fill()
    _c(ctx, (0, 0, 0), 0.25)
    ctx.save(); ctx.translate(4, 1); ctx.scale(24, 3.5); ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); ctx.fill()

    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0.0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    hc = _pt(sh, 180 + lean, 15)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.08, 0.06, 0.05), lw=1.0)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col); _seg(ctx, e, h, 6, col)
        _dot(ctx, h[0], h[1], 3.6, skin)
        return h

    arm(p["armB"], shade(cloth, 0.6))
    leg(p["legB"], shade(PANTS, 0.7))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    # bóng khối thân: nửa phải tối, mép trái sáng
    ctx.save()
    ctx.move_to(*torso[0]); [ctx.line_to(*q) for q in torso[1:]]; ctx.close_path(); ctx.clip()
    _poly(ctx, [(hip[0] + 4, hip[1] + 20), (hip[0] + 30, hip[1] + 20), (hip[0] + 30, sh[1] - 20), (hip[0] + 4, sh[1] - 20)],
          (0, 0, 0), outline=False, alpha=SHADE_A)
    ctx.restore()
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, giap, lw=1.2)
    _seg(ctx, vest[0], vest[3], 1.4, trim, outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.4)
    _poly(ctx, [(hip[0] + 4, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] + 6, hip[1] + 16)], (0, 0, 0), outline=False, alpha=SHADE_A)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 2.5, trim, outline=False)
    leg(p["legF"], PANTS)
    _head(ctx, hc[0], hc[1], 13.0, expr, mouth, kit, sway=3 * math.sin(TAU * ph))
    hF = arm(p["armF"], cloth)
    _spear(ctx, hF, p["spear"])
    ctx.restore()


def _bust(ctx, kit, expr, mouth, ph):
    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    giap = hex2rgb(kit.get("mau_giap", "#212121"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    sway = math.sin(TAU * ph)
    _poly(ctx, [(-11, -40), (11, -40), (12, -22), (-12, -22)], shade(skin, 0.85), lw=1.5)
    _ell(ctx, 2, -34, 15, 6, shade(skin, 0.5), outline=False)
    dy = 0.6 * sway
    ctx.save(); ctx.translate(0, dy)
    torso = [(-66, 12), (-66, -22), (-56, -30), (-18, -36), (18, -36), (56, -30), (66, -22), (66, 12)]
    _poly(ctx, torso, cloth)
    _poly(ctx, [(-64, -26), (-18, -36), (0, -6), (-28, 14), (-66, 14)], giap)
    _poly(ctx, [(64, -26), (18, -36), (0, -6), (28, 14), (66, 14)], giap)
    _seg(ctx, (-18, -36), (0, -6), 2.4, trim, outline=False)
    _seg(ctx, (18, -36), (0, -6), 2.4, trim, outline=False)
    _seg(ctx, (-60, 8), (60, 8), 6, PERSONAL, outline=False)
    ctx.save()
    ctx.move_to(*torso[0]); [ctx.line_to(*q) for q in torso[1:]]; ctx.close_path(); ctx.clip()
    _poly(ctx, [(10, -40), (80, -40), (80, 20), (10, 20)], (0, 0, 0), outline=False, alpha=SHADE_A)
    ctx.restore()
    ctx.restore()
    _head(ctx, 0, -62 + dy, 27, expr, mouth, kit, sway=2 * sway)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view='full': toàn thân, gốc tại điểm chạm đất, quay mặt phải (100 = 1,8 m).
    view='bust': cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
    anim: idle|walk|run|attack|die|dead; expr: neutral|angry|determined|sad|shout|smile|fear;
    mouth: X|A|E|I|O|U|F (khẩu hình tiếng Việt)."""
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VISEME:
        mouth = "X"
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, expr, mouth, ph)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
