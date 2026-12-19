# -*- coding: utf-8 -*-
"""NV067 - Tôn Toàn Hưng, tướng nhà Tống (981). Cắt giấy 2D vẽ bằng cairo.

view="full": gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
Ghi chú: con ngựa chiến (cưỡi) không nằm trong cảnh đứng này.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

TAU = math.tau
META = {"id": "NV067", "ten": "Tôn Toàn Hưng", "height": 1.0,
        "phe": "Tống", "vu_khi": "Kích", "mau": "#212F3D"}

DEF = {"mau_ao": "#37474F", "mau_giap": "#546E7A", "mau_vien": "#E53935",
       "mau_da": "#D9B38C", "mau_co": "#B71C1C"}
DARK_HAIR = (0.10, 0.08, 0.07)
BEARD = (0.27, 0.21, 0.17)
MOUTH_IN = (0.42, 0.10, 0.08)
IRON = (0.74, 0.75, 0.78)
PAPER = (0.92, 0.86, 0.70)
WHITE = (0.97, 0.96, 0.92)

VIS = {"X": (0.0, "closed"), "A": (3.4, "open"), "E": (1.8, "open"), "I": (0.6, "thin"),
       "O": (2.6, "round"), "U": (1.2, "pucker"), "F": (0.9, "teeth")}
LID = {"neutral": 0.05, "angry": 0.45, "determined": 0.30, "sad": 0.25,
       "fear": 0.0, "shout": 0.0, "smile": 0.5}
BROW = {"neutral": (-4.6, -4.6, 1.0), "angry": (-6.2, -2.8, 1.8),
        "determined": (-5.4, -3.4, 1.9), "sad": (-3.6, -6.0, 1.0),
        "fear": (-6.4, -6.4, 1.0), "shout": (-6.0, -5.6, 1.2), "smile": (-5.0, -5.0, 1.0)}
CORNER = {"smile": -0.8, "angry": 0.5, "sad": 1.0, "fear": 0.2, "shout": 0.0, "determined": 0.6}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _circ_pts(x, y, r, n=18):
    return [(x + r * math.cos(TAU * i / n), y + r * math.sin(TAU * i / n)) for i in range(n)]


def _lit(ctx, pts, a=0.22):
    """Ánh sáng từ trái: phần bên phải mỗi hình bị tối đi, cắt theo đúng hình."""
    ctx.save()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.clip()
    cx = sum(p[0] for p in pts) / len(pts)
    ctx.rectangle(cx + 1, -2000, 4000, 4000)
    _c(ctx, (0.05, 0.04, 0.05), a)
    ctx.fill()
    ctx.restore()


def _body(ctx, pts, rgb, lw=1.8, a=0.22):
    _poly(ctx, pts, rgb, lw=lw)
    _lit(ctx, pts, a)


def _ell(ctx, P, S, x, y, rx, ry, rgb, outline=True):
    c = P(x, y)
    ctx.new_path()
    ctx.save()
    ctx.translate(c[0], c[1])
    ctx.scale(max(0.01, rx * S), max(0.01, ry * S))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(max(0.6, 0.7 * S))
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, P, S, a, b, w, rgb, outline=False):
    _seg(ctx, P(*a), P(*b), max(0.5, w * S), rgb, outline=outline)


# ---------------------------------------------------------------- tư thế toàn thân
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(bob=0.0, lean=0.0, legF=(3, 4), legB=(-3, 4), armF=(10, 22), armB=(-10, 20),
             dirw=178.0, rot=0.0, map=False, look=(0.0, 0.3), hdx=0.0, hdy=0.0)
    if anim == "idle":
        p.update(bob=0.6 * abs(s), armF=(10 + 2 * s, 22), armB=(38, 72), map=True,
                 look=(0.3 * s, 0.9), hdx=1.2, hdy=1.6)
    elif anim in ("walk", "run"):
        run = anim == "run"
        amp = 40 if run else 26
        lift = 32 if run else 16
        # nhịp vai và hông lệch pha: tay trước theo chân sau
        p.update(legF=(amp * s, lift * max(0.0, -math.cos(TAU * ph)) + 6),
                 legB=(-amp * s, lift * max(0.0, math.cos(TAU * ph)) + 6),
                 bob=(3.5 if run else 2.0) * abs(s), lean=12 if run else 4,
                 armF=(12 - (18 if run else 10) * (-s), 40 if run else 24),
                 armB=(-10 + (18 if run else 10) * (-s), 32),
                 dirw=160 + 12 * s, look=(0.0, 0.2), hdy=0.8 * abs(s))
    elif anim == "attack":
        k = math.sin(math.pi * min(1.0, ph / 0.55)) if ph < 0.55 else 0.0
        p.update(legF=(24, 10), legB=(-20, 6), lean=8 + 14 * k,
                 armF=(62 + 30 * k, 28 - 16 * k), armB=(30 + 34 * k, 60 - 44 * k),
                 dirw=88 - 8 * k, look=(0.5, 0.0))
    elif anim == "die":
        f = min(1.0, ph * 1.3)
        p.update(rot=-95 * f, armF=(60 + 60 * ph, 30), armB=(80, 20),
                 legF=(30 * f, 20 + 60 * f), legB=(-10 * f, 10 + 70 * f), dirw=120)
    elif anim == "dead":
        p.update(rot=-95, armF=(120, 30), armB=(90, 10), legF=(35, 70), legB=(-10, 60), dirw=100)
    return p


def _kich(ctx, h, ang, kit):
    """Kích: cán gỗ, mũi giáo và lưỡi móc sắt, tua đỏ dưới lưỡi."""
    trim = hex2rgb(kit.get("mau_co", DEF["mau_co"]))
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    back = (h[0] - d[0] * 28, h[1] - d[1] * 28)
    tip = (h[0] + d[0] * 70, h[1] + d[1] * 70)
    _seg(ctx, back, tip, 3.2, (0.42, 0.28, 0.14))
    _poly(ctx, [(tip[0] + d[0] * 22, tip[1] + d[1] * 22),
                (tip[0] + n[0] * 5, tip[1] + n[1] * 5),
                (tip[0] - n[0] * 5, tip[1] - n[1] * 5)], IRON, lw=1.2)
    _poly(ctx, [(tip[0] - d[0] * 6 + n[0] * 3, tip[1] - d[1] * 6 + n[1] * 3),
                (tip[0] - d[0] * 2 + n[0] * 17, tip[1] - d[1] * 2 + n[1] * 17),
                (tip[0] - d[0] * 12 + n[0] * 14, tip[1] - d[1] * 12 + n[1] * 14),
                (tip[0] - d[0] * 10 + n[0] * 4, tip[1] - d[1] * 10 + n[1] * 4)], IRON, lw=1.2)
    t0 = (tip[0] - d[0] * 14, tip[1] - d[1] * 14)
    _seg(ctx, t0, (t0[0] - n[0] * 9 - d[0] * 6, t0[1] - n[1] * 9 - d[1] * 6), 2.6, trim)


def _map(ctx, h):
    """Cuộn bản đồ: tờ giấy, hai đầu cuốn gỗ, một đường sông uốn."""
    x, y = h[0] - 9, h[1] - 7
    _poly(ctx, [(x, y), (x + 18, y + 1), (x + 18, y + 13), (x, y + 14)], PAPER, lw=1.2)
    ctx.set_line_width(1.1); _c(ctx, (0.35, 0.45, 0.6))
    ctx.move_to(x + 3, y + 4); ctx.curve_to(x + 7, y + 1, x + 10, y + 11, x + 15, y + 8); ctx.stroke()
    _seg(ctx, (x - 1, y + 1), (x - 1, y + 13), 3, (0.42, 0.28, 0.14))
    _seg(ctx, (x + 19, y + 1), (x + 19, y + 13), 3, (0.42, 0.28, 0.14))


def _shadow(ctx, rx=42, ry=7, a=0.34):
    """Bóng đổ dưới chân, lệch về bên phải theo nguồn sáng từ trái, có lõi đậm."""
    for k, (sx, aa) in enumerate(((1.0, a * 0.6), (0.6, a))):
        ctx.save()
        ctx.translate(-6 + 4 * (1 - sx), 0)
        ctx.scale(rx * sx, ry * sx)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        _c(ctx, (0.05, 0.04, 0.04), aa)
        ctx.fill()


# ---------------------------------------------------------------- khuôn mặt
def _mouth(ctx, P, S, mouth, expr):
    h, kind = VIS.get(mouth, VIS["X"])
    cy, w = 5.0, 2.8
    dc = CORNER.get(expr, 0.0)
    if expr == "shout" and kind != "closed":
        h = h * 1.3 + 0.6
    lip = (0.50, 0.26, 0.22)
    L, R = P(-w, cy + dc), P(w, cy + dc)
    hh = h / 2.0
    if kind == "closed":
        ctx.new_path(); ctx.move_to(*L)
        ctx.curve_to(*P(-1.2, cy + dc + 0.5), *P(1.2, cy + dc + 0.5), *R)
        ctx.set_line_width(max(0.9, 1.2 * S)); _c(ctx, OUTLINE); ctx.stroke()
        ctx.set_line_width(max(0.5, 0.6 * S)); _c(ctx, lip); ctx.stroke()
    elif kind == "open":
        ctx.new_path(); ctx.move_to(*L)
        ctx.curve_to(*P(-w * 0.5, cy + dc - hh * 1.2), *P(w * 0.5, cy + dc - hh * 1.2), *R)
        ctx.curve_to(*P(w * 0.5, cy + dc + hh * 1.4), *P(-w * 0.5, cy + dc + hh * 1.4), *L)
        ctx.close_path(); _c(ctx, MOUTH_IN); ctx.fill_preserve()
        ctx.set_line_width(max(1.0, 1.0 * S)); _c(ctx, OUTLINE); ctx.stroke()
        if h > 1.5:  # hàm trên có hàng răng trắng rõ
            _poly(ctx, [P(-w * 0.7, cy + dc - hh * 1.0), P(w * 0.7, cy + dc - hh * 1.0),
                        P(w * 0.7, cy + dc - hh * 0.4), P(-w * 0.7, cy + dc - hh * 0.4)],
                  WHITE, outline=False)
    elif kind == "round":
        _ell(ctx, P, S, 0, cy + dc * 0.3, 1.5, hh, MOUTH_IN)
    elif kind == "pucker":
        _ell(ctx, P, S, 0, cy + dc * 0.3, 1.0, hh, lip)
    elif kind == "thin":
        _ell(ctx, P, S, 0, cy + dc * 0.5, 2.6, 0.7, MOUTH_IN)
        _line(ctx, P, S, (-2.6, cy + dc * 0.5), (2.6, cy + dc * 0.5), 0.4, OUTLINE)
    elif kind == "teeth":  # hai hàm răng trắng, viền đậm để đọc ở cỡ nhỏ
        _poly(ctx, [P(-2.0, cy - 0.9), P(2.0, cy - 0.9), P(2.0, cy - 0.1), P(-2.0, cy - 0.1)],
              WHITE, lw=0.8)
        _poly(ctx, [P(-2.0, cy + 0.2), P(2.0, cy + 0.2), P(2.0, cy + 1.2), P(-2.0, cy + 1.2)],
              WHITE, lw=0.8)
        _line(ctx, P, S, (-2.0, cy + 0.05), (2.0, cy + 0.05), 0.5, OUTLINE)


def _head(ctx, P, S, kit, expr, mouth, look, blink, beard=True, helm=True):
    skin = hex2rgb(kit.get("mau_da", DEF["mau_da"]))
    metal = hex2rgb(kit.get("mau_giap", DEF["mau_giap"]))
    trim = hex2rgb(kit.get("mau_vien", DEF["mau_vien"]))
    cloth_red = hex2rgb(kit.get("mau_co", DEF["mau_co"]))
    lw = max(0.8, 1.0 * S)
    c = P(0, 0)
    _circle(ctx, c[0], c[1], 9.5 * S, skin, lw=lw)
    _lit(ctx, _circ_pts(c[0], c[1], 9.5 * S), 0.22)
    _ell(ctx, P, S, -8.6, 0.6, 1.8, 2.2, shade(skin, 0.92), outline=True)
    ey = -1.6
    ry = 1.5 * blink
    lid = LID.get(expr, LID["neutral"])
    for ex in (-3.0, 3.0):
        # lòng trắng mắt, tròng đen, mi trên
        _ell(ctx, P, S, ex, ey, 2.0, max(0.3, ry), WHITE)
        pc = P(ex + look[0] * 0.9, ey + look[1] * 0.6 + 0.2)
        if blink > 0.5:
            _circle(ctx, pc[0], pc[1], 1.05 * S, DARK_HAIR, outline=False)
            _circle(ctx, pc[0] - 0.35 * S, pc[1] - 0.35 * S, 0.35 * S, WHITE, outline=False)
        lidh = lid * 2 * ry
        _poly(ctx, [P(ex - 2.2, ey - ry - 0.3), P(ex + 2.2, ey - ry - 0.3),
                    P(ex + 2.2, ey - ry + lidh), P(ex - 2.2, ey - ry + lidh)], skin, outline=False)
        _line(ctx, P, S, (ex - 2.1, ey - ry + lidh), (ex + 2.1, ey - ry + lidh), 0.7, DARK_HAIR)
        _line(ctx, P, S, (ex - 2.2, ey - ry - 0.1), (ex + 2.2, ey - ry - 0.1), 0.5, OUTLINE)
    bo, bi, bw = BROW.get(expr, BROW["neutral"])
    _line(ctx, P, S, (-5.8, bo), (-0.9, bi), bw * 1.0, DARK_HAIR)
    _line(ctx, P, S, (0.9, bi), (5.8, bo), bw * 1.0, DARK_HAIR)
    _line(ctx, P, S, (0.4, -0.6), (0.9, 2.2), 0.7, shade(skin, 0.6))
    if beard:
        _poly(ctx, [P(-5.6, 5.8), P(-3.4, 9.0), P(0.5, 9.8), P(4.0, 8.8), P(5.8, 5.8),
                    P(4.4, 7.0), P(1.6, 7.4), P(-1.6, 7.0), P(-4.2, 7.0)], BEARD, outline=False)
    _mouth(ctx, P, S, mouth, expr)
    if helm:
        bc = P(0, -6.5)
        ctx.new_path(); ctx.arc(bc[0], bc[1], 11 * S, math.pi, TAU); ctx.close_path()
        _c(ctx, metal); ctx.fill_preserve(); _c(ctx, OUTLINE)
        ctx.set_line_width(lw * 1.2); ctx.stroke()
        _lit(ctx, _circ_pts(bc[0], bc[1], 11 * S, 10), 0.2)
        _poly(ctx, [P(-10.8, -7.4), P(10.8, -7.4), P(10.4, -8.8), P(-10.4, -8.8)],
              shade(metal, 0.85), lw=lw)
        _poly(ctx, [P(-4.5, -7.6), P(7.5, -7.6), P(7.0, -5.2), P(-4.0, -5.4)],
              (0.18, 0.14, 0.12), outline=False)
        _poly(ctx, [P(-11, -6.5), P(-12, -1.5), P(-7.5, -1.5), P(-7, -6.5)], shade(metal, 0.8), lw=lw)
        _poly(ctx, [P(-1.5, -16.5), P(1.5, -16.5), P(0, -24)], shade(metal, 1.05), lw=lw)
        _circle(ctx, *P(0, -24), 1.2 * S, trim, outline=False)
        _line(ctx, P, S, (0, -17), (-7, -19), 2.4, cloth_red)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", DEF["mau_ao"]))
    armor = hex2rgb(kit.get("mau_giap", DEF["mau_giap"]))
    trim = hex2rgb(kit.get("mau_vien", DEF["mau_vien"]))
    skin = hex2rgb(kit.get("mau_da", DEF["mau_da"]))
    pants = shade(cloth, 0.7)
    boot = (0.12, 0.09, 0.07)
    p = _pose(anim, ph)
    _shadow(ctx)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    hc0 = _pt(sh, 180 + lean, 13)
    hc = (hc0[0] + p["hdx"], hc0[1] + p["hdy"])
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(a, col):
        k = _pt(hip, a[0], 25)
        f = _pt(k, a[0] - a[1], 24)
        _seg(ctx, hip, k, 9, col)
        _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3),
                    (f[0] - 3, f[1] + 3)], boot, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col)
        _seg(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h

    leg(p["legB"], shade(pants, 0.8))
    hB = arm(p["armB"], shade(cloth, 0.8))
    leg(p["legF"], pants)
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _body(ctx, torso, cloth)
    vest = [(hip[0] - 10 * n[0], hip[1] - 10 * n[1]), (hip[0] + 10 * n[0], hip[1] + 10 * n[1]),
            (sh[0] + 8 * n[0], sh[1] + 8 * n[1]), (sh[0] - 8 * n[0], sh[1] - 8 * n[1])]
    _body(ctx, vest, armor, lw=1.5)
    for t in (1 / 3, 2 / 3):
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(armor, 0.7), outline=False)
    _seg(ctx, (sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), 2.4, trim, outline=False)
    _seg(ctx, (hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]), 3, trim, outline=False)
    _body(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2),
                (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    if p["map"]:
        _map(ctx, hB)
    head_P = (lambda x, y, hx=hc[0], hy=hc[1]: (hx + x, hy + y))
    _head(ctx, head_P, 1.0, kit, expr, mouth, p["look"], 1.0)
    hF = arm(p["armF"], cloth)
    _kich(ctx, hF, p["dirw"], kit)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", DEF["mau_ao"]))
    armor = hex2rgb(kit.get("mau_giap", DEF["mau_giap"]))
    trim = hex2rgb(kit.get("mau_vien", DEF["mau_vien"]))
    skin = hex2rgb(kit.get("mau_da", DEF["mau_da"]))
    S = 3.1
    hy = -48
    breath = 1.2 * math.sin(TAU * ph)
    blink = 0.15 if 0.93 < ph < 0.98 else 1.0
    neck = [(-13, -34), (13, -34), (12, -16), (-12, -16)]
    _poly(ctx, neck, shade(skin, 0.9), lw=1.5)
    _lit(ctx, neck, 0.25)
    _poly(ctx, [(-12, -34), (12, -34), (12, -29), (-12, -29)], (0.25, 0.18, 0.14), outline=False)
    torso = [(-42, -16 + breath), (42, -16 + breath), (46, 8), (50, 62), (-50, 62), (-46, 8)]
    _body(ctx, torso, cloth, lw=2.2)
    _poly(ctx, [(-16, -22 + breath), (16, -22 + breath), (0, -4 + breath)], trim, lw=1.5)
    armor_pts = [(-32, -12 + breath), (32, -12 + breath), (36, 20), (-36, 20)]
    _body(ctx, armor_pts, armor, lw=2.0)
    for y in (-2, 8):
        _seg(ctx, (-32, y + breath), (32, y + breath), 1.2, shade(armor, 0.7), outline=False)
    # dây đai dọc đỏ hai bên ngực (thay cho dải chéo dễ nhầm)
    for x in (-22, 22):
        _seg(ctx, (x, -12 + breath), (x, 20), 3, trim)
    for sx in (-1, 1):
        cx = sx * 36
        ctx.new_path()
        ctx.arc(cx, -14 + breath, 11, math.pi * (0.0 if sx > 0 else 0.5), math.pi * (1.0 if sx > 0 else 1.5))
        ctx.arc_negative(cx, -14 + breath, 6, math.pi * (1.0 if sx > 0 else 1.5), math.pi * (0.0 if sx > 0 else 0.5))
        ctx.close_path()
        _c(ctx, armor); ctx.fill_preserve()
        ctx.set_line_width(2.0); _c(ctx, OUTLINE); ctx.stroke()
        _lit(ctx, [(cx - 11, -14 + breath), (cx + 11, -14 + breath), (cx, -4 + breath)], 0.22)
    head_P = lambda x, y: (x * S, hy + y * S)
    _head(ctx, head_P, S, kit, expr, mouth, (0.0, 0.2), blink)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Tôn Toàn Hưng. Xem đầu module để biết hệ tọa độ và các tham số."""
    kit = kit or {}
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, kit, ph % 1.0, expr, mouth)
        else:
            _full(ctx, kit, anim, ph % 1.0, expr, mouth)
    finally:
        ctx.restore()
