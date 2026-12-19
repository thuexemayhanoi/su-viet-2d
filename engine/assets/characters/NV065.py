# -*- coding: utf-8 -*-
"""NV065 – Phạm Cự Lượng, Đại tướng quân Đại Cồ Việt (979–980).
Vẽ cắt giấy 2D bằng cairo: giáp đồng nâu vàng, mũ đồng nón, râu ngắn, cưỡi ngựa trắng cầm giáo.
view="full": toàn thân, gốc tại điểm chạm đất. view="bust": cận cảnh, gốc giữa ngực."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        draw_horse, pose, _helmet)

META = {"id": "NV065", "ten": "Phạm Cự Lượng", "height": 1.0}

TAU = math.tau
HAIR = (0.13, 0.09, 0.07)
BEARD = (0.17, 0.12, 0.09)
WHITE = (0.96, 0.94, 0.88)
DARK_MOUTH = (0.28, 0.08, 0.06)
LIP = (0.62, 0.34, 0.27)
BRONZE = (0.62, 0.45, 0.20)

KIT_DEFAULT = {
    "mu": "conical_bronze", "khien": "rattan_round",
    "mau_ao": "#B26A00", "mau_giap": "#8A6A2E", "mau_vien": "#FFEB3B",
    "mau_da": "#C68E5A", "mau_co": "#E65100", "chu_tren_co": "Lê",
}

# brow: độ nghiêng (dương = đầu trong cúi xuống), eye: độ mở mắt,
# curve: khóe miệng (dương = cười), open: độ há miệng thêm
EXPRS = {
    "neutral":    dict(brow=0,   eye=1.0,  curve=0.0,  open=0.0),
    "angry":      dict(brow=28,  eye=0.7,  curve=-0.6, open=0.0),
    "determined": dict(brow=12,  eye=0.75, curve=-0.2, open=0.0),
    "sad":        dict(brow=-22, eye=0.9,  curve=-0.8, open=0.0),
    "shout":      dict(brow=10,  eye=1.3,  curve=-0.3, open=1.0),
    "smile":      dict(brow=-4,  eye=0.8,  curve=0.9,  open=0.0),
    "fear":       dict(brow=-20, eye=1.35, curve=-0.4, open=0.5),
}

LIGHT_HI = 0.18   # nguồn sáng từ trên bên trái (buổi sáng)
SHADE_K = 0.70    # độ tối mảng khuất


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _fill(ctx, rgb, outline, lw):
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        _c(ctx, rgb)
        ctx.fill()


def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=1.2):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    _fill(ctx, rgb, outline, lw)


def _kit(kit):
    k = dict(KIT_DEFAULT)
    k.update(kit or {})
    return k


# ---------------------------------------------------------------- đầu (hệ tọa độ đầu, bán kính 24)
def _head_base(ctx, skin, lw):
    """Đầu tròn: mảng sáng bên trái, bóng khuất bên phải."""
    _circle(ctx, 0, 0, 24, shade(skin, SHADE_K), outline=False)
    ctx.save()
    ctx.arc(0, 0, 24, 0, TAU)
    ctx.clip()
    _circle(ctx, -4, -2, 22, mix(skin, (1, 1, 1), LIGHT_HI), outline=False)
    _circle(ctx, -6, -3, 19, skin, outline=False)
    ctx.restore()
    ctx.arc(0, 0, 24, 0, TAU)
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _face(ctx, e, shape, skin, w):
    """Mắt, lông mày, mũi, râu, khẩu hình. w: hệ số độ dày nét và kích cỡ chi tiết."""
    _ell(ctx, -3, 1, 4, 6, shade(skin, 0.9), outline=True, lw=1.2 * w)
    _poly(ctx, [(-24, 0), (-21, -12), (-10, -18), (-13, -5)], HAIR, outline=False)
    tilt = e["brow"] / 10.0
    for ex in (6, 14):   # lông mày đậm hơn khi w lớn
        _seg(ctx, (ex - 6, -4 - tilt), (ex + 5, -4 + tilt), 2.2 * w, HAIR, outline=False)
    eye_r = 2.1 * (1 + 0.25 * (w - 1))
    for ex in (6, 14):
        _ell(ctx, ex, 2, eye_r, eye_r * e["eye"], (0.07, 0.05, 0.04))
        _circle(ctx, ex + 0.7, 1.2 * e["eye"], 0.6 * w, WHITE, outline=False)
    _seg(ctx, (16, 2), (19, 9), 1.6 * w, shade(skin, 0.75), outline=False)
    _seg(ctx, (15, 10), (19, 10), 1.4 * w, shade(skin, 0.7), outline=False)
    _seg(ctx, (9, 11), (18, 11), 2.4 * w, HAIR, outline=False)
    _poly(ctx, [(-7, 12), (3, 17), (11, 19), (10, 25), (3, 29), (-6, 24)], BEARD, outline=False)
    _mouth(ctx, shape, e, skin, w)


def _mouth(ctx, shape, e, skin, w):
    cx, cy = 13, 16
    c = e["curve"]
    op = e["open"]
    shape = (shape or "X").upper()
    if shape == "A":          # a, ă, â: há rộng, lưỡi thấp
        _ell(ctx, cx, cy, 4.5, 5.0 + 3.0 * op, DARK_MOUTH, outline=True, lw=1.0 * w)
        _ell(ctx, cx, cy + 2.5, 3.0, 1.6, (0.7, 0.35, 0.35))
    elif shape == "E":        # e, ê: dẹt, răng trên lộ nhẹ
        _ell(ctx, cx, cy, 6.0, 2.8 + 1.5 * op, DARK_MOUTH, outline=True, lw=1.0 * w)
        _poly(ctx, [(cx - 4, cy - 2.2), (cx + 4, cy - 2.2), (cx + 4, cy - 0.8), (cx - 4, cy - 0.8)], WHITE, outline=False)
    elif shape == "I":        # i, y: cười hẹp, khóe kéo ngang
        _seg(ctx, (cx - 6, cy - 1.5), (cx + 6, cy - 1.5), 2.2 * w, DARK_MOUTH, outline=False)
        _seg(ctx, (cx - 6, cy - 2.5), (cx - 6, cy - 0.5), 1.4 * w, DARK_MOUTH, outline=False)
        _seg(ctx, (cx + 6, cy - 2.5), (cx + 6, cy - 0.5), 1.4 * w, DARK_MOUTH, outline=False)
    elif shape == "O":        # o, ô, ơ: tròn
        _ell(ctx, cx, cy, 3.6, 4.2 + 1.5 * op, DARK_MOUTH, outline=True, lw=1.0 * w)
    elif shape == "U":        # u, ư: môi chu tròn
        _ell(ctx, cx, cy, 3.0, 2.8, shade(skin, 0.6), outline=True, lw=1.1 * w)
        _ell(ctx, cx, cy, 1.5, 1.2, DARK_MOUTH)
    elif shape == "F":        # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(cx - 4, cy - 2.6), (cx + 4, cy - 2.6), (cx + 4, cy - 0.6), (cx - 4, cy - 0.6)], WHITE, outline=False)
        _ell(ctx, cx, cy + 1.2, 4.6, 2.2, LIP, outline=True, lw=0.9 * w)
    else:                     # X: ngậm môi (m, b, p)
        ya = cy - 2.0 * c
        _seg(ctx, (cx - 5, ya), (cx + 5, ya), 2.6 * w, DARK_MOUTH, outline=False)
        _seg(ctx, (cx - 4, cy + 1.4), (cx + 4, cy + 1.4), 1.2 * w, LIP, outline=False)
        if op > 0:
            _ell(ctx, cx, cy + 1.5, 4.0, 2.2 * op, DARK_MOUTH)


# ---------------------------------------------------------------- cận cảnh
def _bust_body(ctx, k, skin):
    armor = hex2rgb(k["mau_giap"])
    cloth = hex2rgb(k["mau_ao"])
    trim = hex2rgb(k["mau_vien"])
    sleeve = shade(armor, 0.85)
    # cánh tay (vẽ trước, thân che phần trên)
    _seg(ctx, (-40, -24), (-54, 18), 20, sleeve)
    _seg(ctx, (40, -24), (54, 18), 20, shade(sleeve, SHADE_K))
    _circle(ctx, -55, 22, 7, skin)
    _circle(ctx, 55, 22, 7, shade(skin, SHADE_K))
    # cổ
    _poly(ctx, [(-10, -52), (12, -52), (13, -28), (-11, -28)], shade(skin, 0.9))
    _poly(ctx, [(-10, -52), (12, -52), (12, -42), (-10, -38)], shade(skin, 0.68), outline=False)
    # thân giáp đồng (hàng vảy)
    torso = [(-44, -28), (44, -28), (50, 10), (54, 60), (-54, 60), (-50, 10)]
    _poly(ctx, torso, armor, lw=2.2)
    _poly(ctx, [(-42, -22), (-28, -22), (-24, 60), (-38, 60)], mix(armor, (1, 1, 1), LIGHT_HI), outline=False)
    _poly(ctx, [(28, -22), (44, -22), (50, 60), (36, 60)], shade(armor, SHADE_K), outline=False)
    for i, y in enumerate((-6, 14, 34)):
        _seg(ctx, (-48, y), (48, y), 1.3, shade(armor, 0.7), outline=False)
        for j in range(-3, 4):   # vảy hình cung
            _seg(ctx, (j * 14 - 5, y), (j * 14 + 3, y + 8), 1.0, shade(armor, 0.75), outline=False)
    _seg(ctx, (-44, -28), (44, -28), 3.5, trim, outline=False)
    _seg(ctx, (-50, 57), (50, 57), 4, trim)
    # vai giáp
    _circle(ctx, -44, -26, 14, mix(armor, (1, 1, 1), LIGHT_HI))
    _circle(ctx, 44, -26, 14, armor)
    _seg(ctx, (-50, -26), (-38, -26), 2, trim, outline=False)
    # cổ áo vải
    _poly(ctx, [(-32, -34), (32, -34), (28, -24), (-28, -24)], cloth)


def _bust_head(ctx, k, e, shape, skin):
    ctx.save()
    ctx.translate(0, -60)
    _head_base(ctx, skin, 2.0)
    _ell(ctx, -3, 1, 3.5, 5.5, shade(skin, 0.92), outline=True, lw=1.4)
    ctx.save()
    ctx.scale(1.6, 1.6)
    _helmet(ctx, k["mu"], 0, 0, k)
    ctx.restore()
    _face(ctx, e, shape, skin, 1.0)
    ctx.restore()


# ---------------------------------------------------------------- toàn thân
def _full(ctx, k, anim, ph, e, shape, skin):
    horse_anim = anim
    rot = 0.0
    if anim == "die":
        rot = -90 * min(1.0, ph * 1.3)
        horse_anim = "idle"
    elif anim == "dead":
        rot = -90.0
        horse_anim = "idle"
    run = horse_anim in ("run", "attack")
    # bóng đổ dưới chân
    ctx.save()
    ctx.scale(1.0, 0.12)
    ctx.arc(0, 0, 135, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()
    ctx.save()
    if rot:
        ctx.rotate(math.radians(rot))
    # tướng: ngựa trắng, áo choàng, râu (general=True)
    draw_horse(ctx, k, anim=horse_anim, ph=ph, rider_unit="spear", mongol=False, general=True)
    # đầu người cưỡi: đặt đúng vị trí đầu của rig.draw_human (ngồi)
    rider_anim = "attack" if horse_anim == "attack" else "idle"
    lean = pose(rider_anim, ph, "thrust")["lean"]
    bob = (6 if run else 2) * abs(math.sin(TAU * ph))
    la = math.radians(lean)
    hx = -4 - 42 * math.sin(la)
    hy = -98 - bob - 42 * math.cos(la)
    ctx.save()
    ctx.translate(hx, hy)
    ctx.scale(0.55, 0.55)   # to hơn để nét mặt đọc được
    _head_base(ctx, skin, 4.0)
    _ell(ctx, -3, 1, 4, 6, shade(skin, 0.9), outline=True, lw=2.2)
    ctx.save()
    ctx.scale(1.25, 1.25)
    _helmet(ctx, k["mu"], 0, 0, k)
    ctx.restore()
    _face(ctx, e, shape, skin, 2.2)
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất (100 đơn vị = 1,8 m).
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth (khẩu hình): X | A | E | I | O | U | F."""
    k = _kit(kit)
    e = EXPRS.get(expr, EXPRS["neutral"])
    skin = hex2rgb(k["mau_da"])
    ph = float(ph) % 1.0
    ctx.save()
    if view == "bust":
        _bust_body(ctx, k, skin)
        _bust_head(ctx, k, e, mouth, skin)
    else:
        _full(ctx, k, anim, ph, e, mouth, skin)
    ctx.restore()
