# -*- coding: utf-8 -*-
"""NV055 - Dương hậu (937-938), vợ Ngô Quyền, con Dương Đình Nghệ.
Vẽ bằng cairo theo kiểu cắt giấy 2D. Áo lam nhạt (màu nhân vật), yếm/đai và
viền lấy từ kit K28 (dân/văn quan Việt), búi tóc đen cài trâm vàng ngắn. Không vũ khí, không chữ Latin.
Chỉ dùng math và engine.rig/core. Không đọc file, không ngẫu nhiên."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV055", "ten": "Dương hậu", "height": 1.0}

TAU = math.tau
ROBE = hex2rgb("#5499C7")          # màu nhân vật: áo lam nhạt
HAIR = (0.08, 0.06, 0.05)
GOLD = (0.95, 0.80, 0.35)
DARK = (0.10, 0.07, 0.05)
LIP = (0.72, 0.30, 0.30)
MOUTH_IN = (0.22, 0.06, 0.06)
TEETH = (0.97, 0.96, 0.92)
SUN = (-0.6, -0.8)                 # nguồn sáng chính: phía trên bên trái


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(bob=0.0, lean=0.0, rot=0.0, st=0.0, aF=(8.0, 16.0), aB=(-6.0, 16.0))
    if anim == "idle":
        p["bob"] = 0.6 * s
        p["aF"] = (6 + 2 * s, 14); p["aB"] = (-5 - 2 * s, 14)
    elif anim in ("walk", "run"):
        amp = 16.0 if anim == "walk" else 26.0
        p["st"] = amp * s
        p["bob"] = (1.2 if anim == "walk" else 2.5) * abs(s)
        p["lean"] = 2.0 if anim == "walk" else 6.0
        p["aF"] = (-0.6 * p["st"], 14.0); p["aB"] = (0.6 * p["st"], 14.0)
    elif anim == "attack":          # hô hào, đưa tay về phía trước
        p["lean"] = 4.0
        p["aF"] = (70 + 10 * s, 30); p["aB"] = (-10.0, 20.0)
    elif anim == "die":             # ngã nhẹ, không máu
        t = min(1.0, ph * 1.3)
        p["rot"] = -90 * t; p["aF"] = (40 + 40 * t, 30); p["aB"] = (10.0, 20.0)
    elif anim == "dead":
        p["rot"] = -90.0; p["aF"] = (100.0, 20.0); p["aB"] = (60.0, 25.0)
    return p


def _fill(ctx, rgb):
    ctx.set_source_rgb(*rgb); ctx.fill()


def _ell(ctx, c, rx, ry, rgb):
    ctx.save(); ctx.translate(*c); ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); _fill(ctx, rgb)


def _mouth(ctx, F, R, v, expr, k):
    """Khẩu hình tiếng Việt X, A, E, I, O, U, F; kích thước theo đơn vị R (bán kính mặt)."""
    cx, cy = 0.42, 0.42
    w, h = {"A": (0.34, 0.34), "E": (0.42, 0.22), "I": (0.50, 0.08), "O": (0.22, 0.26),
            "U": (0.16, 0.18), "F": (0.36, 0.12), "X": (0.34, 0.0)}.get(v, (0.34, 0.0))
    if expr == "shout":
        w, h = w * 1.1, max(h, 0.30) * 1.3
    elif expr == "fear":
        w, h = 0.20, 0.24
    corner = {"smile": -0.10, "sad": 0.10}.get(expr, 0.0)
    if v == "U":
        cx -= 0.05
    if v in ("X", "I", "F") and h < 0.15:
        x0, x1 = F(cx - w / 2, cy), F(cx + w / 2, cy + corner)
        mid = F(cx, cy + corner * 0.5)
        ctx.move_to(*x0); ctx.curve_to(mid[0], mid[1], mid[0], mid[1], *x1)
        ctx.set_line_width(max(1.2, 1.6 * k)); ctx.set_source_rgb(*DARK); ctx.stroke()
        if v == "F":
            _seg(ctx, F(cx - w / 2 + 0.03, cy + 0.02), F(cx + w / 2 - 0.03, cy + 0.02),
                 max(1.0, 1.2 * k), TEETH, outline=False)
        return
    c = F(cx, cy + corner * 0.3)
    rx = w * R * k * 0.5
    ry = h * R * k * 0.5
    _ell(ctx, c, rx, ry, LIP)
    _ell(ctx, c, rx * 0.68, ry * 0.62, MOUTH_IN)
    if v == "F":
        _poly(ctx, [(c[0] - rx * 0.8, c[1] - ry * 0.7), (c[0] + rx * 0.8, c[1] - ry * 0.7),
                    (c[0] + rx * 0.8, c[1] - ry * 0.2), (c[0] - rx * 0.8, c[1] - ry * 0.2)],
              TEETH, outline=False)


def _face(ctx, F, R, expr, mouth, skin, k):
    # lông mày cong: đuôi (u lớn) hạ thấp khi buồn/giận, đầu trong (u nhỏ) nhô lên
    brow_in = {"angry": -0.30, "determined": -0.34, "sad": -0.46, "fear": -0.48,
               "shout": -0.46, "smile": -0.40}.get(expr, -0.40)
    brow_out = {"angry": -0.52, "determined": -0.44, "sad": -0.38, "fear": -0.50,
                "shout": -0.50, "smile": -0.42}.get(expr, -0.42)
    bw = max(1.2, 1.5 * k)
    for u0, u1 in ((0.05, 0.50), (0.52, 0.92)):
        a = F(u0, brow_in if u0 < 0.3 else brow_out)
        b = F(u1, brow_out if u0 < 0.3 else brow_in)
        m = F((u0 + u1) / 2, (brow_in + brow_out) / 2 - 0.06)
        ctx.move_to(*a); ctx.curve_to(m[0], m[1], m[0], m[1], *b)
        ctx.set_line_width(bw); ctx.set_source_rgb(*DARK); ctx.stroke()
    # mắt hạnh nhân: độ mở theo cảm xúc
    openh = {"angry": 0.45, "determined": 0.55, "sad": 0.55, "fear": 1.5,
             "shout": 1.3, "smile": 0.6}.get(expr, 0.9)
    for u in (0.22, 0.56):
        if expr == "smile":
            ctx.move_to(*F(u - 0.10, -0.12))
            ctx.curve_to(*F(u - 0.05, -0.24), *F(u + 0.05, -0.24), *F(u + 0.10, -0.12))
            ctx.set_line_width(max(1.2, 1.5 * k)); ctx.set_source_rgb(*DARK); ctx.stroke()
            continue
        if expr == "fear":
            _poly(ctx, [F(u - 0.10, -0.14), F(u, -0.14 - 0.08), F(u + 0.10, -0.14), F(u, -0.14 + 0.08)],
                  (0.98, 0.97, 0.95), outline=False)
        tilt = 0.02 if u < 0.3 else -0.02          # đuôi mắt hơi xếch
        _poly(ctx, [F(u - 0.10, -0.13 + tilt), F(u, -0.13 - 0.06 * openh),
                    F(u + 0.10, -0.13 - tilt), F(u, -0.13 + 0.06 * openh)], DARK, outline=False)
    # sống mũi và cánh mũi
    _seg(ctx, F(0.60, -0.12), F(0.68, 0.08), max(1.0, 1.0 * k), shade(skin, 0.72), outline=False)
    _seg(ctx, F(0.60, 0.10), F(0.72, 0.10), max(1.0, 0.9 * k), shade(skin, 0.7), outline=False)
    # má hồng nhạt
    _ell(ctx, F(0.22, 0.24), 1.2 * R / 10.5 * k, 0.8 * R / 10.5 * k, mix(skin, (0.9, 0.45, 0.4), 0.25))
    _mouth(ctx, F, R, mouth if mouth in ("X", "A", "E", "I", "O", "U", "F") else "X", expr, k)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân (chân ở gốc, 100 đơn vị = 1,8 m).
       view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị (k = 5)."""
    bust = (view == "bust")
    k = 5.0 if bust else 1.0
    off = 65.0 if bust else 0.0
    pz = _pose("idle" if bust else anim, ph)
    rot = math.radians(pz["rot"]); cr, sr = math.cos(rot), math.sin(rot)

    def Q(x, y):
        xr = x * cr - y * sr
        yr = x * sr + y * cr
        return (xr * k, (yr + off) * k)

    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    sash = hex2rgb(kit.get("mau_co", "#795548"))
    under = hex2rgb(kit.get("mau_ao", "#795548"))
    robe_hi = mix(ROBE, (1, 1, 1), 0.30)
    robe_lo = shade(ROBE, 0.62)
    skin_lo = shade(skin, 0.82)

    ctx.save()
    # bóng đổ dưới chân: ánh sáng từ trên bên trái nên bóng lệch về phải
    if not bust and pz["rot"] == 0:
        ctx.save(); ctx.translate(*Q(4, 0)); ctx.scale(36 * k, 6 * k)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        ctx.set_source_rgba(0, 0, 0, 0.28); ctx.fill()

    bob = pz["bob"]; lean = pz["lean"]; st = pz["st"]
    hip = (0.0, -50 - bob)
    sh = _pt(hip, 180 + lean, 28)
    hd = _pt(sh, 180 + lean, 12)
    hx, hy, R = hd[0], hd[1], 10.5

    def arm(a, sleeve, cuff):
        e = _pt(sh, a[0], 14)
        h = _pt(e, a[0] + a[1], 12)
        _seg(ctx, Q(*sh), Q(*e), 8 * k, sleeve)
        _seg(ctx, Q(*e), Q(*h), 10 * k, sleeve)
        # ống tay loe ở cổ tay
        d = (h[0] - e[0], h[1] - e[1]); L = math.hypot(*d) or 1.0
        n = (-d[1] / L, d[0] / L)
        _poly(ctx, [Q(h[0] + n[0] * 4.5, h[1] + n[1] * 4.5), Q(h[0] - n[0] * 4.5, h[1] - n[1] * 4.5),
                    Q(h[0] - d[0] / L * 2 - n[0] * 3, h[1] - d[1] / L * 2 - n[1] * 3),
                    Q(h[0] - d[0] / L * 2 + n[0] * 3, h[1] - d[1] / L * 2 + n[1] * 3)], cuff, lw=1.0)
        _circle(ctx, *Q(*h), 2.6 * k, skin, lw=1.0)
        return h

    # tay xa (tối hơn, nằm khuất)
    arm(pz["aB"], shade(ROBE, 0.70), shade(trim, 0.8))

    # giày dưới gấu váy
    for fx, sgn in ((5.0 + 0.35 * st, 1), (-5.0 - 0.35 * st, -1)):
        lift = max(0.0, -sgn * math.sin(TAU * ph)) * 3.0 if anim in ("walk", "run") else 0.0
        _poly(ctx, [Q(fx - 4, -2 - lift), Q(fx + 6, -2 - lift), Q(fx + 6, 1 - lift), Q(fx - 4, 1 - lift)],
              (0.18, 0.12, 0.09), lw=1.2)

    # thân áo: váy tà rộng
    hemsw = 0.2 * st
    body = [Q(sh[0] - 11, sh[1]), Q(sh[0] + 11, sh[1]),
            Q(hip[0] + 10, hip[1]), Q(hip[0] + 22 + hemsw, -2), Q(hip[0] - 22 + hemsw, -2),
            Q(hip[0] - 10, hip[1])]
    _poly(ctx, body, ROBE, lw=2.0)
    # mặt tối (phía xa ánh sáng: bên phải) và dải sáng bên trái
    _poly(ctx, [Q(sh[0] + 5, sh[1]), Q(sh[0] + 11, sh[1]), Q(hip[0] + 10, hip[1]),
                Q(hip[0] + 22 + hemsw, -2), Q(hip[0] + 8 + hemsw, -2), Q(hip[0] + 4, hip[1])],
          robe_lo, outline=False)
    _poly(ctx, [Q(sh[0] - 9, sh[1] + 2), Q(sh[0] - 4, sh[1] + 2), Q(hip[0] - 8, hip[1] - 2),
                Q(hip[0] - 14 + hemsw, -4), Q(hip[0] - 18 + hemsw, -4)], robe_hi, outline=False)
    # yếm, cổ áo viền vàng
    _poly(ctx, [Q(sh[0] - 4, sh[1]), Q(sh[0] + 4, sh[1]), Q(sh[0] + 1, sh[1] + 12)], under, lw=1.2)
    _seg(ctx, Q(sh[0] - 11, sh[1] + 0.5), Q(sh[0] - 4, sh[1]), 2 * k, trim, outline=False)
    _seg(ctx, Q(sh[0] + 11, sh[1] + 0.5), Q(sh[0] + 4, sh[1]), 2 * k, trim, outline=False)
    # đai lưng và dải buông
    _seg(ctx, Q(hip[0] - 10, hip[1] - 2), Q(hip[0] + 10, hip[1] - 2), 4 * k, sash, outline=False)
    _seg(ctx, Q(hip[0] + 8, hip[1] - 2), Q(hip[0] + 13, hip[1] + 14), 2.5 * k, trim, outline=False)
    _seg(ctx, Q(hip[0] - 22 + hemsw, -2.5), Q(hip[0] + 22 + hemsw, -2.5), 1.5 * k, trim, outline=False)

    # tay gần
    arm(pz["aF"], ROBE, trim)

    # cổ
    _seg(ctx, Q(*sh), Q(hx, hy + 6), 5 * k, skin_lo, outline=False)

    # tai: đặt ở mép đầu bên trái, vẽ trước mặt để ló ra ngoài
    _circle(ctx, *Q(hx - 1.0 * R, hy + 0.15 * R), 2.2 * k, skin_lo, lw=1.0)

    # búi tóc sau gáy: elip liền với tóc, không rời
    _ell(ctx, Q(hx - 1.15 * R, hy - 0.35 * R), 0.62 * R * k, 0.55 * R * k, HAIR)
    # trâm vàng ngắn cài vào búi, góc chếch lên sau
    tip0 = Q(hx - 1.30 * R, hy - 0.45 * R)
    tip1 = Q(hx - 2.05 * R, hy - 1.15 * R)
    _seg(ctx, tip0, tip1, 1.2 * k, GOLD)
    _circle(ctx, *Q(hx - 2.12 * R, hy - 1.22 * R), 1.1 * k, GOLD, lw=0.8)

    # mặt
    _circle(ctx, *Q(hx + 0.15 * R, hy + 0.10 * R), R * k, skin, lw=1.6)
    # bóng tối bên phải mặt (khối đầu)
    ctx.save()
    ctx.arc(*Q(hx + 0.15 * R, hy + 0.10 * R), R * k * 0.98, -0.6, 0.9)
    ctx.set_line_width(2.2 * k); ctx.set_source_rgba(*shade(skin, 0.7), 0.55); ctx.stroke()
    ctx.restore()

    # tóc đen trên đầu: chỏm và mái, phần sau tai
    ctx.set_source_rgb(*HAIR)
    ctx.move_to(*Q(hx - R * 1.02, hy + 0.05 * R))
    for i in range(0, 13):
        a = math.radians(180 + i * 15)
        ctx.line_to(*Q(hx + R * 1.06 * math.cos(a), hy + R * 1.06 * 1.12 * math.sin(a)))
    ctx.close_path(); ctx.fill()
    # mép mái rẽ ngang (đường tóc trán)
    _seg(ctx, Q(hx - 0.8 * R, hy - 0.45 * R), Q(hx + 0.6 * R, hy - 0.75 * R), 2.0 * k, HAIR, outline=False)

    _face(ctx, Q, R, expr, mouth, skin, k)
    ctx.restore()
