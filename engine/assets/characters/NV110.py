# -*- coding: utf-8 -*-
"""NV110 - Sứ giả Mông Cổ (1257–1258), vẽ kiểu cắt giấy 2D bằng cairo.

Trang phục: áo dài #34495E, vạt chéo viền vàng, cổ và gấu lông, mũ lông nâu.
Không vũ khí, hai tay bị trói bằng dây thừng. Ánh sáng từ trên trái.
"""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV110", "ten": "Sứ giả Mông Cổ", "height": 1.0}

TAU = math.tau
ROBE = hex2rgb("#34495E")
FUR = (0.90, 0.86, 0.76)
FUR_DK = (0.52, 0.40, 0.28)
HAIR = (0.08, 0.06, 0.05)
BOOT = (0.20, 0.13, 0.08)
ROPE = (0.72, 0.58, 0.34)
ROPE_DK = (0.42, 0.30, 0.16)
LIP = (0.66, 0.42, 0.36)
MOUTH_IN = (0.14, 0.06, 0.05)
TEETH = (0.98, 0.96, 0.90)
SCLERA = (0.99, 0.98, 0.94)
BRASS = (0.80, 0.58, 0.20)
LIGHT = (1.0, 0.97, 0.88)

# bi/bo: lông mày trong/ngoài; eye: độ mở mắt; curve: + cười, - cau có; mo: độ mở miệng
EXPR = {
    "neutral":    dict(bi=-0.20, bo=-0.30, eye=0.42, curve=0.0, mo=0.0),
    "angry":      dict(bi=0.42, bo=-0.35, eye=0.30, curve=-0.7, mo=0.0),
    "determined": dict(bi=0.16, bo=0.0, eye=0.32, curve=-0.2, mo=0.0),
    "sad":        dict(bi=-0.70, bo=-0.02, eye=0.50, curve=-0.8, mo=0.0),
    "shout":      dict(bi=-0.50, bo=-0.60, eye=0.90, curve=0.0, mo=0.9),
    "smile":      dict(bi=-0.12, bo=-0.22, eye=0.22, curve=0.9, mo=0.0),
    "fear":       dict(bi=-0.66, bo=-0.42, eye=0.95, curve=-0.3, mo=0.5),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _grad_fill(ctx, pts, rgb, lw=2.0):
    """Mảng áo gradient: sáng bên trái (nguồn sáng trên trái), tối bên phải."""
    xs = [p[0] for p in pts]
    g = cairo.LinearGradient(min(xs), 0, max(xs), 0)
    g.add_color_stop_rgb(0.0, *mix(rgb, LIGHT, 0.18))
    g.add_color_stop_rgb(0.55, *rgb)
    g.add_color_stop_rgb(1.0, *shade(rgb, 0.62))
    _path(ctx, pts)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=1.2, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 1e-3), max(ry, 1e-3))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, w, alpha=0.32):
    """Bóng đổ trên mặt đất, lệch nhẹ về phải (nguồn sáng trên trái). Vẽ trước mọi phép xoay."""
    _ell(ctx, 6, 0, w, 0.10 * w, (0, 0, 0), a=alpha)


# ---------------------------------------------------------------- mặt
def _mouth(ctx, mx, my, R, mouth, curve, mo):
    """Khẩu hình tiếng Việt: X ngậm, A, E, I, O, U, F. Mỗi nguyên âm có cỡ mở riêng."""
    w = 0.30 * R
    open_ = mo * R
    if mouth == "X":                       # m, b, p: môi khép
        ctx.set_line_cap(1)
        ctx.set_line_width(max(1.4, 0.14 * R))
        _c(ctx, mix(LIP, HAIR, 0.30))
        ctx.move_to(mx - w, my); ctx.line_to(mx + w, my - curve * 0.12 * R); ctx.stroke()
    elif mouth == "A":                     # a, ă, â: há rộng nhất
        ry = 0.30 * R + open_ * 0.5
        _ell(ctx, mx, my, 0.18 * R, ry + 0.03 * R, LIP, True, 1.0)
        _ell(ctx, mx, my + 0.03 * R, 0.14 * R, ry * 0.85, MOUTH_IN)
        _seg(ctx, (mx - 0.10 * R, my - ry * 0.55), (mx + 0.10 * R, my - ry * 0.55), 0.05 * R, TEETH, outline=False)
    elif mouth == "E":                     # e, ê: mở ngang vừa
        _ell(ctx, mx, my, 0.28 * R, 0.15 * R + open_ * 0.2, LIP, True, 1.0)
        _ell(ctx, mx, my + 0.01 * R, 0.22 * R, 0.10 * R, MOUTH_IN)
        _ell(ctx, mx - 0.02 * R, my - 0.05 * R, 0.15 * R, 0.04 * R, TEETH)
    elif mouth == "I":                     # i, y: môi kéo ngang, dẹt
        ctx.set_line_cap(1)
        ctx.set_line_width(max(1.4, 0.12 * R))
        _c(ctx, MOUTH_IN)
        ctx.move_to(mx - 0.32 * R, my)
        ctx.curve_to(mx - 0.1 * R, my + 0.04 * R, mx + 0.1 * R, my + 0.04 * R, mx + 0.32 * R, my - curve * 0.1 * R)
        ctx.stroke()
    elif mouth == "O":                     # o, ô, ơ: tròn lớn
        _ell(ctx, mx, my, 0.16 * R + open_ * 0.15, 0.18 * R + open_ * 0.2, LIP, True, 1.0)
        _ell(ctx, mx + 0.01 * R, my + 0.01 * R, 0.11 * R + open_ * 0.1, 0.13 * R + open_ * 0.15, MOUTH_IN)
    elif mouth == "U":                     # u, ư: môi chu nhô ra
        _ell(ctx, mx + 0.06 * R, my, 0.13 * R, 0.12 * R, LIP, True, 1.0)
        _ell(ctx, mx + 0.07 * R, my + 0.01 * R, 0.07 * R, 0.06 * R, MOUTH_IN)
    elif mouth == "F":                     # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(mx - 0.22 * R, my - 0.08 * R), (mx + 0.22 * R, my - 0.08 * R),
                    (mx + 0.22 * R, my + 0.02 * R), (mx - 0.22 * R, my + 0.02 * R)], TEETH, lw=1.2)
        ctx.set_line_cap(1); ctx.set_line_width(max(1.4, 0.12 * R)); _c(ctx, mix(LIP, HAIR, 0.25))
        ctx.move_to(mx - 0.24 * R, my + 0.08 * R)
        ctx.line_to(mx + 0.24 * R, my + 0.08 * R + curve * 0.05 * R); ctx.stroke()


def _eye(ctx, ex, ey, R, o, expr_curve=0.0, dx=0.03):
    """Mắt phượng: lòng trắng hạnh nhân, mí trên đậm, đồng tử, không viền dày."""
    w = 0.22 * R
    _poly(ctx, [(ex - w, ey - 0.02 * R), (ex, ey - 0.22 * R * o - 0.05 * R), (ex + w, ey + 0.02 * R),
                (ex, ey + 0.18 * R * o)], SCLERA, lw=max(0.9, 0.04 * R))
    _circle(ctx, ex + dx * R, ey + 0.01 * R, 0.08 * R, HAIR, outline=False)
    # mí trên: đường đậm, nghiêng theo cảm xúc (cười nâng, cau có hạ)
    _seg(ctx, (ex - w, ey - 0.04 * R), (ex + w, ey - 0.07 * R - expr_curve * 0.03 * R),
         max(1.6, 0.10 * R), HAIR, outline=False)


def _nose(ctx, cx, cy, R, skin):
    """Mũi: khối nhô sang phải, bóng tối dưới cánh mũi, không viền đen dày."""
    tip = (cx + 1.02 * R, cy + 0.20 * R)
    _poly(ctx, [(cx + 0.72 * R, cy - 0.04 * R), (cx + 0.80 * R, cy + 0.02 * R), tip,
                (cx + 0.80 * R, cy + 0.22 * R)], shade(skin, 0.92), lw=max(0.9, 0.05 * R))
    _seg(ctx, (cx + 0.80 * R, cy + 0.24 * R), (cx + 0.96 * R, cy + 0.24 * R),
         max(1.0, 0.05 * R), shade(skin, 0.6), outline=False)


def _face(ctx, cx, cy, R, expr, mouth, skin):
    E = EXPR.get(expr, EXPR["neutral"])
    _nose(ctx, cx, cy, R, skin)
    _eye(ctx, cx + 0.42 * R, cy - 0.08 * R, R, E["eye"], E["curve"])
    _eye(ctx, cx + 0.14 * R, cy - 0.06 * R, R * 0.85, E["eye"] * 0.95, E["curve"])
    # lông mày dày, đủ đọc ở cỡ nhỏ
    _seg(ctx, (cx + 0.70 * R, cy - 0.34 * R + E["bi"] * R), (cx + 0.02 * R, cy - 0.34 * R + E["bo"] * R),
         max(2.0, 0.15 * R), HAIR, outline=False)
    mx, my = cx + 0.62 * R, cy + 0.52 * R
    # ria mép tách khỏi môi; râu dê nằm dưới cằm, nối với ria bằng má nhạt
    _seg(ctx, (mx - 0.44 * R, my - 0.27 * R), (mx + 0.28 * R, my - 0.25 * R), 0.10 * R, HAIR, outline=False)
    _poly(ctx, [(mx - 0.02 * R, my + 0.42 * R), (mx + 0.24 * R, my + 0.40 * R),
                (mx + 0.18 * R, my + 0.74 * R), (mx + 0.02 * R, my + 0.70 * R)], HAIR, outline=False)
    _mouth(ctx, mx, my, R, mouth, E["curve"], E["mo"])


def _head(ctx, hx, hy, R, kit, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    _seg(ctx, (hx - 0.6 * R, hy - 0.2 * R), (hx - 1.3 * R, hy + 1.2 * R), 0.32 * R, HAIR)   # tóc sau gáy
    _circle(ctx, hx, hy, R, skin, lw=max(1.2, R * 0.18))
    ctx.save()
    ctx.arc(hx, hy, R, 0, TAU); ctx.clip()
    _ell(ctx, hx + 1.05 * R, hy + 0.1 * R, 0.55 * R, 1.1 * R, shade(skin, 0.80))   # bóng phải
    _ell(ctx, hx - 0.35 * R, hy - 0.45 * R, 0.45 * R, 0.30 * R, LIGHT, a=0.22)      # điểm sáng trên trái
    ctx.restore()
    _seg(ctx, (hx - 0.9 * R, hy - 0.72 * R), (hx - 1.0 * R, hy - 0.4 * R), 0.22 * R, HAIR, outline=False)  # tóc mai
    # mũ lông: thân nâu, dải kem phía dưới
    _poly(ctx, [(hx - 1.0 * R, hy - 0.62 * R), (hx + 1.0 * R, hy - 0.62 * R),
                (hx + 0.35 * R, hy - 1.7 * R), (hx - 0.7 * R, hy - 1.6 * R)], FUR_DK, lw=max(1.2, R * 0.12))
    for i in range(4):
        x = hx - 0.7 * R + i * 0.42 * R
        _seg(ctx, (x, hy - 1.2 * R), (x + 0.08 * R, hy - 1.5 * R), max(1.0, 0.07 * R), shade(FUR_DK, 0.7), outline=False)
    _poly(ctx, [(hx - 1.15 * R, hy - 0.95 * R), (hx + 1.15 * R, hy - 0.95 * R),
                (hx + 1.12 * R, hy - 0.62 * R), (hx - 1.18 * R, hy - 0.62 * R)], FUR, lw=max(1.2, R * 0.12))
    _seg(ctx, (hx - 1.12 * R, hy - 0.78 * R), (hx + 1.1 * R, hy - 0.78 * R), 0.05 * R, trim, outline=False)
    _face(ctx, hx, hy, R, expr, mouth, skin)


def _fur_edge(ctx, x0, x1, y, r, n):
    """Viền lông: một dải liền và các cụm lông nổi nhẹ, ít vòng hơn."""
    _seg(ctx, (x0, y), (x1, y), 2 * r, FUR, outline=False)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        _circle(ctx, x, y + 0.5 * r, r * 0.9, FUR, lw=0.8)


def _sleeve(ctx, shoulder, wrist, w0, w1, col):
    """Tay áo thon dần từ vai xuống cổ tay."""
    dx, dy = wrist[0] - shoulder[0], wrist[1] - shoulder[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    pts = [(shoulder[0] + nx * w0, shoulder[1] + ny * w0), (wrist[0] + nx * w1, wrist[1] + ny * w1),
           (wrist[0] - nx * w1, wrist[1] - ny * w1), (shoulder[0] - nx * w0, shoulder[1] - ny * w0)]
    _grad_fill(ctx, pts, col, lw=1.8)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    base = "idle" if anim == "attack" else anim
    p = pose(base, ph)
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    if anim == "attack":               # chỉ tay quát tháo, thân ngả tới, không đánh
        p["armF"] = (52 + 8 * math.sin(TAU * ph), 12)
        p["armB"] = (30, 35)
        p["lean"] = 8 + 3 * math.sin(TAU * ph)
    pants = shade(ROBE, 0.55)
    _shadow(ctx, 44 if not p["rot"] else 72)
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col)
        _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], BOOT, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 11, col)
        _seg(ctx, e, h, 9, col)
        _circle(ctx, h[0], h[1], 3.6, skin, lw=1)
        return h

    leg(p["legB"], shade(pants, 0.85))
    hB = arm(p["armB"], shade(ROBE, 0.72))
    robe = [(sh[0] - 11, sh[1]), (sh[0] + 11, sh[1]), (hip[0] + 16, hip[1] + 24), (hip[0] - 16, hip[1] + 24)]
    _grad_fill(ctx, robe, ROBE, lw=2)
    _fur_edge(ctx, sh[0] - 9, sh[0] + 9, sh[1] + 1, 2.4, 5)          # cổ lông
    # vạt chéo Mông Cổ: viền vàng từ vai phải xuống hông trái, khuy đồng
    _poly(ctx, [(sh[0] + 2, sh[1] + 1), (sh[0] + 10, sh[1] + 1), (hip[0] - 12, hip[1] + 22), (hip[0] - 4, hip[1] + 14)],
          trim, lw=1.0)
    _circle(ctx, sh[0] + 4, sh[1] + 12, 1.6, BRASS, lw=0.6)
    _seg(ctx, (hip[0] - 14, hip[1] + 4), (hip[0] + 14, hip[1] + 4), 3, shade(trim, 0.8), outline=False)
    _fur_edge(ctx, hip[0] - 16, hip[0] + 16, hip[1] + 24, 2.2, 6)     # gấu lông
    leg(p["legF"], pants)
    hF = arm(p["armF"], ROBE)
    if anim not in ("die", "dead"):                                   # dây trói cổ tay, võng xuống
        mid = ((hF[0] + hB[0]) / 2, (hF[1] + hB[1]) / 2 + 4)
        ctx.move_to(*hF); ctx.curve_to(mid[0] - 4, mid[1] + 4, mid[0] + 4, mid[1] + 4, *hB)
        ctx.set_line_cap(1); ctx.set_line_width(4.6); _c(ctx, OUTLINE); ctx.stroke_preserve()
        ctx.set_line_width(2.8); _c(ctx, ROPE_DK); ctx.stroke_preserve()
        ctx.set_line_width(1.8); _c(ctx, ROPE); ctx.stroke()
        _circle(ctx, mid[0], mid[1], 2.6, ROPE, lw=0.9)
    _head(ctx, head[0], head[1], 9.5, kit, expr, mouth)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    br = 1.5 * math.sin(TAU * ph)
    robe = [(-24, -40 + br), (24, -40 + br), (80, -22 + br), (94, 100), (-94, 100), (-80, -22 + br)]
    _grad_fill(ctx, robe, ROBE, lw=2.5)
    _fur_edge(ctx, -30, 30, -40 + br, 4.6, 6)                         # cổ lông
    _poly(ctx, [(10, -38 + br), (22, -38 + br), (-30, 96), (-46, 96)], trim, lw=1.5)   # vạt chéo viền vàng
    for i in range(3):
        _circle(ctx, 4 - i * 6, -10 + i * 32 + br * 0.5, 2.2, BRASS, lw=0.7)           # khuy đồng
    _seg(ctx, (-94, 46), (94, 46), 7, shade(trim, 0.8))               # thắt lưng
    _seg(ctx, (-94, 88), (94, 88), 12, FUR)
    for i in range(8):
        _circle(ctx, -88 + i * 25, 92, 5, FUR, lw=1.1)
    _poly(ctx, [(-14, -48 + br), (14, -48 + br), (20, -30), (-20, -30)], skin, lw=1.5)  # cổ
    for sx in (-1, 1):
        _sleeve(ctx, (sx * 46, -30 + br), (sx * 10, 40), 11, 9, ROBE)
        _circle(ctx, sx * 10, 44, 7, skin, lw=1.2)                    # bàn tay
    for i in range(2):
        y = 40 + i * 6
        _seg(ctx, (-14, y), (14, y - 3), 3.4, ROPE_DK, outline=False)
        _seg(ctx, (-14, y - 0.8), (14, y - 3.8), 2.0, ROPE, outline=False)
    _circle(ctx, 0, 42, 3.8, ROPE, lw=1.0)
    _head(ctx, 0, -74 + br, 30, kit, expr, mouth)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    ctx.save()
    if view == "bust":
        _bust(ctx, kit or {}, ph % 1.0, expr, mouth)
    else:
        _full(ctx, kit or {}, anim, ph % 1.0, expr, mouth)
    ctx.restore()
