# -*- coding: utf-8 -*-
"""NV065 – Phạm Cự Lượng, Đại tướng quân Đại Cồ Việt (979–980).
Cutout 2D bằng cairo. Gốc tọa độ = điểm chạm đất (view full) hoặc giữa ngực (view bust).
Nguồn sáng: phía trên-trái. Trang phục theo kit K12 (Quân Đinh – Tiền Lê)."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        draw_human, draw_horse, pose, _helmet)

META = {"id": "NV065", "ten": "Phạm Cự Lượng", "height": 1.0}
TAU = math.tau
BEARD = (0.20, 0.14, 0.09)
BEARD_HI = (0.40, 0.30, 0.21)
DARK = (0.10, 0.07, 0.05)
MOUTH_IN = (0.34, 0.10, 0.08)
LIP = (0.70, 0.42, 0.34)
TEETH = (0.97, 0.95, 0.90)
WHITE = (0.97, 0.96, 0.92)
PLUME = (0.78, 0.12, 0.10)

# expr -> (độ nhíu mày, độ mở mắt, độ cong miệng, mở miệng tối thiểu)
EXPR = {
    "neutral":    (0.0, 1.00, 0.0, 0.0),
    "angry":      (3.6, 0.55, -1.1, 0.0),
    "determined": (2.0, 0.78, 0.0, 0.3),
    "sad":        (-2.6, 0.85, -1.6, 0.0),
    "shout":      (2.0, 1.35, 0.0, 3.6),
    "smile":      (-0.6, 0.42, 1.9, 0.0),
    "fear":       (-3.4, 1.55, -0.4, 0.9),
}
# khẩu hình tiếng Việt -> (độ rộng, độ mở, độ tròn môi 0..1)
VIS = {"X": (3.2, 0.0, 0.0), "A": (4.2, 3.6, 0.0), "E": (5.0, 2.0, 0.0),
       "I": (5.6, 0.9, 0.0), "O": (2.6, 3.4, 1.0), "U": (2.2, 2.0, 1.0),
       "F": (4.0, 1.1, 0.0), "M": (3.2, 0.0, 0.0)}
MOUTH_SCALE = 1.45   # phóng to khẩu hình để đọc được ở cỡ nhỏ


def _blink(ph):
    """Chớp mắt trong một chu kỳ ph (0..1): khoảng 0.88–0.94."""
    p = ph % 1.0
    return 1.0 if 0.88 < p < 0.94 else 0.0


def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=0.5):
    ctx.save()
    ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    if outline:
        ctx.set_source_rgb(*rgb); ctx.fill_preserve()
        ctx.set_line_width(lw); ctx.set_source_rgb(*OUTLINE); ctx.stroke()
    else:
        ctx.set_source_rgb(*rgb); ctx.fill()


def _head(ctx, skin):
    """Đầu tròn: nửa tối bên phải (đổ khối), nửa sáng trên-trái, tai phía sau."""
    _circle(ctx, 0, 0, 10, shade(skin, 0.78))
    _circle(ctx, -1.0, -1.0, 9.1, skin, outline=False)
    _circle(ctx, -8.6, 0.8, 2.0, skin, lw=0.8)
    _seg(ctx, (-8.6, 0.8), (-7.6, 1.2), 0.6, shade(skin, 0.7), outline=False)


def _mouth(ctx, expr, mouth):
    _, _, cur, ob = EXPR.get(expr, EXPR["neutral"])
    w, op, rnd = VIS.get(mouth, VIS["X"])
    op = max(op, ob)
    cx, cy = 3.4, 4.2
    ctx.save()
    ctx.translate(cx, cy); ctx.scale(MOUTH_SCALE, MOUTH_SCALE); ctx.translate(-cx, -cy)
    y0 = cy - 0.5 * cur
    if op < 0.3:  # môi khép: đường môi tối, cong theo cảm xúc
        ctx.move_to(cx - w / 2, y0)
        ctx.curve_to(cx - w * 0.2, cy + 0.7 * cur + 0.5, cx + w * 0.2, cy + 0.7 * cur + 0.5, cx + w / 2, y0)
        ctx.set_line_width(1.2); ctx.set_source_rgb(*DARK); ctx.stroke()
        ctx.restore()
        return
    oc = cy + 0.2 * cur
    ww = w * (1.0 - 0.25 * rnd)
    pts = [(cx + ww / 2 * math.cos(t), oc + op / 2 * math.sin(t)) for t in [i * TAU / 14 for i in range(14)]]
    _poly(ctx, pts, MOUTH_IN, outline=True, lw=0.8)   # viền tối để tách khỏi râu
    if op > 0.6:  # răng trên, rõ hơn ở cỡ nhỏ
        _poly(ctx, [(cx - ww * 0.36, oc - op * 0.44), (cx + ww * 0.36, oc - op * 0.44),
                    (cx + ww * 0.36, oc - op * 0.14), (cx - ww * 0.36, oc - op * 0.14)], TEETH, outline=False)
    # môi dưới sáng để đọc hình miệng ở cỡ nhỏ
    _seg(ctx, (cx - ww / 2 * 0.8, oc + op / 2 * 0.7), (cx + ww / 2 * 0.8, oc + op / 2 * 0.7), 0.8, LIP, outline=False)
    ctx.restore()


def _face(ctx, skin, expr, mouth, ph=0.0):
    """Nét mặt trong hệ đơn vị đầu (bán kính ~10). Mặt hướng sang phải."""
    bi, eo, _, _ = EXPR.get(expr, EXPR["neutral"])
    blink = _blink(ph)
    # râu: viền sáng để tách khỏi da, nằm dưới đường miệng, có điểm sáng cằm
    _poly(ctx, [(-5.8, 6.4), (0.4, 6.8), (5.4, 6.0), (5.0, 10.2), (0.6, 13.0), (-4.6, 10.8)],
          BEARD, outline=True, lw=0.8)
    _seg(ctx, (-1.0, 10.0), (4.2, 10.2), 1.2, BEARD_HI, outline=False)
    _seg(ctx, (-3.4, 9.0), (-2.2, 11.4), 0.8, BEARD_HI, outline=False)
    # ria mép
    _poly(ctx, [(0.8, 2.5), (6.0, 2.3), (5.8, 3.7), (1.2, 4.0)], BEARD, outline=False)
    # mũi
    _seg(ctx, (4.8, -1.4), (6.2, 1.5), 1.0, shade(skin, 0.68), outline=False)
    _seg(ctx, (3.8, 1.6), (4.6, 1.8), 0.7, shade(skin, 0.6), outline=False)
    # mắt
    for ex in (-3.2, 1.4):
        ry = max(0.2, 1.05 * eo) * (0.1 if blink else 1.0)
        _ell(ctx, ex, -1.2, 1.5, ry, WHITE, True, 0.6)
        if not blink:
            _ell(ctx, ex + 0.4, -1.1, 0.7, min(0.8, ry * 0.75), DARK)
            _circle(ctx, ex + 0.7, -1.4, 0.2, WHITE, outline=False)
        if eo < 1.0 or blink:  # mí trên sụp khi nheo/giận/cười/chớp
            lid = 0.9 if blink else (1.0 - eo) * 1.6
            _seg(ctx, (ex - 1.6, -1.2 - ry * 0.4), (ex + 1.6, -1.2 - ry * 0.4 + lid * 0.4), 1.3, DARK, outline=False)
    # lông mày dày, đầu trong lệch theo cảm xúc
    for ex in (-3.2, 1.4):
        _seg(ctx, (ex + 1.3, -4.1 + bi * 0.6), (ex - 2.0, -4.1 - 0.5 * bi), 2.0, DARK, outline=False)
    _seg(ctx, (4.2, 2.0), (5.4, 4.2), 0.5, shade(skin, 0.6), outline=False)
    _mouth(ctx, expr, mouth)


def _ground(ctx):
    ctx.save()
    ctx.translate(0, 1); ctx.scale(72, 9); ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28); ctx.fill()


def _bust(ctx, kit, expr, mouth, ph):
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    cloth = hex2rgb(kit.get("mau_ao", "#B26A00"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    breath = 1.2 * math.sin(TAU * ph)
    nod = 1.6 * math.sin(TAU * ph * 0.5 + 0.6)
    ctx.save()
    _poly(ctx, [(-11, -46), (11, -46), (12, -30), (-12, -30)], shade(skin, 0.8))
    torso = [(-60, 80), (-64, -4 + breath), (-46, -22), (-18, -32), (0, -30),
             (18, -32), (46, -22), (64, -4 + breath), (60, 80)]
    _poly(ctx, torso, armor)
    _poly(ctx, [(4, -30), (18, -32), (46, -22), (64, -4 + breath), (60, 80), (8, 80)],
          shade(armor, 0.62), outline=False)
    _poly(ctx, [(-58, -4), (-44, -20), (-30, -26), (-40, -6)], mix(armor, (1, 1, 1), 0.2), outline=False)
    for y in (8, 26, 44, 62):
        _seg(ctx, (-52, y), (52, y), 1.4, shade(armor, 0.6), outline=False)
    for x in (-30, -10, 10, 30):
        _seg(ctx, (x, 8), (x + 4, 62), 0.8, shade(armor, 0.72), outline=False)
    _poly(ctx, [(-22, -34), (22, -34), (12, -20), (-12, -20)], cloth)
    _seg(ctx, (-22, -34), (0, -14), 2.2, trim, outline=False)
    _seg(ctx, (22, -34), (0, -14), 2.2, trim, outline=False)
    ctx.save()
    ctx.translate(nod * 0.4, -62 + breath * 0.5)
    ctx.rotate(math.radians(nod * 0.6))
    ctx.scale(2.4, 2.4)
    _head(ctx, skin)
    _helmet(ctx, kit.get("mu", "none"), 0, 0, kit)
    ctx.save()
    ctx.translate(0, 2.5)
    _face(ctx, skin, expr, mouth, ph)
    ctx.restore()
    ctx.restore()
    ctx.restore()


def _plume(ctx, kit):
    """Lông chim đỏ cong, gắn vào chân mũ để nhận ra tướng ở cảnh toàn thân."""
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    _poly(ctx, [(-4, -10), (-2, -10), (-7, -26), (-12, -30), (-10, -22)], PLUME, lw=1.0)
    _seg(ctx, (-3, -11), (-6, -15), 2.0, trim, outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    kit = kit or {}
    if view == "bust":
        _bust(ctx, kit, expr, mouth, ph)
        return
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    ctx.save()
    _ground(ctx)
    if anim in ("die", "dead"):
        # thân + đầu do draw_human vẽ; mặt tướng vẽ đè đúng khớp cổ trong cùng hệ biến đổi
        draw_human(ctx, kit, "spear", anim, ph, 1.0, cape=True, beard=True)
        p = pose(anim, ph, "thrust")
        ctx.save()
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
        lean = p["lean"]
        sh = _pt((0, -50), 180 + lean, 30)
        hd = _pt(sh, 180 + lean, 12)
        ctx.translate(hd[0], hd[1])
        ctx.scale(0.95, 0.95)
        _face(ctx, skin, "sad" if anim == "dead" else expr, mouth, ph)
        ctx.restore()
    else:
        h_anim = anim if anim in ("walk", "run", "attack") else "idle"
        draw_horse(ctx, kit, h_anim, ph, rider_unit="spear", mongol=False, general=True)
        run = h_anim in ("run", "attack")
        bob = (6 if run else 2) * abs(math.sin(TAU * ph))
        lean = pose("attack", ph, "thrust")["lean"] if h_anim == "attack" else 0.0
        sh = _pt((0, -28), 180 + lean, 30)
        hd = _pt(sh, 180 + lean, 12)
        ctx.save()
        ctx.translate(-4 + hd[0], -70 - bob + hd[1])
        ctx.scale(0.95, 0.95)
        _plume(ctx, kit)
        ctx.translate(0, 2.5)
        _face(ctx, skin, expr, mouth, ph)
        ctx.restore()
    ctx.restore()
