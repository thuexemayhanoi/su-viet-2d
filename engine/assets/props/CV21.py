# -*- coding: utf-8 -*-
"""Kiệu (palanquin) cho series Sử Việt 2D – cutout bằng cairo.
Gốc (0,0) = điểm chạm đất; hướng sang phải; 100 đơn vị = 1,8 m.
Chỉ dùng math, cairo và các hàm tiện ích của engine.rig."""
import math
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE, draw_human

TAU = math.tau
META = {"id": "CV21", "ten": "Kiệu", "length_m": 3.2, "kind": "vehicle"}

CW = 36          # nửa bề rộng thân kiệu
WH = 56          # chiều cao vách
WOOD = (0.42, 0.28, 0.16)
CORD = (0.32, 0.22, 0.12)
LIGHT_DX = 16    # nguồn sáng phía trên-trái: bóng đổ lệch sang phải
WARM = (1.0, 0.78, 0.40)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ellipse(ctx, cx, cy, rx, ry, rgb, alpha):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, alpha)
    ctx.fill()


def _ground_shadow(ctx, cx, w, alpha):
    """Bóng đổ lệch theo nguồn sáng, cộng bóng tiếp xúc đậm dưới vật."""
    _ellipse(ctx, cx + LIGHT_DX, -1, w / 2.0, 8, (0, 0, 0), alpha)
    _ellipse(ctx, cx, -1, w * 0.22, 4, (0, 0, 0), min(0.45, alpha * 1.8))


def _roof_path(ctx, ty):
    """Đường bao mái cong hai đầu vểnh."""
    ctx.new_path()
    ctx.move_to(-CW - 12, ty - 2)
    ctx.line_to(CW + 12, ty - 2)
    ctx.curve_to(CW + 26, ty - 4, CW + 34, ty - 12, CW + 36, ty - 24)
    ctx.curve_to(CW + 22, ty - 32, CW + 8, ty - 34, 0, ty - 35)
    ctx.curve_to(-CW - 8, ty - 34, -CW - 22, ty - 32, -CW - 36, ty - 24)
    ctx.curve_to(-CW - 34, ty - 12, -CW - 26, ty - 4, -CW - 12, ty - 2)
    ctx.close_path()


def _flames(ctx, pts, ph):
    for i, (x, y) in enumerate(pts):
        f = 0.5 + 0.5 * math.sin(TAU * ph * 2 + i * 1.7)
        _circle(ctx, x, y - 4 * f, 7 + 5 * f, (1.0, 0.55, 0.10), outline=False)
        _circle(ctx, x, y - 3 * f, 4 + 3 * f, (1.0, 0.90, 0.35), outline=False)


def _noble(ctx, robe, skin, hat, trim):
    """Quý nhân ngồi nhìn sang phải, gốc = sàn kiệu (đơn vị đã phóng to)."""
    x, fy = 0.0, 0.0
    hx, hy = x, fy - 34
    # vạt áo có cổ viền vàng và đai
    _poly(ctx, [(x - 9, fy - 6), (x + 9, fy - 6), (x + 7, fy - 22), (x - 7, fy - 22)], robe, lw=1.5)
    _seg(ctx, (x - 9, fy - 6), (x + 9, fy - 6), 2, trim, outline=False)
    _seg(ctx, (x - 7, fy - 15), (x + 7, fy - 15), 1.2, trim, outline=False)
    _poly(ctx, [(x - 5, fy - 22), (x + 5, fy - 22), (x + 2, fy - 26), (x - 2, fy - 26)], shade(robe, 0.85), lw=1)
    # cánh tay cầm quạt
    _seg(ctx, (x + 5, fy - 20), (x + 12, fy - 13), 5, robe)
    _circle(ctx, x + 12, fy - 13, 2.5, skin, outline=False)
    # quạt tròn có nan
    _poly(ctx, [(x + 12, fy - 14), (x + 20, fy - 26), (x + 29, fy - 21), (x + 23, fy - 11)],
          (0.96, 0.92, 0.78), lw=1.0)
    for k in range(3):
        t = (k + 1) / 4
        _seg(ctx, (x + 14, fy - 13), mix((x + 20, fy - 26), (x + 27, fy - 20), t), 0.6,
             (0.45, 0.30, 0.15), outline=False)
    # đầu
    _circle(ctx, hx, hy, 6.5, skin, lw=1.2)
    # mũ quan: chóp đen, cánh chuồn hai bên, ngọc vàng
    _poly(ctx, [(hx - 7, hy - 3), (hx + 7, hy - 3), (hx + 5, hy - 9), (hx - 5, hy - 9)], hat, lw=1.2)
    _poly(ctx, [(hx - 5, hy - 7), (hx - 14, hy - 10), (hx - 12, hy - 6)], hat, lw=0.9)
    _poly(ctx, [(hx + 5, hy - 7), (hx + 14, hy - 10), (hx + 12, hy - 6)], hat, lw=0.9)
    _circle(ctx, hx, hy - 10, 1.3, trim, outline=False)
    # lông mày, mắt, mũi, miệng, râu bạc
    _seg(ctx, (hx - 3, hy - 4.5), (hx + 1.5, hy - 5), 0.9, (0.10, 0.07, 0.04), outline=False)
    _seg(ctx, (hx + 2.5, hy - 5.2), (hx + 5, hy - 5.8), 0.9, (0.10, 0.07, 0.04), outline=False)
    _circle(ctx, hx + 2.8, hy - 2.8, 0.9, (0.05, 0.03, 0.02), outline=False)
    _circle(ctx, hx - 1.8, hy - 2.8, 0.9, (0.05, 0.03, 0.02), outline=False)
    _seg(ctx, (hx + 4.5, hy - 2.5), (hx + 6, hy - 1.5), 0.7, (0.45, 0.25, 0.18), outline=False)
    _seg(ctx, (hx + 1.0, hy + 2.5), (hx + 4.0, hy + 2.5), 0.9, (0.35, 0.10, 0.08), outline=False)
    _poly(ctx, [(hx - 1, hy + 3), (hx + 4, hy + 4), (hx + 1, hy + 10)], (0.85, 0.83, 0.80), outline=False)


def _carrier(ctx, kit, x, ph):
    """Người khiêng: đặt quanh trục x, chân chạm đất; có bóng tiếp xúc riêng."""
    _ellipse(ctx, x + 6, -1, 12, 3.2, (0, 0, 0), 0.32)
    ctx.save()
    ctx.translate(x, 0)
    draw_human(ctx, kit, "civilian", "carry", ph, 0.9)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    lac = shade(cloth, 0.72)
    roof = mix(armor, (0.12, 0.07, 0.04), 0.25)
    interior = mix(shade(lac, 0.5), (0.95, 0.78, 0.50), 0.20)
    robe = mix(cloth, (1.0, 0.95, 0.85), 0.22)
    hat = (0.12, 0.10, 0.10)
    carrier_kit = {"mau_ao": "#6D4C41", "mau_da": kit.get("mau_da", "#C68E5A"),
                   "mau_giap": "#3E2723", "mu": "headwrap", "mau_vien": "#FFC107",
                   "mau_co": "#B71C1C"}

    carried = anim in ("walk", "run", "carry", "attack")
    s = math.sin(TAU * ph)
    if carried:
        bob = (3.0 if anim == "run" else 1.5) * abs(s)
        py = -74.0 - bob
        rock = (0.035 if anim == "run" else 0.02) * s
    else:
        py = -30.0
        rock = 0.0
    fy = py - 6
    ty = fy - WH
    burning = state == "burning"
    broken = state == "broken"

    ctx.save()
    _ground_shadow(ctx, 0, 170, 0.26)

    if carried:
        _carrier(ctx, carrier_kit, -66, (ph + 0.5) % 1)
        _carrier(ctx, carrier_kit, 66, ph)
    else:
        for x in (-62, 62):
            _ellipse(ctx, x + 4, -1, 12, 3.5, (0, 0, 0), 0.30)
            _poly(ctx, [(x - 4, py), (x + 4, py), (x + 5, 0), (x - 5, 0)], shade(lac, 0.8), lw=1.5)
            _seg(ctx, (x - 10, 0), (x + 10, 0), 4, shade(WOOD, 0.7), outline=False)

    # đòn kiệu
    _seg(ctx, (-88, py - 5), (88, py - 5), 5, shade(lac, 0.6), outline=False)
    if broken:
        _seg(ctx, (-88, py), (-6, py), 6, lac)
        _seg(ctx, (30, py + 12), (88, py + 18), 6, lac)
        _circle(ctx, -88, py, 4, trim)
    else:
        _seg(ctx, (-88, py), (88, py), 6, lac)
        _seg(ctx, (-88, py - 2), (88, py - 2), 1.5, mix(lac, (1, 0.9, 0.7), 0.3), outline=False)
        _circle(ctx, -88, py, 4, trim)
        _circle(ctx, 88, py, 4, trim)

    # thân kiệu xoay nhẹ quanh đòn
    ctx.translate(0, py)
    ctx.rotate(rock)
    if broken:
        ctx.translate(-CW, 0)
        ctx.rotate(0.12)
        ctx.translate(CW, 0)
    ctx.translate(0, -py)

    for x in (-22, 22):
        _seg(ctx, (x, py), (x, fy), 3, CORD, outline=False)

    # sàn kiệu
    _poly(ctx, [(-CW - 4, fy), (CW + 4, fy), (CW + 4, fy + 10), (-CW - 4, fy + 10)], lac, lw=1.8)
    _seg(ctx, (-CW - 4, fy + 9), (CW + 4, fy + 9), 2, trim, outline=False)

    # khoang trong
    _poly(ctx, [(-CW + 4, ty + 6), (CW - 4, ty + 6), (CW - 4, fy), (-CW + 4, fy)], interior)
    # vệt sáng ấm từ đèn lồng (vầng mờ đồng tâm)
    lx, ly = 0.0, ty + 22
    for r, a in ((44, 0.06), (30, 0.08), (18, 0.10)):
        _circle(ctx, lx, ly, r, WARM, a, outline=False) if False else None
        ctx.arc(lx, ly, r, 0, TAU); _c(ctx, WARM, a); ctx.fill()
    # bóng mái đổ xuống khoang (nguồn sáng trên-trái: nửa phải tối hơn)
    _poly(ctx, [(-CW + 4, ty + 6), (CW - 4, ty + 6), (CW - 4, ty + 16), (-CW + 4, ty + 16)],
          (0, 0, 0), outline=False)
    ctx.rectangle(-CW + 4, ty + 6, CW * 2 - 8, 10); _c(ctx, (0, 0, 0), 0.30); ctx.fill()
    _poly(ctx, [(-CW + 4, fy - 1), (CW - 4, fy - 1), (CW - 4, fy), (-CW + 4, fy)], shade(lac, 0.6), outline=False)

    # quý nhân (phóng to 1,35)
    ctx.save()
    ctx.translate(4, fy)
    ctx.scale(1.35, 1.35)
    _noble(ctx, robe, skin, hat, trim)
    ctx.restore()

    # đệm ngồi có viền vàng và hoa văn chấm
    _poly(ctx, [(-12, fy - 1), (14, fy - 1), (16, fy - 6), (-14, fy - 6)], mix(cloth, trim, 0.35), lw=1.2)
    _seg(ctx, (-12, fy - 6), (14, fy - 6), 1, trim, outline=False)
    for k in range(4):
        _circle(ctx, -8 + k * 7, fy - 3.5, 1.1, trim, outline=False)

    # bàn trà nhỏ bên trái và chén trà
    _poly(ctx, [(-30, fy - 12), (-16, fy - 12), (-16, fy - 10), (-30, fy - 10)], shade(lac, 0.9), lw=1.2)
    _seg(ctx, (-28, fy - 10), (-28, fy), 2, shade(lac, 0.7), outline=False)
    _seg(ctx, (-18, fy - 10), (-18, fy), 2, shade(lac, 0.7), outline=False)
    _poly(ctx, [(-27, fy - 14), (-23, fy - 14), (-22, fy - 12), (-28, fy - 12)], (0.92, 0.90, 0.82), lw=0.8)
    _seg(ctx, (-30, fy - 18), (-30, fy - 15), 0.9, WOOD, outline=False)

    # đèn lồng treo từ mái
    _seg(ctx, (lx, ty + 2), (lx, ly - 10), 0.9, CORD, outline=False)
    _poly(ctx, [(lx - 6, ly - 10), (lx + 6, ly - 10), (lx + 7, ly), (lx - 7, ly)], (0.95, 0.42, 0.12), lw=1.2)
    _ellipse(ctx, lx, ly - 5, 5, 6, (1.0, 0.85, 0.45), 0.9)
    _seg(ctx, (lx - 6, ly - 4), (lx + 6, ly - 4), 0.8, trim, outline=False)

    # màn trái: buông xuống, nếp gấp và viền vàng
    sw = 2.5 * s if carried else 0.0
    _poly(ctx, [(-CW + 1, ty + 4), (-14, ty + 4), (-15 + sw, fy - 6), (-22 + sw * 0.5, fy - 1), (-CW + 1, fy - 1)],
          cloth, lw=1.6)
    _seg(ctx, (-26, ty + 8), (-26 + sw, fy - 6), 1.5, shade(cloth, 0.8), outline=False)
    _seg(ctx, (-CW + 1, fy - 2), (-14, fy - 2), 2.5, trim, outline=False)
    _seg(ctx, (-CW + 3, ty + 6), (-CW + 3, fy - 4), 1.2, mix(cloth, (1, 1, 1), 0.25), outline=False)

    # màn phải: buộc lên, rủ một dải
    _poly(ctx, [(CW - 12, ty + 2), (CW - 1, ty + 2), (CW - 1, ty + 12), (CW - 12, ty + 12)], shade(cloth, 0.9), lw=1.2)
    _seg(ctx, (CW - 12, ty + 7), (CW - 1, ty + 7), 2, trim, outline=False)
    _poly(ctx, [(CW - 12, ty + 12), (CW - 1, ty + 12), (CW - 2, fy - 8), (CW - 10, fy - 6)],
          shade(cloth, 0.9), lw=1.2)

    # cột góc: trái được chiếu sáng (viền sáng), phải khuất bóng
    _poly(ctx, [(-CW - 2, ty + 2), (-CW + 3, ty + 2), (-CW + 3, fy + 4), (-CW - 2, fy + 4)], lac, lw=1.5)
    _seg(ctx, (-CW - 1, ty + 4), (-CW - 1, fy + 2), 1.2, mix(lac, (1, 0.95, 0.8), 0.45), outline=False)
    _poly(ctx, [(CW - 3, ty + 2), (CW + 2, ty + 2), (CW + 2, fy + 4), (CW - 3, fy + 4)], shade(lac, 0.8), lw=1.5)

    # xà đỉnh vách
    _seg(ctx, (-CW - 3, ty + 2), (CW + 3, ty + 2), 6, lac)

    # mái cong
    _roof_path(ctx, ty)
    _c(ctx, roof); ctx.fill_preserve()
    ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    ctx.save(); _roof_path(ctx, ty); ctx.clip()
    ctx.rectangle(-CW - 40, ty - 40, CW + 10, 22); _c(ctx, (1.0, 0.9, 0.7), 0.18); ctx.fill()
    ctx.rectangle(4, ty - 40, CW + 60, 60); _c(ctx, (0, 0, 0), 0.26); ctx.fill()
    ctx.restore()
    for k in range(3):
        _seg(ctx, (-CW - 18 + k * 6, ty - 22 - k * 4), (CW + 18 - k * 6, ty - 22 - k * 4), 1,
             shade(roof, 0.6), outline=False)
    _seg(ctx, (-CW - 12, ty - 2), (CW + 12, ty - 2), 3, trim, outline=False)
    _circle(ctx, -CW - 36, ty - 24, 3, trim)
    _circle(ctx, CW + 36, ty - 24, 3, trim)
    _circle(ctx, 0, ty - 35, 3.5, trim)

    # đổ khối mặt phải vách
    ctx.rectangle(CW - 14, ty + 4, 16, fy - ty - 4)
    _c(ctx, (0, 0, 0), 0.16); ctx.fill()

    if burning:
        ctx.rectangle(-CW - 40, ty - 40, CW * 2 + 90, fy - ty + 50)
        _c(ctx, (0.1, 0.05, 0.02), 0.35); ctx.fill()
        _flames(ctx, [(-CW - 30, ty - 20), (CW + 30, ty - 18), (-CW + 4, ty + 2), (CW - 6, ty + 4)], ph)

    ctx.restore()
