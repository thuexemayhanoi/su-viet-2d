# -*- coding: utf-8 -*-
"""NV081 – Trương Thủ Tiết (Tống, 1075–1076), tướng viện binh.
Cưỡi ngựa, cầm kích, giáp sắt xám, mũ nhọn, râu xám đen. Kit K13 (Quân Tống).
Vẽ bằng pycairo theo phong cách cắt giấy; nguồn sáng từ trên-trái."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        draw_human, draw_horse, pose, _helmet)

META = {"id": "NV081", "ten": "Trương Thủ Tiết", "height": 1.0}

TAU = math.tau
INK = (0.10, 0.07, 0.05)
DARK = (0.08, 0.05, 0.04)
DARKRED = (0.28, 0.06, 0.05)
LIP = (0.72, 0.38, 0.33)
TONGUE = (0.80, 0.42, 0.40)
TEETH = (0.98, 0.96, 0.90)
BEARD = (0.30, 0.29, 0.31)
BEARD_HI = (0.52, 0.51, 0.55)
BEARD_LO = (0.16, 0.15, 0.17)
WHITE = (0.97, 0.97, 0.95)
SKIN_SHADE = (0.85, 0.70, 0.50)
RIM = (1.0, 0.95, 0.80)

K13 = {"mu": "pointed_iron", "khien": "rect_wood", "mau_ao": "#37474F", "mau_giap": "#546E7A",
       "mau_vien": "#E53935", "mau_da": "#D9B38C", "mau_co": "#B71C1C", "chu_tren_co": "宋"}

# lệch mày trong/ngoài, độ mở mắt, độ cong khóe miệng, độ dày mày
EXPR = {
    "neutral":    dict(bi=0.0, bo=0.0, er=2.9, ec=1.0, c=0.25, bw=1.9),
    "angry":      dict(bi=2.6, bo=-1.0, er=2.7, ec=0.45, c=-0.6, bw=2.9),
    "determined": dict(bi=0.9, bo=0.2, er=2.6, ec=0.7, c=0.0, bw=2.6),
    "sad":        dict(bi=-2.0, bo=1.2, er=2.8, ec=1.0, c=-1.3, bw=1.7),
    "shout":      dict(bi=-1.5, bo=-1.8, er=3.4, ec=1.0, c=-0.2, bw=1.9),
    "smile":      dict(bi=-0.3, bo=-0.3, er=2.8, ec=0.0, c=1.0, bw=1.7),
    "fear":       dict(bi=-2.2, bo=-1.2, er=3.6, ec=1.0, c=-0.6, bw=1.5),
}
# (rộng, cao) tương đối của khẩu hình; sàn tối thiểu để đọc được
MOUTH_SIZE = {"A": (1.3, 1.5), "E": (1.4, 0.85), "I": (1.5, 0.5),
              "O": (0.95, 0.95), "U": (0.7, 0.7)}


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _rgba(ctx, rgb); ctx.fill()


def _ground(ctx, rx):
    """Bóng đổ dưới chân: ánh sáng từ trên-trái nên bóng lệch nhẹ sang phải."""
    ctx.save(); ctx.translate(4, 0); ctx.scale(1, 0.16); ctx.arc(0, 0, rx, 0, TAU); ctx.restore()
    _rgba(ctx, (0.05, 0.03, 0.02), 0.30); ctx.fill()


def _shade_side(ctx, r, a=0.22):
    """Mặt tối đổ khối phía phải; điểm sáng trên-trái trên trán/má."""
    ctx.save()
    ctx.arc(0, 0, r, 0, TAU); ctx.clip()
    ctx.rectangle(0.25 * r, -r, 2 * r, 2 * r)
    _rgba(ctx, (0.05, 0.03, 0.02), a); ctx.fill()
    _ell(ctx, -0.38 * r, -0.48 * r, 0.34 * r, 0.24 * r, (1.0, 0.95, 0.85))
    ctx.restore()


def _brows(ctx, e):
    ctx.set_line_cap(1); ctx.set_line_width(e["bw"]); _rgba(ctx, DARK)
    ctx.move_to(-5.4, -0.8 + e["bo"]); ctx.line_to(-0.8, -0.8 + e["bi"]); ctx.stroke()
    ctx.move_to(1.2, -0.8 + e["bi"]); ctx.line_to(5.6, -0.8 + e["bo"]); ctx.stroke()


def _eyes(ctx, e):
    for ex, ey in ((-2.6, 1.4), (3.0, 1.4)):
        if e["ec"] == 0:  # mắt cười: cung ^
            ctx.set_line_cap(1); ctx.set_line_width(1.5); _rgba(ctx, DARK)
            ctx.arc(ex, ey + 0.8, 1.9, math.pi * 1.15, math.pi * 1.85); ctx.stroke()
        else:
            ctx.save(); ctx.translate(ex, ey); ctx.scale(1, e["ec"])
            ctx.arc(0, 0, e["er"], 0, TAU); ctx.restore()
            _rgba(ctx, WHITE); ctx.fill_preserve()
            ctx.set_line_width(0.6); _rgba(ctx, DARK); ctx.stroke()
            _circle(ctx, ex + 0.3, ey + 0.2 * e["ec"], 1.25, DARK, outline=False)
            _circle(ctx, ex + 0.8, ey - 0.4 * e["ec"], 0.4, WHITE, outline=False)
            # mí trên đậm để đọc ánh mắt
            ctx.set_line_cap(1); ctx.set_line_width(0.7); _rgba(ctx, DARK)
            ctx.arc(ex, ey, e["er"] + 0.2, math.pi * 1.1, math.pi * 1.9); ctx.stroke()
        _seg(ctx, (ex - 1.8, ey + 1.7), (ex + 1.8, ey + 1.7), 0.4, shade(SKIN_SHADE, 0.7), outline=False)


def _mouth(ctx, shape, sz):
    x, y, hw = 1.2, 6.2, 2.4 * sz
    if shape == "X":  # ngậm môi: m, b, p
        _seg(ctx, (x - hw, y - 0.4), (x + hw, y - 0.4), 0.7, INK, outline=False)
        ctx.move_to(x - hw, y - 0.4)
        ctx.curve_to(x - hw / 3, y + 1.0, x + hw / 3, y + 1.0, x + hw, y - 0.4)
        ctx.set_line_cap(1); ctx.set_line_width(1.6); _rgba(ctx, LIP); ctx.stroke()
        return
    if shape == "F":  # ph, v: răng trên chạm môi dưới
        _ell(ctx, x, y + 0.5, hw * 0.9 + 0.6, 1.6, INK)
        _ell(ctx, x, y + 0.5, hw * 0.9, 1.3, LIP)
        _poly(ctx, [(x - hw * 0.6, y - 0.8), (x + hw * 0.6, y - 0.8),
                    (x + hw * 0.6, y + 0.2), (x - hw * 0.6, y + 0.2)], TEETH, lw=0.5)
        return
    m = MOUTH_SIZE.get(shape, (0.8, 0.7))
    rx, ry = hw * m[0], hw * m[1]
    _ell(ctx, x, y, rx + 0.8, ry + 0.8, INK)
    _ell(ctx, x, y, rx + 0.3, ry + 0.3, LIP)      # viền môi sáng để đọc trên nền da
    _ell(ctx, x, y, rx, ry, DARKRED)
    if shape == "A":
        _ell(ctx, x, y + ry * 0.5, rx * 0.55, ry * 0.45, TONGUE)
    elif shape in ("E", "I"):  # hàm trên lộ răng
        _poly(ctx, [(x - rx * 0.7, y - ry * 0.85), (x + rx * 0.7, y - ry * 0.85),
                    (x + rx * 0.7, y - ry * 0.3), (x - rx * 0.7, y - ry * 0.3)], TEETH, outline=False)
    elif shape == "O":
        _ell(ctx, x, y, rx * 0.5, ry * 0.5, (0.35, 0.10, 0.08))


def _beard(ctx):
    """Râu xám đen: ria, râu cằm có 3 lớp (tối, giữa, sáng) để có khối."""
    _poly(ctx, [(-5.8, 6.6), (-3.2, 8.2), (0.4, 8.8), (3.8, 8.0), (5.0, 6.6),
                (3.8, 12.2), (-0.4, 13.0), (-4.4, 11.6)], BEARD, lw=0.9)
    _poly(ctx, [(-4.0, 9.0), (-0.4, 9.8), (3.0, 9.0), (1.2, 11.6), (-2.4, 11.8)], BEARD_LO, outline=False)
    _poly(ctx, [(-4.9, 7.6), (-3.2, 8.6), (-3.8, 10.8), (-5.2, 9.6)], BEARD_HI, outline=False)
    _poly(ctx, [(-2.6, 4.4), (4.2, 4.4), (3.6, 5.3), (-2.0, 5.3)], BEARD, lw=0.6)
    _poly(ctx, [(-2.2, 4.5), (-0.2, 4.5), (-0.5, 5.0), (-2.0, 5.0)], BEARD_HI, outline=False)


def _face(ctx, expr, mouth):
    """Mặt trong hệ tọa độ đầu: tâm (0,0), bán kính 9.5, nhìn sang phải."""
    e = EXPR.get(expr, EXPR["neutral"])
    _shade_side(ctx, 9.5, 0.22)
    _seg(ctx, (-4.8, 0.4), (-3.9, 2.8), 0.6, shade(SKIN_SHADE, 0.7), outline=False)   # nếp mắt
    _eyes(ctx, e)
    _brows(ctx, e)
    _seg(ctx, (0.6, 2.2), (1.7, 3.6), 1.1, shade(SKIN_SHADE, 0.6), outline=False)     # sống mũi
    _circle(ctx, 1.8, 3.7, 0.55, shade(SKIN_SHADE, 0.5), outline=False)
    _ell(ctx, -3.8, 3.2, 1.3, 0.8, shade(SKIN_SHADE, 0.85))
    _beard(ctx)
    _mouth(ctx, mouth, 1.3 if (expr in ("shout", "fear") and mouth == "A") else 1.0)


def _head_overlay(ctx, k, expr, mouth, hx, hy):
    """Đầu toàn thân: che đầu gốc của draw_human bằng cổ áo, rồi vẽ mặt phóng 1.2 lần."""
    skin = hex2rgb(k.get("mau_da", "#D9B38C"))
    cloth = hex2rgb(k.get("mau_ao", "#37474F"))
    ctx.save()
    ctx.translate(hx, hy)
    _poly(ctx, [(-6.5, 8.5), (6.5, 8.5), (7.0, 14.5), (-7.0, 14.5)], cloth, lw=1.0)
    ctx.save(); ctx.scale(1.2, 1.2)
    _circle(ctx, 0, 0, 9.5, skin, lw=1.5)
    _face(ctx, expr, mouth)
    _helmet(ctx, k.get("mu", "pointed_iron"), 0, 0, k)
    _rgba(ctx, RIM, 0.35); ctx.set_line_width(1.2)
    ctx.arc(0, 0, 10.6, math.pi * 1.1, math.pi * 1.4); ctx.stroke()   # viền sáng mép mũ/đầu
    ctx.restore()
    ctx.restore()


def _neck(p, lean_deg, hip_y):
    """Vị trí đầu theo đúng công thức draw_human (hip + thân nghiêng)."""
    L = math.radians(lean_deg)
    return (-42 * math.sin(L), hip_y - 42 * math.cos(L))


def _full(ctx, k, anim, ph, expr, mouth):
    if anim in ("die", "dead"):
        _ground(ctx, 60)
        p = pose(anim, ph, "slash")
        ctx.save()
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
        draw_human(ctx, k, "general", anim, ph, 1.0, cape=True, beard=False)
        hx, hy = _neck(p, p["lean"], -50 - p["bob"])
        _head_overlay(ctx, k, expr, mouth, hx, hy)
        ctx.restore()
        return
    if anim in ("idle", "walk", "run", "attack"):
        _ground(ctx, 105)
        run = anim in ("run", "attack")
        nod = 3.0 * math.sin(TAU * ph * (2 if run else 1)) if run else 0.6 * math.sin(TAU * ph)
        draw_horse(ctx, k, anim, ph, rider_unit="general", general=True)
        p = pose("attack" if anim == "attack" else "idle", ph, "slash")
        ctx.save()
        ctx.translate(-4, -70)
        hx, hy = _neck(p, p["lean"], -28)
        _head_overlay(ctx, k, expr, mouth, hx, hy + nod)
        ctx.restore()
        return
    _ground(ctx, 45)
    draw_human(ctx, k, "general", anim, ph, 1.0, cape=True, beard=False)
    p = pose(anim, ph, "slash")
    hx, hy = _neck(p, p["lean"], -50 - p["bob"])
    _head_overlay(ctx, k, expr, mouth, hx, hy)


def _pauldron(ctx, cx, cy, armor, flip):
    """Pauldron giáp: nửa vòng nhiều lớp, có viền sáng trên-trái."""
    s = -1 if flip else 1
    pts = [(cx + s * 4, cy - 14), (cx + s * 22, cy - 12), (cx + s * 26, cy + 2),
           (cx + s * 20, cy + 16), (cx + s * 4, cy + 14)]
    _poly(ctx, pts, armor if not flip else shade(armor, 0.8), lw=1.5)
    _seg(ctx, (cx + s * 6, cy - 6), (cx + s * 20, cy - 4), 1.2, mix(armor, RIM, 0.45), outline=False)
    _seg(ctx, (cx + s * 6, cy + 4), (cx + s * 20, cy + 6), 1.2, shade(armor, 0.6), outline=False)


def _bust(ctx, k, expr, mouth):
    """Cận cảnh nửa người. Gốc ở giữa ngực; đầu ở (0,-36), phóng 2.4 lần."""
    cloth = hex2rgb(k.get("mau_ao", "#37474F"))
    armor = hex2rgb(k.get("mau_giap", "#546E7A"))
    trim = hex2rgb(k.get("mau_vien", "#E53935"))
    skin = hex2rgb(k.get("mau_da", "#D9B38C"))
    _poly(ctx, [(-70, 60), (-74, 26), (-60, -4), (-30, -18), (30, -18), (60, -4), (74, 26), (70, 60)], cloth)
    _poly(ctx, [(-10, -30), (10, -30), (12, -12), (-12, -12)], shade(skin, 0.85))
    _poly(ctx, [(-4, -30), (4, -30), (5, -16), (-5, -16)], shade(skin, 0.7), outline=False)
    _seg(ctx, (-14, -14), (0, -6), 2.5, trim, outline=False)
    _seg(ctx, (14, -14), (0, -6), 2.5, trim, outline=False)
    _poly(ctx, [(-46, -12), (46, -12), (50, 46), (-50, 46)], armor, lw=1.5)
    _poly(ctx, [(4, -12), (46, -12), (50, 46), (4, 46)], shade(armor, 0.72), outline=False)
    _poly(ctx, [(-44, -8), (-22, -8), (-26, 16), (-42, 14)], mix(armor, RIM, 0.22), outline=False)
    for yy in (4, 22, 40):
        _seg(ctx, (-46, yy - 2), (46, yy), 1.2, shade(armor, 0.6), outline=False)
    _pauldron(ctx, -50, -10, armor, False)
    _pauldron(ctx, 50, -10, armor, True)
    _seg(ctx, (-50, 44), (50, 44), 5, trim)
    ctx.save()
    ctx.translate(0, -36); ctx.scale(2.4, 2.4)
    _circle(ctx, 0, 0, 9.5, skin, lw=0.9)
    _face(ctx, expr, mouth)
    _helmet(ctx, k.get("mu", "pointed_iron"), 0, 0, k)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m, quay mặt sang phải.
    view="bust": cận cảnh nửa người, gốc ở giữa ngực.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    k = dict(K13)
    k.update(kit or {})
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, k, expr, mouth)
    else:
        _full(ctx, k, anim, ph % 1.0, expr, mouth)
    ctx.restore()
