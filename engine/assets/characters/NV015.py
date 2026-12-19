# -*- coding: utf-8 -*-
"""NV015 Đoàn Chí – Lâu thuyền tướng quân Đông Hán (năm 40–41).
Vẽ kiểu cắt giấy 2D bằng cairo. Nguồn sáng: trên-trái. Quay mặt sang phải.
view="full": gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
view="bust": gốc giữa ngực, đầu cao khoảng 60 đơn vị."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV015", "ten": "Đoàn Chí", "height": 1.0}

TAU = math.tau
CLOAK = hex2rgb("#444444")
IRON = (0.78, 0.80, 0.82)
DARK = (0.12, 0.09, 0.07)
MOUTH_IN = (0.30, 0.09, 0.08)
TEETH = (0.96, 0.94, 0.90)
LIP = (0.62, 0.34, 0.30)
PANTS = (0.14, 0.13, 0.13)
BEARD = mix((0.20, 0.18, 0.17), (0.62, 0.62, 0.62), 0.28)
CAP = (0.10, 0.10, 0.11)
HILITE = (0.62, 0.62, 0.64)
EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")
MOUTHS = ("A", "E", "I", "O", "U", "F", "X")


# ---------------------------------------------------------------- tiện ích nội bộ
def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path_poly(ctx, pts):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()


def _lit_poly(ctx, pts, col, lw=2.0, dx=-3.0):
    """Đa giác có mảng sáng bên trái và bóng tối bên phải (nguồn sáng trên-trái)."""
    _path_poly(ctx, pts)
    _c(ctx, shade(col, 0.70)); ctx.fill()
    ctx.save()
    _path_poly(ctx, pts); ctx.clip()
    _poly(ctx, [(x + dx, y) for x, y in pts], col, outline=False)
    ctx.restore()
    _path_poly(ctx, pts)
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _lit_circle(ctx, x, y, r, col, lw=2.0, dx=-2.2):
    ctx.new_path(); ctx.arc(x, y, r, 0, TAU)
    _c(ctx, shade(col, 0.70)); ctx.fill()
    ctx.save(); ctx.new_path(); ctx.arc(x, y, r, 0, TAU); ctx.clip()
    _circle(ctx, x + dx, y, r, col, outline=False)
    ctx.restore()
    ctx.new_path(); ctx.arc(x, y, r, 0, TAU)
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _lit(ctx, p, q, w, col, outline=True):
    """Đoạn thẳng (tay, chân) có dải sáng trái và bóng phải."""
    _seg(ctx, p, q, w, col, outline)
    _seg(ctx, (p[0] - w * 0.2, p[1]), (q[0] - w * 0.2, q[1]), w * 0.28, mix(col, (1, 1, 1), 0.18), outline=False)
    _seg(ctx, (p[0] + w * 0.3, p[1]), (q[0] + w * 0.3, q[1]), w * 0.45, shade(col, 0.70), outline=False)


def _colors(kit):
    def g(key, d):
        return hex2rgb(kit.get(key, d) or d)
    return {"cloth": g("mau_ao", "#212121"), "armor": g("mau_giap", "#424242"),
            "trim": g("mau_vien", "#D32F2F"), "skin": g("mau_da", "#D9B38C")}


def _ground_shadow(ctx, rx=40):
    ctx.save()
    ctx.translate(8, 0); ctx.scale(1, 0.12)
    ctx.new_path(); ctx.arc(0, 0, rx, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.30); ctx.fill()


# ---------------------------------------------------------------- mặt (gốc = tâm đầu, bán kính 10)
def _brow(ctx, expr):
    # lông mày dày, góc nghiêng mạnh hơn để đọc được ở cỡ nhỏ
    inner, outer = {"angry": (3.4, -1.0), "determined": (2.2, -0.5), "sad": (-2.6, 0.8),
                    "fear": (-3.0, 0.4), "shout": (-1.0, -1.0), "smile": (-0.6, 0.0)}.get(expr, (0.0, 0.0))
    _seg(ctx, (0.6, -3.6 + outer), (7.4, -3.6 + inner), 1.7, DARK, outline=False)


def _eyes(ctx, expr):
    for ex in (2.4, 5.8):
        if expr == "fear" or expr == "shout":
            _circle(ctx, ex, -1.0, 1.55, TEETH, outline=False)
            _circle(ctx, ex, -0.9, 0.95, DARK, outline=False)
        else:
            _circle(ctx, ex, -1.0, 1.15, DARK, outline=False)
        if expr in ("angry", "determined"):
            _seg(ctx, (ex - 2.0, -2.4), (ex + 1.8, -1.6), 1.3, DARK, outline=False)
        elif expr == "sad":
            _seg(ctx, (ex - 1.8, -1.6), (ex + 1.6, -2.2), 0.9, DARK, outline=False)
        elif expr == "smile":
            _seg(ctx, (ex - 1.6, -1.2), (ex + 1.6, -1.2), 1.0, DARK, outline=False)


def _mouth(ctx, m, expr):
    # khẩu hình vẽ quanh gốc rồi phóng to 1,3 lần để đọc được ở cỡ nhỏ
    k = {"shout": 1.5, "fear": 1.25, "determined": 0.8}.get(expr, 1.0)
    ctx.save()
    ctx.translate(6.6, 5.4); ctx.scale(1.3, 1.3)
    cx, cy = 0.0, 0.0
    if m == "A":
        _poly(ctx, [(cx - 2.0, cy - 1.2 * k), (cx + 2.0, cy - 1.2 * k), (cx + 1.7, cy + 2.0 * k), (cx - 1.7, cy + 2.0 * k)],
              MOUTH_IN, outline=False)
        _poly(ctx, [(cx - 1.8, cy - 1.2 * k), (cx + 1.8, cy - 1.2 * k), (cx + 1.5, cy - 0.2 * k), (cx - 1.5, cy - 0.2 * k)],
              TEETH, outline=False)
    elif m == "E":
        _poly(ctx, [(cx - 2.8, cy - 0.8 * k), (cx + 2.6, cy - 0.8 * k), (cx + 2.0, cy + 1.4 * k), (cx - 2.2, cy + 1.4 * k)],
              MOUTH_IN, outline=False)
    elif m == "I":
        _poly(ctx, [(cx - 3.2, cy - 1.0), (cx + 3.0, cy - 1.0), (cx + 2.2, cy + 0.8 * k), (cx - 2.6, cy + 0.8 * k)],
              MOUTH_IN, outline=False)
        _seg(ctx, (cx - 2.4, cy - 0.5), (cx + 2.4, cy - 0.5), 0.9, TEETH, outline=False)
    elif m == "O":
        _circle(ctx, cx, cy, 1.8 * k, MOUTH_IN, outline=False)
    elif m == "U":
        _circle(ctx, cx + 0.2, cy, 1.5, LIP, outline=False)
        _circle(ctx, cx + 0.2, cy, 0.9, MOUTH_IN, outline=False)
    elif m == "F":
        _poly(ctx, [(cx - 2.0, cy - 1.2), (cx + 2.0, cy - 1.2), (cx + 2.0, cy - 0.1), (cx - 2.0, cy - 0.1)],
              TEETH, outline=False)
        _poly(ctx, [(cx - 2.0, cy - 0.1), (cx + 2.0, cy - 0.1), (cx + 1.8, cy + 1.2), (cx - 1.8, cy + 1.2)],
              LIP, outline=False)
    else:
        c = {"smile": -1.2, "sad": 1.2, "angry": 0.3, "fear": 0.4}.get(expr, 0.0)
        ctx.new_path(); ctx.move_to(cx - 2.6, cy + c * 0.6)
        ctx.curve_to(cx - 0.8, cy + 0.7, cx + 1.0, cy + 0.7, cx + 2.6, cy + c * 0.6 - 0.1)
        ctx.set_line_width(1.1); _c(ctx, DARK); ctx.stroke()
    ctx.restore()


def _face(ctx, k, expr, mouth):
    skin = k["skin"]
    _lit_circle(ctx, 0, 0, 10, skin, lw=1.6)
    _circle(ctx, -3.6, -4.2, 2.6, mix(skin, (1, 1, 1), 0.35), outline=False)   # sáng trán
    _poly(ctx, [(-8.4, -6.0), (8.4, -6.0), (8.4, -4.4), (-8.4, -4.4)], shade(skin, 0.74), outline=False)
    _circle(ctx, -2.2, 1.0, 2.0, shade(skin, 0.85), lw=0.8)                    # tai
    _seg(ctx, (-2.0, 4.0), (4.8, 6.2), 1.1, shade(skin, 0.78), outline=False)  # hõm má
    _seg(ctx, (-0.5, 5.5), (2.5, 9.0), 0.6, shade(skin, 0.80), outline=False)
    _brow(ctx, expr)
    _eyes(ctx, expr)
    _seg(ctx, (7.4, 0.2), (8.8, 3.0), 0.9, shade(skin, 0.72), outline=False)  # sống mũi
    _circle(ctx, 8.4, 3.2, 0.5, shade(skin, 0.6), outline=False)              # cánh mũi
    # ria mép cao hơn miệng; râu dê dời xuống dưới khẩu hình
    _seg(ctx, (4.2, 3.9), (9.0, 4.0), 1.0, BEARD, outline=False)
    _poly(ctx, [(4.4, 9.2), (8.4, 8.8), (7.8, 12.8), (6.2, 15.2), (4.8, 12.6), (4.0, 10.6)], BEARD, lw=0.9)
    _seg(ctx, (5.0, 9.8), (6.2, 12.8), 0.7, mix(BEARD, (1, 1, 1), 0.35), outline=False)
    _mouth(ctx, mouth, expr)


def _cap(ctx, k):
    """Mũ Hán đen viền đỏ (han_cap)."""
    _poly(ctx, [(-10.5, -6.6), (10.5, -6.6), (10.0, -5.2), (-10.5, -5.2)], CAP, lw=1.2)
    _poly(ctx, [(-8.0, -6.0), (8.0, -6.0), (5.2, -16.0), (-5.2, -16.0)], CAP, lw=1.5)
    _seg(ctx, (-7.0, -15.0), (-4.0, -15.6), 1.0, mix(CAP, (1, 1, 1), 0.25), outline=False)
    _seg(ctx, (-6.0, -6.3), (6.0, -6.3), 1.4, k["trim"], outline=False)
    _seg(ctx, (-2.2, -15.2), (3.8, -16.6), 1.0, k["trim"], outline=False)


# ---------------------------------------------------------------- tư thế toàn thân
def _pose(anim, ph):
    s, c = math.sin(TAU * ph), math.cos(TAU * ph)
    p = dict(bob=0.0, lean=3.0, legF=(0, 8), legB=(0, 8), armF=(12, 22), armB=(28, 40),
             rot=0.0, twist=0.0, shift=0.0)
    if anim == "idle":
        p["bob"] = 0.6 * s
        p["armF"] = (10 + 2 * s, 28); p["armB"] = (24, 40)
    elif anim in ("walk", "run"):
        run = anim == "run"
        amp, bend = (34, 30) if run else (22, 12)
        p["legF"] = (amp * s, bend * max(0.0, -c)); p["legB"] = (-amp * s, bend * max(0.0, c))
        p["bob"] = 2.0 * abs(s) * (1.5 if run else 1.0)
        p["lean"] = 12 if run else 5
        p["twist"] = 6 * s                     # hông và vai ngược pha rõ hơn
        p["shift"] = 2.5 * s
        sw = (26 if run else 14) * s
        p["armF"] = (-sw + 8, 30 if not run else 60); p["armB"] = (sw + 25, 40)
    elif anim == "attack":                     # chém ngang, dồn trọng tâm về trước
        p["legF"] = (22, 8); p["legB"] = (-18, 4)
        if ph < 0.35:
            t = ph / 0.35
            t2 = t * t * (3 - 2 * t)           # ease-in-out cho đà lấy
            p["armF"] = (-20 + 190 * t2, 20); p["lean"] = 6 + 4 * t
            p["twist"] = -8 * t; p["shift"] = -3 * t
        elif ph < 0.6:
            t = (ph - 0.35) / 0.25
            p["armF"] = (170 - 130 * t, 15 * (1 - t)); p["lean"] = 10 + 12 * t
            p["twist"] = -8 + 16 * t; p["shift"] = -3 + 6 * t
        else:
            t = (ph - 0.6) / 0.4
            p["armF"] = (40 - 20 * t, 20); p["lean"] = 22 - 12 * t
            p["twist"] = 8 - 8 * t; p["shift"] = 3 - 3 * t
        p["armB"] = (30, 40)
    elif anim == "die":
        p["rot"] = -95 * min(1.0, ph * 1.3)
        p["armF"] = (60 + 60 * ph, 30); p["armB"] = (80, 20)
        p["legF"] = (20 * ph, 20); p["legB"] = (-10, 10)
    elif anim == "dead":
        p["rot"] = -95
        p["armF"] = (120, 30); p["armB"] = (90, 10)
        p["legF"] = (20, 20); p["legB"] = (-10, 10)
    return p


def _sword(ctx, hand, ang, k):
    tip = _pt(hand, ang, 44)
    _seg(ctx, _pt(hand, ang, -5), tip, 2.6, IRON)
    _seg(ctx, _pt(hand, ang + 90, 4.5), _pt(hand, ang - 90, 4.5), 2.2, k["trim"], outline=False)
    _circle(ctx, tip[0], tip[1], 0.8, IRON, outline=False)


# ---------------------------------------------------------------- toàn thân
def _draw_full(ctx, k, anim, ph, expr, mouth):
    p = _pose(anim, ph)
    _ground_shadow(ctx)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (p["shift"], -50.0 - p["bob"])
    lean = math.radians(p["lean"])
    sh = (hip[0] + 28 * math.sin(lean), hip[1] - 28 * math.cos(lean))
    head = (sh[0] + 12 * math.sin(lean), sh[1] - 12 * math.cos(lean))

    def leg(lg):
        kn = _pt(hip, lg[0], 25)
        ft = _pt(kn, lg[0] - lg[1], 24)
        _lit(ctx, hip, kn, 9, PANTS); _lit(ctx, kn, ft, 7.5, PANTS)
        _poly(ctx, [(ft[0] - 3, ft[1] - 2), (ft[0] + 8, ft[1] - 2), (ft[0] + 8, ft[1] + 3), (ft[0] - 3, ft[1] + 3)],
              (0.12, 0.09, 0.07), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 14); h = _pt(e, a[0] + a[1], 14)
        _lit(ctx, sh, e, 7, col); _lit(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.0, k["skin"], lw=1)
        return h

    hB = arm(p["armB"], shade(k["cloth"], 0.75))
    leg(p["legB"])
    # vạt áo choàng xa (sau thân); xoắn theo thân để không bị tách rời khi đổ
    tw = p["twist"]
    _lit_poly(ctx, [(sh[0] - 10, sh[1] - 2), (sh[0] + 6, sh[1] - 2 + tw), (hip[0] + 12, hip[1] + 22),
                    (hip[0] - 24, hip[1] + 26), (hip[0] - 27, hip[1] + 6)], CLOAK, lw=1.8)
    # thân áo có xoắn nhẹ: vai và hông lệch pha
    _lit_poly(ctx, [(sh[0] - 9, sh[1] + tw * 0.4), (sh[0] + 9, sh[1] - tw * 0.4),
                    (hip[0] + 13, hip[1]), (hip[0] - 13, hip[1])], k["cloth"], lw=1.8)
    _poly(ctx, [(sh[0] - 7, sh[1] + 1), (sh[0] + 7, sh[1] + 1), (hip[0] + 8, hip[1] - 4), (hip[0] - 8, hip[1] - 4)],
          k["armor"], lw=1.2)
    for t in (0.3, 0.6, 0.9):
        y = sh[1] + (hip[1] - 4 - sh[1]) * t
        _seg(ctx, (sh[0] - 7 + t, y), (sh[0] + 7 - t, y), 0.9, shade(k["armor"], 0.6), outline=False)
    # dải sáng viền vai trái (nguồn sáng trên-trái)
    _seg(ctx, (sh[0] - 6, sh[1] + 2), (sh[0] - 8, hip[1] - 6), 1.6, HILITE, outline=False)
    _seg(ctx, (sh[0] - 7, sh[1] + 2), (hip[0] + 3, hip[1] - 2), 2.0, k["trim"], outline=False)
    _seg(ctx, (hip[0] - 13, hip[1] + 15), (hip[0] + 13, hip[1] + 15), 3, k["trim"], outline=False)
    leg(p["legF"])
    # cổ có bóng đổ từ đầu xuống
    _seg(ctx, sh, head, 5, k["skin"])
    _seg(ctx, (sh[0] + 3, sh[1] - 2), (head[0] + 3, head[1] + 4), 3, shade(k["skin"], 0.72), outline=False)
    _poly(ctx, [(sh[0] - 6, sh[1] - 1), (sh[0] + 6, sh[1] - 1), (sh[0] + 6, sh[1] + 2), (sh[0] - 6, sh[1] + 2)],
          shade(k["skin"], 0.6), outline=False)
    ctx.save()
    ctx.translate(*head); ctx.scale(0.95, 0.95)
    _face(ctx, k, expr, mouth)
    _cap(ctx, k)
    ctx.restore()
    hF = arm(p["armF"], k["cloth"])
    _sword(ctx, hF, p["armF"][0] + p["armF"][1], k)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh nửa người
def _draw_bust(ctx, k, expr, mouth):
    _lit_poly(ctx, [(-62, -18), (-34, -36), (34, -36), (62, -18), (68, 46), (-68, 46)], CLOAK, lw=2.4)
    _seg(ctx, (-52, -14), (-30, 40), 3, HILITE, outline=False)                 # dải sáng vai trái
    _lit_poly(ctx, [(-30, -34), (30, -34), (40, -18), (44, 46), (-44, 46), (-40, -18)], k["cloth"], lw=2.4)
    # cổ giao vạt: hai mép áo đỏ viền chéo
    _poly(ctx, [(-10, -34), (10, -34), (0, -10)], k["skin"], outline=False)
    _poly(ctx, [(-8, -30), (8, -30), (0, -18)], shade(k["skin"], 0.72), outline=False)   # bóng cằm
    _seg(ctx, (-12, -34), (0, -10), 2.4, k["trim"], outline=False)
    _seg(ctx, (12, -34), (0, -10), 2.4, k["trim"], outline=False)
    _poly(ctx, [(-30, -18), (30, -18), (34, 20), (-34, 20)], k["armor"], lw=1.5)
    for y in (-8, 2, 12):
        _seg(ctx, (-28 + (y + 18) * 0.05, y), (28 - (y + 18) * 0.05, y), 1.2, shade(k["armor"], 0.6), outline=False)
    _seg(ctx, (-44, 40), (44, 40), 4, k["trim"], outline=False)
    ctx.save()
    ctx.translate(0, -62); ctx.scale(2.6, 2.6)
    _face(ctx, k, expr, mouth)
    _cap(ctx, k)
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Đoàn Chí. view='full' (toàn thân) hoặc 'bust' (cận cảnh).
    expr thuộc EXPRS; mouth thuộc A, E, I, O, U, F, X (X = ngậm môi)."""
    k = _colors(kit or {})
    if expr not in EXPRS:
        expr = "neutral"
    if mouth not in MOUTHS:
        mouth = "X"
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, k, expr, mouth)
    else:
        _draw_full(ctx, k, anim, ph % 1.0 if anim not in ("dead",) else 0.0, expr, mouth)
    ctx.restore()
