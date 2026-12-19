# -*- coding: utf-8 -*-
"""NV111 - Hốt Tất Liệt (Hoàng đế Nguyên, 1282-1284): béo, long bào vàng viền lông chồn, mũ Nguyên đế.
Nguồn sáng chính: trước-trên (bên phải). Tô phẳng + mảng tối cắt theo clip (nhanh, không gradient)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, OUTLINE

META = {"id": "NV111", "ten": "Hốt Tất Liệt", "height": 1.0}
TAU = math.tau
GOLD = hex2rgb("#D4AC0D")
FUR = (0.33, 0.24, 0.17)
FUR_L = (0.55, 0.43, 0.31)
HAIR = (0.28, 0.26, 0.25)
INK = (0.05, 0.03, 0.02)
SHD = (0.25, 0.10, 0.03)
HIL = (1.0, 0.96, 0.72)


def _sh(c, k):
    return tuple(max(0.0, min(1.0, v * k)) for v in c)


def _rgb(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _ff(ctx, c, lw=1.5):
    _rgb(ctx, c); ctx.fill_preserve(); ctx.set_line_width(lw); _rgb(ctx, OUTLINE); ctx.stroke()


def _ell(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(bob=0.0, lean=0.0, fx=(6, -6), lift=(0, 0), armF=(18, 40), armB=(25, 35), rot=0.0, sway=0.0, hem=0.0)
    if anim == "idle":
        p["bob"] = 0.7 * s; p["armF"] = (20 + 3 * s, 50); p["armB"] = (22, 40)
    elif anim in ("walk", "run"):
        a = 10 if anim == "walk" else 15
        p["fx"] = (a * s, -a * s)
        p["lift"] = (max(0, -math.cos(TAU * ph)) * (4 if anim == "walk" else 8),
                     max(0, math.cos(TAU * ph)) * (4 if anim == "walk" else 8))
        p["bob"] = (1.8 if anim == "walk" else 3.2) * abs(s)
        p["sway"] = (2.0 if anim == "walk" else 3.0) * s
        p["hem"] = (4 if anim == "walk" else 7) * s
        p["lean"] = 2 if anim == "walk" else 7
        w = (16 if anim == "walk" else 30) * s
        p["armF"] = (15 - w, 30 if anim == "walk" else 60); p["armB"] = (20 + w, 30 if anim == "walk" else 60)
    elif anim == "attack":          # ra lệnh: vung tay chỉ về phía trước
        k = math.sin(math.pi * min(1.0, ph / 0.5)) if ph < 0.5 else 0.6 + 0.1 * math.sin(TAU * ph * 2)
        p["lean"] = 3 + 6 * k; p["fx"] = (9, -5)
        p["armF"] = (30 + 60 * k, 30 - 25 * k); p["armB"] = (30, 60)
    elif anim in ("die", "dead"):
        k = 1.0 if anim == "dead" else min(1.0, ph * 1.25) ** 1.6
        p["rot"] = -90 * k; p["armF"] = (20 + 100 * k, 30); p["armB"] = (30 + 60 * k, 20)
        p["fx"] = (6 + 6 * k, -4)
    return p


# (nghiêng mày, nâng mày, độ mở mắt, khóe miệng)
EXPR = {"neutral": (0, 0, 1.0, 0), "angry": (2.6, -0.6, 0.8, -1), "determined": (1.5, -0.2, 0.85, -0.3),
        "sad": (-2.4, 0.6, 0.7, -1.2), "shout": (3.0, -0.4, 1.1, 0), "smile": (-0.4, 0.4, 0.5, 1.3),
        "fear": (-2.6, 1.8, 1.4, -1)}
MOUTH = {"A": (3.6, 4.2), "E": (4.4, 2.4), "I": (4.6, 1.4), "O": (2.8, 3.6), "U": (1.8, 2.2), "F": (3.6, 1.2)}


def _head(ctx, kit, hx, hy, expr, mouth, dead=False):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    # tóc gáy + bím Mông Cổ
    _poly(ctx, [(hx - 11, hy - 7), (hx - 3, hy - 7), (hx - 6, hy + 4), (hx - 12, hy + 2)], HAIR, lw=1.2)
    ctx.new_path(); ctx.move_to(hx - 10, hy); ctx.curve_to(hx - 16, hy + 6, hx - 13, hy + 12, hx - 10, hy + 15)
    ctx.set_line_width(4.5); _rgb(ctx, OUTLINE); ctx.stroke_preserve(); ctx.set_line_width(3); _rgb(ctx, HAIR); ctx.stroke()
    # mặt tròn + má xệ
    ctx.new_path(); ctx.arc(hx + 1, hy, 11.5, 0, TAU); _ff(ctx, skin, 1.8)
    ctx.new_path(); _ell(ctx, hx + 4, hy + 6, 9.5, 6.5); _ff(ctx, skin, 1.8)
    ctx.new_path(); ctx.arc(hx + 1, hy, 10.6, 0, TAU); _rgb(ctx, skin); ctx.fill()
    # mặt tối phía sau (ánh sáng từ trước-trên)
    ctx.save(); ctx.arc(hx + 1, hy, 11.2, 0, TAU); ctx.new_sub_path(); _ell(ctx, hx + 4, hy + 6, 9.2, 6.2); ctx.clip()
    _rgb(ctx, SHD, 0.32); _ell(ctx, hx - 9, hy + 3, 8, 15); ctx.fill()
    _rgb(ctx, SHD, 0.25); ctx.rectangle(hx - 14, hy - 14, 30, 6); ctx.fill()
    _rgb(ctx, HIL, 0.30); _ell(ctx, hx + 7, hy - 4, 3.5, 2.2); ctx.fill()
    ctx.restore()
    # tai: không viền đậm để không bị đọc thành mắt
    ctx.new_path(); _ell(ctx, hx - 5, hy + 1, 2.2, 3.0); _rgb(ctx, _sh(skin, 0.78)); ctx.fill()
    ctx.new_path(); ctx.arc(hx - 5, hy + 1, 1.2, 1.2, 4.6); ctx.set_line_width(0.7); _rgb(ctx, _sh(skin, 0.5)); ctx.stroke()
    tilt, lift, eh, curve = EXPR.get(expr, EXPR["neutral"])
    for ex, sc in ((hx + 4.5, 1.0), (hx + 10.2, 0.72)):
        ey = hy - 1.5
        bw = 3.2 * sc
        # lông mày dày, nghiêng: dương = cau (đầu trong thấp)
        _seg(ctx, (ex - bw, ey - 4.8 - lift - tilt * 0.3), (ex + bw, ey - 4.8 - lift + tilt * 0.6),
             2.4 * sc + 0.4, HAIR, outline=False)
        if dead or eh < 0.2:
            _seg(ctx, (ex - 2.2 * sc, ey + 0.4), (ex + 2.2 * sc, ey + 0.4), 1.1, INK, outline=False)
        elif expr == "smile":
            ctx.new_path(); ctx.arc(ex, ey + 1.2, 2.2 * sc, math.pi * 1.15, math.pi * 1.85)
            ctx.set_line_width(1.4); _rgb(ctx, INK); ctx.stroke()
        else:
            ry = 1.7 * eh * sc
            ctx.new_path(); _ell(ctx, ex, ey, 2.4 * sc, ry); _rgb(ctx, (0.97, 0.94, 0.86)); ctx.fill()
            _circle(ctx, ex + 0.6 * sc, ey + 0.1, min(1.4, ry) * sc, INK, outline=False)
            _circle(ctx, ex + 1.0 * sc, ey - 0.4, 0.4, (1, 1, 1), outline=False)
            ctx.new_path(); ctx.move_to(ex - 2.7 * sc, ey + 0.2); ctx.curve_to(ex - 1, ey - ry - 0.6, ex + 1, ey - ry - 0.6, ex + 2.7 * sc, ey - 0.3)
            ctx.set_line_width(1.4); _rgb(ctx, INK); ctx.stroke()
    # nếp má, mũi
    ctx.new_path(); ctx.move_to(hx + 7.5, hy + 2); ctx.curve_to(hx + 5.5, hy + 5, hx + 6, hy + 8, hx + 7.5, hy + 10)
    ctx.set_line_width(0.9); _rgb(ctx, _sh(skin, 0.6)); ctx.stroke()
    _poly(ctx, [(hx + 10.5, hy - 2), (hx + 14.5, hy + 3.4), (hx + 10.5, hy + 4.4)], skin, lw=1.1)
    # miệng (to, đặt thấp dưới ria)
    mx, my = hx + 9.5, hy + 8.6
    m = "A" if (mouth == "X" and expr == "shout") else mouth
    jaw = 0.0
    if m in MOUTH and not dead:
        w, h = MOUTH[m]
        if expr == "shout":
            w, h = w * 1.15, h * 1.25
        jaw = h * 0.5
        cy = my + h * 0.45
        ctx.new_path(); _ell(ctx, mx, cy, w, h); _ff(ctx, (0.32, 0.06, 0.06), 1.1)
        ctx.save(); _ell(ctx, mx, cy, w, h); ctx.clip()
        if h > 2.0:
            _rgb(ctx, (0.85, 0.38, 0.35)); _ell(ctx, mx, cy + h * 0.8, w * 0.7, h * 0.45); ctx.fill()
        if m in ("E", "I", "F", "A"):
            _rgb(ctx, (0.97, 0.95, 0.88)); ctx.rectangle(mx - w, cy - h, 2 * w, h * 0.5 + 0.4); ctx.fill()
        ctx.restore()
        if m == "F":
            _seg(ctx, (mx - 3.2, my + 1.8), (mx + 3.2, my + 1.6), 1.6, _sh(skin, 0.72), outline=False)
        if m in ("O", "U"):
            ctx.new_path(); _ell(ctx, mx, cy, w + 0.8, h + 0.7); ctx.set_line_width(1.1); _rgb(ctx, _sh(skin, 0.6)); ctx.stroke()
    else:
        c = 1.6 * curve
        ctx.new_path(); ctx.move_to(mx - 3.6, my + 1 - c * 0.5); ctx.curve_to(mx - 1, my + 1 + c, mx + 1, my + 1 + c, mx + 3.6, my + 1 - c * 0.6)
        ctx.set_line_width(1.5); _rgb(ctx, INK); ctx.stroke()
    # ria rủ hai bên khóe (không che miệng) + chòm râu cằm theo hàm
    for d in (-1, 1):
        ctx.new_path(); ctx.move_to(mx + d * 0.6, my - 2.2)
        ctx.curve_to(mx + d * 3.6, my - 2.8, mx + d * 5.2, my - 1, mx + d * 5.6, my + 3 + jaw * 0.5)
        ctx.set_line_width(1.6); _rgb(ctx, HAIR); ctx.stroke()
    _poly(ctx, [(mx - 2.4, my + 5 + jaw), (mx + 2.4, my + 5 + jaw), (mx + 1, my + 11.5 + jaw), (mx - 1, my + 10.5 + jaw)],
          (0.42, 0.40, 0.38), lw=0.8)
    # mũ Nguyên đế: chóp vàng, vành lông chồn dày, ngọc đỏ
    ctx.new_path(); ctx.arc(hx, hy - 8, 10.5, math.pi, TAU); ctx.close_path(); _ff(ctx, GOLD, 1.6)
    ctx.save(); ctx.arc(hx, hy - 8, 10.3, math.pi, TAU); ctx.clip()
    _rgb(ctx, SHD, 0.35); ctx.rectangle(hx - 12, hy - 20, 7, 13); ctx.fill(); ctx.restore()
    _seg(ctx, (hx + 4, hy - 16.5), (hx + 7, hy - 10.5), 1.5, HIL, outline=False)
    _seg(ctx, (hx, hy - 18.5), (hx, hy - 9), 1.2, trim, outline=False)
    ctx.new_path(); _ell(ctx, hx + 0.5, hy - 7.5, 15.5, 4.0); _ff(ctx, FUR, 1.6)
    _rgb(ctx, FUR_L); _ell(ctx, hx + 4, hy - 9, 9, 1.3); ctx.fill()
    _circle(ctx, hx, hy - 20.5, 2.6, (0.78, 0.10, 0.10), lw=1.1)
    _circle(ctx, hx + 0.8, hy - 21.3, 0.8, (1, 0.8, 0.8), outline=False)


def _arm(ctx, sh, a, col, skin, gesture=False):
    e = _pt(sh, a[0], 13)
    ang = a[0] + a[1]
    h = _pt(e, ang, 10)
    _seg(ctx, sh, e, 12, col); _seg(ctx, e, h, 10, col)
    _seg(ctx, (sh[0] + 2, sh[1]), (e[0] + 2, e[1]), 2.5, _sh(col, 1.25), outline=False)
    c1, c2 = _pt(e, ang, 8.5), _pt(e, ang, 12)          # cổ tay lông chồn hẹp
    _seg(ctx, c1, c2, 8, FUR)
    hand = _pt(e, ang, 15)
    _circle(ctx, hand[0], hand[1], 3.4, skin, lw=1.1)
    if gesture:
        _seg(ctx, hand, _pt(hand, ang, 6), 2.0, skin)
    _circle(ctx, hand[0] - 0.8, hand[1] + 1.0, 0.9, GOLD, outline=False)


def _upper(ctx, kit, p, expr, mouth, dead=False, gesture=False):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    inner = hex2rgb(kit.get("mau_ao", "#4E342E"))
    robe = GOLD
    hem = p.get("hem", 0.0)
    _arm(ctx, (-8, -62), p["armB"], _sh(robe, 0.68), _sh(skin, 0.8))
    ctx.new_path(); ctx.move_to(-17, -66)
    ctx.curve_to(-6, -69, 10, -69, 16, -65)
    ctx.curve_to(27, -56, 30, -40, 25, -24)
    ctx.line_to(26 + hem, -6); ctx.line_to(-25 + hem * 0.5, -6)
    ctx.curve_to(-24, -30, -24, -50, -17, -66); ctx.close_path()
    path = ctx.copy_path()
    _ff(ctx, robe, 2.2)
    ctx.save(); ctx.append_path(path); ctx.clip()
    _rgb(ctx, SHD, 0.34); _ell(ctx, -22, -36, 11, 36); ctx.fill()
    _rgb(ctx, SHD, 0.22); ctx.rectangle(-30, -22, 70, 18); ctx.fill()
    _rgb(ctx, HIL, 0.45); _ell(ctx, 24, -46, 3.5, 14); ctx.fill()
    ctx.restore()
    ctx.set_line_width(1.1); _rgb(ctx, _sh(robe, 0.62))
    for cx, cy, r in ((12, -50, 4.5), (-6, -28, 4), (14, -17, 3.5), (-12, -50, 3.5)):
        ctx.new_path(); ctx.arc(cx, cy, r, 0.3, 5.2); ctx.stroke()
    ctx.new_path(); ctx.move_to(-23, -38); ctx.curve_to(0, -34, 18, -34, 28, -38)
    ctx.set_line_width(6); _rgb(ctx, OUTLINE); ctx.stroke_preserve(); ctx.set_line_width(4); _rgb(ctx, inner); ctx.stroke()
    for x in (-12, 2, 16):
        _circle(ctx, x, -35.5, 1.6, trim, outline=False)
    _poly(ctx, [(-18, -67), (16, -66), (20, -60), (6, -56), (-2, -58), (-18, -60)], FUR, lw=1.6)
    _poly(ctx, [(6, -58), (11, -58), (19, -38), (14, -38)], FUR, lw=1.4)
    _poly(ctx, [(-26 + hem * 0.5, -11), (27 + hem, -11), (27 + hem, -5), (-26 + hem * 0.5, -5)], FUR, lw=1.6)
    _seg(ctx, (-12, -64), (14, -63), 1.5, FUR_L, outline=False)
    _arm(ctx, (9, -62), p["armF"], robe, skin, gesture)
    _poly(ctx, [(0, -71), (10, -71), (11, -64), (-1, -64)], _sh(skin, 0.8), lw=1.2)
    _rgb(ctx, (0, 0, 0), 0.25); _ell(ctx, 7, -65, 9, 2.6); ctx.fill()
    _head(ctx, kit, 5, -82, expr, mouth, dead)


def _boot(ctx, x, lift, col):
    y = -lift
    _seg(ctx, (x, y - 10), (x, y - 3), 7, col)
    _poly(ctx, [(x - 4, y - 5), (x + 7, y - 5), (x + 10, y - 1), (x + 9, y + 0.5), (x - 4, y + 0.5)], _sh(col, 0.8), lw=1.2)


def _ground_shadow(ctx, cx, w, a=0.30):
    _rgb(ctx, (0, 0, 0), a * 0.6); _ell(ctx, cx, 0, w, w * 0.16); ctx.fill()
    _rgb(ctx, (0, 0, 0), a * 0.6); _ell(ctx, cx + 3, 0, w * 0.6, w * 0.10); ctx.fill()


def _throne(ctx):
    red = (0.55, 0.10, 0.08)
    ctx.new_path(); ctx.move_to(-62, 75); ctx.line_to(-62, -70); ctx.curve_to(-55, -100, -25, -112, 0, -112)
    ctx.curve_to(25, -112, 55, -100, 62, -70); ctx.line_to(62, 75); ctx.close_path()
    path = ctx.copy_path()
    _ff(ctx, red, 3)
    ctx.save(); ctx.append_path(path); ctx.clip()
    _rgb(ctx, (0, 0, 0), 0.22); ctx.rectangle(-62, -112, 22, 190); ctx.fill()
    # bóng thân người đổ lên lưng ngai, lệch trái (đèn trước-phải)
    _rgb(ctx, (0, 0, 0), 0.25); ctx.move_to(-62, 75); ctx.line_to(-50, -40); ctx.curve_to(-40, -95, 0, -95, 5, -40)
    ctx.line_to(20, 75); ctx.close_path(); ctx.fill()
    ctx.restore()
    ctx.new_path(); ctx.move_to(-62, -70); ctx.curve_to(-55, -100, -25, -112, 0, -112)
    ctx.curve_to(25, -112, 55, -100, 62, -70)
    ctx.set_line_width(9); _rgb(ctx, OUTLINE); ctx.stroke_preserve(); ctx.set_line_width(6); _rgb(ctx, GOLD); ctx.stroke()
    for x in (-62, 62):
        _circle(ctx, x, -72, 9, GOLD, lw=2)
    _circle(ctx, 0, -110, 7, (0.80, 0.12, 0.10), lw=2)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: 0..1.
       view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X (m, b, p) | A (a, ă, â) | E (e, ê) | I (i, y) | O (o, ô, ơ) | U (u, ư) | F (ph, v)."""
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _throne(ctx)
        s = math.sin(TAU * ph)
        talk = mouth != "X"
        p = _pose("idle", ph)
        p["armF"] = (35 + (12 * s if talk else 0), 45 + (15 * s if talk else 0))
        p["armB"] = (20, 50)
        ctx.save(); ctx.rectangle(-70, -120, 140, 195); ctx.clip()
        ctx.scale(2.3, 2.3); ctx.translate(-4, 52 + 0.4 * s)
        if talk:
            ctx.translate(0, -60); ctx.rotate(math.radians(1.5 * s)); ctx.translate(0, 60)
        _upper(ctx, kit, p, expr, mouth, gesture=talk)
        ctx.restore()
        ctx.restore()
        return
    p = _pose(anim, ph)
    dead = anim == "dead" or (anim == "die" and ph > 0.75)
    k = -p["rot"] / 90.0
    _ground_shadow(ctx, -40 * k, 30 + 30 * k, 0.32)
    if p["rot"]:
        ctx.translate(-14 * k, -25 * k)
        ctx.rotate(math.radians(p["rot"]))
    boots = hex2rgb(kit.get("mau_ao", "#4E342E"))
    _boot(ctx, p["fx"][1] - 8, p["lift"][1], _sh(boots, 0.75))
    ctx.save()
    ctx.translate(p["sway"] * 0.3, -p["bob"])
    ctx.translate(0, -8); ctx.rotate(math.radians(p["lean"] + p["sway"] * 0.6)); ctx.translate(0, 8)
    _upper(ctx, kit, p, "sad" if dead else expr, "X" if dead else mouth, dead, gesture=(anim == "attack"))
    ctx.restore()
    _boot(ctx, p["fx"][0] + 6, p["lift"][0], boots)
    ctx.restore()
