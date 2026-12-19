# -*- coding: utf-8 -*-
"""NV076 - Hoàng tử Hoằng Chân (Đại Việt, nhà Lý, năm 1077).
Tướng trẻ, giáp đỏ, búi tóc đen có dải vàng, cưỡi ngựa. Vẽ bằng cairo theo kiểu cắt giấy.
Gốc tọa độ view="full": điểm chạm đất. view="bust": gốc giữa ngực."""
import math
from engine import rig
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, draw_human, draw_horse

TAU = math.tau
META = {"id": "NV076", "ten": "Hoàng tử Hoằng Chân", "height": 1.0,
        "phe": "Đại Việt (Lý)", "thoi_ky": "năm 1077", "mau": "#B03A2E"}

HERO = hex2rgb("#B03A2E")
GOLD = (0.98, 0.80, 0.18)
DARK = (0.12, 0.07, 0.05)
LIP = (0.58, 0.26, 0.22)
WHITE = (1.0, 0.98, 0.94)
PRINCE = "prince_sword"
rig.UNIT_TYPES.setdefault(PRINCE, ("saber", False, "slash"))

HEAD_R = 9.5
BROW_Y = -1.6
EYE_Y = 0.2
MOUTH_C = (0.9, 5.0)
FACE_K = 1.25            # phóng mặt khi vẽ toàn thân để biểu cảm đọc được
BROW = {  # (dy đầu trong, dy đầu ngoài); dương = xuống
    "neutral": (0.0, -0.1), "angry": (1.4, -1.0), "determined": (0.6, -0.4),
    "sad": (-1.2, 0.8), "shout": (-1.4, -1.4), "smile": (-0.3, -0.6), "fear": (-1.6, -1.0)}
EYE_RY = {"neutral": 1.0, "angry": 0.5, "determined": 0.55, "sad": 0.8,
          "shout": 1.3, "smile": 0.0, "fear": 1.4}
MOUTH_BEND = {"neutral": 0.0, "angry": -0.4, "determined": 0.0, "sad": -0.8,
              "shout": 0.0, "smile": 0.9, "fear": -0.2}


def _col(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.new_path()
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _col(ctx, rgb, a)
    ctx.fill()


def _shadow(ctx, rx):
    """Bóng dưới chân: nguồn sáng trên-trái nên bóng lệch nhẹ sang phải, đậm hơn ở tâm."""
    ctx.new_path()
    ctx.save()
    ctx.translate(6, 0)
    ctx.scale(1.0, 0.16)
    ctx.arc(0, 0, rx, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.32)
    ctx.fill()
    _ell(ctx, 4, 0, rx * 0.55, 1.6, (0, 0, 0), 0.18)


def _shade_head(ctx):
    """Mặt tối đổ khối phía phải-dưới (ánh sáng từ trên-trái), cắt theo đường tròn đầu."""
    ctx.save()
    ctx.new_path()
    ctx.arc(0, 0, HEAD_R, 0, TAU)
    ctx.clip()
    _ell(ctx, 4.8, 4.2, 6.6, 6.2, (0.22, 0.09, 0.04), 0.38)
    _ell(ctx, -4.5, -5.0, 3.0, 2.2, (1.0, 0.95, 0.85), 0.18)   # điểm sáng trên-trái
    ctx.restore()


def _eye(ctx, x, y, s, expr, din, dout):
    ry = EYE_RY.get(expr, 1.0)
    if expr == "smile":
        ctx.move_to(x - 1.2, y)
        ctx.curve_to(x - 1.2, y - 1.7, x + 1.2, y - 1.7, x + 1.2, y)
        ctx.set_line_width(0.7)
        _col(ctx, DARK)
        ctx.stroke()
        return
    _ell(ctx, x, y, 1.25, ry, DARK)
    _ell(ctx, x - 0.4, y - 0.4 * ry, 0.32, 0.32, WHITE)
    if expr in ("angry", "determined", "sad"):   # mí trên che bớt mắt
        _seg(ctx, (x - 1.4 * s, y - 0.6 - dout * 0.4), (x + 1.4 * s, y - 0.6 + din * 0.4),
             1.0, shade(WHITE, 0.45), outline=False)


def _mouth(ctx, v, expr):
    cx, cy = MOUTH_C
    bend = MOUTH_BEND.get(expr, 0.0)
    big = 1.3 if expr in ("shout", "fear") else 1.0
    if v == "A":
        _ell(ctx, cx, cy, 1.5 * big, 1.8 * big, DARK)
        _ell(ctx, cx, cy + 0.8 * big, 0.9 * big, 0.5 * big, (0.72, 0.32, 0.30))
    elif v == "E":
        _ell(ctx, cx, cy, 2.1, 0.9, DARK)
        _ell(ctx, cx - 2.1, cy - 0.1 - bend * 0.3, 0.3, 0.3, LIP)
        _ell(ctx, cx + 2.1, cy - 0.1 - bend * 0.3, 0.3, 0.3, LIP)
    elif v == "I":
        _ell(ctx, cx, cy, 1.9, 0.5, DARK)
    elif v == "O":
        _ell(ctx, cx, cy, 1.0 * big, 1.3 * big, DARK)
    elif v == "U":
        _ell(ctx, cx, cy, 1.1, 1.1, LIP)
        _ell(ctx, cx, cy, 0.5, 0.5, DARK)
    elif v == "F":
        _poly(ctx, [(cx - 1.3, cy - 1.0), (cx + 1.3, cy - 1.0), (cx + 1.3, cy - 0.1), (cx - 1.3, cy - 0.1)],
              (0.96, 0.94, 0.88), outline=False)
        _ell(ctx, cx, cy + 0.3, 1.4, 0.7, LIP)
    else:  # X: ngậm môi (m, b, p) - đường cong dày, hơi mím
        ctx.move_to(cx - 1.8, cy - bend * 0.5)
        ctx.curve_to(cx - 0.6, cy + 0.6, cx + 0.6, cy + 0.6, cx + 1.8, cy - bend * 0.5)
        ctx.set_line_width(1.0)
        _col(ctx, DARK)
        ctx.stroke()


def _face(ctx, kit, expr, mouth, k=1.0):
    """Đầu + tóc búi + dải vàng + khuôn mặt, vẽ tại gốc đầu. k: hệ số phóng."""
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    skin_dark = shade(skin, 0.68)
    ctx.save()
    ctx.scale(k, k)
    _circle(ctx, 0, 0, HEAD_R, skin, lw=1.2)
    # tóc: mái đen ôm trán, búi ở đỉnh đầu
    _poly(ctx, [(-9.6, -1.5), (-8.0, -7.0), (-1.0, -10.6), (6.5, -9.0), (9.6, -2.5),
                (5.5, -4.6), (0.5, -6.0), (-5.0, -4.6)], DARK, lw=1.0)
    _circle(ctx, -2.5, -11.6, 3.6, DARK, lw=1.0)
    # dải vàng quấn trán và viền vàng búi
    _seg(ctx, (-8.2, -4.5), (7.5, -4.6), 1.6, GOLD, outline=False)
    _circle(ctx, -2.5, -11.6, 1.2, GOLD, outline=False)
    _shade_head(ctx)
    # tai
    _circle(ctx, -8.8, 0.8, 1.9, skin, lw=0.8)
    # má hồng khi cười
    if expr == "smile":
        _ell(ctx, -4.6, 3.2, 1.3, 0.8, (0.9, 0.45, 0.4), 0.6)
    din, dout = BROW.get(expr, BROW["neutral"])
    for x, s in ((-2.8, 1), (2.6, -1)):
        _seg(ctx, (x - 1.6 * s, BROW_Y + dout), (x + 1.6 * s, BROW_Y + din), 1.1, DARK, outline=False)
        _eye(ctx, x, EYE_Y, s, expr, din, dout)
    # mũi: sống mũi nhạt + cánh mũi đậm để đọc khối
    _seg(ctx, (0.8, 0.8), (1.6, 3.6), 0.7, skin_dark, outline=False)
    _seg(ctx, (0.4, 3.9), (1.9, 3.9), 0.8, skin_dark, outline=False)
    _mouth(ctx, mouth, expr)
    ctx.restore()


def _cape(ctx):
    trim = shade(GOLD, 0.8)
    _poly(ctx, [(-3, -82), (4, -82), (-14, -14), (-34, -22)], shade(HERO, 0.8))
    _seg(ctx, (-4, -80), (-22, -20), 1.6, trim, outline=False)


def _head_local(lean, seated, bob=0.0):
    hip = (0, -28) if seated else (0, -50 - bob)
    sh = _pt(hip, 180 + lean, 30)
    return _pt(sh, 180 + lean, 12)


def _full(ctx, kit, anim, ph, expr, mouth):
    """Cưỡi ngựa: idle/walk/run/attack; die/dead: ngã khỏi ngựa."""
    if anim in ("die", "dead"):
        _shadow(ctx, 62)
        p = rig.pose(anim, ph, "slash")
        draw_human(ctx, kit, PRINCE, anim, ph, 1.0)
        ctx.save()
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
        hx, hy = _head_local(p["lean"], False, p["bob"])
        ctx.translate(hx, hy)
        _face(ctx, kit, expr, mouth, FACE_K)
        ctx.restore()
        return
    _shadow(ctx, 112)
    run = anim in ("run", "attack")
    bob_h = (6 if run else 2) * abs(math.sin(TAU * ph))
    rp = rig.pose("attack" if anim == "attack" else "idle", ph, "slash")
    draw_horse(ctx, kit, anim=anim, ph=ph, rider_unit=PRINCE, mongol=False, general=False)
    hx, hy = _head_local(rp["lean"], True)
    ctx.save()
    ctx.translate(-4 + hx, -70 - bob_h + hy)
    _face(ctx, kit, expr, mouth, FACE_K)
    ctx.restore()


def _full_standing(ctx, kit, anim, ph, expr, mouth):
    _shadow(ctx, 62)
    p = rig.pose(anim, ph, "slash")
    _cape(ctx)
    draw_human(ctx, kit, PRINCE, anim, ph, 1.0)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hx, hy = _head_local(p["lean"], False, p["bob"])
    ctx.translate(hx, hy)
    _face(ctx, kit, expr, mouth, FACE_K)
    ctx.restore()


def _bust(ctx, kit, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    armor = hex2rgb(kit.get("mau_giap", "#8D6E63"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD600"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    # áo choàng sau lưng, viền vàng
    _poly(ctx, [(-34, -4), (-26, -50), (-6, -60), (6, -60), (26, -50), (34, -4), (18, 6), (-18, 6)],
          shade(HERO, 0.8))
    _seg(ctx, (-30, -10), (-24, -48), 1.6, GOLD, outline=False)
    _seg(ctx, (30, -10), (24, -48), 1.6, GOLD, outline=False)
    # thân áo đỏ, yếm giáp, dải vàng
    _poly(ctx, [(-26, -38), (26, -38), (30, 8), (-30, 8)], cloth)
    _poly(ctx, [(-14, -36), (14, -36), (12, 6), (-12, 6)], armor, lw=1.5)
    _seg(ctx, (-14, -33), (14, -33), 1.2, GOLD, outline=False)
    _seg(ctx, (-26, -37), (26, -37), 3, trim, outline=False)
    pau = mix(cloth, HERO, 0.5)
    _circle(ctx, -27, -40, 9, pau)
    _circle(ctx, 27, -40, 9, pau)
    _poly(ctx, [(-5, -48), (5, -48), (6, -36), (-6, -36)], skin, lw=1.5)
    ctx.save()
    ctx.translate(0, -62)
    _face(ctx, kit, expr, mouth, 1.7)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, cưỡi ngựa (die/dead: ngã khỏi ngựa).
    view="bust": cận cảnh nửa người, gốc giữa ngực.
    expr: neutral|angry|determined|sad|shout|smile|fear
    mouth: X|A|E|I|O|U|F"""
    kit = dict(kit)
    kit["mu"] = "none"   # hoàng tử: búi tóc + dải vàng, không đội nón chóp
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
    elif anim in ("idle", "walk", "run", "attack", "die", "dead"):
        _full(ctx, kit, anim, ph, expr, mouth)
    else:
        _full_standing(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
