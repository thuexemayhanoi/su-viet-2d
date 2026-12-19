# -*- coding: utf-8 -*-
"""NV039 - Phùng An (Việt, khởi nghĩa), trẻ, cầm kiếm, cưỡi ngựa.
Vẽ bằng cairo theo kiểu cắt giấy 2D (cutout). Ánh sáng: nguồn sáng chính từ trên-trái (buổi sớm),
mặt tối đổ về phải, bóng đổ dưới chân và bóng đầu đổ lên cổ/thân."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix,
                        OUTLINE, draw_horse, pose)

META = {"id": "NV039", "ten": "Phùng An", "height": 0.9,
        "mau": "#A04000", "vu_khi": "Kiếm", "cuoi": "Ngựa"}

TAU = math.tau
INK = (0.12, 0.07, 0.05)
LIP = (0.56, 0.26, 0.18)
LIP_HI = (0.78, 0.46, 0.36)
MOUTH_INNER = (0.22, 0.07, 0.05)
TEETH = (0.96, 0.94, 0.88)
WHITE = (0.96, 0.94, 0.90)
WRAP = (0.10, 0.08, 0.07)          # khăn đen (kit K08)
WRAP_EDGE = -48.0                  # mép dưới khăn (tọa độ bust)
SHADOW = (0.10, 0.07, 0.05)

# (lông mày trong, lông mày ngoài, độ mở mắt, độ nghiêng mí, độ cong miệng, nếp trán, nếp mũi-miệng)
EXPR = {
    "neutral":    (0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0),
    "angry":      (2.0, -0.8, 0.6, 1.6, -1.0, 1.0, 0.6),
    "determined": (1.1, 0.0, 0.8, 0.9, -0.3, 0.4, 0.3),
    "sad":        (-2.0, 1.0, 0.9, -1.4, -1.4, 0.0, 0.0),
    "shout":      (-1.0, -2.0, 1.5, 0.0, -0.4, 1.0, 0.8),
    "smile":      (-0.3, -0.3, 0.35, 0.0, 1.6, 0.0, 0.6),
    "fear":       (-2.4, -2.6, 1.6, 0.0, -0.5, 0.6, 0.0),
}

# (rộng, cao, lệch dọc) - chiều cao tối thiểu 1.2 để đọc được ở cỡ nhỏ
MOUTH = {
    "A": (3.0, 3.4, 0.1),
    "E": (3.6, 2.2, 0.1),
    "I": (4.0, 1.25, 0.0),
    "O": (2.0, 2.6, 0.0),
    "U": (1.4, 1.6, 0.0),
}


def _col(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _col(ctx, rgb, a)
    ctx.fill()


def _shadow(ctx, x, y, rx):
    """Bóng đổ dẹt dưới chân (mặt đất)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, rx * 0.12)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _col(ctx, SHADOW, 0.30)
    ctx.fill()


def _face(ctx, cx, cy, s, skin, expr, mouth):
    """Mặt trong hệ đơn vị: bán kính đầu = 10, gốc tại tâm đầu."""
    bin_, bout, eh, lid, curve, forehead, nlf = EXPR.get(expr, EXPR["neutral"])
    skin_d = shade(skin, 0.70)
    skin_l = mix(skin, (1, 0.95, 0.85), 0.25)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(s, s)
    # bóng má bên phải (ánh sáng trên-trái) và điểm sáng má trái
    _ell(ctx, 4.9, 2.6, 2.6, 3.2, mix(skin, skin_d, 0.45))
    _ell(ctx, -3.6, 2.0, 1.4, 1.0, skin_l, 0.7)
    # nếp trán khi giận/sợ/hét
    if forehead > 0:
        for dx in (-2.0, 0.6):
            _seg(ctx, (dx, -4.6), (dx + 1.3, -4.1), 0.5 * forehead + 0.3, skin_d, outline=False)
    # lông mày: dày, nghiêng theo cảm xúc
    for sx in (-1, 1):
        yi = -1.9 + bin_ * 0.5
        yo = -1.9 + bout * 0.5
        _seg(ctx, (sx * 1.2, yi), (sx * 5.0, yo), 2.0, INK, outline=False)
    # mắt
    ey = 1.4
    for sx in (-1, 1):
        ex = sx * 3.3
        if expr == "smile":
            ctx.arc(ex, ey + 0.3, 1.9, math.pi * 1.1, math.pi * 1.9)
            ctx.set_line_width(1.1)
            _col(ctx, INK)
            ctx.stroke()
        else:
            ry = max(0.5, eh)
            _ell(ctx, ex, ey, 2.5, 2.5 * ry * 0.95, WHITE)
            _ell(ctx, ex + sx * 0.2, ey + 0.25, 1.6, 1.6 * ry, INK)
            _ell(ctx, ex + 0.55, ey - 0.5, 0.6, 0.6, WHITE)
            _ell(ctx, ex, ey + 1.9, 1.5, 0.35, skin_l, 0.9)  # mí dưới sáng
            # mí trên đậm để đọc được ở cỡ nhỏ
            if lid:
                _seg(ctx, (ex - sx * 2.5, ey - 1.8 + 0.9 * lid),
                     (ex + sx * 2.5, ey - 1.8 - 0.7 * lid), 1.4, INK, outline=False)
            else:
                _seg(ctx, (ex - 2.3, ey - 2.2), (ex + 2.3, ey - 2.2), 0.8, INK, outline=False)
    # mũi: sống sáng bên trái, bóng bên phải
    _seg(ctx, (-0.2, 0.8), (-0.3, 3.8), 0.6, skin_l, outline=False)
    _seg(ctx, (0.2, 2.9), (0.4, 4.6), 0.8, skin_d, outline=False)
    _seg(ctx, (0.4, 4.6), (1.5, 4.9), 0.8, skin_d, outline=False)
    _ell(ctx, -0.6, 4.9, 0.5, 0.36, INK)
    _ell(ctx, 1.2, 5.0, 0.5, 0.36, INK)
    # nếp mũi-miệng (nlf) khi cười/giận
    if nlf > 0:
        _seg(ctx, (-3.4, 4.6), (-4.6, 7.2), 0.5 + 0.3 * nlf, skin_d, outline=False)
        _seg(ctx, (3.6, 4.6), (4.8, 7.2), 0.5 + 0.3 * nlf, skin_d, outline=False)
    # miệng
    my = 7.6
    if mouth in MOUTH:
        rx, ry, dy = MOUTH[mouth]
        if expr == "shout":
            ry *= 1.15
        cy_ = my + dy
        _ell(ctx, 0, cy_, rx + 0.7, ry + 0.7, LIP)
        _ell(ctx, 0, cy_ + 0.2, rx, ry, MOUTH_INNER)
        if ry > 1.5:
            _poly(ctx, [(-rx * 0.8, cy_ - ry * 0.9), (rx * 0.8, cy_ - ry * 0.9),
                        (rx * 0.8, cy_ - ry * 0.3), (-rx * 0.8, cy_ - ry * 0.3)], TEETH, outline=False)
        _seg(ctx, (-rx * 0.5, cy_ + ry + 0.3), (rx * 0.3, cy_ + ry + 0.3), 0.35, LIP_HI, outline=False)
    elif mouth == "F":
        _poly(ctx, [(-2.0, my - 1.1), (2.0, my - 1.1), (2.0, my + 0.1), (-2.0, my + 0.1)], TEETH, outline=False)
        _ell(ctx, 0, my + 0.7, 2.8, 1.2, LIP)
        _seg(ctx, (-2.6, my + 0.7), (2.6, my + 0.7), 0.5, INK, outline=False)
    else:  # X: ngậm (m, b, p) - hai môi tách rõ
        yc = my - curve * 0.7
        ym = my + curve * 0.4 + 0.6
        ctx.move_to(-3.0, yc)
        ctx.curve_to(-1.4, ym - 0.5, 1.4, ym - 0.5, 3.0, yc)
        ctx.set_line_width(1.8)
        _col(ctx, LIP)
        ctx.stroke()
        _seg(ctx, (-2.2, yc + 0.4), (2.2, yc + 0.4), 0.45, INK, outline=False)
        _seg(ctx, (-1.6, yc + 0.9), (1.6, yc + 0.9), 0.8, LIP_HI, outline=False)
    ctx.restore()


def _bust(ctx, kit, expr, mouth, skin):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    armor = hex2rgb(kit.get("mau_giap", "#3E2723"))
    trim = hex2rgb(kit.get("mau_vien", "#FF7043"))
    acc = hex2rgb(META["mau"])
    HR = 24.0
    HC = (0.0, -40.0)
    ctx.save()
    # bóng đất dưới bust
    _shadow(ctx, 0, 84, 66)
    # cánh tay khuất, hai bên thân
    _poly(ctx, [(-70, 40), (-56, 18), (-46, 82), (-70, 82)], shade(cloth, 0.8))
    _poly(ctx, [(56, 18), (70, 40), (70, 82), (46, 82)], shade(cloth, 0.6))
    # cổ: bóng đầu đổ xuống (nguồn trên-trái, bóng bên phải và dưới cằm)
    _poly(ctx, [(-13, -26), (13, -26), (14, -6), (-14, -6)], shade(skin, 0.88))
    _poly(ctx, [(-13, -26), (13, -26), (13, -16), (-13, -16)], shade(skin, 0.62), outline=False)
    _poly(ctx, [(7, -26), (13, -26), (14, -6), (9, -6)], shade(skin, 0.6), outline=False)
    # thân áo: vai bo tròn hơn
    _poly(ctx, [(-62, 82), (-62, 22), (-56, 4), (-40, -8), (-26, -13), (-14, -14),
                (14, -14), (26, -13), (40, -8), (56, 4), (62, 22), (62, 82)], cloth)
    # mặt tối đổ khối (bên phải) và vết sáng vai trái
    _poly(ctx, [(16, -13), (26, -13), (40, -8), (56, 4), (62, 22), (62, 82), (24, 82), (26, 20)],
          shade(cloth, 0.68), outline=False)
    _seg(ctx, (-54, 10), (-46, 40), 2.0, mix(cloth, (1, 0.9, 0.8), 0.25), outline=False)
    # cổ áo chéo có viền
    _poly(ctx, [(-16, -14), (0, 6), (16, -14), (12, -14), (0, 0), (-12, -14)], trim, lw=1.2)
    # giáp ngực + nẹp
    _poly(ctx, [(-30, -10), (30, -10), (24, 46), (-24, 46)], armor, lw=1.5)
    _seg(ctx, (-14, -8), (-11, 44), 1.0, shade(armor, 0.7), outline=False)
    _seg(ctx, (14, -8), (11, 44), 1.0, shade(armor, 0.7), outline=False)
    _seg(ctx, (-14, -14), (0, 4), 3, trim)
    _seg(ctx, (14, -14), (0, 4), 3, trim)
    _seg(ctx, (-40, 30), (40, 48), 5, acc)
    # tai
    _circle(ctx, -HR, -38, 5, skin)
    _circle(ctx, HR, -38, 5, skin)
    # đầu
    _circle(ctx, HC[0], HC[1], HR, skin)
    # khăn đen
    ctx.arc(HC[0], HC[1], HR + 2, math.pi, TAU)
    ctx.line_to(HR + 2, WRAP_EDGE)
    ctx.line_to(-HR - 2, WRAP_EDGE)
    ctx.close_path()
    _col(ctx, WRAP)
    ctx.fill_preserve()
    ctx.set_line_width(2)
    _col(ctx, OUTLINE)
    ctx.stroke()
    # nếp khăn, dải accent, vệt sáng trên-trái
    _seg(ctx, (-HR + 4, -52), (-HR + 8, -44), 1.0, shade(WRAP, 1.6), outline=False)
    _seg(ctx, (HR - 6, -54), (HR - 2, -46), 1.0, shade(WRAP, 1.6), outline=False)
    _poly(ctx, [(-HR + 2, -50), (-HR - 16, -40), (-HR - 14, -32), (-HR + 3, -44)], WRAP, lw=1.5)
    _seg(ctx, (-HR - 2, -46), (-HR + 4, -48), 1.6, acc, outline=False)
    ctx.arc(HC[0], HC[1], HR - 4, math.pi * 1.14, math.pi * 1.4)
    ctx.set_line_width(3)
    _col(ctx, (0.55, 0.50, 0.48), 0.7)
    ctx.stroke()
    # bóng khăn đổ xuống trán (nguồn trên-trái)
    _seg(ctx, (-HR + 6, -WRAP_EDGE - 4), (HR - 4, -WRAP_EDGE - 4), 1.5, (0.04, 0.03, 0.03), outline=False)
    _face(ctx, HC[0], HC[1], HR / 10.0, skin, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    if view == "bust":
        _bust(ctx, kit, expr, mouth, skin)
        return
    ctx.save()
    if anim in ("die", "dead"):
        _shadow(ctx, 0, 2, 70)
        p = pose(anim, ph, "slash")
        # cùng phép biến đổi với draw_human
        hip = (0, -50)
        sh = _pt(hip, 180 + p["lean"], 30)
        head = _pt(sh, 180 + p["lean"], 12)
        ctx.save()
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
        _face(ctx, head[0], head[1], 0.95, skin, expr, mouth)
        ctx.restore()
    else:
        _shadow(ctx, 0, 2, 110)
        draw_horse(ctx, kit, anim, ph, rider_unit="sword_shield")
        run = anim in ("run", "attack")
        # đầu người cưỡi lắc theo nhịp ngựa
        bob = (6 if run else 2) * abs(math.sin(TAU * ph))
        ratk = "attack" if anim == "attack" else "idle"
        lean = pose(ratk, ph, "slash")["lean"]
        sh = _pt((0, -28), 180 + lean, 30)
        head = _pt(sh, 180 + lean, 12)
        ctx.save()
        ctx.translate(-4, -70 - bob)
        _face(ctx, head[0], head[1], 1.1, skin, expr, mouth)
        ctx.restore()
    ctx.restore()
