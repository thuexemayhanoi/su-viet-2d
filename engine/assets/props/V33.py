# -*- coding: utf-8 -*-
"""V33 - Súng hỏa mai (musket) cho series Sử Việt 2D, kiểu cắt giấy bằng cairo.

Gốc tọa độ = điểm cầm tay. Nòng hướng sang phải. 100 đơn vị = 1,8 m; súng dài ~1,5 m (≈83 đơn vị).
Góc dương = nòng chúc xuống (y hướng xuống).
Ánh sáng: một nguồn chính từ trên-trái. Bóng đổ là lớp mờ lệch xuống-phải trong hệ thế giới.
Chỉ dùng math và các hàm tiện ích của engine.rig."""
import math
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix

META = {"id": "V33", "ten": "Súng hỏa mai", "length_m": 1.5, "kind": "weapon"}

TAU = math.tau
WOOD = (0.48, 0.31, 0.16)
WOOD_DK = (0.33, 0.20, 0.10)
WOOD_LT = (0.66, 0.46, 0.27)
IRON = (0.34, 0.35, 0.38)
IRON_HI = (0.78, 0.80, 0.84)
IRON_DK = (0.20, 0.21, 0.23)
SHADOW = (0.16, 0.11, 0.07)
CHAR = (0.20, 0.14, 0.10)
SH_X, SH_Y = 5.0, 7.0          # bóng đổ: lệch xuống-phải (nguồn sáng trên-trái)
MUZZLE_X = 54.0
MUZZLE_Y = -5.0


def _anim(anim, ph):
    """Thông số khung hình: góc nòng (độ), lùi giật (dx), lửa, tuổi khói, nạp đạn, cò."""
    s = math.sin(TAU * ph)
    a = {"ang": 18.0 + 2.0 * s, "dx": 0.0, "bob": 0.8 * s, "flash": 0.0,
         "smoke": -1.0, "ram": 0.0, "cock": 1.0}
    if anim in ("walk", "run", "carry"):
        k = 1.5 if anim == "run" else 1.0
        a["ang"] = -8.0 + 2.0 * s * k
        a["bob"] = 1.5 * abs(s) * k
    elif anim in ("aim", "attack", "fire"):
        if ph < 0.45:                          # đưa súng lên ngắm
            e = 0.5 - 0.5 * math.cos(math.pi * ph / 0.45)
            a["ang"] = 22.0 * (1.0 - e)
        elif ph < 0.6:                         # bóp cò, giật lùi
            f = (ph - 0.45) / 0.15
            kick = math.sin(math.pi * f)
            a["ang"] = -3.0 * kick
            a["dx"] = -3.0 * kick
            a["cock"] = 0.0
            a["flash"] = max(0.0, 1.0 - (ph - 0.45) / 0.10)
            a["smoke"] = (ph - 0.45) / 0.5
        else:                                  # nạp đạn
            r = (ph - 0.6) / 0.4
            a["ang"] = 35.0 * math.sin(math.pi * r)
            a["ram"] = math.sin(math.pi * min(1.0, max(0.0, (r - 0.1) / 0.8)))
            a["cock"] = 0.0
            a["smoke"] = (ph - 0.45) / 0.5
            if ph > 0.95:
                a["cock"] = 1.0
    return a


def _fill(ctx, pts, rgb, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _body(ctx, cloth, red, brass, state, ph, cock, ram):
    """Vẽ thân súng (không bóng). Bóng được vẽ riêng bằng cùng hàm trong nhóm mờ."""
    burn = state == "burning"
    broke = state == "broken"
    wood = CHAR if burn else WOOD

    def P(pts, rgb, lw=1.4):
        _poly(ctx, pts, rgb, outline=True, lw=lw)

    def L(p, q, w, rgb, ol=True):
        _seg(ctx, p, q, w, rgb, outline=ol)

    # báng + thân gỗ, sáng trên, tối dưới (hình trụ)
    stock = [(-32, -5), (-34, 7), (-28, 9), (-14, 7), (6, 4), (40, 1), (42, -3), (8, -3), (-8, -6), (-24, -7)]
    P(stock, wood)
    _poly(ctx, [(-33, 6), (-27, 8), (-14, 6), (6, 4), (40, 1), (38, 0.2), (6, 2.2), (-14, 3.8), (-27, 4.6)],
          shade(wood, 0.70), outline=False)
    L((-30, -4), (4, -4.6), 1.1, WOOD_LT, False)           # dải sáng trên báng
    L((-22, -1), (-8, -1.5), 0.8, WOOD_DK, False)          # vân gỗ
    L((12, 0.5), (34, -0.5), 0.8, WOOD_DK, False)
    # bịt đồng đầu báng + vòng dây đeo
    P([(-35, -6), (-31, -6), (-30, 9), (-35, 8)], brass, lw=1.0)
    _circle(ctx, -20, 3, 2.6, brass, lw=1.0)
    # quấn cán (kit mau_ao)
    P([(20, -4), (24, -4), (24, 5), (20, 5)], cloth, lw=1.0)

    # nòng sắt hình trụ: sáng trên, tối dưới
    L((-2, MUZZLE_Y), (MUZZLE_X, MUZZLE_Y), 5.5, IRON)
    L((-2, -7.4), (51, -7.4), 1.2, IRON_HI, False)
    L((-2, -2.2), (51, -2.2), 1.4, IRON_DK, False)
    # vòng đồng trên nòng
    for x in (20, 38):
        P([(x - 1.5, -9), (x + 1.5, -9), (x + 1.5, -1), (x - 1.5, -1)], brass, lw=0.8)
    P([(47, -9), (54, -9), (54, -1), (47, -1)], brass, lw=1.0)   # vành đồng miệng nòng
    P([(51, -12.5), (53.5, -12.5), (53.5, -9), (51, -9)], IRON, lw=0.8)  # ruồi ngắm

    # ống cần thông và đầu cần thông
    for x in (12, 28):
        P([(x - 2, -2), (x + 2, -2), (x + 2, 2.5), (x - 2, 2.5)], IRON, lw=1.0)

    # bản khóa (lock plate) với đinh tán
    P([(-8, -13), (10, -13), (10, -4), (-8, -4)], IRON_DK, lw=1.4)
    L((-6, -11), (8, -11), 0.8, IRON_HI, False)
    _circle(ctx, -5, -7, 0.9, IRON_HI, outline=False)
    _circle(ctx, 7, -7, 0.9, IRON_HI, outline=False)
    # chảo mồi và nắp chảo
    P([(-1, -11), (9, -11), (9, -8), (-1, -8)], IRON_HI, lw=1.0)
    P([(9, -15), (12, -15), (12, -7), (9, -7)], IRON, lw=1.0)
    # búa cò: dựng đứng khi sẵn sàng, hạ xuống khi vừa bắn
    tip = (-4, -23) if cock > 0.5 else (3, -8)
    L((-3, -13), tip, 3.6, IRON)
    L((-3, -13), tip, 1.2, IRON_HI, False)

    # vòng che cò (cò là đoạn ngắn, vòng che rõ hình)
    L((-6, -4), (-8, 8), 2, IRON)
    L((-8, 8), (8, 8), 2, IRON)
    L((8, 8), (10, -4), 2, IRON)
    L((-1, -4), (0, 3), 1.8, IRON_DK, False)               # cò
    # tua đỏ (kit mau_co)
    L((-6, -4), (-10, 7), 1.6, red, False)
    _circle(ctx, -10, 9, 2.4, red, outline=False)

    # cần thông (rút ra khi nạp)
    if ram > 0.05:
        y = 3 + 9 * ram
        L((-4, y), (46 + 14 * ram, y), 1.6, WOOD_LT)
        _circle(ctx, 46 + 14 * ram, y, 1.3, brass, outline=False)

    # hỏng: nứt và mảnh gỗ nối với báng
    if broke:
        L((-6, -2), (10, 4), 1.2, (0.12, 0.08, 0.05), False)
        P([(-16, 6), (-8, 8), (-6, 3), (-14, 1)], WOOD, lw=1.0)

    # lửa cháy trên báng
    if burn:
        for i in range(4):
            fl = 2.0 * math.sin(TAU * ph * 3 + i)
            _circle(ctx, -18 + i * 9, -9 - (i % 2) * 4 + fl, 4 + (i % 2) * 2, (1.0, 0.55, 0.10), outline=False)
            _circle(ctx, -18 + i * 9, -8 + fl, 2.5, (1.0, 0.9, 0.4), outline=False)


def _effects(ctx, a, mx, my):
    """Lửa nòng và khói trong tọa độ thế giới."""
    f = a["flash"]
    if f > 0:
        # tia lửa hình sao phía trước miệng nòng
        pts = []
        for i in range(10):
            r = (14 if i % 2 == 0 else 6) * f
            ang = TAU * i / 10
            pts.append((mx + 10 + r * math.cos(ang), my + r * math.sin(ang) * 0.8))
        _fill(ctx, pts, (1.0, 0.80, 0.25), 0.95)
        _circle(ctx, mx + 12, my - 1, 7 * f, (1.0, 0.95, 0.70), outline=False)
    age = a["smoke"]
    if 0 <= age < 1:
        for k in range(6):
            r = 5 + 3 * k + 6 * age
            x = mx + 8 + k * 9 * (0.4 + age)
            y = my - 5 - k * 4 - age * 12
            ctx.arc(x, y, r, 0, TAU)
            ctx.set_source_rgba(0.55, 0.52, 0.48, (1 - age) * 0.45)
            ctx.fill()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ súng hỏa mai. Gốc = điểm cầm tay, nòng hướng phải.
    anim: idle | walk | run | carry | aim | attack | fire. state: normal | burning | broken."""
    ph = ph % 1.0
    trim = hex2rgb(kit.get("mau_vien", "#C9A227"))
    cloth = hex2rgb(kit.get("mau_ao", "#884422"))
    red = hex2rgb(kit.get("mau_co", "#AA2222"))
    brass = mix(trim, (0.45, 0.30, 0.10), 0.35)

    a = _anim(anim, ph)
    th = math.radians(a["ang"])
    cs, sn = math.cos(th), math.sin(th)

    ctx.save()
    ctx.translate(0, -a["bob"])

    # bóng đổ mờ: gom trong nhóm để các phần chồng nhau không đậm dần
    ctx.save()
    ctx.translate(SH_X, SH_Y)
    ctx.rotate(th)
    ctx.translate(a["dx"], 0)
    ctx.push_group()
    _body_shadow(ctx)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(0.38)
    ctx.restore()

    # thân súng thật
    ctx.save()
    ctx.rotate(th)
    ctx.translate(a["dx"], 0)
    _body(ctx, cloth, red, brass, state, ph, a["cock"], a["ram"])
    ctx.restore()

    # lửa và khói theo tọa độ thế giới
    lx = MUZZLE_X + a["dx"]
    mx = lx * cs - MUZZLE_Y * sn
    my = lx * sn + MUZZLE_Y * cs
    _effects(ctx, a, mx, my)

    ctx.restore()


def _body_shadow(ctx):
    """Hình bóng đổ: khối đơn sắc gộp từ các phần chính của súng (không viền)."""
    _poly(ctx, [(-34, -6), (-34, 9), (-14, 7), (6, 4), (40, 1), (42, -4), (8, -4), (-8, -7), (-24, -8)],
          SHADOW, outline=False)
    _poly(ctx, [(-2, -8), (56, -8), (56, -2), (-2, -2)], SHADOW, outline=False)
    _poly(ctx, [(-10, -15), (12, -15), (12, -3), (-10, -3)], SHADOW, outline=False)
