# -*- coding: utf-8 -*-
"""NV157 - Lý Khánh, Thượng thư theo quân (nhà Minh, năm 1427).

Quan văn phương Bắc: áo dài thẫm, mũ cánh chuồn viền vàng, bổ tử #641E16
có viền vàng dày, râu dê dưới cằm. Không vũ khí. Nguồn sáng từ trên-trái.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV157", "ten": "Lý Khánh", "height": 1.0}

TAU = math.tau
CHAR_COL = hex2rgb("#641E16")      # bổ tử, thắt lưng
INK = (0.10, 0.07, 0.05)
BEARD = (0.20, 0.15, 0.12)
BOOT = (0.12, 0.08, 0.06)
LIGHT_TINT = (1.0, 0.93, 0.74)     # màu ánh sáng chính (buổi sớm, nắng vàng)
RIM_TINT = (0.95, 0.75, 0.45)      # ánh viền từ phía sau bên phải

# (lệch viền ngoài, lệch viền trong, độ dày chân mày)
BROW = {
    "neutral": (0.0, 0.0, 2.4), "angry": (-0.12, 0.34, 3.4), "determined": (0.0, 0.14, 3.0),
    "sad": (0.28, -0.22, 2.4), "shout": (-0.22, -0.20, 2.6), "smile": (-0.06, -0.10, 2.2),
    "fear": (-0.30, -0.28, 2.4),
}
OPEN = {"neutral": 1.0, "angry": 0.55, "determined": 0.5, "sad": 0.8,
        "shout": 1.5, "smile": 0.25, "fear": 1.6}
# Khẩu hình tiếng Việt: (rộng, cao) theo đơn vị R; nguyên âm tách rõ nhau
VISEME = {"X": (0.26, 0.0), "A": (0.46, 0.75), "E": (0.58, 0.28), "I": (0.62, 0.10),
          "O": (0.30, 0.62), "U": (0.20, 0.40), "F": (0.40, 0.16)}
CORNER = {"neutral": (1.0, 0.0), "smile": (1.25, 0.12), "sad": (1.0, -0.12),
          "angry": (0.85, -0.06), "determined": (0.95, 0.0), "shout": (1.1, 0.0),
          "fear": (0.8, 0.0)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _P(cx, cy, R):
    return lambda u, v: (cx + u * R, cy + v * R)


def _lit(rgb, t):
    """t: -1 (bóng sâu) .. 0 (trung tính) .. +1 (sáng nhất); ánh sáng ấm."""
    if t >= 0:
        return mix(rgb, LIGHT_TINT, 0.38 * t)
    return shade(rgb, 1.0 + 0.55 * t)


def _robe(ctx, pts, cloth, lit_pts, lw=1.6):
    """Áo dài: nền bóng tối, mảng sáng trên-trái, ánh viền phải, nếp gấp."""
    _poly(ctx, pts, _lit(cloth, -0.7), lw=lw)
    _poly(ctx, lit_pts, _lit(cloth, 0.35), outline=False)
    _seg(ctx, lit_pts[0], lit_pts[1], 2.2, _lit(cloth, 0.9), outline=False)
    # ánh viền phía phải (rim)
    _seg(ctx, pts[1], pts[2], 2.0, mix(cloth, RIM_TINT, 0.35), outline=False)


def _hat(ctx, cx, cy, R, cloth, trim):
    P = _P(cx, cy, R)
    hat = mix(shade(cloth, 0.42), (0.08, 0.06, 0.06), 0.4)
    near = mix(hat, LIGHT_TINT, 0.22)
    # cánh chuồn nhỏ hơn, không che mặt
    _poly(ctx, [P(-0.70, -0.92), P(-1.65, -1.22), P(-1.55, -0.70), P(-0.66, -0.62)], hat, lw=1.5)
    _poly(ctx, [P(0.52, -0.96), P(1.42, -1.22), P(1.30, -0.78), P(0.60, -0.62)], near, lw=1.4)
    # thân mũ: hẹp hơn đầu một chút, đỉnh phẳng
    _poly(ctx, [P(-0.74, -0.40), P(0.80, -0.44), P(0.72, -1.14), P(-0.70, -1.18)], hat, lw=1.6)
    _seg(ctx, P(-0.70, -1.02), P(0.74, -1.06), max(1.2, R * 0.06), _lit(hat, 0.8), outline=False)
    _seg(ctx, P(-0.76, -0.22), P(0.82, -0.26), max(2.0, R * 0.16), trim, outline=False)


def _face(ctx, cx, cy, R, skin, expr, mouth):
    P = _P(cx, cy, R)
    lw = max(1.5, R * 0.08)
    skin_lit = _lit(skin, 0.45)
    skin_sh = _lit(skin, -0.6)
    _circle(ctx, *P(-0.30, 0.12), 0.20 * R, skin_sh, lw=1.2)           # tai
    _circle(ctx, cx, cy, R, skin_sh, lw=2.0)                           # nền tối
    _circle(ctx, cx - 0.10 * R, cy - 0.10 * R, 0.88 * R, skin_lit, outline=False)  # mảng sáng
    _poly(ctx, [P(-0.55, 0.60), P(0.65, 0.60), P(0.40, 0.70), P(-0.45, 0.70)],
          skin_sh, outline=False)                                      # bóng cằm
    # râu dê: sẫm, có sợi sáng để đọc được là râu
    _poly(ctx, [P(0.16, 0.66), P(0.62, 0.64), P(0.52, 1.02), P(0.36, 1.14), P(0.18, 0.98)],
          BEARD, lw=1.3)
    for k in range(3):
        u = 0.27 + k * 0.11
        _seg(ctx, P(u, 0.80), P(u + 0.02, 1.00 - k * 0.04), max(1.0, R * 0.035),
             _lit(BEARD, 0.9), outline=False)
    out, inn, thick = BROW.get(expr, BROW["neutral"])
    for ex in (0.16, 0.46):
        _seg(ctx, P(ex - 0.14, -0.34 + out), P(ex + 0.14, -0.34 + inn),
             max(2.2, R * 0.13 * thick / 2), INK, outline=False)
    for ex in (0.16, 0.46):
        px, py = P(ex, -0.10)
        if expr == "smile":
            ctx.new_path(); ctx.arc(px, py + R * 0.02, R * 0.22, math.pi * 1.1, math.pi * 1.9)
            ctx.set_line_width(lw * 1.4); _c(ctx, INK); ctx.stroke()
        else:
            o = OPEN.get(expr, 1.0)
            ctx.save(); ctx.translate(px, py); ctx.scale(R * 0.22, max(R * 0.12, R * 0.11 * o))
            ctx.new_path(); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
            _c(ctx, INK); ctx.fill()
            if o >= 0.9:
                _circle(ctx, px - 0.06 * R, py - 0.06 * R, 0.06 * R, (1, 1, 1), outline=False)
            if expr in ("angry", "determined", "sad"):
                lid = 0.12 if expr != "sad" else -0.06
                _seg(ctx, P(ex - 0.17, -0.20 + lid * 0.5), P(ex + 0.17, -0.20 - lid * 0.2),
                     max(1.8, R * 0.10), skin_sh, outline=False)
    # mũi: sống sáng-tối, cánh mũi tối
    _seg(ctx, P(0.38, -0.08), P(0.45, 0.14), max(1.5, R * 0.07), skin_sh, outline=False)
    _seg(ctx, P(0.45, 0.14), P(0.31, 0.18), max(1.4, R * 0.06), skin_sh, outline=False)
    _circle(ctx, *P(0.36, 0.16), 0.05 * R, _lit(skin, -0.9), outline=False)
    # ria mép
    ctx.new_path(); ctx.move_to(*P(0.22, 0.28))
    ctx.curve_to(*P(0.30, 0.22), *P(0.36, 0.24), *P(0.44, 0.28))
    ctx.set_line_width(max(1.7, R * 0.085)); _c(ctx, INK); ctx.stroke()
    _mouth(ctx, P(0.33, 0.42), R, mouth, expr, lw)


def _mouth(ctx, mpos, R, mouth, expr, lw):
    mx, my = mpos
    w, h = VISEME.get(mouth, VISEME["X"])
    cw, s = CORNER.get(expr, CORNER["neutral"])
    w *= cw
    if expr == "shout":
        h = max(h, 0.5)
    if expr == "fear":
        h = max(h, 0.38)
    if h < 0.03:   # môi khép: khóe miệng nhếch theo biểu cảm
        ends = my - s * R * 1.2
        ctrl = my + s * R * 2.8
        ctx.new_path(); ctx.move_to(mx - w * R / 2, ends)
        ctx.curve_to(mx - w * R / 4, ctrl, mx + w * R / 4, ctrl, mx + w * R / 2, ends)
        ctx.set_line_width(max(2.0, lw)); _c(ctx, INK); ctx.stroke()
        return
    ctx.save(); ctx.translate(mx, my); ctx.scale(w * R / 2, h * R / 2)
    ctx.new_path(); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, (0.42, 0.13, 0.10)); ctx.fill_preserve()     # khoang miệng đỏ sáng hơn
    ctx.set_line_width(max(2.0, lw * 0.9)); _c(ctx, INK); ctx.stroke()
    if mouth == "F":   # răng trên chạm môi dưới
        ctx.rectangle(mx - w * R * 0.38, my - h * R / 2, w * R * 0.76, h * R * 0.34)
        _c(ctx, (0.97, 0.95, 0.88)); ctx.fill()
    elif h > 0.3:      # lưỡi trong miệng mở
        _circle(ctx, mx, my + h * R * 0.25, w * R * 0.26, (0.80, 0.42, 0.36), outline=False)


def _arm_draw(ctx, sh, e, h, cloth, trim, skin, w_up=13.0, w_lo=11.0):
    _seg(ctx, sh, e, w_up, cloth)
    _seg(ctx, e, h, w_lo, cloth)
    _seg(ctx, mix(e, h, 0.80), mix(e, h, 0.92), w_lo + 1.0, trim, outline=False)  # cửa tay
    _circle(ctx, h[0], h[1], 3.8, skin, lw=1.2)


def _shadow(ctx, cx, cy, rx):
    """bóng đổ dưới chân lệch về phía sau (ngược nguồn sáng)."""
    ctx.save(); ctx.translate(cx + 6, cy); ctx.scale(1.0, 0.14)
    ctx.new_path(); ctx.arc(0, 0, rx, 0, TAU); ctx.restore()
    _c(ctx, (0.05, 0.03, 0.02), 0.40); ctx.fill()


def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    pants = _lit(cloth, -0.3)
    p = pose(anim, ph, "wave")
    s = math.sin(TAU * ph)
    if anim in ("wave", "idle"):   # tay phải khoanh trước bụng, tay trái giơ nhẹ
        p["armB"] = (-12 + 4 * s, 40)
        p["armF"] = (28 + 6 * s, 55)
    _shadow(ctx, 0, 0, 44)

    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 15)

    def leg(lg, col):
        k = _pt(hip, lg[0], 26)
        f = _pt(k, lg[0] - lg[1], 25)
        _seg(ctx, hip, k, 10, col)
        _seg(ctx, k, f, 9, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 3), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              BOOT, lw=1.0)

    def arm_pts(a):
        e = _pt(sh, a[0], 16)
        return e, _pt(e, a[0] + a[1], 16)

    # tay xa và chân sau (sau áo)
    eB, hB = arm_pts(p["armB"])
    _arm_draw(ctx, sh, eB, hB, _lit(cloth, -0.6), trim, skin)
    leg(p["legB"], _lit(pants, -0.5))

    # cổ
    _poly(ctx, [(sh[0] - 4, sh[1] - 4), (sh[0] + 4, sh[1] - 4), (sh[0] + 4, sh[1] + 2), (sh[0] - 4, sh[1] + 2)],
          _lit(skin, -0.4), lw=1.2)

    # áo dài: ngắn hơn để lộ quần và giày
    robe = [(sh[0] - 12 * n[0], sh[1] - 12 * n[1]), (sh[0] + 12 * n[0], sh[1] + 12 * n[1]),
            (hip[0] + 24, -22), (hip[0] - 24, -22)]
    lit = [robe[0], mix(robe[0], robe[1], 0.5), mix(robe[3], robe[2], 0.30), robe[3]]
    _robe(ctx, robe, cloth, lit)
    _seg(ctx, (hip[0], -36), (hip[0] - 1, -22), 1.3, _lit(cloth, -0.9), outline=False)
    _seg(ctx, (hip[0] - 14, -26), (hip[0] - 20, -22), 1.1, _lit(cloth, -0.9), outline=False)

    # quần lộ dưới gấu áo
    leg(p["legF"], pants)

    # cổ áo chữ V viền vàng
    mid = mix(sh, hip, 0.25)
    _seg(ctx, (sh[0] - 10 * n[0], sh[1] - 10 * n[1]), mid, 3.0, trim, outline=False)
    _seg(ctx, (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), mid, 3.0, trim, outline=False)
    # bổ tử: nền #641E16, viền vàng dày, điểm thêu ở giữa
    bc = mix(sh, hip, 0.55)
    _poly(ctx, [(bc[0] - 9, bc[1] - 9), (bc[0] + 9, bc[1] - 9), (bc[0] + 9, bc[1] + 9), (bc[0] - 9, bc[1] + 9)],
          CHAR_COL, lw=0)
    ctx.set_line_width(2.6); _c(ctx, trim)
    ctx.rectangle(bc[0] - 9, bc[1] - 9, 18, 18); ctx.stroke()
    _circle(ctx, bc[0], bc[1], 3.0, trim, outline=False)
    # thắt lưng
    _seg(ctx, (hip[0] - 15, -44), (hip[0] + 15, -44), 4.0, CHAR_COL, outline=False)
    _circle(ctx, hip[0] + 6, -44, 2.0, trim, lw=0.8)

    # tay gần
    eF, hF = arm_pts(p["armF"])
    _arm_draw(ctx, sh, eF, hF, cloth, trim, skin)
    # đầu, mặt, mũ
    _face(ctx, head[0], head[1], 12.0, skin, expr, mouth)
    if kit.get("mu", "han_cap") != "none":
        _hat(ctx, head[0], head[1], 12.0, cloth, trim)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    dy = 1.0 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, dy)
    _poly(ctx, [(-8, -24), (8, -24), (9, -10), (-9, -10)], _lit(skin, -0.4), lw=1.2)
    _poly(ctx, [(-9, -12), (9, -12), (9, -8), (-9, -8)], _lit(skin, -0.8), outline=False)
    robe = [(-46, 14), (-44, -4), (-30, -12), (-12, -15), (12, -15), (30, -12), (44, -4), (46, 14)]
    lit = [(-46, 14), (-44, -4), (-30, -12), (-12, -15), (-4, -15), (-4, 14)]
    _robe(ctx, robe, cloth, lit, lw=1.6)
    for x in (-22, 18):
        _seg(ctx, (x, -6), (x + (2 if x > 0 else -2), 14), 1.3, _lit(cloth, -0.9), outline=False)
    _seg(ctx, (-15, -15), (0, -3), 3.4, trim, outline=False)
    _seg(ctx, (15, -15), (0, -3), 3.4, trim, outline=False)
    _poly(ctx, [(-9, 0), (9, 0), (9, 15), (-9, 15)], CHAR_COL, lw=0)
    ctx.set_line_width(2.0); _c(ctx, trim); ctx.rectangle(-9, 0, 18, 15); ctx.stroke()
    _circle(ctx, 0, 7.5, 2.8, trim, outline=False)
    _poly(ctx, [(-46, 6), (-32, -2), (-27, 26), (-42, 30)], _lit(cloth, -0.7), lw=1.5)
    _poly(ctx, [(46, 6), (32, -2), (27, 26), (42, 30)], _lit(cloth, 0.2), lw=1.5)
    _seg(ctx, (-42, 27), (-27, 23), 3.8, trim, outline=False)
    _seg(ctx, (42, 27), (27, 23), 3.8, trim, outline=False)
    hx, hy, R = 0, -40, 22
    _face(ctx, hx, hy, R, skin, expr, mouth)
    if kit.get("mu", "han_cap") != "none":
        _hat(ctx, hx, hy, R, cloth, trim)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Lý Khánh.
    view="full": toàn thân, gốc tại điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F
    """
    kit = kit or {}
    if expr not in BROW:
        expr = "neutral"
    if mouth not in VISEME:
        mouth = "X"
    ph = ph % 1.0
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
