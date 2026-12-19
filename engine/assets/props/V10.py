# -*- coding: utf-8 -*-
"""V10 – Hỏa tiễn: mũi tên thân tre buộc ống hỏa dược bọc giấy dó, dùng trong hỏa công.

Gốc (0, 0) = chỗ cầm tay ở giữa thân; mũi hướng sang phải. 100 đơn vị = 1,8 m.
Nguồn sáng: mặt trời phía trên-trái. Mọi bộ phận có viền sáng (mép trên) và dải tối (mép dưới),
bóng đổ theo silhouette lệch xuống-phải, cộng bóng tiếp xúc đất.
Trạng thái: normal | burning (châm lửa ở đầu ngòi) | broken (thân gãy, không lửa)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V10", "ten": "Hỏa tiễn", "length_m": 1.0, "kind": "prop"}

TAU = math.tau
BAMBOO = (0.82, 0.70, 0.42)
BAMBOO_DK = (0.52, 0.38, 0.19)
PAPER = (0.80, 0.72, 0.56)     # giấy dó bọc hỏa dược
POWDER = (0.18, 0.14, 0.11)    # ngòi thuốc
IRON = (0.74, 0.75, 0.78)      # mũi sắt
FEATHER = (0.93, 0.90, 0.84)   # lông chim
SOOT = (0.12, 0.10, 0.09)
RIM = (1.0, 0.98, 0.90)        # viền sáng cạnh trên (ánh mặt trời)

TAIL_X = -24.0                 # đuôi – tổng dài 56 đơn vị ≈ 1,0 m
TIP_X = 32.0                   # đầu mũi sắt
PACKET_X0, PACKET_X1 = 4.0, 20.0
FUSE_END = (0.0, -7.5)         # đầu ngòi (điểm châm lửa), nhô lên khỏi ống
SUN = (-0.7, -0.7)             # hướng về nguồn sáng (trên-trái)

SILHOUETTE = [(TAIL_X, -8.0), (TAIL_X + 14, -7.0), (TAIL_X + 14, -2.2), (-10.0, -2.6),
              (PACKET_X0, -4.8), (PACKET_X1, -4.8), (28.0, -4.8), (TIP_X, 0.0),
              (28.0, 4.8), (PACKET_X1, 4.8), (PACKET_X0, 4.8), (-10.0, 2.6),
              (TAIL_X + 14, 2.2), (TAIL_X + 14, 7.0), (TAIL_X, 8.0)]


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _sun_edge(ctx, x0, y0, x1, y1, w=0.9, a=0.85):
    """Viền sáng ở mép hướng về nguồn sáng: đậm hơn để đọc được ở cỡ nhỏ."""
    ctx.set_line_cap(1)
    ctx.set_source_rgba(RIM[0], RIM[1], RIM[2], a * max(0.0, -SUN[1]))
    ctx.set_line_width(w)
    ctx.move_to(x0, y0)
    ctx.line_to(x1, y1)
    ctx.stroke()


def _band(ctx, x0, x1, y0, y1, rgb, a=1.0):
    """Dải màu phẳng không viền (dùng cho khối sáng/tối)."""
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _drop_shadow(ctx, ph=0.0, anim="idle"):
    """Bóng đổ cutout (hai lớp lệch xuống-phải) + bóng đất + bóng tiếp xúc đậm dưới trọng tâm."""
    fly = anim == "fly"
    k = 0.45 if fly else 1.0
    for ox, oy, a in ((3.6, 4.8, 0.14), (2.4, 3.4, 0.26)):
        ctx.move_to(SILHOUETTE[0][0] + ox, SILHOUETTE[0][1] + oy)
        for x, y in SILHOUETTE[1:]:
            ctx.line_to(x + ox, y + oy)
        ctx.close_path()
        ctx.set_source_rgba(0.05, 0.03, 0.02, a * k)
        ctx.fill()
    # vệt đất: ellipse dẹt, scale trước khi tạo path arc
    gy = 8.5 + (14.0 if fly else 0.0)
    for r, ga in ((28.0, 0.08), (16.0, 0.12)):
        ctx.save()
        ctx.translate(4.0, gy)
        ctx.scale(1.0, 0.15 if r > 20 else 0.12)
        ctx.arc(0.0, 0.0, r, 0, TAU)
        ctx.restore()
        ctx.set_source_rgba(0.05, 0.03, 0.02, ga * (0.5 if fly else 1.0))
        ctx.fill()


def _streak(ctx, ph):
    """Vệt chuyển động phía sau đuôi khi bay."""
    ctx.set_line_cap(1)
    for i in range(3):
        a = 0.30 - 0.08 * i
        L = 12 + 6 * math.sin(TAU * ph + i * 1.1)
        y = -1.5 + i * 1.5
        ctx.set_source_rgba(1.0, 1.0, 0.95, a)
        ctx.set_line_width(1.8 - 0.4 * i)
        ctx.move_to(TAIL_X - 2 - L, y)
        ctx.line_to(TAIL_X - 2, y * 0.5)
        ctx.stroke()


def _fletch(ctx, kit):
    """Hai lá lông: lá trên đón sáng, lá dưới tối; có nan lông và dây buộc vàng viền."""
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    top = [(TAIL_X, -1.0), (TAIL_X + 9, -8.0), (TAIL_X + 14, -6.5), (TAIL_X + 10, -1.0)]
    bot = [(TAIL_X, 1.0), (TAIL_X + 9, 8.0), (TAIL_X + 14, 6.5), (TAIL_X + 10, 1.0)]
    _poly(ctx, bot, shade(FEATHER, 0.66), lw=1.4)
    _poly(ctx, top, mix(FEATHER, (1, 1, 1), 0.3), lw=1.4)
    # khe giữa hai lá (làm rõ hai lông tách nhau)
    _seg(ctx, (TAIL_X + 1, 0.0), (TAIL_X + 13, 0.0), 0.9, SOOT, outline=False)
    # nan lông: vạch đậm trên lá trên, nhạt trên lá dưới
    for t in (0.35, 0.65):
        _seg(ctx, (TAIL_X + 1, -0.6), (TAIL_X + 1 + 9 * t, -0.6 - 6.8 * t), 0.6,
             shade(FEATHER, 0.6), outline=False)
        _seg(ctx, (TAIL_X + 1, 0.6), (TAIL_X + 1 + 9 * t, 0.6 + 6.8 * t), 0.6,
             shade(FEATHER, 0.5), outline=False)
    _sun_edge(ctx, TAIL_X + 1, -7.5, TAIL_X + 12, -6.1, 1.0, 0.9)
    # dây buộc lông
    _seg(ctx, (TAIL_X + 12, -4.2), (TAIL_X + 12, 4.2), 2.6, trim, outline=False)
    _seg(ctx, (TAIL_X + 12.8, -3.2), (TAIL_X + 12.8, 3.2), 0.9, mix(trim, (1, 1, 0.9), 0.55), outline=False)


def _shaft(ctx, x0, x1):
    """Thân tre: dải sáng trên, dải tối dưới, mắt tre có viền sáng và tối."""
    _poly(ctx, [(x0, -2.3), (x1, -2.3), (x1, 2.3), (x0, 2.3)], BAMBOO, lw=1.4)
    _band(ctx, x0, x1, -2.3, -0.6, mix(BAMBOO, (1, 1, 0.92), 0.35), 0.8)
    _band(ctx, x0, x1, 1.0, 2.3, shade(BAMBOO, 0.62), 0.85)
    _sun_edge(ctx, x0, -2.1, x1, -2.1, 0.9, 0.85)
    for nx in (-16.0, -6.0, 12.0):
        if x0 < nx < x1:
            _seg(ctx, (nx, -2.5), (nx, 2.5), 1.4, BAMBOO_DK, outline=False)
            _seg(ctx, (nx + 0.9, -1.8), (nx + 0.9, 2.0), 0.6, mix(BAMBOO, (1, 1, 0.9), 0.6), outline=False)


def _head(ctx, kit):
    """Mũi sắt hình lá: sống mũi sáng, hai mặt sáng/tối, cổ quấn dây buộc vàng."""
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    blade = [(PACKET_X1 - 0.5, -4.2), (28.0, -4.8), (TIP_X, 0.0), (28.0, 4.8), (PACKET_X1 - 0.5, 4.2)]
    _poly(ctx, blade, IRON, lw=1.4)
    _poly(ctx, [(PACKET_X1 - 0.5, -4.2), (28.0, -4.8), (TIP_X, 0.0), (PACKET_X1 - 0.5, 0.0)],
          mix(IRON, (1, 1, 1), 0.5), outline=False)
    _poly(ctx, [(PACKET_X1 - 0.5, 0.0), (TIP_X, 0.0), (28.0, 4.8), (PACKET_X1 - 0.5, 4.2)],
          shade(IRON, 0.55), outline=False)
    # sống mũi nổi
    _seg(ctx, (PACKET_X1 + 2, 0.0), (TIP_X - 2.5, 0.0), 0.9, (0.97, 0.97, 1.0), outline=False)
    _sun_edge(ctx, PACKET_X1, -4.0, 28.0, -4.6, 0.8, 1.0)
    _seg(ctx, (PACKET_X1 - 0.5, -4.2), (PACKET_X1 - 0.5, 4.2), 2.6, trim, outline=False)
    _seg(ctx, (PACKET_X1 - 1.2, -3.2), (PACKET_X1 - 1.2, 3.2), 0.7, mix(trim, (1, 1, 0.9), 0.5), outline=False)


def _packet(ctx, kit, charred):
    """Ống hỏa dược giấy dó: dải sáng/tối như thân trụ, nếp giấy, ba dây màu cờ, ngòi thuốc."""
    cord = hex2rgb(kit.get("mau_co", "#B71C1C"))
    paper = shade(PAPER, 0.62) if charred else PAPER
    x0, x1 = PACKET_X0, PACKET_X1
    _poly(ctx, [(x0, -4.8), (x1, -4.8), (x1, 4.8), (x0, 4.8)], paper, lw=1.6)
    # khối trụ: sáng ở 1/3 trên, tối dần ở 1/3 dưới
    _band(ctx, x0, x1, -4.8, -2.0, mix(paper, (1, 1, 1), 0.38), 0.9)
    _band(ctx, x0, x1, 2.2, 4.8, shade(paper, 0.5), 0.9)
    _sun_edge(ctx, x0 + 0.5, -4.5, x1 - 0.5, -4.5, 1.0, 0.9)
    # nếp giấy dọc nhẹ
    for x in (9.0, 15.0):
        _seg(ctx, (x, -3.8), (x + 0.3, 3.8), 0.5, shade(paper, 0.7), outline=False)
    for x in (7.0, 12.0, 17.0):
        _seg(ctx, (x, -4.9), (x, 4.9), 2.0, cord, outline=False)
        _seg(ctx, (x - 0.6, -4.2), (x - 0.6, 3.6), 0.6, mix(cord, (1, 0.8, 0.6), 0.5), outline=False)
    if charred:
        for x, y in ((6.0, -2.0), (13.5, 1.8), (18.0, -1.0)):
            _seg(ctx, (x, y), (x + 3.0, y + 1.0), 1.2, SOOT, outline=False)
    # tua dây buộc rủ xuống
    _poly(ctx, [(10.5, 4.8), (14.5, 4.8), (14.0, 11.0), (11.0, 11.0)], cord, lw=1.0)
    _seg(ctx, (11.8, 6.0), (11.6, 10.0), 0.9, mix(cord, (1, 0.7, 0.6), 0.45), outline=False)
    # ngòi thuốc: dày, có vệt sáng để đọc ở cỡ nhỏ
    _seg(ctx, (x0 + 0.5, -4.8), FUSE_END, 2.4, POWDER)
    _seg(ctx, (x0 + 0.5, -5.0), (FUSE_END[0] - 0.4, FUSE_END[1] - 0.3), 0.7, (0.55, 0.50, 0.45), outline=False)
    _circle(ctx, FUSE_END[0], FUSE_END[1], 1.5, (0.48, 0.45, 0.42), outline=False)


def _flame(ctx, ph):
    """Lửa nhấp nháy từ đầu ngòi + quầng sáng + tia lửa + khói bay."""
    fx, fy = FUSE_END
    f = 0.5 + 0.5 * math.sin(TAU * ph * 3.0)
    g = 0.5 + 0.5 * math.sin(TAU * ph * 5.0 + 1.3)

    for i in range(3):
        t = (ph * 0.6 + i / 3.0) % 1.0
        sx = fx + 6 + 12 * t + 2 * math.sin(TAU * (t + i))
        sy = fy - 8 - 34 * t
        ctx.set_source_rgba(0.55, 0.53, 0.50, 0.32 * (1 - t))
        ctx.arc(sx, sy, 2.5 + 6 * t, 0, TAU)
        ctx.fill()

    for r, a in ((30, 0.06), (21, 0.10), (13, 0.16)):
        ctx.set_source_rgba(1.0, 0.6, 0.2, a)
        ctx.arc(fx, fy - 3, r * (0.92 + 0.08 * f), 0, TAU)
        ctx.fill()

    layers = ((12.0, (0.85, 0.18, 0.05)), (8.5, (1.0, 0.50, 0.10)), (5.0, (1.0, 0.88, 0.40)))
    for k, (hgt, col) in enumerate(layers):
        h = hgt * (0.85 + 0.30 * (f if k % 2 else g))
        w = 3.4 - 0.6 * k
        sway = 1.6 * math.sin(TAU * ph * 2 + k)
        ctx.move_to(fx - w, fy)
        ctx.curve_to(fx - w - 1, fy - h * 0.4, fx + sway - 1, fy - h * 0.7, fx + sway, fy - h)
        ctx.curve_to(fx + sway + 1, fy - h * 0.7, fx + w + 1, fy - h * 0.4, fx + w, fy)
        ctx.close_path()
        _c(ctx, col)
        ctx.fill()

    for i in range(5):
        t = (ph + i * 0.2) % 1.0
        sx = fx + 6 * math.sin(TAU * (t * 2 + i))
        sy = fy - 6 - 26 * t
        ctx.set_source_rgba(1.0, 0.8, 0.3, 1.0 - t)
        ctx.arc(sx, sy, 0.4 + 1.1 * (1 - t), 0, TAU)
        ctx.fill()


def _broken(ctx, kit):
    """Thân gãy ở giữa: đuôi đứng yên, đầu nghiêng lên và tách rời; vết gãy có sợi tre."""
    _fletch(ctx, kit)
    _shaft(ctx, TAIL_X, -6.0)
    _seg(ctx, (-6.0, -2.0), (-5.0, 2.2), 1.2, (0.95, 0.88, 0.70), outline=False)  # sợi tre bung
    ctx.save()
    ctx.translate(-2.0, 0.0)
    ctx.rotate(math.radians(-14))
    ctx.translate(2.0, 0.0)
    _shaft(ctx, -2.0, PACKET_X1)
    _head(ctx, kit)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ hỏa tiễn. Gốc = chỗ cầm; anim: idle | fly | hold; state: normal | burning | broken."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()

    if anim == "fly":
        ctx.translate(0, 1.5 * math.sin(TAU * ph))
        ctx.rotate(math.radians(-3))
    elif anim == "idle":
        ctx.rotate(math.radians(1.2 * math.sin(TAU * ph)))

    _drop_shadow(ctx, ph, anim)
    if state == "broken":
        _broken(ctx, kit)
    else:
        if anim == "fly":
            _streak(ctx, ph)
        _fletch(ctx, kit)
        _shaft(ctx, TAIL_X + 2.0, PACKET_X0 + 1.0)
        _packet(ctx, kit, charred=(state == "burning"))
        _shaft(ctx, PACKET_X1 - 0.5, TIP_X - 10.0)
        _head(ctx, kit)
        if state == "burning":
            _flame(ctx, ph)

    ctx.restore()
