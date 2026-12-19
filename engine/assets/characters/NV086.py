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
LIP = (0.72, 0.22, 0.20)
SHADOW_A = 0.30
LIGHT_RIM = (1.0, 0.97, 0.80)

# bin/bout: lệch lông mày trong/ngoài (dương = xuống); eye: độ mở mắt;
# lid: mí trên nặng (dương = sụp); corner: khóe miệng (dương = cười);
# shout: độ mở miệng; wrinkle: nếp trán/nhăn mũi (0..1)
EXPR = {
    "neutral":    dict(bin=0.00, bout=0.00, eye=1.00, lid=0.00, corner=0.00, shout=1.0, wrinkle=0.0),
    "angry":      dict(bin=0.55, bout=-0.45, eye=0.70, lid=0.40, corner=-0.80, shout=1.0, wrinkle=1.0),
    "determined": dict(bin=0.30, bout=-0.15, eye=0.90, lid=0.15, corner=-0.20, shout=1.0, wrinkle=0.5),
    "sad":        dict(bin=-0.50, bout=0.40, eye=0.85, lid=0.30, corner=-0.85, shout=0.8, wrinkle=0.2),
    "shout":      dict(bin=-0.20, bout=-0.40, eye=1.35, lid=-0.10, corner=-0.30, shout=2.0, wrinkle=0.6),
    "smile":      dict(bin=-0.10, bout=-0.08, eye=0.45, lid=0.20, corner=0.90, shout=1.0, wrinkle=0.0),
    "fear":       dict(bin=-0.60, bout=-0.45, eye=1.60, lid=-0.20, corner=-0.35, shout=1.2, wrinkle=0.3),
}

# Khẩu hình tiếng Việt: (rộng, cao, tròn môi). Độ mở khác nhau rõ giữa các nhóm.
VISEME = {
    "X": (0.30, 0.00, 0),   # m, b, p ngậm
    "A": (0.42, 0.66, 0),   # a, ă, â: há to
    "E": (0.40, 0.32, 0),   # e, ê: mở vừa, kéo ngang
    "I": (0.50, 0.08, 0),   # i, y: cười kéo ngang, mở rất ít
    "O": (0.24, 0.44, 1),   # o, ô, ơ: tròn đứng
    "U": (0.16, 0.20, 1),   # u, ư: chu nhỏ
    "F": (0.34, 0.12, 0),   # ph, v: răng trên chạm môi dưới
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _kit(k):
    cap = hex2rgb(k.get("mau_ao", "#4E342E"))
    trim = hex2rgb(k.get("mau_vien", "#FFC107"))
    skin = hex2rgb(k.get("mau_da", "#D9B38C"))
    return cap, trim, skin


def _shadow(ctx, pts, a=SHADOW_A):
    """Mảng tối bên phải (đối diện nguồn sáng trên-trái)."""
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(0.20, 0.10, 0.0, a)
    ctx.fill()


def _rim(ctx, p, q, w, a=0.7):
    """Viền sáng cạnh phía nguồn sáng."""
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _c(ctx, LIGHT_RIM, a)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


# ---------------------------------------------------------------- khẩu hình
def _mouth(ctx, mx, my, r, mouth, ex):
    w, h, rnd = VISEME.get(mouth, VISEME["X"])
    w *= r
    h *= r * ex["shout"]
    cor = ex["corner"] * r * 0.40
    lw = max(1.2, 0.09 * r)
    if mouth == "X" or h < 0.02 * r:
        # môi ngậm: một đường ngang, khóe cong theo biểu cảm
        ctx.move_to(mx - w / 2, my - cor)
        ctx.curve_to(mx - w * 0.2, my + cor * 0.5 + 0.02 * r, mx + w * 0.2, my + cor * 0.5 + 0.02 * r,
                     mx + w / 2, my - cor)
        ctx.set_line_cap(1); ctx.set_line_width(lw * 1.1); _c(ctx, DARK); ctx.stroke()
        return
    if mouth == "F":
        # răng trên chạm môi dưới: dải răng nhỏ + môi dưới
        ctx.rectangle(mx - w * 0.4, my - 0.02 * r, w * 0.8, 0.06 * r)
        _c(ctx, TEETH); ctx.fill()
        ctx.arc(mx, my + 0.04 * r, w * 0.5, 0.2, math.pi - 0.2)
        ctx.set_line_width(lw); _c(ctx, LIP); ctx.stroke()
        return
    if mouth == "I":
        # cười kéo ngang: khe môi mỏng, khóe nhếch
        ctx.move_to(mx - w / 2, my - cor * 0.6 - 0.02 * r)
        ctx.curve_to(mx - w * 0.1, my + 0.03 * r, mx + w * 0.1, my + 0.03 * r, mx + w / 2, my - cor * 0.6 - 0.02 * r)
        ctx.set_line_cap(1); ctx.set_line_width(lw * 1.2); _c(ctx, DARK); ctx.stroke()
        if h > 0.05 * r:
            ctx.rectangle(mx - w * 0.3, my - 0.01 * r, w * 0.6, h * 0.5)
            _c(ctx, TEETH, 0.9); ctx.fill()
        return
    # mở miệng (A, E, O, U): ellipse môi + lòng miệng + răng
    ctx.save()
    ctx.translate(mx, my)
    ctx.scale(max(w, 0.01) / 2, max(h, 0.01) / 2)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, LIP)
    ctx.fill_preserve()
    ctx.set_line_width(max(1.0, 0.07 * r)); _c(ctx, OUTLINE); ctx.stroke()
    ctx.save()
    ctx.translate(mx, my + h * 0.06)
    ctx.scale(max(w * 0.80, 0.01) / 2, max(h * 0.78, 0.01) / 2)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, DARK); ctx.fill()
    if h > 0.25 * r and mouth in ("A", "E"):
        ctx.rectangle(mx - w * 0.32, my - h * 0.5 + 0.02 * r, w * 0.64, h * 0.20)
        _c(ctx, TEETH, 0.95); ctx.fill()
    if mouth in ("O", "U"):
        _rim(ctx, (mx - w * 0.2, my - h * 0.35), (mx + w * 0.05, my - h * 0.42), max(0.8, 0.05 * r), 0.8)


# ---------------------------------------------------------------- khuôn mặt + mũ
def _face(ctx, hx, hy, r, skin, cap, trim, ex, mouth, ol):
    _circle(ctx, hx, hy, r, skin, lw=ol)
    # tai phía sau (trái)
    _circle(ctx, hx - 0.18 * r, hy + 0.06 * r, 0.26 * r, shade(skin, 0.84), lw=ol * 0.7)
    _circle(ctx, hx - 0.18 * r, hy + 0.04 * r, 0.12 * r, shade(skin, 0.7), outline=False)
    # bóng bên phải (đối nguồn sáng) để có khối đầu
    _shadow(ctx, [(hx + 0.55 * r, hy - 0.45 * r), (hx + 1.0 * r, hy), (hx + 0.9 * r, hy + 0.9 * r),
                  (hx + 0.2 * r, hy + 0.9 * r)], 0.22)
    _rim(ctx, (hx - 0.80 * r, hy - 0.40 * r), (hx - 0.55 * r, hy - 0.70 * r), max(0.8, 0.06 * r), 0.7)
    # mắt: lòng trắng lớn hơn, đồng tử rõ, mí trên theo lid
    ex_x, ey, eo = hx + 0.40 * r, hy - 0.10 * r, ex["eye"]
    ew = 0.28 * r
    eh = 0.16 * r * eo
    _poly(ctx, [(ex_x - ew, ey), (ex_x, ey - eh), (ex_x + ew * 0.9, ey - 0.03 * r),
                (ex_x, ey + 0.14 * r * eo)], (0.98, 0.96, 0.92), lw=ol * 0.6)
    _circle(ctx, ex_x + 0.07 * r, ey + 0.01 * r, max(0.11 * r * eo, 0.5 * r * 0.2), (0.06, 0.04, 0.03), outline=False)
    _circle(ctx, ex_x + 0.11 * r, ey - 0.03 * r, 0.035 * r, (1, 1, 1), outline=False)
    # mí trên dày: sụp theo lid (khi buồn/giận)
    _seg(ctx, (ex_x - ew - 0.02 * r, ey - 0.03 * r + ex["lid"] * 0.12 * r),
         (ex_x + ew * 0.9, ey - 0.06 * r + ex["lid"] * 0.18 * r),
         max(2.0, 0.16 * r), DARK, outline=False)
    # lông mày dày: đầu trong theo bin, đầu ngoài theo bout
    _seg(ctx, (hx + 0.16 * r, hy - 0.50 * r + ex["bin"] * r),
         (hx + 0.82 * r, hy - 0.46 * r + ex["bout"] * r),
         max(2.4, 0.18 * r), (0.12, 0.08, 0.06), outline=False)
    # nếp trán (nhăn khi giận/quyết)
    if ex["wrinkle"] > 0:
        for dy in (-0.74, -0.62):
            _seg(ctx, (hx + 0.10 * r, hy + dy * r), (hx + 0.62 * r, hy + dy * r + 0.02 * r),
                 max(0.6, 0.05 * r) * ex["wrinkle"], shade(skin, 0.62), outline=False)
    # mũi
    _seg(ctx, (hx + 0.66 * r, hy - 0.10 * r), (hx + 0.92 * r, hy + 0.22 * r), max(0.8, 0.04 * r), shade(skin, 0.85), outline=False)
    _poly(ctx, [(hx + 0.86 * r, hy + 0.02 * r), (hx + 1.04 * r, hy + 0.20 * r),
                (hx + 0.84 * r, hy + 0.28 * r)], shade(skin, 0.95), lw=ol * 0.5)
    if ex["wrinkle"] > 0.4:
        _seg(ctx, (hx + 0.70 * r, hy + 0.20 * r), (hx + 0.80 * r, hy + 0.40 * r), max(0.6, 0.04 * r) * ex["wrinkle"],
             shade(skin, 0.6), outline=False)
    # miệng: đặt trong mặt, cách mép má an toàn
    _mouth(ctx, hx + 0.50 * r, hy + 0.56 * r, r, mouth, ex)
    # mũ cánh chuồn: cánh tách đều hai bên, dải vàng rõ, thu nhỏ để không lấn đầu
    wing = mix(cap, (0.20, 0.18, 0.18), 0.18)
    _poly(ctx, [(hx - 0.80 * r, hy - 1.00 * r), (hx - 2.10 * r, hy - 1.24 * r),
                (hx - 2.20 * r, hy - 1.06 * r), (hx - 1.70 * r, hy - 0.86 * r),
                (hx - 0.90 * r, hy - 0.72 * r)], wing, lw=ol * 0.6)
    _seg(ctx, (hx - 0.80 * r, hy - 1.00 * r), (hx - 2.00 * r, hy - 1.20 * r),
         max(1.2, 0.09 * r), trim, outline=False)
    _poly(ctx, [(hx + 0.40 * r, hy - 1.06 * r), (hx + 1.40 * r, hy - 1.30 * r),
                (hx + 1.50 * r, hy - 1.12 * r), (hx + 1.00 * r, hy - 0.90 * r)],
          shade(wing, 0.85), lw=ol * 0.6)
    _seg(ctx, (hx + 0.44 * r, hy - 1.04 * r), (hx + 1.40 * r, hy - 1.27 * r),
         max(1.0, 0.07 * r), trim, outline=False)
    _poly(ctx, [(hx - 1.00 * r, hy - 0.50 * r), (hx - 0.90 * r, hy - 0.98 * r),
                (hx - 0.35 * r, hy - 1.24 * r), (hx + 0.35 * r, hy - 1.24 * r),
                (hx + 0.88 * r, hy - 0.98 * r), (hx + 1.02 * r, hy - 0.55 * r)], cap, lw=ol * 0.7)
    _seg(ctx, (hx - 1.00 * r, hy - 0.52 * r), (hx + 1.02 * r, hy - 0.57 * r),
         max(1.2, 0.09 * r), trim, outline=False)
    _circle(ctx, hx - 0.05 * r, hy - 1.18 * r, 0.11 * r, trim, outline=False)
    _rim(ctx, (hx - 0.6 * r, hy - 1.14 * r), (hx + 0.2 * r, hy - 1.20 * r), max(0.9, 0.06 * r), 0.8)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, k, ex, mouth):
    robe = hex2rgb(ROBE_HEX)
    cap, trim, skin = _kit(k)
    r, hx, hy = 28.0, 0.0, -62.0
    ol = 1.6 * r / 9.5
    sleeve = shade(robe, 0.88)
    _poly(ctx, [(-60, -26), (-84, 24), (-74, 60), (-40, 60), (-42, -4)], shade(robe, 0.97), lw=ol)
    _poly(ctx, [(60, -26), (84, 24), (74, 60), (40, 60), (42, -4)], sleeve, lw=ol)
    _shadow(ctx, [(44, -2), (80, 24), (72, 58), (44, 58)], 0.34)
    _seg(ctx, (-74, 54), (-40, 54), ol * 1.2, trim, outline=False)
    _seg(ctx, (40, 54), (74, 54), ol * 1.2, trim, outline=False)
    _poly(ctx, [(-12, -44), (12, -44), (12, -28), (-12, -28)], shade(skin, 0.88), lw=ol * 0.5)
    _shadow(ctx, [(-12, -44), (12, -44), (12, -28), (-12, -28)], 0.25)
    _poly(ctx, [(-70, 60), (-58, -24), (-26, -32), (0, -28), (26, -32), (58, -24), (70, 60)], robe, lw=ol)
    _shadow(ctx, [(6, -28), (26, -32), (58, -24), (70, 60), (6, 60)], 0.34)
    _rim(ctx, (-56, -20), (-30, -28), 2.2, 0.8)
    _poly(ctx, [(-18, -33), (0, -4), (18, -33)], cap, lw=ol * 0.6)
    _seg(ctx, (-66, 16), (66, 16), ol * 2.2, cap, outline=False)
    _circle(ctx, 0, 36, 11, trim, lw=ol * 0.6)
    _circle(ctx, 0, 36, 4, (0.18, 0.10, 0.02), outline=False)
    _face(ctx, hx, hy, r, skin, cap, trim, ex, mouth, ol)


# ---------------------------------------------------------------- toàn thân
def _sleeve(ctx, sh, a, col, skin, trim, ol):
    """Tay áo: đoạn trên dày, đoạn cẳng hẹp dần, cửa tay và bàn tay rõ."""
    e = _pt(sh, a[0], 16)
    h = _pt(e, a[0] + a[1], 14)
    _seg(ctx, sh, e, 13, col, outline=ol > 0)
    _circle(ctx, e[0], e[1], 6.5, col, outline=ol > 0, lw=ol * 0.6)  # khuỷu
    _seg(ctx, e, h, 10, col, outline=ol > 0)
    cuff = _pt(h, a[0] + a[1], -3)
    _seg(ctx, (cuff[0] - 4, cuff[1]), (cuff[0] + 4, cuff[1]), 3, trim, outline=False)
    hd = _pt(h, a[0] + a[1], 7)
    _circle(ctx, hd[0], hd[1], 4.6, skin, lw=1.2)
    return h


def _full(ctx, k, anim, ph, ex, mouth):
    robe = hex2rgb(ROBE_HEX)
    cap, trim, skin = _kit(k)
    ctx.scale(META["height"], META["height"])
    p = pose(anim, ph, "wave" if anim == "attack" else "idle")
    lean = max(-8.0, min(8.0, p["lean"]))   # giữ thân không lệch khỏi chân
    bob = p["bob"]
    if anim != "dead":
        ctx.save(); ctx.translate(0, 1); ctx.scale(1, 0.12)
        ctx.arc(0, 0, 40, 0, TAU); ctx.restore()
        ctx.set_source_rgba(0, 0, 0, 0.22); ctx.fill()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0.0, -52 - bob)
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 14)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    sw = 4 * math.sin(TAU * ph) if anim in ("walk", "run") else 0.0
    ol = 2.0
    _sleeve(ctx, sh, p["armB"], shade(robe, 0.78), shade(skin, 0.9), trim, ol)
    # váy loe gắn với hông
    hw = 13.0
    hemw = 24.0
    _poly(ctx, [(hip[0] - hw, hip[1] - 2), (hip[0] + hw, hip[1] - 2),
                (hip[0] + hemw + sw * 0.5, -2), (hip[0] - hemw + sw * 0.5, -2)], robe, lw=ol)
    _poly(ctx, [(sh[0] - 9 * n[0] - 2, sh[1]), (sh[0] + 9 * n[0] + 2, sh[1]),
                (hip[0] + hw * n[0], hip[1] + hw * n[1]), (hip[0] - hw * n[0], hip[1] - hw * n[1])],
          robe, lw=ol)
    _shadow(ctx, [(sh[0] + 4, sh[1] - 4), (sh[0] + 10, sh[1] + 2), (hip[0] + hemw + sw * 0.5, -2),
                  (hip[0] + 4, -2), (hip[0] + 4, hip[1])], 0.34)
    _rim(ctx, (sh[0] - 8, sh[1] + 2), (hip[0] - 10, hip[1] - 4), 1.8, 0.8)
    _poly(ctx, [(sh[0] - 3, sh[1] - 4), (sh[0] + 8, sh[1] - 4), (hip[0] + 6, hip[1] - 8)], cap, lw=1.2)
    _seg(ctx, (hip[0] - hw, hip[1] - 2), (hip[0] + hw, hip[1] - 2), 4, cap, outline=False)
    _seg(ctx, (hip[0] - hemw + sw * 0.5, -4), (hip[0] + hemw + sw * 0.5, -4), 4, trim, outline=False)
    for i in range(3):
        _circle(ctx, hip[0] - 14 + i * 14 + sw * 0.4, -18 - bob * 0.2, 2.2, trim, outline=False)
    for lg in (p["legB"], p["legF"]):
        kn = _pt(hip, lg[0], 25)
        f = _pt(kn, lg[0] - lg[1], 24)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.12, 0.08, 0.06), lw=1)
    _sleeve(ctx, sh, p["armF"], robe, skin, trim, ol)
    # đầu lớn hơn để nét mặt và khẩu hình đọc được ở cỡ nhỏ
    _face(ctx, head[0], head[1], 13.0, skin, cap, trim, ex, mouth, ol * 0.6)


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
