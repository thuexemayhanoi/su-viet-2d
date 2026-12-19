# -*- coding: utf-8 -*-
"""NV019 - Thiều Hoa, nữ tướng khởi nghĩa (năm 42–43), cưỡi ngựa bắn cung.
Cutout 2D bằng cairo. Gốc tọa độ = điểm chạm đất (full) hoặc giữa ngực (bust).
Nhân vật quay mặt sang phải. 100 đơn vị = 1,8 m. Ánh sáng chính từ phía trên bên trái."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV019", "ten": "Thiều Hoa", "height": 1.0}

TAU = math.tau
CHAR = hex2rgb("#E91E63")
ROBE = shade(CHAR, 0.62)          # áo hồng sẫm
ROBE_DK = shade(ROBE, 0.68)
HAIR = (0.08, 0.06, 0.05)
DK = (0.12, 0.07, 0.05)
WOOD = (0.45, 0.30, 0.15)
IRON = (0.78, 0.78, 0.80)
LIGHT_C = (0, -40)                # tâm chiếu sáng dùng chung cho mọi mảnh
MOUTH_SHAPES = ("X", "A", "E", "I", "O", "U", "F")
EXPR = {
    "neutral":    dict(bin=0.0, bout=0.0, eo=1.0, lid=0.0, cor=0.0, blush=0.0),
    "angry":      dict(bin=0.5, bout=-0.1, eo=0.7, lid=0.3, cor=-0.7, blush=0.0),
    "determined": dict(bin=0.25, bout=0.1, eo=0.8, lid=0.15, cor=0.0, blush=0.0),
    "sad":        dict(bin=-0.6, bout=0.2, eo=0.9, lid=-0.15, cor=-0.8, blush=0.0),
    "shout":      dict(bin=-0.3, bout=-0.5, eo=1.3, lid=0.0, cor=0.2, blush=0.0),
    "smile":      dict(bin=-0.1, bout=-0.1, eo=0.55, lid=0.0, cor=0.9, blush=0.6),
    "fear":       dict(bin=-0.7, bout=-0.6, eo=1.45, lid=-0.2, cor=-0.3, blush=0.0),
}


def _k(kit, key, default):
    return hex2rgb(kit.get(key, default))


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb, a); ctx.fill()


def _lit(ctx, pts, base, s=0.68):
    """Mảng màu phẳng: nửa sáng (phía nguồn sáng) là base, nửa tối đổ khối là shade."""
    _poly(ctx, pts, shade(base, s), outline=False)
    ctx.save()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path(); ctx.clip()
    cx, cy = LIGHT_C
    # vùng sáng: nửa mặt phẳng phía trên-trái đường chéo đi qua LIGHT_C
    tri = [(cx + 600, cy - 600), (cx - 600, cy + 600), (cx - 900, cy - 900)]
    _poly(ctx, tri, base, outline=False)
    ctx.restore()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()


def _shadow(ctx, x, w):
    """Bóng đổ dưới chân: lệch về bên phải theo nguồn sáng."""
    _ell(ctx, x + 14, 0, w, 7, (0.05, 0.03, 0.02), 0.28)


# ---------------------------------------------------------------- khuôn mặt
def _brow(ctx, x0, y0, x1, y1, w=2.2):
    _seg(ctx, (x0, y0), (x1, y1), w, DK, outline=False)


def _mouth(ctx, mx, my, r, v, cor, shout):
    u = 0.2 * r
    lip = (0.62, 0.28, 0.26)
    k = 1.3 if shout else 1.0
    if v == "X":   # ngậm: m, b, p
        ctx.set_line_cap(1)
        _seg(ctx, (mx - 0.32 * r, my - cor * u * 0.4), (mx + 0.32 * r, my - cor * u * 0.4), 1.8, DK, outline=False)
        _ell(ctx, mx, my + 0.02 * r, 0.3 * r, 0.05 * r, lip, 0.9)
    elif v == "A":  # a, ă, â: há to
        _ell(ctx, mx, my, 0.3 * r * k, 0.34 * r * k, DK)
        _ell(ctx, mx, my + 0.16 * r * k, 0.18 * r * k, 0.1 * r * k, (0.75, 0.3, 0.3))
    elif v == "E":  # e, ê: miệng vừa, hơi bẹt
        _ell(ctx, mx, my, 0.42 * r * k, 0.17 * r * k, DK)
        _ell(ctx, mx, my - 0.1 * r * k, 0.3 * r * k, 0.04 * r * k, (0.97, 0.95, 0.9))
    elif v == "I":  # i, y: môi kéo ngang
        _seg(ctx, (mx - 0.5 * r, my - cor * u * 0.5 - 0.02 * r), (mx + 0.5 * r, my - cor * u * 0.5 - 0.02 * r), 1.4, DK, outline=False)
        _ell(ctx, mx, my + 0.03 * r, 0.44 * r * k, 0.07 * r * k, DK)
    elif v == "O":  # o, ô, ơ: tròn
        _ell(ctx, mx, my, 0.2 * r * k, 0.24 * r * k, DK)
        ctx.arc(mx, my, 0.2 * r * k, 0, TAU); ctx.set_line_width(1.2); _c(ctx, lip); ctx.stroke()
    elif v == "U":  # u, ư: chu môi nhỏ
        _ell(ctx, mx, my, 0.13 * r * k, 0.13 * r * k, DK)
        ctx.arc(mx, my, 0.16 * r, 0, TAU); ctx.set_line_width(2); _c(ctx, lip); ctx.stroke()
    elif v == "F":  # ph, v: răng trên chạm môi dưới
        _ell(ctx, mx, my + 0.05 * r, 0.3 * r, 0.12 * r, lip)
        _poly(ctx, [(mx - 0.22 * r, my - 0.04 * r), (mx + 0.22 * r, my - 0.04 * r),
                    (mx + 0.22 * r, my + 0.02 * r), (mx - 0.22 * r, my + 0.02 * r)], (0.97, 0.96, 0.92), outline=False)


def _face(ctx, x, y, r, expr, mouth, kit):
    e = EXPR.get(expr, EXPR["neutral"])
    skin = _k(kit, "mau_da", "#C68E5A")
    red = _k(kit, "mau_co", "#C62828")
    # bún tóc sau gáy + khăn đỏ (headwrap)
    _circle(ctx, x - 0.9 * r, y - 0.55 * r, 0.42 * r, HAIR)
    _seg(ctx, (x - 0.85 * r, y - 0.7 * r), (x - 1.75 * r, y - 0.15 * r), 0.42 * r, red)
    _circle(ctx, x, y, r, skin)
    _poly(ctx, [(x - 1.02 * r, y - 0.42 * r), (x + 0.95 * r, y - 0.52 * r),
                (x + 0.9 * r, y - 0.98 * r), (x - 1.0 * r, y - 0.88 * r)], red)
    _seg(ctx, (x - 0.9 * r, y - 0.7 * r), (x + 0.8 * r, y - 0.78 * r), 0.8, shade(red, 0.7), outline=False)
    # tóc mai hai bên
    _poly(ctx, [(x - 1.0 * r, y - 0.4 * r), (x - 0.7 * r, y - 0.42 * r), (x - 0.85 * r, y + 0.25 * r)], HAIR, outline=False)
    # mắt
    ey = y - 0.12 * r
    eyes = (x - 0.22 * r, x + 0.32 * r)
    for i, ex in enumerate(eyes):
        ry = 0.1 * r * e["eo"] * (0.5 if e["lid"] > 0.2 and expr == "smile" else 1.0)
        if expr == "smile":
            ctx.arc(ex, ey + 0.02 * r, 0.12 * r, math.pi * 1.15, math.pi * 1.85)
            ctx.set_line_width(1.6); _c(ctx, DK); ctx.stroke()
        else:
            _ell(ctx, ex, ey, 0.12 * r, ry, (0.97, 0.96, 0.93))
            _ell(ctx, ex + 0.02 * r, ey + 0.01 * r, 0.065 * r, min(ry, 0.09 * r), DK)
            _ell(ctx, ex + 0.04 * r, ey - 0.02 * r, 0.02 * r, 0.02 * r, (1, 1, 1))
            if e["lid"]:  # mí trên: nheo (giận, quyết) hoặc rủ (buồn)
                side = 1 if i == 0 else -1
                ly = ey - ry - 0.01 * r
                _seg(ctx, (ex - 0.13 * r, ly + side * 0.0 + e["lid"] * 0.05 * r * (-1 if i else 1)),
                     (ex + 0.13 * r, ly - e["lid"] * 0.05 * r * (-1 if i else 1)), 1.4, DK, outline=False)
    # lông mày: đầu trong (gần sống mũi) hạ xuống khi giận
    by = y - 0.3 * r
    for i, ex in enumerate(eyes):
        inner = 1 if i == 0 else -1
        yi = by + e["bin"] * 0.25 * r
        yo = by + e["bout"] * 0.25 * r
        _brow(ctx, ex - inner * 0.3 * r, yo, ex + inner * 0.3 * r, yi, 2.4 * r / 9.5 + 0.8)
    # má hồng
    if e["blush"]:
        _ell(ctx, x + 0.5 * r, y + 0.25 * r, 0.18 * r, 0.11 * r, (0.95, 0.35, 0.4), e["blush"] * 0.6)
    # mũi
    _seg(ctx, (x + 0.42 * r, y - 0.05 * r), (x + 0.52 * r, y + 0.2 * r), 1.4, shade(skin, 0.65), outline=False)
    _seg(ctx, (x + 0.2 * r, y + 0.22 * r), (x + 0.52 * r, y + 0.22 * r), 1.1, shade(skin, 0.65), outline=False)
    # miệng
    mx, my = x + 0.32 * r, y + 0.52 * r
    v = mouth if mouth in MOUTH_SHAPES else "X"
    if expr == "smile" and v in ("X", "I"):
        ctx.arc(mx, my - 0.05 * r, 0.3 * r, math.pi * 0.15, math.pi * 0.85)
        ctx.set_line_width(1.6); _c(ctx, DK); ctx.stroke()
    else:
        _mouth(ctx, mx, my, r, v, e["cor"], expr == "shout")
    # cằm tối
    ctx.arc(x + 0.3 * r, y + 0.7 * r, 0.5 * r, 0.2, 1.6)
    ctx.set_line_width(1); _c(ctx, shade(skin, 0.8), 0.5); ctx.stroke()


# ---------------------------------------------------------------- cung tên
def _bow_draw(ctx, B, D, drawn, ph, flying):
    cx, cy = B[0] - 16, B[1]
    a = 1.05
    t1 = (cx + 34 * math.cos(-a), cy + 34 * math.sin(-a))
    t2 = (cx + 34 * math.cos(a), cy + 34 * math.sin(a))
    ctx.arc(cx, cy, 34, -a, a)
    ctx.set_line_width(5); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(3); _c(ctx, WOOD); ctx.stroke()
    ctx.move_to(*t1)
    if drawn > 0.02:
        ctx.line_to(*D); ctx.line_to(*t2)
    else:
        ctx.line_to(*t2)
    ctx.set_line_width(0.9); _c(ctx, (0.92, 0.9, 0.85)); ctx.stroke()
    if drawn > 0.02 and not flying:  # mũi tên đã lắp
        _seg(ctx, D, (B[0] + 34, B[1]), 1.8, (0.35, 0.22, 0.12))
        _poly(ctx, [(B[0] + 34, B[1] - 3), (B[0] + 42, B[1]), (B[0] + 34, B[1] + 3)], IRON, lw=1)
    if flying:
        t = min(1.0, (ph - 0.6) / 0.35)
        x0 = B[0] + 34 + t * 230
        _seg(ctx, (x0 - 26, B[1] - 1), (x0, B[1] - 1), 1.8, (0.35, 0.22, 0.12))
        _poly(ctx, [(x0, B[1] - 4), (x0 + 8, B[1] - 1), (x0, B[1] + 2)], IRON, lw=1)


# ---------------------------------------------------------------- thân người
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(lean=4, bob=0.0, armB=(0, 0), draw=0.0, flying=False, flash=0.0)
    if anim == "idle":
        p["bob"] = 0.8 * s
    elif anim in ("walk", "run"):
        p["bob"] = (4 if anim == "run" else 2) * abs(s)
        p["lean"] = 8 if anim == "run" else 5
    elif anim == "attack":
        p["lean"] = 6
        if ph < 0.6:
            p["draw"] = min(1.0, ph / 0.5)
        else:
            p["flying"] = ph < 0.95
            p["flash"] = 1.0 if 0.6 < ph < 0.68 else 0.0
    return p


def _horse(ctx, kit, anim, ph, bob):
    coat = (0.46, 0.30, 0.18)
    dark = shade(coat, 0.7)
    mane = (0.1, 0.07, 0.05)
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    amp = 30 if run else (14 if anim == "walk" else 0)
    b = (5 if run else 2) * abs(s) + bob
    for xs, col, off in (((-50, 42), dark, (0.5, 0.0)), ((-38, 52), coat, (0.0, 0.5))):
        for x, o in zip(xs, off):
            a = amp * math.sin(TAU * (ph + o))
            top = (x, -72 - b)
            k = _pt(top, a, 36)
            f = _pt(k, a - (26 if a > 0 else 4), 34)
            _seg(ctx, top, k, 9, col); _seg(ctx, k, f, 6, col)
            _poly(ctx, [(f[0] - 3, f[1]), (f[0] + 8, f[1]), (f[0] + 8, f[1] + 4), (f[0] - 3, f[1] + 4)], DK, lw=1)
    ctx.move_to(-72, -94 - b); ctx.curve_to(-96, -82, -100, -52 + 6 * s, -92, -42 + 6 * s)
    ctx.set_line_width(7); _c(ctx, mane); ctx.stroke()
    ctx.save(); ctx.translate(-5, -90 - b); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    _lit_fill = coat
    _c(ctx, coat); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(-36, -96 - b), (30, -100 - b), (20, -80 - b), (-30, -76 - b)], shade(coat, 0.8), outline=False)
    nod = 3 * s if run else 0
    _poly(ctx, [(38, -102 - b), (60, -144 - b + nod), (78, -138 - b + nod), (60, -88 - b)], coat)
    _poly(ctx, [(60, -148 - b + nod), (96, -128 - b + nod), (94, -116 - b + nod), (64, -126 - b + nod)], coat)
    _seg(ctx, (60, -146 - b + nod), (36, -104 - b), 6, mane, outline=False)
    _circle(ctx, 76, -138 - b + nod, 1.8, (0, 0, 0), outline=False)
    _poly(ctx, [(-30, -110 - b), (24, -110 - b), (20, -94 - b), (-26, -94 - b)], _k(kit, "mau_co", "#C62828"))
    _seg(ctx, (-30, -96 - b), (24, -96 - b), 3, _k(kit, "mau_vien", "#E53935"), outline=False)
    return b


def _figure(ctx, kit, H, anim, ph, pose, expr, mouth, on_horse):
    """Vẽ Thiều Hoa quanh hông H. Trên ngựa: chân kẹp hai bên bụng ngựa."""
    robe = ROBE
    cloth = _k(kit, "mau_ao", "#8D4925")
    armor = _k(kit, "mau_giap", "#6D4C41")
    trim = _k(kit, "mau_vien", "#E53935")
    skin = _k(kit, "mau_da", "#C68E5A")
    lean = pose["lean"]
    sh = _pt(H, 180 + lean, 30)
    hd = _pt(sh, 180 + lean, 14)
    attack = anim == "attack"
    # tay cung (phía trước) và tay dương cung (kéo dây)
    if attack:
        B = (sh[0] + 50, sh[1] - 2 + 2 * math.sin(TAU * ph))
    else:
        B = (sh[0] + 30, sh[1] + 12)
    k = pose["draw"]
    D = (B[0] + (hd[0] - 8 - B[0]) * k, B[1] + (hd[1] + 4 - B[1]) * k) if attack else B
    if attack and pose["flying"]:
        D = B
    # chân (trên ngựa: đùi và cẳng chân ốp bụng ngựa)
    if on_horse:
        pants = shade(cloth, 0.7)
        for side in (1,):
            kn = (H[0] + 18, H[1] + 24)
            ft = (H[0] + 14, H[1] + 44)
            _seg(ctx, H, kn, 10, pants); _seg(ctx, kn, ft, 8, pants)
            _seg(ctx, (ft[0] - 4, ft[1] - 2), (ft[0] + 7, ft[1] + 2), 6, DK)
            _seg(ctx, (kn[0] - 1, kn[1] + 14), (ft[0] - 1, ft[1] - 8), 5, armor, outline=False)
        _seg(ctx, (H[0] + 18, H[1] + 49), (H[0] + 30, H[1] + 49), 2.5, armor)
    # tay dương cung (xa)
    el = ((sh[0] + D[0]) / 2 - 10, (sh[1] + D[1]) / 2 + 14)
    _seg(ctx, sh, el, 7, shade(robe, 0.8)); _seg(ctx, el, D, 6, shade(robe, 0.8))
    # thân áo hồng sẫm: cổ áo, eo thắt đai kit
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(H[0] - 11 * n[0], H[1] - 11 * n[1]), (H[0] + 11 * n[0], H[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _lit(ctx, torso, robe)
    # váy/áo dài đến đầu gối
    skirt = [(H[0] - 13, H[1] - 2), (H[0] + 13, H[1] - 2), (H[0] + 17, H[1] + 22), (H[0] - 17, H[1] + 22)]
    _lit(ctx, skirt, robe)
    _seg(ctx, (H[0] - 12, H[1] - 1), (H[0] + 12, H[1] - 1), 3, trim, outline=False)
    # giáp da kit ở ngực (đuôi giáp viền đỏ)
    mid = ((H[0] + sh[0]) / 2, (H[1] + sh[1]) / 2)
    vest = [(mid[0] - 9 * n[0] - 3 * n[1], mid[1] - 9 * n[1] + 3 * n[0]),
            (mid[0] + 9 * n[0] - 3 * n[1], mid[1] + 9 * n[1] + 3 * n[0]),
            (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.4)
    _seg(ctx, vest[0], vest[1], 1.8, trim, outline=False)
    # đầu + mặt
    _face(ctx, hd[0], hd[1], 9.5, expr, mouth, kit)
    # tay cung (gần, trước)
    el2 = ((sh[0] + B[0]) / 2, (sh[1] + B[1]) / 2 + 10)
    _seg(ctx, sh, el2, 7, robe); _seg(ctx, el2, B, 6, robe)
    _circle(ctx, B[0], B[1], 3.2, skin, lw=1)
    _bow_draw(ctx, B, D, k if attack else 0.0, ph, attack and pose["flying"])
    if attack and pose["flash"]:
        _circle(ctx, B[0] + 46, B[1], 5, (1, 0.9, 0.5), outline=False)
    _circle(ctx, D[0], D[1], 3.2, skin, lw=1)
    return sh, hd


def _bust(ctx, kit, expr, mouth):
    """Cận cảnh nửa người: gốc giữa ngực, đầu cao khoảng 60 đơn vị."""
    robe = ROBE
    trim = _k(kit, "mau_vien", "#E53935")
    armor = _k(kit, "mau_giap", "#6D4C41")
    skin = _k(kit, "mau_da", "#C68E5A")
    body = [(-48, 80), (-42, -6), (-30, -26), (0, -32), (30, -26), (42, -6), (48, 80)]
    _lit(ctx, body, robe)
    _poly(ctx, [(-24, -30), (0, -18), (24, -30), (0, -8)], shade(skin, 0.95), lw=1.5)  # cổ áo hở
    _poly(ctx, [(-30, -18), (0, 10), (30, -18), (22, -12), (0, 2), (-22, -12)], armor, lw=1.5)
    _seg(ctx, (-28, -15), (0, 8), 2, trim, outline=False)
    _seg(ctx, (28, -15), (0, 8), 2, trim, outline=False)
    _seg(ctx, (-44, 6), (44, 6), 3, trim, outline=False)
    # dây cung vắt qua vai
    _seg(ctx, (-46, -28), (-20, 60), 3, WOOD)
    _face(ctx, 0, -58, 26, expr, mouth, kit)
    # tai và tóc búi
    _circle(ctx, -22, -58, 5, skin, lw=1.5)


def _ground_figure(ctx, kit, anim, ph, expr, mouth):
    """Ngã khỏi ngựa (die) và nằm (dead): xoay thân quanh chân."""
    ang = -95 * min(1.0, ph * 1.3) if anim == "die" else -95
    ctx.save()
    ctx.translate(-6, -8)
    ctx.rotate(math.radians(ang))
    _figure(ctx, kit, (0, -30), "idle", 0.0, _pose("idle", 0.0), expr, mouth, False)
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
        ctx.restore()
        return
    if anim in ("die", "dead"):
        _shadow(ctx, 0, 60)
        _ground_figure(ctx, kit, anim, ph, expr, mouth)
        ctx.restore()
        return
    pose = _pose(anim, ph)
    _shadow(ctx, 0, 115)
    bob = _horse_bob = None
    b = _horse(ctx, kit, anim, ph, pose["bob"])
    H = (-6, -112 - b)
    _figure(ctx, kit, H, anim, ph, pose, expr, mouth, True)
    ctx.restore()
