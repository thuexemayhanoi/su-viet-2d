# -*- coding: utf-8 -*-
"""NV086 - Tống Thần Tông (trẻ, long bào vàng, mũ cánh chuồn).
Cắt giấy 2D bằng cairo. Nguồn sáng cố định ở trên-trái. Không đọc file, không mạng, không random toàn cục."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV086", "ten": "Tống Thần Tông", "height": 1.0}

ROBE_HEX = "#F4D03F"
TAU = math.tau
DARK = (0.22, 0.07, 0.06)
TEETH = (0.96, 0.94, 0.88)
SHADOW_A = 0.24          # độ đậm mảng tối (nguồn sáng trên-trái, tối bên phải)
LIGHT_RIM = (1.0, 0.96, 0.75)

# Biểu cảm: bin/bout = lệch lông mày trong/ngoài (dương = xuống), eye = độ mở,
# corner = khóe miệng (dương = cười), shout = mở miệng, brow_c = nếp nhăn trán
EXPR = {
    "neutral":    dict(bin=0.00, bout=0.00, eye=1.00, corner=0.00, shout=1.0, brow_c=0.0),
    "angry":      dict(bin=0.30, bout=-0.18, eye=0.70, corner=-0.45, shout=1.0, brow_c=1.0),
    "determined": dict(bin=0.18, bout=-0.06, eye=0.82, corner=-0.10, shout=1.0, brow_c=0.5),
    "sad":        dict(bin=-0.30, bout=0.14, eye=0.70, corner=-0.55, shout=0.8, brow_c=0.0),
    "shout":      dict(bin=-0.12, bout=-0.22, eye=1.25, corner=-0.20, shout=1.8, brow_c=0.4),
    "smile":      dict(bin=-0.06, bout=-0.04, eye=0.45, corner=0.55, shout=1.0, brow_c=0.0),
    "fear":       dict(bin=-0.40, bout=-0.30, eye=1.45, corner=-0.20, shout=1.1, brow_c=0.2),
}

# Khẩu hình tiếng Việt: (rộng, cao, tròn môi) theo r
VISEME = {
    "X": (0.30, 0.00, 0),   # m, b, p ngậm
    "A": (0.30, 0.42, 0),   # a, ă, â
    "E": (0.34, 0.24, 0),   # e, ê
    "I": (0.42, 0.10, 0),   # i, y
    "O": (0.18, 0.22, 1),   # o, ô, ơ
    "U": (0.14, 0.14, 1),   # u, ư
    "F": (0.30, 0.10, 0),   # ph, v (răng trên chạm môi dưới)
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _kit(k):
    cap = hex2rgb(k.get("mau_ao", "#4E342E"))
    trim = hex2rgb(k.get("mau_vien", "#FFC107"))
    skin = hex2rgb(k.get("mau_da", "#D9B38C"))
    return cap, trim, skin


def _shadow(ctx, pts):
    """Mảng tối bên phải (đối diện nguồn sáng)."""
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(0.20, 0.10, 0.0, SHADOW_A)
    ctx.fill()


def _rim(ctx, p, q, w):
    """Viền sáng cạnh phía nguồn sáng."""
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _c(ctx, LIGHT_RIM, 0.55)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


# ---------------------------------------------------------------- khẩu hình
def _mouth(ctx, mx, my, r, mouth, ex):
    w, h, rnd = VISEME.get(mouth, VISEME["X"])
    w *= r
    h *= r * ex["shout"]
    cor = ex["corner"] * r
    if mouth == "X" or h < 0.6:
        # miệng ngậm: đường cong, khóe môi theo biểu cảm
        ctx.move_to(mx - w / 2, my - cor)
        ctx.curve_to(mx - w * 0.2, my + cor * 0.4, mx + w * 0.2, my + cor * 0.4, mx + w / 2, my - cor)
        ctx.set_line_cap(1)
        ctx.set_line_width(max(1.4, 0.10 * r))
        _c(ctx, DARK)
        ctx.stroke()
        return
    if mouth == "F":
        ctx.rectangle(mx - w / 2, my - 0.06 * r, w, 0.05 * r)
        _c(ctx, TEETH); ctx.fill()
    ctx.save()
    ctx.translate(mx, my)
    ctx.scale(max(w, 0.01) / 2, max(h, 0.01) / 2)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, DARK)
    ctx.fill_preserve()
    ctx.set_line_width(max(1.0, 0.06 * r))
    _c(ctx, OUTLINE); ctx.stroke()
    if mouth in ("A", "E", "I") and h > 0.12 * r:
        ctx.rectangle(mx - w * 0.36, my - h * 0.5, w * 0.72, h * 0.24)
        _c(ctx, TEETH, 0.95); ctx.fill()


# ---------------------------------------------------------------- khuôn mặt + mũ
def _face(ctx, hx, hy, r, skin, cap, trim, ex, mouth, ol):
    _circle(ctx, hx, hy, r, skin, lw=ol)
    # tai ở phía sau (trái), bóng tối nhẹ
    _circle(ctx, hx - 0.18 * r, hy + 0.06 * r, 0.26 * r, shade(skin, 0.86), lw=ol * 0.7)
    # mắt hạnh lớn: lòng trắng, đồng tử, mí trên dày
    ex_x, ey, eo = hx + 0.40 * r, hy - 0.12 * r, ex["eye"]
    _poly(ctx, [(ex_x - 0.24 * r, ey), (ex_x, ey - 0.13 * r * eo),
                (ex_x + 0.22 * r, ey - 0.04 * r), (ex_x, ey + 0.10 * r * eo)],
          (0.98, 0.96, 0.92), lw=ol * 0.6)
    _circle(ctx, ex_x + 0.07 * r, ey - 0.01 * r, 0.10 * r * max(eo, 0.5), (0.06, 0.04, 0.03), outline=False)
    _circle(ctx, ex_x + 0.10 * r, ey - 0.04 * r, 0.03 * r, (1, 1, 1), outline=False)
    _seg(ctx, (ex_x - 0.26 * r, ey - 0.02 * r), (ex_x + 0.24 * r, ey - 0.06 * r),
         max(1.4, 0.10 * r), DARK, outline=False)
    # lông mày: dày, đầu trong theo bin, đầu ngoài theo bout
    _seg(ctx, (hx + 0.18 * r, hy - 0.42 * r + ex["bin"] * r),
         (hx + 0.78 * r, hy - 0.40 * r + ex["bout"] * r),
         max(1.6, 0.12 * r), (0.12, 0.08, 0.06), outline=False)
    if ex["brow_c"] > 0:
        _seg(ctx, (hx + 0.20 * r, hy - 0.62 * r), (hx + 0.60 * r, hy - 0.60 * r),
             max(0.8, 0.05 * r) * ex["brow_c"], shade(skin, 0.7), outline=False)
    # mũi: cánh mũi và đầu mũi nhô ra, có mảng tối bên dưới
    _poly(ctx, [(hx + 0.90 * r, hy - 0.10 * r), (hx + 1.10 * r, hy + 0.20 * r),
                (hx + 0.86 * r, hy + 0.30 * r)], shade(skin, 0.95), lw=ol * 0.5)
    _seg(ctx, (hx + 0.90 * r, hy + 0.30 * r), (hx + 0.70 * r, hy + 0.32 * r), max(0.8, 0.04 * r), shade(skin, 0.6), outline=False)
    # miệng, nằm ở 1/3 dưới má phải
    _mouth(ctx, hx + 0.62 * r, hy + 0.56 * r, r, mouth, ex)
    # mũ cánh chuồn: cánh gọn, ngắn hơn, nằm trong khung
    wing = mix(cap, (0.20, 0.18, 0.18), 0.18)
    _poly(ctx, [(hx - 0.80 * r, hy - 1.00 * r), (hx - 2.30 * r, hy - 1.30 * r),
                (hx - 2.40 * r, hy - 1.08 * r), (hx - 1.80 * r, hy - 0.84 * r),
                (hx - 0.90 * r, hy - 0.72 * r)], wing, lw=ol * 0.6)
    _seg(ctx, (hx - 0.80 * r, hy - 1.00 * r), (hx - 2.20 * r, hy - 1.24 * r),
         max(1.0, 0.07 * r), trim, outline=False)
    _poly(ctx, [(hx + 0.40 * r, hy - 1.06 * r), (hx + 1.50 * r, hy - 1.36 * r),
                (hx + 1.60 * r, hy - 1.14 * r), (hx + 1.00 * r, hy - 0.90 * r)],
          shade(wing, 0.85), lw=ol * 0.6)
    _poly(ctx, [(hx - 1.04 * r, hy - 0.50 * r), (hx - 0.92 * r, hy - 1.00 * r),
                (hx - 0.35 * r, hy - 1.28 * r), (hx + 0.35 * r, hy - 1.28 * r),
                (hx + 0.90 * r, hy - 1.00 * r), (hx + 1.06 * r, hy - 0.55 * r)], cap, lw=ol * 0.7)
    _seg(ctx, (hx - 1.04 * r, hy - 0.52 * r), (hx + 1.06 * r, hy - 0.57 * r),
         max(1.2, 0.08 * r), trim, outline=False)
    _circle(ctx, hx - 0.05 * r, hy - 1.22 * r, 0.10 * r, trim, outline=False)
    _rim(ctx, (hx - 0.6 * r, hy - 1.18 * r), (hx + 0.2 * r, hy - 1.24 * r), max(0.8, 0.05 * r))


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, k, ex, mouth):
    robe = hex2rgb(ROBE_HEX)
    cap, trim, skin = _kit(k)
    r, hx, hy = 28.0, 0.0, -62.0
    ol = 1.6 * r / 9.5
    sleeve = shade(robe, 0.9)
    # tay áo rủ hai bên, nguồn sáng trái nên tay trái sáng hơn
    _poly(ctx, [(-60, -26), (-84, 24), (-74, 60), (-40, 60), (-42, -4)], shade(robe, 0.95), lw=ol)
    _poly(ctx, [(60, -26), (84, 24), (74, 60), (40, 60), (42, -4)], sleeve, lw=ol)
    _shadow(ctx, [(44, -2), (80, 24), (72, 58), (44, 58)])
    _seg(ctx, (-74, 54), (-40, 54), ol * 1.2, trim, outline=False)
    _seg(ctx, (40, 54), (74, 54), ol * 1.2, trim, outline=False)
    # cổ
    _poly(ctx, [(-12, -44), (12, -44), (12, -28), (-12, -28)], shade(skin, 0.9), lw=ol * 0.5)
    # thân áo
    _poly(ctx, [(-70, 60), (-58, -24), (-26, -32), (0, -28), (26, -32), (58, -24), (70, 60)], robe, lw=ol)
    _shadow(ctx, [(6, -28), (26, -32), (58, -24), (70, 60), (6, 60)])
    _rim(ctx, (-56, -20), (-30, -28), 2.0)
    # cổ áo, đai lưng, huy hiệu rồng
    _poly(ctx, [(-18, -33), (0, -4), (18, -33)], cap, lw=ol * 0.6)
    _seg(ctx, (-66, 16), (66, 16), ol * 2.2, cap, outline=False)
    _circle(ctx, 0, 36, 11, trim, lw=ol * 0.6)
    _circle(ctx, 0, 36, 4, (0.18, 0.10, 0.02), outline=False)
    _face(ctx, hx, hy, r, skin, cap, trim, ex, mouth, ol)


# ---------------------------------------------------------------- toàn thân
def _sleeve(ctx, sh, a, col, skin, trim, ol):
    """Tay áo thon dần về cổ tay, có cửa tay và bàn tay rõ."""
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 14)
    _seg(ctx, sh, e, 11, col, outline=ol > 0)
    _seg(ctx, e, h, 9, col, outline=ol > 0)
    cuff = _pt(h, a[0] + a[1], -3)
    _seg(ctx, (cuff[0] - 3, cuff[1]), (cuff[0] + 3, cuff[1]), 3, trim, outline=False)
    hd = _pt(h, a[0] + a[1], 7)
    _circle(ctx, hd[0], hd[1], 4.2, skin, lw=1.2)
    return h


def _full(ctx, k, anim, ph, ex, mouth):
    robe = hex2rgb(ROBE_HEX)
    cap, trim, skin = _kit(k)
    ctx.scale(META["height"], META["height"])
    p = pose(anim, ph, "wave" if anim == "attack" else "idle")
    lean, bob = p["lean"], p["bob"]
    if anim != "dead":
        ctx.save(); ctx.translate(0, 1); ctx.scale(1, 0.12)
        ctx.arc(0, 0, 40, 0, TAU); ctx.restore()
        ctx.set_source_rgba(0, 0, 0, 0.22); ctx.fill()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0.0, -52 - bob)
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    sw = 4 * math.sin(TAU * ph) if anim in ("walk", "run") else 0.0
    ol = 2.0
    # tay xa (sau thân), tối hơn vì nằm trong bóng
    _sleeve(ctx, sh, p["armB"], shade(robe, 0.78), shade(skin, 0.9), trim, ol)
    # váy loe + thân áo
    _poly(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2),
                (24 + sw, -2), (-30 + sw * 0.5, -2)], robe, lw=ol)
    _poly(ctx, [(sh[0] - 9 * n[0] - 2, sh[1]), (sh[0] + 9 * n[0] + 2, sh[1]),
                (hip[0] + 13 * n[0], hip[1] + 13 * n[1]), (hip[0] - 13 * n[0], hip[1] - 13 * n[1])],
          robe, lw=ol)
    _shadow(ctx, [(sh[0] + 4, sh[1] - 4), (sh[0] + 10, sh[1] + 2), (24 + sw, -2),
                  (4, -2), (hip[0] + 4, hip[1])])
    _rim(ctx, (sh[0] - 8, sh[1] + 2), (hip[0] - 10, hip[1] - 4), 1.6)
    _poly(ctx, [(sh[0] - 3, sh[1] - 4), (sh[0] + 8, sh[1] - 4), (hip[0] + 6, hip[1] - 8)], cap, lw=1.2)
    _seg(ctx, (hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), 4, cap, outline=False)
    _seg(ctx, (-30 + sw * 0.5, -4), (24 + sw, -4), 4, trim, outline=False)
    for i in range(3):
        _circle(ctx, -14 + i * 14 + sw * 0.4, -18 - bob * 0.2, 2.2, trim, outline=False)
    # giày ló dưới gấu áo
    for lg in (p["legB"], p["legF"]):
        kn = _pt(hip, lg[0], 25)
        f = _pt(kn, lg[0] - lg[1], 24)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.12, 0.08, 0.06), lw=1)
    # tay gần (trước thân)
    _sleeve(ctx, sh, p["armF"], robe, skin, trim, ol)
    # đầu + mũ
    _face(ctx, head[0], head[1], 9.5, skin, cap, trim, ex, mouth, ol * 0.6)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead. expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    k = kit or {}
    ex = EXPR.get(expr, EXPR["neutral"])
    if mouth not in VISEME:
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, k, ex, mouth)
    else:
        _full(ctx, k, anim, ph % 1.0, ex, mouth)
    ctx.restore()
