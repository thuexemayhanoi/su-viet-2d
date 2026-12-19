# -*- coding: utf-8 -*-
"""NV170 - Ngô Văn Sở, Đại tư mã Tây Sơn (1788). Cắt giấy 2D bằng cairo.

view="full": toàn thân cưỡi ngựa, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m.
view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
Nguồn sáng: phía trên bên trái. Chỉ dùng math, cairo và hàm tiện ích của engine.rig."""
import math
from engine.rig import _seg, _poly, _pt, pose, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV170", "ten": "Ngô Văn Sở", "height": 1.0}

TAU = math.tau
INK = (0.10, 0.07, 0.05)
CHAR_RGB = hex2rgb("#641E16")
STEEL = (0.78, 0.80, 0.84)
HORSE = (0.30, 0.18, 0.10)
LIGHT_SHADE = 0.72

BROW = {"neutral": (-12.0, -12.0), "angry": (-9.0, -14.5), "determined": (-10.5, -12.5),
        "sad": (-16.0, -11.0), "fear": (-16.5, -13.0), "shout": (-15.0, -15.0), "smile": (-13.0, -12.5)}
EYE_OPEN = {"neutral": 1.0, "angry": 0.65, "determined": 0.75, "sad": 0.8,
            "fear": 1.35, "shout": 1.1, "smile": 1.0}
MOUTH_CORNER = {"smile": -2.8, "sad": 2.8, "angry": 0.8}
VISEME = {"A": (4.6, 5.0), "E": (5.6, 3.2), "I": (6.2, 1.8), "O": (3.2, 3.8), "U": (2.6, 2.6), "F": (4.8, 2.4)}
# Khoảng cách dưới để râu không che khoang miệng (miệng ở y 9..19 trong hệ đầu)
MOUTH_BOTTOM = 20.5


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ellipse(ctx, x, y, rx, ry, rgb, outline=True, lw=2.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, x, y, rx, ry, a=0.30):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, a); ctx.fill()


def _wrap(ctx, cx, cy, rx, ry, red, lw):
    """Khăn chít đầu: chỉ phủ phần đỉnh đầu, để lộ trán và mắt."""
    outer, inner = [], []
    for i in range(13):
        t = math.radians(190 + i * 11.5)
        outer.append((cx + rx * 1.04 * math.cos(t), cy + ry * 1.04 * math.sin(t)))
    for i in range(12, -1, -1):
        t = math.radians(190 + i * 11.5)
        inner.append((cx + rx * 0.84 * math.cos(t), cy + ry * 0.86 * math.sin(t)))
    _poly(ctx, outer + inner, red, lw=lw)
    _seg(ctx, (cx - rx * 0.45, cy - ry * 0.80), (cx - rx * 0.05, cy - ry * 0.95),
         max(0.8, 1.6 * ry / 30), mix(red, (1, 1, 1), 0.25), outline=False)
    tail = [(cx - rx * 0.90, cy - ry * 0.50), (cx - rx * 1.45, cy - ry * 0.02),
            (cx - rx * 1.55, cy + ry * 0.30), (cx - rx * 1.10, cy + ry * 0.06)]
    _poly(ctx, tail, mix(red, (0, 0, 0), 0.18), lw=lw)
    _seg(ctx, (cx - rx * 1.00, cy - ry * 0.20), (cx - rx * 1.40, cy + ry * 0.18), 1.2,
         mix(red, (0, 0, 0), 0.4), outline=False)


def _mouth(ctx, cx, cy, k, expr, mouth, lw):
    """Khẩu hình tiếng Việt, có môi trên để đọc rõ hình miệng."""
    def P(x, y):
        return (cx + x * k, cy + y * k)
    dark = (0.22, 0.07, 0.06)
    lip = mix(dark, (0.70, 0.35, 0.28), 0.35)
    if mouth in VISEME or (mouth == "X" and expr in ("shout", "fear")):
        rx, ry = VISEME.get(mouth, (3.8, 4.4) if expr == "shout" else (2.8, 2.8))
        _seg(ctx, P(-rx * 0.9, 14 - ry * 0.9), P(rx * 0.9, 14 - ry * 0.9), max(0.8, 1.1 * k), INK, outline=False)
        _ellipse(ctx, *P(0, 14), rx * k, ry * k, dark, lw=max(1.0, 1.6 * k))
        _ellipse(ctx, *P(0, 14 + ry * 0.35), rx * 0.55 * k, ry * 0.4 * k, lip, outline=False)
        if mouth == "F":
            _poly(ctx, [P(-3.5, 10.2), P(3.5, 10.2), P(3.5, 11.8), P(-3.5, 11.8)], (0.96, 0.95, 0.90), lw=0.6)
    else:
        mc = MOUTH_CORNER.get(expr, 0.0)
        ctx.move_to(*P(-5, 14 + mc))
        ctx.curve_to(*P(-2, 15.5), *P(2, 15.5), *P(5, 14 + mc))
        ctx.set_line_width(max(1.4, 2.4 * k)); _c(ctx, INK); ctx.stroke()
        _seg(ctx, P(-2, 16.5), P(2, 16.5), max(0.6, 0.7 * k), mix(INK, (1, 1, 1), 0.25), outline=False)


def _head(ctx, cx, cy, k, kit, expr, mouth):
    """Đầu: da có khối sáng-tối, khăn đỏ, râu cằm, mắt, lông mày, mũi, miệng."""
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    red = hex2rgb(kit.get("mau_ao", "#C62828"))
    rx, ry = 25 * k, 30 * k
    lw = max(1.2, 2.0 * k)

    def P(x, y):
        return (cx + x * k, cy + y * k)

    _ellipse(ctx, *P(-24, -2), 4.5 * k, 6 * k, shade(skin, 0.9), lw=lw)      # tai
    _ellipse(ctx, cx, cy, rx, ry, shade(skin, 0.70), lw=lw)                  # viền tối
    _ellipse(ctx, cx - 0.05 * rx, cy - 0.04 * ry, rx * 0.94, ry * 0.96, skin, outline=False)
    _ellipse(ctx, cx - 0.35 * rx, cy - 0.45 * ry, rx * 0.38, ry * 0.22, mix(skin, (1, 1, 1), 0.22), outline=False)
    _ellipse(ctx, cx + 0.55 * rx, cy + 0.10 * ry, rx * 0.30, ry * 0.38, shade(skin, 0.82), outline=False)
    _wrap(ctx, cx, cy, rx, ry, red, lw)
    # râu: chỉ ở cằm, bắt đầu dưới khoang miệng; hai má tạo viền mờ, không che môi
    beard = (0.14, 0.10, 0.08)
    _poly(ctx, [P(-12, MOUTH_BOTTOM), P(12, MOUTH_BOTTOM), P(9, 30), P(0, 35), P(-9, 30)],
          beard, lw=max(0.8, lw * 0.6))
    _seg(ctx, P(-5, 23), P(-3, 31), max(0.6, 0.8 * k), mix(beard, (1, 1, 1), 0.22), outline=False)
    _seg(ctx, P(3, 23), P(4, 30), max(0.6, 0.8 * k), mix(beard, (1, 1, 1), 0.22), outline=False)
    # mắt và lông mày
    b_in, b_out = BROW.get(expr, BROW["neutral"])
    for ex in (-8.0, 8.0):
        ey = -4.0
        inner = -1.0 if ex > 0 else 1.0
        if expr == "smile":
            ctx.move_to(*P(ex - 4.5, ey + 1))
            ctx.curve_to(*P(ex - 2, ey - 4), *P(ex + 2, ey - 4), *P(ex + 4.5, ey + 1))
            ctx.set_line_width(lw); _c(ctx, INK); ctx.stroke()
        else:
            op = EYE_OPEN.get(expr, 1.0)
            ry_e = 2.8 * k * op
            _ellipse(ctx, *P(ex, ey), 4.2 * k, ry_e, (0.96, 0.94, 0.90), lw=max(0.8, 1.0 * k))
            _ellipse(ctx, *P(ex + 0.6, ey + 0.2), 1.9 * k, min(1.9 * k, ry_e), (0.06, 0.04, 0.03), outline=False)
            _seg(ctx, P(ex - 4.2, ey - 0.4 * op), P(ex + 4.2, ey - 0.4 * op), max(0.8, 1.1 * k), INK, outline=False)
        bi = (ex + inner * 6, b_in)
        bo = (ex - inner * 6, b_out)
        _seg(ctx, P(*bo), P(*bi), max(1.4, 2.6 * k), (0.12, 0.08, 0.06), outline=False)
    # mũi
    _seg(ctx, P(17, -3), P(20, 6), max(1.0, 1.6 * k), mix(skin, INK, 0.45), outline=False)
    _seg(ctx, P(15, 7), P(20, 7.5), max(1.0, 1.2 * k), mix(skin, INK, 0.35), outline=False)
    _mouth(ctx, cx, cy, k, expr, mouth, lw)


def _sword(ctx, hand, ang, kit):
    gold = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    back = (hand[0] - d[0] * 7, hand[1] - d[1] * 7)
    tip = (hand[0] + d[0] * 46, hand[1] + d[1] * 46)
    _seg(ctx, back, hand, 3, (0.18, 0.10, 0.07))
    _seg(ctx, (hand[0] + n[0] * 6, hand[1] + n[1] * 6), (hand[0] - n[0] * 6, hand[1] - n[1] * 6), 2.5, gold)
    _poly(ctx, [(hand[0] + n[0] * 2.2, hand[1] + n[1] * 2.2), tip,
                (hand[0] - n[0] * 2.2, hand[1] - n[1] * 2.2)], STEEL, lw=1.1)
    _seg(ctx, (hand[0] + d[0] * 6, hand[1] + d[1] * 6), (hand[0] + d[0] * 36, hand[1] + d[1] * 36),
         0.9, (1, 1, 1), outline=False)


def _legpair(ctx, xs, offs, col, ph, amp, bob):
    for x, off in zip(xs, offs):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -70 - bob)
        k = _pt(top, a, 36)
        f = _pt(k, a - (30 if a > 0 else 5), 34)
        _seg(ctx, top, k, 11, col)
        _seg(ctx, k, f, 8, col)
        _seg(ctx, (f[0] - 3, f[1] + 2), (f[0] + 7, f[1] + 2), 6, (0.10, 0.07, 0.05), outline=False)


def _horse(ctx, kit, anim, ph):
    dark = shade(HORSE, 0.7)
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    amp = 34 if run else (18 if anim == "walk" else 0)
    bob = (6 if run else 2) * abs(s) if anim != "idle" else 0.6 * s
    # bóng đổ riêng của ngựa phía dưới bụng (khối tối đổ xuống)
    _shadow(ctx, -5, -56 - bob * 0.2, 70, 6, 0.18)
    _legpair(ctx, (-48, 40), (0.5, 0.0), dark, ph, amp, bob)
    ctx.move_to(-70, -92 - bob); ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7); _c(ctx, (0.10, 0.07, 0.05)); ctx.stroke()
    ctx.save(); ctx.translate(-5, -88 - bob); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    _c(ctx, HORSE); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    # khối sáng trên lưng (nguồn sáng trên trái) và bụng tối
    ctx.save(); ctx.translate(-14, -112 - bob); ctx.scale(40, 6); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, mix(HORSE, (1, 1, 1), 0.18), 0.7); ctx.fill()
    ctx.save(); ctx.translate(-8, -74 - bob); ctx.scale(0.9, 0.16); ctx.arc(0, 0, 60, 0, TAU); ctx.restore()
    _c(ctx, dark, 0.6); ctx.fill()
    nod = 4 * s if run else 0
    _poly(ctx, [(40, -100 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], HORSE)
    _poly(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)], HORSE)
    _seg(ctx, (60, -144 - bob + nod), (36, -102 - bob), 6, (0.10, 0.07, 0.05), outline=False)
    _circle_eye = (74, -136 - bob + nod)
    _ellipse(ctx, _circle_eye[0], _circle_eye[1], 2, 2, (0, 0, 0), outline=False)
    _legpair(ctx, (-38, 50), (0.0, 0.5), HORSE, ph, amp, bob)
    kit_co = hex2rgb(kit.get("mau_co", "#C62828"))
    gold = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)], kit_co)
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, gold, outline=False)


def _rider(ctx, kit, anim, ph, p, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    armor = hex2rgb(kit.get("mau_giap", "#212121"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    pants = shade(armor, 1.3)
    # hông đặt ngay trên yên (yên ở y ≈ -108 trong hệ ngựa)
    hip = (0, -40 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col)
        _seg(ctx, e, h, 6, col)
        _ellipse(ctx, h[0], h[1], 3.2, 3.2, skin, lw=1)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], shade(cloth, 0.8))
    if anim in ("attack", "idle", "walk", "run"):
        _sword(ctx, hB, aB, kit)
    # chân: đùi chạy ra trước trên thân ngựa, cẳng chân rủ xuống bên hông
    k = (hip[0] + 22, hip[1] + 8)
    f = (hip[0] + 18, hip[1] + 30)
    _seg(ctx, hip, k, 9, pants)
    _seg(ctx, k, f, 8, pants)
    _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 4), (f[0] - 4, f[1] + 4)],
          (0.10, 0.08, 0.07), lw=1)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    _poly(ctx, [(hip[0] + 4 * n[0], hip[1] + 4 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
                (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] + 2 * n[0], sh[1] + 2 * n[1])],
          shade(cloth, LIGHT_SHADE), outline=False)
    vest = [(hip[0] - 7 * n[0] - 3 * n[1], hip[1] - 7 * n[1] + 3 * n[0]),
            (hip[0] + 7 * n[0] - 3 * n[1], hip[1] + 7 * n[1] + 3 * n[0]),
            (sh[0] + 7 * n[0], sh[1] + 7 * n[1]), (sh[0] - 7 * n[0], sh[1] - 7 * n[1])]
    _poly(ctx, vest, armor, lw=1.3)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 13, hip[1] + 10),
                (hip[0] - 13, hip[1] + 10)], CHAR_RGB, lw=1.3)
    _seg(ctx, (hip[0] - 12, hip[1] + 4), (hip[0] + 12, hip[1] + 4), 2, trim, outline=False)
    _poly(ctx, [(sh[0] - 6 * n[0], sh[1] - 6 * n[1] - 3), (sh[0] + 6 * n[0], sh[1] + 6 * n[1] - 3),
                (sh[0] + 2 * n[0], sh[1] + 5)], CHAR_RGB, lw=1)
    _head(ctx, head[0], head[1], 0.38, kit, expr, mouth)
    arm(p["armF"], cloth)


def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    if anim not in ("die", "dead"):
        _shadow(ctx, 20, 0, 130, 11)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    _horse(ctx, kit, anim, ph)
    ctx.save(); ctx.translate(-4, -70 - p["bob"])
    _rider(ctx, kit, anim, ph, p, expr, mouth)
    ctx.restore()
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    robe = hex2rgb(kit.get("mau_ao", "#C62828"))
    armor = hex2rgb(kit.get("mau_giap", "#212121"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    breath = 0.6 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, breath)
    body = [(-90, 70), (-90, -6), (-82, -20), (-64, -30), (-40, -35), (40, -35),
            (64, -30), (82, -20), (90, -6), (90, 70)]
    _poly(ctx, body, robe)
    _poly(ctx, [(46, -32), (78, -22), (90, -6), (90, 70), (50, 70), (42, 20)],
          shade(robe, LIGHT_SHADE), outline=False)
    _seg(ctx, (-84, -14), (-70, -26), 2.5, mix(robe, (1, 1, 1), 0.25), outline=False)
    _poly(ctx, [(-30, -30), (30, -30), (24, 70), (-24, 70)], armor, lw=1.5)
    _poly(ctx, [(-30, -34), (30, -34), (0, -4)], CHAR_RGB, lw=1.3)
    _poly(ctx, [(-11, -52), (11, -52), (12, -30), (-12, -30)], skin, lw=1.5)
    _poly(ctx, [(4, -50), (11, -50), (12, -30), (5, -30)], shade(skin, LIGHT_SHADE), outline=False)
    _ellipse(ctx, 2, -36, 24, 6, (0.10, 0.04, 0.03), outline=False)
    _poly(ctx, [(-90, 14), (90, 16), (90, 24), (-90, 22)], trim, lw=1.2)
    _head(ctx, 0, -72, 1.0, kit, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Ngô Văn Sở. view: full | bust; anim: idle|walk|run|attack|die|dead;
    expr: neutral|angry|determined|sad|shout|smile|fear; mouth: X|A|E|I|O|U|F."""
    kit = kit or {}
    if expr not in BROW:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ph = float(ph) % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
