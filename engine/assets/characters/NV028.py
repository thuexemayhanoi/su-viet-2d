# -*- coding: utf-8 -*-
"""NV028 Triệu Túc - hào trưởng Chu Diên, phe Vạn Xuân (năm 542-544).
Cutout 2D bằng cairo. Gốc tọa độ = điểm chạm đất (view full) hoặc giữa ngực (view bust).
Nguồn sáng: phía trên bên trái. Mặt tối đổ về phải. Dải đai màu #7B241C là dấu nhận dạng."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose, draw_human

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → vẽ không cầm vũ khí

META = {"id": "NV028", "ten": "Triệu Túc", "height": 1.0}

TAU = math.tau
SASH = hex2rgb("#7B241C")
INK = (0.12, 0.07, 0.05)
GREY = (0.72, 0.70, 0.67)
BEARD = mix(INK, GREY, 0.55)
TEETH = (0.96, 0.94, 0.88)
LIP = (0.62, 0.24, 0.20)
DARK = (0.20, 0.04, 0.04)
TORSO = [(-42, 10), (42, 10), (36, -22), (14, -30), (-14, -30), (-36, -22)]


def _ell(ctx, cx, cy, rx, ry, rgb, a=1.0, ring=False, lw=0.8):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    if ring:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgba(LIP[0], LIP[1], LIP[2], 1)
        ctx.stroke()
    else:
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
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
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
    ctx.curve_to(-92, -80, -92, -55 + 5 * s, -88, -46 + 5 * s)
    ctx.set_line_width(6)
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
    _seg(ctx, (-44, -128 - bob), (18, -126 - bob), 7, lit, outline=False)
    _seg(ctx, (-52, -76 - bob), (30, -74 - bob), 7, dark, outline=False)
    nod = 4 * s if run else 0
    _poly(ctx, [(40, -100 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], coat)
    _poly(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)], coat)
    _poly(ctx, [(88, -122 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (86, -116 - bob + nod)],
          shade(coat, 0.8), outline=False)
    _seg(ctx, (60, -144 - bob + nod), (36, -102 - bob), 6, (0.1, 0.07, 0.05), outline=False)
    _poly(ctx, [(60, -146 - bob + nod), (64, -158 - bob + nod), (70, -146 - bob + nod)], dark, lw=1.2)
    _circle(ctx, 76, -136 - bob + nod, 2.6, (0.95, 0.92, 0.85), outline=False)
    _circle(ctx, 76.6, -136 - bob + nod, 1.4, (0, 0, 0), outline=False)
    _seg(ctx, (68, -146 - bob + nod), (92, -122 - bob + nod), 1.3, trim, outline=False)
    legpair((-38, 50), coat, (0.0, 0.5))
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)], cloth)
    _poly(ctx, [(4, -108 - bob), (22, -108 - bob), (18, -94 - bob), (2, -94 - bob)], shade(cloth, 0.7), outline=False)
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, trim, outline=False)
    return bob


def _mouth(ctx, m, expr, cx=5.8, cy=7.6):
    """Khẩu hình tiếng Việt: X ngậm, A, E, I, O, U, F."""
    c = {"smile": -1.0, "sad": 1.0, "angry": 0.5, "fear": 0.2}.get(expr, 0.0)
    sc = 1.2 if expr == "shout" else 1.0
    if m == "A":
        _ell(ctx, cx, cy, 2.3, 2.5 * sc, DARK, ring=True)
        _ell(ctx, cx, cy - 1.5, 1.7, 0.7, TEETH)
        _ell(ctx, cx, cy + 1.2 * sc, 1.3, 0.8, (0.78, 0.30, 0.30))
    elif m == "E":
        _ell(ctx, cx, cy, 3.0, 1.6 * sc, DARK, ring=True)
        _ell(ctx, cx, cy - 0.8, 2.5, 0.6, TEETH)
    elif m == "I":
        _ell(ctx, cx, cy, 3.1, 1.0 * sc, DARK, ring=True)
        _ell(ctx, cx, cy - 0.3, 2.5, 0.4, TEETH)
    elif m == "O":
        _ell(ctx, cx, cy, 1.8, 2.4 * sc, DARK, ring=True)
    elif m == "U":
        _ell(ctx, cx + 0.5, cy, 1.4, 1.5, DARK, ring=True)
    elif m == "F":
        ctx.rectangle(cx - 2.4, cy - 1.5, 4.8, 1.6)
        ctx.set_source_rgba(*TEETH, 1)
        ctx.fill()
        _seg(ctx, (cx - 2.6, cy + 0.9), (cx + 2.6, cy + 0.9), 1.8, LIP, outline=False)
    else:
        ctx.move_to(cx - 3.0, cy + c)
        ctx.curve_to(cx - 1.2, cy - 0.5, cx + 1.2, cy - 0.5, cx + 3.0, cy + c)
        ctx.set_line_width(1.6)
        ctx.set_source_rgba(*DARK, 1)
        ctx.stroke()
        _seg(ctx, (cx - 1.8, cy + 1.3 + c * 0.3), (cx + 1.8, cy + 1.3 + c * 0.3), 1.1, LIP, outline=False)


def _face(ctx, expr, mouth, skin):
    """Gốc = tâm đầu, nhìn sang phải. Thứ tự: mắt, mày, mũi, ria, râu, miệng (không có gì đè lên miệng)."""
    wr = shade(skin, 0.55)
    ey = 0.0
    er = 2.2 if expr in ("fear", "shout") else 1.9
    _ell(ctx, 4.4, ey, er + 0.5, er + 0.5, shade(skin, 0.7))
    _ell(ctx, 4.4, ey, er, er, (0.97, 0.95, 0.90))
    _ell(ctx, 5.0, ey + 0.2, er * 0.62, er * 0.62, INK)
    _ell(ctx, 5.4, ey - 0.4, er * 0.24, er * 0.24, (1, 1, 1))
    lid = {"angry": 1.3, "determined": 1.1, "sad": 0.9, "fear": -0.5, "shout": -0.4}.get(expr, 0.2)
    _seg(ctx, (2.4, ey - er + lid * 0.3), (6.5, ey - er + lid), 1.2, INK, outline=False)
    bl = {"angry": ((1.8, -4.2), (7.6, -2.0)), "determined": ((1.8, -4.0), (7.6, -2.4)),
          "sad": ((1.8, -3.2), (7.6, -4.8)), "fear": ((1.8, -4.8), (7.6, -4.8)),
          "shout": ((1.8, -4.6), (7.6, -4.0)), "smile": ((1.8, -3.8), (7.6, -4.2))}
    a, b = bl.get(expr, ((1.8, -3.8), (7.6, -4.0)))
    _seg(ctx, a, b, 2.1, INK, outline=False)
    _poly(ctx, [(7.6, 0.6), (9.8, 3.4), (7.6, 4.0)], shade(skin, 0.82), lw=0.7)
    # má bên trái sáng, má phải tối
    _ell(ctx, 2.0, 4.2, 2.2, 1.6, shade(skin, 0.92), 0.8)
    # ria xám ngay trên môi
    _poly(ctx, [(3.0, 5.2), (8.4, 5.0), (8.0, 6.0), (3.6, 6.2)], BEARD, lw=0.5)
    # râu dưới cằm (vẽ trước miệng, bắt đầu dưới miệng)
    _poly(ctx, [(2.0, 10.4), (8.2, 10.0), (7.4, 13.2), (5.4, 15.0), (3.2, 13.6)], BEARD, lw=0.6)
    _seg(ctx, (4.4, 11.0), (4.0, 13.6), 0.6, GREY, outline=False)
    _mouth(ctx, mouth, expr)


def _head(ctx, skin, trim, expr, mouth):
    """Đầu hoàn chỉnh: tóc búi, sọ, tai, quai nón (sau tai), mặt, nón lá. Đơn vị: bán kính đầu ~ 9.5."""
    _circle(ctx, -9.5, 1.5, 4.2, INK, lw=0.7)
    ctx.new_path()
    ctx.arc(0, 0, 9.5, 0, TAU)
    ctx.new_sub_path()
    ctx.save()
    ctx.translate(1.6, 3.6)
    ctx.scale(7.6, 7.2)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_line_width(1.1)
    ctx.set_source_rgba(*OUTLINE, 1)
    ctx.stroke_preserve()
    ctx.set_source_rgba(skin[0], skin[1], skin[2], 1)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    _circle(ctx, 9.5, 2.5, 10.5, shade(skin, 0.76), outline=False)
    _circle(ctx, 4.8, 2.0, 9.5, skin, outline=False)
    ctx.restore()
    _circle(ctx, -4.4, 1.6, 2.0, shade(skin, 0.86), lw=0.7)
    _seg(ctx, (-5.2, -4.5), (-3.0, 10.0), 0.9, trim, outline=False)   # quai nón sau tai
    _face(ctx, expr, mouth, skin)
    _poly(ctx, [(-8.5, -5.0), (9.0, -5.0), (9.0, -3.4), (-8.5, -4.0)], shade(skin, 0.66), outline=False)
    _poly(ctx, [(-13.5, -5), (14.5, -5), (1, -22)], (0.62, 0.47, 0.24), lw=1.1)
    _poly(ctx, [(1, -22), (14.5, -5), (4, -5)], (0.46, 0.34, 0.17), outline=False)
    _poly(ctx, [(-13.5, -5), (-7, -5), (1, -22)], (0.72, 0.57, 0.31), outline=False)
    _seg(ctx, (-8, -10), (9.5, -9.8), 0.5, (0.38, 0.27, 0.12), outline=False)
    _seg(ctx, (-13.5, -5), (14.5, -5), 1.5, trim)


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
    _poly(ctx, [(-13, -20), (13, -20), (12, -44), (-12, -44)], shade(skin, 0.88), lw=1.4)
    _poly(ctx, [(3, -20), (13, -20), (12, -44), (5, -44)], shade(skin, 0.62), outline=False)
    _poly(ctx, [(-14, -22), (0, -14), (14, -22), (12, -27), (0, -21), (-12, -27)], cloth, lw=1.2)
    ctx.save()
    ctx.translate(0, -66)
    ctx.scale(2.9, 2.9)
    _head(ctx, skin, trim, expr, mouth)
    ctx.restore()


def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view=full: toàn thân cưỡi ngựa (100 = 1,8 m). view=bust: cận cảnh nửa người."""
    kit = kit or {}
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
        ctx.restore()
        return
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    if anim in ("die", "dead"):
        _shadow(ctx, 8, 3, 80, 7, 0.25)
        draw_human(ctx, kit, ("spear" if _ARMED[0] else "civilian"), anim, ph, 1.0)
        p = pose(anim, ph, "thrust")
        hip, sh, head = _geom(p, False)
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
        _sash(ctx, sh, hip, kit)
        ctx.translate(head[0], head[1])
        _head(ctx, skin, trim, expr, mouth)
        ctx.restore()
        return
    ctx.scale(0.85, 0.85)          # thu nhỏ để ngựa không chồng nhau
    _shadow(ctx, 10, 1, 100, 8, 0.30)
    run = anim in ("run", "attack")
    bob = _horse(ctx, kit, run, ph)
    ratk = "attack" if anim == "attack" else "idle"
    ctx.translate(-4, -70 - bob)
    draw_human(ctx, kit, ("spear" if _ARMED[0] else "civilian"), ratk, ph, 1.0, seated=True)
    p = pose(ratk, ph, "thrust")
    hip, sh, head = _geom(p, True)
    _sash(ctx, sh, hip, kit)
    ctx.translate(head[0], head[1])
    _head(ctx, skin, trim, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
