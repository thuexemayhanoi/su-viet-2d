# -*- coding: utf-8 -*-
"""NV170 Ngô Văn Sở – Đại tư mã Tây Sơn (1788). Cưỡi ngựa trắng, cầm kiếm, khăn đỏ, áo chẽn đen đỏ.
Full: gốc tại chân ngựa/người, 100 đơn vị = 1,8 m. Bust: gốc giữa ngực, đầu bán kính ~30.
Nguồn sáng: phía trên-trái. Mặt tối đổ về phải-dưới; bóng đổ của đầu lên cổ/cẩm bào."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        draw_horse, draw_human, pose)

META = {"id": "NV170", "ten": "Ngô Văn Sở", "height": 1.0}
TAU = math.tau
DARK = (0.12, 0.08, 0.06)
LIP = (0.55, 0.27, 0.22)
TEETH = (0.96, 0.94, 0.88)
META_RGB = hex2rgb("#641E16")
LIGHT = (1.0, 0.95, 0.85)
MOUTH_X, MOUTH_Y = 4.6, 6.6
MOUTH_SCALE = 1.3      # phóng khẩu hình để đọc được ở cỡ bust

# Biểu cảm: lông mày (2 đầu), độ mở mắt, độ nghiêng mí, góc miệng (+ lên, - xuống)
EXPR = {
    "neutral":    dict(brow=((1.0, -0.6), (5.0, -0.6)), ry=1.1, lid=0.0,  cor=0.0,  eye="open"),
    "angry":      dict(brow=((1.0, 0.4),  (5.2, -2.0)), ry=0.8, lid=0.6,  cor=-0.8, eye="open"),
    "determined": dict(brow=((1.0, -1.0), (5.2, -1.2)), ry=0.75, lid=0.0, cor=0.0,  eye="open"),
    "sad":        dict(brow=((1.0, -1.9), (5.0, -0.1)), ry=1.0, lid=-0.4, cor=-1.0, eye="open"),
    "shout":      dict(brow=((1.0, -2.2), (5.0, -2.6)), ry=1.6, lid=0.0,  cor=0.0,  eye="open"),
    "smile":      dict(brow=((1.0, -0.9), (5.0, -1.1)), ry=0.3, lid=0.0,  cor=1.2,  eye="closed"),
    "fear":       dict(brow=((1.0, -2.3), (5.0, -2.6)), ry=1.6, lid=0.0,  cor=-0.3, eye="open"),
}


def _ell(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _mouth_raw(ctx, v, cor, shout):
    mx, my = MOUTH_X, MOUTH_Y
    k = 1.35 if shout else 1.0
    if v == "A":      # a, ă, â: mở rộng dọc, có lưỡi thấp
        _ell(ctx, mx, my, 2.2, 2.8 * k, LIP); _ell(ctx, mx, my, 1.9, 2.5 * k, DARK)
        _ell(ctx, mx, my + 1.2, 1.1, 0.6, (0.7, 0.3, 0.3))
    elif v == "E":    # e, ê: mở vừa, bè
        _ell(ctx, mx, my, 2.6, 1.8 * k, LIP); _ell(ctx, mx, my, 2.2, 1.5 * k, DARK)
    elif v == "I":    # i, y: bè, răng lộ
        _ell(ctx, mx, my, 3.0, 1.3 * k, LIP); _ell(ctx, mx, my, 2.6, 0.9 * k, DARK)
        _seg(ctx, (mx - 2.2, my - 0.6 * k), (mx + 2.2, my - 0.6 * k), 0.7, TEETH, outline=False)
    elif v == "O":    # o, ô, ơ: tròn
        _ell(ctx, mx, my, 1.9, 2.3 * k, LIP); _ell(ctx, mx, my, 1.4, 1.9 * k, DARK)
    elif v == "U":    # u, ư: môi chu nhỏ
        _ell(ctx, mx, my, 1.5, 1.5, LIP); _ell(ctx, mx, my, 0.8, 0.9, DARK)
    elif v == "F":    # ph, v: răng trên chạm môi dưới
        _ell(ctx, mx, my + 0.2, 2.0, 1.0, LIP)
        _poly(ctx, [(mx - 1.8, my - 1.4), (mx + 1.8, my - 1.4), (mx + 1.8, my - 0.2), (mx - 1.8, my - 0.2)],
              TEETH, lw=0.5)
        _seg(ctx, (mx - 1.9, my + 0.2), (mx + 1.9, my + 0.2), 0.6, DARK, outline=False)
    else:             # X: môi khép (m, b, p)
        ctx.set_line_width(0.8)
        ctx.set_source_rgb(*DARK)
        ctx.move_to(mx - 1.9, my - cor)
        ctx.curve_to(mx - 0.6, my + 0.4, mx + 0.6, my + 0.4, mx + 1.9, my - cor)
        ctx.stroke()


def _mouth(ctx, v, cor, shout):
    ctx.save()
    ctx.translate(MOUTH_X, MOUTH_Y)
    ctx.scale(MOUTH_SCALE, MOUTH_SCALE)
    ctx.translate(-MOUTH_X, -MOUTH_Y)
    _mouth_raw(ctx, v, cor, shout)
    ctx.restore()


def _ribbon(ctx, cloth, trim):
    """Dải khăn đuôi: hình dải có nếp gập, không phải thanh cứng."""
    dark = shade(cloth, 0.7)
    _poly(ctx, [(-8.5, -7.5), (-13.5, -5.0), (-19.5, -3.5), (-22.0, 0.5),
                (-17.0, 1.2), (-12.5, -1.0), (-8.5, -2.5)], cloth, lw=1.2)
    _poly(ctx, [(-12.5, -1.0), (-17.0, 1.2), (-19.0, 4.0), (-14.0, 2.2)], dark, lw=0.8)
    _seg(ctx, (-9.5, -5.0), (-18.0, -2.8), 0.8, trim, outline=False)


def _head(ctx, cx, cy, R, kit, expr, mouth, beard):
    """Hệ tọa độ đầu: tâm (0,0), bán kính 10, mặt hướng +x. Ánh sáng từ trên-trái."""
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    e = EXPR.get(expr, EXPR["neutral"])
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(R / 10.0, R / 10.0)
    # khối: mặt sáng ở trên-trái, vùng tối bao quanh phải-dưới
    ctx.save()
    ctx.arc(0, 0, 10, 0, TAU)
    ctx.clip()
    ctx.set_source_rgb(*shade(skin, 0.6))
    ctx.paint()
    ctx.arc(-1.2, -1.0, 8.9, 0, TAU)
    ctx.set_source_rgb(*skin)
    ctx.fill()
    # vùng tối đổ khối: cung bóng ở rìa phải-dưới
    ctx.arc(-1.2, -1.0, 8.9, 0, TAU)
    ctx.set_source_rgba(0.25, 0.12, 0.05, 0.22)
    ctx.arc_negative(-1.2, -1.0, 8.9, math.radians(-20), math.radians(100))
    ctx.close_path()
    ctx.fill()
    # điểm sáng
    _ell(ctx, -3.6, -4.2, 2.4, 1.6, LIGHT, 0.22)
    ctx.restore()
    ctx.arc(0, 0, 10, 0, TAU)
    ctx.set_line_width(1.4)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    # tai (bóng đổ nhẹ về phải)
    _circle(ctx, -1.2, 2.6, 1.8, shade(skin, 0.85), lw=1.0)
    # khăn đỏ + đuôi dải
    _ribbon(ctx, cloth, trim)
    _poly(ctx, [(-10.5, -1.5), (9.6, -5.2), (8.6, -10.8), (-9.0, -11.2)], cloth, lw=1.3)
    _poly(ctx, [(-9.0, -11.2), (8.6, -10.8), (9.6, -8.4), (-8.0, -8.0)], shade(cloth, 0.8), lw=0.0)
    _seg(ctx, (-10.0, -2.2), (9.0, -5.0), 0.9, trim, outline=False)
    _seg(ctx, (-6.0, -9.2), (6.0, -9.6), 1.0, mix(cloth, (1, 1, 1), 0.35), outline=False)
    # lông mày
    (x1, y1), (x2, y2) = e["brow"]
    _seg(ctx, (x1, y1), (x2, y2), 1.0, DARK, outline=False)
    # mắt
    if e["eye"] == "closed":
        ctx.arc(3.2, 2.5, 1.1, math.pi * 1.12, math.pi * 1.88)
        ctx.set_line_width(0.6)
        ctx.set_source_rgb(*DARK)
        ctx.stroke()
    else:
        _ell(ctx, 3.2, 2.0, 1.4, e["ry"] + 0.2, (0.95, 0.93, 0.88))   # lòng trắng
        _ell(ctx, 3.2, 2.0, 1.0, e["ry"], DARK)                      # mống/đồng tử
        _ell(ctx, 3.6, 1.5, 0.3, 0.3, (1, 1, 1))
        _ell(ctx, -0.7, 2.2, 0.9, e["ry"] * 0.9, DARK)               # mắt xa
    if e["lid"]:
        lid = e["lid"]
        _seg(ctx, (2.0, 0.9 - lid), (4.4, 0.9 + lid), 0.7, DARK, outline=False)
    # mũi: cánh mũi sáng/tối
    _seg(ctx, (4.4, 2.6), (5.6, 4.4), 0.8, shade(skin, 0.7), outline=False)
    _ell(ctx, 5.2, 4.5, 0.5, 0.4, shade(skin, 0.5))
    # ria mép
    _seg(ctx, (2.6, 4.5), (6.4, 4.4), 1.1, DARK, outline=False)
    # râu cằm: sợi có bóng sáng
    if beard:
        _poly(ctx, [(0.6, 6.8), (6.6, 6.9), (5.4, 11.6), (2.0, 10.8)], (0.10, 0.07, 0.06), lw=0.6)
        _seg(ctx, (2.6, 8.0), (4.6, 8.2), 0.5, mix((0.10, 0.07, 0.06), LIGHT, 0.3), outline=False)
    _mouth(ctx, mouth, e["cor"], expr == "shout")
    ctx.restore()


def _shadow(ctx, w):
    ctx.save()
    ctx.scale(1.0, 0.12)
    ctx.arc(0, 0, w, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.25)
    ctx.fill()


def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    armor = hex2rgb(kit.get("mau_giap", "#212121"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    bob = 1.2 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, bob)
    # cẩm bào sau vai, mặt phải tối (nguồn sáng trái)
    _poly(ctx, [(-50, -34), (-38, -66), (38, -66), (50, -34), (58, 2), (-58, 2)], shade(META_RGB, 0.85), lw=2)
    _poly(ctx, [(20, -60), (38, -66), (50, -34), (58, 2), (34, 2)], shade(META_RGB, 0.6), lw=0)
    # thân áo đỏ + nếp gấp
    _poly(ctx, [(-40, -40), (40, -40), (50, 0), (-50, 0)], cloth, lw=2)
    _poly(ctx, [(16, -40), (40, -40), (50, 0), (22, 0)], shade(cloth, 0.7), lw=0)
    for x0, x1 in ((-30, -36), (-12, -16), (14, 18)):
        _seg(ctx, (x0, -36), (x1, -4), 0.8, shade(cloth, 0.6), outline=False)
    # áo đen (vạt chẽn)
    _poly(ctx, [(-22, -40), (22, -40), (30, -4), (-30, -4)], armor, lw=1.5)
    _seg(ctx, (-22, -40), (0, -26), 2.2, trim, outline=False)
    _seg(ctx, (22, -40), (0, -26), 2.2, trim, outline=False)
    _seg(ctx, (-14, -36), (-22, -10), 1.0, mix(armor, LIGHT, 0.2), outline=False)
    # cổ + bóng đổ của đầu lên cổ
    _poly(ctx, [(-9, -50), (9, -50), (10, -38), (-10, -38)], shade(skin, 0.85), lw=1.2)
    _poly(ctx, [(-9, -50), (9, -50), (9, -46), (-9, -44)], shade(skin, 0.55), lw=0)
    # đai
    _poly(ctx, [(-48, -16), (48, -16), (48, -8), (-48, -8)], META_RGB, lw=1.5)
    _seg(ctx, (-48, -12), (48, -12), 0.8, trim, outline=False)
    _seg(ctx, (30, -9), (34, 12), 2.5, META_RGB)
    # đầu
    _head(ctx, 0, -60, 30, kit, expr, mouth, True)
    ctx.restore()


def _full(ctx, kit, anim, ph, expr, mouth):
    kit2 = dict(kit)
    kit2["khien"] = "none"          # Sở cầm kiếm, không khiên
    if anim in ("die", "dead"):
        _shadow(ctx, 95)
        p = pose(anim, ph, "slash")
        draw_human(ctx, kit2, "sword_shield", anim, ph, 1.0)
        ctx.save()
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
        # cổ nối đầu–thân trong cùng hệ quay với thân
        _seg(ctx, (0, -82), (0, -90), 7, shade(hex2rgb(kit.get("mau_da", "#B07A4F")), 0.9))
        _head(ctx, 0, -92, 9.5, kit, expr, mouth, True)
        ctx.restore()
        return
    _shadow(ctx, 130)
    hanim = anim if anim in ("idle", "walk", "run", "attack") else "idle"
    draw_horse(ctx, kit2, hanim, ph, rider_unit="sword_shield", general=True)
    ranim = "attack" if hanim == "attack" else "idle"
    p = pose(ranim, ph, "slash")
    run = hanim in ("run", "attack")
    bob = (6 if run else 2) * abs(math.sin(TAU * ph))
    sh = _pt((0, -28), 180 + p["lean"], 30)
    hd = _pt(sh, 180 + p["lean"], 12)
    _head(ctx, -4 + hd[0], -70 - bob + hd[1], 9.5, kit, expr, mouth, True)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    kit = dict(kit or {})
    expr = expr if expr in EXPR else "neutral"
    mouth = mouth if mouth in ("X", "A", "E", "I", "O", "U", "F") else "X"
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
