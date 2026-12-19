# -*- coding: utf-8 -*-
"""NV030 - Lý Thiên Bảo (Anh Lý Nam Đế, Vạn Xuân, 545-550).
Phong cách cắt giấy 2D bằng cairo. Gốc tọa độ: điểm chạm đất (view full) hoặc giữa ngực (view bust).
Áo đỏ #943126, giáp đỏ cũ, mũ đồng chóp, kiếm, áo choàng đỏ. Ánh sáng chính chiếu từ trên-trái."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV030", "ten": "Lý Thiên Bảo", "height": 1.0}

TAU = math.tau
ROBE_RGB = "#943126"
HAIR = (0.08, 0.06, 0.05)
BEARD = (0.15, 0.12, 0.11)
GREY = (0.66, 0.64, 0.62)
LIP = (0.52, 0.22, 0.18)
MOUTH_IN = (0.22, 0.08, 0.06)
TEETH = (0.95, 0.93, 0.86)
WHITE = (0.96, 0.95, 0.92)
IRON = (0.78, 0.78, 0.80)
WOOD = (0.35, 0.22, 0.12)

KIT_DEFAULT = {"mau_da": "#C68E5A", "mau_giap": "#795548", "mau_vien": "#FFD54F", "mau_co": "#B71C1C"}

# Khẩu hình: (nửa rộng, nửa mở, dịch tới, có răng trên)
MOUTH = {
    "X": (1.7, 0.0, 0.0, False),
    "A": (1.8, 2.4, 0.0, False),
    "E": (2.3, 1.2, 0.0, False),
    "I": (2.8, 0.5, 0.0, False),
    "O": (1.2, 1.6, 0.0, False),
    "U": (1.0, 1.0, 1.2, False),
    "F": (2.0, 0.6, 0.0, True),
}

# Biểu cảm: brow=(dy lông ngoài, dy lông trong), eh=nửa cao mắt, lid=độ nặng mí,
# corner=độ rủ khóe miệng (âm = cười), open=mở thêm, wide=rộng thêm, bw=độ dày lông mày
EXPR = {
    "neutral":    dict(brow=(0.0, 0.0), eh=0.9, lid=0.0, corner=0.0, open=0.0, wide=0.0, bw=0.7),
    "angry":      dict(brow=(-0.8, 1.0), eh=0.6, lid=0.9, corner=0.5, open=0.0, wide=0.0, bw=1.0),
    "determined": dict(brow=(0.3, 0.5), eh=0.55, lid=0.6, corner=0.3, open=0.0, wide=0.0, bw=0.95),
    "sad":        dict(brow=(0.6, -0.9), eh=0.75, lid=0.0, corner=1.0, open=0.0, wide=0.0, bw=0.6),
    "shout":      dict(brow=(-1.0, -1.0), eh=1.3, lid=0.0, corner=0.0, open=1.4, wide=0.3, bw=0.8),
    "smile":      dict(brow=(-0.3, -0.3), eh=0.4, lid=0.0, corner=-1.0, open=0.0, wide=0.4, bw=0.6),
    "fear":       dict(brow=(-1.2, -1.2), eh=1.35, lid=0.0, corner=0.4, open=0.5, wide=0.5, bw=0.6),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, cx, cy, rx, ry, rgb, lw=0.6, outline=True):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, pts, rgb, w):
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_width(w)
    _c(ctx, rgb)
    ctx.stroke()


# ---------------------------------------------------------------- khuôn mặt
def _brow(ctx, xc, y, dy_out, dy_in, bw):
    _line(ctx, [(xc - 1.6, y + dy_out), (xc + 0.2, y + (dy_out + dy_in) * 0.5 - 0.2), (xc + 1.6, y + dy_in)], HAIR, bw)


def _eye(ctx, xc, yc, e, expr):
    if expr == "smile":
        _line(ctx, [(xc - 1.2, yc + 0.3), (xc, yc - 0.5), (xc + 1.2, yc + 0.3)], HAIR, 0.6)
        return
    _ell(ctx, xc, yc, 1.2, e["eh"], WHITE, lw=0.4)
    _circle(ctx, xc + 0.3, yc + 0.1, 0.6, HAIR, outline=False)
    if e["lid"] > 0:
        top = yc - e["eh"]
        _line(ctx, [(xc - 1.4, top - 0.1), (xc + 1.4, top + e["lid"] * 0.9)], HAIR, 0.9)


def _mouth(ctx, expr, shape):
    e = EXPR[expr]
    w, h, fwd, teeth = MOUTH[shape]
    mx, my = 6.0 + fwd, 5.3
    w += e["wide"]
    h += e["open"]
    c = e["corner"]
    if h < 0.25 and not teeth:
        # ngậm môi: đường môi khép, khóe miệng theo biểu cảm
        ctx.move_to(mx - w, my + c)
        ctx.curve_to(mx - w * 0.4, my + c * 0.6 + 0.3, mx + w * 0.4, my + c * 0.6 + 0.3, mx + w, my + c)
        ctx.set_line_width(0.55)
        _c(ctx, LIP)
        ctx.stroke()
        return
    if shape == "U":
        _circle(ctx, mx, my, h, MOUTH_IN, outline=False)
        ctx.arc(mx, my, h, 0, TAU)
        ctx.set_line_width(0.7)
        _c(ctx, LIP)
        ctx.stroke()
        return
    pts = [(mx - w, my + c), (mx - w * 0.4, my - h + c * 0.4), (mx + w * 0.4, my - h + c * 0.4),
           (mx + w, my + c), (mx + w * 0.5, my + h + c * 0.6), (mx - w * 0.5, my + h + c * 0.6)]
    if h >= 0.25:
        _poly(ctx, pts, MOUTH_IN, lw=0.5)
    if teeth:
        _poly(ctx, [(mx - w * 0.75, my - 0.2 + c * 0.3), (mx + w * 0.75, my + 0.1 + c * 0.3),
                    (mx + w * 0.7, my + 0.6 + c * 0.3), (mx - w * 0.7, my + 0.4 + c * 0.3)], TEETH, outline=False)
    if h < 0.25:
        _line(ctx, [(mx - w, my + c), (mx + w, my + c)], LIP, 0.5)


def _head(ctx, K, expr, mouth, skin, bust):
    """Vẽ đầu trong hệ tọa độ cục bộ (tâm đầu = 0,0, bán kính ~10). Caller đặt tỉ lệ."""
    e = EXPR[expr]
    gold = hex2rgb(K["mau_vien"])
    metal = mix(hex2rgb(K["mau_giap"]), (0.85, 0.62, 0.22), 0.4)
    # tóc sau gáy và búi
    _ell(ctx, -3.0, 0.5, 8.4, 9.4, HAIR, outline=False)
    _circle(ctx, -8.6, -2.5, 3.2, HAIR, lw=0.6)
    # mặt
    _ell(ctx, 0, 0, 9.5, 10.3, skin, lw=0.6)
    _ell(ctx, -1.2, 0.6, 1.5, 2.4, shade(skin, 0.88), lw=0.5)
    # tóc mai xám ở thái dương
    cap = []
    for i in range(14):
        a = math.pi * (1.0 + 0.95 * i / 13)
        cap.append((9.6 * math.cos(a), 10.4 * math.sin(a)))
    _poly(ctx, cap + [(0, 0)], HAIR, lw=0.5)
    _line(ctx, [(-6.5, -6.0), (-4.5, -2.5)], GREY, 0.5)
    # mũ đồng chóp (theo kit)
    _ell(ctx, 0, -6.0, 13.5, 2.8, metal, lw=0.6)
    _poly(ctx, [(-11.5, -6.3), (11.5, -6.3), (1.0, -21.5)], metal, lw=0.6)
    _line(ctx, [(-13.0, -6.0), (13.0, -6.0)], gold, 0.8)
    _line(ctx, [(-8.5, -1.0), (-6.0, 6.0)], (0.3, 0.2, 0.1), 0.6)
    # lông mày
    _brow(ctx, 2.8, -4.2, e["brow"][0], e["brow"][1], e["bw"])
    _brow(ctx, 6.2, -4.3, e["brow"][0], e["brow"][1], e["bw"])
    # mắt
    _eye(ctx, 2.8, -1.3, e, expr)
    _eye(ctx, 6.2, -1.5, e, expr)
    # mũi
    _line(ctx, [(7.8, -0.5), (8.8, 2.6)], shade(skin, 0.7), 0.6)
    _circle(ctx, 7.6, 2.8, 0.5, shade(skin, 0.6), outline=False)
    # râu ngắn, ria mép, vài sợi bạc
    _poly(ctx, [(2.6, 6.4), (5.0, 6.0), (8.4, 6.4), (8.0, 9.2), (6.4, 11.0), (4.0, 10.8), (2.2, 8.4)], BEARD, lw=0.5)
    _line(ctx, [(4.4, 6.6), (6.6, 6.4), (8.2, 6.8)], BEARD, 1.2)
    _line(ctx, [(4.6, 8.8), (5.4, 9.8)], GREY, 0.45)
    _line(ctx, [(7.0, 8.4), (6.8, 9.6)], GREY, 0.45)
    # miệng
    _mouth(ctx, expr, mouth if mouth in MOUTH else "X")
    if bust:
        _line(ctx, [(-2.0, 6.5), (-4.0, 10.0)], BEARD, 0.8)


# ---------------------------------------------------------------- thân
def _sword(ctx, h, a, gold):
    r = math.radians(a)
    d = (math.sin(r), math.cos(r))
    g = (-d[1], d[0])
    tip = (h[0] + d[0] * 46, h[1] + d[1] * 46)
    _seg(ctx, h, tip, 2.6, IRON)
    _seg(ctx, (h[0] - d[0] * 6, h[1] - d[1] * 6), (h[0] + d[0] * 1, h[1] + d[1] * 1), 3.2, WOOD)
    gc = (h[0] + d[0] * 1, h[1] + d[1] * 1)
    _seg(ctx, (gc[0] - g[0] * 5, gc[1] - g[1] * 5), (gc[0] + g[0] * 5, gc[1] + g[1] * 5), 2, gold)
    _circle(ctx, h[0] - d[0] * 7, h[1] - d[1] * 7, 1.8, gold, lw=0.6)


def _torso(ctx, K, hip, sh, lean, cloth, armor, gold):
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    # bóng đổ: phía phải (xa nguồn sáng) sẫm hơn
    _poly(ctx, [(hip[0] + 3, hip[1]), (torso[1][0], torso[1][1]), (torso[2][0], torso[2][1]),
                (sh[0] + 2, sh[1] + 1)], shade(cloth, 0.78), outline=False)
    # giáp đỏ cũ: vạt giáp, các dải ghép, vết mòn
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    for i in range(1, 3):
        t = i / 3
        a1 = mix(vest[0], vest[3], t)
        a2 = mix(vest[1], vest[2], t)
        _seg(ctx, a1, a2, 1, shade(armor, 0.7), outline=False)
    for k in range(3):
        _circle(ctx, mid[0] - 4 + k * 4, mid[1] + 3 - k, 0.9, mix(armor, (0.9, 0.8, 0.7), 0.35), outline=False)
    # cổ áo vàng
    _seg(ctx, (sh[0] - 7 * n[0], sh[1] - 7 * n[1] + 1), (sh[0] + 7 * n[0], sh[1] + 7 * n[1] + 1), 2, gold, outline=False)


def _full(ctx, K, anim, ph, expr, mouth, skin, gold, armor, cloth, cape, pants):
    if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
        anim = "idle"
    p = pose(anim, ph, "slash")
    _ell(ctx, 0, 1.5, 40, 5.5, (0.10, 0.08, 0.06), outline=False)     # bóng dưới chân
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col)
        _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col)
        _seg(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1]

    # áo choàng đỏ phía sau
    _poly(ctx, [(sh[0] - 3, sh[1] - 2), (sh[0] + 4, sh[1]), (hip[0] - 14, hip[1] + 38),
                (hip[0] - 36, hip[1] + 30)], cape, lw=1.5)
    hB, aB = arm(p["armB"], shade(cloth, 0.8))
    sword_back = anim == "attack"
    if sword_back:
        _sword(ctx, hB, aB, gold)
    leg(p["legB"], shade(pants, 0.85))
    _torso(ctx, K, hip, sh, lean, cloth, armor, gold)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, gold, outline=False)
    leg(p["legF"], pants)
    ctx.save()
    ctx.translate(head[0], head[1])
    _head(ctx, K, expr, mouth, skin, bust=False)
    ctx.restore()
    hF, aF = arm(p["armF"], cloth)
    if not sword_back:
        _sword(ctx, hF, aF, gold)
    if anim == "attack" and 0.12 < ph < 0.6:
        ctx.set_line_width(6)
        ctx.arc(sh[0], sh[1], 70, -1.3, 0.5)
        _c(ctx, gold, 0.35)
        ctx.stroke()
    ctx.restore()


def _bust(ctx, K, ph, expr, mouth, skin, gold, armor, cloth, cape):
    breath = 0.8 * math.sin(TAU * ph)
    tilt = {"shout": -6, "fear": 5, "sad": 4, "smile": 3}.get(expr, 0)
    _poly(ctx, [(-62, 60), (-58, 6), (-30, -16 + breath), (-12, -22 + breath),
                (12, -22 + breath), (30, -16 + breath), (58, 6), (62, 60)], cape, lw=2)
    _poly(ctx, [(-12, -22 + breath), (-10, -36 + breath), (10, -36 + breath), (12, -22 + breath)], skin)
    _poly(ctx, [(-50, 60), (-44, -6 + breath), (40, -6 + breath), (46, 60)], cloth, lw=2)
    _poly(ctx, [(12, -20 + breath), (30, -15 + breath), (52, 4 + breath), (56, 60), (20, 60)],
          shade(cloth, 0.78), outline=False)
    _poly(ctx, [(-46, 60), (-40, -8 + breath), (40, -8 + breath), (46, 60)], armor, lw=1.8)
    for row in range(3):
        y = 8 + row * 14 + breath
        _line(ctx, [(-40, y), (40, y)], shade(armor, 0.7), 0.8)
    for k in range(4):
        _circle(ctx, -18 + k * 12, 16 + breath, 1.2, mix(armor, (0.9, 0.8, 0.7), 0.35), outline=False)
    _poly(ctx, [(-16, -14 + breath), (0, 2 + breath), (16, -14 + breath), (12, -22 + breath), (-12, -22 + breath)],
          gold, lw=1.2)
    ctx.save()
    ctx.translate(0, -62 + breath)
    ctx.rotate(math.radians(tilt))
    ctx.scale(3.0, 3.0)
    _head(ctx, K, expr, mouth, skin, bust=True)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất (100 đơn vị = 1,8 m).
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
    expr: neutral|angry|determined|sad|shout|smile|fear; mouth: X|A|E|I|O|U|F."""
    K = dict(KIT_DEFAULT)
    K.update({k: v for k, v in (kit or {}).items() if isinstance(v, str)})
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in MOUTH:
        mouth = "X"
    ph = float(ph) % 1.0
    skin = hex2rgb(K["mau_da"])
    gold = hex2rgb(K["mau_vien"])
    armor = mix(hex2rgb(K["mau_giap"]), (0.58, 0.19, 0.15), 0.45)   # giáp đỏ cũ
    cloth = hex2rgb(ROBE_RGB)
    cape = shade(hex2rgb(K["mau_co"]), 0.9)
    pants = shade(cloth, 0.6)
    ctx.save()
    if view == "bust":
        _bust(ctx, K, ph, expr, mouth, skin, gold, armor, cloth, cape)
    else:
        _full(ctx, K, anim, ph, expr, mouth, skin, gold, armor, cloth, cape, pants)
    ctx.restore()
