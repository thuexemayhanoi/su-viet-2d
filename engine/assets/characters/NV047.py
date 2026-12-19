# -*- coding: utf-8 -*-
"""NV047 - Lý Khắc Chính, tướng Nam Hán (năm 905–930).
Vẽ bằng pycairo theo phong cách cắt giấy "Sử Việt 2D": viền nâu sẫm, mảng phẳng,
một nguồn sáng từ trên-trái (bóng đổ về phải). Không đọc file, không random toàn cục."""
import math
from engine.rig import _seg, _poly, _circle, _pt, pose, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV047", "ten": "Lý Khắc Chính", "height": 1.0, "beard": True}
TAU = math.tau
LIGHT_RGB = (1.0, 0.97, 0.9)
DARK_BROWN = (0.10, 0.07, 0.05)
HAIR = (0.10, 0.08, 0.07)
LIGHT_DIR = (-0.6, -0.8)          # hướng nguồn sáng (trên-trái)
EXPR_CURL = {"neutral": 0, "angry": -1.5, "determined": 0, "sad": -3, "shout": 0,
             "smile": 3.5, "fear": -1.5}
VISEME = {"X": (6, 0, 0), "A": (7, 8, 0), "E": (9, 4.5, 0), "I": (10, 2.2, 0),
          "O": (5, 6.5, 1), "U": (3.5, 3.5, 1), "F": (6, 2.5, 0)}
HEAD_SCALE_MOUNTED = 0.92   # đủ lớn để đọc mắt, lông mày, miệng khi cưỡi ngựa


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=2.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _kit(kit):
    return {
        "cloth": hex2rgb(kit.get("mau_ao", "#1B5E20")),
        "armor": hex2rgb(kit.get("mau_giap", "#2E7D32")),
        "trim": hex2rgb(kit.get("mau_vien", "#C8E6C9")),
        "skin": hex2rgb(kit.get("mau_da", "#D9B38C")),
        "mu": kit.get("mu", "pointed_iron"),
        "beard": kit.get("beard", META["beard"]),
    }


# ---------------------------------------------------------------- khuôn mặt
def _eye(ctx, cx, cy, sg, h, sl, expr, k):
    if expr == "smile":
        ctx.arc(cx, cy + 2, 4, math.pi * 1.15, math.pi * 1.85)
        ctx.set_line_width(1.8 * k); _c(ctx, DARK_BROWN); ctx.stroke()
        return
    ox, ix = cx - 4 * sg, cx + 4 * sg
    ctx.move_to(ox, cy - h - sl); ctx.curve_to(cx, cy - h - 1.5, cx, cy - h - 1.5, ix, cy - h + sl)
    ctx.set_line_width(2.2 * k); _c(ctx, DARK_BROWN); ctx.stroke()
    ctx.move_to(ox, cy - sl); ctx.line_to(ix, cy + sl)
    ctx.set_line_width(1.0 * k); _c(ctx, DARK_BROWN); ctx.stroke()
    if h > 0.5:
        _circle(ctx, cx, cy - 0.2, (2.0 if expr != "shout" else 2.6), (0.05, 0.03, 0.02), outline=False)


def _face(ctx, expr, mouth, skin, beard, k=1.0):
    """Vẽ đầu quanh gốc (r ≈ 26). k = 1/scale để giữ nét đủ dày khi thu nhỏ."""
    if expr not in EXPR_CURL:
        expr = "neutral"
    if mouth not in VISEME:
        mouth = "X"
    _circle(ctx, 0, 0, 26, skin, lw=2.0 * k)
    # bóng đổ phía phải/dưới theo nguồn sáng trên-trái
    _circle(ctx, -9, -8, 11, mix(skin, LIGHT_RGB, 0.22), outline=False)
    _circle(ctx, 14, 8, 10, shade(skin, 0.88), outline=False)
    _circle(ctx, 23, 3, 5, shade(skin, 0.9), lw=1.5 * k)
    open_eye = {"fear": 3.2, "shout": 3.2, "determined": 1.0, "sad": 2.2, "smile": 0}.get(expr, 1.6)
    sl = {"angry": 2.0, "determined": 1.2, "sad": -1.5}.get(expr, 0.0)
    for cx, sg in ((-8, 1), (9, -1)):
        _eye(ctx, cx, -3, sg, open_eye, sl, expr, k)
    brow = {"neutral": (-12, -12), "angry": (-15, -8), "determined": (-12, -10),
            "sad": (-10, -15), "shout": (-17, -17), "smile": (-13, -13), "fear": (-17, -14)}[expr]
    _seg(ctx, (-15, brow[0]), (-2, brow[1]), 3.2 * k, HAIR, outline=False)
    _seg(ctx, (3, brow[1]), (15, brow[0]), 3.2 * k, HAIR, outline=False)
    _seg(ctx, (0, -2), (4, 8), 2.4 * k, shade(skin, 0.72), outline=False)     # sống mũi
    _seg(ctx, (1, 9), (7, 9), 1.8 * k, shade(skin, 0.6), outline=False)       # cánh mũi
    if beard:   # râu riêng: ria mép mảnh + chòm râu cằm; không áp dụng cho mọi người
        _poly(ctx, [(-6, 11), (7, 11), (5, 14), (-4, 14)], HAIR, outline=False)
        _poly(ctx, [(-4, 19), (8, 19), (6, 30), (2, 34), (-2, 30)], HAIR, outline=False)
    mx, my = 1, 13
    curl = EXPR_CURL[expr]
    w, h, rnd = VISEME[mouth]
    if expr == "shout" and h < 6:
        w, h, rnd = 7, 8, 0
    if h == 0:
        ctx.move_to(mx - 6, my - curl)
        ctx.curve_to(mx - 2, my + curl, mx + 2, my + curl, mx + 6, my - curl)
        ctx.set_line_width(1.8 * k); _c(ctx, DARK_BROWN); ctx.stroke()
    elif mouth == "F":
        _poly(ctx, [(mx - 5, my - 2), (mx + 5, my - 2), (mx + 5, my + 0.5), (mx - 5, my + 0.5)],
              (0.96, 0.94, 0.88), lw=1.0 * k)
        _poly(ctx, [(mx - 6, my + 0.5), (mx + 6, my + 0.5), (mx + 3, my + 4.5), (mx - 3, my + 4.5)],
              mix(skin, (0.6, 0.2, 0.15), 0.45), lw=1.2 * k)
    else:
        _ell(ctx, mx, my + 0.5, w * 0.9, max(h, 1.5) * (0.85 if rnd else 1.0),
             (0.28, 0.08, 0.06), lw=1.4 * k)
        if h > 3:   # răng trên
            _seg(ctx, (mx - w * 0.5, my - 1.5), (mx + w * 0.5, my - 1.5), 1.4 * k,
                 (0.96, 0.94, 0.88), outline=False)


def _helmet(ctx, c, k=1.0):
    m = c["armor"]; t = c["trim"]
    metal = shade(m, 0.95)
    ctx.arc(0, -2, 28, math.pi, TAU); ctx.close_path(); _c(ctx, metal); ctx.fill_preserve()
    ctx.set_line_width(2 * k); _c(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(-27, -2), (-30, 10), (-22, 10), (-21, -2)], shade(m, 0.75), lw=1.5 * k)
    _poly(ctx, [(27, -2), (30, 10), (22, 10), (21, -2)], shade(m, 0.6), lw=1.5 * k)
    _seg(ctx, (-27, -5), (27, -5), 3.5, t, outline=False)
    if c["mu"] == "pointed_iron":
        _seg(ctx, (0, -29), (0, -40), 3, m)
        _circle(ctx, 0, -41, 3.4, t, lw=1 * k)
    # vệt sáng trên-trái
    _seg(ctx, (-16, -26), (-22, -12), 1.5 * k, mix(m, LIGHT_RGB, 0.4), outline=False)


# ---------------------------------------------------------------- nửa người (bust)
def _draw_bust(ctx, c, expr, mouth):
    arm_up = expr in ("shout", "angry", "determined")
    _poly(ctx, [(-10, -30), (10, -30), (11, -12), (-11, -12)], shade(c["skin"], 0.85), lw=1.5)
    _poly(ctx, [(-24, -10), (24, -10), (0, 26)], c["cloth"])
    body = [(-60, -4), (60, -4), (66, 70), (-66, 70)]
    _poly(ctx, body, c["armor"])
    for i in range(4):
        y = 6 + i * 14
        _seg(ctx, (-58 + i * 2, y), (58 - i * 2, y), 1.6, shade(c["armor"], 0.7), outline=False)
    _poly(ctx, [(-62, -2), (-14, -2), (-20, 52), (-64, 64)], mix(c["armor"], LIGHT_RGB, 0.18), lw=0)
    _poly(ctx, [(20, -2), (62, -2), (66, 70), (24, 70)], shade(c["armor"], 0.6), lw=0)
    _poly(ctx, [(-24, -10), (24, -10), (0, 26)], shade(c["cloth"], 0.9), lw=1.5)
    _seg(ctx, (-60, -4), (60, -4), 4, c["trim"], outline=False)
    _circle(ctx, -54, -4, 16, c["armor"], lw=2)
    _circle(ctx, 54, -4, 16, shade(c["armor"], 0.7), lw=2)
    _seg(ctx, (-62, -10), (-48, 2), 1.5, mix(c["armor"], LIGHT_RGB, 0.35), outline=False)
    if arm_up:
        e, h = (76, 34), (66, -18)
        _seg(ctx, (50, 6), e, 15, c["armor"]); _seg(ctx, e, h, 13, c["cloth"])
        _circle(ctx, h[0], h[1], 6, c["skin"], lw=1.5)
        _seg(ctx, (h[0] - 1, h[1]), (h[0] + 2, h[1] - 36), 3.5, (0.80, 0.82, 0.85))
        _seg(ctx, (h[0] - 9, h[1] + 1), (h[0] + 9, h[1] + 1), 3, c["trim"])
    ctx.save(); ctx.translate(0, -50)
    _face(ctx, expr, mouth, c["skin"], c["beard"])
    _helmet(ctx, c)
    ctx.restore()


# ---------------------------------------------------------------- ngựa
def _horse(ctx, c, anim, ph, run):
    coat = (0.35, 0.24, 0.16)
    dark = shade(coat, 0.7)
    s = math.sin(TAU * ph)
    bob = (6 if run else 2) * abs(s)
    amp = 34 if run else (18 if anim == "walk" else 0)

    def legs(xs, col, offs):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -72 - bob)
            k = _pt(top, a, 36)
            lift = 14 if (run and a > 0) else 0
            f = _pt(k, a - (30 if a > 0 else 5) - (14 if run and a < 0 else 0) + lift, 34)
            _seg(ctx, top, k, 9, col); _seg(ctx, k, f, 6, col)
            _seg(ctx, (f[0] - 4, f[1]), (f[0] + 5, f[1]), 4, DARK_BROWN, outline=False)

    legs((-48, 40), dark, (0.5, 0.0))
    ctx.move_to(-70, -92 - bob); ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7); _c(ctx, DARK_BROWN); ctx.stroke()
    _ell(ctx, -5, -98 - bob, 68, 28, coat, lw=2)
    _ell(ctx, -20, -112 - bob, 20, 9, mix(coat, LIGHT_RGB, 0.14), outline=False)   # ánh sáng trên lưng
    _ell(ctx, 10, -84 - bob, 50, 12, shade(coat, 0.6), outline=False)            # bóng bụng
    nod = 4 * s if run else 0
    _poly(ctx, [(30, -112 - bob), (58, -150 - bob + nod), (80, -144 - bob + nod), (62, -94 - bob)], coat)
    _poly(ctx, [(62, -156 - bob + nod), (96, -136 - bob + nod), (94, -124 - bob + nod), (66, -134 - bob + nod)], coat)
    _seg(ctx, (60, -154 - bob + nod), (36, -112 - bob), 6, DARK_BROWN, outline=False)
    _circle(ctx, 84, -140 - bob + nod, 2.2, (0, 0, 0), outline=False)
    legs((-38, 50), coat, (0.0, 0.5))
    _poly(ctx, [(-28, -120 - bob), (22, -120 - bob), (18, -106 - bob), (-24, -106 - bob)], c["cloth"])
    _seg(ctx, (-28, -107 - bob), (22, -107 - bob), 3, c["trim"], outline=False)


# ---------------------------------------------------------------- người
def _figure(ctx, c, anim, ph, mounted, expr, mouth):
    p = pose(anim, ph, "slash")
    hip = (0, -128 - p["bob"]) if mounted else (0, -50 - p["bob"])
    lean = p["lean"]
    if mounted:
        lean += 3 * math.sin(TAU * ph)      # người cưỡi nhấp nhô theo bước ngựa
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    pants = shade(c["cloth"], 0.6)
    boot = (0.15, 0.10, 0.07)

    def leg(lg, col):
        if mounted:
            k = (hip[0] + 20, hip[1] + 6); f = (hip[0] + 14, hip[1] + 40)
        else:
            k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], boot, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col); _seg(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, c["skin"], lw=1)
        return h, a[0] + a[1]

    leg(p["legB"], shade(pants, 0.8))
    hB, aB = arm(p["armB"], shade(c["cloth"], 0.8))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, c["cloth"])
    vest = [(hip[0] - 9 * n[0] - 3 * n[1], hip[1] - 9 * n[1] + 3 * n[0]),
            (hip[0] + 9 * n[0] - 3 * n[1], hip[1] + 9 * n[1] + 3 * n[0]),
            (sh[0] + 8 * n[0], sh[1] + 8 * n[1]), (sh[0] - 8 * n[0], sh[1] - 8 * n[1])]
    _poly(ctx, vest, c["armor"], lw=1.5)
    # dải sáng bên trái (đối diện bóng)
    _poly(ctx, [vest[0], vest[3], (vest[3][0] + 4 * n[0], vest[3][1] + 4 * n[1]),
                (vest[0][0] + 3, vest[0][1] + 3)], mix(c["armor"], LIGHT_RGB, 0.2), outline=False)
    _poly(ctx, [(hip[0] + 2, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] + 4, hip[1] + 16)], shade(c["cloth"], 0.7), outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(c["cloth"], 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, c["trim"], outline=False)
    leg(p["legF"], pants)
    hs = HEAD_SCALE_MOUNTED if mounted else 1.0
    ctx.save(); ctx.translate(head[0], head[1]); ctx.scale(hs, hs)
    _face(ctx, expr, mouth, c["skin"], c["beard"], k=1.0 / hs)
    _helmet(ctx, c, k=1.0 / hs)
    ctx.restore()
    hF, aF = arm(p["armF"], c["cloth"])
    d = (math.sin(math.radians(aF)), math.cos(math.radians(aF)))
    tip = (hF[0] + d[0] * 46, hF[1] + d[1] * 46)
    _seg(ctx, (hF[0] - d[0] * 4, hF[1] - d[1] * 4), (hF[0] + d[0] * 2, hF[1] + d[1] * 2), 4, c["trim"])
    _seg(ctx, hF, tip, 2.6, (0.80, 0.82, 0.85))
    _seg(ctx, (hF[0] - d[1] * 6, hF[1] + d[0] * 6), (hF[0] + d[1] * 6, hF[1] - d[0] * 6), 2, c["trim"])


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân quanh điểm chạm đất (100 đơn vị = 1,8 m), quay mặt sang phải.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead ; expr: EXPR_CURL ; mouth: VISEME."""
    c = _kit(kit)
    if expr not in EXPR_CURL:
        expr = "neutral"
    if mouth not in VISEME:
        mouth = "X"
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, c, expr, mouth)
        ctx.restore()
        return
    # bóng đổ dưới chân (lệch phải theo nguồn sáng trên-trái)
    ctx.save(); ctx.translate(14, 2); ctx.scale(1, 0.12); ctx.arc(0, 0, 100, 0, TAU); ctx.restore()
    _c(ctx, (0.0, 0.0, 0.0), 0.28); ctx.fill()
    if anim in ("die", "dead"):
        ctx.translate(-10, 0); ctx.rotate(math.radians(pose(anim, ph)["rot"]))
        _figure(ctx, c, anim, ph, False, expr, mouth)
    else:
        run = anim in ("run", "attack")
        _horse(ctx, c, anim, ph, run)
        _figure(ctx, c, anim, ph, True, expr, mouth)
    ctx.restore()
