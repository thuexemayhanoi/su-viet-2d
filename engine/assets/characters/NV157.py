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
BEARD = (0.14, 0.11, 0.09)
LIP = (0.50, 0.24, 0.20)
BOOT = (0.24, 0.17, 0.12)
LIGHT_TINT = (1.0, 0.92, 0.72)

# (lệch viền ngoài, lệch viền trong, độ dày chân mày)
BROW = {
    "neutral": (0.0, 0.0, 1.8), "angry": (-0.08, 0.26, 3.0), "determined": (0.0, 0.10, 3.0),
    "sad": (0.18, -0.16, 1.8), "shout": (-0.16, -0.16, 2.2), "smile": (-0.04, -0.08, 1.6),
    "fear": (-0.20, -0.20, 1.8),
}
OPEN = {"neutral": 1.0, "angry": 0.6, "determined": 0.5, "sad": 0.75,
        "shout": 1.4, "smile": 0.25, "fear": 1.5}
# Khẩu hình tiếng Việt: (rộng, cao) theo đơn vị R; nguyên âm tách rõ nhau
VISEME = {"X": (0.24, 0.0), "A": (0.34, 0.56), "E": (0.48, 0.24), "I": (0.50, 0.10),
          "O": (0.24, 0.46), "U": (0.16, 0.30), "F": (0.34, 0.14)}
CORNER = {"neutral": (1.0, 0.0), "smile": (1.25, 0.12), "sad": (1.0, -0.12),
          "angry": (0.85, -0.06), "determined": (0.95, 0.0), "shout": (1.1, 0.0),
          "fear": (0.8, 0.0)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _P(cx, cy, R):
    return lambda u, v: (cx + u * R, cy + v * R)


def _robe(ctx, pts, cloth, lit_pts, lw=1.5):
    """Áo dài: nền tối, vùng sáng trên-trái, bóng cạnh phải đậm."""
    _poly(ctx, pts, shade(cloth, 0.5), lw=lw)
    _poly(ctx, lit_pts, cloth, outline=False)
    _seg(ctx, lit_pts[0], lit_pts[1], 1.8, mix(cloth, LIGHT_TINT, 0.35), outline=False)
    _seg(ctx, pts[1], pts[2], 3.6, shade(cloth, 0.35), outline=False)


def _hat(ctx, cx, cy, R, cloth, trim):
    P = _P(cx, cy, R)
    hat = shade(cloth, 0.55)
    near = mix(hat, (1, 1, 1), 0.16)
    _poly(ctx, [P(-0.75, -0.9), P(-2.0, -1.3), P(-1.9, -0.7), P(-0.7, -0.6)], hat, lw=1.6)
    _poly(ctx, [P(0.5, -0.95), P(1.6, -1.35), P(1.4, -0.8), P(0.6, -0.6)], near, lw=1.4)
    _poly(ctx, [P(-0.84, -0.42), P(0.88, -0.48), P(0.80, -1.24), P(-0.80, -1.28)], hat, lw=1.6)
    _seg(ctx, P(-0.84, -0.20), P(0.88, -0.26), max(2.0, R * 0.16), trim, outline=False)
    # bóng mũ đổ xuống trán
    _poly(ctx, [P(-0.80, -0.42), P(0.88, -0.48), P(0.80, -0.14), P(-0.78, -0.08)],
          shade((0.9, 0.7, 0.55), 0.55), outline=False)


def _face(ctx, cx, cy, R, skin, expr, mouth):
    P = _P(cx, cy, R)
    lw = max(1.4, R * 0.08)
    _circle(ctx, *P(-0.22, 0.10), 0.2 * R, shade(skin, 0.8), outline=False)   # tai
    _circle(ctx, cx, cy, R, shade(skin, 0.68), lw=2.0)                         # nửa tối
    _circle(ctx, cx - 0.1 * R, cy - 0.1 * R, 0.88 * R, skin, outline=False)    # nửa sáng
    _poly(ctx, [P(-0.6, 0.55), P(0.7, 0.55), P(0.4, 0.66), P(-0.5, 0.66)],
          shade(skin, 0.6), outline=False)                                       # bóng cằm
    # râu dê dưới cằm, dày hơn
    _poly(ctx, [P(0.20, 0.70), P(0.62, 0.68), P(0.52, 1.10), P(0.38, 1.22), P(0.20, 1.00)],
          BEARD, lw=1.2)
    out, inn, thick = BROW.get(expr, BROW["neutral"])
    for ex in (0.16, 0.46):
        _seg(ctx, P(ex - 0.13, -0.32 + out), P(ex + 0.13, -0.32 + inn),
             max(1.8, R * 0.10 * thick), INK, outline=False)
    for ex in (0.16, 0.46):
        px, py = P(ex, -0.10)
        if expr == "smile":
            ctx.new_path(); ctx.arc(px, py + R * 0.04, R * 0.18, math.pi * 1.1, math.pi * 1.9)
            ctx.set_line_width(lw * 1.2); _c(ctx, INK); ctx.stroke()
        else:
            o = OPEN.get(expr, 1.0)
            ctx.save(); ctx.translate(px, py); ctx.scale(R * 0.18, max(R * 0.10, R * 0.09 * o))
            ctx.new_path(); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
            _c(ctx, INK); ctx.fill()
            if o >= 0.9:
                _circle(ctx, px - 0.05 * R, py - 0.05 * R, 0.05 * R, (1, 1, 1), outline=False)
            if expr in ("angry", "determined", "sad"):
                lid = 0.10 if expr != "sad" else -0.05
                _seg(ctx, P(ex - 0.16, -0.18 + lid * 0.5), P(ex + 0.16, -0.18 - lid * 0.2),
                     max(1.6, R * 0.08), shade(skin, 0.6), outline=False)
    # mũi: sống sáng-tối, cánh mũi tối
    _seg(ctx, P(0.38, -0.08), P(0.44, 0.14), max(1.4, R * 0.07), shade(skin, 0.5), outline=False)
    _seg(ctx, P(0.44, 0.14), P(0.32, 0.18), max(1.3, R * 0.06), shade(skin, 0.5), outline=False)
    _circle(ctx, *P(0.36, 0.16), 0.05 * R, shade(skin, 0.45), outline=False)
    # ria mép
    ctx.new_path(); ctx.move_to(*P(0.22, 0.28))
    ctx.curve_to(*P(0.30, 0.22), *P(0.36, 0.24), *P(0.44, 0.28))
    ctx.set_line_width(max(1.6, R * 0.08)); _c(ctx, INK); ctx.stroke()
    _mouth(ctx, P(0.33, 0.46), R, mouth, expr, lw)


def _mouth(ctx, mpos, R, mouth, expr, lw):
    mx, my = mpos
    w, h = VISEME.get(mouth, VISEME["X"])
    cw, s = CORNER.get(expr, CORNER["neutral"])
    w *= cw
    if expr == "shout":
        h = max(h, 0.45)
    if expr == "fear":
        h = max(h, 0.32)
    if h < 0.03:   # môi khép: khóe miệng nhếch theo biểu cảm
        ends = my - s * R * 1.2
        ctrl = my + s * R * 2.8
        ctx.new_path(); ctx.move_to(mx - w * R / 2, ends)
        ctx.curve_to(mx - w * R / 4, ctrl, mx + w * R / 4, ctrl, mx + w * R / 2, ends)
        ctx.set_line_width(max(1.8, lw)); _c(ctx, INK); ctx.stroke()
        return
    ctx.save(); ctx.translate(mx, my); ctx.scale(w * R / 2, h * R / 2)
    ctx.new_path(); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, INK); ctx.fill_preserve()
    ctx.set_line_width(max(1.8, lw * 0.9)); _c(ctx, LIP); ctx.stroke()
    if mouth == "F":   # răng trên chạm môi dưới
        ctx.rectangle(mx - w * R * 0.38, my - h * R / 2, w * R * 0.76, h * R * 0.34)
        _c(ctx, (0.95, 0.93, 0.85)); ctx.fill()
    elif h > 0.3:      # lưỡi thấp trong miệng mở
        _circle(ctx, mx, my + h * R * 0.25, w * R * 0.28, (0.62, 0.28, 0.26), outline=False)


def _arm_draw(ctx, sh, e, h, cloth, trim, skin, w_up=11.0, w_lo=9.5):
    _seg(ctx, sh, e, w_up, cloth)
    _seg(ctx, e, h, w_lo, cloth)
    # cửa tay: dải viền mảnh ở đầu tay áo, không che bàn tay
    _seg(ctx, mix(e, h, 0.80), mix(e, h, 0.92), w_lo + 1.0, trim, outline=False)
    _circle(ctx, h[0], h[1], 2.8, skin, lw=1)


def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    pants = shade(cloth, 0.45)
    p = pose(anim, ph, "wave")
    # bóng đổ dưới chân
    ctx.save(); ctx.scale(1.0, 0.14); ctx.new_path(); ctx.arc(0, 0, 42, 0, TAU); ctx.restore()
    _c(ctx, (0.05, 0.03, 0.02), 0.34); ctx.fill()

    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 14)

    def leg(lg):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, pants)
        _seg(ctx, k, f, 8, pants)
        _poly(ctx, [(f[0] - 2, f[1] - 3), (f[0] + 7, f[1] - 2), (f[0] + 7, f[1] + 2), (f[0] - 2, f[1] + 2)],
              BOOT, lw=0.8)

    def arm_pts(a):
        e = _pt(sh, a[0], 15)
        return e, _pt(e, a[0] + a[1], 15)

    eB, hB = arm_pts(p["armB"])
    _arm_draw(ctx, sh, eB, hB, shade(cloth, 0.5), trim, skin)
    leg(p["legB"])
    leg(p["legF"])
    # cổ và bóng đầu đổ xuống
    _poly(ctx, [(sh[0] - 4, sh[1] - 4), (sh[0] + 4, sh[1] - 4), (sh[0] + 4, sh[1] + 2), (sh[0] - 4, sh[1] + 2)],
          shade(skin, 0.7), lw=1.2)
    # áo dài
    robe = [(sh[0] - 11 * n[0], sh[1] - 11 * n[1]), (sh[0] + 11 * n[0], sh[1] + 11 * n[1]),
            (hip[0] + 20, -8), (hip[0] - 20, -8)]
    lit = [robe[0], mix(robe[0], robe[1], 0.5), mix(robe[3], robe[2], 0.40), robe[3]]
    _robe(ctx, robe, cloth, lit)
    # cổ áo chữ V viền vàng
    mid = mix(sh, hip, 0.25)
    _seg(ctx, (sh[0] - 10 * n[0], sh[1] - 10 * n[1]), mid, 2.8, trim, outline=False)
    _seg(ctx, (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), mid, 2.8, trim, outline=False)
    # bổ tử lớn: nền #641E16, viền vàng dày, hoa văn chim thêu đơn giản
    bc = mix(sh, hip, 0.55)
    _poly(ctx, [(bc[0] - 8, bc[1] - 8), (bc[0] + 8, bc[1] - 8), (bc[0] + 8, bc[1] + 8), (bc[0] - 8, bc[1] + 8)],
          CHAR_COL, lw=0)
    ctx.set_line_width(2.0); _c(ctx, trim)
    ctx.rectangle(bc[0] - 8, bc[1] - 8, 16, 16); ctx.stroke()
    _circle(ctx, bc[0], bc[1], 2.6, trim, outline=False)
    _seg(ctx, (bc[0] - 4, bc[1] + 4), (bc[0] + 4, bc[1] + 4), 1.2, trim, outline=False)
    # thắt lưng
    _seg(ctx, (hip[0] - 14, -44), (hip[0] + 14, -44), 3.6, CHAR_COL, outline=False)
    _circle(ctx, hip[0] + 6, -44, 1.8, trim, lw=0.8)
    # tay gần
    eF, hF = arm_pts(p["armF"])
    _arm_draw(ctx, sh, eF, hF, cloth, trim, skin)
    # đầu, mặt, mũ
    _face(ctx, head[0], head[1], 11.0, skin, expr, mouth)
    if kit.get("mu", "han_cap") != "none":
        _hat(ctx, head[0], head[1], 11.0, cloth, trim)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    dy = 1.0 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, dy)
    _poly(ctx, [(-8, -22), (8, -22), (9, -10), (-9, -10)], shade(skin, 0.7), lw=1.2)
    _poly(ctx, [(-9, -10), (9, -10), (9, -6), (-9, -6)], shade(skin, 0.45), outline=False)
    robe = [(-46, 14), (-44, -4), (-30, -12), (-12, -15), (12, -15), (30, -12), (44, -4), (46, 14)]
    lit = [(-46, 14), (-44, -4), (-30, -12), (-12, -15), (-4, -15), (-4, 14)]
    _robe(ctx, robe, cloth, lit, lw=1.5)
    for x in (-22, 18):
        _seg(ctx, (x, -6), (x + (2 if x > 0 else -2), 14), 1.2, shade(cloth, 0.45), outline=False)
    _seg(ctx, (-15, -15), (0, -3), 3.2, trim, outline=False)
    _seg(ctx, (15, -15), (0, -3), 3.2, trim, outline=False)
    _poly(ctx, [(-8, 0), (8, 0), (8, 14), (-8, 14)], CHAR_COL, lw=0)
    ctx.set_line_width(1.8); _c(ctx, trim); ctx.rectangle(-8, 0, 16, 14); ctx.stroke()
    _circle(ctx, 0, 7, 2.6, trim, outline=False)
    _poly(ctx, [(-46, 6), (-32, -2), (-27, 26), (-42, 30)], shade(cloth, 0.6), lw=1.5)
    _poly(ctx, [(46, 6), (32, -2), (27, 26), (42, 30)], cloth, lw=1.5)
    _seg(ctx, (-42, 27), (-27, 23), 3.6, trim, outline=False)
    _seg(ctx, (42, 27), (27, 23), 3.6, trim, outline=False)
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
