# -*- coding: utf-8 -*-
"""CV07 - Ngựa Mông Cổ: thân thấp chắc, chân ngắn, bờm rủ, đuôi dài, lông bụng thô.
Vẽ bằng cairo theo kiểu cắt giấy: viền nâu sẫm, mảng màu phẳng kết hợp gradient đổ khối.
Nguồn sáng trên-trái: lưng sáng, bụng và mông tối, bóng đổ lệch về phải dưới chân.
Gốc tọa độ = điểm chạm đất, ngựa quay mặt sang phải. 100 đơn vị = 1,8 m."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "CV07", "ten": "Ngựa Mông Cổ", "height_m": 1.35}

TAU = math.tau
COAT = (0.58, 0.45, 0.30)
COAT_HI = (0.76, 0.63, 0.46)
COAT_LO = (0.33, 0.23, 0.15)
COAT_FAR = (0.40, 0.29, 0.19)
MANE = (0.13, 0.09, 0.07)
MANE_HI = (0.30, 0.22, 0.16)
LEATHER = (0.30, 0.20, 0.12)
EYE_SHINE = (0.95, 0.92, 0.85)

LEG_TOP = {"nh": (-40, -34), "fh": (-50, -34), "nf": (32, -34), "ff": (26, -34)}
FAR = ("fh", "ff")
LEG_PHASE = {"nh": 0.00, "fh": 0.10, "nf": 0.45, "ff": 0.55}   # gallop
WALK_PHASE = {"nh": 0.00, "nf": 0.25, "fh": 0.50, "ff": 0.75}  # đi bộ


def _grad_fill(ctx, p0, p1, stops, lw=2.0):
    """Tô path bằng gradient tuyến tính rồi viền nâu sẫm."""
    pat = cairo.LinearGradient(p0[0], p0[1], p1[0], p1[1])
    for off, rgb in stops:
        pat.add_color_stop_rgb(off, *rgb)
    ctx.set_source(pat)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()


def _ell(ctx, cx, cy, rx, ry, rot=0.0):
    """Đường elip (chỉ tạo path)."""
    ctx.save()
    ctx.translate(cx, cy); ctx.rotate(rot); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _limb(ctx, pts, w, col):
    """Polyline liền mạch: viền nâu rồi tô màu một lần, khớp tròn."""
    ctx.set_line_cap(1); ctx.set_line_join(1)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_width(w + 3); ctx.set_source_rgb(*OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(w); ctx.set_source_rgb(*col); ctx.stroke()


def _body_path(ctx, by):
    """Thân chắc: lưng cong nhẹ, ngực đầy, bụng thấp, mông tròn."""
    ctx.move_to(-54, -56 + by)
    ctx.curve_to(-54, -76 + by, -20, -77 + by, 10, -74 + by)
    ctx.curve_to(26, -72 + by, 40, -68 + by, 44, -56 + by)
    ctx.curve_to(46, -42 + by, 36, -36 + by, 20, -36 + by)
    ctx.curve_to(0, -32 + by, -30, -32 + by, -44, -36 + by)
    ctx.curve_to(-52, -40 + by, -56, -48 + by, -54, -56 + by)
    ctx.close_path()


def _neck_path(ctx, by):
    """Cổ dày, gốc nằm sâu trong thân để che mối nối."""
    ctx.move_to(0, -62 + by)
    ctx.curve_to(18, -84 + by, 36, -104 + by, 50, -124 + by)
    ctx.line_to(58, -118 + by)
    ctx.curve_to(50, -100 + by, 42, -80 + by, 40, -54 + by)
    ctx.curve_to(36, -44 + by, 26, -40 + by, 14, -44 + by)
    ctx.close_path()


def _head_path(ctx, by):
    """Đầu to, trán dốc, mõm thon vừa phải, hàm dưới rõ."""
    ctx.move_to(42, -124 + by)
    ctx.curve_to(50, -132 + by, 64, -131 + by, 72, -123 + by)
    ctx.curve_to(80, -116 + by, 88, -110 + by, 96, -103 + by)
    ctx.curve_to(100, -99 + by, 98, -92 + by, 91, -92 + by)
    ctx.line_to(78, -94 + by)
    ctx.curve_to(66, -90 + by, 56, -94 + by, 46, -100 + by)
    ctx.close_path()


def _leg_angles(names, anim, ph):
    """Góc (trên, dưới) cho từng chân. Khớp gập khi vó nhấc lên, không gập ngược."""
    res = {}
    if anim in ("run", "attack"):
        amp, offs = 34.0, LEG_PHASE
    else:
        amp, offs = 20.0, WALK_PHASE
    for k in names:
        t = TAU * (ph + offs[k])
        s, c = math.sin(t), math.cos(t)
        up = amp * s
        bend = 26.0 * max(0.0, c)            # khi nhấc vó, cẳng gập lên
        lo = up * 0.45 - bend
        res[k] = (up, lo)
    return res


def _leg(ctx, top, up, lo, col, far=False, light=True):
    """Chân hai đoạn: đổ khối (dải tối bên phải, dải sáng bên trái), vó đen, bóng tiếp xúc."""
    knee = _pt(top, up, 20)
    hoof = _pt(knee, lo, 19)
    _limb(ctx, [top, knee, hoof], 8.5, col)
    if light and not far:
        ctx.set_line_cap(1); ctx.set_line_width(1.8)
        ctx.set_source_rgba(*COAT_HI, 0.85)
        ctx.move_to(top[0] - 2.2, top[1] + 3)
        ctx.line_to(knee[0] - 2.2, knee[1] - 1)
        ctx.stroke()
    _poly(ctx, [(hoof[0] - 4.5, hoof[1] - 2), (hoof[0] + 4.5, hoof[1] - 2),
                (hoof[0] + 4.8, hoof[1] + 2.5), (hoof[0] - 4.8, hoof[1] + 2.5)], MANE, lw=1)


def _tail(ctx, by, sway):
    """Đuôi dài thon, rủ xuống và đung đưa theo nhịp."""
    ctx.move_to(-54, -66 + by)
    ctx.curve_to(-80 - sway, -62 + by, -92 - sway, -28, -84 + sway * 0.5, -2)
    ctx.set_line_cap(1)
    ctx.set_line_width(13); ctx.set_source_rgb(*OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(9); ctx.set_source_rgb(*MANE); ctx.stroke_preserve()
    ctx.set_line_width(2); ctx.set_source_rgba(*MANE_HI, 0.8); ctx.stroke()


def _mane(ctx, by, nod):
    """Bờm: các sợi cong thuôn dần, rủ về phía sau dọc sống cổ. Không random."""
    for i in range(6):
        t = i / 5.0
        bx = 4 + t * 40
        byy = -70 + t * (-46) + by + nod * 0.3          # gốc dọc sống cổ
        L = 22 - 6 * t
        tip = (bx - 16 - 3 * (i % 2), byy + 8 + 3 * t)   # rủ xuống, uốn về sau
        ctx.move_to(bx - 5, byy + 3)
        ctx.curve_to(bx - 10, byy - L * 0.25, bx - 12, byy + L * 0.2, tip[0], tip[1])
        ctx.curve_to(bx - 9, byy + L * 0.1, bx - 2, byy + 2, bx + 4, byy + 4)
        ctx.close_path()
        ctx.set_source_rgb(*MANE); ctx.fill_preserve()
        ctx.set_line_width(1.2); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
        ctx.move_to(bx - 3, byy + 2)
        ctx.curve_to(bx - 7, byy + L * 0.1, bx - 9, byy + L * 0.25, tip[0] + 2, tip[1] - 1)
        ctx.set_line_width(1.0); ctx.set_source_rgba(*MANE_HI, 0.9); ctx.stroke()
    # chùm lông trán rủ xuống giữa hai tai
    ctx.move_to(44, -126 + by + nod)
    ctx.curve_to(54, -122 + by + nod, 58, -112 + by + nod, 52, -102 + by + nod)
    ctx.curve_to(48, -110 + by + nod, 44, -116 + by + nod, 42, -120 + by + nod)
    ctx.close_path()
    ctx.set_source_rgb(*MANE); ctx.fill_preserve()
    ctx.set_line_width(1.2); ctx.set_source_rgb(*OUTLINE); ctx.stroke()


def _head(ctx, by, nod):
    """Hai tai nhọn đặt trên đỉnh đầu, đầu có má tối, hàm dưới, mắt và mũi."""
    hy = by + nod
    for ex in (46, 55):
        ctx.move_to(ex - 4, -126 + hy)
        ctx.line_to(ex, -139 + hy)
        ctx.line_to(ex + 4, -126 + hy)
        ctx.close_path()
        ctx.set_source_rgb(*MANE); ctx.fill_preserve()
        ctx.set_line_width(1.2); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    _head_path(ctx, hy)
    _grad_fill(ctx, (40, -130 + by), (96, -92 + by),
               [(0.0, COAT_HI), (0.55, COAT), (1.0, COAT_LO)], 2.0)
    _poly(ctx, [(50, -102 + hy), (76, -92 + hy), (86, -90 + hy), (62, -86 + hy), (48, -94 + hy)],
          shade(COAT, 0.72), lw=1.2)
    _circle(ctx, 66, -115 + hy, 3.2, EYE_SHINE, outline=False)
    _circle(ctx, 66.8, -115 + hy, 2.0, OUTLINE, outline=False)
    _circle(ctx, 92, -101 + hy, 1.8, OUTLINE, outline=False)


def _shadow(ctx, fall, alpha):
    """Bóng đổ dưới đất, lệch về phải (nguồn sáng trên-trái)."""
    ctx.set_source_rgba(0.0, 0.0, 0.0, alpha)
    _ell(ctx, 10 + 6 * fall, -1, 80 - 14 * fall, 7)
    ctx.fill()


def _contact(ctx, top_of, names, legs, fall):
    """Bóng tiếp xúc nhỏ dưới mỗi vó để chân dính xuống đất."""
    ctx.set_source_rgba(0.0, 0.0, 0.0, 0.35 * (1 - 0.5 * fall))
    for k in names:
        up, lo = legs[k]
        top = top_of(k)
        hoof = _pt(_pt(top, up, 20), lo, 19)
        if hoof[1] > -6:
            _ell(ctx, hoof[0] + 1, -0.5, 7, 2.2)
            ctx.fill()


def _saddle(ctx, kit, by):
    """Thảm yên ôm theo lưng, rủ hai bên, viền vàng; yên da có bóng."""
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    ctx.move_to(-28, -76 + by)
    ctx.curve_to(-8, -72 + by, 10, -74 + by, 24, -72 + by)
    ctx.curve_to(26, -60 + by, 24, -48 + by, 16, -40 + by)
    ctx.curve_to(4, -36 + by, -12, -40 + by, -22, -46 + by)
    ctx.curve_to(-30, -52 + by, -32, -64 + by, -28, -76 + by)
    ctx.close_path()
    ctx.set_source_rgb(*cloth); ctx.fill_preserve()
    ctx.set_line_width(1.6); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    ctx.move_to(-24, -48 + by)
    ctx.curve_to(-12, -42 + by, 4, -40 + by, 16, -44 + by)
    ctx.set_line_width(2.4); ctx.set_source_rgb(*trim); ctx.stroke()
    # yên da: khối đặt trên lưng, có bóng đổ dưới và điểm sáng trên-trái
    ctx.save()
    ctx.translate(-4, -78 + by); ctx.scale(1.0, 0.42)
    ctx.arc(0, 0, 16, math.pi, TAU)
    ctx.restore()
    ctx.close_path()
    ctx.set_source_rgb(*LEATHER); ctx.fill_preserve()
    ctx.set_line_width(1.4); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    _ell(ctx, -6, -80 + by, 6, 1.2, -0.1)
    ctx.set_source_rgba(*COAT_HI, 0.5); ctx.fill()


def _belly_fur(ctx, by):
    """Vài chùm lông thô ở bụng: đường viền không đều thể hiện ngựa Mông Cổ mùa đông."""
    for x in (-30, -18, -6, 6, 18, 30):
        ctx.move_to(x - 4, -36 + by)
        ctx.line_to(x, -29 + by)
        ctx.line_to(x + 4, -36 + by)
        ctx.close_path()
        ctx.set_source_rgb(*COAT_LO); ctx.fill_preserve()
        ctx.set_line_width(1.0); ctx.set_source_rgb(*OUTLINE); ctx.stroke()


def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """Vẽ ngựa Mông Cổ. rider: hàm rider(ctx) vẽ người cưỡi (đã translate tới chỗ ngồi)."""
    if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
        anim = "idle"
    ph = ph % 1.0
    running = anim in ("run", "attack")

    by = sway = nod = fall = 0.0
    if anim == "idle":
        by = 0.8 * math.sin(TAU * ph)
        nod = 2.0 * math.sin(TAU * ph)
        sway = 4.0 * math.sin(TAU * ph)
    elif anim in ("walk", "run", "attack"):
        # thân nhún theo hai bước mỗi chu kỳ, đầu gật theo nhịp
        by = (4.5 if running else 2.0) * abs(math.sin(TAU * ph))
        nod = (5.0 if running else 1.5) * math.sin(TAU * ph)
        sway = (10.0 if running else 4.0) * math.sin(TAU * ph)
    elif anim == "die":
        fall = min(1.0, ph * 1.3)
    elif anim == "dead":
        fall = 1.0

    names = list(LEG_TOP)
    if fall > 0:
        legs = {k: (20.0 * fall * (1 if k[1] == "f" else -1) + 8 * math.sin(TAU * ph), 10.0)
                for k in names}
    else:
        legs = _leg_angles(names, anim, ph)

    def top_of(k):
        x, y = LEG_TOP[k]
        return (x, y + by)

    ctx.save()
    _shadow(ctx, fall, 0.25 * (1 - 0.3 * fall))
    _contact(ctx, top_of, names, legs, fall)

    if fall > 0:
        ctx.translate(-10, -6)
        ctx.rotate(math.radians(-82 * fall))
        ctx.translate(10, 6)

    # chân phía xa (tối hơn, vẽ trước thân)
    for k in FAR:
        up, lo = legs[k]
        _leg(ctx, top_of(k), up, lo, COAT_FAR, far=True)

    _tail(ctx, by, sway)

    # cổ và bờm vẽ trước thân để gốc cổ bị thân che
    _neck_path(ctx, by)
    _grad_fill(ctx, (-40, -80 + by), (30, -30 + by),
               [(0.0, COAT_HI), (0.45, COAT), (1.0, COAT_LO)], 2.0)
    _mane(ctx, by, nod)

    # thân: gradient đổ khối cùng hướng sáng với cổ
    _body_path(ctx, by)
    _grad_fill(ctx, (-40, -80 + by), (30, -30 + by),
               [(0.0, COAT_HI), (0.45, COAT), (1.0, COAT_LO)], 2.2)
    ctx.save()
    _body_path(ctx, by)
    ctx.clip()
    shade_pat = cairo.LinearGradient(0, -78 + by, 0, -32 + by)
    shade_pat.add_color_stop_rgba(0.0, 0.20, 0.12, 0.07, 0.0)
    shade_pat.add_color_stop_rgba(0.55, 0.20, 0.12, 0.07, 0.12)
    shade_pat.add_color_stop_rgba(1.0, 0.20, 0.12, 0.07, 0.40)
    ctx.set_source(shade_pat)
    ctx.paint()
    back_pat = cairo.LinearGradient(-56, 0, -20, 0)
    back_pat.add_color_stop_rgba(0.0, 0.20, 0.12, 0.07, 0.30)
    back_pat.add_color_stop_rgba(1.0, 0.20, 0.12, 0.07, 0.0)
    ctx.set_source(back_pat)
    ctx.paint()
    hl = cairo.LinearGradient(-30, 0, 30, 0)
    hl.add_color_stop_rgba(0.0, 1.0, 0.95, 0.80, 0.0)
    hl.add_color_stop_rgba(0.5, 1.0, 0.95, 0.80, 0.32)
    hl.add_color_stop_rgba(1.0, 1.0, 0.95, 0.80, 0.0)
    _ell(ctx, -4, -69 + by, 34, 4, -0.06)
    ctx.set_source(hl)
    ctx.fill()
    ctx.restore()

    _belly_fur(ctx, by)
    _saddle(ctx, kit, by)

    if rider is not None:
        ctx.save()
        ctx.translate(-6, -84 + by)
        rider(ctx)
        ctx.restore()

    _head(ctx, by, nod)

    # chân phía gần (sáng, có dải đổ khối)
    for k in ("nh", "nf"):
        up, lo = legs[k]
        _leg(ctx, top_of(k), up, lo, COAT)

    ctx.restore()
