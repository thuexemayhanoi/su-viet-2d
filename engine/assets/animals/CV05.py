# -*- coding: utf-8 -*-
"""CV05 - Ngựa Việt (ngựa nhỏ con), vẽ bằng cairo theo kiểu cắt giấy.

Gốc (0, 0) = điểm chạm đất, ngựa quay mặt sang phải.
100 đơn vị = 1,8 m; ngựa cao khoảng 72 đơn vị tính đến bờm.
Nguồn sáng: phía trên-trái (buổi sáng). Mặt phải/bụng tối hơn, bóng đổ lệch về phải.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "CV05", "ten": "Ngựa Việt", "height_m": 1.3}

TAU = math.tau
COAT = (0.56, 0.36, 0.20)
MANE = (0.12, 0.08, 0.05)
HOOF = (0.12, 0.09, 0.07)
LEATHER = (0.35, 0.22, 0.12)
ANKLE_STOCK = mix(COAT, HOOF, 0.55)
BODY_Y = -72
LEG_TOP = -58
SHADOW = (0.05, 0.03, 0.02)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, cx, cy, rx, ry, ang=0.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(ang)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    """legs: tên -> (góc đùi, góc cẳng) độ; bob, rot, sink, squash, head, tail."""
    P = dict(legs={}, bob=0.0, rot=0.0, sink=0.0, squash=0.0, head=0.0, tail=0.0)
    s = math.sin(TAU * ph)
    if anim == "walk":
        offs = {"hn": 0.0, "fn": 0.25, "hf": 0.5, "ff": 0.75}
        A = 20.0
        for k, o in offs.items():
            th = TAU * (ph + o)
            a = A * math.sin(th)
            lift = max(0.0, math.cos(th))
            # nhấc chân: cẳng co lại, mũi móng hơi hướng lên, không chĩa ngang ra sau
            P["legs"][k] = (a, 0.2 * a + 22.0 * lift)
        P["bob"] = 2.5 * abs(math.sin(TAU * ph))
        P["head"] = 3.0 * s
        P["tail"] = 5.0 * s
    elif anim in ("run", "attack"):
        offs = {"fn": 0.0, "ff": 0.04, "hn": 0.42, "hf": 0.46}
        A = 36.0
        for k, o in offs.items():
            th = TAU * (ph + o)
            a = A * math.sin(th)
            lift = max(0.0, math.cos(th))
            P["legs"][k] = (a, 0.2 * a + 30.0 * lift)
        P["bob"] = 6.0 * abs(s)
        P["rot"] = 2.5 * s
        P["head"] = -9.0 if anim == "attack" else -2.0
        P["tail"] = 12.0 * s
    elif anim in ("die", "dead"):
        k = min(1.0, ph * 1.3) if anim == "die" else 1.0
        P["legs"] = {"fn": (20 + 70 * k, 20 * k), "ff": (24 + 66 * k, 18 * k),
                     "hn": (-12 - 60 * k, -8 * k), "hf": (-16 - 58 * k, -6 * k)}
        P["sink"] = 46 * k
        P["squash"] = 0.35 * k
        P["rot"] = 6.0 * k
        P["head"] = 40.0 * k
        P["tail"] = 10.0 * k
    else:  # idle
        for i, k in enumerate(("hn", "fn", "hf", "ff")):
            P["legs"][k] = (1.5 * math.sin(TAU * ph + i), 0.0)
        P["bob"] = 0.8 * s
        P["head"] = 2.0 * s
        P["tail"] = 3.0 * s
    return P


# ---------------------------------------------------------------- chân
def _leg(ctx, top, a, b, col, low, lit=True):
    """Đùi dày 15 (khối cơ), khớp gối tròn, cẳng 10, móng có viền."""
    knee = _pt(top, a, 28)
    foot = _pt(knee, b, 28)
    _seg(ctx, (top[0], top[1] - 2), knee, 15, col)
    if lit:
        _seg(ctx, (top[0] - 4, top[1] + 2), (knee[0] - 3, knee[1] - 3), 4,
             mix(col, (1, 1, 1), 0.22), outline=False)
    _circle(ctx, knee[0], knee[1], 6.5, col, lw=1.2)
    _seg(ctx, knee, foot, 10, low)
    if lit:
        _seg(ctx, (knee[0] - 2, knee[1] + 1), (foot[0] - 2, foot[1] - 2), 2,
             mix(low, (1, 1, 1), 0.2), outline=False)
    _poly(ctx, [(foot[0] - 7, foot[1] - 4), (foot[0] + 8, foot[1] - 4),
                (foot[0] + 9, foot[1] + 1), (foot[0] - 7, foot[1] + 1)], HOOF, lw=1.2)


def _contact_shadow(ctx, x):
    # nguồn sáng trên-trái => bóng đổ lệch về phải
    _c(ctx, SHADOW, 0.35)
    _ell(ctx, x + 6, -1, 9, 2.5)
    ctx.fill()


# ---------------------------------------------------------------- thân
def _body(ctx, bob):
    cy = BODY_Y - bob
    ctx.save()
    _ell(ctx, 0, cy, 60, 26)
    _c(ctx, COAT)
    ctx.fill_preserve()
    ctx.clip()
    _ell(ctx, 12, cy + 12, 60, 24)                    # bóng dưới bụng
    _c(ctx, shade(COAT, 0.6))
    ctx.fill()
    _ell(ctx, -14, cy - 12, 38, 8)                    # highlight lưng (sáng trên-trái)
    _c(ctx, mix(COAT, (1, 1, 1), 0.32))
    ctx.fill()
    _ell(ctx, 44, cy - 2, 14, 24)                     # mông
    _c(ctx, shade(COAT, 0.8))
    ctx.fill()
    _ell(ctx, 34, cy + 20, 26, 10)                    # ngực tối
    _c(ctx, shade(COAT, 0.5), 0.6)
    ctx.fill()
    ctx.restore()
    # khối vai (ngực đẩy lên phía trước)
    _poly(ctx, [(28, cy - 16), (46, cy - 24), (54, cy - 4), (44, cy + 14), (30, cy + 6)], COAT, lw=1.6)
    _ell(ctx, 0, cy, 60, 26)
    ctx.set_line_width(2)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _tail(ctx, P, bob):
    sway = P["tail"]
    x0, y0 = -56, -90 - bob
    ctx.save()
    ctx.set_line_cap(1)
    for dx, w in ((0, 9), (4, 4)):
        ctx.move_to(x0, y0)
        ctx.curve_to(-84, -84 + sway * 0.3, -92, -60 + sway * 0.6,
                     -84 + sway * 0.6 + dx, -40 + sway)
        ctx.set_line_width(w + 3)
        _c(ctx, OUTLINE)
        ctx.stroke_preserve()
        ctx.set_line_width(w)
        _c(ctx, MANE)
        ctx.stroke()
        ctx.new_path()
    ctx.restore()
    tx, ty = -84 + sway * 0.6, -40 + sway
    _poly(ctx, [(tx - 6, ty - 4), (tx + 6, ty - 4), (tx + 9, ty + 12), (tx - 1, ty + 17), (tx - 8, ty + 9)],
          MANE, lw=1.2)


def _tack(ctx, kit, bob):
    cloth = hex2rgb(kit.get("mau_co", "#aa2222"))
    trim = hex2rgb(kit.get("mau_vien", "#ffcc00"))
    metal = hex2rgb(kit.get("mau_giap", "#5d4037"))
    _poly(ctx, [(-28, -103 - bob), (22, -105 - bob), (27, -80 - bob), (-25, -78 - bob)], cloth, lw=1.8)
    _poly(ctx, [(-25, -80 - bob), (27, -82 - bob), (27, -80 - bob), (-25, -78 - bob)],
          shade(cloth, 0.7), outline=False)
    _seg(ctx, (-24, -80 - bob), (26, -82 - bob), 3, trim, outline=False)
    _poly(ctx, [(-17, -108 - bob), (14, -109 - bob), (12, -99 - bob), (-15, -98 - bob)], LEATHER, lw=1.5)
    _seg(ctx, (10, -92 - bob), (13, -62 - bob), 2, metal, outline=False)
    _poly(ctx, [(9, -60 - bob), (18, -60 - bob), (17, -55 - bob), (8, -55 - bob)], metal, lw=1.2)


def _rider_default(ctx, kit, mouth_d=0.0):
    """Người cưỡi, gốc = giữa yên. Mặt có lông mày, mắt, miệng; mũ đội kiểu lính."""
    cloth = hex2rgb(kit.get("mau_ao", "#884422"))
    metal = hex2rgb(kit.get("mau_giap", "#777777"))
    skin = hex2rgb(kit.get("mau_da", "#c68e5a"))
    trim = hex2rgb(kit.get("mau_vien", "#ffcc00"))
    pants = shade(cloth, 0.6)
    # dây cương (vẽ trước để tay che đầu mút)
    _seg(ctx, (18, -14), (105, -14 + mouth_d), 1.6, LEATHER, outline=False)
    # đùi ôm yên + cẳng buông bên hông ngựa, có ủng
    _seg(ctx, (-2, -4), (14, 2), 10, pants)
    _seg(ctx, (14, 2), (12, 18), 8, shade(pants, 0.85))
    _poly(ctx, [(8, 16), (16, 16), (16, 21), (8, 21)], (0.12, 0.08, 0.06), lw=1)
    # thân áo (vạt cắt, viền vàng)
    _poly(ctx, [(-8, -2), (8, -2), (9, -28), (-7, -30)], cloth, lw=1.5)
    _seg(ctx, (-7, -4), (8, -4), 2.5, trim, outline=False)
    _seg(ctx, (-6, -26), (5, -26), 2, shade(metal, 0.9), outline=False)
    # tay cầm cương
    _seg(ctx, (6, -24), (18, -14), 6, cloth)
    _circle(ctx, 18, -14, 3, skin, lw=1)
    # đầu: khuôn mặt + mắt + lông mày + miệng
    _circle(ctx, 1, -37, 8, skin)
    _seg(ctx, (-4, -41), (-1, -42), 1.2, (0.08, 0.05, 0.03), outline=False)
    _seg(ctx, (3, -42), (6, -41), 1.2, (0.08, 0.05, 0.03), outline=False)
    _circle(ctx, -2.5, -39.5, 1.1, (0.05, 0.03, 0.02), outline=False)
    _circle(ctx, 4.5, -39.5, 1.1, (0.05, 0.03, 0.02), outline=False)
    _seg(ctx, (-1, -34), (4, -34), 1.1, (0.35, 0.12, 0.08), outline=False)
    # mũ lính (nón có vành và chóp đỏ)
    _poly(ctx, [(-9, -40), (9, -40), (7, -47), (-7, -47)], metal, lw=1.2)
    _seg(ctx, (-9, -40), (9, -40), 2, trim, outline=False)


# ---------------------------------------------------------------- cổ, đầu
def _neck_head(ctx, d):
    shadow = shade(COAT, 0.62)
    # cổ dày, nối vai
    _poly(ctx, [(20, -96), (44, -108), (74, -134 + d), (60, -154 + d), (42, -134 + d), (20, -112)], COAT)
    _poly(ctx, [(20, -112), (44, -134 + d), (60, -128 + d), (40, -104)], shadow, outline=False)
    # bờm
    _poly(ctx, [(28, -104), (48, -128 + d * 0.5), (60, -152 + d), (50, -152 + d), (30, -124 + d * 0.3)],
          MANE, lw=1.2)
    # đầu ngựa: hàm dài, trán dốc
    _poly(ctx, [(64, -154 + d), (88, -160 + d), (110, -128 + d), (106, -113 + d), (88, -118 + d), (68, -132 + d)], COAT)
    _poly(ctx, [(78, -128 + d), (104, -117 + d), (106, -113 + d), (88, -118 + d), (70, -132 + d)],
          shadow, outline=False)
    # má và hàm dưới sáng
    _ell(ctx, 88, -134 + d, 12, 6, math.radians(-30))
    _c(ctx, mix(COAT, (1, 1, 1), 0.18))
    ctx.fill()
    # tai
    _poly(ctx, [(66, -154 + d), (64, -172 + d), (76, -158 + d)], COAT, lw=1.5)
    _poly(ctx, [(68, -156 + d), (67, -166 + d), (73, -158 + d)], shade(COAT, 0.5), outline=False)
    # lông mày và mắt
    _seg(ctx, (74, -150 + d), (84, -147 + d), 2, MANE, outline=False)
    _circle(ctx, 80, -141 + d, 2.6, (0.06, 0.04, 0.03), outline=False)
    _circle(ctx, 79, -142 + d, 0.9, (1, 1, 1), outline=False)
    # mũi (lỗ mũi) và miệng
    _circle(ctx, 103, -118 + d, 7, mix(COAT, (1, 1, 1), 0.28), lw=1.5)
    _circle(ctx, 106, -119 + d, 1.4, MANE, outline=False)
    _seg(ctx, (96, -114 + d), (104, -113 + d), 1.2, MANE, outline=False)


# ---------------------------------------------------------------- chính
def draw(ctx, kit, anim="walk", ph=0.0, rider="default"):
    if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
        anim = "idle"
    ph = ph % 1.0
    P = _pose(anim, ph)
    bob = P["bob"]
    L = P["legs"]

    # bóng đổ chính lệch về phải (nguồn trên-trái), bóng tiếp xúc đậm dưới thân
    spread = 80 + 25 * P["squash"]
    _c(ctx, SHADOW, 0.28)
    _ell(ctx, 10 + 10 * P["squash"], 0, spread, 7 + 2 * P["squash"])
    ctx.fill()
    _c(ctx, SHADOW, 0.22)
    _ell(ctx, 6, -2, 52, 6)
    ctx.fill()

    ctx.save()
    ctx.translate(0, P["sink"])
    ctx.scale(1.0, 1.0 - P["squash"])
    ctx.translate(0, -60)
    ctx.rotate(math.radians(P["rot"]))
    ctx.translate(0, 60)

    far_col = shade(COAT, 0.62)
    far_low = shade(ANKLE_STOCK, 0.62)
    for k, x in (("hf", -40), ("ff", 34)):
        _leg(ctx, (x, LEG_TOP - bob), L[k][0], L[k][1], far_col, far_low, lit=False)
        _contact_shadow(ctx, x)
    for k, x in (("hn", -34), ("fn", 36)):
        _leg(ctx, (x, LEG_TOP - bob), L[k][0], L[k][1], COAT, ANKLE_STOCK)
        _contact_shadow(ctx, x)

    _tail(ctx, P, bob)
    _body(ctx, bob)
    _tack(ctx, kit, bob)

    ctx.save()
    ctx.translate(0, -bob)
    _neck_head(ctx, P["head"])
    ctx.restore()

    if rider == "default":
        ctx.save()
        ctx.translate(-2, -104 - bob)
        _rider_default(ctx, kit, P["head"])
        ctx.restore()
    elif callable(rider):
        ctx.save()
        ctx.translate(-2, -104 - bob)
        rider(ctx)
        ctx.restore()

    ctx.restore()
