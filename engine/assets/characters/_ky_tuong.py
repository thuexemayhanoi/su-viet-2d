# -*- coding: utf-8 -*-
"""Bộ vẽ chung tướng cưỡi ngựa nghĩa quân Lam Sơn (NV146 Lê Thạch, NV147 Lý Triện).

Không phải tài sản (không có META/draw cấp module): NV146.py, NV147.py gọi draw_mounted(ctx, CFG, ...).
Cùng phong cách cắt giấy với NV166/_dan_thuong: quay phải 3/4, nắng trên-phải, viền nâu đậm; đầu và
khẩu hình dùng chung hàm _head của _dan_thuong.

Toàn thân: ngựa có khối (bụng tối, lưng sáng, chân xa tối), yên + bàn đạp; người ngồi đúng yên, chân gần
ôm sườn ngựa, tay xa cầm cương, tay gần cầm vũ khí dựng nghiêng ra TRƯỚC mặt (không cắt qua mặt).
die: người ngã ngửa ra sau xuống đất bên trái ngựa, ngựa đứng yên; dead: nằm ngửa, vũ khí rơi cạnh.
Cận cảnh: thân giáp gọn (±50), cán vũ khí dựng sau vai trái, không cắt qua người hay mặt.

CFG: head (cấu hình đầu cho _dan_thuong._head), vu_khi "dao"|"giao", ngua (màu lông), bom (màu bờm),
     non_dong (nón chóp đồng), khan_duoi (đuôi khăn sau gáy), ao_choang (áo choàng ngắn), height.
"""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE
from engine.assets.characters._dan_thuong import _head, _ell, _fill, _grad, _path, _c, LIGHT

TAU = math.tau
BOOT = (0.13, 0.10, 0.08)
HOOF = (0.14, 0.12, 0.11)
LEATHER = (0.36, 0.22, 0.12)
STEEL = (0.80, 0.81, 0.84)
WOOD = (0.40, 0.26, 0.14)
BRONZE = (0.70, 0.52, 0.24)


def _sub_ell(ctx, x, y, rx, ry):
    ctx.new_sub_path()
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _lerp(a, b, t):
    return a + (b - a) * t


# ================================================================ VŨ KHÍ
def _weapon(ctx, kind, hand, ang, kit, back=22.0, L=64.0, k=1.0):
    """cán vũ khí qua bàn tay; ang = hướng mũi (độ, 0 = xuống, 90 = trước, 180 = lên)."""
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    L *= k; back *= k
    tail = (hand[0] - d[0] * back, hand[1] - d[1] * back)
    top = (hand[0] + d[0] * L, hand[1] + d[1] * L)
    _seg(ctx, tail, top, 2.6 * k, WOOD)
    _seg(ctx, (tail[0] + n[0] * 0.5, tail[1] + n[1] * 0.5), (top[0] + n[0] * 0.5, top[1] + n[1] * 0.5),
         0.6 * k, (0.62, 0.45, 0.28), outline=False)
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    if kind == "dao":   # đại đao: lưỡi cong bản rộng, sống lưng phía sau
        b0 = top
        b1 = (top[0] + d[0] * 24 * k, top[1] + d[1] * 24 * k)
        pts = [(b0[0] - n[0] * 1.8 * k, b0[1] - n[1] * 1.8 * k),
               (b0[0] + n[0] * 3.6 * k + d[0] * 8 * k, b0[1] + n[1] * 3.6 * k + d[1] * 8 * k),
               (b1[0] + n[0] * 4.6 * k, b1[1] + n[1] * 4.6 * k),
               (b1[0] + d[0] * 4 * k - n[0] * 1.0 * k, b1[1] + d[1] * 4 * k - n[1] * 1.0 * k),
               (b1[0] - n[0] * 2.0 * k - d[0] * 3 * k, b1[1] - n[1] * 2.0 * k - d[1] * 3 * k)]
        _poly(ctx, pts, STEEL, lw=1.2 * k)
        _seg(ctx, (b0[0] + n[0] * 1.6 * k + d[0] * 6 * k, b0[1] + n[1] * 1.6 * k + d[1] * 6 * k),
             (b1[0] + n[0] * 2.6 * k, b1[1] + n[1] * 2.6 * k), 0.8 * k, (1, 1, 1), outline=False)
        _seg(ctx, (top[0] - n[0] * 3.6 * k, top[1] - n[1] * 3.6 * k), (top[0] + n[0] * 4.4 * k, top[1] + n[1] * 4.4 * k),
             2.0 * k, trim)
    else:               # giáo: mũi lá hẹp + tua đỏ dưới họng
        tip = (top[0] + d[0] * 17 * k, top[1] + d[1] * 17 * k)
        _poly(ctx, [(top[0] + n[0] * 3.2 * k, top[1] + n[1] * 3.2 * k), tip,
                    (top[0] - n[0] * 3.2 * k, top[1] - n[1] * 3.2 * k),
                    (top[0] - d[0] * 2 * k, top[1] - d[1] * 2 * k)], STEEL, lw=1.2 * k)
        _seg(ctx, top, tip, 0.6 * k, (1, 1, 1), outline=False)
        tz = (top[0] - d[0] * 3 * k, top[1] - d[1] * 3 * k)
        _poly(ctx, [(tz[0] + n[0] * 2 * k, tz[1] + n[1] * 2 * k), (tz[0] - d[0] * 9 * k + n[0] * 3.5 * k, tz[1] - d[1] * 9 * k + n[1] * 3.5 * k),
                    (tz[0] - d[0] * 11 * k - n[0] * 1.5 * k, tz[1] - d[1] * 11 * k - n[1] * 1.5 * k),
                    (tz[0] - n[0] * 2 * k, tz[1] - n[1] * 2 * k)], (0.72, 0.14, 0.10), lw=0.8 * k)


# ================================================================ NGỰA
def _gait(anim, ph):
    """(biên độ, độ gập, nhún, các pha chân [sau-xa, trước-xa, sau-gần, trước-gần])."""
    if anim in ("run", "attack"):
        return 30.0, 46.0, 5.0 * abs(math.sin(TAU * ph)), (0.0, 0.42, 0.10, 0.52)
    if anim == "walk":
        return 16.0, 30.0, 1.6 * abs(math.sin(TAU * ph)), (0.0, 0.25, 0.50, 0.75)
    return 0.0, 0.0, 0.6 * math.sin(TAU * ph), (0.0, 0.25, 0.50, 0.75)


def _hleg(ctx, top, ph, off, amp, flex, col, hind):
    s = math.sin(TAU * (ph + off)); c = math.cos(TAU * (ph + off))
    a = amp * s
    lift = flex * max(0.0, c)
    if hind:
        k = _pt(top, a + 12, 38)
        f = _pt(k, a - 14 - lift, 37)
        w1 = 15
    else:
        k = _pt(top, a, 38)
        f = _pt(k, a - lift, 37)
        w1 = 12.5
    _seg(ctx, top, k, w1, col)
    _seg(ctx, k, f, 7.5, col)
    _circle(ctx, k[0], k[1], 4.6, col, lw=1.2)
    ang = math.radians(a - lift if not hind else a - 14 - lift)
    d = (math.sin(ang), math.cos(ang)); n = (-d[1], d[0])
    p0 = (f[0] - d[0] * 4, f[1] - d[1] * 4)
    _poly(ctx, [(p0[0] + n[0] * 3.6, p0[1] + n[1] * 3.6), (p0[0] - n[0] * 3.6, p0[1] - n[1] * 3.6),
                (f[0] - n[0] * 4.4 + d[0] * 2, f[1] - n[1] * 4.4 + d[1] * 2),
                (f[0] + n[0] * 5.6 + d[0] * 2, f[1] + n[1] * 5.6 + d[1] * 2)], HOOF, lw=1.0)


def _horse_back(ctx, coat, mane, anim, ph):
    amp, flex, bob, offs = _gait(anim, ph)
    far = shade(coat, 0.62)
    _hleg(ctx, (-48, -84 - bob), ph, offs[0], amp, flex, far, True)
    _hleg(ctx, (34, -84 - bob), ph, offs[1], amp, flex, far, False)
    # đuôi
    run = anim in ("run", "attack")
    sw = 6 * math.sin(TAU * ph)
    ctx.move_to(-60, -114 - bob)
    if run:
        ctx.curve_to(-84, -116 - bob, -104, -104 + sw, -118, -90 + sw)
    else:
        ctx.curve_to(-80, -104 - bob, -84, -78 + sw * 0.4, -80, -50 + sw * 0.5)
    ctx.set_line_width(11); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(8); _c(ctx, mane); ctx.stroke()
    return bob


def _horse_body(ctx, coat, mane, kit, anim, ph, bob):
    amp, flex, _, offs = _gait(anim, ph)
    run = anim in ("run", "attack")
    nod = (4.0 * math.sin(TAU * ph * 2) if run else 1.2 * math.sin(TAU * ph))
    y = -bob
    # cổ (vẽ trước thân để vai ngựa đè lên gốc cổ)
    _path(ctx, [(18, -112 + y), (40, -134 + y), (58, -156 + y + nod), (74, -150 + y + nod),
                (74, -132 + y + nod), (58, -102 + y), (40, -86 + y)])
    _fill(ctx, _grad(18, 76, coat), 2.0)
    # thân: thùng + vai + mông thành một khối
    ctx.new_path()
    _sub_ell(ctx, -4, -100 + y, 50, 21)
    _sub_ell(ctx, 34, -102 + y, 22, 20)
    _sub_ell(ctx, -40, -104 + y, 24, 21)
    ctx.set_line_width(4.0); _c(ctx, OUTLINE); ctx.stroke_preserve()
    g = cairo.LinearGradient(0, -126 + y, 0, -78 + y)
    g.add_color_stop_rgb(0, *mix(coat, LIGHT, 0.28))
    g.add_color_stop_rgb(0.45, *coat)
    g.add_color_stop_rgb(1, *shade(coat, 0.60))
    ctx.set_source(g); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    _ell(ctx, -56, -96 + y, 16, 26); _c(ctx, shade(coat, 0.55), 0.35); ctx.fill()        # mông khuất nắng
    _ell(ctx, 44, -112 + y, 12, 8); _c(ctx, LIGHT, 0.22); ctx.fill()                     # vai sáng
    ctx.move_to(22, -118 + y); ctx.curve_to(16, -106 + y, 18, -94 + y, 26, -84 + y)      # nếp cơ vai
    ctx.set_line_width(1.0); _c(ctx, shade(coat, 0.6), 0.8); ctx.stroke()
    ctx.move_to(-26, -122 + y); ctx.curve_to(-30, -108 + y, -28, -96 + y, -20, -86 + y)  # nếp cơ đùi sau
    ctx.set_line_width(1.0); _c(ctx, shade(coat, 0.6), 0.8); ctx.stroke()
    ctx.restore()
    # đầu ngựa
    hy = y + nod
    _path(ctx, [(58, -160 + hy), (70, -158 + hy), (98, -134 + hy), (104, -124 + hy), (98, -117 + hy),
                (88, -119 + hy), (72, -132 + hy), (62, -140 + hy)])
    _fill(ctx, _grad(56, 104, coat), 2.0)
    _poly(ctx, [(60, -158 + hy), (62, -171 + hy), (68, -158 + hy)], shade(coat, 0.8), lw=1.2)   # tai
    _ell(ctx, 101, -122 + hy, 1.4, 1.0); _c(ctx, (0.05, 0.03, 0.02)); ctx.fill()               # lỗ mũi
    _circle(ctx, 76, -148 + hy, 2.4, (0.06, 0.04, 0.03), outline=False)                         # mắt
    _circle(ctx, 76.8, -148.8 + hy, 0.7, (1, 1, 1), outline=False)
    _seg(ctx, (94, -118 + hy), (100, -119 + hy), 0.7, (0.10, 0.06, 0.04), outline=False)      # miệng
    # dây cương đầu
    _seg(ctx, (66, -156 + hy), (92, -120 + hy), 1.4, LEATHER, outline=False)
    _seg(ctx, (86, -132 + hy), (100, -128 + hy), 1.4, LEATHER, outline=False)
    _circle(ctx, 93, -120 + hy, 1.5, STEEL, lw=0.6)
    # bờm
    ctx.move_to(20, -114 + y); ctx.curve_to(36, -130 + y, 46, -146 + y + nod, 60, -160 + hy)
    ctx.set_line_width(8); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(5.6); _c(ctx, mane); ctx.stroke()
    for i in range(4):
        t = 0.2 + i * 0.2
        bx = _lerp(22, 58, t); by = _lerp(-116, -156, t) + y
        _seg(ctx, (bx, by), (bx - 6, by + 7 + (2 if run else 0)), 2.2, mane, outline=False)
    _poly(ctx, [(62, -160 + hy), (72, -156 + hy), (66, -152 + hy)], mane, lw=0.8)              # bờm trán
    # chân gần
    _hleg(ctx, (-40, -84 - bob), ph, offs[2], amp, flex, coat, True)
    _hleg(ctx, (42, -84 - bob), ph, offs[3], amp, flex, coat, False)
    # vải lót yên + yên
    co = hex2rgb(kit.get("mau_co", "#1B5E20"))
    tr = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    _path(ctx, [(-30, -122 + y), (14, -122 + y), (18, -94 + y), (-32, -94 + y)])
    _fill(ctx, _grad(-32, 18, co), 1.5)
    _seg(ctx, (-31, -96 + y), (17, -96 + y), 2.4, tr, outline=False)
    _seg(ctx, (4, -96 + y), (6, -80 + y), 3.0, LEATHER)                                     # đai bụng
    ctx.move_to(-28, -132 + y); ctx.curve_to(-24, -120 + y, -10, -119 + y, 6, -121 + y)
    ctx.curve_to(10, -124 + y, 12, -130 + y, 16, -128 + y); ctx.line_to(14, -116 + y); ctx.line_to(-24, -116 + y)
    ctx.close_path(); _fill(ctx, _grad(-28, 16, LEATHER), 1.4)
    return nod


# ================================================================ NGƯỜI CƯỠI
def _rider_parts(cfg, kit):
    cloth = hex2rgb(kit.get("mau_ao", "#2E7D32"))
    armor = hex2rgb(kit.get("mau_giap", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#A5D6A7"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    pants = cfg.get("quan", shade(cloth, 0.55))
    return cloth, armor, trim, skin, pants


def _hat(ctx, cfg, kit):
    """vẽ trên đầu (đơn vị đầu, tâm mặt 0,0)."""
    if cfg.get("non_dong"):
        armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
        metal = mix(armor, BRONZE, 0.65)
        trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
        ctx.move_to(-11.6, -7.4); ctx.line_to(0.6, -21.6); ctx.line_to(12.6, -8.6)
        ctx.curve_to(6, -6.2, -5, -5.8, -11.6, -7.4); ctx.close_path()
        _fill(ctx, _grad(-12, 13, metal), 1.0)
        ctx.move_to(-12.4, -7.2); ctx.curve_to(-5, -5.0, 6, -5.4, 13.4, -8.4)
        ctx.set_line_width(1.6); _c(ctx, trim); ctx.stroke()
        _seg(ctx, (0.6, -21.6), (0.6, -24.0), 1.0, trim)
        _seg(ctx, (2.6, -17.6), (8.6, -10.6), 0.8, mix(metal, LIGHT, 0.5), outline=False)


def _khan_duoi(ctx, cfg, ph):
    if not cfg.get("khan_duoi"):
        return
    khan = cfg["head"].get("khan", (0.12, 0.30, 0.14))
    fl = 1.5 * math.sin(TAU * ph)
    _poly(ctx, [(-8.4, -8.0), (-15.8, -4.4 + fl), (-15.0, -1.4 + fl), (-8.2, -5.4)], shade(khan, 0.8), lw=0.6)
    _poly(ctx, [(-8.6, -8.6), (-14.0, -11.4 + fl), (-15.4, -9.6 + fl), (-8.8, -6.6)], shade(khan, 0.7), lw=0.6)


def _draw_head(ctx, cfg, kit, skin, center, tilt, hk, expr, mouth, blink, ph):
    ctx.save(); ctx.translate(*center); ctx.rotate(tilt); ctx.scale(hk, hk)
    _khan_duoi(ctx, cfg, ph)
    _head(ctx, cfg["head"], skin, expr, mouth, blink)
    _hat(ctx, cfg, kit)
    ctx.restore()


def _rider(ctx, cfg, kit, anim, ph, expr, mouth, hip, lean, legk=0.0, blink=False, reins=None,
           wpn_ang=None, arm=None, weapon=True):
    """người ngồi: hip = điểm ngồi; lean > 0 = chồm ra trước; legk 0 = chân ôm yên, 1 = duỗi thẳng."""
    cloth, armor, trim, skin, pants = _rider_parts(cfg, kit)
    torso, ua, fa = 30.0, 14.0, 13.0
    sh = _pt(hip, 180 - lean, torso)
    neck = _pt(sh, 180 - lean, 4.5)
    hk = cfg.get("hk", 1.14)
    head = _pt(sh, 180 - lean, 14.5 * hk)
    nx, ny = math.cos(math.radians(-lean)), math.sin(math.radians(-lean))
    # tay xa: cầm cương
    if reins is not None:
        e = _pt(sh, 40, ua); hnd = _pt(e, 98, fa)
        _seg(ctx, sh, e, 8, shade(cloth, 0.62)); _seg(ctx, e, hnd, 7, shade(cloth, 0.62))
        _circle(ctx, hnd[0], hnd[1], 2.8, shade(skin, 0.8), lw=1)
        _seg(ctx, hnd, reins, 1.2, LEATHER, outline=False)
    # áo choàng ngắn sau lưng
    if cfg.get("ao_choang"):
        cc = cfg.get("choang_col", shade(cloth, 0.55))
        fl = 3 * math.sin(TAU * ph) + (4 if anim in ("run", "attack") else 0)
        bs = (sh[0] - 8 * nx, sh[1] - 8 * ny)
        _path(ctx, [(sh[0] - 2, sh[1] - 2), bs, (hip[0] - 20 - fl, hip[1] + 4), (hip[0] - 10, hip[1] + 8),
                    (hip[0] - 4, hip[1])])
        _fill(ctx, _grad(hip[0] - 22, sh[0], cc), 1.3)
    # chân gần: đùi ôm sườn ngựa, ống chân buông, chân trong bàn đạp
    knee = (hip[0] + _lerp(18, 2, legk), hip[1] + _lerp(12, 25, legk))
    ank = (knee[0] + _lerp(-3, 1, legk), knee[1] + _lerp(23, 23, legk))
    _seg(ctx, (hip[0] + 1, hip[1] + 1), knee, 10, pants)
    _seg(ctx, knee, ank, 8, pants)
    bx, by = ank
    _path(ctx, [(bx - 4.4, by - 9), (bx + 3.6, by - 9), (bx + 4.0, by - 1.6), (bx + 10.4, by + 0.4),
                (bx + 10.4, by + 3.0), (bx - 4.8, by + 3.0)])
    _fill(ctx, BOOT, 1.1)
    if legk < 0.3:
        _seg(ctx, (bx - 3, by + 4.6), (bx + 7, by + 4.6), 1.6, STEEL)                    # bàn đạp
    # thân áo + giáp
    hw, shw = 11.5, 10.5
    front = [(sh[0] + shw * nx, sh[1] + shw * ny), (hip[0] + hw * 0.95 + 0.3 * (sh[0] - hip[0]), hip[1] - 11),
             (hip[0] + hw + 1, hip[1])]
    body = [(sh[0] - (shw - 0.5) * nx, sh[1] - (shw - 0.5) * ny)] + front + [(hip[0] - hw, hip[1] + 1)]
    _path(ctx, body); _fill(ctx, _grad(hip[0] - hw, hip[0] + hw + 2, cloth), 1.6)
    vt = (sh[0] - 7 * nx + 3 * ny * 0, sh[1] - 7 * ny + 3)
    vest = [vt, (sh[0] + 8.5 * nx, sh[1] + 8.5 * ny + 3), (hip[0] + hw * 0.92, hip[1] - 5), (hip[0] - hw * 0.85, hip[1] - 4)]
    _path(ctx, vest); _fill(ctx, _grad(hip[0] - hw, hip[0] + hw, armor), 1.2)
    for t in (0.35, 0.62):
        a1 = (_lerp(vest[0][0], vest[3][0], t), _lerp(vest[0][1], vest[3][1], t))
        a2 = (_lerp(vest[1][0], vest[2][0], t), _lerp(vest[1][1], vest[2][1], t))
        _seg(ctx, a1, a2, 0.9, shade(armor, 0.6), outline=False)
    _seg(ctx, (sh[0] - 6 * nx, sh[1] - 6 * ny + 1.5), (sh[0] + 7 * nx, sh[1] + 7 * ny + 1.5), 2.2, trim, outline=False)
    # thắt lưng + vạt giáp phủ đùi
    _seg(ctx, (hip[0] - hw, hip[1] - 2), (hip[0] + hw + 1, hip[1] - 2), 3.0, shade(cloth, 0.5))
    skirt = [(hip[0] - hw - 1, hip[1] - 1), (hip[0] + hw + 1, hip[1] - 1),
             (hip[0] + hw + 7 - 6 * legk, hip[1] + 11 + 4 * legk), (hip[0] - hw + 2, hip[1] + 12)]
    _path(ctx, skirt); _fill(ctx, _grad(hip[0] - hw, hip[0] + hw + 7, armor), 1.2)
    _seg(ctx, (hip[0] - hw + 1, hip[1] + 10.5), (hip[0] + hw + 6 - 6 * legk, hip[1] + 10), 1.4, trim, outline=False)
    _ell(ctx, sh[0] + 5 * nx, sh[1] + 2, 6.4, 4.6); _fill(ctx, _grad(sh[0] - 2, sh[0] + 12, armor), 1.0)   # giáp vai
    # cổ + đầu
    _seg(ctx, sh, neck, 5.6, shade(skin, 0.75))
    tilt = math.radians(-lean) * 0.4
    _draw_head(ctx, cfg, kit, skin, (head[0] + 1, head[1]), tilt, hk, expr, mouth, blink, ph)
    # tay gần + vũ khí
    a0, a1 = arm if arm else (14, 74)
    e = _pt(sh, a0, ua); hnd = _pt(e, a0 + a1, fa)
    if weapon and wpn_ang is not None:
        _weapon(ctx, cfg.get("vu_khi", "dao"), hnd, wpn_ang, kit)
    _seg(ctx, sh, e, 8.4, cloth); _seg(ctx, e, hnd, 7.4, cloth)
    _circle(ctx, hnd[0], hnd[1], 3.0, skin, lw=1)
    return hnd


def _attack_pose(kind, ph):
    """(tay trên, cẳng tay, góc vũ khí, chồm)."""
    if kind == "dao":
        if ph < 0.35:
            k = ph / 0.35
            return (14 + 120 * k, 74 - 64 * k), 150 + 26 * k, 2 * k
        if ph < 0.6:
            k = (ph - 0.35) / 0.25
            return (134 - 64 * k, 10 + 4 * k), 176 - 96 * k, 2 + 10 * k
        k = (ph - 0.6) / 0.4
        return (70 - 56 * k, 14 + 60 * k), 80 + 70 * k, 12 - 12 * k
    # giáo: đâm thẳng về trước
    k = math.sin(math.pi * min(1.0, ph / 0.55)) if ph < 0.55 else 0.0
    return (50 + 30 * k, 40 - 34 * k), 112 - 14 * k, 4 + 10 * k


def _full(ctx, cfg, kit, anim, ph, expr, mouth):
    coat = cfg.get("ngua", (0.40, 0.26, 0.16))
    mane = cfg.get("bom", (0.10, 0.07, 0.05))
    kind = cfg.get("vu_khi", "dao")
    dying = anim in ("die", "dead")
    k = 1.0 if anim == "dead" else (min(1.0, ph * 1.25) if anim == "die" else 0.0)
    ke = k * k * (3 - 2 * k)
    hx = 46.0 * ke                       # ngựa bước lên, chừa chỗ cho người ngã
    # bóng: ngựa + người nằm (nắng trên-phải, bóng lệch trái)
    ctx.save(); ctx.translate(-8 + hx, 0); ctx.scale(84, 6.0); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, (0, 0, 0), 0.28); ctx.fill()
    if dying:
        ctx.save(); ctx.translate(-118 - 10 * (1 - ke), 0); ctx.scale(10 + 40 * ke, 4.0 + ke)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore(); _c(ctx, (0, 0, 0), 0.26 * ke + 0.04); ctx.fill()
    hanim = ("walk" if anim == "die" and k < 1.0 else "idle") if dying else anim
    if dying and ke > 0.15:   # vũ khí đã rơi, nằm trên đất sau người
        _weapon(ctx, kind, (-120, -3.5), 98, kit, back=34, L=56)
    ctx.save(); ctx.translate(hx, 0)
    bob = _horse_back(ctx, coat, mane, hanim, ph)
    _horse_body(ctx, coat, mane, kit, hanim, ph, bob)
    ctx.restore()
    run = anim in ("run", "attack")
    seat = (-6.0, -120.0 - bob - (2.0 * abs(math.sin(TAU * ph * 2)) if run else 0.0))
    reins_pt = (93, -120 - bob)
    if not dying:
        lean = {"idle": 0.0, "walk": 3.0, "run": 9.0}.get(anim, 6.0)
        if anim == "attack":
            arm, wang, extra = _attack_pose(kind, ph)
            lean += extra
        else:
            arm = (14, 74) if anim != "run" else (34, 56)
            wang = {"idle": 150, "walk": 147, "run": 128 if kind == "giao" else 140}.get(anim, 150)
            if kind == "giao" and anim != "run":
                wang = 156
        rs = cfg.get("rider_k", 1.18)
        rl = (seat[0] + (reins_pt[0] - seat[0]) / rs, seat[1] + (reins_pt[1] - seat[1]) / rs)
        ctx.save(); ctx.translate(*seat); ctx.scale(rs, rs); ctx.translate(-seat[0], -seat[1])
        _rider(ctx, cfg, kit, anim, ph, expr, mouth, seat, lean, 0.0, False, rl, wang, arm)
        ctx.restore()
        return
    # ngã ngựa: bật ngửa ra sau, rơi xuống đất bên trái, nằm ngửa
    gx, gy = -104.0, -10.0
    x = _lerp(seat[0], gx, ke)
    y = _lerp(seat[1], gy, ke) - 26 * math.sin(math.pi * min(1.0, k * 1.1)) * (1 - ke * 0.4)
    rot = -90 * (k ** 1.4)
    rs = cfg.get("rider_k", 1.18)
    ctx.save(); ctx.translate(x, y); ctx.rotate(math.radians(rot)); ctx.scale(rs, rs); ctx.translate(-x, -y)
    ex = "fear" if anim == "die" and k < 0.85 else "sad"
    mo = "O" if anim == "die" and k < 0.6 else "X"
    _rider(ctx, cfg, kit, anim, ph, ex, mo, (x, y), 0.0, ke, anim == "dead" or k > 0.9, None, None,
           (_lerp(150, 25, ke), _lerp(30, 15, ke)), weapon=False)
    ctx.restore()


# ================================================================ CẬN CẢNH
def _bust(ctx, cfg, kit, ph, expr, mouth):
    cloth, armor, trim, skin, _ = _rider_parts(cfg, kit)
    W, S = 48, -27
    br = 1.2 * math.sin(TAU * ph)
    ctx.save(); ctx.translate(0, -br * 0.5)
    # cán vũ khí dựng sau vai trái (khuất sau thân, không cắt qua mặt)
    kind = cfg.get("vu_khi", "dao")
    _weapon(ctx, kind, (-36, 10), 188, kit, back=55, L=58, k=1.0)
    # thân áo
    ctx.move_to(-W, 70); ctx.curve_to(-W + 1, 30, -W + 2, 4, -W * 0.84, -6)
    ctx.curve_to(-W * 0.66, S + 7, -W * 0.37, S + 2, -6, S); ctx.line_to(13, S)
    ctx.curve_to(W * 0.58, S + 2, W * 0.84, S + 11, W * 0.93, -2); ctx.curve_to(W * 0.99, 20, W, 45, W + 1, 70)
    ctx.close_path()
    _fill(ctx, _grad(-W, W + 1, cloth), 2.2)
    # áo giáp: tấm ngực ôm thân (chừa vai áo và sườn để thấy màu áo), hàng vảy ngang
    av = mix(armor, (0.62, 0.48, 0.32), 0.30)
    ax0, ax1 = -W * 0.60, W * 0.66
    ctx.move_to(ax0, 2); ctx.curve_to(ax0 + 6, S + 10, -8, S + 9, 3.5, S + 10)
    ctx.curve_to(16, S + 9, ax1 - 6, S + 10, ax1, 4); ctx.curve_to(ax1 + 3, 22, ax1 + 3, 40, ax1, 56)
    ctx.line_to(ax0, 56); ctx.curve_to(ax0 - 3, 40, ax0 - 3, 20, ax0, 2); ctx.close_path()
    _fill(ctx, _grad(ax0, ax1, av), 1.8)
    for i, yy in enumerate((8, 20, 32, 44)):
        _seg(ctx, (ax0 + 1, yy), (ax1 - 1, yy), 0.9, shade(av, 0.55), outline=False)
        _seg(ctx, (ax0 + 1, yy + 1.4), (ax1 - 1, yy + 1.4), 0.6, mix(av, LIGHT, 0.35), outline=False)
        for j in range(8):
            xx = ax0 + 4 + j * 7.4 + (3.7 if i % 2 else 0)
            if xx < ax1 - 2:
                _seg(ctx, (xx, yy + 2), (xx, yy + 11), 0.6, shade(av, 0.62), outline=False)
    _seg(ctx, (3.5, S + 12), (3.5, 54), 1.4, shade(av, 0.5), outline=False)
    ctx.move_to(ax1 - 10, S + 14); ctx.curve_to(ax1 - 2, 6, ax1, 26, ax1 - 2, 52)
    ctx.set_line_width(2.0); _c(ctx, LIGHT, 0.30); ctx.stroke()
    # giáp vai
    for sx, col in ((-W * 0.80, shade(av, 0.8)), (W * 0.84, av)):
        _ell(ctx, sx, -8, 12.5, 9.0); _fill(ctx, _grad(sx - 12, sx + 12, col), 1.6)
        ctx.save(); _ell(ctx, sx, -8, 12.5, 9.0); ctx.clip()
        _seg(ctx, (sx - 13, -3), (sx + 13, -3), 1.6, trim, outline=False)
        ctx.restore()
    # thắt lưng
    _seg(ctx, (-W + 1, 62), (W, 62), 5.5, shade(cloth, 0.5))
    _seg(ctx, (-W + 2, 59.6), (W - 1, 59.6), 1.0, trim, outline=False)
    # cổ + viền cổ áo
    nw = 8.5
    _poly(ctx, [(3.5 - nw, -38), (3.5 + nw, -38), (3.5 + nw, S + 4), (3.5 - nw, S + 6)], shade(skin, 0.8), lw=1.5)
    _ell(ctx, 3, -33, 10, 4.6); _c(ctx, (0, 0, 0), 0.28); ctx.fill()
    ctx.move_to(3.5 - nw - 6, S + 2); ctx.curve_to(3.5 - nw, S + 10, 3.5 + nw, S + 10, 3.5 + nw + 6, S + 2)
    ctx.set_line_width(3.0); _c(ctx, trim); ctx.stroke()
    # đầu
    hk = 2.3
    tilt = {"sad": 0.08, "shout": -0.08, "angry": 0.04, "fear": -0.05}.get(expr, 0.0)
    nod = {"A": 1.4, "O": 1.0, "E": 0.7, "U": 0.5, "I": 0.3, "F": 0.3}.get(mouth, 0.0)
    _draw_head(ctx, cfg, kit, skin, (4, -58 + nod), tilt - 0.012 * nod, hk, expr, mouth,
               0.93 < ph < 0.97 and expr in ("neutral", "determined"), ph)
    ctx.restore()


def draw_mounted(ctx, cfg, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": cưỡi ngựa, gốc = điểm chạm đất, quay phải, 100 đv = 1,8 m.
       view="bust": cận cảnh, gốc giữa ngực, đầu cao ~60 đv."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, cfg, kit, ph, expr, mouth)
    else:
        ctx.scale(cfg.get("height", 1.0), cfg.get("height", 1.0))
        _full(ctx, cfg, kit, anim, ph, expr, mouth)
    ctx.restore()
