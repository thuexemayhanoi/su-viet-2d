# -*- coding: utf-8 -*-
"""NV028 - Triệu Túc, hào trưởng Chu Diên, phe Vạn Xuân (542-544).
Cutout 2D bằng cairo. Gốc (0,0) ở điểm chạm đất (view full) hoặc giữa ngực (view bust).
Nhân vật quay mặt sang phải. Nguồn sáng chính ở trên-trái. Chỉ dùng math, cairo và engine.rig."""
import math
from engine.rig import (pose, _seg, _poly, _circle, _pt, _weapon, _helmet,
                        hex2rgb, shade, mix, OUTLINE)

META = {"id": "NV028", "ten": "Triệu Túc", "height": 1.0}

TAU = math.tau
CHAR = hex2rgb("#7B241C")
WOOD = (0.42, 0.27, 0.14)
IRON = (0.78, 0.78, 0.80)
BEARD = (0.16, 0.13, 0.11)
DK = (0.10, 0.07, 0.05)
WHITE = (0.95, 0.93, 0.90)
MOUTH_IN = (0.22, 0.06, 0.05)
DEFAULT_KIT = {"mu": "conical_bronze", "mau_ao": "#A1371B", "mau_giap": "#795548",
               "mau_vien": "#FFD54F", "mau_da": "#C68E5A", "mau_co": "#B71C1C"}

# Độ mở mắt theo cảm xúc
EYE_OPEN = {"neutral": 1.0, "angry": 0.55, "determined": 0.7, "sad": 0.8,
            "shout": 1.4, "smile": 0.3, "fear": 1.6}
# Lông mày (đuôi ngoài, đầu trong) trong hệ tọa độ đầu; giận: đầu trong cụp xuống mạnh
BROW = {"neutral": (-0.6, -0.6), "angry": (-1.6, 2.2), "determined": (-0.9, 0.6),
        "sad": (0.8, -2.2), "shout": (-2.6, -2.8), "smile": (-0.5, -0.8),
        "fear": (-3.0, -2.6)}
# Độ cong khóe miệng (dương = cụp xuống)
MOUTH_CD = {"neutral": 0.0, "smile": -0.9, "sad": 1.1, "angry": 0.9,
            "determined": 0.2, "shout": 0.0, "fear": 0.2}
# (rộng, cao) khẩu hình tiếng Việt
MOUTH_OPEN = {"A": (2.0, 2.4), "E": (1.9, 1.3), "I": (2.6, 0.8),
              "O": (1.1, 1.3), "U": (1.0, 1.0), "F": (2.0, 0.7)}
MX, MY = 5.6, 6.2


def _col(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


# ---------------------------------------------------------------- khuôn mặt
def _mouth(ctx, mouth, expr):
    cd = MOUTH_CD.get(expr, 0.0)
    x, y = MX, MY
    if mouth == "X" and expr not in ("shout", "fear"):
        # môi khép: vạch tối rõ, khóe theo cảm xúc
        ctx.move_to(x - 2.2, y + cd - 0.3)
        ctx.curve_to(x - 0.8, y + 0.6 + cd * 0.3, x + 0.8, y + 0.6 + cd * 0.3, x + 2.0, y + cd - 0.3)
        ctx.set_line_width(0.9); _col(ctx, DK); ctx.stroke()
        return
    w, h = MOUTH_OPEN.get(mouth, (1.8, 1.2))
    if mouth == "X":
        w, h = 2.2, 0.5
    if expr == "shout":
        w, h = w * 1.1, h * 1.4
    elif expr == "fear":
        w, h = w * 1.2, h * 1.2
    elif expr == "smile":
        w = w * 1.2
    # viền môi tối (không hồng) để khẩu hình đọc được ở cỡ nhỏ
    ctx.save(); ctx.translate(x, y + cd * 0.3); ctx.scale(w + 0.5, h + 0.5)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _col(ctx, DK); ctx.fill()
    ctx.save(); ctx.translate(x, y + cd * 0.3); ctx.scale(w, h)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _col(ctx, MOUTH_IN); ctx.fill()
    if mouth == "F":                  # răng trên chạm môi dưới
        _poly(ctx, [(x - 1.3, y - 0.5), (x + 1.3, y - 0.5), (x + 1.3, y + 0.1), (x - 1.3, y + 0.1)],
              WHITE, outline=False)
    if mouth in ("O", "U", "A") and h > 1.0:   # lưỡi nhỏ phía dưới
        _circle(ctx, x + 0.2, y + 0.5 * h, 0.35 * w, (0.55, 0.25, 0.22), outline=False)


def _face(ctx, skin, expr, mouth):
    """Mặt trong hệ tọa độ đầu: tâm (0,0), bán kính ~9.5, nhìn sang phải."""
    oh = EYE_OPEN.get(expr, 1.0)
    for ex, ey, k in ((2.8, 1.4, 0.9), (5.2, 1.2, 1.1)):
        ww, hh = 1.7 * k, 1.3 * k * oh
        ctx.save(); ctx.translate(ex, ey); ctx.scale(ww, hh)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _col(ctx, WHITE); ctx.fill_preserve()
        ctx.set_line_width(0.4); _col(ctx, DK); ctx.stroke()
        _circle(ctx, ex + 0.6 * k, ey + 0.1, 1.0 * k, DK, outline=False)
        _circle(ctx, ex + 0.9 * k, ey - 0.3 * k, 0.35 * k, WHITE, outline=False)
        if expr in ("sad", "neutral", "angry", "determined"):   # mí trên sụp
            drop = {"sad": 0.4, "neutral": 0.3, "angry": 0.9, "determined": 0.6}[expr]
            _seg(ctx, (ex - ww, ey - 0.2), (ex + ww, ey - 0.2 + drop), 0.8, shade(skin, 0.6), outline=False)
    # lông mày
    bo, bi = BROW.get(expr, BROW["neutral"])
    for ex, k in ((2.8, 0.9), (5.2, 1.1)):
        _seg(ctx, (ex - 2.0 * k, bo + 0.4), (ex + 1.8 * k, bi - 0.2), 1.2, DK, outline=False)
    # nếp nhăn khóe mắt, trán
    _seg(ctx, (1.8, 0.6), (0.9, 0.0), 0.4, shade(skin, 0.7), outline=False)
    _seg(ctx, (7.4, 0.9), (8.2, 1.3), 0.4, shade(skin, 0.7), outline=False)
    # sống mũi và cánh mũi
    _seg(ctx, (5.6, 2.2), (6.8, 4.2), 0.9, shade(skin, 0.7), outline=False)
    _seg(ctx, (5.4, 2.2), (6.4, 4.0), 0.4, mix(skin, (1, 1, 0.9), 0.3), outline=False)
    _poly(ctx, [(6.0, 4.4), (7.6, 4.2), (6.9, 5.0), (5.6, 4.8)], shade(skin, 0.68), outline=False)
    _seg(ctx, (6.6, 3.2), (7.0, 5.4), 0.5, shade(skin, 0.68), outline=False)
    # ria mép mỏng, nâng lên để không che khóe miệng
    _poly(ctx, [(3.8, 3.9), (7.0, 3.7), (6.8, 4.3), (4.0, 4.4)], BEARD, outline=False)
    # râu cằm: nằm dưới môi
    _poly(ctx, [(4.6, 8.0), (7.6, 7.4), (6.9, 9.8), (5.8, 12.0), (4.4, 11.0)], BEARD, lw=0.8)
    _mouth(ctx, mouth, expr)


def _head(ctx, cx, cy, s, K, expr, mouth, skin):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    _circle(ctx, -1.2, 0.8, 1.8, skin, lw=1.0 / s)
    _circle(ctx, 0, 0, 9.5, skin, lw=2.0 / s)
    ctx.save(); ctx.arc(0, 0, 9.5, 0, TAU); ctx.clip()
    _circle(ctx, 3.0, 2.0, 9.5, shade(skin, 0.82), outline=False)
    _poly(ctx, [(-9.5, -5.5), (9.5, -5.5), (9.5, -9.5), (-9.5, -9.5)], shade(skin, 0.6), outline=False)
    ctx.restore()
    _circle(ctx, -4.0, -4.5, 2.2, mix(skin, (1, 1, 0.9), 0.35), outline=False)
    _helmet(ctx, K["mu"], 0, 0, K)
    _face(ctx, skin, expr, mouth)
    ctx.restore()


# ---------------------------------------------------------------- toàn thân
def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 8, col)
    _seg(ctx, e, h, 7, col)
    _circle(ctx, h[0], h[1], 3.6, skin, lw=1)
    return h, a[0] + a[1]


def _leg(ctx, hip, lg, col):
    k = _pt(hip, lg[0], 25)
    f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 10, col)
    _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
          (0.15, 0.10, 0.07), lw=1)


def _full(ctx, K, anim, ph, expr, mouth):
    cloth = hex2rgb(K["mau_ao"]); armor = hex2rgb(K["mau_giap"])
    trim = hex2rgb(K["mau_vien"]); skin = hex2rgb(K["mau_da"])
    pants = shade(cloth, 0.6)
    p = pose(anim, ph, "thrust")
    if anim not in ("die", "dead"):
        ctx.save(); ctx.translate(10, 1); ctx.scale(1, 0.14); ctx.arc(0, 0, 44, 0, TAU); ctx.restore()
        ctx.set_source_rgba(0, 0, 0, 0.28); ctx.fill()
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    bob = p["bob"]
    hip = (0, -50 - bob) if not p["sit"] else (0, -28)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    _poly(ctx, [(sh[0] - 4, sh[1] - 2), (sh[0] + 5, sh[1]), (hip[0] + 14, hip[1] + 40),
                (hip[0] - 34, hip[1] + 32)], shade(CHAR, 0.8))
    hB, aB = _arm(ctx, sh, p["armB"], shade(cloth, 0.8), skin)
    _weapon(ctx, "spear", hB, aB, K, p["flash"], ph)
    _leg(ctx, hip, p["legB"], shade(pants, 0.85))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    _poly(ctx, [(hip[0] + 4 * n[0], hip[1] + 4 * n[1]), torso[1], torso[2],
                (sh[0] + 1 * n[0], sh[1] + 1 * n[1])], shade(cloth, 0.75), outline=False)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    _seg(ctx, vest[0], vest[1], 1.6, trim, outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2),
                (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)
    _leg(ctx, hip, p["legF"], pants)
    base = _pt(sh, 180 + lean, 6)
    _seg(ctx, sh, base, 8, shade(skin, 0.85))
    _head(ctx, head[0], head[1], 1.0, K, expr, mouth, skin)
    _arm(ctx, sh, p["armF"], cloth, skin)
    ctx.restore()


# ---------------------------------------------------------------- bán thân
def _bust(ctx, K, ph, expr, mouth):
    cloth = hex2rgb(K["mau_ao"]); armor = hex2rgb(K["mau_giap"])
    trim = hex2rgb(K["mau_vien"]); skin = hex2rgb(K["mau_da"])
    br = 1.2 * math.sin(TAU * ph)
    _poly(ctx, [(-46, -10 - br), (46, -10 - br), (52, 80), (-52, 80)], shade(CHAR, 0.8))
    # giáo: cán nối từ nắm tay phải (42, 34) lên, mũi giáo ở trên
    _seg(ctx, (42, 34), (74, -150), 4.5, WOOD)
    _poly(ctx, [(76, -172), (66, -146), (82, -146)], IRON, lw=1.2)
    _poly(ctx, [(-44, -6 - br), (-24, -22 - br), (24, -22 - br), (44, -6 - br), (44, 80), (-44, 80)], cloth)
    _poly(ctx, [(16, -20), (24, -22), (44, -6), (44, 80), (16, 80)], shade(cloth, 0.75), outline=False)
    _poly(ctx, [(-22, -22 - br), (22, -22 - br), (20, -14 - br), (-20, -14 - br)], shade(cloth, 0.6), outline=False)
    # tay trái: cánh tay dày, khuỷu gập, nắm đai
    _seg(ctx, (-38, -8 - br), (-46, 14), 15, shade(cloth, 0.85))
    _seg(ctx, (-46, 14), (-30, 36), 13, shade(cloth, 0.85))
    _seg(ctx, (-30, 36), (-26, 46), 10, shade(skin, 0.9), outline=False)
    _circle(ctx, -26, 49, 6, skin, lw=1.2)
    _seg(ctx, (-27, 52), (-22, 56), 3, skin, outline=False)
    # tay phải: nắm cán giáo
    _seg(ctx, (38, -8 - br), (46, 14), 14, cloth)
    _seg(ctx, (46, 14), (42, 32), 12, cloth)
    _circle(ctx, 42, 35, 6, skin, lw=1.2)
    _seg(ctx, (40, 36), (44, 30), 2, shade(skin, 0.7), outline=False)
    _poly(ctx, [(-28, -18 - br), (28, -18 - br), (30, 30), (-30, 30)], armor, lw=1.5)
    _seg(ctx, (-30, 30), (30, 30), 2.5, trim, outline=False)
    _seg(ctx, (-30, 27), (30, 27), 1, shade(armor, 0.7), outline=False)
    _seg(ctx, (0, -16), (0, -30), 14, shade(skin, 0.85))
    _seg(ctx, (-3, -18), (-3, -26), 5, shade(skin, 0.7), outline=False)
    _head(ctx, 0, -48, 30 / 9.5, K, expr, mouth, skin)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    K = dict(DEFAULT_KIT)
    K.update(kit or {})
    if expr not in EYE_OPEN:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, K, ph, expr, mouth)
    else:
        _full(ctx, K, anim, ph, expr, mouth)
    ctx.restore()
