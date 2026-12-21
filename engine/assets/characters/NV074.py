# -*- coding: utf-8 -*-
"""NV074 - Thái hậu Ỷ Lan (Đại Việt, Lý, năm 1075). Vẽ cutout bằng cairo.

Áo the nâu theo kit K28, viền vàng nhạt, dải lưng và trâm #D68910. Không vũ khí, không mũ.
Quay mặt sang phải. Nguồn sáng phía trên-trái: mặt sáng bên trái, rim sáng bên phải, bóng đổ lệch phải."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV074", "ten": "Thái hậu Ỷ Lan", "height": 1.0, "mau": "#D68910"}

TAU = math.tau
GOLD = hex2rgb("#D68910")
HAIR = (0.10, 0.08, 0.07)
HAIR_HI = (0.36, 0.31, 0.28)
LIP = (0.55, 0.22, 0.18)
MOUTH_DARK = (0.22, 0.05, 0.05)
TEETH = (0.97, 0.96, 0.92)
RIM = (1.0, 0.95, 0.80)

# Khẩu hình: (rộng, cao) theo R (bán kính đầu)
MOUTH = {
    "X": (0.30, 0.0),   # ngậm: m, b, p
    "A": (0.38, 0.46),  # a, ă, â: há to
    "E": (0.36, 0.20),  # e, ê: hé vừa
    "I": (0.48, 0.07),  # i, y: kéo ngang
    "O": (0.20, 0.28),  # o, ô, ơ: tròn đứng
    "U": (0.22, 0.20),  # u, ư: môi chu nhô ra
    "F": (0.34, 0.14),  # ph, v: răng trên chạm môi dưới
}

# bi: hạ/nâng mày; tilt: mày đầu trong hạ (giận +) hoặc nâng (sợ/buồn -); eye: mở mắt;
# k: khóe miệng (+ cười, - xệ); om: hệ số mở miệng; blush: má hồng
EXPR = {
    "neutral":    dict(bi=0.00, tilt=0.00, eye=0.80, k=0.0,  blush=False, om=1.0),
    "angry":      dict(bi=-0.04, tilt=1.30, eye=0.55, k=-1.2, blush=False, om=1.0),
    "determined": dict(bi=-0.02, tilt=0.70, eye=0.86, k=-0.4, blush=False, om=1.0),
    "sad":        dict(bi=-0.10, tilt=-1.1, eye=0.62, k=-1.6, blush=False, om=0.9),
    "shout":      dict(bi=0.08, tilt=0.40, eye=1.00, k=-0.5, blush=False, om=1.8),
    "smile":      dict(bi=-0.02, tilt=-0.3, eye=0.42, k=1.6, blush=True, om=1.0),
    "fear":       dict(bi=-0.16, tilt=-1.2, eye=1.15, k=-0.8, blush=False, om=0.7),
}


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _stroke(ctx, rgb, lw):
    _rgba(ctx, rgb); ctx.set_line_width(lw); ctx.set_line_cap(1); ctx.stroke()


def _shadow(ctx, x, y, rx, ry):
    """Bóng đổ dưới chân, lệch phải theo nguồn sáng trên-trái."""
    ctx.save()
    ctx.translate(x + 0.12 * rx, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, (0.10, 0.07, 0.05), 0.40)
    ctx.fill()


def _path_clip(ctx, pts):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    c = math.cos(TAU * ph)
    p = dict(bob=0.0, lean=0.0, aF=(14, 28), aB=(18, 24), step=0.0, kneel=0.0, bow=0.0, legs=0.0)
    if anim == "idle":
        p["bob"] = 0.7 * s
    elif anim == "walk":
        p.update(bob=2.2 * abs(s), lean=3.0, aF=(10 + 12 * s, 24), aB=(10 - 12 * s, 24), step=s, legs=1.0)
    elif anim == "run":
        p.update(bob=4.0 * abs(s), lean=9.0, aF=(24 + 28 * s, 50), aB=(24 - 28 * s, 50), step=1.4 * s, legs=1.5)
    elif anim == "attack":            # hô, giơ tay ra lệnh
        k = min(1.0, ph / 0.5)
        p.update(lean=5 * k, aF=(20 + 75 * k, 28 - 18 * k), aB=(12, 22))
    elif anim == "die":               # quỳ xuống, cúi đầu, không bạo lực
        k = min(1.0, ph / 0.8)
        p.update(kneel=k, lean=26 * k, bow=k, aF=(20 + 25 * k, 35 - 15 * k), aB=(10, 25))
    elif anim == "dead":
        p.update(kneel=1.0, lean=26, bow=1.0, aF=(40, 25), aB=(12, 25))
    return p


def _eye(ctx, x, y, R, open_, lw):
    """Mắt phượng: lòng trắng, mí dày, tròng đen, ánh sáng, lông mi đuôi."""
    ew = 0.19 * R
    top = y - open_ * 0.22 * R
    bot = y + 0.10 * R

    def path():
        ctx.move_to(x - ew, y)
        ctx.curve_to(x - ew / 2, top, x + ew / 2, top, x + ew, y - 0.03 * R)
        ctx.curve_to(x + ew / 2, bot, x - ew / 2, bot, x - ew, y)
        ctx.close_path()

    path()
    _rgba(ctx, (0.97, 0.95, 0.90)); ctx.fill_preserve()
    _stroke(ctx, OUTLINE, max(0.8, lw * 0.5))
    ctx.save(); path(); ctx.clip()
    _circle(ctx, x + 0.04 * R, y - 0.01 * R, 0.12 * R, HAIR, outline=False)
    _circle(ctx, x + 0.08 * R, y - 0.05 * R, 0.03 * R, (1, 1, 1), outline=False)
    ctx.restore()
    # mí trên dày, đuôi mắt hất lên
    ctx.move_to(x - ew * 1.08, y + 0.01 * R)
    ctx.curve_to(x - ew / 2, top - 0.02 * R, x + ew / 2, top - 0.02 * R, x + ew * 1.25, y - 0.10 * R)
    _stroke(ctx, HAIR, max(1.5, lw * 0.9))
    # nếp mí dưới mờ
    ctx.move_to(x - ew * 0.6, y + 0.12 * R)
    ctx.curve_to(x, y + 0.16 * R, x + ew * 0.5, y + 0.14 * R, x + ew * 0.8, y + 0.06 * R)
    _stroke(ctx, shade(HAIR, 1.6), max(0.8, lw * 0.35))


def _brow(ctx, ox, ix, by, tilt, R, lw):
    """Lông mày dài cong; đầu trong (ix) theo tilt, đầu ngoài kéo ngược."""
    oy = by - tilt * 0.05 * R
    iy = by + tilt * 0.13 * R
    mx, my = (ox + ix) / 2, by - 0.09 * R
    ctx.move_to(ox, oy)
    ctx.curve_to(mx, my, mx, my, ix, iy)
    _stroke(ctx, HAIR, max(1.0, lw * 0.62))   # 21/12: mày mảnh (bản cũ đậm như mày nam)


def _mouth(ctx, cx, cy, R, shape, e, lw):
    w, h = MOUTH.get(shape, MOUTH["X"])
    w *= R
    h *= R * e["om"]
    mx, my = cx + 0.03 * R, cy + 0.44 * R
    yc = my - e["k"] * 0.06 * R
    L, Rr = mx - w / 2, mx + w / 2
    if shape == "U":                      # môi chu, nhô ra
        _circle(ctx, mx + 0.02 * R, yc, w * 0.50, LIP, lw=max(0.8, lw * 0.5))
        _circle(ctx, mx + 0.02 * R, yc, w * 0.24, MOUTH_DARK, outline=False)
        return
    if shape == "F":                      # răng trên chạm môi dưới
        ctx.move_to(L, yc)
        ctx.curve_to(mx - w / 4, yc + h * 1.2, mx + w / 4, yc + h * 1.2, Rr, yc)
        ctx.line_to(Rr, yc - 0.02 * R); ctx.line_to(L, yc - 0.02 * R); ctx.close_path()
        _rgba(ctx, LIP); ctx.fill_preserve()
        _stroke(ctx, OUTLINE, max(0.8, lw * 0.5))
        _seg(ctx, (L + w * 0.15, yc - 0.01 * R), (Rr - w * 0.15, yc - 0.01 * R), max(1.0, lw * 0.6), TEETH, outline=False)
        return
    if h < 0.02 * R:                      # khép môi
        ctx.move_to(L, yc)
        ctx.curve_to(mx - w / 4, yc + 0.05 * R, mx + w / 4, yc + 0.05 * R, Rr, yc)
        _stroke(ctx, (0.35, 0.14, 0.11), max(1.4, lw * 1.0))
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
    _stroke(ctx, LIP, max(1.2, lw * 0.9))


def _hair(ctx, cx, cy, R, lw):
    """Tóc chỏm có đường chân tóc, vệt sáng và tóc mai, không đặc khối."""
    _circle(ctx, cx - 0.04 * R, cy - 0.18 * R, 1.06 * R, HAIR, lw=lw)
    for k, (a0, a1) in enumerate(((-150, -110), (-100, -70), (-60, -30))):
        ctx.arc(cx - 0.04 * R, cy - 0.18 * R, 0.80 * R, math.radians(a0), math.radians(a1))
        _stroke(ctx, HAIR_HI, max(1.0, 0.05 * R))


def _bun(ctx, cx, cy, R, trim, lw):
    """Búi tóc sau gáy, trâm vàng cắm xuyên và dải lụa rủ."""
    bx, by = cx - 1.02 * R, cy - 0.36 * R
    pale = mix(trim, (1, 1, 1), 0.35)
    ribbon = [(bx - 0.10 * R, by + 0.20 * R), (bx - 0.36 * R, by + 0.70 * R),
              (bx - 0.20 * R, by + 0.95 * R), (bx - 0.02 * R, by + 0.60 * R)]
    _poly(ctx, ribbon, pale, lw=lw * 0.6)
    _circle(ctx, bx, by, 0.42 * R, HAIR, lw=lw * 0.8)
    ctx.arc(bx - 0.04 * R, by - 0.06 * R, 0.26 * R, math.radians(200), math.radians(290))
    _stroke(ctx, HAIR_HI, max(1.0, 0.05 * R))
    _seg(ctx, (bx + 0.05 * R, by - 0.08 * R), (bx - 0.85 * R, by - 0.82 * R), max(1.4, 0.10 * R), GOLD, outline=False)
    _circle(ctx, bx - 0.85 * R, by - 0.82 * R, 0.08 * R, GOLD, lw=lw * 0.5)


def _head(ctx, cx, cy, R, e, mouth, skin, lw, trim):
    dsk = shade(skin, 0.78)
    _bun(ctx, cx, cy, R, trim, lw)
    _hair(ctx, cx, cy, R, lw)
    # mặt: sáng bên trái, tối bên phải, có viền sáng phải
    ctx.save()
    ctx.arc(cx, cy, R, 0, TAU); ctx.clip()
    _circle(ctx, cx, cy, R * 1.02, dsk, outline=False)
    _circle(ctx, cx - 0.14 * R, cy - 0.04 * R, 0.90 * R, skin, outline=False)
    ctx.arc(cx + 0.02 * R, cy + 0.10 * R, 0.96 * R, math.radians(-40), math.radians(80))
    _stroke(ctx, RIM, max(1.0, 0.07 * R))
    ctx.restore()
    # đường chân tóc cong trước trán
    ctx.arc(cx + 0.10 * R, cy - 0.20 * R, 0.90 * R, math.radians(-160), math.radians(-35))
    _stroke(ctx, HAIR, max(1.2, 0.08 * R))
    ctx.arc(cx, cy, R, 0, TAU)
    _stroke(ctx, OUTLINE, lw)
    # tai
    _circle(ctx, cx - 0.90 * R, cy + 0.06 * R, 0.17 * R, dsk, lw=lw * 0.6)
    _circle(ctx, cx - 0.90 * R, cy + 0.06 * R, 0.07 * R, shade(skin, 0.6), outline=False)
    # mắt và mày
    ey = cy - 0.10 * R
    lx, rx = cx - 0.32 * R, cx + 0.22 * R
    _eye(ctx, lx, ey, R, e["eye"], lw)
    _eye(ctx, rx, ey, R, e["eye"], lw)
    by = cy - 0.36 * R + e["bi"] * R
    _brow(ctx, lx - 0.24 * R, lx + 0.20 * R, by, e["tilt"], R, lw)
    _brow(ctx, rx + 0.24 * R, rx - 0.20 * R, by, e["tilt"], R, lw)
    # sống mũi, cánh mũi, bóng mũi
    ctx.move_to(cx + 0.06 * R, cy + 0.00 * R)
    ctx.curve_to(cx + 0.12 * R, cy + 0.10 * R, cx + 0.16 * R, cy + 0.18 * R, cx + 0.12 * R, cy + 0.24 * R)
    _stroke(ctx, dsk, max(1.0, 0.06 * R))
    _seg(ctx, (cx + 0.02 * R, cy + 0.25 * R), (cx + 0.18 * R, cy + 0.25 * R), max(1.0, 0.06 * R), shade(skin, 0.60), outline=False)
    _circle(ctx, cx + 0.06 * R, cy + 0.24 * R, 0.03 * R, shade(skin, 0.5), outline=False)
    # gò má và cằm (đổ bóng nhẹ)
    _circle(ctx, cx + 0.14 * R, cy + 0.36 * R, 0.30 * R, shade(skin, 0.90), outline=False)
    _circle(ctx, cx + 0.04 * R, cy + 0.66 * R, 0.15 * R, shade(skin, 0.92), outline=False)
    # nếp mũi-miệng khi cười/xệ
    if e["k"] != 0:
        for sx in (-1, 1):
            ctx.move_to(cx + 0.14 * R, cy + 0.28 * R)
            ctx.curve_to(cx + 0.14 * R, cy + 0.34 * R, cx + 0.04 * R + sx * 0.02 * R, cy + 0.40 * R,
                         cx - 0.06 * R + sx * 0.02 * R, cy + 0.44 * R + 0.02 * R * e["k"])
            _stroke(ctx, shade(skin, 0.6), max(0.8, 0.045 * R))
    if e["blush"]:
        for x in (lx - 0.10 * R, rx + 0.12 * R):
            _rgba(ctx, (0.92, 0.45, 0.40), 0.40)
            ctx.arc(x, cy + 0.26 * R, 0.14 * R, 0, TAU)
            ctx.fill()
    _mouth(ctx, cx, cy, R, mouth, e, lw)


def _sleeve(ctx, sh, a, cloth, pale, skin, lw):
    """Tay áo the: ống tay ôm, cửa tay loe màu nhạt, cổ tay và bàn tay rõ."""
    el = _pt(sh, a[0], 17)
    hd = _pt(el, a[0] + a[1], 15)
    d = math.radians(a[0] + a[1])
    n = (math.cos(d), -math.sin(d))
    _seg(ctx, sh, el, 12, cloth, outline=True)
    fl = [(el[0] - 5, el[1]), (el[0] + 5, el[1]),
          (hd[0] + 8 * n[0], hd[1] + 8 * n[1]), (hd[0] - 8 * n[0], hd[1] - 8 * n[1])]
    _poly(ctx, fl, cloth, lw=1.5)
    _seg(ctx, (hd[0] - 8 * n[0], hd[1] - 8 * n[1]), (hd[0] + 8 * n[0], hd[1] + 8 * n[1]), 3.5, pale, outline=False)
    _circle(ctx, hd[0], hd[1] + 3, 3.4, skin, lw=1)
    return hd


def _robe_detail(ctx, pts, cloth, trim, pale):
    """Đổ sáng-tối theo nguồn trên-trái và viền rim bên phải."""
    ctx.save(); _path_clip(ctx, pts); ctx.clip()
    _rgba(ctx, (0.05, 0.03, 0.02), 0.28)
    ctx.rectangle(4, -60, 80, 140); ctx.fill()
    _rgba(ctx, RIM, 0.10)
    ctx.rectangle(-80, -60, 60, 140); ctx.fill()
    ctx.restore()


def _full(ctx, cloth, trim, skin, e, anim, ph, mouth, lw):
    p = _pose(anim, ph)
    pale = mix(trim, (1, 1, 1), 0.35)
    G = 46 + p["bob"] - 30 * p["kneel"]
    hip = (0.0, -46 - p["bob"] + 30 * p["kneel"])
    _shadow(ctx, 0, 0, 34 + 8 * p["kneel"], 6)
    ctx.save()
    ctx.translate(*hip)
    # chân lộ ra dưới váy khi đi
    if p["kneel"] < 0.5:
        st = p["step"] * 8 * p["legs"]
        for fx in (8 + st, -8 - st):
            _seg(ctx, (fx * 0.3, -2), (fx, G - 4), 4, (0.16, 0.11, 0.08), outline=False)
            _poly(ctx, [(fx - 2, G - 4), (fx + 7, G - 4), (fx + 7, G - 1), (fx - 2, G - 1)], (0.10, 0.07, 0.05), lw=1)
    # váy the xòe gấu
    hw = 20 + 12 * p["kneel"]
    st = p["step"] * 4
    hem = [(-11, 0), (11, 0), (hw + st, G), (-hw + st, G)]
    _poly(ctx, hem, cloth)
    _robe_detail(ctx, hem, cloth, trim, pale)
    _seg(ctx, (-hw + st, G - 5), (hw + st, G - 5), 5, shade(trim, 0.7), outline=False)
    _seg(ctx, (-hw + st, G - 2), (hw + st, G - 2), 2.5, trim, outline=False)
    ctx.save()
    ctx.rotate(math.radians(p["lean"]))
    sh_b, sh_f = (-9, -28), (9, -28)
    hB = _sleeve(ctx, sh_b, p["aB"], shade(cloth, 0.80), shade(pale, 0.9), shade(skin, 0.9), lw)
    torso = [(-12, 0), (12, 0), (11, -30), (-11, -30)]
    _poly(ctx, torso, cloth)
    _robe_detail(ctx, torso, cloth, trim, pale)
    # cổ áo lớp trong và viền cổ chữ V
    _poly(ctx, [(-7, -31), (7, -31), (0, -15)], pale, lw=1.2)
    _poly(ctx, [(-3, -31), (3, -31), (0, -22)], shade(skin, 0.95), outline=False)
    _seg(ctx, (-9, -31), (0, -16), 1.5, shade(trim, 0.6), outline=False)
    _seg(ctx, (9, -31), (0, -16), 1.5, shade(trim, 0.6), outline=False)
    # đai lưng vàng có đuôi rủ
    _poly(ctx, [(-12, -9), (12, -9), (12, -3), (-12, -3)], GOLD, lw=1.2)
    _poly(ctx, [(4, -4), (10, -4), (13, 13), (7, 13)], GOLD, lw=1.2)
    _seg(ctx, (8, 6), (11, 6), 1.2, pale, outline=False)
    hF = _sleeve(ctx, sh_f, p["aF"], cloth, pale, skin, lw)
    ctx.save()
    ctx.translate(0, -36)
    ctx.rotate(p["bow"] * 0.5)
    ctx.translate(0, 36)
    _head(ctx, 1.5, -49, 9.5, e, mouth, skin, 1.5, trim)
    ctx.restore()
    ctx.restore()
    ctx.restore()


def _bust(ctx, cloth, trim, skin, e, ph, mouth, lw):
    pale = mix(trim, (1, 1, 1), 0.35)
    b = 1.0 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, b)
    body = [(-70, 90), (-66, 24), (-50, -4), (-24, -20), (24, -20), (50, -4), (66, 24), (70, 90)]
    _poly(ctx, body, cloth, lw=2.5)
    _robe_detail(ctx, body, cloth, trim, pale)
    # cổ áo chữ V lớp trong, vai áo có viền
    _poly(ctx, [(-24, -20), (24, -20), (0, 16)], pale, lw=1.5)
    _poly(ctx, [(-10, -20), (10, -20), (0, 4)], shade(skin, 0.95), outline=False)
    _seg(ctx, (-54, -2), (-24, -20), 3, shade(trim, 0.7), outline=False)
    _seg(ctx, (54, -2), (24, -20), 3, shade(trim, 0.7), outline=False)
    _seg(ctx, (-68, 46), (68, 46), 12, GOLD, outline=False)
    _seg(ctx, (-68, 40), (68, 40), 2.5, pale, outline=False)
    # hai tay áo chắp trước bụng, cửa tay nhạt, bàn tay ôm nhau
    for sx in (-1, 1):
        _poly(ctx, [(sx * 6, 34), (sx * 48, 36), (sx * 38, 62), (sx * 4, 60)], cloth, lw=1.6)
        _poly(ctx, [(sx * 30, 52), (sx * 46, 54), (sx * 40, 66), (sx * 28, 64)], pale, lw=1.0)
    _circle(ctx, -9, 58, 7.5, skin, lw=1.5)
    _circle(ctx, 9, 58, 7.5, shade(skin, 0.92), lw=1.5)
    _head(ctx, 0, -54, 26, e, mouth, skin, 2.6, trim)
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
