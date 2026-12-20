# -*- coding: utf-8 -*-
"""NV030 - Lý Thiên Bảo (phe Vạn Xuân, năm 545–550), anh Lý Nam Đế.
Cưỡi ngựa, cầm kiếm, không khiên; giáp đỏ cũ, mũ đồng chóp (kit K06).
Đầu vẽ lại trọn vẹn (tóc, đầu, mặt, mũ) cùng tỉ lệ. Ánh sáng từ trên-trái:
mảng tối đổ về phải và xuống dưới."""
import math
from engine.rig import (UNIT_TYPES, draw_human, draw_horse, pose,
                        _seg, _poly, _circle, _pt, hex2rgb, shade, mix)

META = {"id": "NV030", "ten": "Lý Thiên Bảo", "height": 1.0,
        "phe": "Vạn Xuân", "mau": "#943126"}

UNIT = "lord_sword"
UNIT_TYPES.setdefault(UNIT, ("saber", False, "slash"))

TAU = math.tau
INK = (0.12, 0.08, 0.06)
BROW = (0.10, 0.06, 0.04)
EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")

VIS = {"X": (2.4, 0.0), "A": (2.4, 5.0), "E": (3.2, 2.2), "I": (3.2, 1.0),
       "O": (1.9, 4.4), "U": (1.3, 2.8), "F": (2.6, 1.2)}
CORNER = {"smile": -1.3, "sad": 1.4, "angry": 0.4, "determined": 0.2,
          "fear": 0.5, "shout": 0.3, "neutral": 0.0}
BROWS = {"neutral": (-4.6, -4.6), "angry": (-5.6, -2.8), "determined": (-5.0, -3.9),
         "sad": (-3.0, -5.8), "shout": (-6.0, -6.0), "fear": (-6.0, -5.8),
         "smile": (-4.4, -4.9)}
EYE_RY = {"neutral": 1.8, "angry": 1.0, "determined": 1.1, "sad": 1.4,
          "shout": 2.4, "fear": 2.5, "smile": 1.0}
TILT = {"shout": -0.08, "fear": -0.05, "angry": 0.05, "sad": 0.06}
SCALE_FULL = 1.5


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _hair(ctx, hx, hy):
    _circle(ctx, hx - 8.5, hy + 1.5, 4.6, (0.10, 0.07, 0.06), lw=1.2)
    _circle(ctx, hx - 9.5, hy + 0.5, 1.4, (0.30, 0.24, 0.20), outline=False)


def _head_form(ctx, hx, hy, skin):
    ctx.save()
    ctx.arc(hx, hy, 9.5, 0, TAU); ctx.clip()
    _c(ctx, shade(skin, 0.74)); ctx.paint()
    ctx.arc(hx - 1.6, hy - 1.2, 9.0, 0, TAU)
    _c(ctx, skin); ctx.fill()
    ctx.arc(hx - 3.2, hy - 3.0, 4.0, 0, TAU)
    _c(ctx, mix(skin, (1, 1, 1), 0.18), 0.55); ctx.fill()
    ctx.restore()
    ctx.arc(hx, hy, 9.5, 0, TAU)
    ctx.set_line_width(1.8); _c(ctx, INK); ctx.stroke()


def _cap(ctx, hx, hy, kit):
    metal = hex2rgb(kit.get("mau_giap", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    bronze = mix(metal, (0.8, 0.6, 0.2), 0.5)
    yb = hy - 7.5
    _poly(ctx, [(hx - 14, yb), (hx + 14, yb), (hx + 1, hy - 26)], bronze, lw=1.8)
    _poly(ctx, [(hx - 13, yb - 0.5), (hx - 2, yb - 0.5), (hx - 0.5, hy - 24)],
          mix(bronze, (1, 1, 1), 0.28), outline=False)
    _poly(ctx, [(hx + 5, yb - 0.5), (hx + 14, yb), (hx + 1, hy - 26)],
          shade(bronze, 0.68), outline=False)
    _seg(ctx, (hx - 8, yb - 4), (hx - 3, hy - 21), 1.0, mix(bronze, (1, 1, 1), 0.6), outline=False)
    _seg(ctx, (hx - 14.5, yb), (hx + 14.5, yb), 2.6, trim)
    _seg(ctx, (hx - 13, yb - 0.8), (hx - 2, yb - 0.8), 0.9, mix(trim, (1, 1, 1), 0.5), outline=False)
    _circle(ctx, hx + 1, hy - 26.5, 1.5, trim, lw=0.8)


def _mouth(ctx, cx, cy, vis, ex):
    w, op = VIS.get(vis, VIS["X"])
    if ex == "shout" and op > 0:
        op *= 1.3
    c = CORNER.get(ex, 0.0)
    if vis == "U":
        cx += 0.8
    L, R = (cx - w, cy + c), (cx + w, cy + c)
    if op < 0.3:
        ctx.move_to(*L)
        ctx.curve_to(cx - w * 0.3, cy + c * 0.6 + 0.4, cx + w * 0.3, cy + c * 0.6 + 0.4, *R)
        ctx.set_line_width(1.2); ctx.set_line_cap(1); _c(ctx, INK); ctx.stroke()
        return
    top = cy - op * 0.7 + c * 0.3
    bot = cy + op * 0.7 + c * 0.3
    ctx.move_to(*L)
    ctx.curve_to(cx - w * 0.5, top, cx + w * 0.5, top, *R)
    ctx.curve_to(cx + w * 0.5, bot, cx - w * 0.5, bot, *L)
    ctx.close_path()
    _c(ctx, (0.32, 0.07, 0.06)); ctx.fill_preserve()
    ctx.set_line_width(0.8); _c(ctx, INK); ctx.stroke()
    if vis == "F":
        _poly(ctx, [(cx - w * 0.8, cy - 0.1), (cx + w * 0.8, cy - 0.1),
                    (cx + w * 0.8, cy + 0.9), (cx - w * 0.8, cy + 0.9)],
              (0.95, 0.94, 0.90), outline=False)
    elif op >= 2.0 and vis not in ("U", "O"):
        y0 = cy - op * 0.45 + c * 0.2
        _poly(ctx, [(cx - w * 0.7, y0), (cx + w * 0.7, y0),
                    (cx + w * 0.7, y0 + 1.0), (cx - w * 0.7, y0 + 1.0)],
              (0.95, 0.94, 0.90), outline=False)
    if vis in ("A", "O") or ex == "shout":
        _circle(ctx, cx, cy + op * 0.35, max(0.6, w * 0.4), (0.62, 0.20, 0.18), outline=False)


def _face(ctx, hx, hy, kit, ex, mouth, anim):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    dead = anim in ("dead", "die")
    _circle(ctx, hx - 2.6, hy + 0.8, 2.2, shade(skin, 0.88), lw=0.9)
    _poly(ctx, [(hx + 8.8, hy + 0.2), (hx + 11.0, hy + 3.4), (hx + 8.2, hy + 3.7)],
          shade(skin, 0.9), lw=0.7)
    _seg(ctx, (hx + 8.6, hy + 2.0), (hx + 9.8, hy + 3.4), 1.0, shade(skin, 0.6), outline=False)
    bl, br = BROWS.get(ex, BROWS["neutral"])
    _seg(ctx, (hx + 1.2, hy + bl), (hx + 7.8, hy + br), 2.4, BROW, outline=False)
    E0, E1 = hx + 4.6, hy + 0.3
    if dead:
        _seg(ctx, (E0 - 2.0, E1), (E0 + 2.0, E1 + 0.3), 1.3, INK, outline=False)
    else:
        ry = EYE_RY.get(ex, 1.8)
        ctx.save(); ctx.translate(E0, E1); ctx.scale(1.0, ry / 1.9)
        ctx.arc(0, 0, 2.1, 0, TAU); ctx.restore()
        _c(ctx, (0.98, 0.96, 0.91)); ctx.fill_preserve()
        ctx.set_line_width(0.7); _c(ctx, INK); ctx.stroke()
        pr = 0.8 if ex == "fear" else min(1.2, ry * 0.65)
        _circle(ctx, E0 + 0.7, E1, pr, INK, outline=False)
        _circle(ctx, E0 + 0.3, E1 - 0.4, 0.35, (1, 1, 1), outline=False)
        if ex in ("angry", "determined"):
            _seg(ctx, (E0 - 2.4, E1 - 1.4), (E0 + 2.4, E1 - 0.3), 1.6, INK, outline=False)
        elif ex == "sad":
            _seg(ctx, (E0 - 2.4, E1 - 0.3), (E0 + 2.4, E1 - 1.4), 1.3, INK, outline=False)
        elif ex == "smile":
            _seg(ctx, (E0 - 2.2, E1 + 0.9), (E0 + 2.2, E1 + 0.9), 0.8, shade(skin, 0.6), outline=False)
    _seg(ctx, (hx + 4.0, hy + 4.2), (hx + 9.2, hy + 4.5), 1.7, BROW, outline=False)
    _poly(ctx, [(hx + 1.8, hy + 7.4), (hx + 5.0, hy + 7.9), (hx + 4.6, hy + 11.0),
                (hx + 2.6, hy + 12.4), (hx + 0.2, hy + 9.6)], (0.10, 0.08, 0.07), outline=False)
    _mouth(ctx, hx + 6.0, hy + 6.2, mouth if mouth in VIS else "X", ex)


def _head(ctx, kit, ex, mouth, anim):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    _hair(ctx, 0, 0)
    _head_form(ctx, 0, 0, skin)
    _face(ctx, 0, 0, kit, ex, mouth, anim)
    _cap(ctx, 0, 0, kit)


def _shadow(ctx, rx):
    ctx.save(); ctx.translate(0, 2); ctx.scale(1.0, 0.12)
    ctx.arc(0, 0, rx, 0, TAU); ctx.restore()
    _c(ctx, (0.05, 0.03, 0.02), 0.30); ctx.fill()


def _draw_full(ctx, kit, anim, ph, expr, mouth):
    ex = expr if expr in EXPRS else "neutral"
    if anim in ("idle", "walk", "run", "attack"):
        _shadow(ctx, 110)
        h_anim = {"idle": "walk", "walk": "walk", "run": "run", "attack": "attack"}[anim]
        h_ph = 0.0 if anim == "idle" else ph
        draw_horse(ctx, kit, h_anim, h_ph, rider_unit=UNIT)
        lean = pose("attack" if h_anim == "attack" else "idle", h_ph, "slash")["lean"]
        run = h_anim in ("run", "attack")
        bob = (6 if run else 2) * abs(math.sin(TAU * h_ph))
        hd = _pt(_pt((0, -28), 180 + lean, 30), 180 + lean, 12)
        cx, cy = -4 + hd[0], -70 - bob + hd[1]
        ctx.save()
        ctx.translate(cx, cy); ctx.scale(SCALE_FULL, SCALE_FULL)
        _head(ctx, kit, ex, mouth, anim)
        ctx.restore()
    else:
        _shadow(ctx, 55)
        draw_human(ctx, kit, UNIT, anim, ph, beard=False)
        p = pose(anim, ph, "slash")
        ctx.save()
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
        hip = (0, -50 - p["bob"])
        sh = _pt(hip, 180 + p["lean"], 30)
        hd = _pt(sh, 180 + p["lean"], 12)
        ctx.translate(hd[0], hd[1]); ctx.scale(SCALE_FULL, SCALE_FULL)
        _head(ctx, kit, "sad" if ex == "neutral" else ex, "X", anim)
        ctx.restore()


def _body_path(ctx):
    """Thân áo: vai xuôi, hẹp, không có góc vuông."""
    ctx.new_path()
    ctx.move_to(-15, 4)
    ctx.curve_to(-34, 8, -50, 16, -53, 36)
    ctx.line_to(-52, 72)
    ctx.line_to(52, 72)
    ctx.line_to(53, 36)
    ctx.curve_to(50, 16, 34, 8, 15, 4)
    ctx.close_path()


def _pauldron(ctx, s, armor, trim, dark):
    """Vai giáp dạng mảnh cong ôm vai (s=-1 trái, +1 phải)."""
    ctx.new_path()
    ctx.move_to(s * 16, 5)
    ctx.curve_to(s * 40, 6, s * 56, 18, s * 55, 42)
    ctx.line_to(s * 41, 44)
    ctx.curve_to(s * 42, 28, s * 32, 18, s * 14, 16)
    ctx.close_path()
    _c(ctx, shade(armor, 0.68) if dark else armor); ctx.fill_preserve()
    ctx.set_line_width(2); _c(ctx, INK); ctx.stroke()
    for t in (0.4, 0.7):                            # các lớp mảnh giáp
        a = (s * (16 + 38 * t), 6 + 14 * t)
        b = (s * (14 + 27 * t), 16 + 28 * t)
        _seg(ctx, a, b, 1.0, shade(armor, 0.55), outline=False)
    _seg(ctx, (s * 52, 40), (s * 43, 42), 2.4, trim, outline=False)
    if not dark:
        _seg(ctx, (-24, 8), (-42, 14), 2.0, mix(armor, (1, 1, 1), 0.45), outline=False)


def _draw_bust(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#A1371B"))
    armor = hex2rgb(kit.get("mau_giap", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    ex = expr if expr in EXPRS else "neutral"
    ctx.save()
    ctx.translate(0, 1.2 * math.sin(TAU * ph))
    _poly(ctx, [(-56, 72), (56, 72), (60, 78), (-60, 78)], (0.05, 0.03, 0.02), outline=False)
    # thân áo + mảng tối bên phải
    _body_path(ctx)
    _c(ctx, cloth); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    _poly(ctx, [(18, 0), (60, 0), (60, 80), (30, 80)], shade(cloth, 0.68), outline=False)
    ctx.restore()
    _body_path(ctx)
    ctx.set_line_width(2.5); _c(ctx, INK); ctx.stroke()
    # giáp ngực hình chữ V, thu hẹp dần xuống bụng
    chest = [(-24, 8), (24, 8), (20, 72), (-20, 72)]
    _poly(ctx, chest, armor, lw=2)
    _poly(ctx, [(10, 8), (24, 8), (20, 72), (12, 72)], shade(armor, 0.66), outline=False)
    for y in (22, 36, 50, 64):
        _seg(ctx, (-22 + (y - 8) * 0.06, y), (22 - (y - 8) * 0.06, y), 1.0, shade(armor, 0.65), outline=False)
    _seg(ctx, (0, 14), (0, 72), 1.0, shade(armor, 0.6), outline=False)
    _seg(ctx, (-18, 66), (18, 66), 3, trim, outline=False)
    # cổ, có bóng dưới cằm
    _poly(ctx, [(-10, -12), (10, -12), (13, 8), (-13, 8)], shade(skin, 0.86), lw=1.6)
    _poly(ctx, [(0, -12), (10, -12), (13, 8), (2, 8)], shade(skin, 0.62), outline=False)
    _poly(ctx, [(-10, -12), (10, -12), (10, -5), (-10, -3)], shade(skin, 0.5), outline=False)
    # cổ áo viền vàng
    ctx.move_to(-17, 4); ctx.line_to(0, 22); ctx.line_to(17, 4)
    ctx.set_line_width(4.5); _c(ctx, INK); ctx.stroke_preserve()
    ctx.set_line_width(2.8); _c(ctx, trim); ctx.stroke()
    _pauldron(ctx, -1, armor, trim, False)
    _pauldron(ctx, 1, armor, trim, True)
    # đầu to, nhìn nghiêng phải
    ctx.save()
    ctx.translate(3, -38)
    ctx.rotate(TILT.get(ex, 0.0))
    ctx.scale(2.6, 2.6)
    _head(ctx, kit, ex, mouth, anim)
    ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Lý Thiên Bảo: view 'full' (cưỡi ngựa) hoặc 'bust' (nửa thân)."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()
    try:
        if view == "bust":
            _draw_bust(ctx, kit, anim, ph, expr, mouth)
        else:
            _draw_full(ctx, kit, anim, ph, expr, mouth)
    finally:
        ctx.restore()
