# -*- coding: utf-8 -*-
"""NV030 - Lý Thiên Bảo (phe Vạn Xuân, năm 545–550), anh Lý Nam Đế.
Cưỡi ngựa, cầm kiếm, không khiên; giáp đỏ cũ, mũ đồng chóp (kit K06).
Khuôn mặt vẽ bằng lớp phủ riêng (mắt, lông mày, mũi, râu, khẩu hình) đặt lên
đầu do engine.rig vẽ, nên mặt luôn nằm trên mũ. Ánh sáng từ phía trên bên trái:
mảng tối đổ về phía phải và phía dưới."""
import math
from engine.rig import (UNIT_TYPES, draw_human, draw_horse, pose, _helmet,
                        _seg, _poly, _circle, _pt, hex2rgb, shade, mix)

META = {"id": "NV030", "ten": "Lý Thiên Bảo", "height": 1.0,
        "phe": "Vạn Xuân", "mau": "#943126"}

UNIT = "lord_sword"
UNIT_TYPES.setdefault(UNIT, ("saber", False, "slash"))

TAU = math.tau
INK = (0.12, 0.08, 0.06)
BROW = (0.10, 0.06, 0.04)
EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")

# khẩu hình: (nửa độ rộng, độ mở)
VIS = {"X": (2.4, 0.0), "A": (2.3, 4.0), "E": (3.0, 2.0), "I": (2.9, 1.1),
       "O": (1.7, 3.6), "U": (1.3, 2.2), "F": (2.6, 1.2)}
# độ cong khóe miệng (âm = khóe lên)
CORNER = {"smile": -1.2, "sad": 1.3, "angry": 0.4, "determined": 0.2,
          "fear": 0.5, "shout": 0.3, "neutral": 0.0}
# lông mày: (y phía sau, y phía trước) tính từ hy; lông mày dày hơn
BROWS = {"neutral": (-4.5, -4.5), "angry": (-5.4, -2.6), "determined": (-4.8, -3.8),
         "sad": (-3.0, -5.6), "shout": (-6.0, -6.0), "fear": (-6.0, -5.8),
         "smile": (-4.3, -4.8)}
EYE_RY = {"neutral": 1.6, "angry": 0.9, "determined": 1.0, "sad": 1.3,
          "shout": 2.2, "fear": 2.3, "smile": 1.0}
TILT = {"shout": -0.08, "fear": -0.05, "angry": 0.05, "sad": 0.06}
SCALE_FULL = 1.5          # phóng mặt khi vẽ toàn thân để đọc ở cỡ nhỏ


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _light(ctx, hx, hy, metal):
    """Điểm sáng trên mũ, nguồn sáng phía trên bên trái."""
    _seg(ctx, (hx - 7.5, hy - 2.5), (hx - 4.0, hy - 12.0), 1.2,
         mix(metal, (1, 1, 1), 0.5), outline=False)


def _head_form(ctx, hx, hy, skin):
    """Đầu có mảng tối đổ khối: nền tối, lớp sáng lệch về phía trên trái."""
    _circle(ctx, hx, hy, 9.5, shade(skin, 0.78))
    _circle(ctx, hx - 0.9, hy - 0.9, 8.7, skin)
    # bóng dưới cằm/cạnh phải
    ctx.arc(hx, hy, 9.5, 0.2, 1.5)
    ctx.set_line_width(1.6); _c(ctx, shade(skin, 0.6), 0.55); ctx.stroke()


def _mouth(ctx, cx, cy, vis, ex):
    w, op = VIS.get(vis, VIS["X"])
    if ex == "shout":
        op *= 1.3
    c = CORNER.get(ex, 0.0)
    if vis == "U":
        cx += 0.8
    L, R = (cx - w, cy + c), (cx + w, cy + c)
    if op < 0.3:                                    # ngậm: m, b, p
        ctx.move_to(*L)
        ctx.curve_to(cx - w * 0.3, cy + c * 0.6 + 0.3, cx + w * 0.3, cy + c * 0.6 + 0.3, *R)
        ctx.set_line_width(1.1); ctx.set_line_cap(1); _c(ctx, INK); ctx.stroke()
        return
    top = cy - op * 0.7 + c * 0.3
    bot = cy + op * 0.7 + c * 0.3
    ctx.move_to(*L)
    ctx.curve_to(cx - w * 0.5, top, cx + w * 0.5, top, *R)
    ctx.curve_to(cx + w * 0.5, bot, cx - w * 0.5, bot, *L)
    ctx.close_path()
    _c(ctx, (0.30, 0.08, 0.06)); ctx.fill_preserve()
    ctx.set_line_width(0.7); _c(ctx, INK); ctx.stroke()
    if vis == "F":                                  # răng trên cắn môi dưới: ph, v
        _poly(ctx, [(cx - w * 0.8, cy - 0.1), (cx + w * 0.8, cy - 0.1),
                    (cx + w * 0.8, cy + 0.9), (cx - w * 0.8, cy + 0.9)],
              (0.95, 0.94, 0.90), outline=False)
    elif op >= 2.0 and vis != "U":                  # răng trên khi mở rộng
        y0 = cy - op * 0.45 + c * 0.2
        _poly(ctx, [(cx - w * 0.7, y0), (cx + w * 0.7, y0),
                    (cx + w * 0.7, y0 + 1.0), (cx - w * 0.7, y0 + 1.0)],
              (0.95, 0.94, 0.90), outline=False)


def _face(ctx, hx, hy, kit, expr, mouth, anim):
    """Lớp mặt trong hệ tọa độ đầu (bán kính 9,5; mặt quay sang phải)."""
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    metal = hex2rgb(kit.get("mau_giap", "#795548"))
    ex = expr if expr in EXPRS else "neutral"
    dead = anim == "dead"
    _light(ctx, hx, hy, metal)
    # tai, mũi (mũi có mảng tối phía phải)
    _circle(ctx, hx - 2.6, hy + 0.8, 2.1, shade(skin, 0.9), lw=0.8)
    _poly(ctx, [(hx + 9.0, hy + 0.4), (hx + 10.8, hy + 3.3), (hx + 8.4, hy + 3.5)],
          shade(skin, 0.86), lw=0.6)
    _seg(ctx, (hx + 8.6, hy + 2.0), (hx + 9.6, hy + 3.2), 1.0, shade(skin, 0.6), outline=False)
    # lông mày
    bl, br = BROWS.get(ex, BROWS["neutral"])
    _seg(ctx, (hx + 1.5, hy + bl), (hx + 7.5, hy + br), 2.0, BROW, outline=False)
    # mắt
    E0, E1 = hx + 4.6, hy + 0.2
    if dead:
        _seg(ctx, (E0 - 2.0, E1), (E0 + 2.0, E1 + 0.3), 1.2, INK, outline=False)
    else:
        ry = EYE_RY.get(ex, 1.6)
        ctx.save(); ctx.translate(E0, E1); ctx.scale(1.0, ry / 1.8)
        ctx.arc(0, 0, 1.9, 0, TAU); ctx.restore()
        _c(ctx, (0.97, 0.95, 0.90)); ctx.fill_preserve()
        ctx.set_line_width(0.6); _c(ctx, INK); ctx.stroke()
        pr = 0.7 if ex == "fear" else min(1.0, ry * 0.6)
        _circle(ctx, E0 + 0.6, E1, pr, INK, outline=False)
        if ex in ("angry", "determined"):           # mi mắt xếch
            _seg(ctx, (E0 - 2.2, E1 - 1.2), (E0 + 2.2, E1 - 0.2), 1.5, INK, outline=False)
        elif ex == "sad":                           # mắt rũ
            _seg(ctx, (E0 - 2.2, E1 - 0.2), (E0 + 2.2, E1 - 1.2), 1.2, INK, outline=False)
    # ria mép, râu cằm
    _seg(ctx, (hx + 4.5, hy + 4.2), (hx + 9.2, hy + 4.4), 1.6, BROW, outline=False)
    _poly(ctx, [(hx + 1.5, hy + 7.2), (hx + 6.5, hy + 6.8), (hx + 5.5, hy + 11.2),
                (hx + 2.2, hy + 12.6), (hx - 0.5, hy + 9.5)], (0.10, 0.08, 0.07), outline=False)
    # khẩu hình tiếng Việt
    _mouth(ctx, hx + 6.0, hy + 6.2, mouth if mouth in VIS else "X", ex)


def _shadow(ctx, rx):
    ctx.save(); ctx.translate(0, 2); ctx.scale(1.0, 0.12)
    ctx.arc(0, 0, rx, 0, TAU); ctx.restore()
    _c(ctx, (0.05, 0.03, 0.02), 0.30); ctx.fill()


def _draw_full(ctx, kit, anim, ph, expr, mouth):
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
        _face(ctx, 0, 0, kit, expr, mouth, anim)
        ctx.restore()
    else:                                           # die / dead
        _shadow(ctx, 55)
        draw_human(ctx, kit, UNIT, anim, ph, beard=False)
        ctx.save()
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(pose(anim, ph, "slash")["rot"]))
        ctx.translate(0, -92); ctx.scale(SCALE_FULL, SCALE_FULL)
        _face(ctx, 0, 0, kit, expr, mouth, anim)
        ctx.restore()


def _draw_bust(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#A1371B"))
    armor = hex2rgb(kit.get("mau_giap", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    ex = expr if expr in EXPRS else "neutral"
    ctx.save()
    ctx.translate(0, 1.2 * math.sin(TAU * ph))      # nhịp thở
    # bóng tiếp xúc dưới bán thân
    _poly(ctx, [(-70, 70), (70, 70), (76, 80), (-76, 80)], (0.05, 0.03, 0.02), outline=False)
    ctx.save(); ctx.set_source_rgba(0.05, 0.03, 0.02, 0.0); ctx.restore()
    # thân áo đỏ và giáp vảy
    _poly(ctx, [(-58, 2), (58, 2), (66, 70), (-66, 70)], cloth, lw=2.5)
    _poly(ctx, [(22, 2), (58, 2), (66, 70), (34, 70)], shade(cloth, 0.7), outline=False)
    _poly(ctx, [(-30, -4), (30, -4), (36, 70), (-36, 70)], armor, lw=2)
    for y in (14, 30, 46):
        _seg(ctx, (-33, y), (33, y), 1.0, shade(armor, 0.7), outline=False)
    _poly(ctx, [(20, 0), (30, -4), (36, 70), (22, 70)], shade(armor, 0.65), outline=False)
    _seg(ctx, (-28, -4), (28, -4), 3, trim, outline=False)
    _seg(ctx, (-44, -2), (-30, 8), 3, mix(armor, (1, 1, 1), 0.45), outline=False)
    _circle(ctx, -52, 4, 15, armor, lw=2)           # vai giáp
    _circle(ctx, 52, 4, 15, shade(armor, 0.7), lw=2)
    _circle(ctx, -54, 0, 6, mix(armor, (1, 1, 1), 0.35), outline=False)
    # cổ và bóng dưới cằm
    _poly(ctx, [(-15, -14), (15, -14), (17, -2), (-17, -2)], shade(skin, 0.8), lw=1.5)
    # đầu: phóng to x2 có mảng tối khối
    ctx.save()
    ctx.translate(0, -36)
    ctx.rotate(TILT.get(ex, 0.0))
    ctx.scale(2.0, 2.0)
    _head_form(ctx, 0, 0, skin)
    _helmet(ctx, kit.get("mu", "conical_bronze"), 0, 0, kit)
    _face(ctx, 0, 0, kit, ex, mouth, anim)
    ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Lý Thiên Bảo. Xem mô tả trong docstring đầu module."""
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
