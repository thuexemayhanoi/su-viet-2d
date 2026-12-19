# -*- coding: utf-8 -*-
"""NV028 Triệu Túc - hào trưởng Chu Diên, phe Vạn Xuân (năm 542-544).
Cutout 2D bằng cairo. Gốc tọa độ = điểm chạm đất (view full) hoặc giữa ngực (view bust).
Nguồn sáng: phía trên bên trái. Mặt tối đổ về phải. Dải đai màu #7B241C là dấu nhận dạng."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose, draw_human, _helmet

META = {"id": "NV028", "ten": "Triệu Túc", "height": 1.0}

TAU = math.tau
SASH = hex2rgb("#7B241C")
INK = (0.12, 0.07, 0.05)
GREY = (0.72, 0.70, 0.67)
BEARD = mix(INK, GREY, 0.55)
FACE_DY = 2.0  # hạ nét mặt xuống dưới vành mũ (vành ở y=-3)


def _shadow(ctx, cx, cy, rx, ry, a=0.28):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, a)
    ctx.fill()


def _geom(p, seated):
    lean = p["lean"]
    hip = (0, -28) if seated else (0, -50 - p["bob"])
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    return hip, sh, head


def _sash(ctx, sh, hip, kit):
    a = (sh[0] - 7, sh[1] - 6)
    b = (hip[0] + 8, hip[1] + 10)
    _seg(ctx, a, b, 4.5, SASH)
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    _seg(ctx, (a[0] + 1.2, a[1] - 1.0), (b[0] + 1.2, b[1] - 1.0), 0.9, trim, outline=False)


def _horse(ctx, kit, run, ph):
    """Ngựa nâu: thân có mặt sáng/tối đổ khối. Trả về bob."""
    coat = (0.36, 0.25, 0.17)
    dark = shade(coat, 0.72)
    lit = mix(coat, (1, 0.9, 0.7), 0.12)
    s = math.sin(TAU * ph)
    bob = (6 if run else 2) * abs(s)
    amp = 34 if run else 18

    def legpair(xs, col, offs):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -70 - bob)
            k = _pt(top, a, 36)
            f = _pt(k, a - (30 if a > 0 else 5), 34)
            _seg(ctx, top, k, 9, col)
            _seg(ctx, k, f, 6, col)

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
    # ánh sáng trên lưng ngựa
    _seg(ctx, (-40, -132 - bob), (20, -128 - bob), 7, lit, outline=False)
    nod = 4 * s if run else 0
    _poly(ctx, [(40, -100 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], coat)
    _poly(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)], coat)
    _seg(ctx, (60, -144 - bob + nod), (36, -102 - bob), 6, (0.1, 0.07, 0.05), outline=False)
    _circle(ctx, 74, -136 - bob + nod, 2, (0, 0, 0), outline=False)
    legpair((-38, 50), coat, (0.0, 0.5))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)], cloth)
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, trim, outline=False)
    return bob


def _mouth(ctx, m, expr):
    """Khẩu hình tiếng Việt: X ngậm, A, E, I, O, U, F. Cỡ lớn hơn để đọc được."""
    cx, cy = 6.3, 4.6
    c = {"smile": -0.9, "sad": 1.0, "angry": 0.5, "fear": 0.3}.get(expr, 0.0)
    sc = 1.3 if expr == "shout" else 1.0
    lip = (0.55, 0.22, 0.18)
    dark = (0.22, 0.06, 0.05)

    def ell(dx, dy, rx, ry, col):
        ctx.save()
        ctx.translate(cx + dx, cy + dy)
        ctx.scale(rx, ry)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        ctx.set_source_rgba(col[0], col[1], col[2], 1)
        ctx.fill()

    if m == "A":
        ell(0, 0, 2.1, 2.6 * sc, dark)
        ell(0, 1.1, 1.2, 0.5, lip)
    elif m == "E":
        ell(0, 0, 2.7, 1.3 * sc, dark)
    elif m == "I":
        ell(0, 0, 2.9, 0.6 * sc, dark)
    elif m == "O":
        ell(0, 0, 1.4, 1.8 * sc, dark)
    elif m == "U":
        ell(0.6, 0, 1.0, 1.0, dark)
    elif m == "F":
        ctx.rectangle(cx - 2.2, cy - 1.0, 4.4, 1.0)
        ctx.set_source_rgba(0.97, 0.95, 0.90, 1)
        ctx.fill()
        _seg(ctx, (cx - 2.0, cy + 0.5), (cx + 2.0, cy + 0.5), 1.4, lip, outline=False)
    else:  # X: ngậm môi
        ctx.move_to(cx - 2.5, cy + c)
        ctx.curve_to(cx - 1.0, cy, cx + 1.0, cy, cx + 2.5, cy + c)
        ctx.set_line_width(1.1)
        ctx.set_source_rgba(dark[0], dark[1], dark[2], 1)
        ctx.stroke()


def _face_layer(ctx, expr, mouth, skin, brows):
    """Nét mặt, gốc (0,0) = tâm đầu, nhìn sang phải. Cả khối được hạ FACE_DY dưới vành mũ."""
    ctx.save()
    ctx.translate(0, FACE_DY)
    ey = -0.6
    er = 1.8 if expr == "fear" else 1.5
    wr = shade(skin, 0.6)
    # hốc mắt đổ bóng nhẹ + mắt
    _circle(ctx, 4.6, ey, er + 0.4, shade(skin, 0.85), outline=False)
    _circle(ctx, 4.6, ey, er, (0.96, 0.94, 0.90), outline=False)
    _circle(ctx, 5.1, ey + 0.2, er * 0.6, INK, outline=False)
    _circle(ctx, 5.5, ey - 0.3, er * 0.22, (1, 1, 1), outline=False)
    if expr in ("sad", "angry", "determined"):  # mí mắt sụp
        d = 0.6 if expr == "sad" else 1.0
        _seg(ctx, (3.0, ey - 1.0 - d * 0.3), (6.4, ey - 1.0 + d * 0.2), 1.0, wr, outline=False)
    # lông mày sát dưới vành mũ, đổi độ nghiêng theo cảm xúc
    bl = {"angry": ((2.0, -2.3), (7.4, -1.2)), "determined": ((2.0, -2.2), (7.4, -1.4)),
          "sad": ((2.0, -1.3), (7.4, -2.6)), "fear": ((2.0, -2.5), (7.4, -2.5)),
          "shout": ((2.0, -2.6), (7.4, -2.6)), "smile": ((2.0, -1.9), (7.4, -2.2))}
    a, b = bl.get(expr, ((2.0, -2.0), (7.4, -2.2)))
    _seg(ctx, a, b, 1.5 if brows else 1.2, INK, outline=False)
    # nếp đuôi mắt, nếp cười
    _seg(ctx, (7.6, 0.2), (9.0, -0.2), 0.6, wr, outline=False)
    if expr in ("smile", "determined"):
        _seg(ctx, (6.6, 2.2), (8.4, 3.6), 0.7, wr, outline=False)
    # bóng má và mũi (nghiêng 3/4 phải)
    _circle(ctx, 2.6, 2.6, 2.2, shade(skin, 0.92), outline=False)
    _poly(ctx, [(7.6, -0.6), (9.8, 2.2), (7.8, 2.9)], shade(skin, 0.88), lw=0.7)
    _seg(ctx, (7.2, 3.1), (8.0, 3.2), 0.6, wr, outline=False)
    # râu cằm bạc: nền xám và vệt bạc
    _poly(ctx, [(1.2, 5.2), (5.5, 5.8), (8.2, 5.0), (7.4, 9.8), (5.6, 14.0), (3.2, 12.0), (0.4, 9.0)],
          BEARD, lw=0.7)
    _seg(ctx, (4.0, 7.0), (3.4, 11.0), 0.7, GREY, outline=False)
    _seg(ctx, (6.2, 7.2), (5.6, 10.8), 0.6, (0.86, 0.85, 0.82), outline=False)
    # ria mép xám
    _seg(ctx, (4.6, 3.6), (8.2, 3.8), 1.6, (0.38, 0.36, 0.35), outline=False)
    _mouth(ctx, mouth, expr)
    ctx.restore()


def _overlay(ctx, head, expr, mouth, skin):
    ctx.save()
    ctx.translate(head[0], head[1])
    _face_layer(ctx, expr, mouth, skin, brows=False)
    ctx.restore()


def _bust(ctx, kit, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    cloth = hex2rgb(kit.get("mau_ao", "#A1371B"))
    armor = hex2rgb(kit.get("mau_giap", "#795548"))
    ctx.save()
    _shadow(ctx, 0, 8, 46, 6, 0.26)
    # thân: sáng trái, tối phải
    _poly(ctx, [(-42, 10), (42, 10), (36, -22), (14, -30), (-14, -30), (-36, -22)], cloth, lw=1.6)
    _poly(ctx, [(-42, 10), (-14, 10), (-12, -28), (-36, -22)], mix(cloth, (1, 1, 1), 0.12), outline=False)
    _poly(ctx, [(14, 10), (42, 10), (36, -22), (14, -30)], shade(cloth, 0.66), outline=False)
    _poly(ctx, [(-30, 8), (30, 8), (22, -22), (0, -18), (-22, -22)], armor, lw=1.5)
    _poly(ctx, [(10, 8), (30, 8), (22, -22), (8, -19)], shade(armor, 0.7), outline=False)
    _seg(ctx, (-20, -14), (-6, -10), 1.2, mix(armor, (1, 1, 1), 0.3), outline=False)
    # cổ và bóng cằm
    _poly(ctx, [(-10, -26), (10, -26), (11, -40), (-11, -40)], shade(skin, 0.9), lw=1.2)
    _poly(ctx, [(4, -26), (11, -26), (11, -40), (6, -38)], shade(skin, 0.68), outline=False)
    _sash(ctx, (-14, -24), (14, 8), kit)
    ctx.translate(0, -64)
    k = 28 / 9.5
    ctx.scale(k, k)
    # đầu: nền tối, vùng sáng trên trái
    _circle(ctx, 0, 0, 9.5, shade(skin, 0.74), lw=0.7)
    ctx.save()
    ctx.arc(-1.4, -1.6, 8.0, 0, TAU)
    ctx.set_source_rgba(skin[0], skin[1], skin[2], 1)
    ctx.fill()
    ctx.restore()
    _helmet(ctx, kit.get("mu", "conical_bronze"), 0, 0, kit)
    _face_layer(ctx, expr, mouth, skin, brows=True)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view=full: toàn thân cưỡi ngựa (100 = 1,8 m). view=bust: cận cảnh nửa người."""
    kit = kit or {}
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
        return
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    ctx.save()
    if anim in ("die", "dead"):
        _shadow(ctx, 0, 3, 95, 8, 0.25)
        draw_human(ctx, kit, "spear", anim, ph, 1.0)
        p = pose(anim, ph, "thrust")
        hip, sh, head = _geom(p, False)
        ctx.save()
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
        _sash(ctx, sh, hip, kit)
        _overlay(ctx, head, expr, mouth, skin)
        ctx.restore()
        ctx.restore()
        return
    _shadow(ctx, -4, 1, 100, 9, 0.28)
    run = anim in ("run", "attack")
    bob = _horse(ctx, kit, run, ph)
    ratk = "attack" if anim == "attack" else "idle"
    ctx.save()
    ctx.translate(-4, -70 - bob)
    draw_human(ctx, kit, "spear", ratk, ph, 1.0, seated=True)
    p = pose(ratk, ph, "thrust")
    hip, sh, head = _geom(p, True)
    _sash(ctx, sh, hip, kit)
    _overlay(ctx, head, expr, mouth, skin)
    ctx.restore()
    ctx.restore()
