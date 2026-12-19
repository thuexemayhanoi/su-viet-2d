# -*- coding: utf-8 -*-
"""NV096 – Trần Bình Trọng, tướng Đại Việt (Trần) chặn hậu, năm 1285.
Cắt giấy 2D bằng cairo. Gốc full: chạm đất, mặt quay sang phải. Bust: gốc giữa ngực."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        pose, draw_human, draw_horse)

TAU = math.tau
META = {"id": "NV096", "ten": "Trần Bình Trọng", "height": 1.0,
        "phe": "Đại Việt (Trần)", "vu_khi": "Đao", "cuoi": "Ngựa", "mau": "#78281F"}

_BEARD = (0.12, 0.08, 0.06)
_INK = (0.22, 0.09, 0.06)
_WHITE = (0.96, 0.94, 0.90)
_LIP = (0.66, 0.36, 0.32)
_BROW_Y = -0.27
_EYE_Y = -0.09
_LIGHT = (-0.55, -0.6)

# biểu cảm -> (lông mày trong, lông mày ngoài, độ mở mắt, độ cong khóe miệng)
_EXPR = {
    "neutral":    (0.00, 0.00, 1.00, 0.00),
    "angry":      (0.18, -0.08, 0.62, -0.05),
    "determined": (0.06, 0.00, 0.58, -0.01),
    "sad":        (-0.16, 0.08, 0.92, -0.09),
    "shout":      (-0.08, -0.14, 1.25, 0.0),
    "smile":      (-0.02, 0.00, 0.52, 0.09),
    "fear":       (-0.18, -0.22, 1.35, 0.0),
}

_VISEME = {"X": "closed", "A": "A", "E": "E", "I": "I", "O": "O", "U": "U", "F": "F"}


def _ell(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _mouth(ctx, vis, mc, expr):
    mx, my = 0.38, 0.52
    # khóe miệng cong theo biểu cảm
    if vis == "closed":                       # m, b, p: môi ngậm
        ctx.set_line_width(0.08); ctx.set_line_cap(1)
        ctx.move_to(mx - 0.18, my - mc * 1.5)
        ctx.curve_to(mx - 0.06, my + 0.03, mx + 0.06, my + 0.03, mx + 0.18, my - mc * 1.5)
        ctx.set_source_rgba(*_INK, 1.0); ctx.stroke()
        _seg(ctx, (mx - 0.14, my - 0.07), (mx + 0.14, my - 0.07), 0.025, (0.9, 0.85, 0.8), outline=False)
        return
    if vis == "A":                            # a, ă, â: há to
        _ell(ctx, mx, my, 0.17, 0.14, _LIP)
        _ell(ctx, mx, my, 0.13, 0.11, _INK)
        _ell(ctx, mx, my + 0.06, 0.07, 0.035, (0.72, 0.32, 0.30))
    elif vis == "E":                          # e, ê: há vừa, rộng
        _ell(ctx, mx, my, 0.21, 0.10, _LIP)
        _ell(ctx, mx, my, 0.17, 0.07, _INK)
    elif vis == "I":                          # i, y: môi bẹt, nhe răng
        _ell(ctx, mx, my, 0.22, 0.05, _LIP)
        _poly(ctx, [(mx - 0.16, my - 0.02), (mx + 0.16, my - 0.02), (mx + 0.16, my + 0.01), (mx - 0.16, my + 0.01)],
              (0.96, 0.95, 0.90), outline=False)
    elif vis == "O":                          # o, ô, ơ: tròn
        _ell(ctx, mx, my, 0.13, 0.13, _LIP)
        _ell(ctx, mx, my, 0.09, 0.09, _INK)
    elif vis == "U":                          # u, ư: chu môi nhỏ
        _ell(ctx, mx, my, 0.12, 0.12, _LIP)
        _ell(ctx, mx, my, 0.07, 0.07, _INK)
    elif vis == "F":                          # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(mx - 0.14, my - 0.10), (mx + 0.14, my - 0.10), (mx + 0.14, my + 0.00),
                    (mx - 0.14, my + 0.00)], (0.96, 0.95, 0.90), outline=False)
        _seg(ctx, (mx - 0.16, my + 0.05), (mx + 0.16, my + 0.05), 0.08, _LIP, outline=False)
    # nếp mũi-miệng cho cười / giận
    if mc > 0.02:
        _seg(ctx, (mx + 0.20, my - 0.12), (mx + 0.26, my + 0.02), 0.035, shade(_BEARD, 1.6), outline=False)
    elif mc < -0.02:
        _seg(ctx, (mx + 0.20, my - 0.10), (mx + 0.24, my + 0.06), 0.035, shade(_BEARD, 1.6), outline=False)


def _cap(ctx, kit):
    """Chỏm mũ đồng ôm đầu, vẽ trong hệ đơn vị đầu (r = 1)."""
    metal = hex2rgb(kit.get("mau_giap", "#8A6A2E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    hi = mix(metal, (1, 1, 1), 0.35)
    dark = shade(metal, 0.6)
    dome = []
    for i in range(13):
        t = math.pi * (1.0 + i / 12.0)
        dome.append((0.98 * math.cos(t), -0.10 + 0.92 * math.sin(t)))
    _poly(ctx, dome + [(1.04, -0.20), (-1.04, -0.20)], metal, lw=0.05)
    _poly(ctx, [(0.10, -0.98), (0.98, -0.20), (0.60, -0.20), (0.10, -0.80)], dark, outline=False)
    _seg(ctx, (-0.62, -0.70), (-0.22, -0.92), 0.09, hi, outline=False)
    _seg(ctx, (-1.0, -0.22), (1.0, -0.22), 0.08, trim, outline=False)
    _poly(ctx, [(-0.08, -1.02), (0.08, -1.02), (0.0, -1.16)], trim, lw=0.03)


def _head(ctx, kit, r, expr, mouth):
    """Vẽ đầu (bán kính r) quanh gốc hiện tại. Gồm mặt, râu, mũ."""
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    bi, bo, eo, mc = _EXPR.get(expr, _EXPR["neutral"])
    vis = _VISEME.get(mouth, "closed")
    ctx.save()
    ctx.scale(r, r)
    # đầu: nền tối, mảng sáng lệch về nguồn sáng, viền sáng cạnh đối diện
    _circle(ctx, 0, 0, 1.0, shade(skin, 0.72), outline=False)
    _circle(ctx, _LIGHT[0] * 0.12, _LIGHT[1] * 0.12, 0.90, skin, outline=False)
    _circle(ctx, -0.40, -0.42, 0.28, mix(skin, (1, 1, 1), 0.22), outline=False)
    ctx.arc(0, 0, 0.96, -0.5, 0.9); ctx.set_line_width(0.05); _c_rim = mix(skin, (1, 0.9, 0.7), 0.35)
    ctx.set_source_rgba(_c_rim[0], _c_rim[1], _c_rim[2], 0.8); ctx.stroke()
    # bóng dưới vành mũ
    _poly(ctx, [(-0.9, -0.22), (0.9, -0.22), (0.9, -0.12), (-0.9, -0.12)], shade(skin, 0.7), outline=False)
    # ria mép (tách khỏi râu hàm, để trống vùng môi)
    _poly(ctx, [(0.16, 0.36), (0.50, 0.33), (0.56, 0.42), (0.36, 0.40), (0.18, 0.44)], _BEARD, outline=False)
    # râu hàm chỉ từ dưới môi trở xuống
    _poly(ctx, [(0.06, 0.60), (0.62, 0.60), (0.56, 0.76), (0.42, 0.92), (0.22, 0.94), (0.08, 0.80)],
          _BEARD, outline=False)
    _poly(ctx, [(0.20, 0.62), (0.44, 0.62), (0.34, 0.72)], shade(_BEARD, 1.5), outline=False)
    # sống mũi và cánh mũi
    _seg(ctx, (0.50, -0.02), (0.58, 0.13), 0.06, shade(skin, 0.62), outline=False)
    _seg(ctx, (0.58, 0.13), (0.47, 0.17), 0.05, shade(skin, 0.55), outline=False)
    # mắt và lông mày
    for ex, d in ((0.02, 1), (0.44, -1)):
        _ell(ctx, ex, _EYE_Y, 0.12, 0.085 * eo, _WHITE)
        _ell(ctx, ex + 0.02 * d, _EYE_Y + 0.01, 0.06, 0.065 * min(eo, 1.1), _INK)
        _ell(ctx, ex + 0.03 * d, _EYE_Y - 0.02, 0.02, 0.02, _WHITE, 0.9)
        lid = 0.045 + 0.02 * (eo - 1.0)
        _seg(ctx, (ex - 0.13, _EYE_Y - 0.03 - lid), (ex + 0.13, _EYE_Y - 0.03 - lid),
             0.05, _INK, outline=False)
        if expr == "determined":
            _seg(ctx, (ex - 0.12, _EYE_Y - 0.06), (ex + 0.12, _EYE_Y - 0.06), 0.08, _INK, outline=False)
        inner = (ex + 0.14 * d, _BROW_Y + bi)
        outer = (ex - 0.14 * d, _BROW_Y + bo)
        _seg(ctx, outer, inner, 0.11, _INK, outline=False)
    _mouth(ctx, vis, mc, expr)
    ctx.restore()
    ctx.save()
    ctx.scale(r, r)
    _cap(ctx, kit)
    ctx.restore()


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _full(ctx, kit, anim, ph, expr, mouth):
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.save(); ctx.translate(0, 3); ctx.scale(115, 11); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.fill()
    if anim in ("die", "dead"):
        draw_human(ctx, kit, "general", anim, ph, 1.0, cape=True)
        p = pose(anim, ph, "slash")
        hip = (0, -50 - p["bob"])
        sh = _pt(hip, 180 + p["lean"], 30)
        hd = _pt(sh, 180 + p["lean"], 12)
        ctx.save()
        ctx.translate(-10, 0)
        if p["rot"]:
            ctx.rotate(math.radians(p["rot"]))
        ctx.translate(*hd)
        _head(ctx, kit, 11.0, expr, mouth)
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
    _head(ctx, kit, 11.0, expr, mouth)
    ctx.restore()


def _bust(ctx, kit, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    lit = mix(cloth, (1, 0.85, 0.7), 0.12)
    dk = shade(cloth, 0.62)
    ctx.move_to(-62, 60)
    ctx.curve_to(-66, 10, -62, -26, -40, -36)
    ctx.curve_to(-22, -42, 22, -42, 40, -36)
    ctx.curve_to(62, -26, 66, 10, 62, 60)
    ctx.close_path()
    ctx.set_source_rgba(*cloth, 1.0); ctx.fill_preserve()
    ctx.set_line_width(2.2); ctx.set_source_rgba(*OUTLINE, 1.0); ctx.stroke()
    # bóng đổ nửa phải, viền sáng nửa trái (nguồn sáng trên-trái)
    _poly(ctx, [(10, -40), (40, -36), (62, -26), (66, 10), (62, 60), (14, 60)], dk, outline=False)
    _poly(ctx, [(-52, -30), (-30, -38), (-18, -36), (-30, -12), (-50, 6)], lit, outline=False)
    _seg(ctx, (-60, 40), (-62, 0), 2.5, mix(cloth, (1, 0.9, 0.8), 0.35), outline=False)
    # giáp ngực có nẹp, viền vàng
    _poly(ctx, [(-34, -36), (34, -36), (30, 22), (0, 32), (-30, 22)], armor, lw=2)
    _seg(ctx, (-30, -34), (0, 28), 1.5, shade(armor, 0.7), outline=False)
    _seg(ctx, (-34, -35), (34, -35), 3, trim, outline=False)
    # cổ và bóng cằm đổ xuống ngực
    _poly(ctx, [(-13, -50), (13, -50), (13, -38), (-13, -38)], shade(skin, 0.85), lw=1.5)
    _poly(ctx, [(-20, -40), (20, -40), (18, -34), (-18, -34)], shade(skin, 0.5), outline=False)
    # dải vải Sát Thát: chữ lớn, cách đều, viền vàng
    _poly(ctx, [(34, -8), (64, -8), (64, 52), (34, 52)], (0.42, 0.06, 0.04), lw=1.2)
    _poly(ctx, [(38, -4), (60, -4), (60, 48), (38, 48)], trim, outline=False)
    ctx.select_font_face("Noto Serif CJK SC", 0, 1)
    ctx.set_font_size(16)
    for i, ch in enumerate("殺韃"):
        ext = ctx.text_extents(ch)
        ctx.move_to(49 - ext.width / 2, 10 + i * 24)
        ctx.set_source_rgba(0.35, 0.05, 0.03, 1.0); ctx.show_text(ch)
    _ell(ctx, 0, -40, 30, 7, (0.05, 0.02, 0.02), 0.35)
    ctx.save()
    ctx.translate(0, -68)
    _head(ctx, kit, 28, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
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
