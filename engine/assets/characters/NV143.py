# -*- coding: utf-8 -*-
"""NV143 – Nguyễn Xí (tướng Lam Sơn, năm 1426): cutout 2D bằng cairo.

Cưỡi ngựa, cầm đao, mũ đồng (vòm + vành + tua ACCENT), áo lục đậm.
Mặt vẽ riêng: mắt, lông mày, mũi, miệng, khẩu hình tiếng Việt theo viseme."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, draw_horse, pose

META = {"id": "NV143", "ten": "Nguyễn Xí", "height": 1.0}

TAU = math.tau
INK = (0.12, 0.07, 0.04)
BONE = (0.95, 0.93, 0.88)
TEETH = (0.96, 0.95, 0.91)
ACCENT = hex2rgb("#1D8348")          # màu nhận diện NV143: dải cờ/tua mũ/khăn đai
FULL_HEAD_SCALE = 1.5                # phóng đầu cưỡi ngựa để đọc được mặt

# viseme: (rộng, độ mở, độ cong khoé môi (+ = xuống), dạng tròn)
VIS = {
    "X": (3.0, 0.0, 0.0, False),    # m, b, p – ngậm môi
    "A": (3.4, 4.0, 0.0, False),    # a, ă, â
    "E": (4.2, 2.2, 0.3, False),    # e, ê
    "I": (4.8, 0.8, -0.4, False),   # i, y – môi kéo ngang
    "O": (2.4, 3.2, 0.0, True),     # o, ô, ơ
    "U": (1.7, 1.9, 0.0, True),     # u, ư – môi chu ra
    "F": (3.6, 0.9, 0.0, False),    # ph, v – răng chạm môi dưới
}

# lông mày: (dy đầu trong, dy đầu ngoài, độ dày) theo biểu cảm
BROW = {
    "neutral": (0.0, 0.0, 1.0), "angry": (-0.5, 1.4, 1.5), "determined": (0.0, 0.2, 1.6),
    "sad": (0.3, -1.4, 1.0), "shout": (-1.0, -1.0, 1.5), "smile": (0.2, -0.4, 1.0),
    "fear": (-1.4, -1.4, 1.0),
}
EYE_H = {"neutral": 1.5, "angry": 1.0, "determined": 1.1, "sad": 1.1,
         "shout": 1.9, "smile": 0.9, "fear": 2.2}

# Hệ tọa độ đầu: mặt tâm (0,0) bán kính 10. Vành mũ ở y=-3.4, mắt ở y=0.6,
# lông mày ở y=-1.8 => nằm dưới vành, không bị che.
EYE_Y = 0.6
BROW_Y = -1.8
BRIM_Y = -3.4


def _ln(ctx, p, q, w, rgb=INK):
    _seg(ctx, p, q, w, rgb, outline=False)


def _eye(ctx, x, y, expr):
    h = EYE_H.get(expr, 1.5)
    ctx.save(); ctx.translate(x, y); ctx.scale(1.2, h / 1.2)
    ctx.arc(0, 0, 1.2, 0, TAU); ctx.restore()
    ctx.set_source_rgba(*BONE, 1.0); ctx.fill()
    _circle(ctx, x + 0.4, y + 0.1, 0.75, INK, outline=False)
    lid = 0.5 if expr != "sad" else -0.1           # mí trên sụp khi buồn
    _ln(ctx, (x - 1.5, y - 0.4 + (0.8 if expr == "sad" else 0)), (x + 1.4, y - lid), 0.8)


def _brow(ctx, x, expr):
    dback, dfront, th = BROW.get(expr, BROW["neutral"])
    _ln(ctx, (x - 2.0, BROW_Y + dback), (x + 1.8, BROW_Y + dfront), th)


def _mouth(ctx, mx, my, mouth, expr, skin):
    w, h, cor, rnd = VIS.get(mouth, VIS["X"])
    if expr == "smile":
        w += 0.8; cor -= 1.0
    elif expr == "sad":
        cor += 1.0
    elif expr == "angry":
        w -= 0.6; cor += 0.5
    elif expr == "shout":
        h += 2.0
    elif expr == "fear":
        h += 1.2; w -= 0.4
    elif expr == "determined":
        cor += 0.3
    if rnd:                                          # môi tròn (o, u)
        dx = 0.9 if mouth == "U" else 0.0
        ctx.save(); ctx.translate(mx + dx, my); ctx.scale(w / 2, max(h, 1.0) / 2)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        ctx.set_source_rgba(0.36, 0.12, 0.10, 1.0); ctx.fill()
        return
    L = (mx - w / 2, my + cor)
    R = (mx + w / 2, my + cor)
    if h < 0.5:                                      # khép môi (m, b, p)
        _ln(ctx, L, R, 1.5 if mouth == "X" else 1.1)
        if mouth == "X":
            _ln(ctx, (mx - 0.6, my + cor + 0.5), (mx + 0.6, my + cor + 0.5), 0.6, shade(skin, 0.6))
        return
    T = (mx + 0.2, my - h / 2 + cor * 0.3)
    B = (mx + 0.2, my + h / 2 + cor * 0.3)
    _poly(ctx, [L, T, R, B], (0.36, 0.12, 0.10), lw=0.7)
    if mouth == "F":                                 # răng trên chạm môi dưới
        _ln(ctx, (mx - 1.3, my - 0.2), (mx + 1.3, my - 0.2), 1.1, TEETH)
    elif h >= 2.0:
        _ln(ctx, (mx - w / 2 + 0.6, T[1] + 0.8), (mx + w / 2 - 0.6, T[1] + 0.8), 0.9, TEETH)


def _helmet_back(ctx, kit):
    """Gáy mũ đồng: nằm phía sau đầu, vẽ trước mặt."""
    metal = mix(hex2rgb(kit.get("mau_giap", "#777777")), (0.8, 0.6, 0.2), 0.45)
    _poly(ctx, [(-11.5, BRIM_Y), (-7.5, BRIM_Y), (-7.0, 3.0), (-11.0, 3.0)], shade(metal, 0.8), lw=1.2)


def _helmet(ctx, kit):
    """Mũ đồng Lam Sơn: vòm tròn phủ nửa trên đầu, vành vàng, tua ACCENT trên đỉnh."""
    metal = mix(hex2rgb(kit.get("mau_giap", "#777777")), (0.8, 0.6, 0.2), 0.45)
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    ctx.new_path()
    ctx.arc(0, -1.5, 10.8, math.pi, TAU)
    ctx.close_path()
    _c_fill(ctx, metal, outline=True)
    _ln(ctx, (-7.0, -8.0), (-2.5, -11.0), 1.0, mix(metal, (1, 1, 1), 0.45))   # ánh kim
    _ln(ctx, (-10.5, BRIM_Y), (10.5, BRIM_Y), 1.8, trim)                       # vành vàng
    _circle(ctx, 0, -12.6, 1.6, ACCENT, outline=False)                         # chốt đỉnh
    _ln(ctx, (0, -12.6), (-2.0, -18.0), 2.2, ACCENT)                           # tua ACCENT


def _c_fill(ctx, rgb, outline=True):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], 1.0)
    ctx.fill_preserve()
    if outline:
        ctx.set_line_width(1.6)
        ctx.set_source_rgba(*OUTLINE, 1.0)
        ctx.stroke()
    else:
        ctx.new_path()


def _head(ctx, kit, expr, mouth):
    """Đầu vẽ quanh gốc, bán kính ~10 đơn vị, mặt hướng về phải."""
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    dark = shade(skin, 0.80)
    _poly(ctx, [(-8, -4), (-13, 3), (-8, 7), (-4, 1)], INK, outline=False)   # búi tóc
    _circle(ctx, 0, 0, 10, skin)
    ctx.save(); ctx.arc(0, 0, 10, 0, TAU); ctx.clip()
    _circle(ctx, 3.0, 3.5, 6.5, dark, outline=False)          # bóng má (ánh sáng trên trái)
    _circle(ctx, -4, -5, 3.0, mix(skin, (1, 1, 1), 0.30), outline=False)
    ctx.restore()
    _circle(ctx, -1.5, 0.8, 2.2, dark, lw=0.8)               # tai
    for ex in (1.2, 5.6):
        _brow(ctx, ex, expr)
        _eye(ctx, ex, EYE_Y, expr)
    _poly(ctx, [(6.6, 0.0), (8.9, 2.8), (6.3, 3.6)], dark, lw=0.6)    # mũi
    _ln(ctx, (5.0, 6.8), (8.4, 6.6), 0.5, shade(skin, 0.6))            # rãnh má
    _mouth(ctx, 5.2, 5.2, mouth, expr, skin)
    _helmet_back(ctx, kit)
    _helmet(ctx, kit)


def _shadow(ctx, rx):
    ctx.save(); ctx.scale(1, 0.14)
    ctx.arc(0, 0, rx, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28); ctx.fill()


def _full(ctx, kit, anim, ph, expr, mouth):
    _shadow(ctx, 135)
    rider_anim = "attack" if anim == "attack" else "idle"
    horse_anim = {"walk": "walk", "run": "run", "attack": "attack"}.get(anim, "idle")
    rot = 0.0
    if anim == "die":
        rot = -84 * min(1.0, ph * 1.3)
    elif anim == "dead":
        rot, ph = -84.0, 0.0
    ctx.save()
    if rot:
        ctx.translate(-40, 0); ctx.rotate(math.radians(rot)); ctx.translate(40, 0)
    draw_horse(ctx, kit, anim=horse_anim, ph=ph, rider_unit="general", mongol=False, general=False)
    # đầu người cưỡi khớp với draw_human ngồi: hip (-4,-98) cố định, KHÔNG cộng bob của ngựa
    lean = pose(rider_anim, ph, "slash")["lean"]
    lr = math.radians(lean)
    hx = -4 - 42 * math.sin(lr)
    hy = -98 - 42 * math.cos(lr)
    ctx.save(); ctx.translate(hx, hy); ctx.scale(FULL_HEAD_SCALE, FULL_HEAD_SCALE)
    _head(ctx, kit, expr, mouth)
    ctx.restore()
    ctx.restore()


def _bust(ctx, kit, anim, ph, expr, mouth):
    """Cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị."""
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    wood = (0.42, 0.28, 0.16)
    br = 1.0 * math.sin(TAU * ph)                   # nhịp thở nhẹ
    _poly(ctx, [(-8, -48), (8, -48), (9, -36), (-9, -36)], shade(skin, 0.92), lw=1.5)
    _poly(ctx, [(-44, -6), (-40, -38 + br), (-18, -46 + br), (18, -46 + br), (40, -38 + br), (44, -6)], cloth)
    _poly(ctx, [(-16, -46 + br), (0, -30 + br), (16, -46 + br)], mix(cloth, (1, 1, 1), 0.2), lw=1.2)
    _poly(ctx, [(-26, -36 + br), (26, -36 + br), (22, -6), (-22, -6)], armor, lw=1.5)
    for yy in (-28, -20, -12):
        _ln(ctx, (-22, yy + br * 0.5), (22, yy + br * 0.5), 1.0, shade(armor, 0.7))
    _circle(ctx, -36, -34 + br, 9, armor)
    _circle(ctx, 36, -34 + br, 9, armor)
    _ln(ctx, (-44, -6), (44, -6), 4, trim)
    _ln(ctx, (-34, -40 + br), (30, -6), 6, ACCENT)           # dải đai ACCENT chéo ngực
    _poly(ctx, [(-40, -30), (-30, -40), (-22, -30), (-34, -18)], mix(cloth, (1, 1, 0.8), 0.25), outline=False)
    _poly(ctx, [(30, -40), (44, -20), (44, -6), (26, -36)], shade(cloth, 0.7), outline=False)
    _ln(ctx, (42, 8), (52, -150), 4.5, wood)                 # cán đao dựng bên phải
    _poly(ctx, [(50, -150), (66, -172), (54, -196), (44, -176)], (0.75, 0.75, 0.78), lw=1.5)
    _circle(ctx, 42, -18, 6, skin)
    ctx.save(); ctx.translate(0, -64 + br * 0.5); ctx.scale(2.4, 2.4)
    _head(ctx, kit, expr, mouth)
    ctx.restore()
    _shadow(ctx, 70)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân cưỡi ngựa, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực.
    anim: idle | walk | run | attack | die | dead; expr: neutral | angry | determined |
    sad | shout | smile | fear; mouth: X | A | E | I | O | U | F."""
    if mouth not in VIS:
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, anim, ph % 1.0, expr, mouth)
    else:
        _full(ctx, kit, anim, ph % 1.0, expr, mouth)
    ctx.restore()
