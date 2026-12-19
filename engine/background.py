# -*- coding: utf-8 -*-
"""Nền cảnh: trời, núi xa (thị sai), mặt đất phối cảnh, sông có thủy triều, cỏ lau.
Preset lấy từ cột 'Preset engine' của sheet Boi_canh."""
import math
from .core import Rng, mix, hex2rgb, clamp

SKY = {  # (đỉnh trời, chân trời, màu núi xa, đất xa, đất gần)
    "dawn":    ("#3b4a6b", "#f2b880", "#6d6a86", "#7f8a6a", "#4e5a37"),
    "morning": ("#6fa3c9", "#e8e2c8", "#7d93a0", "#8ea06e", "#55693a"),
    "noon":    ("#4f8fc4", "#d9e6ea", "#8aa0ad", "#9aa86f", "#5c6f37"),
    "dusk":    ("#3a2f55", "#e0845a", "#5e4a63", "#6f6a4c", "#3f4128"),
    "night":   ("#0b1024", "#2a3456", "#1d2540", "#252e2a", "#151c16"),
    "smoke":   ("#5a5a5e", "#b8a68a", "#77736c", "#7b7a5e", "#4b4a30"),
}

PRESETS = {
    # loại núi, có sông (z gần, z xa) hay không, mật độ lau sậy, cỏ
    "river_estuary": dict(hills="karst", water=(6.0, 40.0), reeds=1.0, grass=0.4),
    "river":         dict(hills="rolling", water=(8.0, 30.0), reeds=0.8, grass=0.6),
    "river_bridge":  dict(hills="rolling", water=(10.0, 30.0), reeds=0.5, grass=0.6),
    "plain":         dict(hills="rolling", water=None, reeds=0.0, grass=1.0),
    "marsh_field":   dict(hills="rolling", water=None, reeds=0.6, grass=0.8, marsh=True),
    "swamp":         dict(hills="low", water=(0.0, 60.0), reeds=1.6, grass=0.2),
    "mountain_pass": dict(hills="karst", water=None, reeds=0.0, grass=0.7, cliffs=True),
    "forest":        dict(hills="rolling", water=None, reeds=0.0, grass=0.9, trees=True),
    "fortress":      dict(hills="rolling", water=None, reeds=0.0, grass=0.8),
    "fortress_stone": dict(hills="rolling", water=None, reeds=0.0, grass=0.8),
    "fort_small":    dict(hills="rolling", water=None, reeds=0.0, grass=1.0),
    "sea":           dict(hills="low", water=(0.0, 400.0), reeds=0.0, grass=0.0),
    "sea_islands":   dict(hills="karst", water=(0.0, 400.0), reeds=0.0, grass=0.0),
    "camp":          dict(hills="rolling", water=None, reeds=0.0, grass=0.8),
    "city":          dict(hills="rolling", water=None, reeds=0.0, grass=0.5),
    "steppe":        dict(hills="low", water=None, reeds=0.0, grass=1.2),
    "village":       dict(hills="rolling", water=None, reeds=0.2, grass=1.0, trees=True),
}


class Background:
    def __init__(self, preset="plain", time_of_day="morning", width=400.0, seed=1, water=None):
        self.p = dict(PRESETS.get(preset, PRESETS["plain"]))
        if water is not None:
            self.p["water"] = tuple(water) if water else None
        self.width = width
        self.tod = time_of_day
        self.col = [hex2rgb(c) for c in SKY.get(time_of_day, SKY["morning"])]
        rng = Rng(seed)
        # núi xa: các dãy, mỗi dãy là danh sách (x chuẩn hóa, độ cao)
        self.ranges = []
        for layer in range(3):
            pts, x = [], -0.6
            while x < 1.6 + 0.2:
                if self.p["hills"] == "karst":
                    w = rng.uniform(0.02, 0.06)
                    h = rng.uniform(0.25, 1.0) * (1 - layer * 0.25)
                    pts += [(x, 0.05), (x + w * 0.2, h * 0.9), (x + w * 0.5, h), (x + w * 0.8, h * 0.85), (x + w, 0.05)]
                    x += w * rng.uniform(0.7, 1.2)
                else:
                    h = (0.18 + 0.35 * abs(math.sin(x * 7 + layer * 2 + rng.random()))) * (1 - layer * 0.2)
                    if self.p["hills"] == "low":
                        h *= 0.35
                    pts.append((x, h))
                    x += 0.015
            self.ranges.append(pts)
        # vật trang trí mặt đất (cố định trong thế giới)
        self.decor = []
        area = width * 60
        n_grass = int(area * 0.05 * self.p.get("grass", 0))
        for _ in range(n_grass):
            self.decor.append(("grass", rng.uniform(-20, width + 20), rng.uniform(0, 70), rng.random()))
        if self.p.get("reeds"):
            wz = self.p.get("water") or (0, 70)
            for _ in range(int(width * 6 * self.p["reeds"])):
                side = rng.random()
                if self.p.get("water"):
                    z = rng.uniform(wz[0] - 3, wz[0] + 1) if side < 0.5 else rng.uniform(wz[1] - 1, wz[1] + 4)
                else:
                    z = rng.uniform(0, 70)
                self.decor.append(("reed", rng.uniform(-20, width + 20), z, rng.random()))
        if self.p.get("trees"):
            for _ in range(int(width * 0.4)):
                self.decor.append(("tree", rng.uniform(-20, width + 20), rng.uniform(45, 80), rng.random()))
        self.waves = [(rng.uniform(-20, width + 20), rng.uniform(0, 1), rng.random()) for _ in range(int(width * 3))]

    # ------------------------------------------------------------------
    def water_band(self, tide):
        """trả về (z gần, z xa) của mặt nước; triều rút thì bãi bùn lộ ra hai bên."""
        w = self.p.get("water")
        if not w:
            return None
        z0, z1 = w
        if z1 - z0 > 100:
            return (z0, z1)
        mud = (1.0 - tide) * 5.0
        return (z0 + mud, z1 - mud)

    def water_level(self, tide):
        """độ cao mặt nước (m): triều lên = 0, triều rút = -1.6"""
        return -1.6 * (1.0 - tide)

    def draw_sky(self, ctx, cam, t, smoke=0.0):
        import cairo
        W, H = cam.W, cam.H
        top, hor = self.col[0], self.col[1]
        if smoke > 0:
            sm = hex2rgb(SKY["smoke"][0]), hex2rgb(SKY["smoke"][1])
            top, hor = mix(top, sm[0], smoke * 0.6), mix(hor, sm[1], smoke * 0.6)
        g = cairo.LinearGradient(0, 0, 0, max(1, cam.horizon))
        g.add_color_stop_rgb(0, *top)
        g.add_color_stop_rgb(1, *hor)
        ctx.rectangle(0, 0, W, max(0, cam.horizon) + 2)
        ctx.set_source(g); ctx.fill()
        if self.tod in ("dawn", "dusk"):
            sx = W * 0.72 - cam.x * cam.F * 0.0004
            rg = cairo.RadialGradient(sx, cam.horizon - H * 0.06, 2, sx, cam.horizon - H * 0.06, H * 0.35)
            rg.add_color_stop_rgba(0, 1, 0.9, 0.6, 0.85)
            rg.add_color_stop_rgba(0.08, 1, 0.75, 0.45, 0.5)
            rg.add_color_stop_rgba(1, 1, 0.6, 0.4, 0)
            ctx.set_source(rg); ctx.paint()
        # núi xa: 3 lớp thị sai
        for li, pts in enumerate(reversed(self.ranges)):
            layer = 2 - li
            par = 0.00025 * (layer + 1)
            off = -cam.x * cam.F * par
            hh = H * (0.16 + 0.07 * layer) * cam.zoom ** 0.3
            col = mix(self.col[2], self.col[1], 0.55 - layer * 0.2)
            ctx.move_to(-10, cam.horizon + 2)
            for (x, h) in pts:
                ctx.line_to(x * W * 1.2 + off, cam.horizon - h * hh)
            ctx.line_to(W + 10, cam.horizon + 2)
            ctx.close_path()
            ctx.set_source_rgb(*col); ctx.fill()

    def draw_ground(self, ctx, cam, t, tide=1.0):
        import cairo
        W, H = cam.W, cam.H
        far, near = self.col[3], self.col[4]
        g = cairo.LinearGradient(0, cam.horizon, 0, H)
        g.add_color_stop_rgb(0, *mix(far, self.col[1], 0.35))
        g.add_color_stop_rgb(0.25, *far)
        g.add_color_stop_rgb(1, *near)
        ctx.rectangle(0, cam.horizon, W, H - cam.horizon + 2)
        ctx.set_source(g); ctx.fill()
        if self.p.get("marsh"):
            for i in range(14):
                z = 2 + i * 4.5
                y = cam.ground_y(z)
                ctx.rectangle(0, y, W, max(1, cam.scale(z) * 0.6))
                ctx.set_source_rgba(0.35, 0.45, 0.42, 0.35); ctx.fill()
        band = self.water_band(tide)
        if band:
            zn, zf = band
            yf = cam.ground_y(zf) if zf < 300 else cam.horizon
            yn = min(H + 2, cam.ground_y(max(zn, -D_NEAR)))
            if self.p["water"][0] < zn:     # bãi bùn khi triều rút
                ym = min(H + 2, cam.ground_y(self.p["water"][0]))
                ctx.rectangle(0, yn, W, ym - yn); ctx.set_source_rgb(0.36, 0.30, 0.22); ctx.fill()
                ymf = cam.ground_y(self.p["water"][1])
                ctx.rectangle(0, ymf, W, yf - ymf); ctx.set_source_rgb(0.40, 0.34, 0.25); ctx.fill()
            wg = cairo.LinearGradient(0, yf, 0, yn)
            wf = mix((0.55, 0.66, 0.70), self.col[1], 0.4)
            wn = (0.20, 0.33, 0.38) if self.tod != "night" else (0.05, 0.08, 0.12)
            wg.add_color_stop_rgb(0, *wf)
            wg.add_color_stop_rgb(1, *wn)
            ctx.rectangle(0, yf, W, yn - yf)
            ctx.set_source(wg); ctx.fill()
            # sóng
            ctx.set_line_width(max(1.0, H / 700))
            x0, x1 = cam.visible_x(zf * 0.5)
            for (x, u, r) in self.waves:
                z = zn + u * (zf - zn)
                if not (x0 - 30 < x < x1 + 30):
                    continue
                xx = x + math.sin(t * 0.6 + r * 6) * 1.5
                sx, sy, s = cam.project(xx, 0, z)
                if sy < yf or sy > yn:
                    continue
                L = s * (1.2 + r)
                ctx.move_to(sx - L, sy); ctx.curve_to(sx - L / 2, sy - s * 0.12, sx + L / 2, sy - s * 0.12, sx + L, sy)
                a = 0.25 + 0.25 * math.sin(t * 2 + r * 9)
                ctx.set_source_rgba(0.85, 0.92, 0.95, a); ctx.stroke()

    def draw_decor(self, ctx, cam, t, zmin, zmax):
        """vẽ cỏ, lau, cây nằm trong khoảng độ sâu [zmin, zmax) (để xen kẽ với lính theo chiều sâu)."""
        W, H = cam.W, cam.H
        for kind, x, z, r in self.decor:
            if not (zmin <= z < zmax):
                continue
            sx, sy, s = cam.project(x, 0, z)
            if sx < -60 or sx > W + 60 or sy > H + 40 or sy < cam.horizon:
                continue
            if kind == "grass":
                ctx.set_line_width(max(0.8, s * 0.05))
                ctx.set_source_rgba(0.25, 0.35, 0.15, 0.8)
                for k in (-1, 0, 1):
                    ctx.move_to(sx + k * s * 0.1, sy); ctx.line_to(sx + k * s * 0.25, sy - s * (0.3 + 0.1 * r)); ctx.stroke()
            elif kind == "reed":
                sw = math.sin(t * 1.3 + r * 7) * s * 0.15
                ctx.set_line_width(max(0.8, s * 0.06))
                ctx.set_source_rgb(0.42, 0.45, 0.22)
                h = s * (1.6 + r * 1.2)
                ctx.move_to(sx, sy); ctx.curve_to(sx, sy - h * 0.5, sx + sw, sy - h * 0.8, sx + sw * 1.5, sy - h); ctx.stroke()
                ctx.set_source_rgb(0.62, 0.52, 0.30)
                ctx.arc(sx + sw * 1.5, sy - h, max(1, s * 0.08), 0, math.tau); ctx.fill()
            elif kind == "tree":
                h = s * (6 + r * 5)
                ctx.set_source_rgb(0.25, 0.18, 0.10)
                ctx.rectangle(sx - s * 0.2, sy - h * 0.45, s * 0.4, h * 0.45); ctx.fill()
                ctx.set_source_rgb(*mix((0.18, 0.32, 0.14), self.col[1], clamp(z / 120, 0, 0.5)))
                ctx.arc(sx, sy - h * 0.6, h * 0.3, 0, math.tau); ctx.fill()


D_NEAR = 18.0
