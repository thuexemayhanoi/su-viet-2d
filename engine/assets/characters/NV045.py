# -*- coding: utf-8 -*-
"""NV045 – Khúc Hạo, Tiết độ sứ (905–930), nhà cải cách, cầm sổ hộ tịch và bút.
Vẽ cutout 2D bằng cairo. Nguồn sáng từ trái (buổi sáng), mặt phải đổ bóng.
Gốc view="full": điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
Gốc view="bust": giữa ngực, đầu cao khoảng 60 đơn vị."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV045", "ten": "Khúc Hạo", "height": 1.0}

TAU = math.tau
PURPLE = hex2rgb("#76448A")          # màu nhân vật: dải lưng, tua, bìa sổ
SKIN_DEF = (0.78, 0.56, 0.36)
HAIR = (0.10, 0.08, 0.07)
BEARD = (0.22, 0.20, 0.19)
GREY = (0.52, 0.50, 0.48)
MOUTH_IN = (0.24, 0.07, 0.06)
TEETH = (0.96, 0.94, 0.88)
PAPER = (0.93, 0.90, 0.80)
WOOD = (0.45, 0.30, 0.15)
INK = (0.05, 0.04, 0.04)

# khẩu hình: (nửa rộng, nửa mở). X = ngậm (m, b, p)
VIS = {"X": (3.6, 0.0), "A": (3.4, 4.2), "E": (4.6, 2.4), "I": (5.2, 1.0),
       "O": (2.8, 3.2), "U": (2.2, 2.2), "F": (4.0, 1.4)}
# độ cong khóe miệng theo biểu cảm (dương = cười)
CORNER = {"neutral": 0.0, "smile": 1.6, "sad": -1.6, "angry": -0.6,
          "determined": -0.3, "shout": 0.0, "fear": 0.4}
MOUTH_X, MOUTH_Y = 5.6, 7.0           # vị trí miệng trong hệ mặt (đầu bán kính 10)


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=0.6):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _rgba(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _mouth_path(ctx, mouth, expr):
    """Dựng đường viền miệng mở; trả về True nếu là miệng mở."""
    w, h = VIS.get(mouth, VIS["X"])
    c = CORNER.get(expr, 0.0)
    if expr == "shout":
        h = h * 1.5 + 1.5
    L = (MOUTH_X - w, MOUTH_Y - c * 0.6)
    R = (MOUTH_X + w, MOUTH_Y - c * 0.6)
    if h < 0.1:                                    # ngậm: chỉ một đường môi
        ctx.move_to(*L)
        ctx.curve_to(MOUTH_X - w * 0.4, MOUTH_Y + 0.3, MOUTH_X + w * 0.4, MOUTH_Y + 0.3, *R)
        return False
    ctx.move_to(*L)
    ctx.curve_to(MOUTH_X - w * 0.4, MOUTH_Y - h - 0.7, MOUTH_X + w * 0.4, MOUTH_Y - h - 0.7, *R)
    ctx.curve_to(MOUTH_X + w * 0.4, MOUTH_Y + h + 0.9, MOUTH_X - w * 0.4, MOUTH_Y + h + 0.9, *L)
    ctx.close_path()
    return True


def _mouth(ctx, mouth, expr):
    w, h = VIS.get(mouth, VIS["X"])
    if expr == "shout":
        h = h * 1.5 + 1.5
    opened = _mouth_path(ctx, mouth, expr)
    if not opened:
        ctx.set_line_width(1.0)
        _rgba(ctx, OUTLINE)
        ctx.stroke()
        return
    # răng trên (A, E, I, F, và khi hét) – cắt theo hình miệng
    if h >= 1.0 and mouth in ("A", "E", "F", "I", "O") or expr == "shout":
        ctx.save()
        ctx.clip()
        ctx.rectangle(MOUTH_X - 6, MOUTH_Y - h - 1.5, 12, 2.0 + min(h, 2.0) * 0.6)
        _rgba(ctx, TEETH)
        ctx.fill()
        ctx.restore()
        _mouth_path(ctx, mouth, expr)
    _rgba(ctx, MOUTH_IN)
    ctx.fill_preserve()
    ctx.set_line_width(0.5)
    _rgba(ctx, OUTLINE)
    ctx.stroke()


def _hat(ctx, kit):
    """Nón đồng (conical_bronze) và tua tím, tọa độ đầu."""
    metal = mix(hex2rgb(kit.get("mau_giap", "#5D4037")), (0.8, 0.6, 0.2), 0.45)
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    _poly(ctx, [(-14, -5), (14, -5), (3, -27)], metal, lw=1.4)
    _poly(ctx, [(-15.5, -6.5), (15.5, -6.5), (15.5, -4), (-15.5, -4)], shade(metal, 0.85), lw=1.2)
    _seg(ctx, (-8, -9.5), (8, -9.5), 1.4, trim, outline=False)
    _seg(ctx, (3, -26), (9, -20), 1.8, PURPLE, outline=False)


def _head(ctx, kit, expr, mouth, skin):
    """Đầu tâm (0,0), bán kính 10, mặt hướng phải. Dùng chung cho full và bust."""
    ex = expr if expr in CORNER else "neutral"
    # tóc búi phía sau
    _circle(ctx, -7.5, -2.5, 4.6, HAIR, outline=False)
    # đầu, bóng phải (ánh sáng từ trái)
    _circle(ctx, 0, 0, 10, shade(skin, 0.80), lw=1.5)
    _circle(ctx, -0.9, 0, 8.9, skin, outline=False)
    _ell(ctx, -2.6, 0.6, 2.0, 2.4, shade(skin, 0.88), outline=True, lw=0.7)   # tai
    # lông mày: đuôi trong (gần sống mũi) hạ xuống khi giận
    drop = {"angry": 1.8, "determined": 0.6, "sad": -1.6, "fear": -1.4, "shout": -1.0}.get(ex, 0.0)
    thick = 1.6 if ex in ("angry", "determined") else 0.95
    by = -4.6
    _seg(ctx, (1.4, by - (0.8 if ex == "fear" else 0.0)), (7.0, by + drop), thick, HAIR, outline=False)
    # mắt
    ex_x, ey = 5.0, -1.6
    if ex == "fear":
        _ell(ctx, ex_x, ey, 1.9, 2.0, (0.98, 0.97, 0.94), outline=True, lw=0.4)
        _ell(ctx, ex_x + 0.3, ey + 0.1, 0.9, 0.9, HAIR)
    elif ex in ("angry", "determined"):
        _ell(ctx, ex_x, ey + 0.1, 1.3, 0.55, HAIR)
    elif ex == "smile":
        _ell(ctx, ex_x, ey, 1.1, 0.5, HAIR)
    else:
        _ell(ctx, ex_x, ey, 0.95, 0.95, HAIR)
    # sống mũi
    _seg(ctx, (7.6, -1.2), (8.4, 2.6), 1.0, shade(skin, 0.72), outline=False)
    _seg(ctx, (8.4, 2.6), (6.8, 3.0), 0.9, shade(skin, 0.66), outline=False)
    # râu trung niên: ria mép và chòm cằm
    _seg(ctx, (3.6, 4.4), (7.8, 4.2), 1.5, BEARD, outline=False)
    _poly(ctx, [(4.5, 5.6), (7.5, 5.0), (5.0, 11.0), (0.0, 13.5), (-4.5, 9.5), (-5.5, 4.0)],
          BEARD, outline=False)
    _seg(ctx, (2.2, 9.0), (3.2, 12.0), 0.7, GREY, outline=False)
    # khẩu hình
    _mouth(ctx, mouth, ex)
    _hat(ctx, kit)


def _horse(ctx, kit, anim, ph, alpha=1.0):
    coat = (0.55, 0.40, 0.26)
    dark = shade(coat, 0.72)
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = ((5 if run else 1.8) * abs(s)) if anim != "idle" else 0.6 * s
    amp = 34 if run else (18 if anim == "walk" else 3)

    def legs(xs, col, offs):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -70 - bob)
            k = _pt(top, a, 36)
            f = _pt(k, a - (30 if a > 0 else 5), 34)
            _seg(ctx, top, k, 9, col)
            _seg(ctx, k, f, 6, col)

    ctx.push_group()
    legs((-48, 40), dark, (0.5, 0.0))
    ctx.move_to(-70, -92 - bob)                       # đuôi
    ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7)
    _rgba(ctx, (0.10, 0.07, 0.05))
    ctx.stroke()
    ctx.save()                                        # thân, bóng dưới
    ctx.translate(-5, -88 - bob)
    ctx.scale(1.0, 0.45)
    ctx.arc(0, 0, 68, 0, TAU)
    ctx.restore()
    _rgba(ctx, coat)
    ctx.fill_preserve()
    ctx.set_line_width(2)
    _rgba(ctx, OUTLINE)
    ctx.stroke()
    _poly(ctx, [(-60, -84 - bob), (30, -84 - bob), (20, -60 - bob), (-50, -62 - bob)], dark, outline=False)
    nod = 4 * s if run else 0
    _poly(ctx, [(40, -100 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], coat)
    _poly(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)], coat)
    _circle(ctx, 74, -136 - bob + nod, 1.8, INK, outline=False)
    legs((-38, 50), coat, (0.0, 0.5))
    # yên và tấm phủ (màu cờ Ngô)
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)],
          hex2rgb(kit.get("mau_co", "#0D47A1")), lw=1.2)
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, hex2rgb(kit.get("mau_vien", "#FFCA28")), outline=False)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)


def _rider(ctx, kit, anim, ph, expr, mouth, skin, cloth, trim, b):
    """Khúc Hạo cưỡi ngựa, gốc = hông (lúc ngồi)."""
    s = math.sin(TAU * ph)
    lean = {"attack": 8, "run": 10, "walk": 3, "die": -20}.get(anim, 2)
    l = math.radians(lean)
    u = (math.sin(l), -math.cos(l))       # hướng lên thân
    n = (math.cos(l), math.sin(l))        # hướng trước thân
    hip = (0.0, 0.0)
    sc = (hip[0] + 40 * u[0], hip[1] + 40 * u[1])
    hc = (sc[0] + 12 * u[0], sc[1] + 12 * u[1])
    # chân (ngồi trên yên, gối ra phía trước)
    for col, sw in ((shade(cloth, 0.6), -1), (shade(cloth, 0.5), 1)):
        knee = (20 + 2.5 * s * sw, 16)
        foot = (knee[0] + 7, knee[1] + 16)
        _seg(ctx, (2, 2), knee, 9, col)
        _seg(ctx, knee, foot, 8, col)
        _poly(ctx, [(foot[0] - 3, foot[1] - 2), (foot[0] + 8, foot[1] - 1), (foot[0] + 8, foot[1] + 3),
                    (foot[0] - 3, foot[1] + 3)], INK, lw=0.8)
    # thân áo (bóng phải)
    torso = [(hip[0] - 9 * n[0], hip[1] - 9 * n[1]), (hip[0] + 9 * n[0], hip[1] + 9 * n[1]),
             (sc[0] + 10 * n[0], sc[1] + 10 * n[1]), (sc[0] - 10 * n[0], sc[1] - 10 * n[1])]
    _poly(ctx, torso, cloth)
    _poly(ctx, [mix(torso[0], torso[1], 0.5), torso[1], torso[2], mix(torso[2], torso[3], 0.5)],
          shade(cloth, 0.78), outline=False)
    # dải lưng tím và cổ áo
    _seg(ctx, (sc[0] - 10 * n[0], sc[1] - 10 * n[1]), (hip[0] + 9 * n[0], hip[1] + 9 * n[1]), 3.2,
         PURPLE, outline=False)
    _seg(ctx, (sc[0] - 4 * n[0], sc[1] - 4 * n[1]), (sc[0] + 4 * n[0], sc[1] + 4 * n[1]), 1.6, trim, outline=False)
    # cánh tay và bút
    sh = (sc[0] + 6 * n[0], sc[1] + 6 * n[1])
    if anim == "attack":
        el = (sh[0] + 14, sh[1] - 4)
        hd = (el[0] + 20, el[1] - 14)
        dirv = (0.80, -0.60)
    else:
        el = (sh[0] + 12, sh[1] + 14)
        hd = (el[0] + 14, el[1] + 4 + 2 * s)
        dirv = (0.60, -0.30)
    _seg(ctx, sh, el, 6.5, cloth)
    _seg(ctx, el, hd, 5.5, cloth)
    # bút lông (vũ khí): thân gỗ, đầu mực đen
    tip = (hd[0] + dirv[0] * 26, hd[1] + dirv[1] * 26)
    _seg(ctx, (hd[0] - dirv[0] * 6, hd[1] - dirv[1] * 6), tip, 2.2, WOOD)
    _ell(ctx, tip[0], tip[1], 1.6, 1.6, INK)
    _circle(ctx, hd[0], hd[1], 2.8, skin, lw=0.8)
    # đầu
    ctx.save()
    ctx.translate(hc[0], hc[1])
    _head(ctx, kit, expr, mouth, skin)
    ctx.restore()


def _bust(ctx, kit, expr, mouth, skin, cloth, trim):
    """Cận cảnh nửa người, gốc giữa ngực, đầu scale 1.6 tại (0,-36)."""
    _poly(ctx, [(-44, -14), (44, -14), (52, 60), (-52, 60)], cloth)
    _poly(ctx, [(0, -14), (44, -14), (52, 60), (0, 60)], shade(cloth, 0.78), outline=False)
    _poly(ctx, [(-14, -14), (14, -14), (0, 8)], trim, lw=1.2)
    _seg(ctx, (-44, 12), (44, 12), 5, PURPLE, outline=False)
    _poly(ctx, [(-7, -20), (7, -20), (8, -10), (-8, -10)], shade(skin, 0.85), outline=False)
    # sổ hộ tịch (bìa tím, trang giấy) trước ngực, tay phải cầm
    _poly(ctx, [(24, 4), (56, 2), (58, 32), (26, 34)], PAPER, lw=1.4)
    _seg(ctx, (24, 4), (56, 2), 4, PURPLE, outline=False)
    for i in range(4):
        y = 12 + i * 5
        _seg(ctx, (30, y), (52 - (i % 2) * 6, y - 0.6), 1.0, GREY, outline=False)
    _seg(ctx, (26, 9), (30, 34), 1.6, shade(PURPLE, 0.75), outline=False)
    _seg(ctx, (28, -6), (40, 14), 15, cloth)
    _circle(ctx, 40, 16, 5, skin, lw=1.0)
    ctx.save()
    ctx.translate(0, -36)
    ctx.scale(1.6, 1.6)
    _head(ctx, kit, expr, mouth, skin)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    kit = kit or {}
    skin = hex2rgb(kit.get("mau_da", "#C68E5A")) if kit.get("mau_da") else SKIN_DEF
    cloth = hex2rgb(kit.get("mau_ao", "#1565C0"))
    trim = hex2rgb(kit.get("mau_vien", "#FFCA28"))
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth, skin, cloth, trim)
        ctx.restore()
        return
    # ---- toàn thân ----
    moving = anim in ("walk", "run", "attack")
    s = math.sin(TAU * ph)
    b = (2.2 * abs(s)) if moving else 0.8 * s
    rot, alpha, horse = 0.0, 1.0, True
    if anim == "die":
        rot = -90 * min(1.0, ph * 1.4)
        alpha = max(0.0, 1.0 - ph * 1.6)
    elif anim == "dead":
        rot, horse = -90, False
    # bóng dưới chân lệch phải (nguồn sáng trái)
    ctx.save()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.translate(6, 1)
    ctx.scale(100, 8)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.fill()
    ctx.save()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.translate(6, 1)
    ctx.scale(100, 8)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.fill()
    ctx.restore()
    if horse:
        _horse(ctx, kit, anim, ph, alpha)
    ctx.save()
    if anim == "dead":
        ctx.translate(-30, -14)
    else:
        ctx.translate(-4, -112 - b)
    if rot:
        ctx.rotate(math.radians(rot))
    _rider(ctx, kit, anim, ph, expr, mouth, skin, cloth, trim, b)
    ctx.restore()
    ctx.restore()
