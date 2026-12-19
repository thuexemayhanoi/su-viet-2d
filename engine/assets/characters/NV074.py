# -*- coding: utf-8 -*-
"""NV074 - Thái hậu Ỷ Lan (Đại Việt, Lý, năm 1075). Vẽ cutout bằng cairo.

Trang phục theo kit K28 (áo the nâu, viền vàng nhạt), dải lưng và trâm cài tóc
màu nhận diện #D68910. Không vũ khí, không mũ. Quay mặt sang phải.
Nguồn sáng chính ở phía trên-trái: mặt sáng bên trái, mặt tối bên phải, bóng đổ lệch sang phải."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV074", "ten": "Thái hậu Ỷ Lan", "height": 1.0, "mau": "#D68910"}

TAU = math.tau
GOLD = hex2rgb("#D68910")
HAIR = (0.10, 0.08, 0.07)
HAIR_HI = (0.28, 0.24, 0.22)
LIP = (0.52, 0.20, 0.17)
MOUTH_DARK = (0.22, 0.05, 0.05)
TEETH = (0.97, 0.96, 0.92)

# Khẩu hình: (rộng, cao) theo đơn vị R (bán kính đầu)
MOUTH = {
    "X": (0.30, 0.0),    # ngậm: m, b, p
    "A": (0.36, 0.44),   # a, ă, â: há to
    "E": (0.36, 0.20),   # e, ê: hé vừa
    "I": (0.46, 0.08),   # i, y: cười kéo ngang
    "O": (0.20, 0.26),   # o, ô, ơ: tròn đứng
    "U": (0.22, 0.20),   # u, ư: môi chu nhô ra
    "F": (0.34, 0.14),   # ph, v: răng trên chạm môi dưới
}

# bi: hạ/nâng lông mày; tilt: + mày đầu trong hạ xuống (giận/quyết); eye: mở mắt;
# k: khóe miệng (+ cười, - xệ); om: hệ số mở miệng; blush: má hồng
EXPR = {
    "neutral":    dict(bi=0.00, tilt=0.00, eye=0.80, k=0.0,  blush=False, om=1.0),
    "angry":      dict(bi=-0.02, tilt=1.00, eye=0.62, k=-0.9, blush=False, om=1.0),
    "determined": dict(bi=-0.01, tilt=0.55, eye=0.84, k=-0.3, blush=False, om=1.0),
    "sad":        dict(bi=-0.08, tilt=-0.9, eye=0.66, k=-1.2, blush=False, om=0.9),
    "shout":      dict(bi=0.06, tilt=0.35, eye=0.95, k=-0.4, blush=False, om=1.6),
    "smile":      dict(bi=-0.03, tilt=-0.2, eye=0.45, k=1.2, blush=True, om=1.0),
    "fear":       dict(bi=-0.12, tilt=-0.8, eye=1.10, k=-0.6, blush=False, om=0.8),
}


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _shadow(ctx, x, y, rx, ry):
    """Bóng đổ dưới chân, lệch sang phải theo nguồn sáng phía trên-trái."""
    ctx.save()
    ctx.translate(x + 0.10 * rx, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, (0.10, 0.07, 0.05), 0.38)
    ctx.fill()


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(bob=0.0, lean=0.0, aF=(14, 28), aB=(18, 24), step=0.0, kneel=0.0, bow=0.0)
    if anim == "idle":
        p["bob"] = 0.7 * s
    elif anim == "walk":
        p.update(bob=1.6 * abs(s), lean=2.0, aF=(10 + 8 * s, 22), aB=(10 - 8 * s, 22), step=s)
    elif anim == "run":
        p.update(bob=3.0 * abs(s), lean=7.0, aF=(20 + 22 * s, 45), aB=(20 - 22 * s, 45), step=1.4 * s)
    elif anim == "attack":            # hô, giơ tay ra lệnh
        k = min(1.0, ph / 0.5)
        p.update(lean=4 * k, aF=(20 + 70 * k, 25 - 15 * k), aB=(10, 20))
    elif anim == "die":               # quỳ xuống, cúi đầu (không bạo lực)
        k = min(1.0, ph / 0.8)
        p.update(kneel=k, lean=28 * k, bow=k, aF=(20 + 10 * k, 20), aB=(10, 25))
    elif anim == "dead":
        p.update(kneel=1.0, lean=28, bow=1.0, aF=(30, 20), aB=(10, 25))
    return p


def _eye(ctx, x, y, R, open_, lw, fear=False):
    """Mắt phượng: lòng trắng, mí trên dày, tròng đen lớn, có ánh sáng."""
    ew = 0.19 * R
    top = y - open_ * 0.20 * R
    bot = y + 0.09 * R
    path = lambda: (ctx.move_to(x - ew, y),
                    ctx.curve_to(x - ew / 2, top, x + ew / 2, top, x + ew, y - 0.02 * R),
                    ctx.curve_to(x + ew / 2, bot, x - ew / 2, bot, x - ew, y))
    path(); ctx.close_path()
    _rgba(ctx, (0.97, 0.95, 0.90)); ctx.fill_preserve()
    _rgba(ctx, OUTLINE); ctx.set_line_width(max(0.8, lw * 0.5)); ctx.stroke()
    ctx.save(); path(); ctx.close_path(); ctx.clip()
    _circle(ctx, x + 0.03 * R, y - 0.02 * R, 0.11 * R, HAIR, outline=False)
    _circle(ctx, x + 0.06 * R, y - 0.05 * R, 0.030 * R, (1, 1, 1), outline=False)
    ctx.restore()
    # mí trên dày, đuôi mắt hất lên
    ctx.move_to(x - ew * 1.05, y + 0.01 * R)
    ctx.curve_to(x - ew / 2, top - 0.01 * R, x + ew / 2, top - 0.01 * R, x + ew * 1.1, y - 0.06 * R)
    _rgba(ctx, HAIR); ctx.set_line_width(max(1.4, lw * 0.9)); ctx.set_line_cap(1); ctx.stroke()


def _brow(ctx, ox, ix, by, tilt, R, lw):
    """Lông mày dày, đầu trong (ix) hạ theo tilt, đầu ngoài nâng."""
    oy = by - tilt * 0.06 * R
    iy = by + tilt * 0.12 * R
    mx, my = (ox + ix) / 2, by - 0.07 * R
    ctx.set_line_width(max(1.6, lw * 1.25))
    _rgba(ctx, HAIR)
    ctx.set_line_cap(1)
    ctx.move_to(ox, oy)
    ctx.curve_to(mx, my, mx, my, ix, iy)
    ctx.stroke()


def _mouth(ctx, cx, cy, R, shape, e, lw):
    w, h = MOUTH.get(shape, MOUTH["X"])
    w *= R
    h *= R * e["om"]
    mx, my = cx + 0.03 * R, cy + 0.44 * R
    yc = my - e["k"] * 0.06 * R
    L, Rr = mx - w / 2, mx + w / 2
    if shape == "U":                      # môi chu, nhô ra, ring nhỏ
        _circle(ctx, mx + 0.02 * R, yc, w * 0.50, LIP, lw=max(0.8, lw * 0.5))
        _circle(ctx, mx + 0.02 * R, yc, w * 0.24, MOUTH_DARK, outline=False)
        return
    if shape == "F":                      # răng trên chạm môi dưới
        ctx.move_to(L, yc)
        ctx.curve_to(mx - w / 4, yc + h * 1.2, mx + w / 4, yc + h * 1.2, Rr, yc)
        ctx.line_to(Rr, yc - 0.02 * R); ctx.line_to(L, yc - 0.02 * R); ctx.close_path()
        _rgba(ctx, LIP); ctx.fill_preserve()
        _rgba(ctx, OUTLINE); ctx.set_line_width(max(0.8, lw * 0.5)); ctx.stroke()
        _seg(ctx, (L + w * 0.15, yc - 0.01 * R), (Rr - w * 0.15, yc - 0.01 * R), max(1.0, lw * 0.6), TEETH, outline=False)
        return
    if h < 0.02 * R:                      # khép môi (ngậm)
        ctx.move_to(L, yc)
        ctx.curve_to(mx - w / 4, yc + 0.05 * R, mx + w / 4, yc + 0.05 * R, Rr, yc)
        _rgba(ctx, (0.35, 0.14, 0.11))
        ctx.set_line_width(max(1.4, lw * 1.0)); ctx.set_line_cap(1); ctx.stroke()
        return
    up, dn = yc - h * 0.5, yc + h * 0.5

    def path():
        ctx.move_to(L, yc)
        ctx.curve_to(mx - w * 0.25, up - h * 0.3, mx + w * 0.25, up - h * 0.3, Rr, yc)
        ctx.curve_to(mx + w * 0.25, dn + h * 0.45, mx - w * 0.25, dn + h * 0.45, L, yc)
        ctx.close_path()

    path()
    _rgba(ctx, MOUTH_DARK); ctx.fill()
    ctx.save(); path(); ctx.clip()
    _poly(ctx, [(L, yc - h * 0.6), (Rr, yc - h * 0.6), (Rr, yc - h * 0.3), (L, yc - h * 0.3)], TEETH, outline=False)
    ctx.restore()
    path()
    _rgba(ctx, LIP); ctx.set_line_width(max(1.2, lw * 0.9)); ctx.stroke()


def _hair_lines(ctx, cx, cy, R, lw):
    """Vệt tóc chải ngược lên búi để búi không đọc thành khối đen đặc."""
    for k in range(3):
        a = math.radians(-150 + k * 14)
        x0, y0 = cx - 0.95 * R * math.cos(a) * 0.9, cy - 0.95 * R * math.sin(a) * 0.9
        _seg(ctx, (x0, y0), (x0 - 0.25 * R, y0 + 0.30 * R), max(0.8, 0.05 * R), HAIR_HI, outline=False)


def _head(ctx, cx, cy, R, e, mouth, skin, lw):
    dsk = shade(skin, 0.80)
    # búi tóc và trâm vàng (phía sau đầu)
    bx, by = cx - 1.02 * R, cy - 0.38 * R
    _circle(ctx, bx, by, 0.42 * R, HAIR, lw=lw * 0.8)
    _hair_lines(ctx, bx, by, 0.42 * R, lw)
    _seg(ctx, (bx + 0.05 * R, by - 0.08 * R), (bx - 0.80 * R, by - 0.80 * R), max(1.4, 0.10 * R), GOLD, outline=False)
    _circle(ctx, bx - 0.80 * R, by - 0.80 * R, 0.08 * R, GOLD, lw=lw * 0.5)
    # tóc chỏm: bóng đổ bên phải
    _circle(ctx, cx - 0.04 * R, cy - 0.16 * R, 1.06 * R, HAIR, lw=lw)
    _seg(ctx, (cx - 0.62 * R, cy - 0.78 * R), (cx - 0.20 * R, cy - 0.98 * R), max(1.0, 0.06 * R), HAIR_HI, outline=False)
    # mặt: sáng bên trái trên, tối bên phải
    ctx.save()
    ctx.arc(cx, cy, R, 0, TAU)
    ctx.clip()
    _circle(ctx, cx, cy, R * 1.02, dsk, outline=False)
    _circle(ctx, cx - 0.14 * R, cy - 0.10 * R, 0.92 * R, skin, outline=False)
    ctx.restore()
    ctx.arc(cx, cy, R, 0, TAU)
    _rgba(ctx, OUTLINE); ctx.set_line_width(lw); ctx.stroke()
    # tai
    _circle(ctx, cx - 0.90 * R, cy + 0.06 * R, 0.17 * R, dsk, lw=lw * 0.6)
    # mắt và lông mày
    ey = cy - 0.10 * R
    lx, rx = cx - 0.32 * R, cx + 0.22 * R
    _eye(ctx, lx, ey, R, e["eye"], lw)
    _eye(ctx, rx, ey, R, e["eye"], lw)
    by = cy - 0.34 * R + e["bi"] * R
    _brow(ctx, lx - 0.22 * R, lx + 0.20 * R, by, e["tilt"], R, lw)
    _brow(ctx, rx + 0.22 * R, rx - 0.20 * R, by, e["tilt"], R, lw)
    # nếp mũi + cánh mũi + bóng mũi
    _seg(ctx, (cx + 0.10 * R, cy + 0.00 * R), (cx + 0.16 * R, cy + 0.22 * R), max(1.0, 0.06 * R), dsk, outline=False)
    _seg(ctx, (cx + 0.02 * R, cy + 0.24 * R), (cx + 0.16 * R, cy + 0.24 * R), max(1.0, 0.06 * R), shade(skin, 0.60), outline=False)
    _circle(ctx, cx + 0.07 * R, cy + 0.24 * R, 0.03 * R, shade(skin, 0.5), outline=False)
    # nếp mũi-miệng (nhấn biểu cảm)
    if e["k"] > 0.3:
        for sx in (-1, 1):
            _seg(ctx, (cx + 0.12 * R + sx * 0.0, cy + 0.30 * R), (cx + 0.02 * R + sx * 0.14 * R, cy + 0.42 * R),
                 max(0.8, 0.04 * R), shade(skin, 0.6), outline=False)
    # má hồng khi cười
    if e["blush"]:
        for x in (lx - 0.10 * R, rx + 0.12 * R):
            _rgba(ctx, (0.92, 0.45, 0.40), 0.40)
            ctx.arc(x, cy + 0.26 * R, 0.14 * R, 0, TAU)
            ctx.fill()
    _mouth(ctx, cx, cy, R, mouth, e, lw)


def _robe_path(ctx, pts):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()


def _sleeve(ctx, sh, a, cloth, pale, skin):
    """Tay áo the rộng: ống tay loe ở cổ tay, cửa tay màu nhạt, bàn tay ló ra."""
    el = _pt(sh, a[0], 17)
    hd = _pt(el, a[0] + a[1], 15)
    d = math.radians(a[0] + a[1])
    n = (math.cos(d), -math.sin(d))
    _seg(ctx, sh, el, 13, cloth)
    fl = [(el[0] - 6, el[1]), (el[0] + 6, el[1]),
          (hd[0] + 9 * n[0], hd[1] + 9 * n[1]), (hd[0] - 9 * n[0], hd[1] - 9 * n[1])]
    _poly(ctx, fl, cloth, lw=1.6)
    _seg(ctx, (hd[0] - 9 * n[0], hd[1] - 9 * n[1]), (hd[0] + 9 * n[0], hd[1] + 9 * n[1]), 3, pale, outline=False)
    _circle(ctx, hd[0], hd[1] + 2, 3.6, skin, lw=1)
    return hd


def _full(ctx, cloth, trim, skin, e, anim, ph, mouth, lw):
    p = _pose(anim, ph)
    pale = mix(trim, (1, 1, 1), 0.35)
    G = 46 + p["bob"] - 30 * p["kneel"]
    hip = (0.0, -46 - p["bob"] + 30 * p["kneel"])
    _shadow(ctx, 0, 0, 34 + 8 * p["kneel"], 6)
    ctx.save()
    ctx.translate(*hip)
    if p["kneel"] < 0.5:
        st = p["step"] * 7
        for fx in (8 + st, -8 - st):
            _circle(ctx, fx + 3, G - 1.5, 4.0, (0.12, 0.08, 0.06), lw=1)
    # váy the dài, xòe gấu
    hw = 20 + 12 * p["kneel"]
    st = p["step"] * 4
    hem = [(-11, 0), (11, 0), (hw + st, G), (-hw + st, G)]
    _poly(ctx, hem, cloth)
    ctx.save(); _robe_path(ctx, hem); ctx.clip()
    _rgba(ctx, (0.05, 0.03, 0.02), 0.25)
    ctx.rectangle(4, -10, 60, 80); ctx.fill()            # tối bên phải
    _rgba(ctx, (1, 0.97, 0.85), 0.10)
    ctx.rectangle(-60, -10, 40, 80); ctx.fill()          # sáng bên trái
    ctx.restore()
    _seg(ctx, (-hw + st, G - 2), (hw + st, G - 2), 3, trim, outline=False)
    ctx.save()
    ctx.rotate(math.radians(p["lean"]))
    sh_b, sh_f = (-9, -28), (9, -28)
    hB = _sleeve(ctx, sh_b, p["aB"], shade(cloth, 0.82), shade(pale, 0.9), shade(skin, 0.9))
    torso = [(-12, 0), (12, 0), (11, -30), (-11, -30)]
    _poly(ctx, torso, cloth)
    ctx.save(); _robe_path(ctx, torso); ctx.clip()
    _rgba(ctx, (0.05, 0.03, 0.02), 0.25)
    ctx.rectangle(3, -40, 40, 60); ctx.fill()
    _rgba(ctx, (1, 0.97, 0.85), 0.10)
    ctx.rectangle(-30, -40, 30, 60); ctx.fill()
    ctx.restore()
    # cổ áo lót V và dải lưng vàng có đuôi rủ
    _poly(ctx, [(-6, -30), (6, -30), (0, -17)], pale, lw=1.2)
    _seg(ctx, (0, -30), (0, -40), 6, skin, outline=False)
    _poly(ctx, [(-12, -8), (12, -8), (12, -3), (-12, -3)], GOLD, lw=1.2)
    _poly(ctx, [(5, -4), (10, -4), (13, 12), (8, 12)], GOLD, lw=1.2)
    hF = _sleeve(ctx, sh_f, p["aF"], cloth, pale, skin)
    ctx.save()
    ctx.translate(0, -36)
    ctx.rotate(p["bow"] * 0.5)
    ctx.translate(0, 36)
    _head(ctx, 1.5, -49, 9.5, e, mouth, skin, 1.5)
    ctx.restore()
    ctx.restore()
    ctx.restore()


def _bust(ctx, cloth, trim, skin, e, ph, mouth, lw):
    pale = mix(trim, (1, 1, 1), 0.35)
    b = 1.0 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, b)
    # vai và thân áo the: vai dốc, cổ áo chữ V rõ
    body = [(-70, 90), (-66, 24), (-50, -4), (-24, -20), (24, -20), (50, -4), (66, 24), (70, 90)]
    _poly(ctx, body, cloth, lw=2.5)
    ctx.save(); _robe_path(ctx, body); ctx.clip()
    _rgba(ctx, (0.05, 0.03, 0.02), 0.25)
    ctx.rectangle(6, -40, 100, 150); ctx.fill()
    _rgba(ctx, (1, 0.97, 0.85), 0.10)
    ctx.rectangle(-100, -40, 90, 150); ctx.fill()
    ctx.restore()
    _seg(ctx, (-68, 46), (68, 46), 12, GOLD, outline=False)
    _poly(ctx, [(-24, -20), (24, -20), (0, 16)], pale, lw=1.5)
    _seg(ctx, (0, -20), (0, -34), 16, skin, outline=False)
    # hai tay áo đan trước bụng, cửa tay nhạt
    for sx in (-1, 1):
        _poly(ctx, [(sx * 6, 34), (sx * 48, 36), (sx * 36, 62), (sx * 4, 60)], cloth, lw=1.6)
        _poly(ctx, [(sx * 30, 52), (sx * 46, 54), (sx * 40, 66), (sx * 28, 64)], pale, lw=1.0)
    _circle(ctx, -10, 62, 8, skin, lw=1.5)
    _circle(ctx, 10, 62, 8, skin, lw=1.5)
    _head(ctx, 0, -54, 26, e, mouth, skin, 2.6)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    kit = kit or {}
    cloth = hex2rgb(kit.get("mau_ao", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    e = EXPR.get(expr, EXPR["neutral"])
    mouth = mouth if mouth in MOUTH else "X"
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, cloth, trim, skin, e, ph, mouth, 2.2)
    else:
        if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
            anim = "idle"
        _full(ctx, cloth, trim, skin, e, anim, ph, mouth, 2.0)
    ctx.restore()
