# -*- coding: utf-8 -*-
"""NV069 - Trần Khâm Tộ, tướng nhà Tống (981), giáp xám, giáo, cưỡi ngựa, cờ đỏ.
Vẽ bằng cairo theo kiểu cắt giấy (cutout). Chỉ dùng math, cairo và engine.rig.
view="full": toàn thân cưỡi ngựa, gốc ở điểm chạm đất, quay mặt sang phải.
view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        pose, draw_human, draw_horse)

TAU = math.tau

META = {"id": "NV069", "ten": "Trần Khâm Tộ", "height": 1.0,
        "phe": "Tống", "nam": 981, "vai_tro": "Tướng", "mau": "#2C3E50"}

# Khẩu hình tiếng Việt: w = độ rộng miệng, open = độ mở, pucker = chu môi
MOUTH = {
    "X": dict(w=0.20, open=0.00, pucker=0.0),   # m, b, p: môi khép
    "A": dict(w=0.27, open=0.70, pucker=0.0),   # a, ă, â: há to
    "E": dict(w=0.31, open=0.34, pucker=0.0),   # e, ê: mở vừa, bè ngang
    "I": dict(w=0.34, open=0.08, pucker=0.0),   # i, y: môi bè hẹp
    "O": dict(w=0.15, open=0.55, pucker=1.0),   # o, ô, ơ: tròn
    "U": dict(w=0.11, open=0.22, pucker=1.0),   # u, ư: chu nhỏ
    "F": dict(w=0.24, open=0.10, pucker=0.0),   # ph, v: răng trên chạm môi dưới
}

# Biểu cảm: lift = nhếch khóe miệng (âm = lên), brow = (đầu trong, đầu ngoài), eye = kiểu mắt
EXPR = {
    "neutral":    dict(lift=0.00, brow=(-0.30, -0.30), eye="open",   wide=0.00, tilt=0.0),
    "angry":      dict(lift=0.06, brow=(-0.18, -0.38), eye="narrow", wide=0.00, tilt=-0.5),
    "determined": dict(lift=0.00, brow=(-0.26, -0.32), eye="narrow", wide=0.00, tilt=-0.3),
    "sad":        dict(lift=0.14, brow=(-0.40, -0.24), eye="sad",    wide=0.00, tilt=0.4),
    "shout":      dict(lift=0.02, brow=(-0.42, -0.44), eye="wide",   wide=0.18, tilt=0.0),
    "smile":      dict(lift=-0.14, brow=(-0.31, -0.33), eye="smile", wide=0.00, tilt=0.0),
    "fear":       dict(lift=0.04, brow=(-0.46, -0.46), eye="wide",   wide=0.08, tilt=0.6),
}

DARK = (0.10, 0.07, 0.05)
LIP = (0.66, 0.32, 0.28)
MOUTH_IN = (0.24, 0.07, 0.06)
TEETH = (0.97, 0.96, 0.92)
# Ánh sáng chính: từ phía trên bên phải, nên bóng đổ rơi về bên trái và dưới
LIGHT_SHADE = (0.0, 0.0, 0.0)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.3), max(ry, 0.3))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    ctx.fill()


def _lw(R, k):
    """Độ dày nét có sàn tối thiểu để còn đọc được ở cỡ nhỏ."""
    return max(1.6, k * R)


def _mouth(ctx, cx, cy, R, mouth, expr, skin):
    m = MOUTH.get(mouth, MOUTH["X"])
    e = EXPR.get(expr, EXPR["neutral"])
    mx, my = cx + 0.42 * R, cy + 0.46 * R
    w = m["w"] * R * (1.0 - 0.30 * m["pucker"])
    if expr == "determined":
        w *= 0.85
    op = (m["open"] + e["wide"]) * R
    lift = e["lift"] * R
    lx, rx = mx - w / 2, mx + w / 2
    corner_y = my + lift
    lw = _lw(R, 0.07)

    if op < 0.03 * R:                       # môi khép (ngậm)
        ctx.move_to(lx, corner_y)
        ctx.curve_to(mx - w / 4, my + lift * 0.4 + 0.03 * R, mx + w / 4, my + lift * 0.4 + 0.03 * R, rx, corner_y)
        ctx.set_line_width(lw); _c(ctx, DARK); ctx.stroke()
        ctx.move_to(lx + w * 0.15, corner_y + 0.05 * R)
        ctx.curve_to(mx, my + 0.12 * R, mx, my + 0.12 * R, rx - w * 0.15, corner_y + 0.05 * R)
        ctx.set_line_width(_lw(R, 0.04)); _c(ctx, mix(LIP, skin, 0.3)); ctx.stroke()
        return

    up, lo = my - op * 0.5, my + op * 0.5
    ctx.move_to(lx, corner_y)
    ctx.curve_to(mx - w / 4, up + lift * 0.3, mx + w / 4, up + lift * 0.3, rx, corner_y)
    ctx.curve_to(mx + w / 4, lo + lift * 0.3, mx - w / 4, lo + lift * 0.3, lx, corner_y)
    ctx.close_path()
    _c(ctx, MOUTH_IN); ctx.fill_preserve()
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()

    if mouth == "F":                        # răng trên chạm môi dưới
        _poly(ctx, [(mx - w * 0.30, up + 0.005 * R), (mx + w * 0.30, up + 0.005 * R),
                    (mx + w * 0.30, up + 0.07 * R + 0.8), (mx - w * 0.30, up + 0.07 * R + 0.8)],
              TEETH, outline=False)
        _seg(ctx, (mx - w * 0.3, up + 0.04 * R), (mx + w * 0.3, up + 0.04 * R), _lw(R, 0.03), DARK, outline=False)
    elif op > 0.18 * R:                     # hàm trên có răng lấp ló
        _poly(ctx, [(mx - w * 0.28, up + 0.01 * R), (mx + w * 0.28, up + 0.01 * R),
                    (mx + w * 0.28, up + 0.06 * R + 0.6), (mx - w * 0.28, up + 0.06 * R + 0.6)],
              TEETH, outline=False)
    if op > 0.45 * R:                       # lưỡi khi há lớn
        _ell(ctx, mx, lo - 0.02 * R, w * 0.28, op * 0.14, (0.75, 0.32, 0.30))


def _features(ctx, cx, cy, R, expr, mouth, skin, hair):
    """Vẽ mắt, lông mày, mũi, râu và miệng quanh tâm (cx, cy), bán kính đầu R."""
    e = EXPR.get(expr, EXPR["neutral"])
    bi, bo = e["brow"]
    bw = _lw(R, 0.10)
    _seg(ctx, (cx + 0.02 * R, cy + bi * R), (cx + 0.56 * R, cy + bo * R), bw, hair, outline=False)

    for ex, ey in ((0.14, -0.10), (0.44, -0.12)):
        x, y = cx + ex * R, cy + ey * R
        kind = e["eye"]
        if kind == "smile":
            ctx.arc(x, y + 0.03 * R, 0.13 * R, math.pi * 1.15, math.pi * 1.85)
            ctx.set_line_width(_lw(R, 0.09)); _c(ctx, DARK); ctx.stroke()
            continue
        ry = {"open": 0.07, "narrow": 0.035, "sad": 0.06, "wide": 0.10}[kind] * R
        _ell(ctx, x, y, 0.13 * R, max(ry, 0.9), (0.96, 0.95, 0.92))
        _ell(ctx, x + 0.02 * R, y + 0.01 * R, 0.05 * R, min(ry, 0.05 * R) + 0.4, DARK)
        if kind in ("narrow", "sad"):      # mí trên sụp xuống, nghiêng theo tilt
            t = e["tilt"] * 0.06 * R
            _seg(ctx, (x - 0.14 * R, y - ry - 0.01 * R + t), (x + 0.14 * R, y - ry - 0.01 * R - t),
                 _lw(R, 0.07), skin, outline=False)
            _seg(ctx, (x - 0.14 * R, y - ry - 0.01 * R + t), (x + 0.14 * R, y - ry - 0.01 * R - t),
                 _lw(R, 0.04), DARK, outline=False)

    # mũi
    _seg(ctx, (cx + 0.54 * R, cy - 0.04 * R), (cx + 0.62 * R, cy + 0.20 * R), _lw(R, 0.05),
         shade(skin, 0.72), outline=False)
    _seg(ctx, (cx + 0.62 * R, cy + 0.20 * R), (cx + 0.50 * R, cy + 0.24 * R), _lw(R, 0.04),
         shade(skin, 0.72), outline=False)

    # râu chòm cằm và ria mép, cùng màu tóc; chòm râu gọn trong vùng cằm
    mx, my = cx + 0.42 * R, cy + 0.46 * R
    _poly(ctx, [(cx + 0.16 * R, cy + 0.56 * R), (cx + 0.58 * R, cy + 0.52 * R),
                (cx + 0.58 * R, cy + 0.76 * R), (cx + 0.38 * R, cy + 0.94 * R),
                (cx + 0.18 * R, cy + 0.78 * R)], hair, outline=False)
    _poly(ctx, [(mx - 0.16 * R, my - 0.12 * R), (mx + 0.16 * R, my - 0.10 * R),
                (mx + 0.14 * R, my - 0.04 * R), (mx - 0.14 * R, my - 0.06 * R)], hair, outline=False)

    _mouth(ctx, cx, cy, R, mouth, expr, skin)


def _cap(ctx, cx, cy, R, kit):
    """Mũ dome sắt nhọn; vành nâng cao để không che lông mày và trán."""
    metal = hex2rgb(kit.get("mau_giap", "#546E7A"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    ccy = cy - 0.78 * R
    ctx.arc(cx, ccy, 1.08 * R, math.pi, TAU)
    ctx.close_path()
    _c(ctx, metal); ctx.fill_preserve()
    ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(cx - 1.10 * R, ccy + 0.02 * R), (cx + 1.10 * R, ccy + 0.02 * R),
                (cx + 0.9 * R, ccy + 0.12 * R), (cx - 0.9 * R, ccy + 0.12 * R)], shade(metal, 0.75), lw=1.2)
    _seg(ctx, (cx - 1.08 * R, ccy), (cx + 1.08 * R, ccy), max(2.0, 0.12 * R), trim, outline=False)
    _seg(ctx, (cx, ccy - 1.05 * R), (cx, ccy - 1.85 * R), max(1.5, 0.12 * R), metal)
    _circle(ctx, cx, ccy - 1.92 * R, max(2.0, 0.14 * R), trim, lw=1.2)


def _draw_bust(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#37474F"))
    armor = hex2rgb(kit.get("mau_giap", "#546E7A"))
    trim = hex2rgb(kit.get("mau_vien", "#E53935"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    hair = hex2rgb(META["mau"])
    s = math.sin(TAU * ph)
    breath = 1.5 * s
    # động tác theo biểu cảm: giận/quyết thì hất đầu tới, sợ thì rụt đầu
    e = EXPR.get(expr, EXPR["neutral"])
    head_dy = 1.2 * s + (-1.5 if expr in ("angry", "determined", "shout") else 0.0) \
        + (1.8 if expr in ("fear", "sad") else 0.0)
    head_dx = 1.2 * math.sin(TAU * ph * 0.5) * (1 if expr == "angry" else 0.4)
    ctx.save()
    ctx.translate(0, breath)
    # thân áo và giáp vảy
    _poly(ctx, [(-50, -22), (50, -22), (58, 8), (64, 60), (-64, 60), (-58, 8)], cloth)
    _poly(ctx, [(-30, -18), (30, -18), (34, 60), (-34, 60)], armor, lw=2)
    for y in range(-8, 60, 12):
        _seg(ctx, (-32, y), (32, y), 1.5, shade(armor, 0.7), outline=False)
    _seg(ctx, (-30, -16), (30, -16), 4, trim)
    # cổ và bóng đổ của cằm lên cổ (nguồn sáng từ phải trên)
    _poly(ctx, [(-9, -36), (9, -36), (10, -16), (-10, -16)], shade(skin, 0.92), lw=1.5)
    _ell(ctx, -2, -17, 14, 5, (0, 0, 0), 0.22)
    # bóng đổ hình khối lên giáp dưới đầu và bên trái
    ctx.move_to(-34, -18); ctx.line_to(-12, -18); ctx.line_to(-6, 6); ctx.line_to(-34, 14); ctx.close_path()
    _c(ctx, LIGHT_SHADE, 0.14); ctx.fill()
    ctx.move_to(-62, -22); ctx.line_to(-30, -22); ctx.line_to(-24, 60); ctx.line_to(-62, 60); ctx.close_path()
    _c(ctx, LIGHT_SHADE, 0.12); ctx.fill()

    ctx.save()
    ctx.translate(head_dx, head_dy)
    cx, cy, R = 0.0, -52.0, 23.0
    _circle(ctx, cx, cy, R, skin)
    ctx.save()
    ctx.arc(cx, cy, R, 0, TAU); ctx.clip()
    # khối tối nửa trái theo cung tròn, ánh sáng từ phải trên
    ctx.arc(cx + 0.45 * R, cy - 0.35 * R, 1.15 * R, 0, TAU)
    ctx.rectangle(cx - 2 * R, cy - 2 * R, 4 * R, 4 * R)
    ctx.set_fill_rule(2)  # EVEN_ODD
    _c(ctx, LIGHT_SHADE, 0.20); ctx.fill()
    ctx.restore()
    _features(ctx, cx, cy, R, expr, mouth, skin, hair)
    _cap(ctx, cx, cy, R, kit)
    ctx.restore()
    ctx.restore()


def _draw_full(ctx, kit, anim, ph, expr, mouth):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    hair = hex2rgb(META["mau"])
    # bóng đổ dưới chân (ánh sáng chính nên bóng hơi lệch về trái)
    ctx.save()
    ctx.translate(-6, 0); ctx.scale(1.0, 0.12)
    ctx.arc(0, 0, 95, 0, TAU)
    ctx.restore()
    _c(ctx, (0, 0, 0), 0.28); ctx.fill()

    if anim in ("die", "dead"):          # ngã ngựa: vẽ người ngã, không ngựa
        draw_human(ctx, kit, "spear", anim, ph, 1.0)
        return

    horse_anim = anim if anim in ("idle", "walk", "run", "attack") else "idle"
    draw_horse(ctx, kit, horse_anim, ph, rider_unit="spear", general=False)

    # khuôn mặt tướng vẽ lại theo đúng hình học đầu của rig (seated)
    run = horse_anim in ("run", "attack")
    bob = (6 if run else 2) * abs(math.sin(TAU * ph))
    rider_anim = "attack" if horse_anim == "attack" else "idle"
    lean = math.radians(pose(rider_anim, ph, "thrust")["lean"])
    hx, hy = -42 * math.sin(lean), -28 - 42 * math.cos(lean)
    ctx.save()
    ctx.translate(-4, -70 - bob)
    # mặt lớn hơn bán kính đầu để đọc được khẩu hình; vẽ trên khung mũ
    ctx.translate(hx, hy)
    ctx.scale(1.25, 1.25)
    _features(ctx, 0.0, 1.0, 9.5, expr, mouth, skin, hair)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân cưỡi ngựa; view="bust": cận cảnh nửa người.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    ph = float(ph) % 1.0
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit, anim, ph, expr, mouth)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
