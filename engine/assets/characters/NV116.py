# -*- coding: utf-8 -*-
"""NV116 – Lý Quán, tướng Nguyên Mông (1285), cung thủ cưỡi ngựa trắng.
Cắt giấy 2D bằng cairo. Chỉ dùng engine.rig và math. Không đọc file, không random."""
import math
import engine.rig as rig
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix,
                        OUTLINE, draw_horse, draw_human)

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → vẽ không cầm vũ khí

META = {"id": "NV116", "ten": "Lý Quán", "height": 1.0}

TAU = math.tau
SASH = hex2rgb("#1F618D")
WOOD = (0.42, 0.28, 0.15)
HAIR = (0.12, 0.10, 0.08)
LIP = (0.62, 0.28, 0.25)
MOUTH_IN = (0.20, 0.05, 0.06)
TEETH = (0.96, 0.94, 0.88)
EYE_WHITE = (0.97, 0.95, 0.90)
LIGHT_SHADE = 0.72

EXPR = {
    "neutral":    dict(brow_in=0.0, brow_out=0.0, eye=1.0, corner=0.0, open=1.0, lid=(0.0, 0.0)),
    "angry":      dict(brow_in=4.5, brow_out=-1.5, eye=0.8, corner=2.0, open=1.0, lid=(3.0, 0.2)),
    "determined": dict(brow_in=2.5, brow_out=0.5, eye=0.85, corner=0.5, open=1.0, lid=(1.4, 1.2)),
    "sad":        dict(brow_in=-4.0, brow_out=2.0, eye=0.8, corner=3.0, open=1.0, lid=(0.0, 2.4)),
    "shout":      dict(brow_in=-3.0, brow_out=-3.5, eye=1.2, corner=0.0, open=1.5, lid=(0.0, 0.0)),
    "smile":      dict(brow_in=-1.5, brow_out=-1.0, eye=0.45, corner=-3.0, open=1.0, lid=(0.0, 0.0)),
    "fear":       dict(brow_in=-5.0, brow_out=-4.0, eye=1.4, corner=0.5, open=1.1, lid=(0.0, 0.0)),
}


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.4):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgb(*rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _dome(ctx, cx, cy, r, rgb):
    ctx.new_path(); ctx.arc(cx, cy, r, math.pi, TAU); ctx.close_path()
    ctx.set_source_rgb(*rgb); ctx.fill_preserve()
    ctx.set_line_width(2); ctx.set_source_rgb(*OUTLINE); ctx.stroke()


def _arc_stroke(ctx, cx, cy, r, a0, a1, w, rgb):
    ctx.new_path(); ctx.arc(cx, cy, r, a0, a1)
    ctx.set_line_cap(1); ctx.set_line_width(w + 3); ctx.set_source_rgb(*OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(w); ctx.set_source_rgb(*rgb); ctx.stroke()


def _shadow(ctx, cx, cy, rx, ry, a=0.28):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0.08, 0.05, 0.03, a); ctx.fill()


# ---------------------------------------------------------------- khẩu hình tiếng Việt
def _mouth(ctx, shape, cx, cy, E):
    """X ngậm (m,b,p) | A (a,ă,â) | E (e,ê) | I (i,y) | O (o,ô,ơ) | U (u,ư) | F (ph,v)."""
    c = E["corner"]
    k = E["open"]
    if shape == "X":
        pts = [(cx - 8, cy + c), (cx - 4, cy - 1.6), (cx, cy - 2.2), (cx + 4, cy - 1.6), (cx + 8, cy + c),
               (cx + 4, cy + 2.2), (cx, cy + 2.8), (cx - 4, cy + 2.2)]
        _poly(ctx, pts, LIP, lw=1.1)
        _seg(ctx, (cx - 7.5, cy + c), (cx + 7.5, cy + c * 0.5 + 0.2), 1.0, OUTLINE, outline=False)
    elif shape == "A":                            # há to, lưỡi hồng
        _ell(ctx, cx, cy + 1.5, 7.0, 7.0 * k, MOUTH_IN, lw=1.3)
        _poly(ctx, [(cx - 5.5, cy - 3.8 * k + 1), (cx + 5.5, cy - 3.8 * k + 1), (cx + 5, cy - 1.0), (cx - 5, cy - 1.0)],
              TEETH, outline=False)
        _ell(ctx, cx, cy + 4.5 * k, 3.6, 1.8, (0.75, 0.32, 0.30), outline=False)
    elif shape == "E":                            # bẹt rộng, hở răng
        _ell(ctx, cx, cy + 0.5, 7.5, 3.4 * k, MOUTH_IN, lw=1.2)
        _poly(ctx, [(cx - 6, cy - 1.8), (cx + 6, cy - 1.8), (cx + 5.5, cy + 0.2), (cx - 5.5, cy + 0.2)], TEETH, outline=False)
    elif shape == "I":                            # kéo ngang, răng khép
        _poly(ctx, [(cx - 9.5, cy + c - 0.5), (cx + 9.5, cy + c - 0.5), (cx + 8, cy + 2.6), (cx - 8, cy + 2.6)],
              TEETH, lw=1.2)
        _seg(ctx, (cx - 8.5, cy + 0.7), (cx + 8.5, cy + 0.7), 0.9, shade(TEETH, 0.6), outline=False)
    elif shape == "O":                            # tròn đứng, chu môi
        _ell(ctx, cx + 0.5, cy + 1.5, 5.6, 7.0 * k, LIP, lw=1.2)
        _ell(ctx, cx + 0.5, cy + 1.5, 3.4, 4.8 * k, MOUTH_IN, outline=False)
    elif shape == "U":                            # chụm nhỏ, đưa ra trước
        _ell(ctx, cx + 2.0, cy + 0.5, 3.8, 3.6, LIP, lw=1.2)
        _ell(ctx, cx + 2.0, cy + 0.5, 1.4, 1.3, MOUTH_IN, outline=False)
    elif shape == "F":                            # răng trên cắn môi dưới
        _ell(ctx, cx, cy + 2.4, 7.0, 3.0, LIP, lw=1.2)
        _poly(ctx, [(cx - 6.5, cy - 1.6), (cx + 6.5, cy - 1.6), (cx + 6, cy + 1.6), (cx - 6, cy + 1.6)], TEETH, lw=1.0)
    else:
        _mouth(ctx, "X", cx, cy, E)


# ---------------------------------------------------------------- cận cảnh nửa người
def _bust(ctx, kit, expr, mouth, ph):
    cloth = hex2rgb(kit.get("mau_ao", "#0E6251"))
    armor = hex2rgb(kit.get("mau_giap", "#455A64"))
    trim = hex2rgb(kit.get("mau_vien", "#80CBC4"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    E = EXPR.get(expr, EXPR["neutral"])
    br = 1.2 * math.sin(TAU * ph)
    hx, hy = 0.0, -58.0
    dark = shade(skin, LIGHT_SHADE)

    _arc_stroke(ctx, -58, -6, 66, -1.25, 1.25, 4, WOOD)
    ax, ay = -58 + 66 * math.cos(-1.25), -6 + 66 * math.sin(-1.25)
    bx, by = -58 + 66 * math.cos(1.25), -6 + 66 * math.sin(1.25)
    _seg(ctx, (ax, ay), (bx, by), 0.9, (0.9, 0.9, 0.85), outline=False)

    _poly(ctx, [(-46, -24 + br), (46, -24 + br), (52, 46), (-52, 46)], armor)
    _poly(ctx, [(12, -24 + br), (46, -24 + br), (52, 46), (14, 46)], shade(armor, LIGHT_SHADE), outline=False)
    _seg(ctx, (-45, -22 + br), (-50, 44), 2.0, mix(armor, (1, 1, 1), 0.3), outline=False)   # ánh sáng viền trái
    for y in (-6, 12, 30):
        _seg(ctx, (-50, y + br), (50, y + br), 1.3, shade(armor, 0.65), outline=False)
    _seg(ctx, (-30, -20 + br), (40, 44), 9, SASH)
    _seg(ctx, (-28, -19 + br), (42, 44), 1.2, mix(SASH, (1, 1, 1), 0.35), outline=False)

    _poly(ctx, [(-18, -31 + br), (18, -31 + br), (12, -14 + br), (-12, -14 + br)], cloth, lw=1.5)
    _poly(ctx, [(-9, -44), (9, -44), (9, -26), (-9, -26)], skin, outline=False)
    _poly(ctx, [(0, -44), (9, -44), (9, -26), (0, -26)], dark, outline=False)

    # bím tóc hai bên thái dương (kiểu Mông Cổ) và tai
    for sx in (-1, 1):
        _ell(ctx, hx + sx * 19, hy + 3, 3.6, 5.5, skin if sx < 0 else dark, lw=1.2)
        _seg(ctx, (hx + sx * 21, hy - 4), (hx + sx * 24, hy + 22), 4.2, HAIR)
        _circle(ctx, hx + sx * 24, hy + 24, 2.8, trim, lw=1)

    # đầu: elip, mảng khuất bên phải
    _ell(ctx, hx, hy + 1, 19, 22, dark, lw=2.0)
    ctx.save(); ctx.new_path(); ctx.arc(hx + 2, hy + 1, 40, 0, TAU); ctx.clip()
    _ell(ctx, hx - 2.5, hy, 17, 21, skin, outline=False)
    ctx.restore()
    _ell(ctx, hx - 10, hy + 8, 3.5, 2.2, mix(skin, (0.9, 0.4, 0.35), 0.25), outline=False)  # má hồng
    # bóng mũ đổ xuống trán
    _poly(ctx, [(hx - 17, hy - 11), (hx + 17, hy - 11), (hx + 14, hy - 7), (hx - 14, hy - 7)],
          shade(skin, 0.85), outline=False)

    # mũi
    _seg(ctx, (hx + 1.5, hy + 0), (hx + 0.5, hy + 7.5), 2.2, shade(skin, 0.72), outline=False)
    _poly(ctx, [(hx - 3, hy + 8.5), (hx + 4.5, hy + 8.5), (hx + 3, hy + 6.5), (hx - 2, hy + 6.5)],
          shade(skin, 0.62), outline=False)

    # lông mày + mắt
    bY = hy - 4
    for sx in (-1, 1):
        ex, ey = hx + sx * 8, hy + 1
        inner = (ex - sx * 4.5, bY + E["brow_in"])
        outer = (ex + sx * 5.5, bY + E["brow_out"])
        _seg(ctx, inner, outer, 3.6 if expr in ("determined", "angry") else 2.8, HAIR, outline=False)
        if expr == "smile":
            ctx.new_path(); ctx.arc(ex, ey + 2.5, 4.6, math.pi * 1.1, math.pi * 1.9)
            ctx.set_line_width(2.0); ctx.set_line_cap(1); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
        else:
            ry = max(1.0, 3.6 * E["eye"])
            _ell(ctx, ex, ey, 4.8, ry, EYE_WHITE, lw=1.1)
            _circle(ctx, ex - sx * 0.4, ey + 0.2, min(2.6, ry * 0.85), HAIR, outline=False)
            _circle(ctx, ex - sx * 0.4 - 0.7, ey - 0.7, 0.9, EYE_WHITE, outline=False)
            li, lo = E["lid"]
            if li or lo:
                top = ey - ry - 1.2
                _poly(ctx, [(ex + sx * 5.6, top), (ex - sx * 5.6, top),
                            (ex - sx * 5.6, ey - ry + li), (ex + sx * 5.6, ey - ry + lo)],
                      shade(skin, 0.96), outline=False)
                _seg(ctx, (ex - sx * 5, ey - ry + li), (ex + sx * 5, ey - ry + lo), 1.2, OUTLINE, outline=False)

    # ria hai bên miệng, râu cằm (không che miệng)
    my = hy + 14
    for sx in (-1, 1):
        _poly(ctx, [(hx + sx * 2, hy + 9.5), (hx + sx * 12, hy + 11), (hx + sx * 13, hy + 17),
                    (hx + sx * 9.5, hy + 13.5), (hx + sx * 2, hy + 11.8)], HAIR, outline=False)
    _poly(ctx, [(hx - 7, my + 6), (hx + 7, my + 6), (hx + 6, my + 11), (hx + 1, my + 17), (hx - 5, my + 11)],
          HAIR, outline=False)
    _mouth(ctx, mouth if mouth in ("X", "A", "E", "I", "O", "U", "F") else "X", hx, my, E)

    # mũ sắt mũi nhọn
    metal = armor
    _dome(ctx, hx, -70, 21, metal)
    _dome(ctx, hx - 3, -71, 18, mix(metal, (1, 1, 1), 0.14))
    _poly(ctx, [(hx + 6, -90), (hx + 21, -70), (hx + 15, -70)], shade(metal, LIGHT_SHADE), outline=False)
    _poly(ctx, [(-23, -69), (23, -69), (21, -63), (-21, -63)], shade(metal, 0.85))
    _seg(ctx, (-19, -67), (19, -67), 1.5, trim, outline=False)
    _poly(ctx, [(-22, -66), (-17, -66), (-17, -52), (-22, -54)], shade(metal, 0.8))
    _poly(ctx, [(22, -66), (17, -66), (17, -52), (22, -54)], shade(metal, 0.6))
    _poly(ctx, [(-3.5, -88), (3.5, -88), (0, -112)], metal, lw=1.5)
    _circle(ctx, 0, -113, 3, trim)


# ---------------------------------------------------------------- toàn thân
def _horse_only(ctx, kit, anim, ph):
    """Vẽ ngựa không có người cưỡi (tạm vô hiệu draw_human trong rig)."""
    orig = rig.draw_human
    rig.draw_human = lambda *a, **k: None
    try:
        draw_horse(ctx, kit, anim, ph, rider_unit=None, general=True)
    finally:
        rig.draw_human = orig


def _full(ctx, kit, anim, ph):
    horse_anim = anim if anim in ("walk", "run", "attack") else "idle"
    ctx.save()
    if anim in ("die", "dead"):
        t = min(1.0, ph * 1.3) if anim == "die" else 1.0
        _shadow(ctx, -10, 4, 150, 11)
        _shadow(ctx, 70, 4, 55, 7, 0.22 * t)
        ctx.save(); ctx.translate(-70, 0)
        ctx.rotate(-0.04 * t)                      # ngựa chùn lại, hoảng
        _horse_only(ctx, kit, "idle", 0.0)
        ctx.restore()
        ctx.save(); ctx.translate(60 + 20 * t, -26 * (1 - t) * (1 - t) - 70 * (1 - t) * (1 - t) * 0)
        draw_human(ctx, kit, ("archer" if _ARMED[0] else "civilian"), anim, ph if anim == "die" else 1.0, 1.0, cape=True, beard=True)
        ctx.restore()
    else:
        run = horse_anim in ("run", "attack")
        s = math.sin(TAU * ph)
        lift = (5 if run else 1.5) * abs(s)
        _shadow(ctx, 6, 4, 125 - lift * 1.5, 10 - lift * 0.3, 0.30 - lift * 0.01)
        ctx.save()
        if run:
            ctx.rotate(-0.025 * math.sin(TAU * ph + 0.8))   # nhấp nhô theo nhịp phi
        draw_horse(ctx, kit, horse_anim, ph, rider_unit="archer", general=True)
        ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- API
def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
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


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
