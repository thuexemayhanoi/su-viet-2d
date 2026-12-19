# -*- coding: utf-8 -*-
"""NV128 - Hoàng Phúc, thượng thư cai trị nhà Minh (1409–1414).
Quan văn, mũ cánh chuồn, áo dài tay rộng, đai đỏ sẫm. Vẽ cắt giấy 2D bằng cairo.
view="full": gốc tại điểm chạm đất, nhìn sang phải, 100 đơn vị = 1,8 m.
view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV128", "ten": "Hoàng Phúc", "height": 1.0}

TAU = math.tau
SASH = hex2rgb("#641E16")
INK = (0.12, 0.07, 0.05)
BEARD = (0.78, 0.76, 0.74)         # râu bạc sáng, viền đậm để đọc ở cỡ nhỏ
BEARD_DK = (0.46, 0.44, 0.42)
CAPC = (0.09, 0.08, 0.07)
SHOE = (0.10, 0.08, 0.07)
MOUTH_IN = (0.32, 0.08, 0.07)
EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")
VISEMES = "XAEIOUF"
HEM = -14                          # gấu áo cao hơn để chân lộ ra
MS = 2.4                           # hệ số phóng khẩu hình để đọc ở cỡ nhỏ


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, lw=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.05), max(ry, 0.05))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if lw > 0:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, INK)
        ctx.stroke()
    else:
        ctx.fill()


def _shadow(ctx, x, rx):
    """Bóng đổ mềm dưới chân; nguồn sáng ở trên-trái nên bóng lệch sang phải."""
    ctx.save()
    ctx.translate(x, 0)
    ctx.scale(rx, 5)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.30)
    ctx.fill()


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(bob=0.0, lean=0.0, sway=0.0, legs=0.0, rot=0.0,
             armF=(12, 20), armB=(-12, 20))
    if anim == "idle":
        p.update(bob=0.6 * s, sway=0.8 * s, armF=(10 + 2 * s, 16), armB=(-10 - 2 * s, 16))
    elif anim in ("walk", "run"):
        k = 1.0 if anim == "walk" else 1.7
        p.update(bob=2.4 * k * abs(s), lean=2.5 * k, sway=2.2 * s, legs=12 * k * s,
                 armF=(12 + 16 * k * s, 22), armB=(-12 - 16 * k * s, 22))
    elif anim == "attack":
        # lấy đà lùi tay, rồi vung mạnh về trước và thu lại
        if ph < 0.35:
            k = ph / 0.35
            armF = (-30 * k, 25 + 10 * k)
            lean = -2 * k
        else:
            k = min(1.0, (ph - 0.35) / 0.25)
            armF = (-30 + 110 * k, 35 - 25 * k)
            lean = -2 + 12 * k
        p.update(lean=lean, sway=2 * k if ph >= 0.35 else 0.0, legs=8 * k,
                 armF=armF, armB=(-10 + 26 * k, 30))
    elif anim == "die":
        t = min(1.0, ph * 1.3)
        p.update(rot=-95 * t, sway=-4 * t, armF=(60 + 60 * ph, 30),
                 armB=(-40 * ph, 30), legs=6 * ph)
    elif anim == "dead":
        p.update(rot=-95, sway=-4, armF=(120, 30), armB=(-60, 25))
    return p


def _sleeve(ctx, sh, a0, a1, cloth, trim, skin=None):
    """Tay áo rộng: đoạn vai-khuỷu thu nhỏ, đoạn cẳng loe ra, có viền cổ tay và bàn tay."""
    e = _pt(sh, a0, 15)
    h = _pt(e, a0 + a1, 14)
    _seg(ctx, sh, e, 9, cloth)
    _seg(ctx, e, h, 13, cloth)
    cuff = a0 + a1
    _seg(ctx, _pt(h, cuff + 90, 6), _pt(h, cuff - 90, 6), 2, trim, outline=False)
    if skin is not None:
        _circle(ctx, *_pt(h, cuff, 5), 3.6, skin, lw=0.9)
    return h


# ---------------------------------------------------------------- khuôn mặt
# lông mày: (y đầu trong gần mũi, y đầu ngoài) theo đơn vị R; âm = cao hơn
BROW = {"neutral": (-0.26, -0.26), "angry": (-0.10, -0.40), "determined": (-0.18, -0.30),
        "sad": (-0.38, -0.16), "shout": (-0.14, -0.42), "smile": (-0.30, -0.32),
        "fear": (-0.44, -0.46)}


def _eye(ctx, x, y, R, expr, lw):
    if expr == "smile":                                   # mắt cười: vòng cung lên
        ctx.arc(x, y + 0.04 * R, 0.20 * R, math.pi * 1.15, math.pi * 1.85)
        ctx.set_line_width(max(1.2, lw * 2.0))
        _c(ctx, INK)
        ctx.stroke()
        return
    rx, ry = 0.22 * R, 0.18 * R                           # kích thước tối thiểu để đọc được
    if expr in ("shout", "fear"):
        rx, ry = 0.26 * R, 0.25 * R
    elif expr in ("angry", "determined"):
        ry = 0.09 * R
    elif expr == "sad":
        ry = 0.13 * R
    _ell(ctx, x, y, rx, ry, (0.97, 0.95, 0.90), lw=max(0.6, lw * 0.8))
    pr = 0.11 * R if expr not in ("shout", "fear") else 0.13 * R
    _circle(ctx, x + 0.03 * R, y + 0.01 * R, pr, INK, outline=False)
    if expr in ("angry", "determined", "sad"):           # mí trên sụp xuống
        d = 0.18 if expr == "sad" else -0.12
        _seg(ctx, (x - rx, y - ry * 0.6 + d * R * 0.2), (x + rx, y - ry * 0.6 - d * R * 0.2),
             max(1.2, lw * 2.4), INK, outline=False)


def _mouth(ctx, expr, mouth, R, lw):
    cx, cy = 0.40 * R, 0.44 * R
    corner = {"smile": -0.07, "sad": 0.09, "angry": 0.03, "fear": 0.0}.get(expr, 0.0)
    vis = mouth if mouth in VISEMES else "X"
    if vis == "X" and expr in ("shout", "fear"):
        vis = "O"
    if vis == "X":                                        # m, b, p: môi ngậm
        ctx.move_to(cx - 0.20 * R, cy + corner * R)
        ctx.curve_to(cx - 0.05 * R, cy + corner * R * 0.5 + 0.03 * R,
                     cx + 0.05 * R, cy + corner * R * 0.5 + 0.03 * R,
                     cx + 0.20 * R, cy + corner * R)
        ctx.set_line_width(max(1.2, lw * 2.4))
        ctx.set_line_cap(1)
        _c(ctx, INK)
        ctx.stroke()
        return
    g = MS
    if vis == "A":                                        # a, ă, â: há rộng, lưỡi đỏ
        _ell(ctx, cx, cy, 0.14 * R * g * 0.6, 0.13 * R * g * 0.6, MOUTH_IN, lw=max(0.6, lw * 0.9))
        _ell(ctx, cx, cy + 0.05 * R * g * 0.6, 0.07 * R * g * 0.6, 0.04 * R * g * 0.6, (0.80, 0.35, 0.35))
    elif vis == "E":                                      # e, ê: mở vừa
        _ell(ctx, cx, cy, 0.16 * R * g * 0.6, 0.09 * R * g * 0.6, MOUTH_IN, lw=max(0.6, lw * 0.9))
    elif vis == "I":                                      # i, y: bè ngang
        _ell(ctx, cx, cy, 0.18 * R * g * 0.6, 0.05 * R * g * 0.6, MOUTH_IN, lw=max(0.6, lw * 0.7))
    elif vis == "O":                                      # o, ô, ơ: tròn
        _ell(ctx, cx, cy, 0.08 * R * g * 0.6, 0.11 * R * g * 0.6, MOUTH_IN, lw=max(0.6, lw * 0.9))
    elif vis == "U":                                      # u, ư: chu môi
        _ell(ctx, cx, cy, 0.06 * R * g * 0.6, 0.06 * R * g * 0.6, MOUTH_IN, lw=max(0.6, lw * 1.3))
    elif vis == "F":                                      # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(cx - 0.18 * R, cy - 0.04 * R), (cx + 0.18 * R, cy - 0.04 * R),
                    (cx + 0.18 * R, cy + 0.05 * R), (cx - 0.18 * R, cy + 0.05 * R)],
              (0.96, 0.95, 0.90), lw=0.6)
        _seg(ctx, (cx - 0.16 * R, cy + 0.11 * R), (cx + 0.16 * R, cy + 0.11 * R),
             max(1.2, lw * 1.8), (0.50, 0.25, 0.20), outline=False)


def _beard(ctx, hx, hy, R, lw):
    """Râu dài neo cằm, ria mép và chòm râu cằm; vẽ trước mặt để miệng nằm trên."""
    _poly(ctx, [(hx - 0.42 * R, hy + 0.30 * R), (hx + 0.55 * R, hy + 0.30 * R),
                (hx + 0.70 * R, hy + 0.75 * R), (hx + 0.45 * R, hy + 1.45 * R),
                (hx + 0.02 * R, hy + 1.58 * R), (hx - 0.30 * R, hy + 0.95 * R)],
          BEARD, lw=max(0.9, lw * 0.9))
    _seg(ctx, (hx + 0.15 * R, hy + 0.98 * R), (hx + 0.42 * R, hy + 0.78 * R), max(1.0, lw),
         BEARD_DK, outline=False)
    _seg(ctx, (hx - 0.05 * R, hy + 1.12 * R), (hx + 0.30 * R, hy + 1.20 * R), max(1.0, lw * 0.8),
         BEARD_DK, outline=False)


def _face(ctx, cx, cy, R, expr, mouth, skin):
    """Mắt, lông mày, mũi, ria, miệng. Mặt hướng sang phải (3/4)."""
    def P(u, v):
        return (cx + u * R, cy + v * R)

    lw = max(0.8, R * 0.10)
    dark = shade(skin, 0.62)
    for (u, v) in ((0.10, -0.10), (0.48, -0.14)):         # mắt xa và gần
        _eye(ctx, *P(u, v), R, expr, lw)
    bi, bo = BROW.get(expr, BROW["neutral"])
    for (u, v) in ((0.10, -0.10), (0.48, -0.14)):         # lông mày dày
        x, y = P(u, v)
        _seg(ctx, (x - 0.18 * R, y + bo * R), (x + 0.18 * R, y + bi * R), max(1.8, lw * 2.4), INK, outline=False)
    _seg(ctx, P(0.42, -0.04), P(0.62, 0.14), max(1.0, lw * 1.0), dark, outline=False)   # mũi
    _seg(ctx, P(0.33, 0.24), P(0.48, 0.24), max(1.2, lw * 1.4), INK, outline=False)     # ria
    _mouth(ctx, expr, mouth, R, lw)


def _cap(ctx, hx, hy, R, trim):
    """Mũ cánh chuồn: chỏm thấp hơn, để lộ trán; hai cánh ngang."""
    lw = max(0.6, R * 0.08)
    _poly(ctx, [(hx - 1.6 * R, hy - 1.15 * R), (hx - 0.8 * R, hy - 1.05 * R),
                (hx - 0.8 * R, hy - 0.75 * R), (hx - 2.2 * R, hy - 0.95 * R)], CAPC, lw=lw)
    _poly(ctx, [(hx + 0.8 * R, hy - 1.05 * R), (hx + 1.8 * R, hy - 1.15 * R),
                (hx + 1.7 * R, hy - 0.92 * R), (hx + 0.8 * R, hy - 0.78 * R)], CAPC, lw=lw)
    _poly(ctx, [(hx - 0.95 * R, hy - 0.52 * R), (hx + 0.95 * R, hy - 0.52 * R),
                (hx + 0.80 * R, hy - 1.42 * R), (hx - 0.75 * R, hy - 1.42 * R)], CAPC, lw=lw)
    _seg(ctx, (hx - 0.95 * R, hy - 0.52 * R), (hx + 0.95 * R, hy - 0.52 * R),
         max(1.0, R * 0.12), trim, outline=False)
    _seg(ctx, (hx - 0.75 * R, hy - 1.18 * R), (hx + 0.75 * R, hy - 1.18 * R),
         max(0.8, R * 0.07), trim, outline=False)
    _poly(ctx, [(hx - 0.95 * R, hy - 0.52 * R), (hx + 0.95 * R, hy - 0.52 * R),
                (hx + 0.95 * R, hy - 0.40 * R), (hx - 0.95 * R, hy - 0.40 * R)],
          (0.25, 0.22, 0.20), outline=False)


def _head(ctx, hx, hy, R, expr, mouth, skin, trim, beard=True):
    lw = max(0.6, R * 0.1)
    _circle(ctx, hx - 0.75 * R, hy + 0.1 * R, 0.26 * R, skin, lw=lw)          # tai
    _circle(ctx, hx, hy, R, skin, lw=max(0.8, R * 0.15))
    # ánh sáng trên-trái và tối đổ khối bên phải (nguồn sáng trên-trái)
    _ell(ctx, hx - 0.38 * R, hy - 0.45 * R, 0.30 * R, 0.18 * R, mix(skin, (1, 1, 1), 0.35))
    _ell(ctx, hx + 0.72 * R, hy + 0.10 * R, 0.22 * R, 0.55 * R, shade(skin, 0.82))
    _ell(ctx, hx + 0.10 * R, hy + 1.00 * R, 0.55 * R, 0.12 * R, shade(skin, 0.70))  # bóng cằm
    if beard:
        _beard(ctx, hx, hy, R, lw)
    _face(ctx, hx, hy, R, expr, mouth, skin)
    _cap(ctx, hx, hy, R, trim)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    p = _pose(anim, ph)
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    pants = shade(cloth, 0.55)
    sw, bob = p["sway"], p["bob"]

    fall = p["rot"] < -60
    _shadow(ctx, 6, 26 + (14 if fall else 0))
    if p["rot"]:
        ctx.rotate(math.radians(p["rot"]))

    hip = (sw * 0.4, -46 - bob)
    sh = (hip[0] + p["lean"] * 0.8 + sw * 0.2, -80 - bob)

    _sleeve(ctx, (sh[0] - 9, sh[1] + 4), *p["armB"], shade(cloth, 0.78), trim, skin)

    feet = [(hip[0] - 9 - p["legs"], -5), (hip[0] + 9 + p["legs"], -5)]
    for f in feet:
        _seg(ctx, (hip[0] + (f[0] - hip[0]) * 0.3, hip[1]), (f[0], f[1] - 4), 10, pants)
    for f in feet:
        _poly(ctx, [(f[0] - 6, -6), (f[0] + 7, -6), (f[0] + 8, -1), (f[0] - 6, -1)], SHOE, lw=1.0)

    robe = [(sh[0] - 10, sh[1]), (sh[0] + 10, sh[1]), (hip[0] + 13, hip[1]),
            (hip[0] + 21, HEM), (hip[0] - 21, HEM), (hip[0] - 13, hip[1])]
    _poly(ctx, robe, cloth, lw=1.6)
    _poly(ctx, [(sh[0] + 3, sh[1]), (sh[0] + 10, sh[1]), (hip[0] + 13, hip[1]),
                (hip[0] + 21, HEM), (hip[0] + 8, HEM), (hip[0] + 4, hip[1])],
          shade(cloth, 0.72), outline=False)
    _poly(ctx, [(sh[0] - 9, sh[1] + 2), (sh[0] - 4, sh[1] + 2), (hip[0] - 8, hip[1]),
                (hip[0] - 15, HEM), (hip[0] - 19, HEM)], mix(cloth, (1, 1, 1), 0.12), outline=False)
    _seg(ctx, (sh[0] - 7, sh[1] + 1), (sh[0] + 7, sh[1] + 1), 2, trim, outline=False)
    _seg(ctx, (sh[0] + 7, sh[1] + 1), (hip[0] + 4, hip[1] + 4), 2, trim, outline=False)
    _seg(ctx, (hip[0] - 21, HEM + 2), (hip[0] + 21, HEM + 2), 3, trim, outline=False)
    _poly(ctx, [(hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1),
                (hip[0] + 14, hip[1] + 4), (hip[0] - 14, hip[1] + 4)], SASH, lw=1.0)
    _seg(ctx, (hip[0] + 8, hip[1] + 4), (hip[0] + 11, hip[1] + 20), 4, SASH)

    _sleeve(ctx, (sh[0] + 9, sh[1] + 4), *p["armF"], cloth, trim, skin)

    hx, hy = sh[0] + 3, sh[1] - 13
    _head(ctx, hx, hy, 9.5, expr, mouth, skin, trim)


def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    breath = 1.2 * math.sin(TAU * ph)
    _poly(ctx, [(-48, -26), (-22, -34), (22, -34), (48, -26), (62, 60), (-62, 60)],
          cloth, lw=2.0)
    _poly(ctx, [(-48, -26), (-62, 60), (-40, 60), (-28, -20)], mix(cloth, (1, 1, 1), 0.12), lw=1.5)
    _poly(ctx, [(48, -26), (62, 60), (40, 60), (28, -20)], shade(cloth, 0.7), outline=False)
    _poly(ctx, [(-20, -34), (20, -34), (4, 4)], shade(cloth, 0.6), lw=1.2)
    _seg(ctx, (-22, -34), (4, 4), 2.5, trim, outline=False)
    _seg(ctx, (22, -34), (4, 4), 2.5, trim, outline=False)
    _poly(ctx, [(-62, 14), (-40, 4), (-34, 52), (-60, 58)], shade(cloth, 0.85), lw=1.5)
    _circle(ctx, -48, 50, 6, skin, lw=1.0)
    _poly(ctx, [(62, 14), (40, 4), (34, 52), (60, 58)], shade(cloth, 0.7), lw=1.5)
    _circle(ctx, 48, 50, 6, shade(skin, 0.85), lw=1.0)
    _seg(ctx, (-60, 22), (60, 22), 10, SASH, outline=False)
    _seg(ctx, (-60, 30), (60, 30), 2.5, trim, outline=False)
    # bóng đầu đổ xuống cổ áo (ánh sáng trên-trái)
    _ell(ctx, 6, -30, 26, 8, shade(cloth, 0.55))
    _head(ctx, 2, -58 + breath * 0.5, 22, expr, mouth, skin, trim)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Hoàng Phúc. Xem docstring module để biết hệ tọa độ, anim, view, expr, mouth."""
    kit = kit or {}
    if expr not in EXPRS:
        expr = "neutral"
    if mouth not in VISEMES:
        mouth = "X"
    ph = ph % 1.0
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, kit, ph, expr, mouth)
        else:
            _full(ctx, kit, anim, ph, expr, mouth)
    finally:
        ctx.restore()
