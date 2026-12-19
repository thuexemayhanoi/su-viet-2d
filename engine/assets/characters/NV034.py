# -*- coding: utf-8 -*-
"""NV034 Dương Phiêu – Thứ sử nhà Lương (545–550): cưỡi ngựa, giáp xám, kiếm và khiên gỗ.
Cutout 2D bằng cairo, dùng tiện ích từ engine.rig. Toàn thân quay mặt sang phải."""
import math
from engine.rig import _seg, _poly, _pt, _weapon, _shield, pose, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV034", "ten": "Dương Phiêu", "height": 1.0}
TAU = math.tau
BEARD = hex2rgb("#283747")  # màu đặc trưng nhân vật: râu, lông mày, dây lưng
DEF_KIT = {"mu": "round_iron", "khien": "rect_wood", "mau_ao": "#455A64", "mau_giap": "#37474F",
           "mau_vien": "#90A4AE", "mau_da": "#D9B38C", "mau_co": "#37474F", "chu_tren_co": "梁"}
# (nghiêng lông mày: + = đầu trong hạ xuống, nâng lông mày, cỡ mắt, độ cong khóe miệng: + = cười)
EXPR = {
    "neutral": (0.0, 0.0, 1.0, 0.0), "angry": (0.9, -0.04, 0.8, -0.35),
    "determined": (0.5, 0.0, 0.9, -0.1), "sad": (-0.8, 0.05, 0.95, -0.5),
    "shout": (0.6, -0.12, 1.2, -0.1), "smile": (-0.1, -0.02, 0.8, 0.7),
    "fear": (-0.5, -0.14, 1.35, -0.2),
}
# khẩu hình tiếng Việt: (rộng, cao) theo đơn vị bán kính đầu
VIS = {"X": (0.20, 0.0), "A": (0.16, 0.30), "E": (0.24, 0.14), "I": (0.30, 0.04),
       "O": (0.10, 0.17), "U": (0.08, 0.09), "F": (0.20, 0.03)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _lit(col, side):
    """side -1: mặt đón sáng (trái trên); +1: mặt khuất (phải dưới); 0: giữa."""
    if side < 0:
        return mix(col, (1.0, 0.98, 0.9), 0.16)
    if side > 0:
        return shade(col, 0.7)
    return col


def _ell(ctx, x, y, rx, ry, rgb, lw=1.6, outline=True):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, x, rx, a=0.28):
    """bóng đổ dưới chân, nguồn sáng ở trên-trái nên bóng lệch sang phải một chút."""
    ctx.save()
    ctx.translate(x + 6, 0)
    ctx.scale(rx, 8)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, (0.05, 0.04, 0.03), a)
    ctx.fill()


def _dome(ctx, cx, cy, R, kit):
    """mũ sắt tròn (round_iron): vòm kim loại, vành, dải viền."""
    steel = hex2rgb(kit["mau_giap"])
    rim = hex2rgb(kit["mau_vien"])
    ctx.move_to(cx - R, cy)
    ctx.arc(cx, cy, R, math.pi, TAU)
    ctx.line_to(cx + R * 1.14, cy + R * 0.2)
    ctx.line_to(cx - R * 1.14, cy + R * 0.2)
    ctx.close_path()
    _c(ctx, _lit(steel, 0))
    ctx.fill_preserve()
    ctx.set_line_width(max(1.0, R * 0.1))
    _c(ctx, OUTLINE)
    ctx.stroke()
    # ánh kim loại phía trên-trái
    ctx.arc(cx, cy, R * 0.72, math.pi * 1.15, math.pi * 1.5)
    ctx.set_line_width(max(1.0, R * 0.14))
    _c(ctx, mix(steel, (1, 1, 1), 0.35))
    ctx.stroke()
    _seg(ctx, (cx - R * 1.1, cy + R * 0.02), (cx + R * 1.1, cy + R * 0.02),
         max(1.0, R * 0.12), rim, outline=False)


def _mouth(ctx, mx, my, r, mouth, expr, ph):
    w, h = VIS.get(mouth, VIS["X"])
    bend = EXPR[expr][3]
    if expr == "shout":
        w, h = max(w, 0.18), max(h, 0.3) + 0.05 * math.sin(TAU * ph * 2) ** 2
    if expr == "fear":
        h = max(h, 0.22)
    W, H = w * r, h * r
    lip = (0.42, 0.2, 0.18)
    if mouth == "F":  # răng trên chạm môi dưới
        _poly(ctx, [(mx - W * 1.6, my - 0.07 * r), (mx + W * 1.6, my - 0.07 * r),
                    (mx + W * 1.6, my + 0.01 * r), (mx - W * 1.6, my + 0.01 * r)],
              (0.97, 0.96, 0.92), outline=False)
        ctx.move_to(mx - W * 1.6, my + 0.03 * r)
        ctx.line_to(mx + W * 1.6, my + 0.03 * r)
        ctx.set_line_width(max(1.0, 0.07 * r))
        _c(ctx, lip)
        ctx.stroke()
        return
    if H > 0.04 * r:  # miệng mở
        _ell(ctx, mx, my, W, H / 2, (0.30, 0.07, 0.07), lw=max(0.8, 0.08 * r))
        if H > 0.12 * r:  # lưỡi
            _ell(ctx, mx, my + H * 0.28, W * 0.6, H * 0.2, (0.85, 0.45, 0.45), outline=False)
        return
    # miệng khép: khóe miệng theo cảm xúc
    cy_ = my - bend * 0.12 * r
    ctx.move_to(mx - W, cy_)
    ctx.curve_to(mx - W * 0.4, my + 0.03 * r, mx + W * 0.4, my + 0.03 * r, mx + W, cy_)
    ctx.set_line_width(max(1.2, 0.1 * r))
    _c(ctx, lip)
    ctx.stroke()


def _head(ctx, cx, cy, r, kit, expr, mouth, ph, bust):
    skin = hex2rgb(kit["mau_da"])
    tilt, lift, es, _ = EXPR[expr]
    _ell(ctx, cx, cy, r, r, skin, lw=max(1.0, 0.07 * r))
    # bóng khuất bên phải
    ctx.arc(cx, cy, r * 0.9, -1.0, 1.2)
    ctx.set_line_width(max(1.0, 0.14 * r))
    _c(ctx, shade(skin, 0.78))
    ctx.stroke()
    # tai
    ears = (cx - 0.95 * r, cx + 0.95 * r) if bust else (cx - 0.9 * r,)
    for ex in ears:
        _ell(ctx, ex, cy + 0.1 * r, 0.14 * r, 0.22 * r, shade(skin, 0.9), lw=max(0.8, 0.05 * r))
    # mũi
    if bust:
        _seg(ctx, (cx, cy), (cx + 0.07 * r, cy + 0.28 * r), max(1.2, 0.1 * r), shade(skin, 0.7), outline=False)
    else:
        _ell(ctx, cx + 0.98 * r, cy + 0.18 * r, 0.16 * r, 0.16 * r, skin, lw=max(0.8, 0.05 * r))
    # râu dê và ria mép (màu nhân vật)
    mx = cx if bust else cx + 0.25 * r
    my = cy + 0.55 * r
    _seg(ctx, (mx - 0.36 * r, cy + 0.44 * r), (mx + 0.36 * r, cy + 0.44 * r),
         max(1.5, 0.16 * r), BEARD, outline=False)
    _poly(ctx, [(mx - 0.3 * r, cy + 0.74 * r), (mx + 0.3 * r, cy + 0.74 * r),
                (mx + 0.18 * r, cy + 1.02 * r), (mx - 0.18 * r, cy + 1.02 * r)], BEARD, lw=1.0)
    # mắt và lông mày
    eyes = (cx - 0.36 * r, cx + 0.36 * r) if bust else (cx + 0.1 * r, cx + 0.5 * r)
    ey = cy + 0.02 * r
    for i, x in enumerate(eyes):
        sg = (1 if i == 0 else -1) if bust else -1  # hướng đầu trong của lông mày
        _ell(ctx, x, ey, 0.13 * r * es, 0.1 * r * es, (0.1, 0.06, 0.05), lw=0.5, outline=False)
        if bust:
            _ell(ctx, x + 0.03 * r, ey - 0.035 * r, 0.03 * r, 0.03 * r, (1, 1, 1), outline=False)
        inner = x + sg * 0.18 * r
        outer = x - sg * 0.18 * r
        by = ey - (0.2 * r + lift * r)
        _seg(ctx, (outer, by - tilt * 0.06 * r), (inner, by + tilt * 0.12 * r),
             max(1.2, 0.09 * r), BEARD, outline=False)
    _mouth(ctx, mx, my, r, mouth, expr, ph)
    _dome(ctx, cx, cy - 0.45 * r, 1.05 * r, kit)


def _bust(ctx, kit, expr, mouth, ph):
    cloth = hex2rgb(kit["mau_ao"])
    steel = hex2rgb(kit["mau_giap"])
    rim = hex2rgb(kit["mau_vien"])
    skin = hex2rgb(kit["mau_da"])
    _poly(ctx, [(-15, -34), (15, -34), (17, -14), (-17, -14)], shade(skin, 0.9), lw=1.5)
    _poly(ctx, [(-74, 70), (-66, -14), (-18, -24), (18, -24), (66, -14), (74, 70)], cloth)
    for k in range(4):  # phiến giáp ngang, nửa trái sáng, nửa phải tối
        y0 = -4 + k * 18
        _poly(ctx, [(-64, y0), (0, y0), (0, y0 + 14), (-60, y0 + 14)], _lit(steel, -1), lw=1.2)
        _poly(ctx, [(0, y0), (64, y0), (60, y0 + 14), (0, y0 + 14)], _lit(steel, 1), lw=1.2)
    _ell(ctx, -58, -10, 22, 16, _lit(steel, -1))
    _ell(ctx, 58, -10, 22, 16, _lit(steel, 1))
    _seg(ctx, (-66, -14), (66, -14), 3, rim, outline=False)
    _seg(ctx, (-56, -6), (52, 68), 11, BEARD)  # dây lưng màu nhân vật
    _head(ctx, 0, -58, 26, kit, expr, mouth, ph, bust=True)


def _horse(ctx, kit, anim, ph):
    coat = (0.36, 0.25, 0.17)
    dark = shade(coat, 0.7)
    mane = (0.12, 0.08, 0.06)
    run = anim in ("run", "attack")
    amp = 30 if run else (14 if anim == "walk" else 0)
    moving = anim in ("walk", "run", "attack")
    bob = (4 if run else 1.5) * abs(math.sin(TAU * ph)) if moving else 0.0

    def leg(x, off, col):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -80 - bob)
        foot = _pt(top, a, 80)
        _seg(ctx, top, foot, 9, col)
        _seg(ctx, (foot[0] - 3, foot[1]), (foot[0] + 5, foot[1]), 7, (0.12, 0.09, 0.07), outline=False)

    leg(-50, 0.5, dark)
    leg(44, 0.5, dark)
    # thân ngựa: sáng trên-trái, tối bụng
    _ell(ctx, 0, -100 - bob, 70, 28, coat)
    _ell(ctx, -22, -112 - bob, 32, 9, mix(coat, (1, 1, 0.9), 0.2), outline=False)
    _ell(ctx, 4, -88 - bob, 54, 8, dark, outline=False)
    leg(-40, 0.0, coat)
    leg(34, 0.0, coat)
    # cổ, đầu, tai, bờm, đuôi
    _poly(ctx, [(38, -112 - bob), (62, -168 - bob), (78, -164 - bob), (62, -104 - bob)], coat)
    _seg(ctx, (64, -166 - bob), (40, -110 - bob), 6, mane, outline=False)
    _poly(ctx, [(64, -170 - bob), (96, -150 - bob), (104, -136 - bob), (94, -130 - bob), (62, -144 - bob)], coat)
    _poly(ctx, [(66, -176 - bob), (72, -190 - bob), (76, -172 - bob)], dark, lw=1.2)
    _ell(ctx, 80, -152 - bob, 2.2, 2.2, (0.02, 0.01, 0.01), outline=False)
    ctx.move_to(-68, -108 - bob)
    ctx.curve_to(-96, -100, -100, -70 + 4 * math.sin(TAU * ph), -92, -50)
    ctx.set_line_width(7)
    _c(ctx, mane)
    ctx.stroke()
    # yên (màu kit cổ) và dây viền
    _poly(ctx, [(-30, -124 - bob), (22, -124 - bob), (18, -106 - bob), (-26, -106 - bob)],
          hex2rgb(kit["mau_co"]), lw=1.5)
    _seg(ctx, (-26, -107 - bob), (18, -107 - bob), 3, hex2rgb(kit["mau_vien"]), outline=False)
    # cờ đuôi nheo trên lưng ngựa
    top = (-40, -262 - bob)
    _seg(ctx, (-40, -128 - bob), top, 3.5, (0.4, 0.28, 0.14))
    w = 6 * math.sin(TAU * ph)
    ctx.move_to(*top)
    ctx.curve_to(top[0] - 24, top[1] + w, top[0] - 44, top[1] - w, top[0] - 66, top[1] + w)
    ctx.line_to(top[0] - 66, top[1] + 46 + w)
    ctx.curve_to(top[0] - 44, top[1] + 46 - w, top[0] - 24, top[1] + 46 + w, top[0], top[1] + 44)
    ctx.close_path()
    _c(ctx, hex2rgb(kit["mau_co"]))
    ctx.fill_preserve()
    ctx.set_line_width(1.5)
    _c(ctx, OUTLINE)
    ctx.stroke()
    txt = kit.get("chu_tren_co") or ""
    if txt:
        ctx.select_font_face("Noto Serif CJK SC", 0, 1)
        ctx.set_font_size(20)
        ext = ctx.text_extents(txt)
        ctx.move_to(top[0] - 33 - ext.width / 2, top[1] + 30)
        _c(ctx, (0.95, 0.9, 0.6))
        ctx.show_text(txt)


def _arm(ctx, S, a, col, skin):
    e = _pt(S, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, S, e, 7, col)
    _seg(ctx, e, h, 6, col)
    _ell(ctx, h[0], h[1], 3.4, 3.4, skin, lw=0.8)
    return h, a[0] + a[1]


def _rider(ctx, kit, anim, ph, expr, mouth):
    pa = anim if anim in ("attack", "walk", "run") else "idle"
    p = pose(pa, ph, "slash")
    cloth = hex2rgb(kit["mau_ao"])
    steel = hex2rgb(kit["mau_giap"])
    skin = hex2rgb(kit["mau_da"])
    pants = shade(cloth, 0.6)
    H = (-12.0, -138.0)
    lean = p["lean"]
    S = _pt(H, 180 + lean, 32)
    hd = _pt(S, 180 + lean, 13)
    # tay xa + kiếm
    hB, aB = _arm(ctx, S, p["armB"], shade(cloth, 0.8), skin)
    _weapon(ctx, "saber", hB, aB, kit)
    # chân xa (sau thân)
    K, Fo = (6.0, -120.0), (16.0, -100.0)
    _seg(ctx, H, K, 10, shade(pants, 0.85))
    _seg(ctx, K, Fo, 8, shade(pants, 0.85))
    # thân: giáp xám, khuất bên phải
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(H[0] - 11 * n[0], H[1] - 11 * n[1]), (H[0] + 11 * n[0], H[1] + 11 * n[1]),
             (S[0] + 9 * n[0], S[1] + 9 * n[1]), (S[0] - 9 * n[0], S[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    _poly(ctx, [torso[0], torso[1], torso[2], torso[3]], steel, lw=1.5)
    for t in (0.33, 0.66):  # đường phiến giáp
        a1 = mix(torso[0], torso[3], t)
        a2 = mix(torso[1], torso[2], t)
        _seg(ctx, a1, a2, 1.2, shade(steel, 0.65), outline=False)
    _seg(ctx, (H[0] - 9 * n[0], H[1] - 9 * n[1]), (H[0] + 9 * n[0], H[1] + 9 * n[1]), 3.5, BEARD, outline=False)
    # chân gần
    K2, F2 = (12.0, -118.0), (20.0, -98.0)
    _seg(ctx, H, K2, 10, pants)
    _seg(ctx, K2, F2, 8, pants)
    _poly(ctx, [(F2[0] - 4, F2[1] + 2), (F2[0] + 8, F2[1] + 2), (F2[0] + 8, F2[1] + 7), (F2[0] - 4, F2[1] + 7)],
          (0.12, 0.09, 0.07), lw=1)
    # đầu với mũ và khuôn mặt
    _head(ctx, hd[0], hd[1], 10.0, kit, expr, mouth, ph, bust=False)
    # tay gần + khiên
    hF, _ = _arm(ctx, S, p["armF"], cloth, skin)
    if kit.get("khien"):
        _shield(ctx, kit["khien"], hF, kit)


def draw(ctx, kit=None, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    k = dict(DEF_KIT)
    k.update(kit or {})
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VIS:
        mouth = "X"
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, k, expr, mouth, ph)
    elif anim == "dead":  # nằm trên đất, không có ngựa
        _shadow(ctx, 30, 90)
        ctx.translate(160, -14)
        ctx.rotate(-math.pi / 2)
        _rider(ctx, k, "idle", ph, expr, mouth)
    else:
        _shadow(ctx, 0, 130)
        _horse(ctx, k, anim, ph)
        ctx.save()
        if anim == "die":  # ngã ngửa khỏi lưng ngựa quanh hông
            H = (-12.0, -138.0)
            rot = -95 * min(1.0, ph * 1.3)
            ctx.translate(*H)
            ctx.rotate(math.radians(rot))
            ctx.translate(-H[0], -H[1])
        _rider(ctx, k, anim, ph, expr, mouth)
        ctx.restore()
    ctx.restore()
