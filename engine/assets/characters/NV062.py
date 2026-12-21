# -*- coding: utf-8 -*-
"""NV062 - Đinh Toàn, vua nhỏ 6 tuổi (979-980), mặc long bào. Cutout bằng pycairo."""
import math

META = {"id": "NV062", "ten": "Đinh Toàn", "height": 0.62, "self_scaled": True}   # draw() tự nhân height
TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
GOLD = (0.961, 0.690, 0.318)
CHEEK = (0.90, 0.45, 0.42)
HAIR = (0.08, 0.06, 0.05)
HAIR_HI = (0.26, 0.20, 0.17)
EYE = (0.07, 0.05, 0.04)
LIP = (0.62, 0.30, 0.26)
TEETH = (0.97, 0.95, 0.90)
SHOE = (0.16, 0.11, 0.08)
TEAR = (0.62, 0.82, 0.95)
LIGHT_DIR = (-0.6, -0.8)  # ánh sáng từ trái-trên


def _hex(h, default):
    h = (h or default).lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _shade(c, f):
    return tuple(max(0.0, min(1.0, x * f)) for x in c)


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _set(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _poly(ctx, pts, c, lw=1.6, outline=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _set(ctx, c)
    if outline:
        ctx.fill_preserve(); _set(ctx, OUTLINE); ctx.set_line_width(lw); ctx.stroke()
    else:
        ctx.fill()


def _ell(ctx, x, y, rx, ry, c, lw=1.4, outline=True, alpha=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _set(ctx, c, alpha)
    if outline:
        ctx.fill_preserve(); _set(ctx, OUTLINE); ctx.set_line_width(lw); ctx.stroke()
    else:
        ctx.fill()


def _circ(ctx, x, y, r, c, lw=1.6, outline=True, alpha=1.0):
    _ell(ctx, x, y, r, r, c, lw=lw, outline=outline, alpha=alpha)


def _line(ctx, p, q, w, c, outline=True):
    ctx.set_line_cap(1)
    if outline:
        _set(ctx, OUTLINE); ctx.set_line_width(w + 2.5)
        ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    _set(ctx, c); ctx.set_line_width(w)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _pt(o, ang, length):
    a = math.radians(ang)
    return (o[0] + length * math.sin(a), o[1] + length * math.cos(a))


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    c = math.cos(TAU * ph)
    p = dict(bob=0.0, lean=0.0, legs=(0.0, 0.0), armF=(12, 18), armB=(-12, 18),
             rot=0.0, lift=0.0, hem=0.0, fist=False, strike=0.0)
    if anim == "idle":
        p["bob"] = 0.6 * s
        p["armF"] = (10 + 3 * s, 16); p["armB"] = (-10 - 3 * s, 16)
    elif anim == "walk":
        p["bob"] = 1.5 * abs(s) - 0.5
        p["legs"] = (10 * s, -10 * s)
        p["hem"] = 2.0 * abs(c); p["lean"] = 2 + 1.0 * s
        p["armF"] = (-16 * s, 22); p["armB"] = (16 * s, 22)
    elif anim == "run":
        p["bob"] = 3.0 * abs(s) - 1.0
        p["legs"] = (18 * s, -18 * s)
        p["hem"] = 4.0 * abs(c); p["lean"] = 8 + 2 * s
        p["armF"] = (-32 * s + 10, 55); p["armB"] = (32 * s - 10, 55)
    elif anim == "attack":
        # nhịp: kéo về (0-0.3), hất tay ra (0.3-0.5), thu lại (0.5-1)
        if ph < 0.3:
            k = ph / 0.3
            p["armF"] = (-20 * k, 30 + 40 * k); p["lean"] = -3 * k
        elif ph < 0.5:
            k = (ph - 0.3) / 0.2
            p["armF"] = (-20 + 165 * k, 70 - 50 * k); p["lean"] = -3 + 9 * k
            p["strike"] = k
        else:
            k = (ph - 0.5) / 0.5
            p["armF"] = (145 - 145 * k, 20 + 20 * k); p["lean"] = 6 * (1 - k)
        p["armB"] = (-25, 20)
        p["bob"] = 1.0 * abs(s); p["fist"] = True
    elif anim == "die":
        k = min(1.0, ph * 1.3)
        p["rot"] = -90 * k; p["lift"] = 14 * k
        p["armF"] = (60 + 60 * k, 30); p["armB"] = (-60, 30)
    elif anim == "dead":
        p["rot"] = -90; p["lift"] = 14
        p["armF"] = (120, 20); p["armB"] = (-100, 20)
    return p


# biểu cảm: eo mở mắt, by chân mày, inn = độ cao đầu trong chân mày (+ = xuống), cl khóe miệng, tear
EXPR = {
    "neutral":    dict(eo=1.0, by=-7.5, inn=0.0, cl=0.0, tear=False),
    "angry":      dict(eo=0.7, by=-7.0, inn=3.6, cl=0.9, tear=False),
    "determined": dict(eo=0.8, by=-7.2, inn=1.8, cl=0.3, tear=False),
    "sad":        dict(eo=1.0, by=-7.0, inn=-3.4, cl=1.6, tear=True),
    "shout":      dict(eo=1.35, by=-9.5, inn=-1.0, cl=0.0, tear=False),
    "smile":      dict(eo=0.3, by=-8.0, inn=-0.5, cl=-1.4, tear=False),
    "fear":       dict(eo=1.5, by=-11.0, inn=-3.6, cl=0.2, tear=False),
}

# viseme: (rộng, cao, kiểu) - đã phóng to để đọc được ở cỡ nhỏ
VISEME = {
    "X": (3.6, 0.0, "closed"), "A": (4.4, 4.8, "open"), "E": (5.0, 3.0, "open"),
    "I": (5.8, 1.8, "spread"), "O": (3.2, 4.2, "open"), "U": (3.0, 3.0, "pout"),
    "F": (4.0, 2.6, "teeth"),
}


def _eye(ctx, ex, ey, e, side):
    if e["cl"] < -1 and e["eo"] < 0.4:   # cười mắt cong
        ctx.set_line_width(1.6); _set(ctx, EYE)
        ctx.arc(ex, ey + 1.0, 2.6, math.pi * 1.15, math.pi * 1.85); ctx.stroke()
        return
    _ell(ctx, ex, ey, 2.3, 2.9 * e["eo"], EYE, lw=0.8, outline=False)
    _circ(ctx, ex + 0.9, ey - 1.1, 0.9, (1, 1, 1), outline=False)
    _set(ctx, OUTLINE); ctx.set_line_width(0.9)
    ctx.arc(ex, ey + 0.3, 2.8, math.pi * 1.05, math.pi * 1.95); ctx.stroke()   # mí dưới
    if e["tear"]:
        _ell(ctx, ex + 0.5 * side, ey + 5.2, 1.5, 2.2, TEAR, lw=0.8)
        _circ(ctx, ex + 0.5 * side - 0.4, ey + 4.6, 0.5, (1, 1, 1), outline=False)


def _brow(ctx, ex, by, inn, side):
    ins = -side
    p1 = (ex - 3.4 * ins, by - inn * 0.35)
    p2 = (ex + 3.4 * ins, by + inn * 0.9)
    _line(ctx, p1, p2, 2.0, HAIR)


def _mouth(ctx, mx, my, mouth, expr_key):
    e = EXPR.get(expr_key, EXPR["neutral"])
    rx, ry, kind = VISEME.get(mouth, VISEME["X"])
    if expr_key == "shout" and kind != "closed":
        rx *= 1.1; ry *= 1.2
    cl = e["cl"]
    if kind == "closed":
        ctx.set_line_width(1.5); _set(ctx, LIP)
        ctx.move_to(mx - rx, my - cl * 0.5)
        ctx.curve_to(mx - rx * 0.3, my + 0.6, mx + rx * 0.3, my + 0.6, mx + rx, my - cl * 0.5)
        ctx.stroke()
        return
    if kind == "spread":
        _poly(ctx, [(mx - rx, my - 0.4), (mx + rx, my - 0.9), (mx + rx - 0.6, my + ry * 0.6), (mx - rx + 0.6, my + ry * 0.7)],
              (0.30, 0.09, 0.09), lw=1.0)
        _line(ctx, (mx - rx * 0.8, my + 0.1), (mx + rx * 0.8, my + 0.1), 0.7, (0.55, 0.22, 0.2), outline=False)
        return
    if kind == "pout":
        _ell(ctx, mx, my, rx + 1.0, ry + 0.9, LIP, lw=1.2)
        _ell(ctx, mx + 0.2, my + 0.2, rx * 0.5, ry * 0.45, (0.20, 0.06, 0.06), lw=0.6)
        _line(ctx, (mx - 1.2, my - ry - 0.8), (mx + 1.2, my - ry - 0.8), 0.8, _shade(LIP, 1.3), outline=False)
        return
    if kind == "teeth":
        _poly(ctx, [(mx - rx, my - 0.8), (mx + rx, my - 0.8), (mx + rx - 0.4, my + 1.2), (mx - rx + 0.4, my + 1.2)],
              TEETH, lw=0.9)
        _ell(ctx, mx + 0.3, my + 2.2, rx * 0.95, ry * 0.6, LIP, lw=1.0)
        _line(ctx, (mx - rx * 0.5, my + 1.6), (mx + rx * 0.5, my + 1.6), 0.6, (0.9, 0.5, 0.5), outline=False)
        return
    _ell(ctx, mx, my + cl * 0.3, rx, ry + 0.3, (0.28, 0.09, 0.09), lw=1.2)
    if ry > 2.4:
        _ell(ctx, mx, my + ry * 0.45 + cl * 0.3, rx * 0.6, ry * 0.35, (0.80, 0.38, 0.38), lw=0.5, outline=False)
        _ell(ctx, mx, my + ry * 0.8 + cl * 0.2, rx * 0.5, ry * 0.2, LIP, lw=0.6, outline=False)


def _head(ctx, hc, skin, expr_key, mouth):
    hx, hy = hc
    e = EXPR.get(expr_key, EXPR["neutral"])
    _circ(ctx, hx - 0.5, hy - 1.0, 16.5, HAIR, lw=1.6)
    _circ(ctx, hx - 11.5, hy - 16.0, 5.5, HAIR, lw=1.4)
    _circ(ctx, hx - 13.5, hy - 17.5, 1.8, HAIR_HI, outline=False, alpha=0.9)
    _line(ctx, (hx - 15.5, hy - 19.5), (hx - 6.5, hy - 14.5), 2.2, GOLD)
    _circ(ctx, hx - 13.0, hy + 1.5, 3.4, skin, lw=1.2)
    _ell(ctx, hx - 14.0, hy + 2.0, 2.2, 3.0, _shade(skin, 0.88), lw=1.0)
    _circ(ctx, hx, hy + 1.5, 15.0, skin, lw=1.8)
    # bóng mặt hình lưỡi liềm: ánh sáng trái-trên nên tối ở mép phải
    ctx.save()
    ctx.arc(hx, hy + 1.5, 15.0, 0, TAU); ctx.clip()
    ctx.new_path()
    ctx.rectangle(hx - 20, hy - 20, 40, 44)
    ctx.arc(hx - 4.5, hy + 0.5, 14.5, 0, TAU)
    ctx.set_fill_rule(1)  # EVEN_ODD
    _set(ctx, (0.25, 0.14, 0.06), 0.30)
    ctx.fill()
    ctx.restore()
    _circ(ctx, hx - 6.0, hy + 4.5, 2.2, (1, 0.9, 0.75), outline=False, alpha=0.4)
    _circ(ctx, hx + 6.0, hy + 5.5, 2.4, CHEEK, outline=False, alpha=0.35)
    _poly(ctx, [(hx - 12, hy - 11), (hx + 12, hy - 11), (hx + 10, hy - 17), (hx - 10, hy - 17)], (0.06, 0.05, 0.05), lw=1.2)
    _line(ctx, (hx - 12, hy - 11.5), (hx + 12, hy - 11.5), 1.6, GOLD, outline=False)
    _line(ctx, (hx - 9, hy - 16.5), (hx + 9, hy - 16.5), 1.0, GOLD, outline=False)
    ex_far, ex_near = hx - 4.0, hx + 5.0
    for ex, side in ((ex_far, -1), (ex_near, 1)):
        _brow(ctx, ex, hy + e["by"], e["inn"], side)
        _eye(ctx, ex, hy - 1.5, e, side)
    # sống mũi: một nét sáng và bóng cánh mũi đổ khối
    ctx.set_line_width(1.2); _set(ctx, _shade(skin, 0.6))
    ctx.move_to(hx + 4.0, hy + 2.0); ctx.line_to(hx + 6.0, hy + 5.2); ctx.line_to(hx + 4.0, hy + 5.8); ctx.stroke()
    _ell(ctx, hx + 6.6, hy + 2.8, 1.2, 2.6, _shade(skin, 0.82), lw=0, outline=False)
    _circ(ctx, hx + 4.2, hy + 5.6, 0.8, _shade(skin, 0.5), outline=False)
    _mouth(ctx, hx + 2.0, hy + 9.0, mouth, expr_key)
    # tóc mái: mép dưới trên mày (mép cũ ở ngang mắt che cả mắt lẫn mày thành một dải đen, 21/12)
    _poly(ctx, [(hx - 14.8, hy - 3.0), (hx - 12.0, hy - 8.8), (hx - 4.0, hy - 9.6), (hx + 6.0, hy - 9.8),
                (hx + 13.2, hy - 9.0), (hx + 12.4, hy - 11.2), (hx - 12.4, hy - 11.2), (hx - 15.4, hy - 6.0)],
          HAIR, lw=1.2)


def _arm(ctx, sh, ang, cloth, skin, trim, sleeve_w, fist=False):
    a0, a1 = ang
    e = _pt(sh, a0, 15)
    h = _pt(e, a0 + a1, 14)
    _line(ctx, sh, e, sleeve_w, cloth)
    _line(ctx, e, h, sleeve_w + 3, cloth)     # tay áo loe ra (long bào)
    _line(ctx, (e[0] + 1.5, e[1] - 2), (e[0] - 2.5, e[1] + 2), 1.0, _shade(cloth, 0.7), outline=False)  # nếp khuỷu
    _line(ctx, (h[0] - 3.5 * math.cos(math.radians(a0)), h[1] - 3.5 * math.sin(math.radians(a0))),
          (h[0] + 3.5 * math.cos(math.radians(a0)), h[1] + 3.5 * math.sin(math.radians(a0))),
          1.6, trim, outline=False)
    if fist:
        _circ(ctx, h[0], h[1], 4.2, skin, lw=1.1)
        _line(ctx, (h[0] - 1, h[1] - 4), (h[0] + 2, h[1] - 4), 1.2, OUTLINE, outline=False)
    else:
        _circ(ctx, h[0], h[1] + 1.0, 3.6, skin, lw=1.1)
    return h


def _figure(ctx, kit, anim, ph, expr, mouth):
    p = _pose(anim, ph)
    cloth = _hex(kit.get("mau_ao"), "#795548")
    trim = _hex(kit.get("mau_vien"), "#FFE082")
    skin = _hex(kit.get("mau_da"), "#C68E5A")
    ctx.save()
    if p["rot"]:
        ctx.translate(0, -30); ctx.rotate(math.radians(p["rot"])); ctx.translate(0, 30)
    ctx.translate(0, p["lift"])
    bob = p["bob"]
    ox = p["lean"] * 0.5
    sh_y = -60 - bob
    shB = (-12 + ox, sh_y); shF = (12 + ox, sh_y)
    _arm(ctx, shB, p["armB"], _shade(cloth, 0.62), skin, trim, 12)
    lx, rx_ = p["legs"]
    for x0, sw in ((-6, lx), (6, rx_)):
        top = (x0 + ox * 0.3, -30 - bob * 0.5)
        foot = (x0 + sw * 0.9 + 1, -5)
        _line(ctx, top, foot, 7.5, _shade(cloth, 0.55))
        _ell(ctx, foot[0] + 3, -3.0, 5.6, 2.8, SHOE, lw=1.0)
    gh = -2 + p["hem"]
    robe = [(-14 + ox, -66 - bob), (14 + ox, -66 - bob), (18 + ox, sh_y + 2),
            (13, -28), (23, gh), (-23, gh), (-13, -28), (-18 + ox, sh_y + 2)]
    _poly(ctx, robe, cloth, lw=1.8)
    ctx.save()
    ctx.move_to(*robe[0])
    for q in robe[1:]:
        ctx.line_to(*q)
    ctx.close_path(); ctx.clip()
    # khối tối rõ phía phải (ngược ánh sáng) và dải sáng trái-trên
    _poly(ctx, [(4, -90), (40, -90), (40, gh + 4), (6, gh + 4)], (0.12, 0.06, 0.03), lw=0, outline=False)
    ctx.rectangle(2, -90, 60, 100); ctx.clip()
    _set(ctx, (0.10, 0.05, 0.02), 0.34); ctx.paint()
    _poly(ctx, [(-20, -70), (-7, -70), (-14, gh + 2), (-24, gh + 2)], _mix(cloth, (1, 0.95, 0.85), 0.35),
          lw=0, outline=False)
    _ell(ctx, 3 + ox, -62 - bob, 13, 4.5, (0.05, 0.02, 0.01), lw=0, outline=False, alpha=0.32)
    ctx.restore()
    _poly(ctx, [(-8 + ox, -66 - bob), (0 + ox, -50 - bob), (8 + ox, -66 - bob)], trim, lw=0.8, outline=False)
    _line(ctx, (-7 + ox, -67 - bob), (0 + ox, -50 - bob), 2.0, trim, outline=False)
    _line(ctx, (0 + ox, -50 - bob), (7 + ox, -67 - bob), 2.0, trim, outline=False)
    _poly(ctx, [(-13, -34), (13, -34), (13.5, -29), (-13, -29)], GOLD, lw=1.2)
    dx, dy = ox * 0.5, -46 - bob * 0.5
    _circ(ctx, dx, dy, 5.0, GOLD, lw=1.0)
    _circ(ctx, dx - 1.5, dy - 1.5, 1.4, (1, 0.95, 0.8), outline=False)
    _circ(ctx, dx, dy, 2.0, _shade(GOLD, 0.7), outline=False)
    ctx.set_line_width(1.0); _set(ctx, _shade(GOLD, 0.8))
    ctx.arc(dx - 7, dy + 3, 3.0, -0.8, 1.2); ctx.stroke()
    ctx.arc(dx + 7, dy - 3, 3.0, 2.0, 4.6); ctx.stroke()
    _line(ctx, (-22, gh - 1.5), (22, gh - 1.5), 2.6, trim)
    _arm(ctx, shF, p["armF"], cloth, skin, trim, 13, fist=p["fist"])
    _poly(ctx, [(-4 + ox, -68 - bob), (4 + ox, -68 - bob), (4 + ox, -58 - bob), (-4 + ox, -58 - bob)],
          _shade(skin, 0.85), lw=1.0)
    hc = (ox * 1.2 + 1.0, -82 - bob)
    _head(ctx, hc, skin, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc chạm đất, 100 đơn vị = 1,8 m (nhân META height).
    view="bust": cận cảnh, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle|walk|run|attack|die|dead. expr: neutral|angry|determined|sad|shout|smile|fear.
    mouth: X|A|E|I|O|U|F."""
    if kit is None:
        kit = {}
    ctx.save()
    if view == "bust":
        ctx.rectangle(-120, -120, 240, 180); ctx.clip()
        k = 60.0 / 32.0
        ctx.translate(0, -42); ctx.scale(k, k); ctx.translate(0, 82)
        _figure(ctx, kit, "idle", ph, expr, mouth)
    else:
        H = META["height"]
        _ell(ctx, 16, 0.5, 34 * H + 6, 4.5, (0.05, 0.03, 0.02), lw=0, outline=False, alpha=0.28)
        _ell(ctx, 4, 0.5, 24 * H, 3.0, (0.05, 0.03, 0.02), lw=0, outline=False, alpha=0.38)
        ctx.scale(H, H)
        _figure(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
