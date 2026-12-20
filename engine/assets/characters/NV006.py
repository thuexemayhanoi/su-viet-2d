# -*- coding: utf-8 -*-
"""NV006 - Rùa vàng Kim Quy (linh vật, thần giúp nước). Cutout 2D bằng cairo.
view="full": toàn thân, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
Kim Quy không mặc kit (bible ghi "-"), nên tham số kit bị bỏ qua.
Ánh sáng: một nguồn chính ở phía trên bên trái; mảng tối đổ về phải-dưới."""
import math
import random
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV006", "ten": "Rùa vàng Kim Quy", "height": 1.0}

TAU = math.tau
GOLD = hex2rgb("#FFD700")
GOLD_D = shade(GOLD, 0.7)
GOLD_L = mix(GOLD, (1.0, 0.97, 0.80), 0.55)
SNOUT = mix(GOLD, (1.0, 0.97, 0.80), 0.35)
CREAM = (1.0, 0.97, 0.80)
DARK = (0.12, 0.08, 0.05)
FLESH = (0.75, 0.35, 0.32)
CHEEK = (0.95, 0.42, 0.30)

_rng = random.Random(6)  # hạt cố định, không dùng random toàn cục
_SPARK = [(_rng.uniform(0, TAU), _rng.uniform(0.85, 1.2), _rng.random()) for _ in range(7)]

_HEX_CACHE = {}


def _hex_edges(rx, ry):
    """Cạnh lục giác (đã khử trùng cạnh chung) cho mai elip rx, ry; tính một lần rồi nhớ."""
    key = (round(rx), round(ry))
    if key in _HEX_CACHE:
        return _HEX_CACHE[key]
    R = 10.0
    dx, dy = 1.5 * R, math.sqrt(3) * R
    verts = [(R * math.cos(math.pi / 3 * k), R * math.sin(math.pi / 3 * k)) for k in range(6)]
    seen = set()
    edges = []
    for i in range(-8, 9):
        for j in range(-6, 7):
            hx = i * dx
            hy = j * dy + (dy / 2 if i % 2 else 0)
            pts = [(hx + vx, hy + vy) for vx, vy in verts]
            for k in range(6):
                a, b = pts[k], pts[(k + 1) % 6]
                if ((a[0] / rx) ** 2 + (a[1] / ry) ** 2 > 1.2 and
                        (b[0] / rx) ** 2 + (b[1] / ry) ** 2 > 1.2):
                    continue
                ka = (round(a[0], 1), round(a[1], 1))
                kb = (round(b[0], 1), round(b[1], 1))
                ek = (ka, kb) if ka < kb else (kb, ka)
                if ek in seen:
                    continue
                seen.add(ek)
                edges.append((a, b))
    _HEX_CACHE[key] = edges
    return edges


# Biểu cảm: độ mí trên (trái, phải), độ chân mày (trái, phải)
LID = {"neutral": (-0.9, -0.9), "angry": (-0.9, -0.1), "determined": (-0.55, -0.55),
       "sad": (-0.1, -0.9), "shout": (-1.1, -1.1), "fear": (-1.25, -1.25),
       "smile": (-0.3, -0.3)}
BROW = {"neutral": (-14, -14), "angry": (-13, -5), "determined": (-12, -12),
        "sad": (-8, -16), "shout": (-17, -17), "smile": (-15, -16), "fear": (-19, -19)}
CORN = {"smile": 3.5, "sad": -3.5, "angry": -1.5}
# Khẩu hình tiếng Việt: (bán kính ngang, bán kính dọc)
MOUTH_SPEC = {"A": (8, 8), "E": (9, 5), "I": (11, 2.2), "O": (5.5, 6.5), "U": (3.4, 3.4),
              "F": (8, 3), "W": (6.5, 4.5), "T": (7, 3.5), "N": (7, 2.5)}


def _col(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ellpath(ctx, cx, cy, rx, ry):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _ell(ctx, cx, cy, rx, ry, rgb, outline=True, lw=2.0, a=1.0):
    _ellpath(ctx, cx, cy, rx, ry)
    _col(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _col(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _glow(ctx, cx, cy, r, k):
    """Vầng sáng vàng phát ra từ mai (mờ dần, không lan quá rộng)."""
    if k <= 0.02:
        return
    g = cairo.RadialGradient(cx, cy, r * 0.25, cx, cy, r)
    g.add_color_stop_rgba(0.0, 1.0, 0.95, 0.5, min(0.5, 0.45 * k))
    g.add_color_stop_rgba(0.5, 1.0, 0.85, 0.3, min(0.25, 0.2 * k))
    g.add_color_stop_rgba(1.0, 1.0, 0.8, 0.2, 0.0)
    ctx.new_path()
    ctx.set_source(g)
    ctx.rectangle(cx - r, cy - r, 2 * r, 2 * r)
    ctx.fill()


def _shell(ctx, cx, cy, rx, ry):
    """Mai rùa: ánh sáng từ trên trái, lục giác gom một path, bóng đổ phải-dưới."""
    g = cairo.RadialGradient(cx - rx * 0.4, cy - ry * 0.5, ry * 0.1, cx, cy, rx * 1.15)
    g.add_color_stop_rgb(0.0, *GOLD_L)
    g.add_color_stop_rgb(0.5, *GOLD)
    g.add_color_stop_rgb(1.0, *GOLD_D)
    _ellpath(ctx, cx, cy, rx, ry)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    ctx.new_path()
    for a, b in _hex_edges(rx, ry):
        ctx.move_to(cx + a[0], cy + a[1])
        ctx.line_to(cx + b[0], cy + b[1])
    ctx.set_line_width(1.4)
    _col(ctx, GOLD_D, 0.9)
    ctx.stroke()
    # bóng đổ: nửa phải-dưới tối đi (nguồn sáng trên trái)
    sh = cairo.LinearGradient(cx - rx, cy - ry, cx + rx, cy + ry)
    sh.add_color_stop_rgba(0.0, 0, 0, 0, 0.0)
    sh.add_color_stop_rgba(0.55, 0, 0, 0, 0.0)
    sh.add_color_stop_rgba(1.0, 0.25, 0.12, 0.0, 0.45)
    ctx.set_source(sh)
    ctx.rectangle(cx - rx, cy - ry, 2 * rx, 2 * ry)
    ctx.fill()
    # đốm sáng chính (phản chiếu nguồn trên trái)
    _ell(ctx, cx - rx * 0.35, cy - ry * 0.45, rx * 0.22, ry * 0.12, CREAM, outline=False, a=0.5)
    ctx.restore()
    _ellpath(ctx, cx, cy, rx, ry)
    ctx.set_line_width(2.5)
    _col(ctx, OUTLINE)
    ctx.stroke()


def _eye(ctx, ex, ey, rx, ry, expr):
    if expr == "smile":  # mắt híp cười
        ctx.new_path()
        ctx.arc(ex, ey + 3, rx, math.pi * 1.15, math.pi * 1.85)
        ctx.set_line_width(2.8)
        _col(ctx, DARK)
        ctx.set_line_cap(1)
        ctx.stroke()
        return
    if expr == "fear":
        ry *= 1.25
    elif expr in ("determined", "angry"):
        ry *= 0.75
    _ell(ctx, ex, ey, rx, ry, CREAM, lw=1.6)
    _ell(ctx, ex + 1.2, ey + 0.5, rx * 0.58, ry * 0.74, DARK, outline=False)  # đồng tử
    _circle(ctx, ex + 2.4, ey - 1.8, 1.5, (1, 1, 1), outline=False)           # phản quang
    L, R = LID.get(expr, LID["neutral"])
    _seg(ctx, (ex - rx * 1.05, ey + ry * L), (ex + rx * 1.05, ey + ry * R), 2.8, DARK, outline=False)


def _mouth(ctx, m, expr):
    mx, my = 24.0, 17.0
    if expr == "shout" and m == "X":
        m = "A"
    if m == "X":  # môi khép (m, b, p)
        k = CORN.get(expr, 0.0)
        ctx.new_path()
        ctx.move_to(mx - 12, my - k)
        ctx.curve_to(mx - 4, my + 2, mx + 4, my + 2, mx + 12, my - k)
        ctx.set_line_width(3.2)
        ctx.set_line_cap(1)
        _col(ctx, DARK)
        ctx.stroke()
        return
    rx, ry = MOUTH_SPEC.get(m, (8, 6))
    if expr == "shout":
        rx, ry = rx * 1.1, ry * 1.35
    if m == "U":  # môi chu ra
        _ell(ctx, mx - 1, my, rx + 2.5, ry + 2.5, GOLD_D, lw=1.2)
    _ell(ctx, mx, my, rx, ry, DARK, lw=1.2)
    if m in ("A", "E", "O", "F", "W"):  # lưỡi
        _ell(ctx, mx, my + ry * 0.5, rx * 0.6, ry * 0.35, FLESH, outline=False)
    if m == "F":  # môi dưới chạm răng trên
        _seg(ctx, (mx - 7, my - ry + 0.5), (mx + 7, my - ry + 0.5), 2, CREAM, outline=False)
    if m == "N":  # răng cắn nhẹ
        _seg(ctx, (mx - 4, my - 1), (mx + 4, my - 1), 1.6, CREAM, outline=False)


def _head(ctx, expr, mouth):
    """Đầu rùa quanh tâm (0,0), cao ~60. Ánh sáng trên trái, bóng dưới phải."""
    _ell(ctx, 0, 0, 34, 28, GOLD_D)
    _ell(ctx, -3, -4, 31, 25, GOLD)
    _ell(ctx, -12, -14, 10, 6, GOLD_L, outline=False, a=0.75)   # đốm sáng
    ctx.set_line_width(1.4); _col(ctx, GOLD_D)
    ctx.new_path(); ctx.arc(-12, 12, 9, math.pi * 0.2, math.pi * 0.7); ctx.stroke()
    # mõm rùa: tròn, hàm trên cong xuống, hàm dưới ôm sát
    _ell(ctx, 22, 5, 16, 12, SNOUT)
    ctx.new_path()
    ctx.move_to(8, 12); ctx.curve_to(18, 18, 30, 17, 38, 10)
    ctx.set_line_width(2.2); _col(ctx, GOLD_D); ctx.stroke()
    _circle(ctx, 33, -1, 1.9, DARK, outline=False)              # lỗ mũi
    _circle(ctx, 38, 1.5, 1.9, DARK, outline=False)
    if expr in ("angry", "shout", "determined"):                # hai má đỏ khi nóng giận
        _ell(ctx, 10, 8, 4, 2.6, CHEEK, outline=False, a=0.55)
    if expr in ("smile", "fear", "sad"):
        _ell(ctx, 8, 4, 3.5, 2.4, CHEEK, outline=False, a=0.45)
    b1, b2 = BROW.get(expr, BROW["neutral"])
    _eye(ctx, 13, -10, 6.8, 6.4, expr)                          # mắt xa
    _seg(ctx, (13 - 7, -10 + b1 * 0.8), (13 + 7, -10 + b2 * 0.8), 3.0, DARK, outline=False)
    _eye(ctx, -3, -7, 8.4, 7.8, expr)                           # mắt gần to hơn
    _seg(ctx, (-3 - 9, -7 + b1), (-3 + 9, -7 + b2), 3.8, DARK, outline=False)
    _mouth(ctx, mouth, expr)


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(bob=0.0, amp=0.0, lift=0.0, head_dx=0.0, head_dy=1.5 * s,
             glow=0.75 + 0.25 * s, flash=0.0, rot=0.0, lean=0.0)
    if anim == "walk":
        p.update(bob=2.0 * abs(s), amp=9.0, lift=5.0, lean=1.5 * s)
    elif anim == "run":
        p.update(bob=4.0 * abs(s), amp=16.0, lift=9.0, head_dy=2.5 * s, lean=3.0 * s)
    elif anim == "attack":
        lunge = math.sin(math.pi * min(1.0, ph / 0.6)) if ph < 0.6 else 0.0
        p.update(head_dx=18.0 * lunge, glow=0.8 + 0.2 * s + 0.6 * lunge,
                 flash=1.0 if lunge > 0.6 else 0.0, lean=-4.0 * lunge)
    elif anim == "die":
        r = min(1.0, ph * 1.3)
        p.update(rot=180.0 * r, glow=0.75 * (1 - r), head_dy=8.0 * r)
    elif anim == "dead":
        p.update(rot=180.0, glow=0.12, head_dy=8.0)
    return p


def _leg(ctx, top, foot, col):
    _seg(ctx, top, foot, 14, col)
    _ell(ctx, foot[0] + 4, foot[1], 9, 5, col)
    for dy in (-2.5, 0.0, 2.5):  # móng vuốt
        _seg(ctx, (foot[0] + 9, foot[1] + dy), (foot[0] + 12, foot[1] + dy * 1.2), 1.4, DARK, outline=False)


def _sparkles(ctx, ph, k):
    if k < 0.3:
        return
    for ang, r, seed in _SPARK:
        a = ang + TAU * ph * 0.5
        x = 115 * r * math.cos(a)
        y = -62 + 72 * r * math.sin(a)
        size = 1.4 + 1.2 * (0.5 + 0.5 * math.sin(TAU * ph * 2 + seed * TAU))
        _circle(ctx, x, y, size, CREAM, outline=False)


def _full(ctx, anim, ph, expr, mouth):
    p = _pose(anim, ph)
    cx, cy = 0.0, -62.0
    _ell(ctx, 8, 0, 96, 9, (0.05, 0.03, 0.02), outline=False, a=0.38)  # bóng đất lệch phải
    ctx.save()
    ctx.translate(0, -p["bob"])
    ctx.translate(cx, cy)
    ctx.rotate(math.radians(p["rot"]))
    ctx.translate(-cx, -cy)
    _glow(ctx, cx, cy, 130, p["glow"] + 0.6 * p["flash"])

    def foot(base, off):
        a = TAU * (ph + off)
        return (base + p["amp"] * math.sin(a), -5 - p["lift"] * max(0.0, -math.cos(a)))

    far = shade(GOLD, 0.6)                     # chi tiết ở xa tối hơn
    _leg(ctx, (-36, -34), foot(-52, 0.5), far)
    _leg(ctx, (36, -34), foot(40, 0.5), far)
    _seg(ctx, (-58, -68), (-80, -62 + p["head_dy"] * 0.2), 8, GOLD_D)   # đuôi
    _leg(ctx, (-34, -34), foot(-44, 0.0), GOLD)
    _shell(ctx, cx, cy, 62, 44)
    _leg(ctx, (34, -34), foot(46, 0.0), GOLD)
    hx = 92 + p["head_dx"]
    hy = -84 + p["head_dy"] + p["lean"]
    _seg(ctx, (46, -70), (hx - 4, hy + 2), 22, GOLD)
    _seg(ctx, (46, -62), (hx - 6, hy + 10), 6, GOLD_D, outline=False)  # bóng dưới cổ
    ctx.save()
    ctx.translate(hx, hy)
    ctx.scale(0.78, 0.78)
    _head(ctx, expr, mouth)
    ctx.restore()
    if p["flash"] > 0:  # tia sáng khi tấn công
        mxp, myp = hx + 30, hy + 4
        g = cairo.LinearGradient(mxp, myp, mxp + 120, myp)
        g.add_color_stop_rgba(0, 1, 0.97, 0.6, 0.8)
        g.add_color_stop_rgba(1, 1, 0.85, 0.3, 0.0)
        ctx.new_path()
        ctx.move_to(mxp, myp - 3)
        ctx.line_to(mxp + 120, myp - 14)
        ctx.line_to(mxp + 120, myp + 14)
        ctx.line_to(mxp, myp + 3)
        ctx.close_path()
        ctx.set_source(g)
        ctx.fill()
    _sparkles(ctx, ph, p["glow"])
    ctx.restore()


def _bust(ctx, expr, mouth, ph):
    s = math.sin(TAU * ph)
    _ell(ctx, -10, 62, 92, 8, (0.05, 0.03, 0.02), outline=False, a=0.32)  # bóng đổ dưới
    _glow(ctx, 10, -48, 100, 0.7 + 0.25 * s)
    _shell(ctx, -20, 14, 80, 44)                      # mai phía sau vai
    _seg(ctx, (0, -14), (8, -36), 26, GOLD)           # cổ
    _seg(ctx, (4, -16), (10, -34), 6, GOLD_D, outline=False)
    ctx.save()
    ctx.translate(12, -50 + 1.5 * s)
    _head(ctx, expr, mouth)
    ctx.restore()
    _sparkles(ctx, ph, 0.75 + 0.25 * s)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Kim Quy. view: 'full' | 'bust'; expr: neutral, angry, determined, sad, shout, fear, smile;
    mouth: X (m/b/p), A, E, I, O, U, F, W, T, N."""
    ph = ph % 1.0
    if view == "bust":
        _bust(ctx, expr, mouth, ph)
    else:
        _full(ctx, anim, ph, expr, mouth)
