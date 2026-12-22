# -*- coding: utf-8 -*-
"""NV064 - Nguyễn Bặc (Định quốc công dấy binh, 979-980), series Sử Việt 2D.

Già, trung thành với nhà Đinh. Cưỡi ngựa, dùng đao (vũ khí 'glaive' trong rig).
Quân phục K12 (Quân Đinh - Tiền Lê): mũ đồng hình nón, khiên mây tròn.
Nguồn sáng chính: trên-trái phía trước, mọi khối tối nằm về phía phải/dưới.
Vẽ hoàn toàn bằng cairo, chỉ dùng math và engine.rig.
"""
import math
from engine.rig import (_seg, _poly, _circle, hex2rgb, shade, mix,
                        pose, draw_human, draw_horse, _helmet)

TAU = math.tau
META = {"id": "NV064", "ten": "Nguyễn Bặc", "height": 1.0}

MAU = "#7E5109"
BEARD = (0.93, 0.92, 0.89)
BROW_C = (0.22, 0.19, 0.18)
INK = (0.10, 0.07, 0.05)
LIP = (0.62, 0.28, 0.24)
TEETH = (0.97, 0.95, 0.92)
DARK = (0.22, 0.05, 0.05)
SCLERA = (0.98, 0.97, 0.94)

BROW = {
    "neutral":    (-2.0, -2.2),
    "smile":      (-1.8, -2.0),
    "angry":      (-3.6, -0.8),
    "determined": (-2.8, -2.8),
    "sad":        (-0.8, -3.8),
    "shout":      (-3.6, -3.6),
    "fear":       (-3.0, -4.2),
}
LID = {"angry": (-2.2, -0.6), "sad": (-0.4, -1.8), "determined": (-1.8, -1.8)}


def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=0.5):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    if outline:
        ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], 1.0)
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgba(INK[0], INK[1], INK[2], 1.0)
        ctx.stroke()
    else:
        ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], 1.0)
        ctx.fill()


def _shadow(ctx, x, y, r, a=0.30):
    """Bóng đổ dưới đất, lệch về phía phải (nguồn sáng trên-trái)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1.0, 0.14)
    ctx.arc(0, 0, r, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.0, 0.0, 0.0, a)
    ctx.fill()


def _mouth(ctx, mouth, expr):
    """Khẩu hình tiếng Việt: X ngậm (m,b,p), A, E, I, O, U, F (ph,v)."""
    mx, my = 3.9, 6.1      # giữa miệng lùi vào trong viền mặt (mặt nhìn nghiêng phải, mép mặt ở y=6 là x≈7,4)
    k = {"shout": 1.25, "fear": 0.9, "angry": 0.85}.get(expr, 1.0)
    dy = {"smile": -0.8, "sad": 0.9}.get(expr, 0.0)
    if mouth == "A":
        _ell(ctx, mx, my, 2.6, 3.0 * k, DARK, outline=True, lw=0.7)
        _poly(ctx, [(mx - 1.7, my - 2.2 * k), (mx + 1.7, my - 2.2 * k),
                    (mx + 1.5, my - 1.2 * k), (mx - 1.5, my - 1.2 * k)], TEETH, outline=False)
        _seg(ctx, (mx - 2.6, my - 2.8 * k), (mx + 2.6, my - 2.8 * k), 0.8, LIP, outline=False)
    elif mouth == "E":
        _ell(ctx, mx, my, 3.2, 1.9 * k, DARK, outline=True, lw=0.7)
        _seg(ctx, (mx - 2.4, my - 0.8), (mx + 2.4, my - 0.8), 0.9, TEETH, outline=False)
    elif mouth == "I":
        _ell(ctx, mx, my, 3.1, 1.0 * k, DARK, outline=True, lw=0.7)
        _seg(ctx, (mx - 2.4, my - 0.4), (mx + 2.4, my - 0.4), 1.0, TEETH, outline=False)
    elif mouth == "O":
        _ell(ctx, mx, my, 2.1, 2.6 * k, DARK, outline=True, lw=0.7)
    elif mouth == "U":
        _ell(ctx, mx + 0.4, my, 2.0, 1.7, LIP, outline=True, lw=0.7)
        _ell(ctx, mx + 0.4, my, 1.1, 0.9 * k, DARK)
    elif mouth == "F":
        _poly(ctx, [(mx - 2.6, my - 1.9), (mx + 2.6, my - 1.9), (mx + 2.6, my - 0.5), (mx - 2.6, my - 0.5)],
              TEETH, lw=0.6)
        _poly(ctx, [(mx - 2.4, my - 0.4), (mx + 2.4, my - 0.4), (mx + 2.0, my + 1.0), (mx - 2.0, my + 1.0)],
              LIP, lw=0.6)
    else:
        _seg(ctx, (mx - 2.8, my + dy), (mx + 2.8, my - dy), 1.6, DARK, outline=False)
        _seg(ctx, (mx - 1.8, my + 1.5), (mx + 1.8, my + 1.5), 0.8, LIP, outline=False)


def _face(ctx, skin, expr, mouth, base, lw):
    """Khuôn mặt: bán kính 9.5, tâm (0,0), mặt hướng phải, sáng trên-trái."""
    lc = shade(skin, 0.62)
    if base:
        # tóc bạc búi sau gáy: nằm SAU đầu, chỉ lộ một vành lưỡi liềm
        _circle(ctx, -2.6, -1.6, 9.6, BEARD, lw=lw)
        _circle(ctx, -1.8, -4.8, 4.2, BEARD, lw=lw)
        _circle(ctx, 0, 0, 9.5, shade(skin, 0.72), lw=lw)
        _circle(ctx, -0.9, -0.9, 8.6, skin, outline=False)
        _circle(ctx, -3.6, -4.2, 2.6, mix(skin, (1, 1, 1), 0.35), outline=False)
    _circle(ctx, -5.6, 1.4, 2.0, shade(skin, 0.85), lw=0.6)              # tai: sau gò má, không sát mắt
    # râu cằm dài bạc, bắt đầu dưới miệng, có mảng tối bên phải
    beard = [(0.6, 9.8), (4.8, 10.4), (8.0, 9.6), (7.4, 14.0), (5.0, 19.0), (2.6, 16.6), (0.4, 13.0)]
    _poly(ctx, beard, BEARD, lw=0.9)
    _poly(ctx, [(5.0, 10.4), (8.0, 9.6), (7.4, 14.0), (5.0, 19.0), (5.2, 14.0)], shade(BEARD, 0.78), outline=False)
    _seg(ctx, (3.0, 12.0), (3.6, 16.0), 0.5, shade(BEARD, 0.7), outline=False)
    # ria mép
    _poly(ctx, [(3.4, 3.8), (7.7, 3.6), (7.4, 4.9), (3.8, 4.9)], BEARD, lw=0.7)    # trong viền mặt
    # lông mày rậm
    bo, bi = BROW.get(expr, BROW["neutral"])
    bw = 2.1 if expr in ("determined", "angry") else 1.7
    # hai mày tách rời và hai mắt có khe hở: cận cảnh không còn như đeo kính
    bm = 0.5 * (bo + bi)
    _seg(ctx, (0.3, bo), (3.0, bm), bw, BROW_C, outline=False)
    _seg(ctx, (4.5, bm), (6.9, bi), bw, BROW_C, outline=False)
    for ex, er in ((1.8, 1.5), (5.8, 1.35)):
        ey = 0.4
        if expr in ("shout", "fear"):
            _circle(ctx, ex, ey, er + 0.3, SCLERA, lw=0.4)
            _circle(ctx, ex + 0.3, ey + 0.2, 0.95, INK, outline=False)
        else:
            _circle(ctx, ex, ey, er, SCLERA, lw=0.35)
            _circle(ctx, ex + 0.3, ey + 0.1, 0.95, INK, outline=False)
            if expr in LID:
                l, r = LID[expr]
                _seg(ctx, (ex - er - 0.2, ey + l), (ex + er + 0.2, ey + r), 1.0, INK, outline=False)
        if expr == "smile":
            _seg(ctx, (ex - 1.2, ey + 1.4), (ex + 1.5, ey + 1.4), 0.6, lc, outline=False)
    # nếp nhăn tuổi già
    _seg(ctx, (0.8, -5.8), (4.6, -6.2), 0.6, lc, outline=False)
    _seg(ctx, (8.2, -0.6), (9.0, 0.4), 0.5, lc, outline=False)
    _seg(ctx, (7.0, 1.8), (7.4, 3.4), 0.5, lc, outline=False)
    # mũi và rãnh má
    _seg(ctx, (6.4, -0.4), (7.9, 2.4), 1.1, lc, outline=False)
    _circle(ctx, 6.5, 3.0, 0.6, lc, outline=False)
    _seg(ctx, (7.0, 5.2), (7.5, 6.6), 0.6, lc, outline=False)
    _mouth(ctx, mouth, expr)


def _bust(ctx, kit, kit2, expr, mouth):
    """Cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị."""
    cloth = hex2rgb(kit2.get("mau_ao", "#B26A00"))
    armor = hex2rgb(kit2.get("mau_giap", "#6D4C41"))
    skin = hex2rgb(kit2.get("mau_da", "#C68E5A"))
    trim = hex2rgb(MAU)
    S = 2.4
    _poly(ctx, [(-44, -20), (44, -20), (48, 70), (-48, 70)], shade(trim, 0.75))
    _poly(ctx, [(-30, -22), (30, -22), (36, 70), (-36, 70)], cloth)
    _poly(ctx, [(-30, -22), (-4, -22), (-6, 70), (-36, 70)], mix(cloth, (1, 1, 1), 0.14), outline=False)
    _poly(ctx, [(14, -22), (30, -22), (36, 70), (16, 70)], shade(cloth, 0.7), outline=False)
    _poly(ctx, [(-22, -14), (22, -14), (25, 40), (-25, 40)], armor, lw=1.5)
    _poly(ctx, [(-22, -14), (-6, -14), (-7, 40), (-25, 40)], mix(armor, (1, 1, 1), 0.16), outline=False)
    _poly(ctx, [(10, -14), (22, -14), (25, 40), (12, 40)], shade(armor, 0.78), outline=False)
    _seg(ctx, (-22, 4), (22, 4), 1.2, shade(armor, 0.7), outline=False)
    _seg(ctx, (-24, 20), (24, 20), 1.2, shade(armor, 0.7), outline=False)
    _circle(ctx, -31, -16, 12, armor)
    _circle(ctx, -34, -20, 5, mix(armor, (1, 1, 1), 0.22), outline=False)
    _circle(ctx, 31, -16, 12, shade(armor, 0.78))
    _poly(ctx, [(-9, -30), (9, -30), (10, -16), (-10, -16)], shade(skin, 0.72))                     # cổ
    ctx.save()
    ctx.translate(0, -44)
    ctx.scale(S, S)
    _face(ctx, skin, expr, mouth, True, 2.5 / S)
    # mũ vẽ sau mặt, nhấc lên để ôm trán mà không đè lông mày
    _helmet(ctx, kit.get("mu", "conical_bronze"), 0, -4.2, kit)
    ctx.restore()


def _dust(ctx, ph):
    """Bụi đất sau vó khi phi."""
    for i in range(4):
        t = (ph * 2 + i * 0.25) % 1.0
        x = -80 - t * 60 - i * 6
        r = 5 + 9 * t
        ctx.arc(x, -6 - 10 * t, r, 0, TAU)
        ctx.set_source_rgba(0.80, 0.72, 0.58, 0.55 * (1 - t))
        ctx.fill()


def _mounted(ctx, kit2, anim, ph, expr, mouth):
    """Toàn thân cưỡi ngựa (idle, walk, run, attack)."""
    skin = hex2rgb(kit2.get("mau_da", "#C68E5A"))
    run = anim in ("run", "attack")
    rider = "attack" if anim == "attack" else "idle"
    _shadow(ctx, 12, 3, 118)
    if run:
        _dust(ctx, ph)
    draw_horse(ctx, kit2, anim, ph, "general", general=True)
    lean = math.radians(pose(rider, ph, "slash")["lean"])
    bob = (6 if run else 2) * abs(math.sin(TAU * ph))
    hx = -4 - 42 * math.sin(lean)
    hy = -70 - bob - 28 - 42 * math.cos(lean)
    ctx.save()
    ctx.translate(hx, hy)
    _face(ctx, skin, expr, mouth, True, 0.6)
    ctx.restore()


def _fallen(ctx, kit, kit2, anim, ph, expr, mouth):
    """Ngã khỏi ngựa (die, dead): vẽ trên đất, mặt xoay theo thân."""
    skin = hex2rgb(kit2.get("mau_da", "#C68E5A"))
    p = pose(anim, ph, "slash")
    _shadow(ctx, 14, 2, 74)
    draw_human(ctx, kit2, "general", anim, ph, 1.0, cape=True, beard=False)
    ctx.save()
    ctx.translate(-10, 0)
    ctx.rotate(math.radians(p["rot"]))
    ctx.translate(0, -92)
    _face(ctx, skin, expr, mouth, True, 0.6)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1 của chu kỳ động tác.
       view="bust": cận cảnh nửa người cho cảnh thoại, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth (khẩu hình tiếng Việt): X | A | E | I | O | U | F."""
    kit2 = dict(kit)
    kit2["mau_vien"] = MAU
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    if expr not in BROW:
        expr = "neutral"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, kit2, expr, mouth)
    elif anim in ("die", "dead"):
        _fallen(ctx, kit, kit2, anim, ph, expr, mouth)
    else:
        _mounted(ctx, kit2, anim if anim in ("idle", "walk", "run", "attack") else "idle",
                 ph, expr, mouth)
    ctx.restore()
