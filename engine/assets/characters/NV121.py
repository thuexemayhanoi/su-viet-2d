# -*- coding: utf-8 -*-
"""NV121 - Áo Lỗ Xích, tướng cung kỵ Nguyên Mông (1287–1288).
Áo giáp da, áo choàng da lông, mũ lông viền xanh nhạt (kit K16).
Vẽ bằng cairo theo phong cách cắt giấy: viền nâu sẫm, mảng phẳng, ánh sáng từ trên-trái."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, draw_human, pose

META = {"id": "NV121", "ten": "Áo Lỗ Xích", "height": 1.0}

TAU = math.tau
BRAND = hex2rgb("#21618C")
EXPRS = ("neutral", "angry", "determined", "sad", "shout", "smile", "fear")
MOUTHS = ("X", "A", "E", "I", "O", "U", "F")
DARK = (0.12, 0.08, 0.06)
LIP = (0.45, 0.20, 0.15)
WHITE = (0.96, 0.94, 0.90)
TEETH = (0.97, 0.95, 0.90)
BEARD = (0.28, 0.20, 0.13)
MOUTH_GAIN = 1.35   # khẩu hình phóng to để đọc được ở cỡ nhỏ
# khẩu hình: (bán kính x, bán kính y, tâm x, tâm y) theo đơn vị bán kính đầu
VIS = {
    "A": (0.20, 0.27, 0.60, 0.52),
    "E": (0.21, 0.13, 0.60, 0.52),
    "I": (0.24, 0.05, 0.60, 0.52),
    "O": (0.13, 0.15, 0.60, 0.52),
    "U": (0.08, 0.09, 0.62, 0.52),
}
# lông mày: (dy ngoài, dy trong) so với hàng mắt, âm = cao hơn
BROW = {
    "neutral": (-0.30, -0.30), "angry": (-0.42, -0.10), "determined": (-0.30, -0.18),
    "sad": (-0.22, -0.46), "shout": (-0.44, -0.18), "smile": (-0.34, -0.34),
    "fear": (-0.50, -0.50),
}
EYE_H = {"neutral": 0.16, "angry": 0.09, "determined": 0.11, "sad": 0.14,
         "shout": 0.22, "fear": 0.26, "smile": 0.0}
EYE_Y = -0.10
EYE_XS = (0.42, 0.10)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _shadow(ctx, alpha):
    """Bóng đổ dưới chân: ellipse mờ lệch phải theo nguồn sáng trên-trái."""
    ctx.save()
    ctx.translate(6, 1)
    ctx.scale(46, 8)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, (0, 0, 0), alpha)
    ctx.fill()


def _shadow_patch(ctx, poly, alpha):
    ctx.move_to(*poly[0])
    for p in poly[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _c(ctx, (0, 0, 0), alpha)
    ctx.fill()


def _mouth(ctx, cx, cy, r, m, expr):
    """Khẩu hình tiếng Việt. Đầu bán kính 1 tại (cx, cy); miệng ở vùng má-cằm phải."""
    P = lambda u, v: (cx + u * r, cy + v * r)
    W = max(1.6, 0.08 * r)
    if expr in ("shout", "fear") and m == "X":
        m = "O" if expr == "fear" else "A"
    if m == "X":                      # ngậm: m, b, p
        c = {"smile": -0.05, "sad": 0.06, "angry": 0.05, "determined": 0.02}.get(expr, 0.0)
        _c(ctx, DARK)
        ctx.set_line_width(W * 1.3)
        ctx.move_to(*P(0.44, 0.50 + c))
        ctx.curve_to(*P(0.54, 0.48), *P(0.68, 0.48), *P(0.82, 0.50 + c))
        ctx.stroke()
        if expr == "smile":
            _seg(ctx, P(0.44, 0.50), P(0.38, 0.40), W, DARK, outline=False)
            _seg(ctx, P(0.82, 0.50), P(0.88, 0.40), W, DARK, outline=False)
        return
    if m == "F":                      # ph, v: răng trên chạm môi dưới
        _poly(ctx, [P(0.44, 0.38), P(0.70, 0.38), P(0.70, 0.48), P(0.44, 0.48)],
              TEETH, lw=max(1.2, 0.05 * r))
        _poly(ctx, [P(0.40, 0.48), P(0.74, 0.48), P(0.70, 0.60), P(0.44, 0.60)], LIP, lw=max(1.2, 0.05 * r))
        return
    rx, ry, mx, my = VIS.get(m, VIS["E"])
    rx *= MOUTH_GAIN
    ry *= MOUTH_GAIN
    if expr == "shout":
        ry *= 1.4
    elif expr == "fear":
        ry *= 1.2
    elif expr == "smile":
        ry *= 0.6
    ctx.save()
    ctx.translate(*P(mx, my))
    ctx.scale(rx * r, ry * r)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, (0.20, 0.05, 0.04))
    ctx.fill_preserve()
    _c(ctx, LIP)
    ctx.set_line_width(W)
    ctx.stroke()
    # răng trên (A, E, I) và lưỡi (A, O)
    if m in ("A", "E", "I") and ry * r > 2.0:
        top = my - ry * 0.55
        _poly(ctx, [P(mx - rx * 0.8, top), P(mx + rx * 0.8, top),
                    P(mx + rx * 0.7, top + ry * 0.35), P(mx - rx * 0.7, top + ry * 0.35)],
              TEETH, outline=False)
    if m in ("A", "O") and ry * r > 3.0:
        _circle(ctx, *P(mx + 0.02, my + ry * 0.45), max(1.4, ry * r * 0.38),
                (0.78, 0.38, 0.32), outline=False)


def _face(ctx, cx, cy, r, kit, expr, mouth):
    """Đầu nhìn sang phải: khối sáng-tối theo nguồn trên-trái, mắt to, lông mày, râu dê."""
    skin = hex2rgb(kit.get("mau_da", "#C9A27A"))
    P = lambda u, v: (cx + u * r, cy + v * r)
    L = lambda w: max(1.0, w * r)
    lw = max(1.5, 0.07 * r)
    _circle(ctx, cx, cy, r, shade(skin, 0.74), lw=lw)
    # mảng sáng trên-trái (khối đầu)
    _circle(ctx, cx - 0.18 * r, cy - 0.16 * r, 0.80 * r, skin, outline=False)
    # bóng cạnh phải mặt (đậm hơn để tách khối)
    _shadow_patch(ctx, [P(0.55, -0.80), P(0.98, -0.20), P(0.92, 0.55), P(0.40, 0.90), P(0.70, 0.10)], 0.14)
    # bóng vành mũ lên trán
    _shadow_patch(ctx, [P(-0.90, -0.62), P(0.80, -0.62), P(0.70, -0.44), P(-0.80, -0.44)], 0.22)
    # má hồng và nếp mũi-miệng
    _circle(ctx, cx + 0.40 * r, cy + 0.20 * r, 0.20 * r, mix(skin, (0.85, 0.35, 0.30), 0.35), outline=False)
    _seg(ctx, P(0.70, 0.10), P(0.76, 0.36), L(0.05), shade(skin, 0.6), outline=False)
    # mắt: hạnh nhân to, mống và điểm sáng
    for ex in EYE_XS:
        if expr == "smile":
            _seg(ctx, P(ex - 0.14, EYE_Y + 0.02), P(ex, EYE_Y - 0.12), L(0.09), DARK, outline=False)
            _seg(ctx, P(ex, EYE_Y - 0.12), P(ex + 0.14, EYE_Y + 0.02), L(0.09), DARK, outline=False)
        else:
            h = EYE_H.get(expr, 0.16)
            _poly(ctx, [P(ex - 0.17, EYE_Y), P(ex, EYE_Y - h), P(ex + 0.17, EYE_Y), P(ex, EYE_Y + 0.7 * h)],
                  WHITE, outline=False)
            _circle(ctx, *P(ex + 0.03, EYE_Y), 0.10 * r + 0.6, DARK, outline=False)
            _circle(ctx, *P(ex + 0.06, EYE_Y - 0.04), max(0.9, 0.03 * r), WHITE, outline=False)
            if expr in ("angry", "determined"):   # mí trên sụp
                _seg(ctx, P(ex - 0.17, EYE_Y - 0.02), P(ex + 0.17, EYE_Y - h - 0.02), L(0.08), DARK, outline=False)
    # lông mày dày
    outer, inner = BROW.get(expr, BROW["neutral"])
    for ex in EYE_XS:
        _seg(ctx, P(ex - 0.17, EYE_Y + outer), P(ex + 0.17, EYE_Y + inner), L(0.11), (0.14, 0.09, 0.07), outline=False)
    # mũi
    _poly(ctx, [P(0.66, -0.10), P(0.98, 0.18), P(0.66, 0.22)], shade(skin, 0.82), lw=max(1.0, 0.05 * r))
    # ria
    _seg(ctx, P(0.72, 0.30), P(0.94, 0.27), L(0.07), (0.12, 0.09, 0.07), outline=False)
    # râu dê tướng: hạ thấp và lùi về cằm để không đè khẩu hình
    _poly(ctx, [P(0.46, 0.70), P(0.86, 0.70), P(0.72, 1.12), P(0.62, 1.14)], BEARD, lw=max(1.0, 0.04 * r))
    _seg(ctx, P(0.62, 0.78), P(0.66, 1.04), L(0.03), mix(BEARD, (1, 1, 1), 0.25), outline=False)
    _mouth(ctx, cx, cy, r, mouth, expr)


def _hat(ctx, cx, cy, r, kit):
    """Mũ lông Mông Cổ: vòm lông có đường tóc, vành xanh nhạt."""
    P = lambda u, v: (cx + u * r, cy + v * r)
    L = lambda w: max(1.0, w * r)
    fur = (0.58, 0.46, 0.32)
    fur_d = (0.40, 0.30, 0.20)
    band = hex2rgb(kit.get("mau_vien", "#90CAF9"))
    lw = max(1.5, 0.06 * r)
    _poly(ctx, [P(-0.70, -0.60), P(-1.25, 0.10), P(-1.00, 0.90), P(-0.55, 0.30)], fur_d, lw=lw)
    ctx.move_to(*P(-0.80, -0.70))
    ctx.curve_to(*P(-0.95, -1.40), *P(-0.55, -2.00), *P(0.00, -2.00))
    ctx.curve_to(*P(0.55, -2.00), *P(0.90, -1.40), *P(0.80, -0.70))
    ctx.close_path()
    _c(ctx, fur); ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    # mảng tối bên phải vòm (khối)
    _shadow_patch(ctx, [P(0.10, -2.00), P(0.55, -2.00), P(0.90, -1.40), P(0.80, -0.70), P(0.30, -0.70), P(0.45, -1.40)], 0.18)
    for u in (-0.40, -0.05, 0.30):
        _seg(ctx, P(u, -1.85), P(u * 0.7, -1.05), L(0.05), shade(fur, 0.78), outline=False)
    _seg(ctx, P(-0.50, -1.70), P(-0.30, -1.30), L(0.06), mix(fur, (1, 1, 1), 0.35), outline=False)
    _poly(ctx, [P(-0.95, -0.85), P(1.05, -0.85), P(1.08, -0.58), P(-0.95, -0.58)], band, lw=lw)
    _seg(ctx, P(-0.85, -0.76), P(0.95, -0.76), L(0.04), mix(band, (1, 1, 1), 0.4), outline=False)


def _vest(ctx, hip, sh, lean, kit):
    """Giáp da ghép dải, phủ thân, dây đai màu nhận diện."""
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    pts = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
           (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, pts, armor, lw=1.5)
    _poly(ctx, [pts[1], pts[2], pts[3], mix(pts[0], pts[3], 0.5)], shade(armor, 0.65), outline=False)
    for i in (1, 2):
        t = i / 3
        _seg(ctx, mix(pts[0], pts[3], t), mix(pts[1], pts[2], t), 1.0, shade(armor, 0.6), outline=False)
    _seg(ctx, pts[0], pts[1], 3.5, BRAND, outline=False)
    # rim light trên vai (nguồn trên-trái)
    _seg(ctx, (sh[0] - 7 * n[0] - 2, sh[1] - 4), (sh[0] - 1 * n[0], sh[1] - 9), 1.6, mix(armor, (1, 1, 1), 0.35), outline=False)


def _bust(ctx, kit, ph, expr, mouth):
    """Cận cảnh nửa người: gốc giữa ngực, đầu cao khoảng 60 đơn vị."""
    cloth = hex2rgb(kit.get("mau_ao", "#1F3A5F"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    skin = hex2rgb(kit.get("mau_da", "#C9A27A"))
    cape = shade(BRAND, 0.8)
    bob = 1.5 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, bob)
    ctx.rectangle(-100, -130, 200, 190)
    ctx.clip()
    _poly(ctx, [(-62, -30), (-88, -6), (-90, 60), (-60, 60)], cape, lw=2)
    body = [(-72, 60), (-74, 2), (-60, -26), (-24, -38), (24, -38), (60, -26), (74, 2), (72, 60)]
    _poly(ctx, body, cloth, lw=2)
    _poly(ctx, [(-52, 60), (-54, 0), (-30, -22), (30, -22), (54, 0), (52, 60)], armor, lw=1.5)
    for y in (12, 30, 48):
        _seg(ctx, (-54, y), (54, y), 1.2, shade(armor, 0.6), outline=False)
    _seg(ctx, (-56, 36), (56, 36), 6, BRAND, outline=False)
    _seg(ctx, (-68, 4), (-56, -22), 3, mix(cloth, (1, 1, 1), 0.30), outline=False)
    _shadow_patch(ctx, [(0, -38), (24, -38), (60, -26), (74, 2), (72, 60), (0, 60)], 0.22)
    # cằm đổ bóng xuống cổ
    _shadow_patch(ctx, [(-16, -44), (16, -44), (16, -30), (-16, -30)], 0.30)
    _poly(ctx, [(-14, -46), (14, -46), (15, -28), (-15, -28)], shade(skin, 0.85), lw=1.5)
    _poly(ctx, [(-28, -36), (28, -36), (0, -22)], cloth, lw=1.5)
    _hat(ctx, 0, -66, 28, kit)
    _face(ctx, 0, -66, 28, kit, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân quay mặt phải, gốc chạm đất (100 đơn vị = 1,8 m).
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị."""
    if expr not in EXPRS:
        expr = "neutral"
    if mouth not in MOUTHS:
        mouth = "X"
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
        return
    h = META["height"]
    k2 = dict(kit)
    k2["mu"] = "none"
    _shadow(ctx, 0.34)
    ctx.save()
    ctx.scale(h, h)
    draw_human(ctx, k2, "archer", anim, ph, 1.0, cape=True, beard=False)
    p = pose(anim, ph, "bow")
    hip = (0, -50 - p["bob"]) if not p["sit"] else (0, -28)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    _vest(ctx, hip, sh, lean, kit)
    _hat(ctx, head[0], head[1], 11.0, kit)
    _face(ctx, head[0], head[1], 11.0, kit, expr, mouth)
    ctx.restore()
    ctx.restore()
