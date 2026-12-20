# -*- coding: utf-8 -*-
"""NV028 Triệu Túc - hào trưởng Chu Diên, phe Vạn Xuân (năm 542-544).
Cutout 2D bằng cairo. Gốc tọa độ = điểm chạm đất (view full) hoặc giữa ngực (view bust).
Nguồn sáng: phía trên bên trái. Mặt tối đổ về phải. Dải đai màu #7B241C là dấu nhận dạng."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose, draw_human

META = {"id": "NV028", "ten": "Triệu Túc", "height": 1.0}

TAU = math.tau
SASH = hex2rgb("#7B241C")
INK = (0.12, 0.07, 0.05)
GREY = (0.72, 0.70, 0.67)
BEARD = mix(INK, GREY, 0.55)
TEETH = (0.96, 0.94, 0.88)
FACE_DY = 3.0
TORSO = [(-42, 10), (42, 10), (36, -22), (14, -30), (-14, -30), (-36, -22)]


def _ell(ctx, cx, cy, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _shadow(ctx, cx, cy, rx, ry, a=0.28):
    _ell(ctx, cx, cy, rx, ry, (0, 0, 0), a)


def _geom(p, seated):
    lean = p["lean"]
    hip = (0, -28) if seated else (0, -50 - p["bob"])
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    return hip, sh, head


def _sash(ctx, sh, hip, kit):
    a = (sh[0] - 5, sh[1] - 4)
    b = (hip[0] + 6, hip[1] + 8)
    _seg(ctx, a, b, 4.2, SASH)
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    _seg(ctx, (a[0] + 1.2, a[1] - 0.8), (b[0] + 1.2, b[1] - 0.8), 0.9, trim, outline=False)
    _seg(ctx, (b[0] - 4, b[1] + 1), (b[0] - 6, b[1] + 9), 2.4, SASH)


def _horse(ctx, kit, run, ph):
    coat = (0.36, 0.25, 0.17)
    dark = shade(coat, 0.70)
    lit = mix(coat, (1, 0.9, 0.7), 0.2)
    s = math.sin(TAU * ph)
    bob = (6 if run else 2) * abs(s)
    amp = 34 if run else 18

    def legpair(xs, col, offs):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -70 - bob)
            k = _pt(top, a, 38)
            f = _pt(k, a - (30 if a > 0 else 5), 34)
            _seg(ctx, top, k, 10, col)
            _seg(ctx, k, f, 7, col)
            _poly(ctx, [(f[0] - 4, f[1] - 2), (f[0] + 4, f[1] - 2), (f[0] + 5, f[1] + 3), (f[0] - 5, f[1] + 3)],
                  (0.13, 0.09, 0.07), lw=1)

    legpair((-48, 40), dark, (0.5, 0.0))
    ctx.move_to(-70, -92 - bob)
    ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7)
    ctx.set_source_rgba(0.1, 0.07, 0.05, 1)
    ctx.stroke()
    ctx.save()
    ctx.translate(-5, -88 - bob)
    ctx.scale(1.0, 0.45)
    ctx.arc(0, 0, 68, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(coat[0], coat[1], coat[2], 1)
    ctx.fill_preserve()
    ctx.set_line_width(2)
    ctx.set_source_rgba(*OUTLINE, 1)
    ctx.stroke()
    _seg(ctx, (-44, -131 - bob), (18, -128 - bob), 8, lit, outline=False)
    _seg(ctx, (-52, -76 - bob), (30, -74 - bob), 7, dark, outline=False)
    _seg(ctx, (30, -112 - bob), (46, -92 - bob), 6, dark, outline=False)
    _shadow(ctx, 6, -106 - bob, 20, 4, 0.22)
    nod = 4 * s if run else 0
    _poly(ctx, [(40, -100 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], coat)
    _poly(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)], coat)
    _poly(ctx, [(88, -122 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (86, -116 - bob + nod)],
          shade(coat, 0.8), outline=False)
    _seg(ctx, (60, -144 - bob + nod), (36, -102 - bob), 6, (0.1, 0.07, 0.05), outline=False)
    _poly(ctx, [(60, -146 - bob + nod), (64, -158 - bob + nod), (70, -146 - bob + nod)], dark, lw=1.2)
    _circle(ctx, 76, -136 - bob + nod, 2.6, (0.95, 0.92, 0.85), outline=False)
    _circle(ctx, 76.6, -136 - bob + nod, 1.4, (0, 0, 0), outline=False)
    _circle(ctx, 92, -119 - bob + nod, 1.2, (0.05, 0.03, 0.02), outline=False)
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    _seg(ctx, (68, -146 - bob + nod), (92, -122 - bob + nod), 1.3, trim, outline=False)
    _seg(ctx, (72, -127 - bob + nod), (60, -108 - bob + nod), 1.0, trim, outline=False)
    legpair((-38, 50), coat, (0.0, 0.5))
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)], cloth)
    _poly(ctx, [(4, -108 - bob), (22, -108 - bob), (18, -94 - bob), (2, -94 - bob)], shade(cloth, 0.7), outline=False)
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, trim, outline=False)
    return bob


def _mouth(ctx, m, expr):
    """Khẩu hình tiếng Việt: X ngậm, A, E, I, O, U, F. Có viền môi để đọc ở cỡ nhỏ."""
    cx, cy = 6.4, 6.0
    c = {"smile": -1.0, "sad": 1.1, "angry": 0.5, "fear": 0.2}.get(expr, 0.0)
    sc = 1.25 if expr == "shout" else 1.0
    lip = (0.62, 0.24, 0.20)
    dark = (0.20, 0.04, 0.04)

    def ell(dx, dy, rx, ry, col, ring=True):
        ctx.save()
        ctx.translate(cx + dx, cy + dy)
        ctx.scale(rx, ry)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        ctx.set_source_rgba(col[0], col[1], col[2], 1)
        if ring:
            ctx.fill_preserve()
            ctx.set_line_width(1.0)
            ctx.set_source_rgba(lip[0], lip[1], lip[2], 1)
            ctx.stroke()
        else:
            ctx.fill()

    if m == "A":
        ell(0, 0, 2.7, 3.4 * sc, dark)
        ell(0, -2.0, 2.0, 0.8, TEETH, False)
        ell(0, 1.6 * sc, 1.5, 0.9, (0.78, 0.30, 0.30), False)
    elif m == "E":
        ell(0, 0, 3.6, 1.9 * sc, dark)
        ell(0, -1.0, 3.0, 0.7, TEETH, False)
    elif m == "I":
        ell(0, 0, 3.7, 1.1 * sc, dark)
        ell(0, -0.4, 3.0, 0.45, TEETH, False)
    elif m == "O":
        ell(0, 0, 2.1, 2.9 * sc, dark)
    elif m == "U":
        ell(0.6, 0, 1.6, 1.8, dark)
    elif m == "F":
        ctx.rectangle(cx - 2.8, cy - 1.6, 5.6, 1.8)
        ctx.set_source_rgba(TEETH[0], TEETH[1], TEETH[2], 1)
        ctx.fill()
        _seg(ctx, (cx - 2.8, cy + 0.9), (cx + 2.8, cy + 0.9), 2.0, lip, outline=False)
    else:
        ctx.move_to(cx - 3.2, cy + c)
        ctx.curve_to(cx - 1.2, cy - 0.6, cx + 1.2, cy - 0.6, cx + 3.2, cy + c)
        ctx.set_line_width(1.9)
        ctx.set_source_rgba(dark[0], dark[1], dark[2], 1)
        ctx.stroke()
        _seg(ctx, (cx - 2.0, cy + 1.3 + c * 0.3), (cx + 2.0, cy + 1.3 + c * 0.3), 1.2, lip, outline=False)


def _face_layer(ctx, expr, mouth, skin, brows):
    """Gốc (0,0) = tâm đầu, nhìn sang phải."""
    ctx.save()
    ctx.translate(0, FACE_DY)
    ey = -0.4
    er = 2.2 if expr in ("fear", "shout") else 1.9
    wr = shade(skin, 0.55)
    _circle(ctx, 4.6, ey, er + 0.6, shade(skin, 0.78), outline=False)
    _circle(ctx, 4.6, ey, er, (0.97, 0.95, 0.90), outline=False)
    _circle(ctx, 5.3, ey + 0.2, er * 0.62, INK, outline=False)
    _circle(ctx, 5.7, ey - 0.4, er * 0.24, (1, 1, 1), outline=False)
    lid = {"angry": 1.4, "determined": 1.2, "sad": 1.0, "fear": -0.6, "shout": -0.5}.get(expr, 0.25)
    _seg(ctx, (2.7, ey - er + lid * 0.3), (6.7, ey - er + lid), 1.4, INK, outline=False)
    bl = {"angry": ((1.6, -3.4), (7.6, -1.0)), "determined": ((1.6, -3.2), (7.6, -1.4)),
          "sad": ((1.6, -2.4), (7.6, -4.0)), "fear": ((1.6, -4.0), (7.6, -4.0)),
          "shout": ((1.6, -4.0), (7.6, -3.2)), "smile": ((1.6, -3.0), (7.6, -3.3))}
    a, b = bl.get(expr, ((1.6, -2.9), (7.6, -3.1)))
    _seg(ctx, a, b, 2.6 if brows else 1.8, INK, outline=False)
    _seg(ctx, (7.6, 0.2), (9.2, -0.2), 0.7, wr, outline=False)
    if expr in ("smile", "determined"):
        _seg(ctx, (6.4, 2.6), (8.8, 4.2), 0.8, wr, outline=False)
    _circle(ctx, 2.6, 2.8, 2.3, shade(skin, 0.90), outline=False)
    _poly(ctx, [(7.6, -0.4), (10.0, 2.6), (7.8, 3.2)], shade(skin, 0.85), lw=0.7)
    _seg(ctx, (7.2, 3.5), (8.1, 3.6), 0.6, wr, outline=False)
    _poly(ctx, [(1.5, 9.0), (6.0, 9.6), (8.4, 8.8), (7.6, 12.6), (5.8, 15.0), (3.2, 13.2), (0.6, 10.8)],
          BEARD, lw=0.7)
    _seg(ctx, (4.0, 10.4), (3.4, 13.4), 0.7, GREY, outline=False)
    _seg(ctx, (6.2, 10.4), (5.6, 13.0), 0.6, (0.86, 0.85, 0.82), outline=False)
    _mouth(ctx, mouth, expr)
    _seg(ctx, (3.6, 3.7), (8.6, 3.9), 1.3, (0.42, 0.40, 0.38), outline=False)
    ctx.restore()


def _overlay(ctx, head, expr, mouth, skin):
    ctx.save()
    ctx.translate(head[0], head[1])
    _face_layer(ctx, expr, mouth, skin, brows=False)
    ctx.restore()


def _head_path(ctx):
    ctx.new_path()
    ctx.arc(0, 0, 9.5, 0, TAU)
    ctx.new_sub_path()
    ctx.save()
    ctx.translate(1.6, 3.6)
    ctx.scale(7.6, 7.2)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _bust(ctx, kit, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    cloth = hex2rgb(kit.get("mau_ao", "#A1371B"))
    armor = hex2rgb(kit.get("mau_giap", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    _shadow(ctx, 6, 8, 46, 6, 0.26)
    _poly(ctx, TORSO, cloth, lw=1.6)
    _poly(ctx, [(-42, 10), (-14, 10), (-12, -28), (-36, -22)], mix(cloth, (1, 1, 1), 0.12), outline=False)
    _poly(ctx, [(14, 10), (42, 10), (36, -22), (14, -30)], shade(cloth, 0.66), outline=False)
    ctx.save()
    ctx.move_to(*TORSO[0])
    for q in TORSO[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.clip()
    _seg(ctx, (-30, -22), (30, 10), 4.2, SASH)
    _seg(ctx, (-29, -23.5), (31, 8.5), 0.9, trim, outline=False)
    ctx.restore()
    _poly(ctx, [(-30, 8), (30, 8), (22, -22), (0, -18), (-22, -22)], armor, lw=1.5)
    _poly(ctx, [(10, 8), (30, 8), (22, -22), (8, -19)], shade(armor, 0.7), outline=False)
    _seg(ctx, (-20, -14), (-6, -10), 1.2, mix(armor, (1, 1, 1), 0.3), outline=False)
    # cổ rộng nối đầu với vai
    _poly(ctx, [(-13, -20), (13, -20), (12, -44), (-12, -44)], shade(skin, 0.88), lw=1.4)
    _poly(ctx, [(3, -20), (13, -20), (12, -44), (5, -44)], shade(skin, 0.62), outline=False)
    _poly(ctx, [(-14, -22), (0, -14), (14, -22), (12, -27), (0, -21), (-12, -27)], cloth, lw=1.2)
    # đầu: sọ + hàm chung một viền
    ctx.save()
    ctx.translate(0, -66)
    k = 2.9
    ctx.scale(k, k)
    # búi tóc sau gáy
    _circle(ctx, -9.5, 1.5, 4.2, INK, lw=0.7)
    _poly(ctx, [(-11, -3), (-5, -5), (-4, 6), (-10, 6)], INK, outline=False)
    _head_path(ctx)
    ctx.set_line_width(1.1)
    ctx.set_source_rgba(*OUTLINE, 1)
    ctx.stroke_preserve()
    ctx.set_source_rgba(skin[0], skin[1], skin[2], 1)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    _circle(ctx, 8.5, 2.5, 11, shade(skin, 0.74), outline=False)   # mặt tối bên phải
    _circle(ctx, 4.5, 2.0, 10, skin, outline=False)
    _circle(ctx, -5, -4, 3.5, mix(skin, (1, 1, 1), 0.12), outline=False)
    ctx.restore()
    _circle(ctx, -4.4, 1.2, 2.0, shade(skin, 0.86), lw=0.7)         # tai
    _seg(ctx, (-4.8, 0.6), (-4.0, 2.2), 0.5, shade(skin, 0.55), outline=False)
    _face_layer(ctx, expr, mouth, skin, brows=True)
    # bóng nón đổ lên trán
    _poly(ctx, [(-8.5, -4.6), (9.0, -4.6), (9.4, -2.2), (-8.6, -3.0)], shade(skin, 0.62), outline=False)
    # quai nón buộc dưới cằm
    _seg(ctx, (-5.5, -4.2), (-1.5, 10.5), 0.9, trim, outline=False)
    _seg(ctx, (6.5, -4.2), (4.5, 11.5), 0.9, trim, outline=False)
    # nón lá nhỏ, ngồi thấp trên đầu
    _poly(ctx, [(-13.5, -4.2), (14.5, -4.2), (1, -22)], (0.62, 0.47, 0.24), lw=1.1)
    _poly(ctx, [(1, -22), (14.5, -4.2), (4, -4.2)], (0.46, 0.34, 0.17), outline=False)
    _poly(ctx, [(-13.5, -4.2), (-7, -4.2), (1, -22)], (0.72, 0.57, 0.31), outline=False)
    _seg(ctx, (-8, -9.5), (9.5, -9.2), 0.5, (0.38, 0.27, 0.12), outline=False)
    _seg(ctx, (-4, -15), (5.5, -14.8), 0.5, (0.38, 0.27, 0.12), outline=False)
    _seg(ctx, (-13.5, -4.2), (14.5, -4.2), 1.5, trim)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view=full: toàn thân cưỡi ngựa (100 = 1,8 m). view=bust: cận cảnh nửa người."""
    kit = kit or {}
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
        ctx.restore()
        return
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    if anim in ("die", "dead"):
        _shadow(ctx, 8, 3, 95, 8, 0.25)
        draw_human(ctx, kit, "spear", anim, ph, 1.0)
        p = pose(anim, ph, "thrust")
        hip, sh, head = _geom(p, False)
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
        _sash(ctx, sh, hip, kit)
        _overlay(ctx, head, expr, mouth, skin)
        ctx.restore()
        return
    _shadow(ctx, 10, 1, 104, 9, 0.30)
    run = anim in ("run", "attack")
    bob = _horse(ctx, kit, run, ph)
    ratk = "attack" if anim == "attack" else "idle"
    ctx.translate(-4, -70 - bob)
    draw_human(ctx, kit, "spear", ratk, ph, 1.0, seated=True)
    p = pose(ratk, ph, "thrust")
    hip, sh, head = _geom(p, True)
    _sash(ctx, sh, hip, kit)
    _overlay(ctx, head, expr, mouth, skin)
    ctx.restore()
