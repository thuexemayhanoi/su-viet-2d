# -*- coding: utf-8 -*-
"""NV179 Sầm Nghi Đống, Tri phủ Điền Châu (Thanh), Tết Kỷ Dậu 1789.
Cutout 2D bằng cairo. view="full": gốc ở điểm chạm đất, quay mặt sang phải.
view="bust": cận cảnh nửa người, gốc giữa ngực. Nguồn sáng: trên-trái (nắng sớm)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

TAU = math.tau
META = {"id": "NV179", "ten": "Sầm Nghi Đống", "height": 1.0}
CHAR = hex2rgb("#2E4053")          # áo choàng ngoài (cố định của nhân vật)
HAIR = (0.08, 0.06, 0.05)
IRON = (0.78, 0.80, 0.82)
LIGHT = (1.0, 0.95, 0.85)          # màu vùng sáng (nắng sớm)

# Lông mày: (dy phía đuôi, dy phía mũi)
BROW = {"neutral": (0.0, 0.0), "angry": (-1.0, 1.6), "determined": (0.2, 0.8),
        "sad": (0.8, -1.4), "shout": (-1.6, -1.6), "smile": (-0.4, -0.4), "fear": (-2.0, -2.0)}
# Độ cong khóe miệng: âm = nhếch lên (cười), dương = trễ xuống (buồn/giận)
MOUTH_CURVE = {"neutral": 0.0, "angry": 0.5, "determined": 0.2, "sad": 0.9,
               "shout": 0.3, "smile": -0.9, "fear": 0.4}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(0.5); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _shade_lit(ctx, x, y, r, a=0.32):
    """Khối tròn có ánh sáng trên-trái: bóng đổ ở rìa dưới-phải, vệt sáng nhẹ trên-trái."""
    ctx.save()
    ctx.arc(x, y, r, 0, TAU); ctx.clip()
    ctx.set_fill_rule(2)                              # EVEN_ODD
    ctx.rectangle(x - r, y - r, 2 * r, 2 * r)
    ctx.new_sub_path()
    ctx.arc(x - 0.3 * r, y - 0.3 * r, r * 0.95, 0, TAU)
    _c(ctx, (0.08, 0.05, 0.14), a); ctx.fill()
    ctx.restore()
    _circle(ctx, x - 0.35 * r, y - 0.4 * r, 0.32 * r, LIGHT, outline=False)
    ctx.save(); ctx.arc(x - 0.35 * r, y - 0.4 * r, 0.32 * r, 0, TAU); ctx.clip()
    _c(ctx, LIGHT, 0.0); ctx.restore()


def _ground(ctx, w, x=0.0, a=0.3):
    """Bóng đổ dưới chân, lệch về phía phải (đối diện nguồn sáng)."""
    ctx.save(); ctx.translate(x + 0.08 * w, 0); ctx.scale(w, 6)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, (0.05, 0.04, 0.03), a); ctx.fill()


def _mouth(ctx, mx, my, mouth, expr, skin):
    """Khẩu hình tiếng Việt: X ngậm, A, E, I, O, U, F (cỡ đã được phóng to ở đầu)."""
    curve = MOUTH_CURVE.get(expr, 0.0)
    shout = 1.35 if expr == "shout" else 1.0
    dark = (0.22, 0.06, 0.06)
    lip = mix(skin, (0.6, 0.25, 0.22), 0.45)
    if mouth == "A":                                  # mở rộng, lộ răng trên
        _ell(ctx, mx, my, 2.0, 1.7 * shout, dark)
        _poly(ctx, [(mx - 1.4, my - 1.0), (mx + 1.4, my - 1.0), (mx + 1.2, my - 0.1), (mx - 1.2, my - 0.1)],
              (0.97, 0.95, 0.9), outline=False)
    elif mouth == "E":                                # hé ngang
        _ell(ctx, mx, my, 2.2, 0.8 * shout, dark)
        _seg(ctx, (mx - 2.2, my), (mx + 2.2, my), 0.6, lip, outline=False)
    elif mouth == "I":                                # kéo rộng, môi căng
        _ell(ctx, mx, my + curve * 0.2, 2.7, 0.5 * shout, dark)
        for s in (-1, 1):
            _seg(ctx, (mx + s * 2.6, my - 0.4), (mx + s * 3.0, my - 1.1 - curve * 0.3), 0.6, HAIR, outline=False)
    elif mouth == "O":                                # tròn
        _ell(ctx, mx, my, 1.3, 1.5 * shout, dark)
        _ell(ctx, mx, my, 1.5, 1.7 * shout, lip, outline=False)
        _ell(ctx, mx, my, 1.0, 1.2 * shout, dark, outline=False)
    elif mouth == "U":                                # chu môi nhỏ
        _ell(ctx, mx, my, 1.2, 1.3 * shout, lip)
        _ell(ctx, mx, my, 0.5, 0.6 * shout, dark, outline=False)
    elif mouth == "F":                                # răng trên chạm môi dưới
        _poly(ctx, [(mx - 1.2, my - 0.9), (mx + 1.3, my - 0.9), (mx + 1.3, my + 0.1), (mx - 1.2, my + 0.1)],
              (0.97, 0.95, 0.9), outline=False)
        _ell(ctx, mx, my + 0.7, 1.5, 0.55 * shout, mix(skin, dark, 0.3))
    else:                                             # X: môi ngậm (m, b, p)
        ctx.new_path()
        ctx.move_to(mx - 2.0, my + curve * 0.6)
        ctx.curve_to(mx - 0.7, my - 0.2, mx + 0.7, my - 0.2, mx + 2.0, my + curve * 0.6)
        ctx.set_line_width(1.1); _c(ctx, HAIR); ctx.stroke()


def _head(ctx, kit, expr, mouth):
    """Đầu vẽ quanh tâm (0,0), bán kính 9,5. Mặt nhìn 3/4 sang phải."""
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    r = 9.5
    # tai (sau má, ánh sáng trên-trái nên tai hơi tối)
    _ell(ctx, -1.0, 1.2, 2.0, 2.6, shade(skin, 0.85))
    _circle(ctx, 0, 0, r, skin)
    # tóc: sau đầu, trán cạo theo kiểu Mãn Thanh
    ctx.new_path(); ctx.arc(0, 0, r - 0.3, math.pi * 0.85, math.pi * 1.6)
    ctx.line_to(2.0, -5.0); ctx.close_path(); _c(ctx, HAIR); ctx.fill()
    _seg(ctx, (-8.5, -3.0), (-12.5, 6.0), 2.8, HAIR)
    _seg(ctx, (-12.5, 6.0), (-13.5, 19.0), 2.4, HAIR)
    # mũ quan: chóp tối, nút đỏ, vệt sáng trên đỉnh
    _poly(ctx, [(-7.5, -5.5), (6.5, -5.5), (4.5, -11.5), (-5.5, -11.5)], (0.12, 0.12, 0.14), lw=1.2)
    _seg(ctx, (-4.0, -9.0), (2.5, -9.0), 0.9, (0.35, 0.35, 0.4), outline=False)
    _poly(ctx, [(-8.5, -5.0), (7.5, -5.0), (7.5, -3.6), (-8.5, -3.6)], (0.08, 0.08, 0.1), lw=1.0)
    _circle(ctx, 0.5, -12.4, 1.5, (0.8, 0.1, 0.1), lw=0.6)
    # lông mày
    lo, ro = BROW.get(expr, BROW["neutral"])
    _seg(ctx, (0.6, -4.3 + lo), (7.2, -4.3 + ro), 1.2, HAIR, outline=False)
    # mắt
    for ex, ey in ((2.0, -1.0), (5.2, -1.3)):
        if expr == "smile":
            ctx.new_path(); ctx.arc(ex, ey + 0.6, 1.1, math.pi * 1.15, math.pi * 1.85)
            ctx.set_line_width(0.9); _c(ctx, HAIR); ctx.stroke()
        elif expr in ("fear", "shout"):
            _circle(ctx, ex, ey, 1.6, (0.97, 0.95, 0.92), lw=0.6)
            _circle(ctx, ex + 0.2, ey, 0.9, HAIR, outline=False)
        else:
            _circle(ctx, ex, ey, 0.9, HAIR, outline=False)
            lid = 0.7 if expr in ("angry", "determined") else 0.0
            _seg(ctx, (ex - 1.3, ey - 1.0), (ex + 1.3, ey - 1.0 + lid), 0.7, HAIR, outline=False)
    # mũi: sống mũi và cánh mũi
    _seg(ctx, (6.4, -1.6), (8.6, 1.4), 1.0, shade(skin, 0.82), outline=False)
    _ell(ctx, 7.9, 1.8, 1.0, 0.7, shade(skin, 0.7), outline=False)
    # má và râu cằm ngắn
    _seg(ctx, (5.2, 3.2), (9.0, 3.4), 1.3, HAIR, outline=False)
    _poly(ctx, [(4.2, 4.6), (8.6, 4.2), (6.8, 8.6), (3.2, 6.4)], HAIR, outline=False)
    # hàm và cằm (đường viền bên phải)
    ctx.new_path(); ctx.arc(0, 0, r - 0.4, -0.25, 1.1); ctx.set_line_width(0.6)
    _c(ctx, shade(skin, 0.6)); ctx.stroke()
    _mouth(ctx, 6.4, 5.6, mouth, expr, skin)
    _shade_lit(ctx, 0, 0, r, 0.3)


def _badge(ctx, x, y, vien):
    """Miếng phù hiệu trắng trước ngực (không chữ Latin)."""
    _poly(ctx, [(x - 3.5, y - 2.5), (x + 3.5, y - 2.5), (x + 3.5, y + 3.5), (x - 3.5, y + 3.5)], vien, lw=0.8)
    _poly(ctx, [(x - 1.6, y - 0.8), (x + 1.6, y - 0.8), (x + 1.6, y + 1.8), (x - 1.6, y + 1.8)], (0.8, 0.1, 0.1), outline=False)


def _torso(ctx, kit, hip, sh, n, vien, ao):
    """Thân áo: áo trong, áo choàng ngoài, dải viền, phù hiệu, bóng đổ phải."""
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, ao)
    vest = [(hip[0] - 9 * n[0] + 1, hip[1] - 9 * n[1]), (hip[0] + 9 * n[0] - 2, hip[1] + 9 * n[1]),
            (sh[0] + 8 * n[0], sh[1] + 8 * n[1] - 1), (sh[0] - 8 * n[0], sh[1] - 8 * n[1] - 1)]
    _poly(ctx, vest, CHAR, lw=1.3)
    # vệt sáng dọc vai trái, bóng phải
    _seg(ctx, (vest[3][0] + 2, vest[3][1] + 3), (vest[0][0] + 2, vest[0][1] + 2), 2.2, shade(CHAR, 1.35), outline=False)
    _seg(ctx, (sh[0] - 8 * n[0], sh[1] - 8 * n[1] - 1), (sh[0] + 8 * n[0], sh[1] + 8 * n[1] - 1), 1.6, vien, outline=False)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    _badge(ctx, mid[0] + 4 * n[0], mid[1] + 4 * n[1], vien)
    return mid


def _horse(ctx, kit, ph, run=False):
    """Ngựa nâu sẫm, yên có vải lót màu cờ; gốc ở điểm chạm đất giữa thân."""
    coat = (0.36, 0.25, 0.17)
    dark = shade(coat, 0.72)
    cloth = hex2rgb(kit.get("mau_co", "#FFEB3B"))
    s = math.sin(TAU * ph)
    bob = (5 if run else 1.5) * abs(s)
    amp = 34 if run else 16

    def legs(xs, col, offs):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -70 - bob); k = _pt(top, a, 36); f = _pt(k, a - (28 if a > 0 else 4), 34)
            _seg(ctx, top, k, 9, col); _seg(ctx, k, f, 6, col)

    legs((-48, 40), dark, (0.5, 0.0))
    ctx.move_to(-70, -92 - bob); ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7); _c(ctx, HAIR); ctx.stroke()
    ctx.save(); ctx.translate(-5, -88 - bob); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    _c(ctx, coat); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    # bóng lưng ngựa từ ánh sáng trên-trái
    ctx.save(); ctx.translate(-5, -96 - bob); ctx.scale(0.8, 0.14); ctx.arc(0, 0, 60, 0, TAU); ctx.restore()
    _c(ctx, shade(coat, 1.3), 0.5); ctx.fill()
    nod = 4 * s if run else 0
    _poly(ctx, [(40, -100 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], coat)
    _poly(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)], coat)
    _seg(ctx, (60, -144 - bob + nod), (36, -102 - bob), 6, HAIR, outline=False)
    _circle(ctx, 74, -136 - bob + nod, 2, (0, 0, 0), outline=False)
    legs((-38, 50), coat, (0.0, 0.5))
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)], cloth, lw=1.2)


def _figure(ctx, kit, anim, ph, attack, hip, sit, expr, mouth):
    """Người tướng: áo xanh viền trắng, áo choàng ngoài, mũ quan, kiếm."""
    p = pose(anim, ph, attack)
    if sit:
        p["sit"] = True
    ao = hex2rgb(kit.get("mau_ao", "#1565C0"))
    vien = hex2rgb(kit.get("mau_vien", "#FFFFFF"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    pants = shade(ao, 0.55)
    boots = (0.12, 0.10, 0.08)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        if p["sit"]:
            k = (hip[0] + 20, hip[1] + 2); f = (hip[0] + 26, hip[1] + 22)
        else:
            k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], boots, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col); _seg(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1]

    arm(p["armB"], shade(ao, 0.75))                    # tay xa, tối hơn
    leg(p["legB"], shade(pants, 0.85))
    mid = _torso(ctx, kit, hip, sh, n, vien, ao)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)],
          shade(CHAR, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, vien, outline=False)
    leg(p["legF"], pants)
    # cổ rồi đầu
    _seg(ctx, sh, head, 4.5, skin, outline=False)
    ctx.save(); ctx.translate(head[0], head[1]); _head(ctx, kit, expr, mouth); ctx.restore()
    # tay gần + kiếm
    hF, aF = arm(p["armF"], ao)
    a = math.radians(aF)
    d = (math.sin(a), math.cos(a))
    tip = (hF[0] + d[0] * 44, hF[1] + d[1] * 44)
    _seg(ctx, (hF[0] - d[0] * 6, hF[1] - d[1] * 6), tip, 2.6, IRON)
    _seg(ctx, (hF[0] - d[1] * 5, hF[1] + d[0] * 5), (hF[0] + d[1] * 5, hF[1] - d[0] * 5), 2.2, vien, outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    ctx.save()
    ao = hex2rgb(kit.get("mau_ao", "#1565C0"))
    vien = hex2rgb(kit.get("mau_vien", "#FFFFFF"))
    if view == "bust":
        ctx.scale(2.3, 2.3)
        # vai, cổ và thân áo, cắt ở mép dưới
        _poly(ctx, [(-19, -12), (19, -12), (24, 34), (-24, 34)], ao)
        _poly(ctx, [(-14, -12), (14, -12), (16, 34), (-16, 34)], CHAR, lw=1.0)
        _seg(ctx, (-14, -12), (14, -12), 1.0, vien, outline=False)
        _seg(ctx, (-17, -12), (-6, -12), 1.4, vien, outline=False)
        _seg(ctx, (17, -12), (6, -12), 1.4, vien, outline=False)
        _badge(ctx, 6, 8, vien)
        # cổ (ánh sáng trên-trái, bóng dưới cằm)
        skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
        _poly(ctx, [(-5, -14), (5, -14), (5, -24), (-5, -24)], shade(skin, 0.9), outline=False)
        _poly(ctx, [(-5, -18), (5, -18), (5, -14), (-5, -14)], shade(skin, 0.7), outline=False)
        _shade_lit(ctx, 0, 6, 24, 0.14)
        # đầu lớn hơn, đặt chạm vai
        ctx.save(); ctx.translate(0, -30); ctx.scale(1.25, 1.25); _head(ctx, kit, expr, mouth); ctx.restore()
        ctx.restore()
        return
    # view full: một bóng đất duy nhất dưới cả cảnh
    if anim in ("die", "dead"):
        _ground(ctx, 150, 20)
        ctx.save(); ctx.translate(150, 0); _horse(ctx, kit, 0.0); ctx.restore()
        _horse(ctx, kit, 0.0)
        p = pose(anim, ph)
        ctx.save(); ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
        _figure(ctx, kit, "idle", 0.0, "slash", (0, -50), False, expr, mouth)
        ctx.restore()
    elif anim in ("walk", "run"):
        _ground(ctx, 170, 40)
        ctx.save(); ctx.translate(95, 0); _horse(ctx, kit, ph, run=(anim == "run")); ctx.restore()
        _figure(ctx, kit, anim, ph, "slash", (0, -50), False, expr, mouth)
    else:
        _ground(ctx, 150, 10)
        _horse(ctx, kit, ph, run=(anim == "attack"))
        ctx.save(); ctx.translate(-4, 0)
        _figure(ctx, kit, "attack" if anim == "attack" else "idle", ph, "slash", (0, -114), True, expr, mouth)
        ctx.restore()
    ctx.restore()
