# -*- coding: utf-8 -*-
"""NV068 - Lưu Trừng, tướng thủy quân nhà Tống (năm 981).

Vẽ cắt giấy bằng cairo. Gốc (0,0) là điểm chạm đất (view full) hoặc giữa ngực (view bust).
Ánh sáng: một nguồn từ trên-trái (buổi sáng), mảng tối ở bên phải và dưới.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV068", "ten": "Lưu Trừng", "height": 1.0}

TAU = math.tau
ID_COLOR = (0x28 / 255, 0x37 / 255, 0x47 / 255)   # #283747 - màu nhận diện
HAIR = (0.12, 0.10, 0.09)
STEEL = (0.82, 0.84, 0.88)
LIP = (0.50, 0.24, 0.20)
SCLERA = (0.96, 0.94, 0.90)

# Khẩu hình tiếng Việt: (độ mở h, độ rộng w) theo đơn vị bán kính đầu r
VIS = {"X": (0.0, 0.26), "A": (0.30, 0.26), "E": (0.20, 0.34), "I": (0.08, 0.42),
       "O": (0.26, 0.17), "U": (0.18, 0.12), "F": (0.07, 0.28)}
CORNER = {"smile": 0.12, "sad": -0.12, "angry": -0.04, "determined": -0.02, "fear": -0.06}
# Độ mở mắt (theo r), và độ nghiêng mí trên (dương = mí rủ về phía trong)
EYE = {"neutral": (0.11, 0.0), "angry": (0.08, 0.35), "determined": (0.09, 0.22),
       "sad": (0.09, -0.25), "shout": (0.15, 0.0), "smile": (0.05, 0.0), "fear": (0.17, 0.0)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _lit(base, k=0.14):
    return mix(base, (1.0, 1.0, 0.95), k)


def _ellpath(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 1e-3), max(ry, 1e-3))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=1.0):
    _ellpath(ctx, x, y, rx, ry)
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, x, y, rx, ry, a):
    _ellpath(ctx, x, y, rx, ry)
    _c(ctx, (0.05, 0.04, 0.03), a)
    ctx.fill()


def _dot(ctx, x, y, r, rgb):
    _circle(ctx, x, y, r, rgb, outline=False)


# ---------------------------------------------------------------- khuôn mặt
def _brows(ctx, P, r, expr):
    """Lông mày: góc trong (gần sống mũi). Giận hạ, sợ nâng, buồn nâng góc trong."""
    lw = max(1.2, 0.13 * r)
    inner, outer = {"angry": (-0.22, -0.48), "shout": (-0.20, -0.52),
                    "sad": (-0.52, -0.34), "fear": (-0.56, -0.56),
                    "determined": (-0.30, -0.36), "smile": (-0.40, -0.42)}.get(expr, (-0.40, -0.40))
    _seg(ctx, P(-0.55, outer), P(-0.12, inner), lw, HAIR, outline=False)
    _seg(ctx, P(0.12, inner), P(0.55, outer), lw, HAIR, outline=False)


def _eye(ctx, x, y, r, expr, dx):
    """Mắt: lòng trắng, mống, đồng tử, phản quang và mí theo cảm xúc."""
    ry, tilt = EYE.get(expr, EYE["neutral"])
    rx = 0.17 * r
    _ell(ctx, x, y, rx, ry * r, SCLERA, outline=True, lw=max(0.6, 0.05 * r))
    ir = min(0.10 * r, ry * r * 0.9)
    _circle(ctx, x + dx * 0.04 * r, y + 0.01 * r, ir, HAIR, outline=False)
    _dot(ctx, x + dx * 0.04 * r - 0.03 * r, y - 0.02 * r, max(0.6, 0.03 * r), (1, 1, 1))
    if tilt:  # mí nghiêng: mí trên hạ xuống phía trong
        s = 1 if dx > 0 else -1
        p1 = (x - s * rx * 1.05, y - ry * r * (0.3 + 0.5 * tilt) * s * -1 - ry * r * 0.9)
        p2 = (x + s * rx * 1.05, y - ry * r * 0.9 + 0.0)
        _seg(ctx, (x - rx * 1.05, y - ry * r * 0.9 - tilt * r * 0.6 * (-s)),
             (x + rx * 1.05, y - ry * r * 0.9 + tilt * r * 0.6 * (-s)), max(1.2, 0.12 * r), HAIR, outline=False)
    else:
        _seg(ctx, (x - rx * 1.1, y - ry * r * 0.95), (x + rx * 1.1, y - ry * r * 0.95),
             max(1.0, 0.09 * r), HAIR, outline=False)


def _mouth(ctx, cx, cy, r, expr, mouth, skin):
    h, w = VIS.get(mouth, VIS["X"])
    if expr == "shout" and mouth == "X":
        h, w = VIS["A"]
    if expr == "shout":
        h *= 1.2
    if expr == "fear":
        h = max(h, 0.22)
        w *= 1.1
    corner = CORNER.get(expr, 0.0)
    mx, my = cx + 0.36 * r, cy + 0.62 * r
    W, H = w * r, h * r
    lip_rgb = mix(skin, LIP, 0.6)
    if mouth == "F" and h < 0.12:
        _poly(ctx, [(mx - W, my - 0.02 * r), (mx + W, my - 0.02 * r),
                    (mx + W * 0.9, my + 0.05 * r), (mx - W * 0.9, my + 0.05 * r)],
              (0.95, 0.93, 0.88), outline=False)
        _ell(ctx, mx, my + 0.12 * r, W * 0.9, 0.09 * r, lip_rgb, outline=True, lw=max(0.8, 0.07 * r))
        return
    if H < 0.06 * r:
        L = (mx - W, my - corner * r)
        R = (mx + W, my - corner * r)
        ctx.set_line_cap(1)
        ctx.set_line_width(max(1.0, 0.08 * r))
        _c(ctx, lip_rgb)
        ctx.move_to(*L)
        ctx.curve_to(mx - W * 0.4, my + 0.05 * r, mx + W * 0.4, my + 0.05 * r, *R)
        ctx.stroke()
        return
    _ell(ctx, mx, my, W, H, (0.22, 0.08, 0.08), outline=True, lw=max(0.8, 0.1 * r))
    if H > 0.12 * r:
        ctx.save()
        _ellpath(ctx, mx, my, W, H)
        ctx.clip()
        _poly(ctx, [(mx - W, my - H), (mx + W, my - H), (mx + W, my - H + 0.45 * H), (mx - W, my - H + 0.45 * H)],
              (0.95, 0.93, 0.88), outline=False)
        ctx.restore()


def _face(ctx, cx, cy, r, expr, mouth, skin, beard=True):
    P = lambda dx, dy: (cx + dx * r, cy + dy * r)
    lw = max(1.2, 0.2 * r)
    _circle(ctx, *P(-0.92, 0.02), 0.2 * r, shade(skin, 0.85), lw=max(0.8, 0.1 * r))   # tai
    # khối mặt: nền tối bên phải, lớp sáng lệch trên-trái (ánh sáng từ trái trên)
    _circle(ctx, cx, cy, r, shade(skin, 0.72), lw=lw)
    ctx.save()
    ctx.arc(cx, cy, r, 0, TAU)
    ctx.clip()
    _circle(ctx, cx - 0.14 * r, cy - 0.12 * r, 0.9 * r, _lit(skin, 0.10), outline=False)
    ctx.restore()
    ctx.arc(cx, cy, r, 0, TAU)
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _dot(ctx, *P(-0.35, -0.45), 0.22 * r, _lit(skin, 0.35))                           # vệt sáng trán
    _brows(ctx, P, r, expr)
    for ex, dx in ((-0.30, -1), (0.28, 1)):
        x, y = P(ex, -0.12)
        if expr == "smile":
            _seg(ctx, (x - 0.16 * r, y + 0.02 * r), (x + 0.16 * r, y + 0.02 * r),
                 max(1, 0.09 * r), HAIR, outline=False)
        else:
            _eye(ctx, x, y, r, expr, dx)
    _seg(ctx, P(0.45, -0.05), P(0.60, 0.22), max(1.0, 0.09 * r), shade(skin, 0.7), outline=False)  # mũi
    if beard:
        _seg(ctx, P(0.20, 0.36), P(0.62, 0.34), max(1.2, 0.14 * r), HAIR, outline=False)
        _poly(ctx, [P(0.18, 0.78), P(0.50, 0.78), P(0.56, 0.98), P(0.36, 1.06), P(0.14, 0.95)], HAIR, outline=False)
        _seg(ctx, P(-0.75, 0.05), P(-0.62, 0.45), max(1.0, 0.13 * r), HAIR, outline=False)
    _mouth(ctx, cx, cy, r, expr, mouth, skin)


# ---------------------------------------------------------------- mũ, kiếm, khiên
def _helmet(ctx, hx, hy, r, kit):
    """Mũ sắt nhọn kiểu Tống: chỏm tròn, đỉnh nhọn có tua đỏ, vành má sau."""
    metal = hex2rgb(kit.get("mau_giap", "#546E7A"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    cy = hy - 0.52 * r
    _poly(ctx, [(hx - 0.95 * r, cy), (hx - 1.05 * r, cy + 0.55 * r), (hx - 0.55 * r, cy + 0.55 * r),
                (hx - 0.55 * r, cy)], shade(metal, 0.75), lw=max(1, 0.1 * r))
    ctx.arc(hx, cy, 1.1 * r, math.pi, TAU)
    ctx.close_path()
    _c(ctx, metal)
    ctx.fill_preserve()
    ctx.set_line_width(max(1.2, 0.2 * r))
    _c(ctx, OUTLINE)
    ctx.stroke()
    _seg(ctx, (hx + 0.1 * r, cy - 1.05 * r), (hx + 0.1 * r, cy - 1.9 * r), max(1.2, 0.26 * r), metal)
    _dot(ctx, hx + 0.1 * r, cy - 2.0 * r, 0.3 * r, trim)
    _seg(ctx, (hx - 1.0 * r, cy + 0.1 * r), (hx + 1.0 * r, cy + 0.1 * r), max(1, 0.1 * r), shade(metal, 0.55), outline=False)
    _dot(ctx, hx - 0.35 * r, cy - 0.45 * r, 0.2 * r, _lit(metal, 0.35))


def _sword(ctx, hand, ang, trim, length=50.0):
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    tip = (hand[0] + d[0] * length, hand[1] + d[1] * length)
    _seg(ctx, (hand[0] - d[0] * 7, hand[1] - d[1] * 7), hand, 3, (0.25, 0.15, 0.08))
    _seg(ctx, (hand[0] + n[0] * 8, hand[1] + n[1] * 8), (hand[0] - n[0] * 8, hand[1] - n[1] * 8), 2.6, trim)
    _seg(ctx, (hand[0] + d[0] * 2, hand[1] + d[1] * 2), tip, 3.2, STEEL)
    _seg(ctx, (hand[0] + d[0] * 6 + n[0], hand[1] + d[1] * 6 + n[1]),
         (tip[0] - d[0] * 3 + n[0], tip[1] - d[1] * 3 + n[1]), 0.9, (1, 1, 1), outline=False)


def _shield(ctx, hand, kit):
    """Khiên gỗ chữ nhật, gắn trước cổ tay (không lơ lửng)."""
    armor = hex2rgb(kit.get("mau_giap", "#546E7A"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    x, y = hand[0] - 4, hand[1] - 28
    _poly(ctx, [(x, y), (x + 14, y + 2), (x + 14, y + 52), (x, y + 54)], shade(armor, 0.8), lw=2)
    _poly(ctx, [(x + 1.5, y + 3), (x + 12.5, y + 4), (x + 12.5, y + 50), (x + 1.5, y + 51)], shade(armor, 0.95), outline=False)
    _seg(ctx, (x + 7, y + 6), (x + 7, y + 48), 2.2, trim, outline=False)
    _dot(ctx, x + 7, y + 27, 2.2, trim)


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, col)
    _seg(ctx, e, h, 6, col)
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
    return h, a[0] + a[1]


def _leg(ctx, hip, lg, col):
    k = _pt(hip, lg[0], 25)
    f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 9, col)
    _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
          (0.12, 0.09, 0.07), lw=1)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#37474F"))
    armor = hex2rgb(kit.get("mau_giap", "#546E7A"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    pants = shade(cloth, 0.55)

    p = pose(anim, ph, "slash")
    # bóng đổ chân lệch phải (nguồn sáng trên-trái), không xoay
    _shadow(ctx, 6, 0, 46, 7, 0.30)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    hB, aB = _arm(ctx, sh, p["armB"], shade(cloth, 0.8), skin)
    _sword(ctx, hB, aB, trim)
    _leg(ctx, hip, p["legB"], shade(pants, 0.85))

    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    for i in range(1, 4):
        t = i / 4
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 0.9, shade(armor, 0.65), outline=False)
    _seg(ctx, (sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), 2.6, trim, outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 7), (hip[0] + 12, hip[1] - 7), (hip[0] + 13, hip[1] + 1), (hip[0] - 13, hip[1] + 1)],
          ID_COLOR, lw=1.2)
    _seg(ctx, (hip[0] + 6, hip[1] + 1), (hip[0] + 9, hip[1] + 14), 2, trim, outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] + 1), (hip[0] + 12, hip[1] + 1), (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)],
          shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 14, hip[1] + 15), (hip[0] + 14, hip[1] + 15), 2.2, trim, outline=False)
    # khối sáng-tối thân: sáng trái, tối phải
    _poly(ctx, [(torso[3][0] + 1, torso[3][1]), (torso[0][0] - 1, torso[0][1]), (torso[0][0] + 6, torso[0][1]),
                (torso[3][0] + 5, torso[3][1])], _lit(cloth, 0.18), outline=False)
    _poly(ctx, [(torso[1][0] - 6, torso[1][1]), (torso[2][0] - 4, torso[2][1]), (torso[2][0], torso[2][1] + 10),
                (torso[1][0] - 1, torso[1][1] + 10)], shade(cloth, 0.6), outline=False)

    _leg(ctx, hip, p["legF"], pants)
    _face(ctx, head[0], head[1], 11.0, expr, mouth, skin)
    _helmet(ctx, head[0], head[1], 11.0, kit)

    # tay gần cầm khiên đặt trước cổ tay
    hF, aF = _arm(ctx, sh, p["armF"], cloth, skin)
    _shield(ctx, hF, kit)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh nửa người
def _bust(ctx, kit, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#37474F"))
    armor = hex2rgb(kit.get("mau_giap", "#546E7A"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    hx, hy, r = 0.0, -52.0, 30.0

    if expr in ("shout", "angry", "determined"):
        _sword(ctx, (62, -40), 160, trim, length=62)
    _poly(ctx, [(-12, -40), (12, -40), (14, -20), (-14, -20)], shade(skin, 0.8), lw=1.5)   # cổ (bóng phải)
    _poly(ctx, [(-62, 34), (-60, -18), (-38, -30), (0, -34), (38, -30), (60, -18), (62, 34)], cloth)
    _poly(ctx, [(-44, 34), (-46, -14), (-20, -24), (0, -22), (22, -24), (46, -14), (44, 34)], armor, lw=2)
    for i in range(4):
        y = -10 + i * 12
        _seg(ctx, (-44 + i * 1.5, y), (44 - i * 1.5, y), 1.1, shade(armor, 0.65), outline=False)
    _seg(ctx, (-22, -23), (22, -23), 3, trim, outline=False)
    _poly(ctx, [(-48, -2), (48, -2), (48, 8), (-48, 8)], ID_COLOR, lw=1.5)
    _poly(ctx, [(-56, 34), (-58, 10), (-40, 8), (-30, 34)], _lit(cloth, 0.14), outline=False)
    _poly(ctx, [(30, -22), (58, -16), (62, 34), (36, 34)], (0.05, 0.05, 0.05), outline=False)
    _circle(ctx, -50, -18, 14, _lit(armor, 0.08), lw=2)
    _circle(ctx, 50, -18, 14, shade(armor, 0.85), lw=2)
    _face(ctx, hx, hy, r, expr, mouth, skin)
    _helmet(ctx, hx, hy, r, kit)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Lưu Trừng.

    view="full": toàn thân, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead.
    expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt).
    """
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
