# -*- coding: utf-8 -*-
"""NV032 - Tiêu Tư, Thứ sử Giao Châu (nhà Lương, 542–544). Quan béo, nhút nhát.
Vẽ bằng cairo theo kiểu cắt giấy. Chỉ dùng math, pycairo và engine.rig."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV032", "ten": "Tiêu Tư", "height": 1.0}

TAU = math.tau
INK = (0.16, 0.10, 0.08)
BELT_HEX = "#2E4053"          # màu nhận dạng của nhân vật (đai lưng)
HAT_RGB = (0.10, 0.09, 0.08)  # mũ cánh chuồn đen
LIGHT_SHADE = 0.72            # bóng tối phía phải (nguồn sáng trên-trái)
VIS = {                       # khẩu hình: (rộng, mở)
    "X": (3.4, 0.0), "A": (3.0, 5.4), "E": (3.8, 2.8), "I": (4.2, 1.4),
    "O": (2.6, 4.2), "U": (1.8, 2.4), "F": (3.2, 1.4),
}
BROW = {  # (dy lông mày ngoài, dy đầu trong); số âm là nâng lên
    "neutral": (0.0, -1.2), "angry": (0.4, 2.2), "sad": (0.4, -2.2),
    "fear": (-1.0, -2.8), "determined": (0.4, 0.8), "shout": (-1.8, -2.2),
    "smile": (-1.0, -1.2),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=2.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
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


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(bob=0.0, legA=0.0, arm=0.0, lean=0.0, rot=0.0, flail=0.0, shout=False)
    if anim == "idle":
        p["bob"] = 0.6 * s
        p["lean"] = -1.5 + 1.0 * s            # đứng ngả ngớn, nhút nhát
        p["arm"] = 1.5 * s
    elif anim in ("walk", "run"):
        k = 1.0 if anim == "walk" else 1.7    # quan béo đi lạch bạch
        p["legA"] = 13 * k * s
        p["bob"] = 2.2 * k * abs(s)
        p["lean"] = 2.5 * k
        p["arm"] = 7 * k * s
    elif anim == "attack":                    # hoảng hốt, giơ tay kêu la
        p["shout"] = True
        p["lean"] = -3 + 2 * s
        p["flail"] = 7 * math.sin(TAU * ph * 2)
    elif anim == "die":
        p["rot"] = -92 * min(1.0, ph * 1.3)
        p["lean"] = -4 * min(1.0, ph * 2)
    elif anim == "dead":
        p["rot"] = -92
    return p


def _eyes(ctx, expr):
    for ex, ey in ((1.8, -2.6), (6.2, -2.8)):
        if expr == "smile":
            ctx.set_line_width(1.3)
            _c(ctx, INK)
            ctx.arc(ex, ey + 0.6, 1.6, math.pi * 1.15, math.pi * 1.85)
            ctx.stroke()
            continue
        wide = expr in ("fear", "shout")
        r = 2.0 if wide else 1.5
        _ell(ctx, ex, ey, r, r if wide else r * 0.85, (0.97, 0.95, 0.92), outline=True, lw=0.5)
        _circle(ctx, ex + 0.3, ey + 0.3, 0.9 if wide else 0.8, INK, outline=False)
        # mí trên: nặng hơn khi buồn/sợ, nhẹ khi giận
        lid = {"angry": 0.9, "sad": 0.6, "determined": 0.8}.get(expr, 0.3)
        _poly(ctx, [(ex - r - 0.2, ey - 0.1), (ex + r + 0.2, ey - 0.1),
                    (ex + r + 0.2, ey - r * 0.2 - lid), (ex - r - 0.2, ey - r * 0.2 - lid)],
              shade(INK, 1.0), outline=False)


def _brows(ctx, expr):
    outer, inner = BROW.get(expr, BROW["neutral"])
    for ex in (1.8, 6.2):
        _seg(ctx, (ex - 2.2, -4.8 + outer), (ex + 2.2, -4.8 + inner), 1.7, INK, outline=False)


def _mouth(ctx, mouth, expr):
    w, h = VIS.get(mouth, VIS["X"])
    lift = {"smile": 1.6, "sad": -1.4, "angry": -1.0, "fear": -0.4,
            "determined": -0.5}.get(expr, 0.0)
    mx, my = 6.0, 4.8
    if expr == "shout":
        h = max(h, 3.6); w += 0.6
    elif expr == "fear":
        w += 0.8; h = max(h, 1.8)
    elif expr == "determined":
        w *= 0.85
    if h < 0.6:   # môi khép (m, b, p)
        ctx.set_line_width(1.5)
        _c(ctx, INK)
        ctx.move_to(mx - w / 2, my - lift * 0.6)
        ctx.curve_to(mx - w / 4, my + 0.7, mx + w / 4, my + 0.7, mx + w / 2, my - lift * 0.6)
        ctx.stroke()
        return
    _ell(ctx, mx, my, w / 2, h / 2, (0.25, 0.09, 0.08), outline=True, lw=0.9)
    if h > 3.0:   # lưỡi
        _ell(ctx, mx + 0.3, my + h * 0.22, w * 0.28, h * 0.18, (0.78, 0.38, 0.38), outline=False)
    if mouth in ("I", "F"):   # hàm răng trên
        _poly(ctx, [(mx - w / 2 + 0.3, my - h / 2), (mx + w / 2 - 0.3, my - h / 2),
                    (mx + w / 2 - 0.3, my - h / 2 + min(1.0, h * 0.45)),
                    (mx - w / 2 + 0.3, my - h / 2 + min(1.0, h * 0.45))],
              (0.98, 0.96, 0.92), outline=False)
    if expr == "smile":
        _seg(ctx, (mx - w / 2 - 0.4, my - 0.6), (mx - w / 2 - 0.9, my - 1.4), 0.8, INK, outline=False)
        _seg(ctx, (mx + w / 2 + 0.4, my - 0.6), (mx + w / 2 + 0.9, my - 1.4), 0.8, INK, outline=False)


def _hat(ctx, trim):
    """Mũ cánh chuồn: thân mũ đen và hai cánh mỏng ngắn ở phía sau, viền vàng."""
    far = shade(HAT_RGB, 0.7)
    _poly(ctx, [(-8, -11), (-20, -17), (-21, -14), (-9, -8)], far, lw=1.0)
    _poly(ctx, [(-10, -4), (10, -4), (8, -13), (-8, -13)], HAT_RGB, lw=1.4)
    _poly(ctx, [(-8, -13), (-22, -19), (-23, -16), (-9, -10)], HAT_RGB, lw=1.2)
    _seg(ctx, (-9, -14), (-21, -18), 1.2, trim, outline=False)
    _seg(ctx, (-10, -6), (10, -6), 1.0, trim, outline=False)   # dải viền đáy mũ
    _seg(ctx, (-8, -6), (-11, 6), 2.0, HAT_RGB, outline=False)


def _head(ctx, kit, expr, mouth, k):
    """Vẽ đầu (tâm ở gốc hiện tại), đơn vị gốc = bán kính 11, phóng to bằng k."""
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    ctx.save()
    ctx.scale(k, k)
    _ell(ctx, -10.5, 0.8, 2.4, 3.2, shade(skin, 0.90), lw=1.2)     # tai
    _ell(ctx, 3.0, 9.0, 4.6, 2.8, shade(skin, 0.95), lw=1.2)       # cằm đôi
    _ell(ctx, 0, 0, 11.5, 11, skin, lw=1.8)                         # mặt tròn
    # bóng đổ: vùng phải (tối) và bóng dưới hàm; vệt sáng trên-trái
    _ell(ctx, 8.6, 1.5, 3.0, 8.0, shade(skin, LIGHT_SHADE), outline=False)
    _ell(ctx, 2.0, 9.6, 5.5, 1.6, shade(skin, 0.78), outline=False)
    _ell(ctx, -4.0, -3.5, 3.5, 2.0, mix(skin, (1, 1, 0.95), 0.25), outline=False)
    _ell(ctx, 4.5, 3.6, 2.4, 1.3, mix(skin, (0.9, 0.5, 0.45), 0.35), outline=False)  # má hồng
    _seg(ctx, (8.6, -1.2), (9.8, 2.4), 1.4, shade(skin, 0.80), outline=False)  # mũi
    _brows(ctx, expr)
    _eyes(ctx, expr)
    _mouth(ctx, mouth, expr)
    # râu dê có viền, và ria mép nhỏ
    _poly(ctx, [(5.6, 6.4), (9.6, 7.0), (8.6, 12.0)], (0.12, 0.08, 0.06), lw=0.8)
    _seg(ctx, (4.6, 3.8), (7.4, 3.6), 1.2, (0.14, 0.10, 0.08), outline=False)
    _hat(ctx, trim)
    ctx.restore()


def _arm(ctx, sh, el, hd, sleeve, cuff, skin):
    _seg(ctx, sh, el, 9.5, sleeve)
    _seg(ctx, el, hd, 8.5, sleeve)
    _circle(ctx, hd[0], hd[1], 5.0, cuff)
    _circle(ctx, hd[0] + 1.0, hd[1] - 0.5, 2.2, skin, lw=0.8)


def _robe(ctx, cloth, belt, trim, lean, dy, sway=0.0):
    """Thân áo: áo dài rộng, bụng phệ, đai xanh và cổ áo viền vàng. Gấu cao hơn để lộ chân."""
    top = lean
    _poly(ctx, [(-17 + top, -88 + dy), (17 + top, -88 + dy), (30 + sway, -20), (-30 + sway, -20)], cloth)
    _poly(ctx, [(5 + top, -88 + dy), (17 + top, -88 + dy), (30 + sway, -20), (8 + sway, -20)],
          shade(cloth, LIGHT_SHADE), outline=False)
    _poly(ctx, [(-15 + top, -86 + dy), (-10 + top, -86 + dy), (-20 + sway, -22), (-25 + sway, -22)],
          mix(cloth, (1, 0.95, 0.85), 0.22), outline=False)
    _ell(ctx, 0 + top * 0.3, -58 + dy, 25, 23, shade(cloth, 1.05), lw=2.0)
    _ell(ctx, -8 + top * 0.3, -66 + dy, 9, 7, mix(cloth, (1, 0.95, 0.85), 0.18), outline=False)
    _seg(ctx, (-20 + top * 0.3, -52 + dy), (21 + top * 0.3, -52 + dy), 5, belt)
    _seg(ctx, (12, -50 + dy), (14, -38 + dy), 1.5, trim, outline=False)   # tua đai
    _poly(ctx, [(-3 + top, -88 + dy), (3 + top, -88 + dy), (0 + top * 0.6, -74 + dy)], trim, lw=1.0)
    _seg(ctx, (-30 + sway, -21), (30 + sway, -21), 2.2, trim, outline=False)  # viền gấu


def _draw_full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    belt = hex2rgb(BELT_HEX)
    pants = shade(cloth, 0.55)
    p = _pose(anim, ph)
    # bóng đổ dưới chân (ánh sáng từ trên-trái nên bóng lệch sang phải)
    ctx.save()
    ctx.translate(10, 0)
    ctx.scale(44, 7)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, (0.10, 0.08, 0.05), 0.30)
    ctx.fill()
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    dy = -p["bob"]
    lean = p["lean"]
    la, ra = p["legA"], -p["legA"]
    # chân (dưới gấu áo) và giày
    for fx, col in ((-7 + la, shade(pants, 0.85)), (8 + ra, pants)):
        _seg(ctx, (fx, -20), (fx + 1, -4), 9, col)
        _ell(ctx, fx + 2, -2.5, 6, 2.8, (0.12, 0.08, 0.06), lw=1.0)
    # tay xa (sau thân)
    sleeve_far = shade(cloth, 0.78)
    if p["shout"]:
        _arm(ctx, (-10 + lean, -84 + dy), (-14, -70 + dy), (-8 + p["flail"] * 0.5, -58 + dy), sleeve_far,
             shade(cloth, 0.7), skin)
    else:
        _arm(ctx, (-10 + lean, -84 + dy), (-15, -70 + dy), (-4 + p["arm"], -60 + dy), sleeve_far,
             shade(cloth, 0.7), skin)
    _robe(ctx, cloth, belt, trim, lean, dy, sway=p["arm"] * 0.3)
    # đầu và cổ
    hc = (lean * 0.7 - 1, -100 + dy)
    _poly(ctx, [(hc[0] - 4, hc[1] + 8), (hc[0] + 4, hc[1] + 8), (hc[0] + 5, hc[1] + 14), (hc[0] - 5, hc[1] + 14)],
          shade(skin, 0.80), outline=False)
    ctx.save()
    ctx.translate(hc[0], hc[1])
    _head(ctx, kit, expr, mouth, 1.0)
    ctx.restore()
    # tay gần
    if p["shout"]:
        _arm(ctx, (8 + lean, -84 + dy), (18, -98 + dy), (26 + p["flail"], -112 + dy), cloth, trim, skin)
    else:
        _arm(ctx, (8 + lean, -84 + dy), (16, -70 + dy), (6 + p["arm"], -60 + dy), cloth, trim, skin)
    ctx.restore()


def _draw_bust(ctx, kit, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    belt = hex2rgb(BELT_HEX)
    # thân áo (gốc ở giữa ngực)
    _poly(ctx, [(-34, -16), (34, -16), (46, 70), (-46, 70)], cloth)
    _poly(ctx, [(6, -16), (34, -16), (46, 70), (12, 70)], shade(cloth, LIGHT_SHADE), outline=False)
    _poly(ctx, [(-30, -14), (-22, -14), (-34, 60), (-40, 60)], mix(cloth, (1, 0.95, 0.85), 0.22), outline=False)
    _ell(ctx, 0, 22, 40, 34, shade(cloth, 1.05), lw=2.2)                # bụng phệ
    _ell(ctx, 6, 40, 30, 8, shade(cloth, 0.7), outline=False)           # bóng dưới bụng
    _seg(ctx, (-40, 18), (40, 18), 6, belt)
    _seg(ctx, (14, 20), (17, 36), 2, trim, outline=False)
    _poly(ctx, [(-5, -16), (5, -16), (0, -2)], trim, lw=1.2)           # cổ áo
    _poly(ctx, [(-7, -24), (7, -24), (7, -10), (-7, -10)], shade(skin, 0.80), outline=False)  # cổ
    # tay chắp trước bụng
    _seg(ctx, (-34, -6), (-38, 26), 14, shade(cloth, 0.78))
    _seg(ctx, (34, -6), (36, 26), 14, cloth)
    _seg(ctx, (-38, 26), (-4, 36), 14, shade(cloth, 0.78))
    _seg(ctx, (36, 26), (4, 36), 14, cloth)
    _circle(ctx, 0, 36, 6.5, trim)
    _circle(ctx, 0, 36, 4.0, skin, lw=1.0)
    # đầu, phóng to 2.7 lần đơn vị cơ bản
    ctx.save()
    ctx.translate(0, -42)
    _head(ctx, kit, expr, mouth, 2.7)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    kit = kit or {}
    ph = ph % 1.0
    if view == "bust":
        _draw_bust(ctx, kit, expr, mouth)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth)
