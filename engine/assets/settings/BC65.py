# -*- coding: utf-8 -*-
"""BC65 - Cánh đồng Xương Giang (P45): đồng bằng rộng, ban ngày, có trại.
Phong cách cắt giấy 2D, vẽ bằng cairo. Chỉ dùng math, cairo, random.Random(seed) cố định
và các hàm tiện ích của engine.rig. Không chữ Latin, không máu me. Cờ chỉ có màu trơn."""
import math
import random
import cairo
from engine.rig import _seg, _poly, _circle, OUTLINE, mix, shade


def _cumulus(ctx, cx, base_y, w, top, bot, a=0.9, outline=None, lw=1.2):
    """Mây một khối: đế dẹt + 3 bướu chồng, tô đặc trong nhóm rồi phủ một lần
    (không lộ các đĩa tròn rời; trước đây lúc hoàng hôn trông như nhiều mặt trời)."""
    def path():
        ctx.new_path()
        ctx.save()
        ctx.translate(cx, base_y - 0.06 * w)
        ctx.scale(0.5 * w, 0.13 * w)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        for fx, fr in ((-0.27, 0.20), (-0.02, 0.29), (0.25, 0.21)):
            ctx.new_sub_path()
            ctx.arc(cx + fx * w, base_y - 0.95 * fr * w, fr * w, 0, 2 * math.pi)
    ctx.save()
    ctx.push_group()
    if outline is not None:
        path()
        ctx.set_source_rgb(*outline[:3])
        ctx.set_line_width(2 * lw)
        ctx.stroke()
    path()
    g = cairo.LinearGradient(0, base_y - 0.6 * w, 0, base_y + 0.07 * w)
    g.add_color_stop_rgb(0, *top[:3])
    g.add_color_stop_rgb(1, *bot[:3])
    ctx.set_source(g)
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    ctx.fill()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)
    ctx.restore()

META = {"id": "BC65", "ten": "Cánh đồng Xương Giang", "layers": ["sky", "far", "mid", "near"]}

TAU = math.tau
YH = 0.50   # đường chân trời (tỉ lệ H)
YG = 0.74   # mép trước của ruộng (tỉ lệ H)

TOD = {
    "dawn":    dict(top=(0.36, 0.42, 0.62), bot=(0.98, 0.72, 0.55), amb=(1.0, 0.72, 0.48), amb_a=0.18,
                    light=0.88, sun=(1.0, 0.74, 0.45), sun_xy=(0.14, 0.49), sh_k=1.5, sh_a=0.40),
    "morning": dict(top=(0.42, 0.66, 0.90), bot=(0.86, 0.93, 0.95), amb=(1.0, 0.95, 0.80), amb_a=0.06,
                    light=1.0, sun=(1.0, 0.96, 0.75), sun_xy=(0.24, 0.20), sh_k=0.8, sh_a=0.42),
    "noon":    dict(top=(0.30, 0.58, 0.92), bot=(0.80, 0.92, 0.98), amb=(1.0, 1.0, 0.95), amb_a=0.0,
                    light=1.05, sun=(1.0, 1.0, 0.90), sun_xy=(0.50, 0.05), sh_k=0.25, sh_a=0.45),
    "dusk":    dict(top=(0.30, 0.28, 0.50), bot=(0.96, 0.52, 0.30), amb=(1.0, 0.55, 0.30), amb_a=0.16,
                    light=0.82, sun=(1.0, 0.55, 0.25), sun_xy=(0.88, 0.50), sh_k=1.6, sh_a=0.40),
    "night":   dict(top=(0.03, 0.04, 0.10), bot=(0.10, 0.13, 0.24), amb=(0.45, 0.55, 0.90), amb_a=0.30,
                    light=0.40, sun=None, sun_xy=(0.74, 0.18), sh_k=0.9, sh_a=0.20),
}

BASE = dict(grass=(0.46, 0.58, 0.27), paddy=(0.50, 0.66, 0.30), water=(0.56, 0.68, 0.66),
            dike=(0.52, 0.39, 0.23), bamboo=(0.30, 0.52, 0.24), banyan=(0.22, 0.43, 0.20),
            thatch=(0.82, 0.68, 0.38), wood=(0.44, 0.29, 0.16), far=(0.52, 0.56, 0.64),
            hill=(0.36, 0.44, 0.42), red=(0.72, 0.11, 0.11), gold=(1.0, 0.76, 0.03),
            cloud=(0.97, 0.97, 0.94), palisade=(0.50, 0.36, 0.20), tent=(0.88, 0.84, 0.72),
            stone=(0.62, 0.60, 0.56), hay=(0.84, 0.72, 0.36), door=(0.20, 0.13, 0.08))


def _gen():
    """Bố cục cố định, sinh một lần khi nạp module (seed cố định)."""
    r = random.Random(1427)
    return dict(
        hills=[r.random() for _ in range(37)],
        far=[(r.random(), 0.6 + 0.8 * r.random()) for _ in range(60)],
        clouds=[(r.random(), 0.05 + 0.20 * r.random(), 0.7 + 0.6 * r.random()) for _ in range(6)],
        stars=[(r.random(), 0.02 + 0.45 * r.random(), 0.6 + 1.2 * r.random()) for _ in range(60)],
        grass=[(r.random(), r.random(), 0.5 + r.random()) for _ in range(55)],
        bamboo=[(r.random(), r.random(), 3 + r.randrange(3)) for _ in range(7)],
        huts=[(r.random(), r.random()) for _ in range(3)],
        banyans=[(r.random(), r.random()) for _ in range(3)],
        props=[(r.random(), r.random(), k % 3) for k in range(5)],   # 0 đống rơm, 1 cối giã, 2 bó củi
        dikes=[r.random() for _ in range(10)],
    )


_D = _gen()


def _fill(ctx, pts, rgb, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _tiles(fx, W, off):
    x0 = (fx * W - off) % W
    return (x0 - W, x0, x0 + W)


def _env(tod, W, H):
    T = TOD.get(tod, TOD["morning"])
    amb, a, L = T["amb"], T["amb_a"], T["light"]
    S = dict(T)
    S["sx"], S["sy"] = T["sun_xy"][0] * W, T["sun_xy"][1] * H
    S["sh_dir"] = 1 if T["sun_xy"][0] < 0.5 else -1
    S["sc"] = H / 720.0
    S["col"] = lambda rgb: shade(mix(rgb, amb, a), L)
    return S


def _contact(ctx, x, yb, w, S):
    """Bóng tiếp xúc sẫm sát chân vật thể để nó đứng trên đất."""
    _fill(ctx, [(x - w / 2, yb - 1 * S["sc"]), (x + w / 2, yb - 1 * S["sc"]),
                (x + w / 2 + 4 * S["sc"], yb + 2 * S["sc"]), (x - w / 2 - 4 * S["sc"], yb + 2 * S["sc"])],
          OUTLINE, 0.35)


def _cast(ctx, base_pts, yb, L, S):
    """Bóng đổ ra phía khuất nắng, dạng hình thang từ chân vật thể."""
    sd = S["sh_dir"]
    x0, x1 = base_pts
    _fill(ctx, [(x0, yb), (x1, yb), (x1 + sd * L, yb + 3 * S["sc"]), (x0 + sd * L, yb + 3 * S["sc"])],
          OUTLINE, S["sh_a"])


def _canopy(ctx, x, y, r, S, base):
    sd = S["sh_dir"]
    lit = mix(base, (1.0, 1.0, 0.8), 0.40)
    blobs = ((-0.55, 0.15, 0.60), (0.50, 0.10, 0.62), (0.0, -0.35, 0.70), (-0.20, 0.35, 0.55), (0.30, 0.38, 0.50))
    for dx, dy, rr in blobs:
        _circle(ctx, x + dx * r, y + dy * r, rr * r, S["col"](base), lw=2.0)
    for dx, dy, rr in blobs[:4]:
        _circle(ctx, x + dx * r - sd * 0.22 * r, y + dy * r - 0.2 * r, rr * r * 0.6,
                S["col"](lit), outline=False)
    # bóng tán đổ xuống đất
    _fill(ctx, [(x - 0.7 * r, y + 0.9 * r), (x + 0.7 * r, y + 0.9 * r),
                (x + 0.7 * r + sd * 0.6 * r, y + 1.2 * r), (x - 0.7 * r + sd * 0.6 * r, y + 1.2 * r)],
          OUTLINE, S["sh_a"] * 0.5)


def _banyan(ctx, x, yb, h, S):
    sc = S["sc"]
    w = 0.12 * h
    _cast(ctx, (x - w, x + w), yb, h * S["sh_k"] * 0.5, S)
    # rễ phụ hai bên thân
    for dx in (-1, 1):
        _poly(ctx, [(x + dx * w * 0.6, yb), (x + dx * w * 1.6, yb), (x + dx * w * 0.9, yb - 0.18 * h)],
              S["col"](BASE["wood"]), lw=1.5)
    _poly(ctx, [(x - w, yb), (x + w, yb), (x + 0.6 * w, yb - 0.55 * h), (x - 0.6 * w, yb - 0.55 * h)],
          S["col"](BASE["wood"]), lw=2.0)
    _canopy(ctx, x, yb - 0.72 * h, 0.32 * h, S, BASE["banyan"])


def _bamboo(ctx, x, yb, s, S):
    sc, sd = S["sc"], S["sh_dir"]
    col = S["col"](BASE["bamboo"])
    for k in range(4):
        dx = (k - 1.5) * 16 * s
        hh = s * (170 + 30 * (k % 3)) * sc
        top = (x + dx + sd * 4 * s, yb - hh)
        _seg(ctx, (x + dx, yb), top, 5 * s * sc, col)
        for j in range(1, 6):
            yy = yb - hh * j / 6.0
            _seg(ctx, (x + dx - 2.5 * s, yy), (x + dx + 2.5 * s, yy), 1.2, shade(col, 0.7), outline=False)
        # lá rủ, dài hơn và có cuống
        for a_deg in (-55, -20, 20, 58):
            a = math.radians(a_deg)
            ex, ey = top[0] + math.sin(a) * 40 * s * sc, top[1] - math.cos(a) * 40 * s * sc + 12 * s * sc
            _poly(ctx, [top, (ex, ey - 6 * s * sc), (ex, ey + 6 * s * sc)], col, lw=1.0)
    _cast(ctx, (x - 20 * s * sc, x + 20 * s * sc), yb, 40 * s * sc * sd, S)


def _hut(ctx, x, yb, s, S):
    sc, sd = S["sc"], S["sh_dir"]
    w, wh, rh = 92 * s * sc, 40 * s * sc, 46 * s * sc
    _cast(ctx, (x - w / 2, x + w / 2), yb, wh * 2.2 * S["sh_k"], S)
    _contact(ctx, x, yb, w, S)
    wall_top = yb - wh
    _poly(ctx, [(x - w / 2, yb), (x + w / 2, yb), (x + w / 2, wall_top), (x - w / 2, wall_top)],
          S["col"](mix(BASE["wood"], (1, 1, 1), 0.2)), lw=1.5)
    # cửa và cửa sổ
    _poly(ctx, [(x - 8 * sc * s, yb), (x + 8 * sc * s, yb), (x + 8 * sc * s, yb - 22 * s * sc),
                (x - 8 * sc * s, yb - 22 * s * sc)], S["col"](BASE["door"]), lw=1.0)
    _poly(ctx, [(x + w * 0.2, wall_top + 10 * sc), (x + w * 0.34, wall_top + 10 * sc),
                (x + w * 0.34, wall_top + 18 * sc), (x + w * 0.2, wall_top + 18 * sc)],
          S["col"](BASE["door"]), lw=1.0)
    # bóng bên khuất nắng
    shade_x = x + w / 2 if sd > 0 else x - w / 2
    _fill(ctx, [(shade_x, yb), (shade_x - sd * w * 0.28, yb), (shade_x - sd * w * 0.28, wall_top),
                (shade_x, wall_top)], OUTLINE, 0.30)
    # mái tranh: hình thang, có sống mái và sọc tranh
    roof = [(x - w / 2 - 10 * sc, wall_top + 2 * sc), (x + w / 2 + 10 * sc, wall_top + 2 * sc), (x, wall_top - rh)]
    _poly(ctx, roof, S["col"](BASE["thatch"]), lw=2.0)
    for k in range(1, 4):
        t = k / 4.0
        _seg(ctx, mix(roof[0], roof[2], t), mix(roof[1], roof[2], t), 1.0, S["col"](BASE["dike"]), outline=False)
    _fill(ctx, [(x, wall_top - rh), (x + w / 2 + 10 * sc, wall_top + 2 * sc), (x + 0.1 * w, wall_top + 2 * sc)],
          OUTLINE, 0.22)


def _tent(ctx, x, yb, s, S):
    sc = S["sc"]
    w, h = 74 * s * sc, 50 * s * sc
    _cast(ctx, (x - w / 2, x + w / 2), yb, h * 1.4 * S["sh_k"], S)
    _contact(ctx, x, yb, w, S)
    _poly(ctx, [(x - w / 2, yb), (x + w / 2, yb), (x, yb - h)], S["col"](BASE["tent"]), lw=1.8)
    _fill(ctx, [(x, yb - h), (x + S["sh_dir"] * w / 2, yb), (x + S["sh_dir"] * w * 0.1, yb)], OUTLINE, 0.25)
    _seg(ctx, (x, yb - h), (x, yb), 1.0, OUTLINE, outline=False)


def _flag(ctx, x, yb, h, t, ph, rgb, S):
    sc = S["sc"]
    top = (x, yb - h)
    _seg(ctx, (x, yb), top, 2.5 * sc + 1, S["col"](BASE["wood"]))
    w = math.sin(t * 4.0 + ph) * 6 * sc
    fw, fh = 42 * sc, 26 * sc
    ctx.move_to(top[0], top[1])
    ctx.curve_to(top[0] + fw * 0.3, top[1] + w, top[0] + fw * 0.6, top[1] - w, top[0] + fw, top[1] + w)
    ctx.line_to(top[0] + fw, top[1] + fh + w)
    ctx.curve_to(top[0] + fw * 0.6, top[1] + fh - w, top[0] + fw * 0.3, top[1] + fh + w, top[0], top[1] + fh)
    ctx.close_path()
    c = S["col"](rgb)
    ctx.set_source_rgba(c[0], c[1], c[2], 1.0)
    ctx.fill_preserve()
    ctx.set_line_width(1.4)
    ctx.set_source_rgba(OUTLINE[0], OUTLINE[1], OUTLINE[2], 1.0)
    ctx.stroke()


def _stack(ctx, x, yb, s, S):
    """Đống rơm hình ụ, có sọc và bóng đổ."""
    sc = S["sc"]
    w, h = 60 * s * sc, 44 * s * sc
    _cast(ctx, (x - w / 2, x + w / 2), yb, h * S["sh_k"], S)
    _contact(ctx, x, yb, w, S)
    body = S["col"](BASE["hay"])
    _poly(ctx, [(x - w / 2, yb), (x + w / 2, yb), (x + w * 0.3, yb - h * 0.8), (x, yb - h), (x - w * 0.3, yb - h * 0.8)],
          body, lw=1.6)
    for k in range(1, 4):
        yy = yb - h * k / 4.0
        _seg(ctx, (x - w * 0.42 * (1 - k / 4.0), yy), (x + w * 0.42 * (1 - k / 4.0), yy), 1.0,
             shade(body, 0.75), outline=False)


def _mortar(ctx, x, yb, s, S):
    """Cối giã gạo bằng đá và chày gỗ."""
    sc = S["sc"]
    w = 34 * s * sc
    _cast(ctx, (x - w / 2, x + w / 2), yb, 12 * sc * S["sh_k"], S)
    _contact(ctx, x, yb, w, S)
    stone = S["col"](BASE["stone"])
    _poly(ctx, [(x - w / 2, yb), (x + w / 2, yb), (x + w / 2 - 4 * sc, yb - 24 * s * sc),
                (x - w / 2 + 4 * sc, yb - 24 * s * sc)], stone, lw=1.6)
    _seg(ctx, (x + 6 * s * sc, yb - 26 * s * sc), (x - 14 * s * sc, yb - 58 * s * sc), 3.5 * s * sc,
         S["col"](BASE["wood"]))


def _tuft(ctx, x, y, s, sway, S):
    g = S["col"](BASE["grass"])
    dk = shade(g, 0.68)
    for k, lean in enumerate((-0.6, 0.7)):
        hh = (16 + 6 * k) * s * S["sc"]
        _seg(ctx, (x + k * 3 * s, y), (x + k * 3 * s + sway * (1 + k * 0.3) + lean * 6 * s, y - hh),
             2.6 * s, dk, outline=False)


def _sky(ctx, W, H, t, cam, S):
    ybot = YH * H + 0.02 * H
    g = cairo.LinearGradient(0, 0, 0, ybot)
    g.add_color_stop_rgb(0, *S["top"])
    g.add_color_stop_rgb(1, *S["bot"])
    ctx.rectangle(0, 0, W, ybot)
    ctx.set_source(g)
    ctx.fill()
    night = S["sun"] is None
    if not night:
        sun = S["sun"]
        gr = cairo.RadialGradient(S["sx"], S["sy"], 0, S["sx"], S["sy"], 0.42 * H)
        gr.add_color_stop_rgba(0, sun[0], sun[1], sun[2], 0.60)
        gr.add_color_stop_rgba(1, sun[0], sun[1], sun[2], 0.0)
        ctx.rectangle(0, 0, W, ybot)
        ctx.set_source(gr)
        ctx.fill()
        _circle(ctx, S["sx"], S["sy"], 0.040 * H, sun, outline=False)
    else:
        for i, (fx, fy, sz) in enumerate(_D["stars"]):
            a = 0.55 + 0.45 * math.sin(t * 2.5 + i)
            ctx.set_source_rgba(1, 1, 0.95, a)
            ctx.arc(fx * W, fy * H, 0.9 * sz * S["sc"], 0, TAU)
            ctx.fill()
        _circle(ctx, S["sx"], S["sy"], 0.03 * H, (0.92, 0.93, 0.85), outline=False)
    cl = S["col"](BASE["cloud"])
    under = shade(cl, 0.80)
    for fx, fy, sz in _D["clouds"]:
        cx = ((fx * W + t * sz * 6.0) % (W + 400)) - 200
        cy = fy * H
        r = 0.035 * H * sz
        _cumulus(ctx, cx, cy + r * 1.3, r * 4.0, cl, under, a=0.95, outline=OUTLINE, lw=1.2)
    if not night:
        for i in range(3):
            bx = (0.25 * W + i * 0.09 * W + t * 10.0) % W
            by = (0.14 + 0.03 * i) * H
            fl = math.sin(t * 6 + i) * 5 * S["sc"]
            _seg(ctx, (bx - 10 * S["sc"], by - fl), (bx, by), 2.0, OUTLINE, outline=False)
            _seg(ctx, (bx, by), (bx + 10 * S["sc"], by + fl * 0.3), 2.0, OUTLINE, outline=False)


def _far(ctx, W, H, t, cam, S):
    off = cam * 0.05
    yb = YH * H
    pts = [(-W + k * 3 * W / 36.0 - off, yb - (0.10 + 0.16 * hv) * H) for k, hv in enumerate(_D["hills"])]
    _poly(ctx, [(-W, yb + 6)] + pts + [(2 * W, yb + 6)], S["col"](BASE["far"]), outline=False)
    pts2 = [(x, y + 0.05 * H * (0.5 + _D["hills"][k % 37])) for k, (x, y) in enumerate(pts)]
    _poly(ctx, [(-W, yb + 6)] + pts2 + [(2 * W, yb + 6)], S["col"](BASE["hill"]), outline=False)
    for fx, sz in _D["far"]:
        r = 0.012 * H * sz
        for cx in _tiles(fx, W, off):
            if -r < cx < W + r:
                _circle(ctx, cx, yb - r * 0.4, r, S["col"](BASE["hill"]), outline=False)
    g = cairo.LinearGradient(0, yb - 0.16 * H, 0, yb + 2)
    b = S["bot"]
    g.add_color_stop_rgba(0, b[0], b[1], b[2], 0.0)
    g.add_color_stop_rgba(1, b[0], b[1], b[2], 0.55)
    ctx.rectangle(0, yb - 0.16 * H, W, 0.16 * H + 2)
    ctx.set_source(g)
    ctx.fill()


def _mid(ctx, W, H, t, cam, S):
    sc = S["sc"]
    off = cam * 0.25
    yb, yg = YH * H, YG * H
    grass = S["col"](BASE["grass"])
    ctx.rectangle(0, yb, W, H - yb)
    ctx.set_source_rgba(grass[0], grass[1], grass[2], 1.0)
    ctx.fill()
    n = 7
    for i in range(n):
        y0 = yb + (yg - yb) * ((i / n) ** 1.7)
        y1 = yb + (yg - yb) * (((i + 1) / n) ** 1.7)
        flooded = i % 2 == 1
        c = S["col"](BASE["water"] if flooded else BASE["paddy"])
        ctx.rectangle(0, y0, W, y1 - y0)
        ctx.set_source_rgba(c[0], c[1], c[2], 1.0)
        ctx.fill()
        _seg(ctx, (0, y1), (W, y1), 1.5 * sc + 0.5, S["col"](BASE["dike"]), outline=False)
        if flooded:
            ym = (y0 + y1) / 2
            for j in range(4):
                sx_ = (j * W / 4.0 + t * 18.0 * (i + 1)) % W
                _seg(ctx, (sx_, ym), (sx_ + 26 * sc, ym), 1.2 * sc + 0.5, mix(c, (1, 1, 1), 0.5), outline=False)
    vp = (0.5 * W, yb)
    for fx in _D["dikes"]:
        for xb in _tiles(fx, W, off):
            _seg(ctx, (vp[0] + (xb - vp[0]) * 0.15, vp[1]), (xb, yg), 2.5 * sc + 0.5,
                 S["col"](BASE["dike"]), outline=False)
    for fx, dep, s in _D["bamboo"]:
        y = yb + (0.03 + dep * 0.12) * H
        for x in _tiles(fx, W, off):
            if -60 < x < W + 60:
                _bamboo(ctx, x, y, 0.55 + dep * 0.3, S)
    for fx, dep in _D["huts"]:
        y = yb + (0.08 + dep * 0.08) * H
        for x in _tiles(fx, W, off):
            if -120 < x < W + 120:
                _hut(ctx, x, y, 0.8 + dep * 0.2, S)
    for fx, dep in _D["banyans"]:
        y = yb + (0.10 + dep * 0.06) * H
        for x in _tiles(fx, W, off):
            if -150 < x < W + 150:
                _banyan(ctx, x, y, (0.22 + dep * 0.1) * H, S)
    # đạo cụ đời sống: đống rơm, cối giã gạo
    for fx, dep, kind in _D["props"]:
        y = yb + (0.12 + dep * 0.05) * H
        for x in _tiles(fx, W, off):
            if -80 < x < W + 80:
                if kind == 0:
                    _stack(ctx, x, y, 0.9, S)
                else:
                    _mortar(ctx, x, y, 0.9, S)
    # trại Lam Sơn: hàng rào cọc, lều, cờ trơn
    cx = 0.52 * W - off
    base_y = yb + 0.13 * H
    span = 0.22 * W
    x = cx - span
    while x < cx + span:
        if abs(x - cx) > 0.03 * W:
            _poly(ctx, [(x - 5 * sc, base_y), (x + 5 * sc, base_y), (x + 5 * sc, base_y - 0.05 * H),
                        (x, base_y - 0.058 * H), (x - 5 * sc, base_y - 0.05 * H)],
                  S["col"](BASE["palisade"]), lw=1.2)
        x += 0.018 * W
    _tent(ctx, cx - 0.12 * W, base_y, 1.0, S)
    _tent(ctx, cx + 0.04 * W, base_y, 1.1, S)
    _tent(ctx, cx + 0.15 * W, base_y, 0.9, S)
    _flag(ctx, cx - 0.2 * W, base_y, 0.12 * H, t, 0.0, BASE["red"], S)
    _flag(ctx, cx + 0.19 * W, base_y, 0.12 * H, t, 1.3, BASE["gold"], S)


def _near(ctx, W, H, t, cam, S):
    sc = S["sc"]
    off = cam * 1.0
    soil = S["col"](BASE["dike"])
    ctx.rectangle(0, 0.93 * H, W, 0.07 * H)
    ctx.set_source_rgba(soil[0], soil[1], soil[2], 1.0)
    ctx.fill()
    for fx, fy, sz in _D["grass"]:
        y = (0.90 + 0.10 * fy) * H
        sway = math.sin(t * 1.6 + fx * 9.0) * 3 * sc
        for x in _tiles(fx, W, off):
            if -20 < x < W + 20:
                _tuft(ctx, x, y, sz * 1.1, sway, S)
    lx = 0.06 * W - (off % (0.12 * W))
    _banyan(ctx, lx, 0.99 * H, 0.78 * H, S)
    rx = 0.94 * W + ((off % (0.12 * W)) - 0.06 * W) * 0.5
    _bamboo(ctx, rx, 0.99 * H, 1.5, S)
    _bamboo(ctx, rx + 40 * sc, 0.99 * H, 1.2, S)
    g = cairo.LinearGradient(0, 0.75 * H, 0, H)
    g.add_color_stop_rgba(0, OUTLINE[0], OUTLINE[1], OUTLINE[2], 0.0)
    g.add_color_stop_rgba(1, OUTLINE[0], OUTLINE[1], OUTLINE[2], 0.28)
    ctx.rectangle(0, 0.75 * H, W, 0.25 * H)
    ctx.set_source(g)
    ctx.fill()


_FN = {"sky": _sky, "far": _far, "mid": _mid, "near": _near}


def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh BC65 trên khung W x H.
    layer: sky | far | mid | near | all; cam_x: độ lệch máy (px-tương đương):
    far 5%, mid 25%, near 100%. tod: dawn | morning | noon | dusk | night."""
    S = _env(tod, float(W), float(H))
    names = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    for name in names:
        fn = _FN.get(name)
        if fn is None:
            continue
        ctx.save()
        fn(ctx, float(W), float(H), float(t), float(cam_x), S)
        ctx.restore()
