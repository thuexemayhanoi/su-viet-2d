# -*- coding: utf-8 -*-
"""NV096 – Trần Bình Trọng, tướng Đại Việt (Trần) chặn hậu, năm 1285.
Cắt giấy 2D bằng cairo. Gốc full: chạm đất, mặt quay sang phải. Bust: gốc giữa ngực."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        pose, draw_human, draw_horse, show_text_upright)

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → vẽ không cầm vũ khí

TAU = math.tau
META = {"id": "NV096", "ten": "Trần Bình Trọng", "height": 1.0,
        "phe": "Đại Việt (Trần)", "vu_khi": "Đao", "cuoi": "Ngựa", "mau": "#78281F"}

_BEARD = (0.12, 0.08, 0.06)
_INK = (0.20, 0.08, 0.05)
_WHITE = (0.97, 0.95, 0.91)
_LIP = (0.66, 0.30, 0.28)
_BROW_Y = -0.30
_EYE_Y = -0.09
_LIGHT = (-0.55, -0.6)

# biểu cảm -> (lông mày trong, lông mày ngoài, độ mở mắt, độ cong khóe miệng)
_EXPR = {
    "neutral":    (0.00, 0.00, 1.00, 0.00),
    "angry":      (0.26, -0.10, 0.60, -0.06),
    "determined": (0.10, 0.00, 0.62, -0.015),
    "sad":        (-0.22, 0.10, 0.90, -0.10),
    "shout":      (0.10, -0.18, 1.25, 0.0),
    "smile":      (-0.03, -0.02, 0.55, 0.10),
    "fear":       (-0.24, -0.26, 1.40, 0.0),
}

_VISEME = {"X": "closed", "A": "A", "E": "E", "I": "I", "O": "O", "U": "U", "F": "F"}


def _ell(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _mo(ctx, x, y, rx, ry, inner=_INK):
    """miệng mở: viền tối, môi, lòng miệng."""
    _ell(ctx, x, y, rx + 0.035, ry + 0.035, OUTLINE)
    _ell(ctx, x, y, rx, ry, _LIP)
    _ell(ctx, x, y + 0.005, rx * 0.78, ry * 0.72, inner)


def _mouth(ctx, vis, mc, expr):
    mx, my = 0.40, 0.50
    teeth = (0.97, 0.96, 0.92)
    if vis == "closed":                       # m, b, p: môi ngậm
        ctx.set_line_cap(1)
        ctx.move_to(mx - 0.20, my - mc * 1.8)
        ctx.curve_to(mx - 0.07, my + 0.03 + mc * 0.5, mx + 0.07, my + 0.03 + mc * 0.5, mx + 0.20, my - mc * 1.8)
        ctx.set_line_width(0.10); ctx.set_source_rgba(*OUTLINE, 1.0); ctx.stroke_preserve()
        ctx.set_line_width(0.055); ctx.set_source_rgba(*_LIP, 1.0); ctx.stroke()
        if expr == "smile":
            _ell(ctx, mx - 0.24, my - 0.12, 0.08, 0.06, (0.85, 0.45, 0.38), 0.55)
    elif vis == "A":                          # a, ă, â: há to
        _mo(ctx, mx, my + 0.04, 0.22, 0.20)
        _poly(ctx, [(mx - 0.16, my - 0.10), (mx + 0.16, my - 0.10), (mx + 0.14, my - 0.03), (mx - 0.14, my - 0.03)],
              teeth, outline=False)
        _ell(ctx, mx, my + 0.14, 0.12, 0.06, (0.80, 0.34, 0.32))
    elif vis == "E":                          # e, ê: há vừa, bẹt rộng
        _mo(ctx, mx, my + 0.01, 0.27, 0.11)
        _poly(ctx, [(mx - 0.2, my - 0.06), (mx + 0.2, my - 0.06), (mx + 0.18, my - 0.01), (mx - 0.18, my - 0.01)],
              teeth, outline=False)
    elif vis == "I":                          # i, y: môi bẹt, nhe răng
        _ell(ctx, mx, my, 0.28, 0.085, OUTLINE)
        _ell(ctx, mx, my, 0.25, 0.055, teeth)
        _seg(ctx, (mx - 0.24, my), (mx + 0.24, my), 0.02, (0.55, 0.5, 0.45), outline=False)
    elif vis == "O":                          # o, ô, ơ: tròn lớn
        _mo(ctx, mx, my + 0.03, 0.15, 0.17)
        _ell(ctx, mx, my + 0.10, 0.07, 0.05, (0.80, 0.34, 0.32))
    elif vis == "U":                          # u, ư: chu môi, nhỏ và hẹp
        _mo(ctx, mx + 0.02, my + 0.02, 0.10, 0.10)
        _ell(ctx, mx + 0.02, my + 0.02, 0.04, 0.04, (0.05, 0.02, 0.02))
    elif vis == "F":                          # ph, v: răng trên chạm môi dưới
        _ell(ctx, mx, my + 0.03, 0.24, 0.12, OUTLINE)
        _poly(ctx, [(mx - 0.2, my - 0.07), (mx + 0.2, my - 0.07), (mx + 0.18, my + 0.03), (mx - 0.18, my + 0.03)],
              teeth, outline=False)
        _seg(ctx, (mx - 0.20, my + 0.07), (mx + 0.20, my + 0.07), 0.09, _LIP, outline=False)
    if vis != "closed":
        if mc > 0.02:
            _seg(ctx, (mx + 0.26, my - 0.12), (mx + 0.30, my + 0.02), 0.04, shade(_BEARD, 1.6), outline=False)
        elif mc < -0.02:
            _seg(ctx, (mx + 0.24, my - 0.10), (mx + 0.27, my + 0.08), 0.04, shade(_BEARD, 1.6), outline=False)


def _cap(ctx, kit):
    """Chỏm mũ đồng ôm đầu, hệ đơn vị đầu (r = 1)."""
    metal = hex2rgb(kit.get("mau_giap", "#8A6A2E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    hi = mix(metal, (1, 1, 1), 0.35)
    dark = shade(metal, 0.6)
    dome = []
    for i in range(13):
        t = math.pi * (1.0 + i / 12.0)
        dome.append((0.99 * math.cos(t), -0.10 + 0.94 * math.sin(t)))
    _poly(ctx, dome + [(1.05, -0.20), (-1.05, -0.20)], metal, lw=0.06)
    _poly(ctx, [(0.10, -1.00), (0.98, -0.20), (0.55, -0.20), (0.10, -0.80)], dark, outline=False)
    _seg(ctx, (-0.64, -0.68), (-0.22, -0.92), 0.10, hi, outline=False)
    _seg(ctx, (-1.02, -0.22), (1.02, -0.22), 0.10, trim, outline=False)
    _seg(ctx, (-1.02, -0.16), (1.02, -0.16), 0.04, OUTLINE, outline=False)
    _poly(ctx, [(-0.09, -1.03), (0.09, -1.03), (0.0, -1.20)], trim, lw=0.04)


def _eye(ctx, ex, d, eo, expr, bi, skin):
    ey = _EYE_Y
    sc = 1.0 if d == 1 else 0.88
    rx, ry = 0.15 * sc, 0.115 * sc * min(eo, 1.2)
    _ell(ctx, ex, ey, rx + 0.025, ry + 0.025, OUTLINE)
    _ell(ctx, ex, ey, rx, ry, _WHITE)
    _ell(ctx, ex + 0.04 * d, ey + 0.01, 0.075 * sc, min(ry, 0.085 * sc), _INK)
    _ell(ctx, ex + 0.06 * d, ey - 0.02, 0.025, 0.025, _WHITE, 0.95)
    if eo < 0.7:                              # mí trên đè xuống: giận / quyết tâm / cười
        ctx.save()
        ctx.save(); ctx.translate(ex, ey); ctx.scale(rx + 0.02, ry + 0.02); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        ctx.clip()
        yi = ey - 0.02 + bi * 0.6 if expr != "smile" else ey + 0.02
        yo = ey - 0.04
        if expr == "smile":
            yi = yo = ey + 0.03
        _poly(ctx, [(ex - 0.2, ey - 0.3), (ex + 0.2, ey - 0.3), (ex + 0.2 * d * -1 if False else ex - 0.2 * d, yo + 0.02),
                    (ex + 0.2 * d, yi + 0.02)][:4], shade(skin, 0.85), outline=False)
        ctx.restore()
    _seg(ctx, (ex - 0.16 * sc, ey - ry * 0.9), (ex + 0.16 * sc, ey - ry * 0.9), 0.045, OUTLINE, outline=False)


def _head(ctx, kit, r, expr, mouth):
    """Vẽ đầu (bán kính r) quanh gốc hiện tại. Gồm mặt, tai, râu, mũ."""
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    bi, bo, eo, mc = _EXPR.get(expr, _EXPR["neutral"])
    vis = _VISEME.get(mouth, "closed")
    ctx.save()
    ctx.scale(r, r)
    # tai
    _ell(ctx, -0.92, 0.08, 0.20, 0.28, OUTLINE)
    _ell(ctx, -0.92, 0.08, 0.16, 0.24, shade(skin, 0.8))
    _ell(ctx, -0.90, 0.10, 0.07, 0.12, shade(skin, 0.58))
    # đầu: viền, nền tối, mảng sáng lệch về nguồn sáng
    _circle(ctx, 0, 0, 1.0, shade(skin, 0.7), lw=0.06)
    _circle(ctx, _LIGHT[0] * 0.12, _LIGHT[1] * 0.12, 0.90, skin, outline=False)
    _circle(ctx, -0.40, -0.40, 0.30, mix(skin, (1, 1, 1), 0.22), outline=False)
    ctx.arc(0, 0, 0.96, -0.5, 0.9); ctx.set_line_width(0.05)
    rim = mix(skin, (1, 0.9, 0.7), 0.35)
    ctx.set_source_rgba(rim[0], rim[1], rim[2], 0.8); ctx.stroke()
    # bóng dưới vành mũ
    _poly(ctx, [(-0.95, -0.20), (0.95, -0.20), (0.9, -0.05), (-0.9, -0.05)], shade(skin, 0.72), outline=False)
    # má sáng / hồng
    _ell(ctx, 0.50, 0.28, 0.17, 0.10, (0.85, 0.45, 0.35), 0.35 if expr != "smile" else 0.6)
    # ria mép
    _poly(ctx, [(0.14, 0.34), (0.56, 0.31), (0.64, 0.42), (0.40, 0.39), (0.16, 0.46)], _BEARD, outline=False)
    # râu hàm
    _poly(ctx, [(0.04, 0.62), (0.68, 0.62), (0.60, 0.80), (0.44, 0.97), (0.22, 0.98), (0.06, 0.82)],
          _BEARD, outline=False)
    _poly(ctx, [(0.20, 0.66), (0.46, 0.66), (0.34, 0.78)], shade(_BEARD, 1.6), outline=False)
    # mũi
    _poly(ctx, [(0.48, -0.04), (0.60, 0.14), (0.44, 0.19), (0.40, 0.04)], shade(skin, 0.78), outline=False)
    _seg(ctx, (0.50, -0.02), (0.62, 0.14), 0.05, shade(skin, 0.55), outline=False)
    _seg(ctx, (0.62, 0.14), (0.46, 0.19), 0.06, shade(skin, 0.5), outline=False)
    # mắt và lông mày
    for ex, d in ((0.02, 1), (0.46, -1)):
        _eye(ctx, ex, d, eo, expr, bi, skin)
    for ex, d in ((0.02, 1), (0.46, -1)):
        inner = (ex + 0.17 * d, _BROW_Y + bi)
        outer = (ex - 0.17 * d, _BROW_Y + bo)
        _seg(ctx, outer, inner, 0.15, _BEARD, outline=False)
    if expr == "fear":                        # giọt mồ hôi
        _poly(ctx, [(0.86, -0.50), (0.94, -0.36), (0.78, -0.36)], (0.6, 0.85, 1.0), lw=0.03)
    if expr == "sad":
        _ell(ctx, 0.0, 0.08, 0.04, 0.09, (0.6, 0.85, 1.0), 0.9)
    _mouth(ctx, vis, mc, expr)
    # bóng cằm
    ctx.arc(0, 0, 0.97, 0.3, 2.3); ctx.set_line_width(0.07); ctx.set_source_rgba(0.2, 0.08, 0.04, 0.35); ctx.stroke()
    _cap(ctx, kit)
    ctx.restore()


def _full(ctx, kit, anim, ph, expr, mouth):
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.save(); ctx.translate(0, 3); ctx.scale(115, 11); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.fill()
    if anim in ("die", "dead"):
        draw_human(ctx, kit, ("general" if _ARMED[0] else "civilian"), anim, ph, 1.0, cape=True)
        p = pose(anim, ph, "slash")
        hip = (0, -50 - p["bob"])
        sh = _pt(hip, 180 + p["lean"], 30)
        hd = _pt(sh, 180 + p["lean"], 12)
        ctx.save()
        ctx.translate(-10, 0)
        if p["rot"]:
            ctx.rotate(math.radians(p["rot"]))
        ctx.translate(*hd)
        _head(ctx, kit, 11.5, expr, mouth)
        ctx.restore()
        return
    horse_anim = anim if anim in ("idle", "walk", "run", "attack") else "idle"
    draw_horse(ctx, kit, horse_anim, ph, rider_unit="general", general=False)
    rid = "attack" if horse_anim == "attack" else "idle"
    p = pose(rid, ph, "slash")
    sh = _pt((0.0, -28.0), 180 + p["lean"], 30)
    hd = _pt(sh, 180 + p["lean"], 12)
    run = horse_anim in ("run", "attack")
    bob_h = (6 if run else 2) * abs(math.sin(TAU * ph))
    ctx.save()
    ctx.translate(-4 + hd[0], -70 - bob_h + hd[1])
    _head(ctx, kit, 11.5, expr, mouth)
    ctx.restore()


def _bust(ctx, kit, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    lit = mix(cloth, (1, 0.85, 0.7), 0.14)
    dk = shade(cloth, 0.62)
    ctx.move_to(-62, 60)
    ctx.curve_to(-66, 10, -62, -26, -40, -36)
    ctx.curve_to(-22, -42, 22, -42, 40, -36)
    ctx.curve_to(62, -26, 66, 10, 62, 60)
    ctx.close_path()
    ctx.set_source_rgba(*cloth, 1.0); ctx.fill_preserve()
    ctx.set_line_width(2.4); ctx.set_source_rgba(*OUTLINE, 1.0); ctx.stroke()
    _poly(ctx, [(10, -40), (40, -36), (62, -26), (66, 10), (62, 60), (14, 60)], dk, outline=False)
    _poly(ctx, [(-52, -30), (-30, -38), (-18, -36), (-30, -12), (-50, 6)], lit, outline=False)
    _seg(ctx, (-60, 40), (-62, 0), 2.5, mix(cloth, (1, 0.9, 0.8), 0.35), outline=False)
    # giáp vai
    for sx in (-1, 1):
        _poly(ctx, [(sx * 30, -38), (sx * 58, -28), (sx * 62, -6), (sx * 40, -14)],
              armor if sx < 0 else shade(armor, 0.75), lw=1.8)
        _seg(ctx, (sx * 32, -37), (sx * 58, -27), 2.5, trim, outline=False)
    # giáp ngực
    _poly(ctx, [(-34, -36), (34, -36), (30, 22), (0, 32), (-30, 22)], armor, lw=2)
    _poly(ctx, [(4, -36), (34, -36), (30, 22), (0, 32)], shade(armor, 0.78), outline=False)
    _seg(ctx, (-30, -34), (0, 28), 1.5, shade(armor, 0.65), outline=False)
    _seg(ctx, (-34, -35), (34, -35), 3, trim, outline=False)
    # cổ (rộng hơn) và bóng cằm
    _poly(ctx, [(-16, -54), (16, -54), (18, -36), (-18, -36)], shade(skin, 0.85), lw=1.8)
    _poly(ctx, [(-16, -46), (18, -46), (18, -36), (-16, -36)], shade(skin, 0.55), outline=False)
    # dải vải Sát Thát
    _poly(ctx, [(34, -8), (64, -8), (64, 52), (34, 52)], (0.42, 0.06, 0.04), lw=1.4)
    _poly(ctx, [(38, -4), (60, -4), (60, 48), (38, 48)], trim, outline=False)
    ctx.select_font_face("Noto Serif CJK SC", 0, 1)
    ctx.set_font_size(18)
    for i, ch in enumerate("殺韃"):
        ext = ctx.text_extents(ch)
        ctx.move_to(49 - ext.width / 2, 11 + i * 24)
        ctx.set_source_rgba(0.35, 0.05, 0.03, 1.0); show_text_upright(ctx, ch)
    _ell(ctx, 0, -38, 32, 8, (0.05, 0.02, 0.02), 0.35)
    ctx.save()
    ctx.translate(0, -70)
    _head(ctx, kit, 30, expr, mouth)
    ctx.restore()


def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc chạm đất. view="bust": cận cảnh nửa người, gốc giữa ngực.
    expr: neutral|angry|determined|sad|shout|smile|fear
    mouth: X|A|E|I|O|U|F (khẩu hình tiếng Việt)."""
    if expr not in _EXPR:
        expr = "neutral"
    if mouth not in _VISEME:
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
