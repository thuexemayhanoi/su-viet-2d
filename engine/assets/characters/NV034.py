# -*- coding: utf-8 -*-
"""NV034 Dương Phiêu – Thứ sử nhà Lương (545–550): cưỡi ngựa, giáp xám, kiếm và khiên gỗ.
Cutout 2D bằng cairo, dùng tiện ích từ engine.rig. Toàn thân quay mặt sang phải.
Nguồn sáng: trên-trái. Mặt đón sáng sáng hơn, mặt khuất đổ tối."""
import math
from engine.rig import _seg, _poly, _pt, _weapon, _shield, pose, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV034", "ten": "Dương Phiêu", "height": 1.0}
TAU = math.tau
BEARD = hex2rgb("#283747")  # màu đặc trưng nhân vật: râu, lông mày, dây lưng
DEF_KIT = {"mu": "round_iron", "khien": "rect_wood", "mau_ao": "#5D6D7E", "mau_giap": "#2E3B45",
           "mau_vien": "#B0BEC5", "mau_da": "#D9B38C", "mau_co": "#7B241C", "chu_tren_co": "梁"}
# (nghiêng lông mày, nâng lông mày, cỡ mắt, độ cong khóe miệng: + = cười)
EXPR = {
    "neutral": (0.0, 0.0, 1.0, 0.0), "angry": (0.9, -0.04, 0.8, -0.35),
    "determined": (0.5, 0.0, 0.9, -0.1), "sad": (-0.8, 0.05, 0.95, -0.5),
    "shout": (0.6, -0.12, 1.2, -0.1), "smile": (-0.1, -0.02, 0.8, 0.7),
    "fear": (-0.5, -0.14, 1.35, -0.2),
}
# khẩu hình tiếng Việt: (rộng, cao) theo bán kính đầu
VIS = {"X": (0.20, 0.0), "A": (0.18, 0.32), "E": (0.26, 0.16), "I": (0.32, 0.05),
       "O": (0.12, 0.19), "U": (0.10, 0.11), "F": (0.22, 0.03)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _lit(col, side):
    """side -1: mặt đón sáng (trái trên); +1: mặt khuất (phải dưới); 0: giữa."""
    if side < 0:
        return mix(col, (1.0, 0.98, 0.9), 0.18)
    if side > 0:
        return shade(col, 0.62)
    return col


def _ell(ctx, x, y, rx, ry, rgb, lw=1.6, outline=True, ang=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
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


def _shadow(ctx, x, rx, a=0.3):
    """bóng đổ dưới chân, lệch nhẹ sang phải theo nguồn sáng trên-trái."""
    ctx.save()
    ctx.translate(x + 6, 0)
    ctx.scale(rx, 8)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, (0.05, 0.04, 0.03), a)
    ctx.fill()


def _dome(ctx, cx, cy, R, kit):
    """mũ sắt tròn: vòm kim loại, ánh sáng trên-trái, vành viền."""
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
    ctx.arc(cx - R * 0.15, cy, R * 0.66, math.pi * 1.1, math.pi * 1.45)
    ctx.set_line_width(max(1.0, R * 0.16))
    _c(ctx, mix(steel, (1, 1, 1), 0.45))
    ctx.stroke()
    _seg(ctx, (cx - R * 1.1, cy + R * 0.02), (cx + R * 1.1, cy + R * 0.02),
         max(1.0, R * 0.12), rim, outline=False)


def _mouth(ctx, mx, my, r, mouth, expr, ph):
    w, h = VIS.get(mouth, VIS["X"])
    bend = EXPR[expr][3]
    if expr == "shout":
        w, h = max(w, 0.2), max(h, 0.34) + 0.05 * math.sin(TAU * ph * 2) ** 2
    if expr == "fear":
        h = max(h, 0.24)
    W, H = w * r, h * r
    lip = (0.42, 0.2, 0.18)
    if mouth == "F":  # răng trên chạm môi dưới
        _poly(ctx, [(mx - W * 1.6, my - 0.07 * r), (mx + W * 1.6, my - 0.07 * r),
                    (mx + W * 1.6, my + 0.01 * r), (mx - W * 1.6, my + 0.01 * r)],
              (0.97, 0.96, 0.92), outline=False)
        ctx.move_to(mx - W * 1.6, my + 0.03 * r)
        ctx.line_to(mx + W * 1.6, my + 0.03 * r)
        ctx.set_line_width(max(1.2, 0.08 * r))
        _c(ctx, lip)
        ctx.stroke()
        return
    if H > 0.04 * r:  # miệng mở
        _ell(ctx, mx, my, W, H / 2, (0.30, 0.07, 0.07), lw=max(0.9, 0.09 * r))
        if H > 0.12 * r:  # lưỡi
            _ell(ctx, mx, my + H * 0.25, W * 0.6, H * 0.2, (0.85, 0.45, 0.45), outline=False)
        return
    cy_ = my - bend * 0.14 * r  # khóe miệng theo cảm xúc
    ctx.move_to(mx - W, cy_)
    ctx.curve_to(mx - W * 0.4, my + 0.03 * r, mx + W * 0.4, my + 0.03 * r, mx + W, cy_)
    ctx.set_line_width(max(1.4, 0.12 * r))
    _c(ctx, lip)
    ctx.stroke()


def _head(ctx, cx, cy, r, kit, expr, mouth, ph, bust):
    skin = hex2rgb(kit["mau_da"])
    tilt, lift, es, _ = EXPR[expr]
    _ell(ctx, cx, cy, r, r, _lit(skin, -1), lw=max(1.0, 0.07 * r))
    ctx.arc(cx, cy, r * 0.9, -0.9, 1.3)  # bóng khuất bên phải
    ctx.set_line_width(max(1.0, 0.16 * r))
    _c(ctx, shade(skin, 0.7))
    ctx.stroke()
    ears = (cx - 0.95 * r, cx + 0.95 * r) if bust else (cx - 0.9 * r,)
    for ex in ears:
        _ell(ctx, ex, cy + 0.1 * r, 0.14 * r, 0.22 * r, shade(skin, 0.88), lw=max(0.8, 0.05 * r))
    if bust:
        _seg(ctx, (cx, cy), (cx + 0.08 * r, cy + 0.28 * r), max(1.2, 0.1 * r), shade(skin, 0.7), outline=False)
    else:
        _ell(ctx, cx + 0.98 * r, cy + 0.18 * r, 0.16 * r, 0.16 * r, skin, lw=max(0.8, 0.05 * r))
    # râu dê: viền nâu-đen đậm hơn để đọc được trên da
    mx = cx if bust else cx + 0.25 * r
    my = cy + 0.55 * r
    _poly(ctx, [(mx - 0.26 * r, cy + 0.72 * r), (mx + 0.26 * r, cy + 0.72 * r),
                (mx + 0.16 * r, cy + 1.04 * r), (mx - 0.16 * r, cy + 1.04 * r)], BEARD, lw=max(0.8, 0.06 * r))
    _seg(ctx, (mx - 0.34 * r, cy + 0.44 * r), (mx + 0.34 * r, cy + 0.44 * r),
         max(1.6, 0.17 * r), BEARD, outline=False)
    # mắt và lông mày
    eyes = (cx - 0.36 * r, cx + 0.36 * r) if bust else (cx + 0.1 * r, cx + 0.5 * r)
    ey = cy + 0.02 * r
    for i, x in enumerate(eyes):
        sg = (1 if i == 0 else -1) if bust else -1
        _ell(ctx, x, ey, 0.13 * r * es, 0.1 * r * es, (0.1, 0.06, 0.05), lw=0.5, outline=False)
        if bust:
            _ell(ctx, x + 0.03 * r, ey - 0.035 * r, 0.03 * r, 0.03 * r, (1, 1, 1), outline=False)
        inner = x + sg * 0.18 * r
        outer = x - sg * 0.18 * r
        by = ey - (0.22 * r + lift * r)
        _seg(ctx, (outer, by - tilt * 0.06 * r), (inner, by + tilt * 0.12 * r),
             max(1.4, 0.1 * r), BEARD, outline=False)
    _mouth(ctx, mx, my, r, mouth, expr, ph)
    _dome(ctx, cx, cy - 0.45 * r, 1.05 * r, kit)


def _bust(ctx, kit, expr, mouth, ph):
    cloth = hex2rgb(kit["mau_ao"])
    steel = hex2rgb(kit["mau_giap"])
    rim = hex2rgb(kit["mau_vien"])
    skin = hex2rgb(kit["mau_da"])
    _poly(ctx, [(-15, -34), (15, -34), (17, -14), (-17, -14)], shade(skin, 0.85), lw=1.5)
    _poly(ctx, [(-56, 70), (-42, -14), (-18, -24), (18, -24), (42, -14), (56, 70)], cloth)
    for k in range(4):  # phiến giáp ngang: nửa trái sáng, nửa phải tối
        y0 = -4 + k * 18
        _poly(ctx, [(-50, y0), (0, y0), (0, y0 + 14), (-47, y0 + 14)], _lit(steel, -1), lw=1.2)
        _poly(ctx, [(0, y0), (50, y0), (47, y0 + 14), (0, y0 + 14)], _lit(steel, 1), lw=1.2)
    _ell(ctx, -42, -12, 16, 12, _lit(steel, -1), lw=1.4)  # vai giáp
    _ell(ctx, 42, -12, 16, 12, _lit(steel, 1), lw=1.4)
    _seg(ctx, (-52, -14), (52, -14), 2.5, rim, outline=False)
    _seg(ctx, (-40, -6), (36, 66), 6, BEARD, outline=False)  # dây đeo mảnh
    _head(ctx, 0, -58, 26, kit, expr, mouth, ph, bust=True)


def _horse(ctx, kit, anim, ph):
    coat = (0.38, 0.27, 0.18)
    dark = shade(coat, 0.7)
    mane = (0.12, 0.08, 0.06)
    run = anim in ("run", "attack")
    moving = anim in ("walk", "run", "attack")
    amp = 28 if run else (12 if anim == "walk" else 0)
    bob = (4 if run else 1.5) * abs(math.sin(TAU * ph)) if moving else 0.0
    s = math.sin(TAU * ph)

    def leg(x, off, col, top_y):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, top_y - bob)
        knee = _pt(top, a * 0.5, 40)
        foot = _pt(knee, a, 40)
        _seg(ctx, top, knee, 10, col)
        _seg(ctx, knee, foot, 8, col)
        _seg(ctx, (foot[0] - 3, foot[1] + 1), (foot[0] + 5, foot[1] + 1), 6, (0.12, 0.09, 0.07), outline=False)

    leg(-44, 0.5, dark, -92)  # chân xa
    leg(40, 0.0, dark, -92)
    _ell(ctx, 0, -100 - bob, 70, 28, coat)  # thân: sáng trên-trái
    _ell(ctx, -22, -114 - bob, 30, 8, _lit(coat, -1), outline=False)
    _ell(ctx, 6, -86 - bob, 52, 9, shade(coat, 0.62), outline=False)
    leg(-34, 0.0, coat, -92)  # chân gần
    leg(30, 0.5, coat, -92)
    # cổ và đầu liền mạch
    _poly(ctx, [(36, -116 - bob), (60, -166 - bob), (76, -160 - bob), (62, -104 - bob)], coat)
    _seg(ctx, (62, -162 - bob), (40, -112 - bob), 6, mane, outline=False)
    _ell(ctx, 86, -148 - bob + 2 * s * (1 if run else 0), 22, 12, coat, ang=-0.5)
    _poly(ctx, [(96, -150 - bob), (110, -138 - bob), (100, -128 - bob)], dark, lw=1.2)
    _poly(ctx, [(70, -162 - bob), (76, -178 - bob), (82, -160 - bob)], dark, lw=1.2)
    _ell(ctx, 92, -150 - bob, 2.4, 2.4, (0.02, 0.01, 0.01), outline=False)
    ctx.move_to(-68, -108 - bob)
    ctx.curve_to(-96, -100, -100, -70 + 4 * s, -92, -50)
    ctx.set_line_width(7)
    _c(ctx, mane)
    ctx.stroke()
    _poly(ctx, [(-30, -124 - bob), (22, -124 - bob), (18, -106 - bob), (-26, -106 - bob)],
          hex2rgb(kit["mau_co"]), lw=1.5)
    _seg(ctx, (-26, -107 - bob), (18, -107 - bob), 3, hex2rgb(kit["mau_vien"]), outline=False)
    top = (-40, -262 - bob)  # cờ đuôi nheo
    _seg(ctx, (-40, -128 - bob), top, 3.5, (0.4, 0.28, 0.14))
    w = 6 * s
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
    hB, aB = _arm(ctx, S, p["armB"], shade(cloth, 0.8), skin)
    _weapon(ctx, "saber", hB, aB, kit)
    # đùi xa + cẳng chân xa (sau thân), gập qua yên
    K, Fo = (4.0, -124.0), (14.0, -102.0)
    _seg(ctx, H, K, 10, shade(pants, 0.7))
    _seg(ctx, K, Fo, 8, shade(pants, 0.7))
    # thân: giáp xám tối, áo sáng hơn ở vai đón sáng
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(H[0] - 11 * n[0], H[1] - 11 * n[1]), (H[0] + 11 * n[0], H[1] + 11 * n[1]),
             (S[0] + 9 * n[0], S[1] + 9 * n[1]), (S[0] - 9 * n[0], S[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    mid0 = mix(torso[0], torso[3], 0.5)
    mid1 = mix(torso[1], torso[2], 0.5)
    _poly(ctx, [torso[1], torso[2], mid1, mid0], steel, lw=1.2)  # khối giáp khuất bên phải
    for t in (0.33, 0.66):
        _seg(ctx, mix(torso[0], torso[3], t), mix(torso[1], torso[2], t), 1.2, shade(steel, 0.6), outline=False)
    _seg(ctx, (H[0] - 9 * n[0], H[1] - 9 * n[1]), (H[0] + 9 * n[0], H[1] + 9 * n[1]), 3, BEARD, outline=False)
    # đùi gần gập qua yên, cẳng chân xuống sát mình ngựa
    K2, F2 = (22.0, -122.0), (26.0, -100.0)
    _seg(ctx, H, K2, 10, pants)
    _seg(ctx, K2, F2, 8, pants)
    _poly(ctx, [(F2[0] - 4, F2[1] + 2), (F2[0] + 8, F2[1] + 2), (F2[0] + 8, F2[1] + 7), (F2[0] - 4, F2[1] + 7)],
          (0.12, 0.09, 0.07), lw=1)
    _head(ctx, hd[0], hd[1], 10.0, kit, expr, mouth, ph, bust=False)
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
        if anim == "die":  # ngã ngửa khỏi lưng ngựa quanh hông, giữ chân trên yên
            H = (-12.0, -138.0)
            rot = -95 * min(1.0, ph * 1.3)
            ctx.translate(*H)
            ctx.rotate(math.radians(rot))
            ctx.translate(-H[0], -H[1])
        _rider(ctx, k, anim, ph, expr, mouth)
        ctx.restore()
    ctx.restore()
