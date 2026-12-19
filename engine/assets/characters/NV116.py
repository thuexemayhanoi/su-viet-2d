# -*- coding: utf-8 -*-
"""NV116 – Lý Quán, tướng Nguyên Mông (1285), cung thủ cưỡi ngựa trắng.
Cắt giấy 2D bằng cairo. Chỉ dùng engine.rig và math. Không đọc file, không random."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix,
                        OUTLINE, draw_horse, draw_human)

META = {"id": "NV116", "ten": "Lý Quán", "height": 1.0}

TAU = math.tau
SASH = hex2rgb("#1F618D")          # màu nhận diện của tướng: dây đeo chéo + dây cung
WOOD = (0.42, 0.28, 0.15)
HAIR = (0.12, 0.10, 0.08)
LIP = (0.55, 0.28, 0.25)
MOUTH_IN = (0.16, 0.06, 0.06)
TEETH = (0.96, 0.94, 0.88)
EYE_WHITE = (0.97, 0.95, 0.90)
LIGHT_SHADE = 0.72                 # độ sáng mảng khuất (nguồn sáng từ trên-trái)
DARK_BOTTOM = 0.55                 # đáy giáp tối (ánh sáng từ trên không tới)

# Biểu cảm: brow_in/brow_out = lệch y của đầu lông mày trong/ngoài (dương = xuống),
# eye = độ mở mắt, corner = lệch y hai khóe miệng (dương = xuống), open = độ mở miệng
EXPR = {
    "neutral":    dict(brow_in=0.0, brow_out=0.0, eye=1.0, corner=0.0, open=1.0),
    "angry":      dict(brow_in=4.0, brow_out=-1.0, eye=0.75, corner=1.5, open=1.0),
    "determined": dict(brow_in=2.0, brow_out=0.5, eye=0.85, corner=0.5, open=1.0),
    "sad":        dict(brow_in=-3.0, brow_out=1.5, eye=0.7, corner=2.5, open=1.0),
    "shout":      dict(brow_in=-3.0, brow_out=-3.0, eye=1.2, corner=0.0, open=1.5),
    "smile":      dict(brow_in=-1.0, brow_out=-0.5, eye=0.45, corner=-3.0, open=1.0),
    "fear":       dict(brow_in=-4.0, brow_out=-4.0, eye=1.35, corner=0.5, open=1.1),
}


# ---------------------------------------------------------------- tiện ích nội bộ
def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.4):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgb(*rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _dome(ctx, cx, cy, r, rgb):
    """Nửa vòng trên (mũ sắt)."""
    ctx.new_path(); ctx.arc(cx, cy, r, math.pi, TAU); ctx.close_path()
    ctx.set_source_rgb(*rgb); ctx.fill_preserve()
    ctx.set_line_width(2); ctx.set_source_rgb(*OUTLINE); ctx.stroke()


def _arc_stroke(ctx, cx, cy, r, a0, a1, w, rgb):
    ctx.new_path(); ctx.arc(cx, cy, r, a0, a1)
    ctx.set_line_cap(1); ctx.set_line_width(w + 3); ctx.set_source_rgb(*OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(w); ctx.set_source_rgb(*rgb); ctx.stroke()


def _shadow(ctx, cx, cy, rx, ry, a=0.28):
    """Bóng đổ dưới chân: lớp ngoài nhạt, lớp lõi đậm (tiếp xúc)."""
    ctx.save(); ctx.translate(cx + 6, cy); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.08, 0.05, 0.03, a); ctx.fill()
    ctx.save(); ctx.translate(cx + 2, cy); ctx.scale(rx * 0.55, ry * 0.6); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.06, 0.04, 0.02, a * 1.6); ctx.fill()


# ---------------------------------------------------------------- khẩu hình tiếng Việt
def _mouth(ctx, shape, cx, cy, E):
    """X ngậm (m,b,p) | A (a,ă,â) | E (e,ê) | I (i,y) | O (o,ô,ơ) | U (u,ư) | F (ph,v)."""
    c = E["corner"]
    k = E["open"]
    if shape == "X":                              # môi khép, khóe miệng theo cảm xúc
        pts = [(cx - 7, cy + c), (cx - 3, cy - 1.4), (cx, cy - 1.8), (cx + 3, cy - 1.4), (cx + 7, cy + c),
               (cx + 3, cy + 1.6), (cx, cy + 2.0), (cx - 3, cy + 1.6)]
        _poly(ctx, pts, LIP, lw=1.0)
        _seg(ctx, (cx - 6.5, cy + c), (cx + 6.5, cy + c), 0.9, OUTLINE, outline=False)
    elif shape == "A":                            # mở rộng, lộ răng trên
        _ell(ctx, cx, cy + 0.5, 6.0, 5.0 * k, MOUTH_IN, lw=1.0)
        _poly(ctx, [(cx - 4.5, cy - 2.6 * k), (cx + 4.5, cy - 2.6 * k), (cx + 4, cy - 1.0), (cx - 4, cy - 1.0)],
              TEETH, outline=False)
    elif shape == "E":                            # mở vừa, khóe kéo ngang
        _ell(ctx, cx, cy, 5.5, 3.4 * k, MOUTH_IN, lw=1.0)
        _seg(ctx, (cx - 5.5, cy), (cx + 5.5, cy), 0.8, OUTLINE, outline=False)
    elif shape == "I":                            # môi kéo rộng, hé nhỏ
        _seg(ctx, (cx - 8, cy + c), (cx + 8, cy + c), 2.6, LIP, outline=False)
        _seg(ctx, (cx - 6, cy + c + 0.2), (cx + 6, cy + c + 0.2), 1.1, MOUTH_IN, outline=False)
    elif shape == "O":                            # tròn, môi chu ra
        _ell(ctx, cx, cy + 0.5, 5.2, 6.0 * k, LIP, lw=1.0)
        _ell(ctx, cx, cy + 0.5, 3.6, 4.4 * k, MOUTH_IN, outline=False)
    elif shape == "U":                            # môi chụm nhỏ, đưa ra trước
        _ell(ctx, cx + 1.6, cy, 4.8, 4.2, LIP, lw=1.2)
        _ell(ctx, cx + 1.6, cy, 2.0, 1.8, MOUTH_IN, outline=False)
    elif shape == "F":                            # răng trên chạm môi dưới
        _poly(ctx, [(cx - 6, cy - 2.6), (cx + 6, cy - 2.6), (cx + 6, cy - 0.4), (cx - 6, cy - 0.4)],
              TEETH, outline=False)
        _ell(ctx, cx, cy + 1.4, 6.4, 3.0, LIP, lw=1.2)
        _seg(ctx, (cx - 6, cy + 1.2), (cx + 6, cy + 1.2), 0.8, OUTLINE, outline=False)
    else:
        _mouth(ctx, "X", cx, cy, E)


# ---------------------------------------------------------------- cận cảnh nửa người
def _bust(ctx, kit, expr, mouth, ph):
    cloth = hex2rgb(kit.get("mau_ao", "#0E6251"))
    armor = hex2rgb(kit.get("mau_giap", "#455A64"))
    trim = hex2rgb(kit.get("mau_vien", "#80CBC4"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    E = EXPR.get(expr, EXPR["neutral"])
    br = 1.2 * math.sin(TAU * ph)                  # nhịp thở nhẹ
    hx, hy = 0.0, -58.0

    # cung sau vai trái: khung gỗ, dây cung màu SASH căng vào hai đầu
    _arc_stroke(ctx, -58, -6, 66, -1.25, 1.25, 4.5, WOOD)
    ax, ay = -58 + 66 * math.cos(-1.25), -6 + 66 * math.sin(-1.25)
    bx, by = -58 + 66 * math.cos(1.25), -6 + 66 * math.sin(1.25)
    _seg(ctx, (ax, ay), (bx, by), 1.6, SASH, outline=False)
    _seg(ctx, (ax, ay), (bx, by), 0.6, mix(SASH, (1, 1, 1), 0.4), outline=False)

    # vai giáp bo tròn rồi thân giáp, mảng sáng trên-trái, mảng khuất phải, đáy tối
    _circle(ctx, -42, -20 + br, 13, armor, lw=2)
    _circle(ctx, 42, -20 + br, 13, shade(armor, LIGHT_SHADE), lw=2)
    _poly(ctx, [(-46, -22 + br), (46, -22 + br), (52, 46), (-52, 46)], armor)
    _poly(ctx, [(12, -22 + br), (46, -22 + br), (52, 46), (14, 46)], shade(armor, LIGHT_SHADE), outline=False)
    _poly(ctx, [(-50, 24), (50, 24), (52, 46), (-52, 46)], shade(armor, DARK_BOTTOM), outline=False)
    for y in (-6, 12):                             # vảy giáp xếp ngang
        _seg(ctx, (-50, y + br), (50, y + br), 1.3, shade(armor, 0.65), outline=False)
    _seg(ctx, (-30, -20 + br), (40, 44), 9, SASH)  # dây đeo chéo màu nhận diện
    _seg(ctx, (-28, -19 + br), (42, 44), 1.2, mix(SASH, (1, 1, 1), 0.35), outline=False)

    # cổ áo trong và cổ
    _poly(ctx, [(-18, -31 + br), (18, -31 + br), (12, -14 + br), (-12, -14 + br)], cloth, lw=1.5)
    _poly(ctx, [(-9, -44), (9, -44), (9, -26), (-9, -26)], skin, outline=False)
    _poly(ctx, [(3, -44), (9, -44), (9, -26), (3, -26)], shade(skin, LIGHT_SHADE), outline=False)
    _seg(ctx, (-9, -27), (9, -27), 2.5, shade(skin, 0.5), outline=False)   # bóng cằm đổ xuống cổ

    # đầu: viền, mảng khuất, mảng sáng
    _circle(ctx, hx, hy, 21, OUTLINE, outline=False)
    _circle(ctx, hx, hy, 20, shade(skin, LIGHT_SHADE), outline=False)
    _circle(ctx, hx - 2, hy - 1, 17.5, skin, outline=False)
    _seg(ctx, (hx - 14, hy + 10), (hx - 12, hy - 2), 2, shade(skin, 0.95), outline=False)

    # râu quai nón và ria (vẽ trước miệng)
    _poly(ctx, [(hx - 11, hy + 14), (hx + 11, hy + 14), (hx + 8, hy + 22), (hx, hy + 25), (hx - 8, hy + 22)],
          HAIR, outline=False)
    _poly(ctx, [(hx - 7, hy + 12), (hx + 7, hy + 12), (hx + 5, hy + 14.5), (hx - 5, hy + 14.5)], HAIR, outline=False)

    # mũi
    _seg(ctx, (hx + 1, hy + 2), (hx, hy + 8), 2, shade(skin, 0.7), outline=False)
    _seg(ctx, (hx - 1, hy + 8.5), (hx + 2.5, hy + 8.5), 1.4, shade(skin, 0.6), outline=False)

    # lông mày và mắt (có viền nâu để đọc ở cỡ nhỏ)
    bY = hy - 3
    for sx in (-1, 1):
        ex, ey = hx + sx * 7, hy + 2
        inner = (ex - sx * 4, bY + E["brow_in"])
        outer = (ex + sx * 5, bY + E["brow_out"])
        _seg(ctx, inner, outer, 3.4 if expr == "determined" else 2.6, OUTLINE, outline=False)
        _seg(ctx, inner, outer, 2.0, HAIR, outline=False)
        if expr == "smile":                        # mắt cười: vòng cung lên
            ctx.new_path(); ctx.arc(ex, ey + 2, 4, math.pi * 1.15, math.pi * 1.85)
            ctx.set_line_width(1.6); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
        else:
            ry = max(0.8, 3.0 * E["eye"])
            _ell(ctx, ex, ey, 4.0, ry, EYE_WHITE, lw=1.0)
            _circle(ctx, ex - sx * 0.3, ey + 0.2, min(2.0, ry * 0.85), HAIR, outline=False)
            _circle(ctx, ex - sx * 0.3 - 0.6, ey - 0.6, 0.7, EYE_WHITE, outline=False)
            if expr in ("angry", "determined", "sad"):   # mí trên che một phần
                lid_in = ey - ry * 0.2 + (1.2 if expr == "angry" else -0.8) * (1 if expr != "sad" else -1)
                _poly(ctx, [(ex - 4.5, ey - ry - 1), (ex + 4.5, ey - ry - 1),
                            (ex + 4.5 * (-sx) * 0.2, lid_in), (ex - 4.5 * (-sx) * 0.2, lid_in)],
                      shade(skin, 0.95), outline=False)
            ctx.new_path(); ctx.arc(ex, ey, 4.0, math.pi * 0.05, math.pi * 0.95)   # đường mí dưới
            ctx.set_line_width(0.8); ctx.set_source_rgb(*OUTLINE); ctx.stroke()

    # miệng theo khẩu hình
    _mouth(ctx, mouth if mouth in ("X", "A", "E", "I", "O", "U", "F") else "X", hx, hy + 15, E)

    # mũ sắt mũi nhọn với mảng sáng trên-trái và mảng khuất phải
    _dome(ctx, hx, -70, 21, armor)
    _dome(ctx, hx - 3, -71, 18, mix(armor, (1, 1, 1), 0.12))
    _poly(ctx, [(hx + 6, -90), (hx + 21, -70), (hx + 15, -70)], shade(armor, LIGHT_SHADE), outline=False)
    _poly(ctx, [(-23, -69), (23, -69), (21, -64), (-21, -64)], shade(armor, 0.85))
    _seg(ctx, (-19, -68), (19, -68), 1.5, trim, outline=False)
    _poly(ctx, [(-22, -68), (-16, -68), (-15, -44), (-21, -46)], shade(armor, 0.8))
    _poly(ctx, [(22, -68), (16, -68), (15, -44), (21, -46)], shade(armor, 0.6))
    _poly(ctx, [(-3.5, -88), (3.5, -88), (0, -112)], armor, lw=1.5)
    _circle(ctx, 0, -113, 3, trim)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph):
    """Tướng cưỡi ngựa trắng; gốc = điểm chạm đất giữa ngựa."""
    horse_anim = anim if anim in ("walk", "run", "attack") else "idle"
    ctx.save()
    if anim in ("die", "dead"):
        _shadow(ctx, -20, 4, 150, 11)
        ctx.save(); ctx.translate(-70, 0)
        draw_horse(ctx, kit, "idle", 0.0, rider_unit="archer", general=True)
        ctx.restore()
        ctx.save(); ctx.translate(60, 0)
        draw_human(ctx, kit, "archer", anim, ph if anim == "die" else 1.0, 1.0, cape=True, beard=True)
        ctx.restore()
    else:
        _shadow(ctx, 6, 4, 125, 10)
        draw_horse(ctx, kit, horse_anim, ph, rider_unit="archer", general=True)
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
       anim: idle | walk | run | attack | die | dead ; ph: 0..1.
       expr: neutral | angry | determined | sad | shout | smile | fear.
       mouth: X | A | E | I | O | U | F."""
    ph = ph % 1.0
    if view == "bust":
        ctx.save()
        _bust(ctx, kit, expr, mouth, ph)
        ctx.restore()
    else:
        _full(ctx, kit, anim, ph)
