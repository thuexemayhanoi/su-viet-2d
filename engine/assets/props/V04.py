# -*- coding: utf-8 -*-
"""V04 - Nỏ Việt (đạo cụ tầm xa, kiểu cắt giấy 2D bằng cairo).

Gốc tọa độ = chỗ tay cầm. Hướng bắn sang phải. 100 đơn vị = 1,8 m.
Ánh sáng: nguồn chính phía trên-trái. Bóng đổ là một silhouette gom nhóm, lệch xuống phải,
kèm bóng tiếp đất dẹt dưới chân nỏ. Tông bóng ấm.
Hoạt ảnh: idle / aim (nỏ đã lên dây), reload (lên dây và nạp tên), fire (buông dây, tên bay).
Trạng thái: normal | burning (gỗ cháy đen, có lửa) | broken (cánh nỏ gãy, dây chùng)."""
import math
import cairo
from engine.rig import hex2rgb, shade, mix, OUTLINE

META = {"id": "V04", "ten": "Nỏ Việt", "length_m": 0.8, "kind": "prop"}

SHADOW_TINT = (0.12, 0.07, 0.04)
# (dịch chuyển, alpha) áp lên cùng một silhouette: bóng cận và bóng xa
SHADOW_LAYERS = (((4.0, 6.0), 0.18), ((8.0, 11.0), 0.20), ((12.0, 16.0), 0.10))
GROUND_Y = 44.0          # mặt đất dưới tay cầm
GROUND_ALPHA = 0.34
WOOD = (0.56, 0.38, 0.22)
WOOD_LIGHT = (0.78, 0.62, 0.42)
WOOD_GRAIN = (0.40, 0.25, 0.13)
IRON = (0.46, 0.46, 0.49)
IRON_HI = (0.88, 0.88, 0.92)
STRING = (0.92, 0.90, 0.85)
FEATHER = (0.90, 0.86, 0.76)
GLINT = (1.0, 0.97, 0.88)
RIM = (0.95, 0.80, 0.58)      # phản quang ấm ở cạnh dưới đối diện nguồn sáng

TIP_X = 26.0
TIP_Y = 22.0
NOCK_COCK = -2.0
NOCK_REST = TIP_X


def _clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def _ease(t):
    t = _clamp(t)
    return 1.0 - (1.0 - t) ** 2


def _grad(y0, y1, stops):
    """Gradient dọc: ánh sáng từ trên (y0) xuống (y1)."""
    g = cairo.LinearGradient(0, y0, 0, y1)
    for off, col in stops:
        g.add_color_stop_rgb(off, col[0], col[1], col[2])
    return g


class _Paint:
    """sh=True: chỉ tô bóng (màu tint theo alpha). Ngược lại: vẽ có viền nâu sẫm."""

    def __init__(self, ctx, sh=False, alpha=1.0):
        self.c = ctx
        self.sh = sh
        self.a = alpha

    def _set(self, rgb, a=1.0, grad=None):
        c = self.c
        if self.sh:
            c.set_source_rgba(SHADOW_TINT[0], SHADOW_TINT[1], SHADOW_TINT[2], self.a * a)
        elif grad is not None:
            c.set_source(grad)
        else:
            c.set_source_rgba(rgb[0], rgb[1], rgb[2], self.a * a)

    def _ink(self):
        self.c.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], self.a)

    def poly(self, pts, rgb, lw=1.6, outline=True, a=1.0, grad=None):
        c = self.c
        c.new_path()
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.close_path()
        self._set(rgb, a, grad)
        if self.sh or not outline:
            c.fill()
            return
        c.fill_preserve()
        self._ink()
        c.set_line_width(lw)
        c.stroke()

    def seg(self, p, q, w, rgb, outline=True, a=1.0, grad=None):
        c = self.c
        c.set_line_cap(1)
        if self.sh:
            c.new_path(); c.move_to(*p); c.line_to(*q)
            self._set(rgb, a); c.set_line_width(w); c.stroke()
            return
        if outline:
            c.new_path(); c.move_to(*p); c.line_to(*q)
            self._ink(); c.set_line_width(w + 2.5); c.stroke()
        c.new_path(); c.move_to(*p); c.line_to(*q)
        self._set(rgb, a, grad); c.set_line_width(w); c.stroke()

    def curve(self, pts, w, rgb, outline=True, a=1.0, grad=None):
        """pts = [p0, c1, c2, p3] (cubic bezier)."""
        c = self.c
        c.set_line_cap(1)

        def path():
            c.new_path()
            c.move_to(*pts[0])
            c.curve_to(pts[1][0], pts[1][1], pts[2][0], pts[2][1], pts[3][0], pts[3][1])

        if self.sh:
            path(); self._set(rgb, a); c.set_line_width(w); c.stroke()
            return
        if outline:
            path(); self._ink(); c.set_line_width(w + 2.5); c.stroke()
        path(); self._set(rgb, a, grad); c.set_line_width(w); c.stroke()

    def circle(self, x, y, r, rgb, outline=True, a=1.0):
        c = self.c
        c.new_path()
        c.arc(x, y, r, 0, math.tau)
        self._set(rgb, a)
        if self.sh or not outline:
            c.fill()
            return
        c.fill_preserve()
        self._ink()
        c.set_line_width(1.5)
        c.stroke()


def _palette(kit, burning):
    red = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    gold = hex2rgb(kit.get("mau_vien", "#FFC107"))
    metal = hex2rgb(kit.get("mau_giap", "#5D4037"))
    cord = hex2rgb(kit.get("mau_co", "#B71C1C"))
    if burning:
        wood = (0.20, 0.14, 0.10)
        wood_l = (0.36, 0.26, 0.18)
        limb = (0.28, 0.20, 0.14)
        grain = (0.12, 0.08, 0.05)
    else:
        wood = WOOD
        wood_l = WOOD_LIGHT
        limb = mix(WOOD, (0.92, 0.84, 0.66), 0.25)
        grain = WOOD_GRAIN
    return {
        "wood": wood, "wood_d": shade(wood, 0.55), "wood_l": wood_l, "limb": limb, "grain": grain,
        "red": red, "gold": gold, "metal": metal, "cord": cord,
    }


def _bolt(P, tail, alpha, K):
    """Mũi tên: thân gỗ, hai cánh lông ở đuôi có sọc, đầu sắt tam giác phía trước."""
    if alpha <= 0.0:
        return
    y = -8.5
    P.a = alpha
    P.poly([(tail, y), (tail + 8, y - 4.8), (tail + 11, y - 0.5), (tail + 8, y)], FEATHER, lw=1.0)
    P.poly([(tail, y), (tail + 8, y + 4.8), (tail + 11, y + 0.5), (tail + 8, y)], shade(FEATHER, 0.78), lw=1.0)
    if not P.sh:
        P.seg((tail + 2, y - 2.2), (tail + 7, y - 2.2), 0.8, K["red"], outline=False)
        P.seg((tail + 2, y + 2.2), (tail + 7, y + 2.2), 0.8, K["red"], outline=False)
    P.seg((tail + 6, y), (tail + 36, y), 2.6, K["wood_l"])
    P.poly([(tail + 34, y - 3.6), (tail + 47, y), (tail + 34, y + 3.6)], IRON_HI, lw=1.2)
    if not P.sh:
        P.seg((tail + 38, y - 1.2), (tail + 44, y - 0.4), 0.9, GLINT, outline=False)
    P.a = 1.0


def _body(P, K, nx, bolt, broken, ph):
    W, WD, WL = K["wood"], K["wood_d"], K["wood_l"]
    M, R, G, CORD = K["metal"], K["red"], K["gold"], K["cord"]
    sway = 1.6 * math.sin(math.tau * ph)
    top = (TIP_X, -TIP_Y)
    bot = (TIP_X, TIP_Y)
    g_stock = _grad(-8, 6, [(0, WL), (0.45, W), (1, WD)])
    g_limb = _grad(-TIP_Y, TIP_Y, [(0, mix(K["limb"], (1, 1, 1), 0.40)), (0.5, K["limb"]), (1, shade(K["limb"], 0.55))])
    g_metal = _grad(-10, 10, [(0, mix(M, (1, 1, 1), 0.55)), (0.45, M), (1, shade(M, 0.5))])

    # tua rua đuôi báng
    P.seg((-19, -4), (-24 + sway * 0.3, 7), 1.8, G)
    P.poly([(-27 + sway * 0.4, 10), (-21 + sway * 0.4, 10), (-20 + sway, 19), (-28 + sway, 19)], CORD, lw=1.2)
    P.circle(-24 + sway * 0.3, 9, 3.0, G)

    # thân báng gỗ, gradient khối, thớ gỗ
    stock = [(-20, -8), (24, -8), (30, -6), (34, -3), (34, 2), (26, 5), (-10, 6), (-20, 2)]
    P.poly(stock, W, grad=g_stock)
    if not P.sh:
        P.seg((-16, -5.5), (22, -5.5), 0.9, mix(WL, (1, 1, 1), 0.5), outline=False, a=0.85)  # vệt sáng cạnh trên
        P.seg((-10, 3.8), (26, 3.8), 0.9, WD, outline=False, a=0.75)                         # vết tối cạnh dưới
        P.seg((-8, 5.4), (24, 5.4), 0.8, RIM, outline=False, a=0.45)                         # phản quang đáy
        for yy, x0, x1 in ((-2.5, -14, 6), (0.5, 4, 20), (2.5, -4, 12)):                     # thớ gỗ
            P.seg((x0, yy), (x1, yy + 0.4), 0.6, K["grain"], outline=False, a=0.45)
    # ruột cò và cần cò kim loại
    P.seg((2, -7.5), (2, 5), 0.9, WD, outline=False, a=0.9)
    P.poly([(4, -3.5), (9, -3.5), (10, 1.5), (5, 1.5)], M, lw=1.0, grad=g_metal)
    if not P.sh:
        P.seg((5, -2.5), (8.5, -2.5), 0.6, GLINT, outline=False, a=0.7)
    # đầu ngắm trên báng
    P.poly([(27, -8), (30, -11), (33, -8)], W, lw=1.0)

    # ốp đồng báng (có điểm sáng)
    P.poly([(-22, -10), (-15, -10), (-14, 8), (-22, 7)], M, grad=g_metal)
    P.seg((-21, -2), (-15, -2), 1.2, G, outline=False)
    if not P.sh:
        P.seg((-20, -8), (-20, 4), 0.9, GLINT, outline=False, a=0.8)

    # đai kim loại gắn cánh nỏ
    P.poly([(22, -10), (31, -10), (31, 6), (22, 6)], M, grad=g_metal)
    if not P.sh:
        P.seg((25, -9), (25, 4), 1.0, GLINT, outline=False, a=0.7)

    # cánh nỏ: gradient dọc, cạnh sáng, quấn dây ở giữa
    if broken:
        P.curve([bot, (40, 14), (40, -2), (34, -4)], 5.0, K["limb"], grad=g_limb)
        P.curve([(TIP_X - 1, TIP_Y - 1), (38, 12), (38, -4), (32, -5)], 1.2, WL, outline=False)
        P.curve([top, (34, -24), (40, -22), (44, -27)], 4.0, K["limb"], grad=g_limb)
        P.circle(44, -27, 1.6, IRON_HI)
    else:
        P.curve([top, (40, -14), (40, 14), bot], 5.5, K["limb"], grad=g_limb)
        if not P.sh:
            P.curve([(TIP_X - 1, -TIP_Y + 1), (39, -14), (39, 14), (TIP_X - 1, TIP_Y - 1)], 1.2, GLINT, outline=False, a=0.5)
            P.curve([(TIP_X + 3, TIP_Y - 2), (42, 16), (44, 10), (TIP_X + 4, TIP_Y - 5)], 1.0, RIM, outline=False, a=0.5)
            P.seg((35.5, -4.5), (37.5, -4.5), 0.8, GLINT, outline=False, a=0.6)
        # quấn dây gân ở giữa cung
        P.seg((35, -4.5), (36.5, 4.5), 3.0, CORD)
        P.circle(top[0], top[1], 2.4, G)
        P.circle(bot[0], bot[1], 2.4, G)
        if not P.sh:
            P.circle(top[0] - 0.8, top[1] - 0.8, 0.9, GLINT, outline=False)

    # dây: chữ V khi lên dây, thẳng khi buông, chùng khi gãy
    if broken:
        P.seg(bot, (14, -6), 1.3, STRING, outline=False)
        P.seg((14, -6), (30, -12), 1.1, STRING, outline=False, a=0.7)
    else:
        P.seg(top, (nx, -8), 1.3, STRING, outline=False)
        P.seg((nx, -8), bot, 1.3, STRING, outline=False)

    if not broken and bolt is not None:
        _bolt(P, bolt[0], bolt[1], K)

    # bao tay cầm (vải đỏ, viền vàng, nếp gấp)
    P.poly([(-6, -4), (6, -4), (7, 14), (-5, 14)], R, lw=1.4)
    P.seg((-6, 0), (6, 0), 1.6, G, outline=False)
    P.seg((-6, 9), (6, 9), 1.6, G, outline=False)
    if not P.sh:
        P.seg((-3, -2), (-3, 12), 0.7, shade(R, 0.65), outline=False, a=0.6)

    # mã đạp: quai U kim loại gắn ruột cò
    P.seg((12, 2), (12, 9), 2.2, M)
    P.seg((22, 2), (22, 9), 2.2, M)
    P.curve([(12, 9), (12, 18), (22, 18), (22, 9)], 2.2, M, grad=g_metal)


def _flames(ctx, ph):
    """Lửa bập bùng trên thân nỏ khi bị cháy (không đổ bóng)."""
    P = _Paint(ctx)
    for i, (x, y) in enumerate(((-6, -12), (6, -14), (17, -15), (-14, -10))):
        f = 0.5 + 0.5 * math.sin(math.tau * ph * 2.0 + i * 1.7)
        h = 9.0 + 9.0 * f
        P.poly([(x - 6, y + 2), (x + 0.5 * f, y - h), (x + 6, y + 2)],
               (1.0, 0.50 + 0.25 * f, 0.10), outline=False, a=0.92)
        P.poly([(x - 3, y + 2), (x, y - h * 0.5), (x + 3, y + 2)], (1.0, 0.92, 0.45), outline=False)


def _ground_shadow(ctx, pat):
    """Bóng tiếp đất: silhouette ép dẹt xuống mặt đất, đậm ở gốc (chỗ cầm)."""
    ctx.save()
    ctx.translate(8.0, GROUND_Y)
    ctx.scale(1.0, 0.16)
    ctx.set_source(pat)
    ctx.paint_with_alpha(GROUND_ALPHA)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ Nỏ Việt. Gốc = chỗ cầm; hướng bắn sang phải; 100 đơn vị = 1,8 m.
    anim: idle | aim | reload | fire.  state: normal | burning | broken."""
    ph = float(ph) % 1.0
    burning = state == "burning"
    broken = state == "broken"
    if broken:
        anim = "idle"
    K = _palette(kit, burning)

    nx = NOCK_COCK
    bolt = (NOCK_COCK, 1.0)
    rec = 0.0
    if anim == "reload":
        if ph < 0.6:
            nx = NOCK_REST + (NOCK_COCK - NOCK_REST) * _ease(ph / 0.6)
            bolt = None
        else:
            bolt = (-14.0 + 12.0 * _clamp((ph - 0.6) / 0.25), 1.0)
    elif anim == "fire":
        rec = -3.0 * math.sin(math.pi * _clamp(ph / 0.2)) if ph < 0.2 else 0.0
        if ph < 0.1:
            nx = NOCK_COCK
            bolt = (NOCK_COCK, 1.0)
        elif ph < 0.22:
            nx = NOCK_COCK + (NOCK_REST - NOCK_COCK) * _ease((ph - 0.1) / 0.12)
            bolt = (nx, 1.0)
        else:
            nx = NOCK_REST
            bolt = (NOCK_REST + 260.0 * (ph - 0.22), 1.0 - _clamp((ph - 0.55) / 0.2))

    # 1) bóng: silhouette ghi vào group một lần rồi dán nhiều lần với alpha
    ctx.save()
    ctx.push_group()
    _body(_Paint(ctx, sh=True, alpha=1.0), K, nx, bolt, broken, ph)
    pat = ctx.pop_group()
    ctx.restore()
    for (dx, dy), alpha in SHADOW_LAYERS:
        ctx.save()
        ctx.translate(dx + rec, dy)
        ctx.set_source(pat)
        ctx.paint_with_alpha(alpha)
        ctx.restore()
    _ground_shadow(ctx, pat)

    # 2) thân nỏ chính
    ctx.save()
    ctx.translate(rec, 0)
    _body(_Paint(ctx), K, nx, bolt, broken, ph)
    ctx.restore()

    # 3) lửa (khi cháy)
    if burning:
        ctx.save()
        ctx.translate(rec, 0)
        _flames(ctx, ph)
        ctx.restore()
