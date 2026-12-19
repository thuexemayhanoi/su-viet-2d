# -*- coding: utf-8 -*-
"""NV055 - Dương hậu (vợ Ngô Quyền, con Dương Đình Nghệ), năm 937-938.
Cutout 2D vẽ bằng pycairo. Chỉ dùng math và cairo. Đơn vị: 100 = 1,8 m, gốc = chân (full) hoặc giữa ngực (bust)."""
import math

META = {"id": "NV055", "ten": "Dương hậu", "height": 1.0}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
ROBE_BASE = "#5499C7"
HAIR = (0.08, 0.06, 0.05)
BROW = (0.10, 0.06, 0.04)
LIP = (0.58, 0.28, 0.24)
GOLD_DEF = (1.0, 0.878, 0.51)
SHADOW_TINT = (0.05, 0.12, 0.30)
LIGHT_DIR = (-0.6, -0.8)  # nguồn sáng chính: trên-trái

EXPR = {
    "neutral":    dict(eye=0.75, brow=(0.0, 0.0),    corner=0.0,  open=0.0),
    "angry":      dict(eye=0.55, brow=(0.06, 0.18),  corner=-0.9, open=0.0),
    "determined": dict(eye=0.70, brow=(0.03, 0.06),  corner=-0.25, open=0.0),
    "sad":        dict(eye=0.65, brow=(-0.06, -0.16), corner=-0.7, open=0.0),
    "shout":      dict(eye=1.00, brow=(-0.10, 0.0),  corner=-0.2, open=0.9),
    "smile":      dict(eye=0.30, brow=(-0.02, 0.0),  corner=1.0, open=0.0),
    "fear":       dict(eye=1.10, brow=(-0.12, -0.06), corner=-0.35, open=0.5),
}

# (độ mở, độ rộng, chỉnh khóe môi, cờ: 0 thường / 1 môi tròn / 2 răng trên)
VIS = {
    "X": (0.00, 0.80, 0.00, 0),
    "A": (0.95, 0.90, 0.00, 0),
    "E": (0.50, 1.10, 0.10, 0),
    "I": (0.15, 1.20, 0.40, 0),
    "O": (0.85, 0.55, 0.00, 1),
    "U": (0.40, 0.42, 0.00, 1),
    "F": (0.25, 1.00, 0.00, 2),
}


# ---------------------------------------------------------------- tiện ích
def _rgb(h, default):
    if not h or not isinstance(h, str):
        return default
    h = h.lstrip("#")
    if len(h) != 6:
        return default
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _shade(c, f):
    return tuple(min(1.0, x * f) for x in c)


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _src(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _add(p, q, k=1.0):
    return (p[0] + q[0] * k, p[1] + q[1] * k)


def _poly(ctx, pts, rgb, outline=True, lw=1.8, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _src(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        _src(ctx, OUTLINE)
        ctx.set_line_width(lw)
        ctx.stroke()
    else:
        ctx.fill()


def _seg(ctx, p, q, w, rgb, outline=True):
    ctx.set_line_cap(1)
    if outline:
        _src(ctx, OUTLINE)
        ctx.set_line_width(w + 2.2)
        ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    _src(ctx, rgb)
    ctx.set_line_width(w)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _ell(ctx, cx, cy, rx, ry, rgb, outline=True, lw=1.8, a=1.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(max(rx, 1e-3), max(ry, 1e-3))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _src(ctx, rgb, a)
    if outline:
        ctx.fill_preserve()
        _src(ctx, OUTLINE)
        ctx.set_line_width(lw)
        ctx.stroke()
    else:
        ctx.fill()


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(bob=0.0, lean=0.0, armF=12.0, armB=18.0, sway=0.0, rot=0.0, step=0.0)
    if anim == "walk":
        p.update(bob=1.4 * abs(math.sin(TAU * ph * 2)), sway=2.5 * s, step=s,
                 armF=10 + 12 * s, armB=10 - 12 * s, lean=2)
    elif anim == "run":
        p.update(bob=2.5 * abs(math.sin(TAU * ph * 2)), sway=4.5 * s, step=s,
                 armF=30 + 22 * s, armB=30 - 22 * s, lean=6)
    elif anim == "attack":
        k = min(1.0, ph / 0.45) if ph < 0.7 else max(0.0, (1 - ph) / 0.3)
        p.update(armF=12 + 100 * k, armB=14, lean=3 * k, bob=0.4 * s)
    elif anim == "die":
        t = min(1.0, ph * 1.3)
        p.update(rot=-95 * t, armF=60 + 50 * t, armB=30)
    elif anim == "dead":
        p.update(rot=-95, armF=110, armB=60)
    else:
        p.update(bob=0.6 * s)
    return p


# ---------------------------------------------------------------- mặt
def _face(ctx, cx, cy, R, skin, ex, vi):
    def F(x, y):
        return (cx + x * R, cy + y * R)

    lw = max(0.5, 0.08 * R)

    # tóc sau, búi và trâm vàng
    _ell(ctx, *F(-0.15, -0.2), 1.10 * R, 1.15 * R, HAIR, outline=False)
    _ell(ctx, *F(-1.0, -0.95), 0.42 * R, 0.42 * R, HAIR, lw=lw)
    _seg(ctx, F(-0.9, -0.95), F(-1.7, -1.6), 0.14 * R, GOLD_DEF, outline=False)

    # mặt, tai, bóng khuôn mặt theo nguồn sáng trên-trái
    _ell(ctx, *F(0, 0.02), 0.92 * R, 1.0 * R, skin, lw=lw)
    _ell(ctx, *F(0.55, 0.1), 0.40 * R, 0.85 * R, (0.4, 0.22, 0.14), outline=False, a=0.18)
    _ell(ctx, *F(-0.45, -0.35), 0.30 * R, 0.22 * R, (1, 1, 1), outline=False, a=0.10)
    _ell(ctx, *F(-0.12, 0.1), 0.20 * R, 0.28 * R, _shade(skin, 0.9), lw=lw)
    _ell(ctx, *F(-0.12, 0.42), 0.09 * R, 0.09 * R, GOLD_DEF, lw=lw)

    # vầng trán: hạ đường trong để lông mày nằm trên nền da
    outer, inner = [], []
    for i in range(0, 181, 15):
        t = math.radians(180 + i)
        outer.append(F(1.03 * math.cos(t), -0.10 + 0.95 * math.sin(t)))
    for i in range(180, -1, -15):
        t = math.radians(180 + i)
        inner.append(F(0.80 * math.cos(t), -0.66 + 0.40 * math.sin(t)))
    _poly(ctx, outer + inner, HAIR, lw=lw)

    # mắt và lông mày
    e = ex["eye"]
    lift, tilt = ex["brow"]
    for x in (0.22, 0.62):
        if e < 0.4:
            ctx.move_to(*F(x - 0.13, -0.12))
            ctx.curve_to(*F(x - 0.05, -0.22), *F(x + 0.05, -0.22), *F(x + 0.13, -0.12))
            _src(ctx, OUTLINE); ctx.set_line_width(lw * 1.4); ctx.stroke()
        else:
            _ell(ctx, *F(x, -0.12), 0.13 * R, 0.08 * R * e, (0.10, 0.07, 0.05), outline=False)
            _ell(ctx, *F(x + 0.04, -0.15), 0.025 * R, 0.025 * R, (1, 1, 1), outline=False, a=0.85)
            ctx.move_to(*F(x - 0.14, -0.12))
            ctx.curve_to(*F(x - 0.06, -0.14 - 0.12 * e), *F(x + 0.08, -0.14 - 0.12 * e), *F(x + 0.14, -0.12))
            _src(ctx, OUTLINE); ctx.set_line_width(lw * 1.4); ctx.stroke()
        a = F(x - 0.17, -0.38 + lift - tilt * 0.5)
        b = F(x + 0.17, -0.36 + lift + tilt)
        ctx.set_line_cap(1); _src(ctx, BROW); ctx.set_line_width(max(1.2, 0.18 * R))
        ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()

    # mũi, má hồng
    ctx.move_to(*F(0.72, -0.06)); ctx.line_to(*F(0.80, 0.12)); ctx.line_to(*F(0.70, 0.17))
    _src(ctx, _shade(skin, 0.72)); ctx.set_line_width(lw * 0.9); ctx.stroke()
    _ell(ctx, *F(0.40, 0.22), 0.16 * R, 0.09 * R, (0.90, 0.45, 0.40), outline=False, a=0.28)

    # miệng: độ mở = max(khẩu hình, biểu cảm)
    mx, my = 0.52, 0.44
    op = max(vi[0], ex["open"])
    w = 0.22 * vi[1]
    h = 0.26 * op
    c = ex["corner"] + vi[2]
    if vi[3] == 1:
        w *= 0.85
    L = F(mx - w, my - c * 0.09)
    Rp = F(mx + w, my - c * 0.09)
    if h < 0.04:
        ctx.move_to(*L)
        ctx.curve_to(*F(mx - w * 0.4, my + 0.02 + c * 0.04), *F(mx + w * 0.4, my + 0.02 + c * 0.04), *Rp)
        _src(ctx, LIP); ctx.set_line_width(lw * 2.0); ctx.set_line_cap(1); ctx.stroke()
    else:
        ctx.move_to(*L)
        ctx.curve_to(*F(mx - w * 0.5, my - h * 0.7), *F(mx + w * 0.5, my - h * 0.7), *Rp)
        ctx.curve_to(*F(mx + w * 0.5, my + h * 0.9), *F(mx - w * 0.5, my + h * 0.9), *L)
        ctx.close_path()
        _src(ctx, (0.32, 0.12, 0.12)); ctx.fill_preserve()
        _src(ctx, LIP); ctx.set_line_width(lw * 1.4); ctx.stroke()
        if vi[3] == 2:
            ctx.rectangle(*F(mx - w * 0.7, my - h * 0.5), 1.4 * w * R, max(0.6, 0.35 * h * R))
            _src(ctx, (0.96, 0.94, 0.90)); ctx.fill()


# ---------------------------------------------------------------- tay áo
def _sleeve(ctx, o, ang, L, w0, w1, rgb, skin, trim):
    """Tay áo dài: gốc ở vai, loe ở cửa tay, khuỷu nhỏ và bàn tay thò ra."""
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (math.cos(a), -math.sin(a))
    e = _add(o, d, L)
    mid = _add(o, d, L * 0.5)
    pts = [_add(o, n, w0 / 2), _add(mid, n, (w0 + w1) / 4 + 1.5), _add(e, n, w1 / 2),
           _add(e, n, -w1 / 2), _add(mid, n, -((w0 + w1) / 4 + 1.5)), _add(o, n, -w0 / 2)]
    # cửa tay: viền dày hơn, cổ tay gập nhẹ rồi bàn tay
    h = _add(e, d, 6.0)
    _seg(ctx, e, _add(h, n, 1.5), 7.0, skin)
    _ell(ctx, h[0], h[1], 3.8, 3.8, skin, lw=1.2)
    _poly(ctx, pts, rgb, lw=1.6)
    _seg(ctx, _add(e, n, w1 / 2), _add(e, n, -w1 / 2), 2.2, trim, outline=False)
    _seg(ctx, _add(o, n, w0 * 0.25), _add(mid, n, w0 * 0.2), 1.2, _shade(rgb, 0.8), outline=False)


# ---------------------------------------------------------------- thân
def _body(ctx, p, ex, vi, skin, trim, robe, ph):
    hip = (0.0, -50 - p["bob"])
    l = p["lean"]
    sh = (hip[0] + 30 * math.sin(math.radians(l)), hip[1] - 30 * math.cos(math.radians(l)))
    H = (sh[0] + 1.5, sh[1] - 12)
    sway = p["sway"]
    hl = (-27 + sway, -1.0)
    hr = (25 + sway * 0.6, -1.0)
    st = p.get("step", 0.0)
    pants = _shade(robe, 0.55)

    # bóng đổ dưới chân theo nguồn sáng (lệch về phải)
    _ell(ctx, 10, 0.5, 36, 4.5, (0, 0, 0), outline=False, a=0.28)

    # chân: bước đổi theo nhịp, đế giày tối
    for sgn, k in ((1, st), (-1, -st)):
        fx = 6 + 8 * k * sgn
        _seg(ctx, (sgn * 8.0, -6.0), (fx, -1.6), 8.0, pants)
        _ell(ctx, fx + 4.5, -1.0, 6.0, 2.6, (0.15, 0.10, 0.07), lw=1.2)

    # tay xa (sau thân, tối hơn)
    _sleeve(ctx, (sh[0] - 4, sh[1] + 2), p["armB"], 36, 11, 17, _shade(robe, 0.72), skin, trim)
    # cổ
    _seg(ctx, (H[0], H[1] + 5), (sh[0], sh[1] + 1), 6.5, _shade(skin, 0.92), outline=False)

    # thân áo dài
    pts = [(sh[0] - 12, sh[1] + 1), (sh[0] + 12, sh[1] + 1), (hip[0] + 15, hip[1]), hr, hl, (hip[0] - 15, hip[1])]
    _poly(ctx, pts, robe)
    # khối bóng: nửa phải (đối diện nguồn sáng) đổ tối, có dải sáng gần cạnh trái
    shade_pts = [(sh[0] + 1, sh[1] + 1), (sh[0] + 12, sh[1] + 1), (hip[0] + 15, hip[1]), hr, (hip[0] + 1, -1.0)]
    ctx.move_to(*shade_pts[0])
    for q in shade_pts[1:]:
        ctx.line_to(*q)
    ctx.close_path(); _src(ctx, SHADOW_TINT, 0.30); ctx.fill()
    lit = [(sh[0] - 11, sh[1] + 2), (sh[0] - 4, sh[1] + 2), (hip[0] - 4, hip[1]), (hip[0] - 14, hip[1]), hl]
    ctx.move_to(*lit[0])
    for q in lit[1:]:
        ctx.line_to(*q)
    ctx.close_path(); _src(ctx, (1, 1, 1), 0.22); ctx.fill()

    # cổ áo chữ V
    _poly(ctx, [(sh[0] - 5, sh[1] + 1), (sh[0] + 5, sh[1] + 1), (sh[0], sh[1] + 10)], _shade(skin, 0.95), outline=False)
    _seg(ctx, (sh[0] - 7, sh[1] + 1), (sh[0], sh[1] + 11), 2.2, trim, outline=False)
    _seg(ctx, (sh[0] + 7, sh[1] + 1), (sh[0], sh[1] + 11), 2.2, trim, outline=False)
    # đai lưng và dải buông
    _seg(ctx, (hip[0] - 15, hip[1] - 4), (hip[0] + 15, hip[1] - 4), 4.0, trim)
    _poly(ctx, [(hip[0] + 8, hip[1] - 4), (hip[0] + 14, hip[1] - 4), (hip[0] + 18, hip[1] + 14), (hip[0] + 11, hip[1] + 14)], trim, lw=1.2)
    _seg(ctx, (hl[0], -3), (hr[0], -3), 2.4, trim, outline=False)

    # tay gần (sáng hơn, đón nguồn sáng)
    _sleeve(ctx, (sh[0] + 3, sh[1] + 2), p["armF"], 38, 12, 19, _mix(robe, (1, 1, 1), 0.08), skin, trim)

    # đầu và mặt
    _face(ctx, H[0], H[1], 9.5, skin, ex, vi)


# ---------------------------------------------------------------- hàm chính
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    kit = kit or {}
    skin = _rgb(kit.get("mau_da"), (0.776, 0.557, 0.353))
    trim = _rgb(kit.get("mau_vien"), GOLD_DEF)
    robe = _rgb(kit.get("mau_ao"), _mix(_rgb(ROBE_BASE, (0.33, 0.6, 0.78)), (1, 1, 1), 0.22))
    ex = EXPR.get(expr, EXPR["neutral"])
    vi = VIS.get(mouth, VIS["X"])
    bust = view == "bust"
    ctx.save()
    if bust:
        ctx.rectangle(-40, -120, 80, 120)
        ctx.clip()
        ctx.scale(3.0, 3.0)
        ctx.translate(0, 65)
        p = _pose("idle" if anim in ("die", "dead") else anim, ph)
        p["rot"] = 0.0
        p["bob"] *= 0.5
        p["step"] = 0.0
    else:
        p = _pose(anim, ph)
        if p["rot"]:
            ctx.rotate(math.radians(p["rot"]))
    if bust:
        _body(ctx, p, ex, vi, skin, trim, robe, ph)
    else:
        _body(ctx, p, ex, vi, skin, trim, robe, ph)
    ctx.restore()
