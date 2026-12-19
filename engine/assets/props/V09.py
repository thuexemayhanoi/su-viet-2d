# -*- coding: utf-8 -*-
"""V09 - Tên độc: mũi tên tẩm độc, đạo cụ cutout 2D (cairo), Đại Việt thời Trần.

Gốc tọa độ = chỗ cầm (nock/ốp tên). Hướng sang phải. 100 đơn vị = 1,8 m.
Đèn chính ở trên-trái. Bóng đổ gom vào nhóm (push_group), phủ bằng nhiều lớp:
lõi bóng cứng (alpha cao) và vành nửa bóng (penumbra) lệch quanh lõi để mép mềm.
Khi đang cháy, ánh lửa làm bóng nhạt đi. Không đọc file, không random toàn cục."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V09", "ten": "Tên độc", "length_m": 1.04, "kind": "prop",
        "loai": "Tầm xa", "thoi_ky": "1285", "ghi_chu": "Tên tẩm độc, bình độc buộc dưới thân"}

TAU = math.tau
SHADOW = (0.10, 0.07, 0.05)
CORE_A = 0.22           # lõi bóng
HALO_A = 0.05           # mỗi lớp vành mờ
SHADOW_OFF = (4.0, 6.5)  # đèn trên-trái nên bóng lệch xuống-phải
HALO_R = 1.6
IRON = (0.74, 0.74, 0.77)
IRON_HI = (0.97, 0.97, 1.0)
IRON_DK = (0.40, 0.40, 0.45)
WOOD = (0.52, 0.36, 0.20)
WOOD_HI = (0.80, 0.62, 0.40)
WOOD_DK = (0.28, 0.18, 0.10)
POISON = (0.16, 0.34, 0.12)
POISON_HI = (0.66, 0.95, 0.45)
FIRE_A = (1.0, 0.85, 0.30)
FIRE_B = (1.0, 0.45, 0.10)
CLAY = (0.62, 0.42, 0.25)
CLAY_HI = (0.82, 0.64, 0.44)
CLAY_DK = (0.34, 0.21, 0.11)
CORK = (0.88, 0.78, 0.55)
CREAM = (0.93, 0.90, 0.82)


# ---------------------------------------------------------------- tiện ích nội bộ
def _set(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _line_a(ctx, p, q, w, rgb, a=1.0):
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    _set(ctx, rgb, a)
    ctx.move_to(*p)
    ctx.line_to(*q)
    ctx.stroke()


def _ln(ctx, p, q, w, rgb, sh=False, outline=True):
    """Đoạn thẳng có viền. Lượt bóng: tô đặc màu bóng."""
    if sh:
        _line_a(ctx, p, q, w, SHADOW, 1.0)
    else:
        _seg(ctx, p, q, w, rgb, outline)


def _fp(ctx, pts, rgb, sh=False, lw=1.4):
    """Đa giác có viền nâu. Lượt bóng: tô đặc màu bóng."""
    if sh:
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.close_path()
        _set(ctx, SHADOW, 1.0)
        ctx.fill()
    else:
        _poly(ctx, pts, rgb, lw=lw)


def _tri(ctx, pts, rgb, a=1.0):
    """Đa giác không viền (vệt sáng, lửa)."""
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _set(ctx, rgb, a)
    ctx.fill()


def _dot(ctx, x, y, r, rgb, a=1.0):
    ctx.arc(x, y, r, 0, TAU)
    _set(ctx, rgb, a)
    ctx.fill()


def _disc(ctx, x, y, r, rgb, sh=False, lw=1.2):
    """Đĩa có viền. Lượt bóng: tô đặc màu bóng."""
    ctx.arc(x, y, r, 0, TAU)
    if sh:
        _set(ctx, SHADOW, 1.0)
        ctx.fill()
        return
    _set(ctx, rgb)
    ctx.fill_preserve()
    _set(ctx, OUTLINE)
    ctx.set_line_width(lw)
    ctx.stroke()


def _palette(kit):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    # lông vũ: kem pha nhẹ màu kit để vẫn nhận ra phe
    feather = mix(CREAM, cloth, 0.22)
    return {
        "feather": feather,
        "feather_dk": shade(feather, 0.62),
        "trim": trim,
        "cord": shade(cloth, 0.6),
    }


def _angle(anim, ph):
    """Góc nghiêng (độ) theo động tác; dương = cúi xuống."""
    s = math.sin(TAU * ph)
    if anim == "aim":
        return -14 + 1.5 * s
    if anim == "fly":
        return -6 + 3 * s
    return -4 + 1.2 * s


# ---------------------------------------------------------------- các phần
def _front(ctx, k, ph, sh):
    """Dải quấn, đầu sắt hai mảng sáng-tối, lớp độc và giọt độc."""
    _fp(ctx, [(29, -2.5), (33.6, -2.5), (33.6, 2.5), (29, 2.5)], k["trim"], sh, lw=1.2)
    if not sh:
        _line_a(ctx, (29.6, -1.8), (33.0, -1.8), 0.6, mix(k["trim"], (1, 1, 1), 0.5), 0.9)
        _line_a(ctx, (29.6, 1.9), (33.0, 1.9), 0.6, shade(k["trim"], 0.6), 0.9)
    _fp(ctx, [(35, -2.9), (44, 0), (35, 2.9), (33.2, 0)], IRON, sh, lw=1.4)
    if not sh:
        # đèn trên-trái: nửa trên của mũi sáng, nửa dưới tối
        _tri(ctx, [(35.2, -2.6), (43, -0.2), (35.2, 0.0), (33.6, 0)], IRON_HI, 0.9)
        _tri(ctx, [(35.2, 0.1), (43, 0.05), (35.2, 2.6), (33.8, 0.2)], IRON_DK, 0.8)
        _fp(ctx, [(37, -2.0), (43.5, 0), (37, 2.0)], POISON, False, lw=0.8)
        _line_a(ctx, (37.6, -1.2), (42.0, -0.3), 0.7, POISON_HI, 0.9)
        for i in range(2):
            d = (ph + i * 0.5) % 1.0
            y = 2.8 + 7.5 * d
            _dot(ctx, 40.6 + i * 1.4, y, 1.1 * (1 - 0.45 * d), POISON, 1 - 0.6 * d)
            _dot(ctx, 40.2 + i * 1.4, y - 0.35, 0.35, POISON_HI, 0.8 * (1 - d))


def _flame(ctx, ph):
    """Lửa và quầng sáng khi burning, quanh dải quấn giữa thân."""
    for r, a in ((16, 0.10), (10, 0.18), (5, 0.30)):
        _dot(ctx, 24.0, -1.0, r, FIRE_A, a)
    for i in range(3):
        fx = 21.5 + i * 2.5
        h = 6.0 + 2.0 * math.sin(TAU * ph * 3 + i * 1.7)
        _tri(ctx, [(fx - 2.2, -2.0), (fx + 0.2, -2.0 - h), (fx + 2.2, -2.0)], FIRE_B, 0.95)
        _tri(ctx, [(fx - 1.0, -2.0), (fx + 0.1, -2.0 - h * 0.6), (fx + 1.0, -2.0)], FIRE_A, 0.95)


def _feathers(ctx, k, feather, sh):
    """Lông đuôi: hai cánh rõ hình giọt nước, trục lông và nòng; cánh trên sáng, cánh dưới tối."""
    # trục giữa + nòng
    _ln(ctx, (-16, 0), (-1, 0), 1.2, CREAM, sh, outline=False)
    if sh:
        _circle(ctx, -15.5, 0, 1.8, SHADOW, outline=False)
        for s in (-1, 1):
            _fp(ctx, [(-15, 0), (-11, 8.0 * s), (-5, 7.6 * s), (-2, 2.2 * s), (-7, 0.6 * s)], feather, True)
        return
    # cánh trên (đón sáng)
    _fp(ctx, [(-15, 0), (-11, -8.0), (-5, -7.6), (-2, -2.2), (-7, -0.6)], feather, False, lw=1.2)
    _tri(ctx, [(-14.2, -0.5), (-11.0, -6.8), (-6.0, -6.2), (-8.0, -0.8)], mix(feather, (1, 1, 1), 0.25), 0.55)
    _line_a(ctx, (-13.6, -0.2), (-4.0, -4.8), 0.6, shade(feather, 0.7), 0.95)
    # cánh dưới (khuất sáng)
    _fp(ctx, [(-15, 0), (-11, 8.0), (-5, 7.6), (-2, 2.2), (-7, 0.6)], k["feather_dk"], False, lw=1.2)
    _tri(ctx, [(-14.2, 0.5), (-11.0, 6.8), (-6.0, 6.2), (-8.0, 0.8)], feather, 0.35)
    _line_a(ctx, (-13.6, 0.2), (-4.0, 4.8), 0.6, SHADOW, 0.5)
    _dot(ctx, -15.5, 0, 1.4, k["trim"], 0.95)


def _pot(ctx, k, sh):
    """Bình độc đất nung buộc dưới thân: thân tròn, cổ, nắp gỗ; đủ lớn để đọc được."""
    if sh:
        _line_a(ctx, (12, 1.2), (12, 4.0), 1.0, SHADOW)
        _disc(ctx, 12, 8.6, 4.6, SHADOW, sh=True)
        _fp(ctx, [(10.2, 3.6), (13.8, 3.6), (14.2, 5.2), (9.8, 5.2)], SHADOW, sh=True)
        return
    _line_a(ctx, (12, 1.2), (12, 4.0), 0.8, k["cord"])
    _line_a(ctx, (9.5, 4.0), (14.5, 4.0), 0.9, k["cord"])
    _disc(ctx, 12, 8.6, 4.6, CLAY)
    # mặt tối phía dưới-phải (đèn trên-trái)
    ctx.arc(12.5, 9.0, 4.0, 0.15, math.pi * 0.95)
    _set(ctx, CLAY_DK, 0.6)
    ctx.fill()
    # phản quang trên-trái
    _dot(ctx, 10.3, 6.6, 1.3, CLAY_HI, 0.95)
    _fp(ctx, [(10.0, 3.6), (14.0, 3.6), (14.5, 5.2), (9.5, 5.2)], CORK, False, lw=0.9)
    _dot(ctx, 12, 9.0, 2.2, POISON, 0.95)
    _dot(ctx, 11.1, 8.1, 0.6, POISON_HI, 0.95)


def _body(ctx, k, anim, ph, state, sh):
    burning = state == "burning"
    broken = state == "broken"
    back_end = 17.0 if broken else 36.0
    feather = shade(k["feather"], 0.4) if burning else k["feather"]

    # vệt bay (chỉ lượt thật)
    if anim == "fly" and not sh:
        for i in range(3):
            y = -3.0 + 3.0 * i
            _line_a(ctx, (-46 - 4 * i, y), (-20, y), 1.0, (1, 1, 1), 0.18)

    _feathers(ctx, k, feather, sh)

    # thân gỗ: đèn trên-trái, nửa trên sáng, nửa dưới tối
    _ln(ctx, (-14, 0), (back_end, 0), 2.8, WOOD, sh)
    if not sh:
        _line_a(ctx, (-12.5, -0.9), (back_end - 1, -0.9), 0.9, WOOD_HI, 0.95)
        _line_a(ctx, (-12.5, 1.0), (back_end - 1, 1.0), 1.0, WOOD_DK, 0.9)
        for x in (-8, 2, 12):
            _line_a(ctx, (x, -0.4), (x + 2.5, -0.4), 0.4, WOOD_DK, 0.8)

    # dải quấn gần đầu
    _fp(ctx, [(31.5, -2.3), (34.5, -2.3), (34.5, 2.3), (31.5, 2.3)], POISON, sh, lw=0.9)

    _pot(ctx, k, sh)

    if burning and not sh:
        _flame(ctx, ph)

    if broken:
        _fp(ctx, [(back_end, -1.3), (back_end + 1.8, -0.4), (back_end + 0.6, 0.5),
                  (back_end + 2.2, 1.5), (back_end, 1.3)], WOOD, sh, lw=0.9)
        ctx.save()
        ctx.translate(21.5, -3.5)
        ctx.rotate(math.radians(12))
        ctx.translate(-20, 0)
        _ln(ctx, (19.5, 0), (36, 0), 2.8, WOOD, sh)
        if not sh:
            _line_a(ctx, (20.5, -0.9), (35, -0.9), 0.9, WOOD_HI, 0.95)
            _line_a(ctx, (20.5, 1.0), (35, 1.0), 1.0, WOOD_DK, 0.9)
        _front(ctx, k, ph, sh)
        ctx.restore()
    else:
        _front(ctx, k, ph, sh)


def _shadow_pass(ctx, k, anim, ph, state, ang, dx, dy, alpha):
    """Một lớp bóng đã gom nhóm, lệch (dx, dy), phủ với alpha cố định."""
    ctx.save()
    ctx.translate(dx, dy)
    ctx.rotate(math.radians(ang))
    ctx.push_group()
    _body(ctx, k, anim, ph, state, True)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    ctx.restore()


# ---------------------------------------------------------------- hàm chính
def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Gốc = chỗ cầm; 100 đơn vị = 1,8 m. state: normal | burning | broken."""
    k = _palette(kit)
    ang = _angle(anim, ph)

    # lõi bóng: lệch xuống-phải theo đèn trên-trái; lửa làm bóng nhạt đi
    core = CORE_A * (0.65 if state == "burning" else 1.0)
    # bay cao hơn mặt đất nên bóng lệch thêm một chút
    lift = 1.6 if anim == "fly" else 0.0
    ox, oy = SHADOW_OFF[0] + lift, SHADOW_OFF[1] + lift * 0.5

    # vành nửa bóng: bốn bản lệch quanh lõi để mép bóng mềm, không răng cưa
    for j in range(4):
        a = TAU * j / 4 + math.pi / 4
        _shadow_pass(ctx, k, anim, ph, state, ang,
                     ox + HALO_R * math.cos(a), oy + HALO_R * math.sin(a), HALO_A)
    _shadow_pass(ctx, k, anim, ph, state, ang, ox, oy, core)

    # vật thể thật
    ctx.save()
    ctx.rotate(math.radians(ang))
    _body(ctx, k, anim, ph, state, False)
    ctx.restore()
