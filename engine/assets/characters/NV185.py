# -*- coding: utf-8 -*-
"""NV185 - Chiêu Tăng, tướng Xiêm (1784–1785). Vẽ cutout 2D bằng cairo.

view="full": toàn thân, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m, quay mặt sang phải.
view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
Ánh sáng: một nguồn từ trên-trái (buổi sáng); mặt phải tối, bóng đổ dưới chân.
Không đọc file, không mạng, không random toàn cục."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV185", "ten": "Chiêu Tăng", "height": 1.0}

TAU = math.tau
GOLD = hex2rgb("#B7950B")
GOLD_HI = mix(GOLD, (1.0, 1.0, 0.85), 0.45)
HAIR = (0.08, 0.06, 0.05)
INK = (0.16, 0.07, 0.04)          # nét mặt nâu sẫm
LIP = (0.52, 0.20, 0.16)
DARK = (0.12, 0.03, 0.02)
TEETH = (0.97, 0.95, 0.88)
IRON = (0.80, 0.82, 0.86)
BOOT = (0.16, 0.11, 0.08)

# Tham số lông mày theo biểu cảm: (lệch trái, lệch phải, nâng chung)
BROW = {
    "neutral": (0.0, 0.0, 0.0), "angry": (-1.0, 1.2, 0.0), "determined": (0.0, 0.2, 0.0),
    "sad": (0.9, -1.1, 0.0), "shout": (-0.6, -0.6, -1.3), "smile": (-0.2, -0.3, -0.4),
    "fear": (0.8, -0.8, -1.4),
}


# ---------------------------------------------------------------- tiện ích nét
def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _stroke(ctx, pts, w, rgb, a=1.0):
    """Nét đơn không viền (dùng cho chi tiết mặt, mỏng)."""
    ctx.set_line_cap(1); ctx.set_line_join(1)
    ctx.set_line_width(w); _c(ctx, rgb, a)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _colors(kit):
    return {
        "cloth": hex2rgb(kit.get("mau_ao", "#F9A825")),
        "armor": hex2rgb(kit.get("mau_giap", "#8D6E63")),
        "red": hex2rgb(kit.get("mau_vien", "#D50000")),
        "skin": hex2rgb(kit.get("mau_da", "#B07A4F")),
    }


def _ground(ctx, w=46.0):
    ctx.save(); ctx.translate(0, 1); ctx.scale(w, 5.0); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28); ctx.fill()


# ---------------------------------------------------------------- mặt
def _eye(ctx, x, y, s, expr, lw):
    """Mắt: s = hệ số kích thước (mắt xa nhỏ hơn)."""
    if expr == "smile":
        _stroke(ctx, [(x - 1.3 * s, y + 0.3), (x, y - 0.9 * s), (x + 1.3 * s, y + 0.3)], lw, INK)
        return
    if expr == "fear":
        _ell(ctx, x, y, 1.5 * s, 1.7 * s, (0.98, 0.96, 0.92))
        _ell(ctx, x + 0.1, y, 0.6 * s, 0.8 * s, DARK)
        return
    rx, ry, dy = {
        "neutral": (1.1, 1.3, 0), "angry": (1.2, 0.6, 0.3), "determined": (1.2, 0.7, 0.2),
        "sad": (1.0, 1.1, 0.4), "shout": (1.3, 1.6, 0), }.get(expr, (1.1, 1.3, 0))
    _ell(ctx, x, y + dy, rx * s, ry * s, DARK)
    _ell(ctx, x + 0.35 * s, y + dy - 0.45 * s, 0.35 * s, 0.35 * s, (1, 1, 1))  # ánh mắt
    if expr in ("angry", "determined"):   # mí trên sụp xuống
        _stroke(ctx, [(x - 1.5 * s, y - 0.4), (x + 1.5 * s, y - 0.1)], lw, INK)
    if expr == "sad":                     # mí dưới trễ
        _stroke(ctx, [(x - 1.1 * s, y + 1.3 * s), (x + 1.1 * s, y + 1.0 * s)], 0.5, INK, 0.7)


def _mouth(ctx, v, expr):
    """Khẩu hình tiếng Việt: X ngậm | A | E | I | O | U | F."""
    cy = {"smile": -0.9, "sad": 0.9, "angry": 0.5}.get(expr, 0.0)
    mx, my = 5.9, 4.8
    k = 1.5 if expr == "shout" else 1.0
    if expr == "shout" and v == "X":
        v = "A"
    if v == "X":        # m, b, p: hai môi khép lại, có cung cười/cau theo cảm xúc
        _stroke(ctx, [(mx - 2.0, my + cy * 0.6), (mx, my + 0.35 + cy * 0.25), (mx + 2.0, my + cy * 0.6)], 1.0, LIP)
        _stroke(ctx, [(mx - 1.6, my + 0.9), (mx + 1.8, my + 0.9)], 0.4, shade(LIP, 0.6), 0.5)
    elif v == "A":      # a, ă, â: miệng mở rộng, lưỡi thấp
        _ell(ctx, mx, my + 0.3, 1.9 * k, 2.3 * k, DARK, outline=True, lw=0.6)
        _ell(ctx, mx + 0.2, my + 1.5 * k, 1.1 * k, 0.5 * k, (0.7, 0.25, 0.22))
    elif v == "E":      # e, ê: miệng vừa, mở ngang
        _ell(ctx, mx, my + 0.2, 2.4 * k, 1.2 * k, DARK, outline=True, lw=0.6)
    elif v == "I":      # i, y: môi kéo ngang, hé
        _ell(ctx, mx, my + 0.1 + cy * 0.2, 1.9, 0.55, DARK)
        _stroke(ctx, [(mx - 2.3, my - 0.2 + cy), (mx, my + 0.4), (mx + 2.3, my - 0.2 + cy)], 0.8, LIP)
    elif v == "O":      # o, ô, ơ: môi tròn
        _ell(ctx, mx, my + 0.2, 1.5 * k, 1.7 * k, DARK, outline=True, lw=0.9)
        _ell(ctx, mx, my + 0.2, 2.0 * k, 2.2 * k, LIP)
        _ell(ctx, mx, my + 0.2, 1.3 * k, 1.5 * k, DARK)
    elif v == "U":      # u, ư: môi chúm nhô ra
        _ell(ctx, mx + 0.9, my + 0.2, 1.4, 1.4, LIP, outline=True, lw=0.5)
        _ell(ctx, mx + 1.0, my + 0.2, 0.8, 0.9, DARK)
    elif v == "F":      # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(mx - 1.8, my - 0.3), (mx + 1.5, my - 0.3), (mx + 1.5, my + 0.5), (mx - 1.8, my + 0.5)], TEETH, lw=0.4)
        _ell(ctx, mx - 0.1, my + 1.0, 1.9, 0.7, LIP, outline=True, lw=0.4)
    else:
        _stroke(ctx, [(mx - 2.0, my + cy), (mx + 2.0, my + cy)], 0.9, LIP)


def _head(ctx, kit, expr, mouth, ph, cols):
    """Đầu vẽ quanh (0,0), bán kính 10 đơn vị (nhân với scale khi cận cảnh)."""
    skin = cols["skin"]
    red = cols["red"]
    _ell(ctx, -2.5, -1.0, 8.6, 8.2, HAIR)                       # tóc búi phía sau
    _ell(ctx, -1.5, 1.6, 1.8, 2.4, shade(skin, 0.85), outline=True, lw=0.6)   # tai
    _circle(ctx, 0, 0, 10, skin, lw=1.0)                       # mặt
    _poly(ctx, [(9.2, -0.6), (11.0, 2.2), (9.0, 2.9)], skin, lw=0.7)          # sống mũi
    _stroke(ctx, [(9.2, 2.9), (8.2, 3.1)], 0.6, INK)            # cánh mũi
    _ell(ctx, -5.2, -4.2, 2.6, 1.4, mix(skin, (1, 1, 1), 0.35))   # ánh sáng trên-trái
    dl, dr, lift = BROW.get(expr, BROW["neutral"])
    _stroke(ctx, [(2.4, -3.8 + lift + dl), (6.6, -3.8 + lift + dr)], 0.9, INK)   # lông mày gần
    _stroke(ctx, [(-0.2, -3.6 + lift), (1.6, -3.8 + lift)], 0.7, INK, 0.8)       # lông mày xa
    _eye(ctx, 4.6, -1.4, 1.0, expr, 0.6)
    _eye(ctx, 1.4, -1.6, 0.75, expr, 0.5)
    if expr == "angry":                                          # nếp nhăn trán
        _stroke(ctx, [(1.0, -6.6), (2.6, -6.2)], 0.5, INK, 0.7)
        _stroke(ctx, [(0.4, -5.8), (1.8, -5.3)], 0.5, INK, 0.5)
    if expr == "determined":                                     # hàm siết
        _stroke(ctx, [(0.5, 7.8), (4.0, 8.0)], 0.5, INK, 0.6)
    _mouth(ctx, mouth, expr)
    _stroke(ctx, [(-3.0, 9.4), (2.5, 9.9)], 0.4, shade(skin, 0.7), 0.5)  # đường cằm dưới
    # mũ nhọn vàng kiểu Xiêm
    _poly(ctx, [(-10.5, -3.0), (10.0, -4.0), (9.2, -8.0), (-10.8, -7.6)], GOLD, lw=0.9)
    _poly(ctx, [(-11.0, -6.6), (10.2, -7.4), (10.0, -9.2), (-11.2, -8.6)], red, lw=0.6)
    ctx.move_to(-10.0, -7.0)
    ctx.curve_to(-10.5, -17.0, -6.0, -24.0, 1.0, -30.0)
    ctx.curve_to(4.0, -32.5, 7.5, -34.5, 9.5, -33.0)
    ctx.curve_to(5.5, -27.5, 4.2, -21.0, 5.2, -14.0)
    ctx.curve_to(4.0, -11.0, 1.5, -9.2, -2.0, -9.0)
    ctx.close_path()
    _c(ctx, GOLD); ctx.fill_preserve(); ctx.set_line_width(1.0); _c(ctx, OUTLINE); ctx.stroke()
    _stroke(ctx, [(-7.5, -10.5), (-5.0, -18.0), (-1.5, -24.0)], 0.7, GOLD_HI, 0.9)   # ánh vàng
    _circle(ctx, 0.2, -10.8, 1.2, red, lw=0.4)                  # ngọc đỏ trên mũ


# ---------------------------------------------------------------- tay / kiếm
def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, col)
    _seg(ctx, e, h, 6, col)
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1.0)
    return h, a[0] + a[1]


def _sword(ctx, hand, ang):
    """Kiếm (saber): chuôi, tay gươm vàng, lưỡi sắt cong nhẹ."""
    a = math.radians(ang)
    d = (math.sin(a), math.cos(a))
    n = (-d[1], d[0])
    g = (hand[0] + d[0] * 4, hand[1] + d[1] * 4)
    tip = (hand[0] + d[0] * 48 + n[0] * 2, hand[1] + d[1] * 48 + n[1] * 2)
    _seg(ctx, (hand[0] - d[0] * 6, hand[1] - d[1] * 6), g, 2.4, (0.30, 0.20, 0.10))
    _seg(ctx, (g[0] - n[0] * 7, g[1] - n[1] * 7), (g[0] + n[0] * 7, g[1] + n[1] * 7), 2.4, GOLD)
    mid = (g[0] + d[0] * 22 + n[0] * 1.5, g[1] + d[1] * 22 + n[1] * 1.5)
    _poly(ctx, [(g[0] + n[0] * 1.6, g[1] + n[1] * 1.6), mid, tip, (g[0] - n[0] * 1.6, g[1] - n[1] * 1.6)], IRON, lw=1.0)
    _stroke(ctx, [(g[0] - n[0] * 0.2, g[1] - n[1] * 0.2), (tip[0] - n[0] * 0.3, tip[1] - n[1] * 0.3)], 0.5, (0.95, 0.96, 0.98), 0.9)


def _trail(ctx, sh, ang, ph):
    """Vệt chém mờ khi tấn công."""
    base = math.pi / 2 - math.radians(ang)
    ctx.set_line_cap(1)
    ctx.arc(sh[0], sh[1], 50, base - 1.1, base)
    ctx.set_line_width(5); ctx.set_source_rgba(1, 0.97, 0.85, 0.35 * min(1.0, ph * 3)); ctx.stroke()


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth, cols):
    cloth, armor, red, skin = cols["cloth"], cols["armor"], cols["red"], cols["skin"]
    pants = shade(cloth, 0.55)
    _ground(ctx)
    p = pose(anim, ph, "slash")
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]) if not p["sit"] else (0, -28)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col)
        _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], BOOT, lw=1)

    # áo choàng đỏ phía sau, bay theo gió
    flutter = 4 * math.sin(TAU * ph) if anim in ("walk", "run", "attack") else 1.5 * math.sin(TAU * ph)
    _poly(ctx, [(sh[0] - 4, sh[1] - 2), (sh[0] + 5, sh[1] + 1), (hip[0] + 8, hip[1] + 40),
                (hip[0] - 30 + flutter, hip[1] + 36), (hip[0] - 34 + flutter, hip[1] + 26)],
          shade(red, 0.85), lw=1.6)
    # tay xa + kiếm
    hB, aB = _arm(ctx, sh, p["armB"], shade(cloth, 0.78), skin)
    if anim == "attack":
        _trail(ctx, sh, aB, ph)
    _sword(ctx, hB, aB)
    leg(p["legB"], shade(pants, 0.8))
    # thân áo vàng + sáng/tối
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth, lw=1.6)
    tl, tr, br, bl = torso[3], torso[2], torso[1], torso[0]
    _poly(ctx, [mix(tl, tr, 0.45), tr, br, mix(bl, br, 0.45)], shade(cloth, 0.78), outline=False)
    # giáp vảy nâu
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.2)
    for i in range(1, 3):
        t = i / 3
        _stroke(ctx, [mix(vest[0], vest[3], t), mix(vest[1], vest[2], t)], 0.7, shade(armor, 0.65), 0.8)
    _circle(ctx, mid[0] + 3 * n[0], mid[1] + 3 * n[1] - 1, 2.2, GOLD, lw=0.6)    # huy hiệu vàng
    # thắt lưng đỏ + váy
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)],
          shade(cloth, 0.9), lw=1.4)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, red, outline=False)
    leg(p["legF"], pants)
    # đầu + mũ
    ctx.save(); ctx.translate(head[0], head[1])
    _head(ctx, kit, expr, mouth, ph, cols)
    ctx.restore()
    # tay gần: khiên da tròn đeo trước
    hF, aF = _arm(ctx, sh, p["armF"], cloth, skin)
    _circle(ctx, hF[0] + 4, hF[1] - 4, 16, (0.45, 0.30, 0.18), lw=2.0)
    _circle(ctx, hF[0] + 4, hF[1] - 4, 4, GOLD, lw=0.8)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth, cols):
    cloth, armor, red, skin = cols["cloth"], cols["armor"], cols["red"], cols["skin"]
    bob = 1.2 * math.sin(TAU * ph)
    ctx.save(); ctx.translate(0, bob)
    # áo choàng đỏ phía sau bên trái
    _poly(ctx, [(-30, -24), (-58, -4), (-64, 80), (-18, 80)], shade(red, 0.85), lw=2.2)
    # thân áo vàng + nửa tối bên phải
    _poly(ctx, [(-46, 80), (-48, -4), (-30, -22), (30, -22), (48, -4), (46, 80)], cloth, lw=2.2)
    _poly(ctx, [(4, -20), (30, -22), (48, -4), (46, 80), (6, 80)], shade(cloth, 0.78), outline=False)
    # giáp vảy nâu + viền đỏ
    _poly(ctx, [(-36, -16), (36, -16), (40, 30), (-40, 30)], armor, lw=1.8)
    for y in (-2, 12):
        _stroke(ctx, [(-38, y), (38, y)], 1.2, shade(armor, 0.65), 0.8)
    _seg(ctx, (-40, 30), (40, 30), 4, red)
    _circle(ctx, 0, 14, 7, GOLD, lw=1.4)            # huy hiệu vàng
    _circle(ctx, 0, 14, 3, red, lw=0.6)
    # cổ
    _poly(ctx, [(-9, -24), (9, -24), (9, -12), (-9, -12)], shade(skin, 0.9), lw=1.4)
    # đầu cao ~60 đơn vị
    ctx.save(); ctx.translate(0, -38); ctx.scale(3.0, 3.0)
    _head(ctx, kit, expr, mouth, ph, cols)
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Chiêu Tăng. Xem docstring đầu module về view/anim/expr/mouth."""
    kit = kit or {}
    cols = _colors(kit)
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph % 1.0, expr, mouth, cols)
    else:
        _full(ctx, kit, anim, ph % 1.0, expr, mouth, cols)
    ctx.restore()
