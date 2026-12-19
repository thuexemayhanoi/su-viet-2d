# -*- coding: utf-8 -*-
"""CV21 - Kiệu (palanquin) vẽ kiểu cắt giấy 2D bằng cairo.

Gốc (0, 0) = điểm chạm đất ở giữa kiệu. Hướng sang phải = phía trước.
100 đơn vị = 1,8 m. Kiệu do bốn phu khiêng (hai người mỗi đầu).
Ánh sáng: nguồn chính ở phía trên-trái, bóng đổ về phía phải."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

TAU = math.tau
META = {"id": "CV21", "ten": "Kiệu", "length_m": 2.6, "kind": "vehicle"}

SHADOW = (0.10, 0.07, 0.05)
LIGHT = (1.0, 0.95, 0.85)   # màu ánh sáng trái-trên
POLE_Y = -84.0


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ellipse(ctx, x, y, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    ctx.fill()


def _palette(kit):
    cloth = hex2rgb(kit.get("mau_ao", "#884422"))
    frame = hex2rgb(kit.get("mau_giap", "#665544"))
    trim = hex2rgb(kit.get("mau_vien", "#ddaa33"))
    skin = hex2rgb(kit.get("mau_da", "#c68e5a"))
    return cloth, frame, trim, skin


def _face(ctx, hx, hy, skin, scale=1.0):
    """Đầu với mắt, mày, miệng, tai đọc được ở cỡ nhỏ."""
    _circle(ctx, hx, hy, 8.5 * scale, skin, lw=1.5)
    _circle(ctx, hx + 3.5 * scale, hy - 1 * scale, 1.2 * scale, (0.05, 0.03, 0.02), outline=False)
    _circle(ctx, hx - 1 * scale, hy - 1 * scale, 1.0 * scale, (0.05, 0.03, 0.02), outline=False)
    _seg(ctx, (hx + 1.5 * scale, hy - 4 * scale), (hx + 5 * scale, hy - 4.5 * scale), 1.1 * scale,
         (0.12, 0.08, 0.05), outline=False)
    _seg(ctx, (hx + 2 * scale, hy + 3.5 * scale), (hx + 5 * scale, hy + 3.5 * scale), 1.0 * scale,
         (0.45, 0.20, 0.15), outline=False)
    _circle(ctx, hx - 2 * scale, hy + 1 * scale, 1.6 * scale, shade(skin, 0.85), outline=False)


# ---------------------------------------------------------------- phu khiêng
def _bearer(ctx, x, ph, pal, amp, pole_y, bob, far=False):
    cloth, frame, trim, skin = pal
    tunic = mix(frame, (0.25, 0.20, 0.16), 0.45)
    if far:
        tunic = shade(tunic, 0.78)
        skin = shade(skin, 0.8)
    pants = shade(tunic, 0.6)
    s = math.sin(TAU * ph)
    hip = (x, -50 - bob)
    sh = (x + 3, -78 - bob)

    # tay xa
    _seg(ctx, (x - 2, -79 - bob), (x + 2, pole_y + 4), 6, shade(tunic, 0.75))
    _seg(ctx, (x + 2, pole_y + 4), (x + 6, pole_y + 2), 5, shade(skin, 0.9))

    # chân: có khớp gối, bàn chân đen, bóng tiếp xúc dưới bàn chân
    for sw, col in ((-s, shade(pants, 0.78)), (s, pants)):
        fx = x + amp * sw
        knee = ((x + fx) / 2 + 2, -26 - bob * 0.5)
        foot = (fx, -3)
        _seg(ctx, hip, knee, 9, col)
        _seg(ctx, knee, foot, 8, col)
        _poly(ctx, [(fx - 4, -6), (fx + 9, -5), (fx + 9, 0), (fx - 4, 0)], (0.15, 0.10, 0.07), lw=1)
        _ellipse(ctx, fx + 2, -1, 9, 2.6, SHADOW, 0.35)

    # thân áo: dải sáng trái, dải tối phải
    top_y = sh[1]
    _poly(ctx, [(x - 9, hip[1] + 2), (x + 9, hip[1] + 2), (x + 8, top_y), (x - 8, top_y)], tunic, lw=1.8)
    _poly(ctx, [(x - 8, hip[1] + 2), (x - 4, hip[1] + 2), (x - 4, top_y), (x - 8, top_y)],
          mix(tunic, LIGHT, 0.14), outline=False)
    _poly(ctx, [(x + 4, hip[1] + 2), (x + 9, hip[1] + 2), (x + 8, top_y), (x + 4, top_y)],
          shade(tunic, 0.76), outline=False)
    _seg(ctx, (x - 9, hip[1] + 1), (x + 9, hip[1] + 1), 3, trim, outline=False)

    # đầu + nón lá
    hd = (x + 2, -90 - bob)
    _face(ctx, hd[0], hd[1], skin)
    _poly(ctx, [(hd[0] - 13, hd[1] - 5), (hd[0] + 13, hd[1] - 5), (hd[0] + 1, hd[1] - 19)],
          (0.78, 0.66, 0.40), lw=1.8)
    _poly(ctx, [(hd[0] - 1, hd[1] - 6), (hd[0] + 13, hd[1] - 5), (hd[0] + 1, hd[1] - 19)],
          shade((0.78, 0.66, 0.40), 0.82), outline=False)
    _seg(ctx, (hd[0] - 12, hd[1] - 5), (hd[0] + 12, hd[1] - 5), 2, trim, outline=False)

    # tay gần đặt lên đòn kiệu
    hand = (x + 11, pole_y + 1)
    _seg(ctx, sh, (x + 6, pole_y + 3), 6.5, tunic)
    _seg(ctx, (x + 6, pole_y + 3), hand, 5.5, skin)
    _circle(ctx, hand[0], hand[1], 3.2, skin, lw=1)


# ---------------------------------------------------------------- đòn kiệu
def _poles(ctx, pal, pole_y, state, back=False):
    cloth, frame, trim, skin = pal
    wood = mix(frame, (0.55, 0.40, 0.25), 0.40)
    if back:
        y = pole_y - 6
        _seg(ctx, (-132, y), (132, y), 5, shade(wood, 0.7))
        _circle(ctx, 132, y, 3.5, shade(trim, 0.75), lw=1)
        _circle(ctx, -132, y, 3.5, shade(trim, 0.75), lw=1)
        return
    if state == "broken":
        _seg(ctx, (-132, pole_y), (58, pole_y), 5, wood)
        _seg(ctx, (58, pole_y), (98, -4), 4, shade(wood, 0.9))
        _circle(ctx, -132, pole_y, 3.5, trim, lw=1)
        return
    _seg(ctx, (-132, pole_y), (132, pole_y), 5, wood)
    _seg(ctx, (-132, pole_y - 1.5), (132, pole_y - 1.5), 1.2, mix(wood, LIGHT, 0.3), outline=False)
    _circle(ctx, 132, pole_y, 3.5, trim, lw=1)
    _circle(ctx, -132, pole_y, 3.5, trim, lw=1)


# ---------------------------------------------------------------- nội thất
def _interior(ctx, cloth, skin, trim, burn):
    dark = (0.13, 0.07, 0.05)
    back = mix(cloth, dark, 0.6)
    # vách trong và lưng ghế có chạm khắc ô vuông
    _poly(ctx, [(-36, -98), (36, -98), (36, -64), (-36, -64)], back, lw=1.5)
    for i in range(-3, 4):
        _seg(ctx, (i * 10, -96), (i * 10, -76), 1.2, shade(back, 0.6), outline=False)
    _seg(ctx, (-34, -86), (34, -86), 1.2, shade(back, 0.6), outline=False)
    _poly(ctx, [(-34, -96), (34, -96), (34, -90), (-34, -90)], shade(trim, 0.6), outline=False)
    if not burn:
        # người ngồi: áo, đầu, búi tóc, mặt
        _poly(ctx, [(-12, -72), (16, -72), (19, -62), (-14, -62)], shade(cloth, 0.72), lw=1)
        _circle(ctx, 3, -82, 8, skin, lw=1)
        _circle(ctx, -4, -86, 4, (0.08, 0.06, 0.05), outline=False)  # búi tóc
        _circle(ctx, 0, -83, 1.1, (0.05, 0.03, 0.02), outline=False)
        _circle(ctx, 6, -83, 1.1, (0.05, 0.03, 0.02), outline=False)
        _seg(ctx, (0, -80), (4, -80), 1, (0.12, 0.08, 0.05), outline=False)
        _seg(ctx, (-1, -86.5), (2, -87), 1, (0.08, 0.05, 0.03), outline=False)
        _seg(ctx, (5, -87), (8, -86.5), 1, (0.08, 0.05, 0.03), outline=False)
        # gối tựa bên trái
        _circle(ctx, -26, -73, 6, mix(cloth, trim, 0.3), lw=1)
    # đệm ngồi + đường khâu
    cushion = mix(cloth, (1.0, 0.8, 0.5), 0.2)
    _poly(ctx, [(-34, -68), (34, -68), (34, -60), (-34, -60)], cushion, lw=1)
    for x in (-24, -8, 8, 24):
        _seg(ctx, (x, -67), (x, -61), 1, shade(cushion, 0.7), outline=False)
    _seg(ctx, (-34, -68), (34, -68), 1.5, mix(cushion, LIGHT, 0.35), outline=False)


def _curtains(ctx, cloth, trim):
    # diềm trên có vòm lượn
    val = mix(cloth, trim, 0.35)
    _poly(ctx, [(-40, -101), (40, -101), (40, -93), (-40, -93)], val, lw=1.5)
    for x in range(-36, 40, 12):
        _circle(ctx, x, -93, 3.2, val, lw=1)
    # rèm trái (sáng) và rèm phải (tối), kéo một nửa
    _poly(ctx, [(-40, -92), (-24, -92), (-26, -62), (-40, -58)], mix(cloth, LIGHT, 0.10), lw=1.5)
    _poly(ctx, [(24, -92), (40, -92), (40, -58), (26, -62)], shade(cloth, 0.8), lw=1.5)
    for (x1, y1), (x2, y2) in (((-33, -92), (-35, -64)), ((31, -92), (33, -64))):
        _seg(ctx, (x1, y1), (x2, y2), 1.2, shade(cloth, 0.6), outline=False)
    # tua vàng
    for tx, ty in ((-33, -56), (33, -56)):
        _seg(ctx, (tx, ty - 6), (tx, ty), 1.5, trim, outline=False)
        _circle(ctx, tx, ty + 1, 2.2, trim, lw=0.8)


# ---------------------------------------------------------------- khoang kiệu
def _cabin(ctx, pal, state, ph, pole_y):
    cloth, frame, trim, skin = pal
    burn = state == "burning"
    wall = shade(frame, 0.55) if burn else frame
    roof_c = (0.12, 0.10, 0.09) if burn else (0.22, 0.18, 0.15)

    # bóng khoang hắt xuống sàn (lệch phải)
    _ellipse(ctx, 10, -46, 66, 5, SHADOW, 0.30)
    # sàn gỗ và bệ
    _poly(ctx, [(-50, -50), (52, -50), (56, -44), (-54, -44)], shade(frame, 0.75), lw=1.5)
    _seg(ctx, (-50, -47), (52, -47), 1, shade(frame, 0.55), outline=False)

    # thân: lõi + dải sáng trái + dải tối phải
    _poly(ctx, [(-50, -104), (50, -104), (50, -50), (-50, -50)], wall, lw=2.2)
    _poly(ctx, [(-50, -104), (-42, -104), (-42, -50), (-50, -50)], mix(wall, LIGHT, 0.14), outline=False)
    _poly(ctx, [(34, -104), (50, -104), (50, -50), (34, -50)], shade(wall, 0.74), outline=False)
    _seg(ctx, (-46, -100), (-46, -54), 3, shade(wall, 0.7), outline=False)
    _seg(ctx, (46, -100), (46, -54), 3, shade(wall, 0.7), outline=False)

    # cửa sổ nội thất
    _interior(ctx, cloth, skin, trim, burn)
    _curtains(ctx, cloth, trim)

    # khung gỗ và rìa dưới vàng có đinh
    _seg(ctx, (-50, -58), (50, -58), 3, trim, outline=False)
    for x in (-46, -18, 18, 46):
        _circle(ctx, x, -58, 2, shade(trim, 0.7), outline=False)

    # mái nhiều ngói: mặt sáng trên và bóng hắt dưới mái hiên
    roof = [(-64, -104), (64, -104), (72, -117), (44, -126), (-44, -126), (-72, -117)]
    _poly(ctx, roof, roof_c, lw=2.2)
    _poly(ctx, [(-44, -126), (44, -126), (44, -120), (-44, -120)],
          mix(roof_c, LIGHT, 0.22), outline=False)
    for i in range(-5, 6):
        xb = i * 12
        _seg(ctx, (xb, -104), (xb * 0.78, -122), 1.2, mix(roof_c, (0.5, 0.42, 0.36), 0.35), outline=False)
    _poly(ctx, [(-64, -104), (64, -104), (64, -99), (-64, -99)], shade(roof_c, 0.55), outline=False)
    _seg(ctx, (-44, -124), (44, -124), 4, trim if not burn else shade(trim, 0.5))
    _circle(ctx, -70, -117, 3, trim if not burn else shade(trim, 0.5), lw=1)
    _circle(ctx, 70, -117, 3, trim if not burn else shade(trim, 0.5), lw=1)
    # tua treo mái trái/phải
    for x in (-62, 62):
        _seg(ctx, (x, -106), (x, -98), 1.5, trim if not burn else shade(trim, 0.5), outline=False)

    # kẹp treo khoang vào đòn kiệu
    for x in (-40, 40):
        _poly(ctx, [(x - 5, pole_y - 6), (x + 5, pole_y - 6), (x + 5, pole_y + 6), (x - 5, pole_y + 6)],
              shade(frame, 0.8), lw=1.2)

    if burn:
        for i in range(7):
            x = -52 + i * 17
            y = -110 - (i % 3) * 6 - 4 * abs(math.sin(TAU * ph + i))
            r = 7 + 3 * (i % 2) + 2 * math.sin(TAU * ph * 2 + i)
            _circle(ctx, x, y, r, (1.0, 0.55 + 0.25 * (i % 2), 0.1), outline=False)
            _circle(ctx, x + 2, y + 2, r * 0.5, (1.0, 0.9, 0.4), outline=False)


# ---------------------------------------------------------------- hàm vẽ chính
def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    pal = _palette(kit)
    moving = anim in ("walk", "run", "carry")
    if anim == "run":
        amp = 20.0
    elif moving:
        amp = 13.0
    elif anim == "idle":
        amp = 2.0
    else:
        amp = 0.0
    s = math.sin(TAU * ph)
    bob = 2.0 * abs(s) if moving else 0.8 * abs(s)
    pole_y = POLE_Y - (bob * 0.5 if moving else 0.0)

    ctx.save()

    # bóng đổ đất: bóng lớn lệch phải theo nguồn trái-trên, bóng lõi đậm hơn
    _ellipse(ctx, 26, -1, 150, 10, SHADOW, 0.26)
    _ellipse(ctx, 6, -1, 118, 6, SHADOW, 0.22)

    # phu sau (tối hơn vì xa ánh sáng), đòn sau
    _bearer(ctx, -84, ph, pal, amp, pole_y, bob, far=True)
    _poles(ctx, pal, pole_y, state, back=True)
    _poles(ctx, pal, pole_y, state)

    ctx.save()
    if state == "broken":
        ctx.translate(-60, pole_y)
        ctx.rotate(math.radians(-7))
        ctx.translate(60, -pole_y)
    _cabin(ctx, pal, state, ph, pole_y)
    ctx.restore()

    # phu trước, lệch pha nửa chu kỳ
    _bearer(ctx, 84, ph + 0.5, pal, amp, pole_y, bob)

    ctx.restore()
