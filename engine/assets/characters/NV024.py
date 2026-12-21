# -*- coding: utf-8 -*-
"""NV024 - Nghĩa binh núi Nưa (năm 248, khởi nghĩa). Lính trẻ, chân đất, khăn đỏ, cầm giáo.

Quy ước: view="full" gốc = điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
view="bust" gốc = giữa ngực, đầu cao khoảng 58 đơn vị.
Nguồn sáng: phía trên-trái, bóng đổ về phải.
Không đọc file, không mạng, không random toàn cục."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        pose, _weapon)

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

TAU = math.tau
META = {"id": "NV024", "ten": "Nghĩa binh núi Nưa", "height": 0.92}

# Lông mày (trong, ngoài): độ lệch theo biểu cảm
_BROW = {
    "neutral": (0.0, 0.0), "angry": (2.8, -1.8), "determined": (1.4, 0.9),
    "sad": (-2.2, 1.0), "shout": (-1.4, -1.8), "smile": (-0.4, -0.4), "fear": (-2.6, -1.6),
}
# Độ cong khóe miệng: +1 cười, -1 buồn
_CURL = {"smile": 1.0, "sad": -1.0, "angry": -0.5, "determined": -0.2}
DARK = (0.12, 0.07, 0.05)
LIP = (0.62, 0.22, 0.18)
WHITE = (0.96, 0.94, 0.90)
LIGHT = (1.0, 0.96, 0.88)


def _rgb(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _ln(ctx, pts, w, col):
    """Nét liền, đầu tròn."""
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _rgb(ctx, col)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _pal(kit):
    return {
        "skin": hex2rgb(kit.get("mau_da", "#C68E5A")),
        "cloth": hex2rgb(kit.get("mau_ao", "#8D4925")),
        "trim": hex2rgb(kit.get("mau_vien", "#E53935")),
        "red": hex2rgb(kit.get("mau_co", "#C62828")),
        "giap": hex2rgb(kit.get("mau_giap", "#6D4C41")),
        "belt": hex2rgb("#A04000"),
        "hair": (0.08, 0.06, 0.05),
    }


# ---------------------------------------------------------------- khuôn mặt
def _mouth(ctx, mode, expr, mx, my, c, k):
    """Khẩu hình tiếng Việt. k: hệ số cỡ (cận cảnh lớn hơn)."""
    if mode == "A":          # a, ă, â: mở rộng, lưỡi thấp
        r = (1.9 if expr == "shout" else 1.6) * k
        _circle(ctx, mx, my, r, LIP, outline=False)
        _circle(ctx, mx, my + 0.1 * k, r * 0.78, DARK, outline=False)
        _circle(ctx, mx, my + 0.8 * r * 0.5, r * 0.42, (0.75, 0.38, 0.36), outline=False)
    elif mode == "E":        # e, ê: mở vừa, dẹt ngang, có răng
        ctx.save(); ctx.translate(mx, my); ctx.scale(2.4 * k, 1.1 * k)
        ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
        _rgb(ctx, LIP); ctx.fill()
        ctx.save(); ctx.translate(mx, my); ctx.scale(2.0 * k, 0.6 * k)
        ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
        _rgb(ctx, DARK); ctx.fill()
        _poly(ctx, [(mx - 1.3 * k, my - 0.6 * k), (mx + 1.3 * k, my - 0.6 * k),
                    (mx + 1.1 * k, my - 0.05), (mx - 1.1 * k, my - 0.05)], WHITE, lw=0.2)
    elif mode == "I":        # i, y: môi giãn ngang, hẹp
        ctx.save(); ctx.translate(mx, my - 0.2 * c); ctx.scale(3.0 * k, 0.5 * k)
        ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
        _rgb(ctx, DARK); ctx.fill()
    elif mode == "O":        # o, ô, ơ: tròn, môi chu
        _circle(ctx, mx, my, 1.9 * k, LIP, outline=False)
        _circle(ctx, mx, my, 1.1 * k, DARK, outline=False)
        _circle(ctx, mx - 0.3 * k, my - 0.4 * k, 0.4 * k, (0.8, 0.5, 0.45), outline=False)
    elif mode == "U":        # u, ư: chu môi nhô về trước
        _circle(ctx, mx + 0.8 * k, my, 1.5 * k, LIP, outline=False)
        _circle(ctx, mx + 0.8 * k, my, 0.8 * k, DARK, outline=False)
    elif mode == "F":        # ph, v: răng trên chạm môi dưới
        ctx.save(); ctx.translate(mx, my + 0.4 * k); ctx.scale(2.0 * k, 0.8 * k)
        ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
        _rgb(ctx, LIP); ctx.fill()
        _poly(ctx, [(mx - 1.5 * k, my - 0.7 * k), (mx + 1.5 * k, my - 0.7 * k),
                    (mx + 1.3 * k, my + 0.1), (mx - 1.3 * k, my + 0.1)], WHITE, lw=0.25)
    else:                    # X: m, b, p - ngậm môi, khóe theo biểu cảm
        ctx.new_path()
        ctx.move_to(mx - 2.2 * k, my - 0.9 * c)
        ctx.curve_to(mx - 0.8 * k, my + 1.1 * c, mx + 0.8 * k, my + 1.1 * c, mx + 2.2 * k, my - 0.9 * c)
        ctx.set_line_cap(1); ctx.set_line_width(0.8 * k); _rgb(ctx, DARK); ctx.stroke()


def _head(ctx, cx, cy, u, P, expr, mouth, ph, fringe=0, close=1.0):
    """Đầu trong hệ cục bộ (bán kính 9.0), scale u. Ánh sáng trên-trái.
    fringe: 0 chỏm ngắn, 1 mái lệch, 2 mái ngang. close: độ lớn chi tiết mặt."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(u, u)
    skin = P["skin"]
    shadow = shade(skin, 0.7)
    # khối tóc sau + tai
    _circle(ctx, -1.6, 0.4, 9.6, P["hair"], lw=0.35)
    _circle(ctx, -4.6, 1.6, 2.0, shade(skin, 0.85), lw=0.35)
    # mặt + khối tối bên phải + vệt sáng trán
    _circle(ctx, 0, 0, 9.0, skin, lw=0.45)
    ctx.save(); ctx.arc(0, 0, 9.0, -0.9, 1.6); ctx.arc_negative(0, 0, 5.5, 1.6, -0.9); ctx.close_path()
    _rgb(ctx, shadow, 0.6); ctx.fill(); ctx.restore()
    _circle(ctx, -3.4, -4.2, 2.6, mix(skin, LIGHT, 0.4), outline=False)
    # tóc
    if fringe == 1:
        hair_pts = [(-8.8, -1.0), (-7.2, -6.6), (-3.0, -8.6), (2.6, -8.4), (6.8, -6.2),
                    (8.6, -2.6), (5.0, -4.0), (1.4, -4.6), (-2.6, -2.6), (-5.8, 0.4)]
    elif fringe == 2:
        hair_pts = [(-8.8, -2.5), (-6.0, -7.4), (0.0, -8.8), (6.0, -7.0), (8.6, -3.8),
                    (6.0, -4.6), (2.0, -6.0), (-2.4, -5.8), (-6.4, -3.0)]
    else:
        hair_pts = [(-8.8, -1.6), (-6.8, -7.0), (-1.6, -8.7), (3.6, -8.2), (7.6, -5.4),
                    (8.7, -2.0), (6.2, -3.8), (2.2, -4.8), (-2.2, -4.5), (-6.0, -2.2)]
    _poly(ctx, hair_pts, P["hair"], outline=False)
    _poly(ctx, [(-8.8, -3.0), (-6.0, -4.8), (-6.4, 2.6), (-8.6, 1.6)], P["hair"], outline=False)
    # khăn đỏ: đuôi bay + dải trán
    tw = math.sin(TAU * ph) * 1.3
    _poly(ctx, [(-8.5, -6.5), (-17.5, -7.5 + tw), (-19.5, -1.0 + tw), (-16.0, 1.8 + tw), (-9.0, -3.5)],
          P["red"], lw=0.35)
    _poly(ctx, [(-9.0, -7.5), (9.6, -8.8), (9.2, -4.2), (-9.2, -3.0)], P["red"], lw=0.45)
    _ln(ctx, [(-8.0, -6.2), (9.0, -7.6)], 0.4, P["trim"])
    _circle(ctx, -9.2, -5.2, 1.0, P["trim"], outline=False)

    # lông mày (đậm hơn) + mắt có lòng trắng, đồng tử, điểm sáng
    by = -4.4
    bi, bo = _BROW.get(expr, _BROW["neutral"])
    for ex in (1.8, 5.2):
        if expr == "smile":
            ctx.new_path()
            ctx.arc(ex, -0.4, 1.2, math.pi * 1.15, math.pi * 1.85)
            ctx.set_line_width(0.6); _rgb(ctx, DARK); ctx.stroke()
        else:
            r = 1.5 if expr in ("shout", "fear") else (0.85 if expr == "determined" else 1.2)
            ry = r * (0.55 if expr in ("determined", "angry") else 1.0)
            ctx.save(); ctx.translate(ex, -1.3); ctx.scale(1.0, ry / r)
            ctx.arc(0, 0, r, 0, TAU); ctx.restore()
            _rgb(ctx, WHITE); ctx.fill()
            _circle(ctx, ex + 0.25, -1.3, r * 0.6, DARK, outline=False)
            _circle(ctx, ex + 0.5, -1.7, 0.32, WHITE, outline=False)
        _ln(ctx, [(ex - 1.8, by + bo), (ex + 1.8, by + bi)], 0.9, DARK)

    # mũi: sống sáng + cánh tối (khối, không chỉ một nét)
    _ln(ctx, [(5.6, -1.2), (7.4, 1.6), (6.2, 2.7)], 0.5, shade(skin, 0.66))
    _circle(ctx, 5.2, 2.8, 0.45, shade(skin, 0.58), outline=False)
    _ln(ctx, [(2.9, 7.4), (6.2, 7.8)], 0.35, shade(skin, 0.75))

    # khẩu hình
    mx, my = 4.6, 4.6
    c = _CURL.get(expr, 0.0)
    mode = mouth
    if expr in ("shout", "fear") and mouth == "X":
        mode = "A"
    _mouth(ctx, mode, expr, mx, my, c, close)
    ctx.restore()


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth, P):
    p = pose(anim, ph, "thrust")
    cloth, skin, giap = P["cloth"], P["skin"], P["giap"]
    pants = shade(cloth, 0.68)
    # bóng đổ dưới chân: hai lớp (lõi đậm, quầng mềm) đổ về phải
    ctx.save(); ctx.translate(18, 0); ctx.scale(1, 0.15); ctx.arc(0, 0, 46, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.18); ctx.fill()
    ctx.save(); ctx.translate(12, 0); ctx.scale(1, 0.09); ctx.arc(0, 0, 30, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.32); ctx.fill()

    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    bob = p["bob"]
    hip = (0, -50 - bob)
    lean = p["lean"]
    twist = 3.0 * math.sin(TAU * ph) if anim in ("walk", "run") else 0.0
    sh = _pt(hip, 180 + lean, 27)
    sh = (sh[0] + twist, sh[1])
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 23)
        f = _pt(k, lg[0] - lg[1], 22)
        _ln(ctx, [hip, k], 9, col)
        _ln(ctx, [k, f], 7.5, skin)
        dx, dy = f[0] - k[0], f[1] - k[1]
        L = math.hypot(dx, dy) or 1.0
        pr = (-dy / L, dx / L)
        for t in (0.4, 0.75):
            m = mix(k, f, t)
            _ln(ctx, [(m[0] - pr[0] * 3.6, m[1] - pr[1] * 3.6), (m[0] + pr[0] * 3.6, m[1] + pr[1] * 3.6)], 1.6, giap)
        _poly(ctx, [(f[0] - 3, f[1] - 1.5), (f[0] + 7, f[1] - 1.5), (f[0] + 8, f[1] + 1.5), (f[0] - 3, f[1] + 2)],
              shade(skin, 0.95), lw=1.2)

    def arm(a, col, root):
        e = _pt(root, a[0], 14)
        h = _pt(e, a[0] + a[1], 14)
        _ln(ctx, [root, e], 7.0, OUTLINE)
        _ln(ctx, [root, e], 5.8, col)
        _ln(ctx, [e, h], 6.0, OUTLINE)
        _ln(ctx, [e, h], 4.8, col)
        _circle(ctx, h[0], h[1], 2.7, skin, lw=1)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], shade(cloth, 0.8), (sh[0] - 4 * n[0], sh[1] - 2))
    leg(p["legB"], shade(pants, 0.85))
    # thân: vai rộng, eo thon, mảng sáng-tối theo nguồn trên-trái
    torso = [(hip[0] - 9 * n[0], hip[1] - 9 * n[1]), (hip[0] + 9 * n[0], hip[1] + 9 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _poly(ctx, torso, cloth)
    _poly(ctx, [(hip[0] + 3 * n[0], hip[1] + 3 * n[1]), (hip[0] + 9 * n[0], hip[1] + 9 * n[1]),
                (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] + 3 * n[0], sh[1] + 3 * n[1])],
          shade(cloth, 0.76), outline=False)
    _poly(ctx, [(sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (sh[0] - 1 * n[0], sh[1] - 1 * n[1]),
                (hip[0] - 4 * n[0], hip[1] - 4 * n[1]), (hip[0] - 8 * n[0], hip[1] - 8 * n[1])],
          mix(cloth, LIGHT, 0.2), outline=False)
    _ln(ctx, [(sh[0] - 6 * n[0], sh[1] - 6 * n[1]), (sh[0] + 6 * n[0], sh[1] + 6 * n[1])], 2.0, P["trim"])
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    _ln(ctx, [(mid[0] - 10 * n[0], mid[1] - 10 * n[1]), (mid[0] + 10 * n[0], mid[1] + 10 * n[1])], 3.2, P["belt"])
    _poly(ctx, [(mid[0] + 1, mid[1] - 2), (mid[0] + 4, mid[1] - 2), (mid[0] + 4, mid[1] + 2), (mid[0] + 1, mid[1] + 2)],
          (0.85, 0.7, 0.3), lw=0.6)
    leg(p["legF"], pants)
    _head(ctx, head[0], head[1], 0.95, P, expr, mouth, ph, fringe=1)
    hF, aF = arm(p["armF"], cloth, (sh[0] + 4 * n[0], sh[1] + 1))
    _weapon_if(ctx, "spear", hF, aF, kit, 0, ph)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, expr, mouth, ph, P):
    cloth, skin = P["cloth"], P["skin"]
    breath = 1.2 * math.sin(TAU * ph)
    ctx.save(); ctx.translate(6, 62); ctx.scale(1, 0.12); ctx.arc(0, 0, 66, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.22); ctx.fill()
    # thân trước (vẽ trước để tay gắn vào vai)
    _poly(ctx, [(-50, -16 + breath), (50, -16 + breath), (56, 30), (60, 60), (-60, 60), (-56, 30)], cloth, lw=2)
    _poly(ctx, [(12, -14 + breath), (50, -14 + breath), (56, 30), (60, 60), (14, 60)], shade(cloth, 0.78), outline=False)
    _poly(ctx, [(-44, -14 + breath), (-14, -14 + breath), (-18, 10), (-40, 18)], mix(cloth, LIGHT, 0.18), outline=False)
    # vai khối: đường cong từ cổ xuống vai hai bên
    _ln(ctx, [(-48, -14 + breath), (-40, -26 + breath)], 0.8, shade(cloth, 0.6))
    for xx in (-30, 28):
        _ln(ctx, [(xx, 2), (xx + 2, 28), (xx + 1, 46)], 1.0, shade(cloth, 0.68))
    # tay trái (hông bên trái): khuỷu gập, nắm đấm dưới
    sh_l = (-46, -6 + breath)
    el = (-62, 16 + breath)
    hd = (-56, 40 + breath)
    _ln(ctx, [sh_l, el, hd], 15, OUTLINE)
    _ln(ctx, [sh_l, el, hd], 13, shade(cloth, 0.88))
    _ln(ctx, [sh_l, el], 3.5, mix(cloth, LIGHT, 0.22))
    _circle(ctx, hd[0], hd[1] + 4, 7.0, skin, lw=1.5)
    # cổ + cổ áo đỏ + thắt lưng
    _poly(ctx, [(-9, -32), (9, -32), (10, -16 + breath), (-10, -16 + breath)], skin, lw=1.5)
    _poly(ctx, [(4, -30), (9, -30), (10, -18 + breath), (5, -18 + breath)], shade(skin, 0.75), outline=False)
    _poly(ctx, [(-16, -17 + breath), (16, -17 + breath), (0, 12 + breath)], P["trim"], lw=1.2)
    _poly(ctx, [(-10, -17 + breath), (10, -17 + breath), (0, 6 + breath)], shade(cloth, 0.7), outline=False)
    _ln(ctx, [(-54, 40), (56, 40)], 6.0, P["belt"])
    # tay phải: giơ khi giận/hô/quyết, buông khi khác
    sh_r = (46, -6 + breath)
    if expr in ("angry", "shout", "determined"):
        lift = -8 * abs(math.sin(TAU * ph)) if expr == "shout" else 0
        el_r, fist = (68, -14), (60, -38 + lift)
    else:
        el_r, fist = (70, 12), (60, 34)
    _ln(ctx, [sh_r, el_r, fist], 15, OUTLINE)
    _ln(ctx, [sh_r, el_r, fist], 13, cloth)
    _ln(ctx, [sh_r, el_r], 3.5, shade(cloth, 0.6))
    _circle(ctx, fist[0], fist[1] - 4, 7.2, skin, lw=1.5)
    # đầu lớn hơn, mặt chi tiết hơn
    _head(ctx, 0, -58 + breath, 3.1, P, expr, mouth, ph, fringe=0, close=1.6)


# ---------------------------------------------------------------- API
def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ NV024. view: full|bust; anim: idle|walk|run|attack; expr: _BROW; mouth: X,A,E,I,O,U,F."""
    if expr not in _BROW:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    P = _pal(kit or {})
    ctx.save()
    if view == "bust":
        _bust(ctx, kit or {}, expr, mouth, ph % 1.0, P)
    else:
        h = META["height"]
        ctx.scale(h, h)
        _full(ctx, kit or {}, anim, ph % 1.0, expr, mouth, P)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
