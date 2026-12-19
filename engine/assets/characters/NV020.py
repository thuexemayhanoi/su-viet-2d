# -*- coding: utf-8 -*-
"""NV020 Đô Dương - thủ lĩnh Cửu Chân (năm 42–43), vẽ cắt giấy 2D bằng cairo.

Giáp da, râu quai nón, khăn đỏ (kit K03). Ánh sáng từ trên trái.
view="full": toàn thân, gốc ở điểm chạm đất (100 đơn vị = 1,8 m).
view="bust": cận cảnh, gốc giữa ngực, đầu cao ~60 đơn vị.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, draw_human, pose

TAU = math.tau
META = {"id": "NV020", "ten": "Đô Dương", "height": 1.0}

DEFAULT_KIT = {"mau_ao": "#8D4925", "mau_giap": "#6D4C41", "mau_vien": "#E53935",
               "mau_da": "#C68E5A", "mau_co": "#C62828", "mu": "headwrap", "khien": "rattan_round"}
CHAR_MAU = "#795548"          # màu nhân vật: dây da, đai, điểm nhấn giáp
BROW = (0.12, 0.08, 0.06)
DARK = (0.12, 0.08, 0.06)
LIP = (0.55, 0.26, 0.20)
TEETH = (0.95, 0.93, 0.88)
BEARD = (0.14, 0.10, 0.08)

# bo ảnh hưởng biểu cảm: bo = độ mở mắt, bo_out/bo_in = độ cao mày ngoài/trong (âm = lên),
# bias = góc miệng khi khép (dương = xệ xuống)
EXPR = {
    "neutral":    dict(bo=0.0,   bi=0.0,   eye=0.11, bias=0.0),
    "angry":      dict(bo=-0.05, bi=0.12,  eye=0.065, bias=-0.02),
    "determined": dict(bo=0.0,   bi=0.05,  eye=0.08, bias=0.0),
    "sad":        dict(bo=0.07,  bi=-0.12, eye=0.09, bias=0.07),
    "shout":      dict(bo=-0.12, bi=-0.12, eye=0.13, bias=0.0),
    "smile":      dict(bo=-0.02, bi=-0.02, eye=0.06, bias=-0.07),
    "fear":       dict(bo=-0.10, bi=-0.15, eye=0.15, bias=0.04),
}


def _k(kit, key):
    """Lấy màu từ kit, thiếu thì dùng K03."""
    return hex2rgb((kit or {}).get(key, DEFAULT_KIT[key]))


def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=1.5):
    """Vẽ ellipse: path tạo trong save/restore, tô sau khi restore."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 1e-3), max(ry, 1e-3))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgb(*rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgb(*OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _mouth(ctx, mx, my, R, shape, bias, expr):
    """Khẩu hình tiếng Việt: X (ngậm) A E I O U F. Biểu cảm 'shout' mở miệng khi là X."""
    if shape not in ("X", "A", "E", "I", "O", "U", "F"):
        shape = "X"
    if expr == "shout" and shape == "X":
        shape = "A"
    lw = max(1.2, 0.07 * R)
    if shape == "X":                       # m, b, p: môi khép
        b = bias * R
        ctx.move_to(mx - 0.17 * R, my + b)
        ctx.curve_to(mx - 0.08 * R, my, mx + 0.08 * R, my, mx + 0.17 * R, my + b)
        ctx.set_line_width(lw)
        ctx.set_source_rgb(*DARK)
        ctx.stroke()
    elif shape == "A":                     # a, ă, â: mở rộng
        _ell(ctx, mx, my, 0.09 * R, 0.14 * R, DARK)
        _ell(ctx, mx, my + 0.07 * R, 0.05 * R, 0.04 * R, LIP)
    elif shape == "E":                     # e, ê: mở vừa, dẹt
        _ell(ctx, mx, my, 0.15 * R, 0.085 * R, DARK)
    elif shape == "I":                     # i, y: môi kéo ngang
        _ell(ctx, mx, my - bias * R * 0.5, 0.16 * R, 0.035 * R, DARK)
    elif shape == "O":                     # o, ô, ơ: tròn
        _ell(ctx, mx, my, 0.075 * R, 0.09 * R, DARK)
        ctx.arc(mx, my, 0.1 * R, 0, TAU)
        ctx.set_line_width(0.03 * R)
        ctx.set_source_rgb(*LIP)
        ctx.stroke()
    elif shape == "U":                     # u, ư: chu môi
        _ell(ctx, mx + 0.07 * R, my, 0.11 * R, 0.1 * R, LIP, outline=True, lw=1)
        _ell(ctx, mx + 0.07 * R, my, 0.05 * R, 0.04 * R, DARK)
    elif shape == "F":                     # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(mx - 0.12 * R, my - 0.05 * R), (mx + 0.11 * R, my - 0.05 * R),
                    (mx + 0.11 * R, my + 0.0 * R), (mx - 0.12 * R, my + 0.0 * R)], TEETH, outline=False)
        _ell(ctx, mx, my + 0.03 * R, 0.13 * R, 0.05 * R, LIP, outline=True, lw=1)


def _face(ctx, cx, cy, R, kit, expr, mouth, skin):
    """Vẽ đầu: đầu, tai, mắt, mày, mũi, râu quai nón, khăn đỏ, miệng. Mặt quay sang phải."""
    E = EXPR.get(expr, EXPR["neutral"])
    wrap = _k(kit, "mau_vien")
    wrap_dark = shade(wrap, 0.7)

    def P(x, y):
        return (cx + x * R, cy + y * R)

    # đuôi khăn sau gáy (vẽ trước đầu)
    _poly(ctx, [P(-0.8, -0.65), P(-1.5, -0.25), P(-1.38, 0.12), P(-0.7, -0.35)], wrap_dark, lw=1.5)
    # đầu
    _circle(ctx, cx, cy, R, skin, lw=max(1.5, 0.06 * R))
    # ánh sáng: vùng sáng phía trên trái, vùng tối phía phải dưới
    _circle(ctx, *P(-0.3, -0.35), 0.35 * R, mix(skin, (1, 1, 1), 0.18), outline=False)
    _circle(ctx, *P(0.55, 0.45), 0.5 * R, shade(skin, 0.86), outline=False)
    # tai
    _ell(ctx, *P(-0.14, 0.12), 0.14 * R, 0.22 * R, shade(skin, 0.85), outline=True, lw=1)
    # khăn đỏ: dải trên đầu
    outer = [P(1.06 * math.cos(math.radians(t)), 1.06 * math.sin(math.radians(t)))
             for t in range(185, 356, 10)]
    _poly(ctx, outer + [P(0.92, -0.36), P(0.0, -0.5), P(-0.92, -0.4)], wrap, lw=max(1.2, 0.05 * R))
    _seg(ctx, P(-0.9, -0.44), P(0.9, -0.42), max(1.0, 0.05 * R), wrap_dark, outline=False)
    # mắt và mày (mày theo biểu cảm)
    ey = -0.12
    for ex in (0.18, 0.5):
        _ell(ctx, *P(ex, ey), 0.085 * R, E["eye"] * R, DARK)
        _circle(ctx, *P(ex - 0.03, ey - 0.03 * 1.0 - E["eye"] * 0.3), 0.025 * R,
                (1, 1, 1), outline=False)
        inner = 0.14 if ex > 0.3 else -0.14
        bx0, bx1 = ex - 0.14, ex + 0.14
        by = -0.28
        t_out = E["bo"] if ex < 0.3 else E["bi"]
        t_in = E["bi"] if ex < 0.3 else E["bo"]
        _seg(ctx, P(bx0, by + t_out), P(bx1, by + t_in), max(1.4, 0.09 * R), BROW, outline=False)
    # mũi
    _seg(ctx, P(0.66, -0.12), P(0.8, 0.16), max(1.0, 0.09 * R), shade(skin, 0.8), outline=False)
    _seg(ctx, P(0.8, 0.16), P(0.7, 0.22), max(1.0, 0.07 * R), shade(skin, 0.75), outline=False)
    # râu quai nón: chạy theo hàm, quanh cằm, để môi lộ ra
    _poly(ctx, [P(-0.26, -0.05), P(-0.24, 0.5), P(-0.04, 0.95), P(0.35, 1.06), P(0.72, 0.86),
                P(0.9, 0.3), P(0.74, 0.5), P(0.6, 0.7), P(0.3, 0.76), P(0.0, 0.62), P(-0.1, 0.32)],
          BEARD, lw=1)
    _seg(ctx, P(0.1, 0.9), P(0.5, 0.94), max(1.0, 0.05 * R), mix(BEARD, (1, 1, 1), 0.18), outline=False)
    # ria mép trên môi
    _poly(ctx, [P(0.42, 0.42), P(0.84, 0.38), P(0.82, 0.48), P(0.46, 0.5)], BEARD, outline=False)
    # miệng
    mx, my = P(0.6, 0.6)
    shape = mouth if mouth else "X"
    _mouth(ctx, mx, my, R, shape, E["bias"], expr)


def _shadow(ctx, x, y, rx, ry):
    """Bóng đổ dưới chân."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.05, 0.03, 0.02, 0.32)
    ctx.fill()


def _draw_full(ctx, kit, anim, ph, expr, mouth):
    k = dict(DEFAULT_KIT)
    k.update(kit or {})
    k["mu"] = "headwrap"                     # khăn đỏ ở trên được vẽ đè bên dưới
    skin = _k(kit, "mau_da")
    p = pose(anim if anim in ("idle", "walk", "run", "attack", "die", "dead") else "idle", ph, "thrust")
    _shadow(ctx, 0, 2, 42, 6 if anim != "dead" else 9)
    # thân và giáo (có sẵn trong engine)
    draw_human(ctx, k, "spear", anim if anim in ("idle", "walk", "run", "attack", "die", "dead") else "idle",
               ph, 1.0)
    # đầu cận cảnh vẽ đè theo cùng khớp, cùng biến đổi xoay khi ngã
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    sh = _pt(hip, 180 + p["lean"], 30)
    head = _pt(sh, 180 + p["lean"], 12)
    _face(ctx, head[0], head[1], 11.5, k, expr, mouth, skin)
    ctx.restore()


def _draw_bust(ctx, kit, expr, mouth):
    skin = _k(kit, "mau_da")
    cloth = _k(kit, "mau_ao")
    armor = _k(kit, "mau_giap")
    trim = _k(kit, "mau_vien")
    char = hex2rgb(CHAR_MAU)
    # cổ và bóng cổ dưới cằm
    _poly(ctx, [(-17, -36), (17, -36), (19, -14), (-19, -14)], shade(skin, 0.92))
    _poly(ctx, [(-18, -30), (18, -30), (16, -20), (-16, -20)], shade(skin, 0.7), outline=False)
    # áo nâu bên dưới giáp
    _poly(ctx, [(-80, 60), (-82, -4), (-62, -24), (-24, -30), (24, -30), (62, -24), (82, -4), (80, 60)], cloth)
    # giáp da: thân chính
    _poly(ctx, [(-66, 60), (-68, 0), (-40, -18), (0, -20), (40, -18), (68, 0), (66, 60)], armor, lw=2)
    # ánh sáng từ trái, bóng phải
    _poly(ctx, [(-66, 60), (-68, 0), (-40, -18), (-28, -18), (-48, 60)], mix(armor, (1, 1, 1), 0.16), outline=False)
    _poly(ctx, [(40, -18), (68, 0), (66, 60), (44, 60)], shade(armor, 0.68), outline=False)
    # các hàng vảy da
    for y in (4, 18, 32, 46):
        _seg(ctx, (-62, y + 4), (62, y - 1), 1.6, shade(armor, 0.6), outline=False)
    for x in (-30, 0, 30):
        _seg(ctx, (x, -12), (x * 1.1, 58), 1.2, shade(armor, 0.65), outline=False)
    # dây da màu nhân vật chéo ngực, viền cổ đỏ
    _seg(ctx, (-54, -24), (40, 60), 8, char, outline=True)
    _poly(ctx, [(-28, -22), (0, -8), (28, -22), (24, -15), (0, -3), (-24, -15)], trim, lw=1.2)
    _poly(ctx, [(-42, -22), (-34, -26), (-30, -14), (-40, -12)], char, lw=1.2)
    # đầu cao ~60 đơn vị
    _face(ctx, 0, -48, 30, kit, expr, mouth, skin)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân quay mặt phải, gốc ở chạm đất.
    view="bust": cận cảnh nửa người, gốc giữa ngực.
    anim: idle | walk | run | attack | die | dead. ph: pha 0..1.
    expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X (m,b,p) | A (a,ă,â) | E (e,ê) | I (i,y) | O (o,ô,ơ) | U (u,ư) | F (ph,v)."""
    ctx.save()
    try:
        if view == "bust":
            _draw_bust(ctx, kit, expr, mouth)
        else:
            _draw_full(ctx, kit, anim, ph % 1.0, expr, mouth)
    finally:
        ctx.restore()
