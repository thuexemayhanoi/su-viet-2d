# -*- coding: utf-8 -*-
"""NV043 - Phu gánh vải (dân phu Việt, gầy, áo nâu rách, nón lá, gánh đòn gánh với hai bó vải).

Cắt giấy 2D bằng cairo. view="full": gốc = điểm chạm đất, mặt quay sang phải.
view="bust": gốc giữa ngực, đầu cao khoảng 60 đơn vị.
Chỉ dùng math, cairo và các hàm tiện ích của engine.rig."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV043", "ten": "Phu gánh vải", "height": 0.95}
TAU = math.tau
MAIN = "#A0522D"
DARK = (0.12, 0.07, 0.05)
PUPIL = (0.08, 0.05, 0.03)
MOUTH_IN = (0.30, 0.09, 0.06)
LEAF = (0.80, 0.67, 0.42)
BAMBOO = (0.62, 0.55, 0.28)
ROPE = (0.35, 0.25, 0.12)

# khẩu hình tiếng Việt: (nửa rộng, cao mở, răng trên?) theo đơn vị R
VISEME = {
    "X": (0.13, 0.00, False),   # ngậm: m, b, p
    "A": (0.18, 0.40, False),   # a, ă, â
    "E": (0.21, 0.22, False),   # e, ê
    "I": (0.24, 0.08, False),   # i, y
    "O": (0.11, 0.30, False),   # o, ô, ơ
    "U": (0.09, 0.20, False),   # u, ư
    "F": (0.17, 0.10, True),    # ph, v
}

# inner: hạ đầu mày trong; lift: nâng mày; eye: độ mở; bend: khóe miệng; open: mở miệng thêm
EXPR = {
    "neutral":    dict(inner=0.0,  lift=0.0,  eye=1.0,  bend=0.0,  open=0.0,  smile=False),
    "angry":      dict(inner=1.0,  lift=-0.3, eye=0.55, bend=-0.8, open=0.0,  smile=False),
    "determined": dict(inner=0.55, lift=-0.1, eye=0.7,  bend=0.0,  open=0.0,  smile=False),
    "sad":        dict(inner=-0.9, lift=0.4,  eye=0.85, bend=-1.0, open=0.0,  smile=False),
    "shout":      dict(inner=-0.4, lift=0.6,  eye=1.4,  bend=0.0,  open=0.45, smile=False),
    "smile":      dict(inner=-0.1, lift=0.05, eye=0.55, bend=1.0,  open=0.0,  smile=True),
    "fear":       dict(inner=-1.0, lift=0.8,  eye=1.5,  bend=-0.3, open=0.20, smile=False),
}


def _rot(x, y, a):
    c, s = math.cos(a), math.sin(a)
    return (x * c - y * s, x * s + y * c)


def _add(o, v):
    return (o[0] + v[0], o[1] + v[1])


def _clip_shade(ctx, body_pts, shadow_pts, rgb):
    ctx.save()
    ctx.move_to(*body_pts[0])
    for p in body_pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.clip()
    _poly(ctx, shadow_pts, rgb, outline=False)
    ctx.restore()


def _head_shade(ctx, hx, hy, R, skin):
    """Nguồn sáng trên-trái: bóng ở phải-dưới, vùng sáng trán-trái."""
    ctx.save()
    ctx.arc(hx, hy, R, 0, TAU)
    ctx.clip()
    _circle(ctx, hx + 0.46 * R, hy + 0.30 * R, R * 1.05, shade(skin, 0.72), outline=False)
    _circle(ctx, hx - 0.38 * R, hy - 0.42 * R, 0.30 * R, mix(skin, (1, 1, 1), 0.2), outline=False)
    ctx.restore()


def _arm(ctx, s, h, cloth, skin, dark=False):
    """Tay áo côn ở khuỷu, cẳng tay gầy trần, bàn tay tròn có ngón gợi ý."""
    e = _add(((s[0] + h[0]) / 2, (s[1] + h[1]) / 2), (0, 4))
    c = shade(cloth, 0.72) if dark else cloth
    k = shade(skin, 0.78) if dark else skin
    _seg(ctx, s, e, 8.0, c)
    _seg(ctx, e, h, 5.0, k)
    _seg(ctx, _add(e, (0, 0)), _add(e, (0, 0)), 1, c, outline=False)
    _circle(ctx, h[0], h[1], 3.4, k, lw=1)
    _seg(ctx, (h[0] - 1, h[1] + 2), (h[0] + 2, h[1] + 3), 1.0, shade(k, 0.7), outline=False)


def _leg(ctx, hip, ang, pants, skin, dark=False):
    k = _pt(hip, ang[0], 24)
    f = _pt(k, ang[0] - ang[1], 22)
    pc = shade(pants, 0.8) if dark else pants
    sc = shade(skin, 0.78) if dark else skin
    _seg(ctx, hip, k, 9.5, pc)
    _circle(ctx, k[0], k[1], 4.4, pc, outline=False)
    _seg(ctx, k, f, 6.0, sc)
    _poly(ctx, [(f[0] - 3, f[1] - 2), (f[0] + 8, f[1] - 1.5), (f[0] + 8, f[1] + 3), (f[0] - 3, f[1] + 3)],
          shade(sc, 0.7), lw=1)


def _bundle(ctx, c, ang, col, trim, hang_from=None):
    if hang_from is not None:
        _seg(ctx, hang_from, c, 1.6, ROPE)
    hw, hh = 11, 13
    pts = [_add(c, _rot(dx, dy, ang)) for dx, dy in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]
    _poly(ctx, pts, col, lw=1.6)
    base = [_add(c, _rot(-hw, hh * 0.55, ang)), _add(c, _rot(hw, hh * 0.55, ang)), pts[2], pts[3]]
    _poly(ctx, base, shade(col, 0.72), outline=False)
    for i in (-6, 0, 6):
        _seg(ctx, _add(c, _rot(-hw + 2, i, ang)), _add(c, _rot(hw - 2, i, ang)), 1.2, trim, outline=False)
    _circle(ctx, (pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2 - 1, 2.2, shade(col, 0.8), lw=1)


def _hat(ctx, hx, hy, R, trim):
    """Nón lá: vành rộng, chóp nhọn, vành cong lộ trán."""
    W = 1.45 * R
    by = hy - 0.92 * R
    H = 0.80 * W
    _poly(ctx, [(hx - 0.8 * R, by + 0.2 * R), (hx + 0.8 * R, by + 0.2 * R),
                (hx + 0.7 * R, by + 0.36 * R), (hx - 0.7 * R, by + 0.36 * R)],
          (0.45, 0.32, 0.22), outline=False)
    _poly(ctx, [(hx - W * 0.95, by), (hx, by - H), (hx + W * 0.95, by)], LEAF, lw=1.8)
    _seg(ctx, (hx, by - H), (hx - 0.5 * W, by), 0.9, shade(LEAF, 0.7), outline=False)
    _seg(ctx, (hx, by - H), (hx + 0.5 * W, by), 0.9, shade(LEAF, 0.7), outline=False)
    ctx.save()
    ctx.translate(hx, by)
    ctx.scale(1.0, 0.30)
    ctx.arc(0, 0, W, 0, TAU)
    ctx.restore()
    ctx.set_source_rgb(*LEAF)
    ctx.fill_preserve()
    ctx.set_line_width(1.8)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    _seg(ctx, (hx - W * 0.75, by - 0.5), (hx + W * 0.75, by - 0.5), max(1.0, 0.12 * R), trim, outline=False)


def _eye(ctx, x, y, R, e, lw, side):
    """Mắt có lòng trắng, đồng tử, mí trên dày. side=-1 trái, +1 phải."""
    if e["smile"]:
        ctx.new_path()
        ctx.arc(x, y + 0.05 * R, 0.15 * R, math.pi * 1.15, math.pi * 1.85)
        ctx.set_line_width(max(1.4, lw * 1.6))
        ctx.set_source_rgb(*DARK)
        ctx.stroke()
        return
    rx = 0.15 * R
    ry = max(0.06 * R, 0.13 * R * e["eye"])
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgb(0.97, 0.95, 0.90)
    ctx.fill_preserve()
    ctx.set_line_width(max(0.8, lw * 0.6))
    ctx.set_source_rgb(*DARK)
    ctx.stroke()
    pr = min(0.10 * R, ry * 0.8)
    _circle(ctx, x + 0.03 * R * side, y + 0.02 * R, max(1.1, pr), PUPIL, outline=False)
    ctx.set_line_width(max(1.6, lw * 1.9))
    ctx.set_source_rgb(*DARK)
    ctx.move_to(x - rx * 1.05, y - ry * 0.45)
    ctx.line_to(x + rx * 1.05, y - ry * 0.45)
    ctx.stroke()


def _brow(ctx, p0, p1, lw):
    ctx.set_line_width(lw * 2.0)
    ctx.set_source_rgb(*DARK)
    ctx.move_to(*p0)
    ctx.line_to(*p1)
    ctx.stroke()


def _mouth(ctx, cx, cy, R, mouth, expr):
    e = EXPR.get(expr, EXPR["neutral"])
    mw, mh, teeth = VISEME.get(mouth, VISEME["X"])
    mh = max(mh, e["open"])
    mx, my = cx + 0.26 * R, cy + 0.44 * R
    bend = e["bend"] * 0.18 * R
    mw = max(mw, 0.16)
    L = (mx - mw * R, my - bend)
    Rt = (mx + mw * R, my - bend)
    lw = max(1.1, 0.10 * R)
    if mh <= 0.01:
        ctx.set_line_width(lw * (1.5 if expr == "angry" else 1.1))
        ctx.set_source_rgb(*DARK)
        ctx.move_to(*L)
        ctx.curve_to(mx - mw * R * 0.4, my - bend * 0.5 + 0.03 * R,
                     mx + mw * R * 0.4, my - bend * 0.5 + 0.03 * R, *Rt)
        ctx.stroke()
        if mouth == "X":
            _seg(ctx, (mx - 0.03 * R, my + 0.08 * R), (mx + 0.03 * R, my + 0.08 * R), lw * 0.8, DARK, outline=False)
        return
    mh = max(mh, 0.12)  # khẩu hình tối thiểu để đọc được ở cỡ nhỏ
    top = my - mh * R / 2 - bend * 0.3
    bot = my + mh * R / 2 - bend * 0.2
    ctx.new_path()
    ctx.move_to(*L)
    ctx.curve_to(mx - mw * R * 0.4, top, mx + mw * R * 0.4, top, *Rt)
    ctx.curve_to(mx + mw * R * 0.4, bot, mx - mw * R * 0.4, bot, *L)
    ctx.close_path()
    ctx.set_source_rgb(*MOUTH_IN)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    ctx.set_source_rgb(*DARK)
    ctx.stroke()
    if teeth:
        tt = top + 0.10 * R
        _poly(ctx, [(mx - mw * R * 0.6, top + 0.01 * R), (mx + mw * R * 0.6, top + 0.01 * R),
                    (mx + mw * R * 0.6, tt), (mx - mw * R * 0.6, tt)], (0.97, 0.95, 0.90), outline=False)


def _face(ctx, cx, cy, R, skin, expr, mouth):
    e = EXPR.get(expr, EXPR["neutral"])
    lw = max(0.9, 0.09 * R)
    # tai hai bên
    _circle(ctx, cx - 0.92 * R, cy - 0.02 * R, 0.20 * R, shade(skin, 0.9), lw=1.2)
    _circle(ctx, cx + 0.92 * R, cy - 0.02 * R, 0.20 * R, shade(skin, 0.78), lw=1.2)
    ey = cy - 0.30 * R - e["lift"] * 0.35 * R
    for side, ex in ((-1, cx - 0.24 * R), (1, cx + 0.24 * R)):
        _eye(ctx, ex, cy - 0.10 * R, R, e, lw, side)
        inner = e["inner"] * 0.32 * R
        outer = -e["inner"] * 0.10 * R
        bx = ex - side * 0.20 * R
        # đầu trong gần sống mũi
        ih = (ex + side * 0.20 * R * -1, ey + inner) if False else None
        p_in = (ex - side * 0.20 * R, ey + inner)
        p_out = (ex + side * 0.20 * R, ey + outer)
        if side < 0:
            _brow(ctx, p_out, (ex + 0.20 * R, ey + inner), lw)
        else:
            _brow(ctx, (ex - 0.20 * R, ey + inner), p_out, lw)
    # mũi: sống sáng và cánh tối
    _seg(ctx, (cx + 0.38 * R, cy - 0.06 * R), (cx + 0.50 * R, cy + 0.12 * R), max(1.0, 0.08 * R),
         shade(skin, 0.66), outline=False)
    _seg(ctx, (cx + 0.50 * R, cy + 0.12 * R), (cx + 0.34 * R, cy + 0.15 * R), max(1.0, 0.07 * R),
         shade(skin, 0.6), outline=False)
    # gò má hóp (phu gầy)
    _seg(ctx, (cx + 0.16 * R, cy + 0.26 * R), (cx + 0.36 * R, cy + 0.30 * R), max(0.9, 0.06 * R),
         shade(skin, 0.66), outline=False)
    if expr == "smile":
        _circle(ctx, cx + 0.02 * R, cy + 0.22 * R, 0.14 * R, (0.85, 0.45, 0.35), outline=False)
    _mouth(ctx, cx, cy, R, mouth, expr)


def _head(ctx, hx, hy, R, skin, expr, mouth, hat, trim):
    _circle(ctx, hx, hy, R, skin)
    _head_shade(ctx, hx, hy, R, skin)
    # tóc búi và tóc mai đen ở phía sau đầu
    _circle(ctx, hx - 0.62 * R, hy - 0.30 * R, 0.42 * R, PUPIL, outline=False)
    _face(ctx, hx, hy, R, skin, expr, mouth)
    if hat:
        _hat(ctx, hx, hy, R, trim)


def _hem_pts(hip, n):
    pts = []
    for i in range(7):
        x = -11 + 22 * i / 6.0
        drop = 5 if i % 2 == 0 else 1
        pts.append(_add(_add(hip, (n[0] * x, n[1] * x)), (0, drop)))
    return pts


def _torso(ctx, hip, sh, n, cloth, skin):
    body = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
            (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, body, cloth)
    shadow = [hip, (hip[0] + 11 * n[0], hip[1] + 11 * n[1]), (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), sh]
    _clip_shade(ctx, body, shadow, shade(cloth, 0.78))
    mid = mix(hip, sh, 0.55)
    _poly(ctx, [_add(mid, (-7 * n[0], -7 * n[1])), _add(mid, (-2 * n[0] - 3, -2 * n[1] + 2)),
                _add(mid, (-4 * n[0], -4 * n[1] + 6))], skin, lw=1.2)
    _seg(ctx, _add(hip, (0, 2)), _add(sh, (0, 6)), 0.9, shade(cloth, 0.6), outline=False)
    _seg(ctx, (hip[0] - 12 * n[0], hip[1] - 2 * n[1] + 1), (hip[0] + 12 * n[0], hip[1] + 1 + 2 * n[1]),
         3.2, hex2rgb(MAIN), outline=False)
    hem = _hem_pts(hip, n)
    _poly(ctx, [body[0]] + hem + [body[1]], cloth, lw=1.4)


def _full(ctx, kit, anim, ph, expr, mouth, hat):
    cloth = hex2rgb(kit.get("mau_ao", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    col = hex2rgb(MAIN)
    pants = shade(cloth, 0.62)
    dead = anim in ("die", "dead")
    attack = "slash" if anim == "attack" else "idle"
    p = pose(anim if anim in ("idle", "walk", "run", "attack", "die", "dead") else "idle", ph, attack)
    bob = 0.0 if dead else p["bob"]
    s = math.sin(TAU * ph)

    ctx.save()
    ctx.translate(10 if not dead else 6, 0)
    ctx.scale(1.0, 0.14)
    ctx.arc(0, 0, 40 if not dead else 62, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.30)
    ctx.fill()

    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - bob)
    lean = p["lean"] + 3
    lr = math.radians(lean)
    n = (math.cos(lr), math.sin(lr))
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)
    neck = _pt(sh, 180 + lean, 6)

    if dead:
        _bundle(ctx, (34, -8), 0.4, col, trim)
        _bundle(ctx, (-8, -6), -0.2, shade(col, 0.9), trim)
        _leg(ctx, hip, p["legB"], pants, skin, dark=True)
        _arm(ctx, sh, _add(sh, (-20, 12)), cloth, skin, dark=True)
        _leg(ctx, hip, p["legF"], pants, skin)
        _torso(ctx, hip, sh, n, cloth, skin)
        _head(ctx, head[0], head[1], 9.5, skin, expr, mouth, hat, trim)
        ctx.restore()
        return

    _leg(ctx, hip, p["legB"], pants, skin, dark=True)
    tilt = {"walk": 5 * s, "run": 9 * s, "attack": (p["armB"][0] - 40) * 0.35}.get(anim, 2.5 * s)
    ta = math.radians(tilt)

    def W(dx, dy):
        return _add(neck, _rot(dx, dy, ta))

    hB = W(-12, -2.5 + 2.5 * s)
    hF = W(12, -2.5 - 2.5 * s)
    shB = _add(sh, (-n[0] * 3, -n[1] * 3))
    shF = _add(sh, (n[0] * 3, n[1] * 3))

    _arm(ctx, shB, hB, cloth, skin, dark=True)
    _leg(ctx, hip, p["legF"], pants, skin)
    _torso(ctx, hip, sh, n, cloth, skin)

    # đòn gánh nhún theo bước: độ cao lệch theo nhịp chân
    bounce = 1.6 * math.sin(TAU * ph * 2) if anim in ("walk", "run") else 0.0
    ctx.save()
    ctx.translate(neck[0], neck[1] + bounce)
    ctx.rotate(ta)
    _seg(ctx, (-58, 1.5), (58, 1.5), 3.4, shade(BAMBOO, 0.7), outline=False)
    _seg(ctx, (-58, 0), (58, 0), 3.4, BAMBOO)
    ctx.restore()
    swing = 2.0 * math.sin(TAU * ph + 0.6) if anim in ("walk", "run") else math.sin(TAU * ph)
    lft = _add(W(-50, 0), (0, bounce))
    rgt = _add(W(50, 0), (0, bounce))
    bl = _add(W(-50, 22 + swing), (0, bounce))
    br = _add(W(50, 22 - swing), (0, bounce))
    _seg(ctx, lft, bl, 1.4, ROPE)
    _seg(ctx, rgt, br, 1.4, ROPE)
    _bundle(ctx, bl, ta * 0.8, col, trim)
    _bundle(ctx, br, ta * 0.8, shade(col, 0.88), trim)
    _arm(ctx, shF, hF, cloth, skin)
    ctx.restore()
    _head(ctx, head[0], head[1], 9.5, skin, expr, mouth, hat, trim)


def _bust(ctx, kit, expr, mouth, hat):
    cloth = hex2rgb(kit.get("mau_ao", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    col = hex2rgb(MAIN)
    # cổ
    _poly(ctx, [(-12, -36), (12, -36), (12, -18), (-12, -18)], shade(skin, 0.92), lw=1.2)
    _poly(ctx, [(-12, -18), (12, -18), (12, -14), (-12, -14)], shade(skin, 0.7), outline=False)
    # tay áo côn, khuỷu lộ, cẳng tay gầy, bàn tay tròn
    _poly(ctx, [(-44, -24), (-36, -20), (-44, 22), (-52, 26), (-60, 12)], cloth, lw=1.4)
    _poly(ctx, [(44, -24), (36, -20), (44, 22), (52, 26), (60, 12)], shade(cloth, 0.8), lw=1.4)
    _poly(ctx, [(-50, 22), (-42, 24), (-44, 40), (-52, 38)], skin, lw=1.0)
    _circle(ctx, -48, 40, 3.6, skin, lw=1)
    _poly(ctx, [(48, 22), (42, 24), (44, 40), (52, 38)], shade(skin, 0.78), lw=1.0)
    _circle(ctx, 48, 40, 3.6, shade(skin, 0.78), lw=1)
    # thân áo
    body = [(-56, 72), (56, 72), (50, -8), (30, -26), (14, -32), (-14, -32), (-30, -26), (-50, -8)]
    _poly(ctx, body, cloth)
    _clip_shade(ctx, body, [(0, -32), (60, -32), (60, 72), (0, 72)], shade(cloth, 0.78))
    _poly(ctx, [(-14, -30), (14, -30), (0, -4)], skin, lw=1.4)
    _seg(ctx, (-14, -30), (0, -4), 1.2, shade(cloth, 0.7), outline=False)
    _seg(ctx, (14, -30), (0, -4), 1.2, shade(cloth, 0.7), outline=False)
    _poly(ctx, [(-52, 26), (52, 26), (52, 36), (-52, 36)], col, lw=1.4)
    _seg(ctx, (-40, 31), (40, 31), 1, trim, outline=False)
    for i in range(8):
        x = -56 + i * 16
        _seg(ctx, (x, 72), (x + 8, 66 + (i % 2) * 4), 2, shade(cloth, 0.7), outline=False)
    _head(ctx, 0, -50, 30, skin, expr, mouth, hat, trim)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", hat=True):
    """view="full": toàn thân, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead ; ph: 0..1.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VISEME:
        mouth = "X"
    ph = float(ph) % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, expr, mouth, hat)
    else:
        _full(ctx, kit, anim, ph, expr, mouth, hat)
    ctx.restore()
