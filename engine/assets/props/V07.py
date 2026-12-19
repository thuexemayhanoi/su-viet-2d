# -*- coding: utf-8 -*-
"""Cung tre (V07) - đạo cụ cutout 2D vẽ bằng cairo.

Gốc (0,0) = chỗ cầm, giữa bụng cung. Cung cong, đầu cung hướng về người bắn (bên trái),
bụng cung quay sang phải. 100 đơn vị = 1,8 m. Chỉ dùng math và engine.rig.
Ánh sáng: nguồn sáng trên-trái. Mặt lõm (hướng người bắn) được chiếu sáng, mặt bụng tối;
bóng đổ lệch về phải-dưới cho mọi chi tiết."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "V07", "ten": "Cung tre", "length_m": 1.4, "kind": "prop"}

TAU = math.tau
R = 44.0
A_REST = 0.886
FLEX = 0.22
ARROW_LEN = 46.0
SHADOW_DX, SHADOW_DY = 4.0, 6.0
SHADOW_RGB = (0.05, 0.03, 0.02)
SHADOW_ALPHA = 0.30
BAMBOO = (0.58, 0.64, 0.32)
BAMBOO_HI = mix(BAMBOO, (1.0, 1.0, 0.9), 0.6)
BAMBOO_LO = shade(BAMBOO, 0.5)
SHAFT = (0.84, 0.78, 0.52)
SHAFT_LO = shade(SHAFT, 0.7)
IRON = (0.72, 0.74, 0.76)
FEATHER = (0.97, 0.95, 0.88)
FEATHER_LO = shade(FEATHER, 0.75)
STRING = (0.95, 0.93, 0.86)
RATTAN = (0.52, 0.36, 0.18)
RATTAN_HI = mix(RATTAN, (1.0, 0.9, 0.7), 0.25)
RATTAN_LO = shade(RATTAN, 0.55)
NODES = (-0.70, -0.25, 0.30, 0.75)
LIGHT = (-0.7071, -0.7071)          # hướng về nguồn sáng (trên-trái)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def _pose(anim, ph):
    """Trả về (độ giương k trong [0,1], chế độ: nocked | flying | none)."""
    if anim == "draw":
        return _ease(ph), "nocked"
    if anim in ("attack", "shoot"):
        if ph < 0.55:
            return _ease(ph / 0.55), "nocked"
        if ph < 0.60:
            return 1.0 - (ph - 0.55) / 0.05, "nocked"
        if ph < 0.95:
            return 0.0, "flying"
        return 0.0, "none"
    return 0.0, "none"


def _limb(a, n=20):
    ts = [-a + 2 * a * i / n for i in range(n + 1)]
    return [(-R + R * math.cos(t), R * math.sin(t)) for t in ts], ts


def _taper(base, tm, a):
    return base * (0.55 + 0.45 * (1 - (tm / a) ** 2))


def _band(ctx, a, base, off, rgb):
    """Dải dọc thân cung, lệch 'off' theo pháp tuyến: + về phía bụng, - về phía lõm."""
    pts, ts = _limb(a)
    op = [(p[0] + off * math.cos(t), p[1] + off * math.sin(t)) for p, t in zip(pts, ts)]
    _c(ctx, rgb)
    for i in range(len(op) - 1):
        tm = 0.5 * (ts[i] + ts[i + 1])
        ctx.set_line_width(_taper(base, tm, a))
        ctx.move_to(*op[i])
        ctx.line_to(*op[i + 1])
        ctx.stroke()


def _flames(ctx, cx, cy, n, size, ph, seed):
    for i in range(n):
        fx = cx + (i - (n - 1) / 2) * size * 0.9
        r = size * (0.7 + 0.3 * math.sin(TAU * ph * 2 + i * 1.7 + seed))
        fy = cy - (i % 2) * size * 0.4
        _circle(ctx, fx, fy, r, (1.0, 0.55, 0.12), outline=False)
        _circle(ctx, fx, fy + r * 0.2, r * 0.55, (1.0, 0.9, 0.4), outline=False)


def _arrow(ctx, bx, alpha, burn, ph, trim, sil):
    """Mũi tên: nock ở bx, mũi ở bx + ARROW_LEN. Bóng (sil) dùng màu tối đồng nhất."""
    hd = bx + ARROW_LEN

    def col(c):
        return SHADOW_RGB if sil else c

    ctx.save()
    grouped = alpha < 0.999 and not sil
    if grouped:
        ctx.push_group()
    for s in (-1, 1):
        _poly(ctx, [(bx, 0), (bx + 4, 5.5 * s), (bx + 12, 2.0 * s), (bx + 12, 0)],
              col(FEATHER if s > 0 else FEATHER_LO), outline=not sil, lw=1.1)
    _poly(ctx, [(bx + 2, 0), (bx + 6, 2.0), (bx + 6, -2.0)], col(trim), outline=False)
    _seg(ctx, (bx, 0), (hd - 8, 0), 2.4, col(SHAFT), outline=not sil)
    _seg(ctx, (bx + 1, 0.8), (hd - 9, 0.8), 0.9, col(SHAFT_LO), outline=False)
    _poly(ctx, [(hd - 10, -3.8), (hd, 0), (hd - 10, 3.8)], col(IRON), outline=not sil, lw=1.1)
    if grouped:
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(max(0.0, alpha))
    ctx.restore()
    if burn and alpha > 0.3 and not sil:
        _flames(ctx, hd + 2, 0, 3, 4.0, ph, 0.0)


def _node(ctx, a, f):
    """Nốt tre: vạch ngang qua thân cung tại tham số t = f*a."""
    t = f * a
    px, py = -R + R * math.cos(t), R * math.sin(t)
    nx, ny = math.cos(t), math.sin(t)          # pháp tuyến hướng bụng
    _seg(ctx, (px - nx * 3.0, py - ny * 3.0), (px + nx * 3.0, py + ny * 3.0),
         1.1, BAMBOO_LO, outline=False)


def _parts(ctx, geo, sil, state):
    """Vẽ toàn bộ đạo cụ. sil=True: chỉ tô hình bóng (màu tối, không viền)."""
    a, xt, yt, nock_x, mode = geo["a"], geo["xt"], geo["yt"], geo["nock"], geo["mode"]
    trim, red, ph = geo["trim"], geo["red"], geo["ph"]
    broken = state == "broken"
    burning = state == "burning"

    def C(rgb):
        return SHADOW_RGB if sil else rgb

    # thân: viền -> bóng tối -> mặt lõm sáng -> highlight -> cạnh bụng tối
    if not sil:
        _band(ctx, a, 6.6, 0.0, OUTLINE)
    _band(ctx, a, 4.6, 0.0, C(BAMBOO_LO))
    if not sil:
        _band(ctx, a, 3.2, -0.6, BAMBOO)
        _band(ctx, a, 1.2, -1.2, BAMBOO_HI)
        _band(ctx, a, 1.0, 1.9, BAMBOO_LO)
        for f in NODES:
            _node(ctx, a, f)
    if burning:
        _band(ctx, a, 4.6, 0.0, (0.35, 0.18, 0.08))

    # cán bọc mây: mặt sáng bên trái, mặt tối bên phải, quấn dây vàng
    _poly(ctx, [(-4, -6.5), (3, -6.5), (3, 6.5), (-4, 6.5)], C(RATTAN), outline=not sil, lw=1.2)
    if not sil:
        _poly(ctx, [(-4, -6.3), (-1, -6.3), (-1, 6.3), (-4, 6.3)], RATTAN_HI, outline=False)
        _poly(ctx, [(1.2, -6.3), (3, -6.3), (3, 6.3), (1.2, 6.3)], RATTAN_LO, outline=False)
        for i in range(5):
            y = -5.5 + i * 2.7
            _seg(ctx, (-4, y), (3, y + 1.4), 0.9, RATTAN_LO, outline=False)
        for y in (-2.5, 2.5):
            _seg(ctx, (-4, y), (3, y), 1.1, trim, outline=False)

    # đầu cung: nock, tua đỏ
    if not sil:
        for s in (-1, 1):
            _circle(ctx, xt, s * yt, 1.6, OUTLINE, outline=False)
    if not broken:
        sway = 1.5 * math.sin(TAU * ph)
        _poly(ctx, [(xt - 2.5, yt - 1), (xt + 2.5, yt - 1),
                    (xt + 3.5 + sway * 0.3, yt + 13), (xt - 3.5 + sway * 0.3, yt + 13)],
              C(red), outline=not sil, lw=1.1)
        _circle(ctx, xt, yt + 0.5, 2.2, C(trim), outline=not sil, lw=1.0)

    # dây cung
    sw = 1.1
    if broken:
        _seg(ctx, (xt, -yt), (xt + 7, -10), sw, C(STRING), outline=False)
        _seg(ctx, (xt, yt), (xt + 5, 12), sw, C(STRING), outline=False)
    else:
        _seg(ctx, (xt, -yt), (nock_x, 0), sw, C(STRING), outline=False)
        _seg(ctx, (nock_x, 0), (xt, yt), sw, C(STRING), outline=False)

    # tên
    if not broken:
        if mode == "nocked":
            _arrow(ctx, nock_x, 1.0, burning, ph, trim, sil)
        elif mode == "flying":
            f = max(0.0, min(1.0, (ph - 0.6) / 0.35))
            _arrow(ctx, xt + 170.0 * f, 1.0 - 0.85 * f, burning, ph, trim, sil)

    # cung cháy khi không có tên: lửa dọc thân
    if burning and mode in ("none", "flying") and not broken and not sil:
        for f in (-0.6, 0.6):
            t = f * a
            px, py = -R + (R + 2) * math.cos(t), (R + 2) * math.sin(t)
            _flames(ctx, px, py, 2, 3.0, ph, f)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ cung tre. Gốc = chỗ cầm. state: normal | burning | broken."""
    kit = kit or {}
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    red = hex2rgb(kit.get("mau_co", "#B71C1C"))
    k, mode = _pose(anim, ph)
    a = A_REST + FLEX * k
    xt = -R + R * math.cos(a)
    yt = R * math.sin(a)
    pts, ts = _limb(a)
    nock_x = xt - 24.0 * k if mode == "nocked" else xt
    geo = dict(a=a, pts=pts, ts=ts, xt=xt, yt=yt, nock=nock_x, mode=mode,
               trim=trim, red=red, ph=ph, k=k)

    ctx.save()
    ctx.set_line_cap(1)
    ctx.set_line_join(1)

    # 1. bóng đổ: toàn bộ đạo cụ thành một silhouette lệch theo nguồn sáng
    ctx.save()
    ctx.translate(SHADOW_DX, SHADOW_DY)
    ctx.push_group()
    _parts(ctx, geo, True, state)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(SHADOW_ALPHA)
    ctx.restore()

    # 2. thân và chi tiết
    _parts(ctx, geo, False, state)
    ctx.restore()
