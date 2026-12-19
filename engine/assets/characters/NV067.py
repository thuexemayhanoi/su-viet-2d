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
IRON = (0.74, 0.75, 0.78)
PAPER = (0.92, 0.86, 0.70)

# Khẩu hình: (độ mở, kiểu)
VIS = {"X": (0.0, "closed"), "A": (3.2, "open"), "E": (1.8, "open"), "I": (0.6, "thin"),
       "O": (2.4, "round"), "U": (1.2, "pucker"), "F": (0.9, "teeth")}
# Mí mắt che (tỉ lệ chiều cao mắt)
LID = {"neutral": 0.05, "angry": 0.45, "determined": 0.35, "sad": 0.25,
       "fear": 0.0, "shout": 0.0, "smile": 0.5}
# Lông mày: (y ngoài, y trong, độ dày); y dương = thấp hơn
BROW = {"neutral": (-5.4, -5.4, 1.0), "angry": (-6.2, -4.4, 1.4),
        "determined": (-4.9, -4.9, 1.5), "sad": (-4.6, -6.4, 1.0),
        "fear": (-7.2, -7.2, 1.0), "shout": (-7.0, -6.6, 1.2), "smile": (-5.8, -5.8, 1.0)}
# Độ cong khóe miệng (âm = nhếch lên)
CORNER = {"smile": -0.8, "angry": 0.5, "sad": 1.0, "fear": 0.2, "shout": 0.0, "determined": 0.4}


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
        # đứng vững, cầm kích thẳng, tay kia cầm cuộn bản đồ và cúi nhìn
        p.update(bob=0.6 * abs(s), armF=(10 + 2 * s, 22), armB=(38, 72), map=True,
                 look=(0.3 * s, 0.9), hdx=1.2, hdy=1.6)
    elif anim in ("walk", "run"):
        run = anim == "run"
        amp = 36 if run else 22
        lift = 30 if run else 14
        p.update(legF=(amp * s, lift * max(0.0, -math.cos(TAU * ph)) + 6),
                 legB=(-amp * s, lift * max(0.0, math.cos(TAU * ph)) + 6),
                 bob=(3 if run else 1.5) * abs(s), lean=10 if run else 3,
                 armF=(12 - (14 if run else 8) * s, 40 if run else 22),
                 armB=(-10 + (14 if run else 8) * s, 30), dirw=160 + 10 * s, look=(0.0, 0.2))
    elif anim == "attack":
        k = math.sin(math.pi * min(1.0, ph / 0.55)) if ph < 0.55 else 0.0
        p.update(legF=(22, 10), legB=(-18, 6), lean=6 + 12 * k,
                 armF=(62 + 26 * k, 28 - 14 * k), armB=(30 + 30 * k, 60 - 40 * k),
                 dirw=88 - 6 * k, look=(0.5, 0.0))
    elif anim == "die":
        p.update(rot=-95 * min(1.0, ph * 1.3), armF=(60 + 60 * ph, 30), armB=(80, 20),
                 legF=(20 * ph, 20), legB=(-10, 10), dirw=120)
    elif anim == "dead":
        p.update(rot=-95, armF=(120, 30), armB=(90, 10), legF=(20, 20), legB=(-10, 10), dirw=100)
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
    # mũi giáo
    _poly(ctx, [(tip[0] + d[0] * 22, tip[1] + d[1] * 22),
                (tip[0] + n[0] * 5, tip[1] + n[1] * 5),
                (tip[0] - n[0] * 5, tip[1] - n[1] * 5)], IRON, lw=1.2)
    # lưỡi móc (kích)
    _poly(ctx, [(tip[0] - d[0] * 6 + n[0] * 3, tip[1] - d[1] * 6 + n[1] * 3),
                (tip[0] - d[0] * 2 + n[0] * 17, tip[1] - d[1] * 2 + n[1] * 17),
                (tip[0] - d[0] * 12 + n[0] * 14, tip[1] - d[1] * 12 + n[1] * 14),
                (tip[0] - d[0] * 10 + n[0] * 4, tip[1] - d[1] * 10 + n[1] * 4)], IRON, lw=1.2)
    # tua đỏ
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


def _shadow(ctx, rx=42, ry=7, a=0.28):
    ctx.save()
    ctx.translate(0, 0)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, (0.05, 0.04, 0.04), a)
    ctx.fill()


# ---------------------------------------------------------------- khuôn mặt
def _mouth(ctx, P, S, mouth, expr):
    h, kind = VIS.get(mouth, VIS["X"])
    cy, w = 4.8, 2.7
    dc = CORNER.get(expr, 0.0)
    if expr == "shout" and kind != "closed":
        h = h * 1.3 + 0.6
    lip = (0.50, 0.26, 0.22)
    dark = (0.24, 0.07, 0.06)
    L, R = P(-w, cy + dc), P(w, cy + dc)
    hh = h / 2.0
    if kind == "closed":
        ctx.new_path(); ctx.move_to(*L)
        ctx.curve_to(*P(-1.2, cy + dc + 0.5), *P(1.2, cy + dc + 0.5), *R)
        ctx.set_line_width(max(0.7, 1.0 * S)); _c(ctx, lip); ctx.stroke()
    elif kind == "open":
        ctx.new_path(); ctx.move_to(*L)
        ctx.curve_to(*P(-w * 0.5, cy + dc - hh * 1.2), *P(w * 0.5, cy + dc - hh * 1.2), *R)
        ctx.curve_to(*P(w * 0.5, cy + dc + hh * 1.4), *P(-w * 0.5, cy + dc + hh * 1.4), *L)
        ctx.close_path(); _c(ctx, dark); ctx.fill_preserve()
        ctx.set_line_width(max(0.8, 0.8 * S)); _c(ctx, OUTLINE); ctx.stroke()
        if h > 1.5:  # hàm trên
            _poly(ctx, [P(-w * 0.7, cy + dc - hh * 1.0), P(w * 0.7, cy + dc - hh * 1.0),
                        P(w * 0.7, cy + dc - hh * 0.2), P(-w * 0.7, cy + dc - hh * 0.2)],
                  (0.95, 0.93, 0.88), outline=False)
    elif kind == "round":
        _ell(ctx, P, S, 0, cy + dc * 0.3, 1.5, hh, dark)
    elif kind == "pucker":
        _ell(ctx, P, S, 0, cy + dc * 0.3, 1.0, hh, lip)
    elif kind == "thin":
        _ell(ctx, P, S, 0, cy + dc * 0.5, 2.5, 0.45, dark)
    elif kind == "teeth":
        _poly(ctx, [P(-1.9, cy - 0.4), P(1.9, cy - 0.4), P(1.9, cy + 0.1), P(-1.9, cy + 0.1)],
              (0.95, 0.93, 0.88), lw=0.5)
        _ell(ctx, P, S, 0.2, cy + 0.8, 2.0, 0.7, lip)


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
    # mắt
    ry = 1.1 * blink
    lid = LID.get(expr, LID["neutral"])
    for ex in (-3.1, 3.2):
        _ell(ctx, P, S, ex, -2.2, 1.7, ry, (0.95, 0.93, 0.89))
        pc = P(ex + look[0] * 0.9, -2.2 + look[1] * 0.6 + 0.2)
        _circle(ctx, pc[0], pc[1], 0.8 * S, DARK_HAIR, outline=False)
        lidh = lid * 2 * ry
        _poly(ctx, [P(ex - 1.9, -2.2 - ry - 0.3), P(ex + 1.9, -2.2 - ry - 0.3),
                    P(ex + 1.9, -2.2 - ry + lidh), P(ex - 1.9, -2.2 - ry + lidh)], skin, outline=False)
        _line(ctx, P, S, (ex - 1.8, -2.2 - ry + lidh), (ex + 1.8, -2.2 - ry + lidh), 0.5, DARK_HAIR)
    # lông mày
    bo, bi, bw = BROW.get(expr, BROW["neutral"])
    _line(ctx, P, S, (-6.2, bo), (-0.9, bi), bw * 0.9, DARK_HAIR)
    _line(ctx, P, S, (0.9, bi), (6.2, bo), bw * 0.9, DARK_HAIR)
    # mũi
    _line(ctx, P, S, (0.4, -1.0), (0.9, 2.0), 0.6, shade(skin, 0.6))
    # râu quai nón và ria
    if beard:
        _poly(ctx, [P(-6.2, 4.6), P(-3.5, 8.4), P(0.5, 9.8), P(4.2, 8.2), P(6.4, 4.6),
                    P(4.6, 5.6), P(1.2, 6.4), P(-2.2, 5.6)], (0.13, 0.10, 0.09), outline=False)
        _line(ctx, P, S, (-3.2, 3.6), (0.3, 4.0), 1.3, DARK_HAIR)
        _line(ctx, P, S, (0.3, 4.0), (3.6, 3.5), 1.3, DARK_HAIR)
    _mouth(ctx, P, S, mouth, expr)
    # mũ nhọn sắt có vành và tua đỏ
    if helm:
        bc = P(0, -2.2)
        ctx.new_path(); ctx.arc(bc[0], bc[1], 11 * S, math.pi, TAU); ctx.close_path()
        _c(ctx, metal); ctx.fill_preserve(); _c(ctx, OUTLINE)
        ctx.set_line_width(lw * 1.2); ctx.stroke()
        _lit(ctx, _circ_pts(bc[0], bc[1], 11 * S, 10), 0.2)
        _poly(ctx, [P(-10.8, -3.2), P(10.8, -3.2), P(10.4, -5.2), P(-10.4, -5.2)],
              shade(metal, 0.85), lw=lw)
        _poly(ctx, [P(-11, -2.2), P(-12, 4), P(-7.5, 4), P(-7, -2.2)], shade(metal, 0.8), lw=lw)
        _poly(ctx, [P(-1.5, -12.6), P(1.5, -12.6), P(0, -21)], shade(metal, 1.05), lw=lw)
        _circle(ctx, *P(0, -21), 1.2 * S, trim, outline=False)
        _line(ctx, P, S, (0, -13), (-7, -16), 2.4, cloth_red)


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
    # thân: áo bào + giáp sắt xám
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
    # váy áo
    _body(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2),
                (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    # bản đồ (tay xa)
    if p["map"]:
        _map(ctx, hB)
    # đầu
    head_P = (lambda x, y, hx=hc[0], hy=hc[1]: (hx + x, hy + y))
    blink = 1.0
    _head(ctx, head_P, 1.0, kit, expr, mouth, p["look"], blink)
    # tay gần cầm kích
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
    # cổ
    _poly(ctx, [(-13, -34), (13, -34), (12, -16), (-12, -16)], shade(skin, 0.9), lw=1.5)
    _lit(ctx, [(-13, -34), (13, -34), (12, -16), (-12, -16)], 0.25)
    # thân áo
    torso = [(-42, -16 + breath), (42, -16 + breath), (46, 8), (50, 62), (-50, 62), (-46, 8)]
    _body(ctx, torso, cloth, lw=2.2)
    # cổ áo đỏ
    _poly(ctx, [(-16, -22 + breath), (16, -22 + breath), (0, -4 + breath)], trim, lw=1.5)
    # giáp ngực
    armor_pts = [(-32, -12 + breath), (32, -12 + breath), (36, 20), (-36, 20)]
    _body(ctx, armor_pts, armor, lw=2.0)
    for y in (-2, 8):
        _seg(ctx, (-32, y + breath), (32, y + breath), 1.2, shade(armor, 0.7), outline=False)
    _seg(ctx, (-40, -2), (40, 20), 5, trim, outline=False)
    # vai giáp
    for sx in (-40, 40):
        _circle(ctx, sx, -14 + breath, 14, armor, lw=2.0)
        _lit(ctx, _circ_pts(sx, -14 + breath, 14, 12), 0.22)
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
