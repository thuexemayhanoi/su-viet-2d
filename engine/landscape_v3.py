"""Layered, deterministic river landscape. All texture coordinates follow the camera."""

import math
import random

import cairo
import numpy as np
from scipy.ndimage import gaussian_filter1d

from .cinematic import CinematicLight
from .core import clamp, hex2rgb, mix

# Zenith, haze, sun, shaded foliage, deep water.
PALETTES = {
    "dawn": ("455577", "ffc682", "fff7be", "163839", "10323f"),
    "dusk": ("432e50", "fa8b50", "ffe39b", "222938", "191f38"),
    "night": ("08142c", "55739b", "d5eeff", "0c2030", "0c1b31"),
    "morning": ("4077a0", "ffe4b2", "fffbe5", "163d40", "134453"),
    "noon": ("3077ad", "d3e9eb", "fffdf7", "23433c", "104658"),
}


def fill(c, x, y, w, h, color):
    c.rectangle(x, y, w, h)
    if isinstance(color, cairo.Pattern):
        c.set_source(color)
    else:
        c.set_source_rgba(*color)
    c.fill()


def wash(c, y0, y1, w, *stops):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for p, col in stops:
        g.add_color_stop_rgba(p, *(col if len(col) == 4 else (*col, 1.0)))
    fill(c, 0, y0, w, y1 - y0, g)


def glow(c, x, y, r, col, a):
    if a <= 0 or r < 0.5:
        return
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    for p, k in ((0, 1), (0.26, 0.54), (0.62, 0.14), (1, 0)):
        g.add_color_stop_rgba(p, *col, a * k)
    fill(c, x - r, y - r, r * 2, r * 2, g)


def line(c, x, y, X, Y, width, col):
    c.set_line_width(width)
    c.move_to(x, y)
    c.line_to(X, Y)
    c.set_source_rgba(*col)
    c.stroke()


def terrain(seed, layer, pal, side):
    """Tileable karst and canopy. Directional rock facets use a height derivative."""
    W, H = 3072, 420
    rng = np.random.default_rng(seed + layer)
    x = np.arange(W)
    sky, haze, _, dark, _ = pal
    h = np.full(W, 0.12)
    for i in range(26):
        center = rng.uniform(0, W)
        dx = abs((x - center + W / 2) % W - W / 2)
        r = rng.uniform(48, 260)
        h = np.maximum(
            h, rng.uniform(0.21, 0.98) * np.exp(-((dx / r) ** rng.uniform(1.6, 4)))
        )
    rough = np.zeros(W)
    for scale, amp in ((38, 0.05), (9, 0.024), (2, 0.014), (0.45, 0.009)):
        n = gaussian_filter1d(rng.normal(size=W), scale, mode="wrap")
        rough += amp * n / n.std()
    if layer >= 3:
        h = 0.40 * h + 0.95 * rough + 0.055 * rng.random(W) + 0.17
        h = gaussian_filter1d(h, 0.79, mode="wrap")
    else:
        h += rough * 0.65
    h = np.clip(h, 0.035, 0.965)
    y = np.arange(H)[:, None] / H
    slope = gaussian_filter1d(h, 4, order=1, mode="wrap")
    dx = (x[None, :] + (y * 23).astype(int)) % W
    light = np.clip(-side * slope[dx] * 60, -0.7, 1.0)
    detail = rng.normal(size=(H, W))
    facets = (
        light * 0.12 + 0.018 * detail + 0.035 * gaussian_filter1d(detail, 5, axis=0)
    )
    shade = mix(dark, sky, 0.46 if layer < 3 else 0.12)
    fog = (0.61, 0.39, 0.19, 0.09, 0.025)[layer]
    m = np.clip(fog + (1 - fog) * (y**3 * 0.54 + facets), 0.0, 1.0)
    pixels = np.empty((H, W, 4), np.uint8)
    for k in range(3):
        pixels[:, :, 2 - k] = np.clip(
            255 * (shade[k] + m * (haze[k] - shade[k])), 0, 255
        )
    pixels[:, :, 3] = 255
    pixels[y < 1 - h] = 0
    pixels[:4] = 0
    pixels[-4:] = pixels[-5]
    return cairo.ImageSurface.create_for_data(pixels, cairo.FORMAT_ARGB32, W, H, W * 4)


class Landscape(CinematicLight):
    def __init__(self, cfg, bg, seed):
        super().__init__(cfg, bg.tod_name)
        self.pal = tuple(map(hex2rgb, PALETTES.get(self.tod, PALETTES["morning"])))
        self.bg = bg
        self.seed = seed
        self.layers = {}
        self.estuary = bg.sid == "BC22"
        self.sun = 0.24 if self.side < 0 else 0.76
        rng = random.Random(seed)
        self.waves = [(rng.random(), rng.random(), rng.random()) for _ in range(1150)]
        self.clouds = [
            (rng.random(), rng.random() * 0.78, rng.random()) for _ in range(185)
        ]

    def layer(self, c, cam, i, base, h, parallax, opacity=1):
        if i not in self.layers:
            self.layers[i] = terrain(self.seed, i, self.pal, self.side)
        s = cam.H / 720 * (1 + 0.10 * (cam.zoom - 1))
        w = 3072 * s
        offset = -((cam.x * parallax * s) % w)
        c.save()
        c.translate(offset, base - h)
        c.scale(s, h / 420)
        pat = cairo.SurfacePattern(self.layers[i])
        pat.set_extend(cairo.EXTEND_REPEAT)
        c.rectangle(0, 3, (cam.W - offset) / s, 415)
        c.clip()
        c.set_source(pat)
        c.paint_with_alpha(opacity)
        c.restore()

    def sky(self, c, cam, t, smoke):
        W, H, hz = cam.W, cam.H, cam.horizon
        sky, haze, sun, dark, _ = self.pal
        sx = self.sun * W
        sy = hz * (0.33 if self.tod in ("dawn", "dusk") else 0.27)
        if not self.estuary:
            wash(c, 0, H, W, (0, sky), (1, haze))
        else:
            wash(c, 0, hz + 3, W, (0, sky), (0.72, haze), (1, mix(sun, haze, 0.62)))
            for i, (x, y, k) in enumerate(self.clouds):
                x = ((x + (t * 2 - cam.x * 0.25) / W + 0.25) % 1.5 - 0.25) * W
                y *= hz
                c.save()
                c.translate(x, y)
                c.scale(1, 0.02 + 0.06 * k)
                glow(
                    c,
                    0,
                    0,
                    W * (0.02 + 0.18 * k),
                    sun if i % 4 else sky,
                    0.07 + 0.13 * k,
                )
                c.restore()
            if self.tod == "night":
                for x, y, k in self.clouds:
                    fill(c, x * W, y * hz, 1 + k, 1 + k, (*sun, 0.25 + k * 0.6))
            glow(c, sx, sy, H * 0.46, sun, 0.69)
            c.arc(sx, sy, min(hz * 0.14, H * 0.047), 0, math.tau)
            c.set_source_rgb(*sun)
            c.fill()
            for i, (height, p) in enumerate(
                ((0.61, 0.37), (0.49, 0.92), (0.34, 1.95), (0.28, 3.4))
            ):
                self.layer(c, cam, i, hz + 2, hz * height, p)
            glow(c, sx, sy, H * 0.29, sun, 0.41)
            for j in range(7):
                x = W * 0.6 + H * (j * 0.035 + 0.033 * t) - cam.x * 1.6
                y = hz * (0.35 + 0.06 * math.sin(j * 1.3 + t * 0.4))
                r = H * (0.003 + 0.002 * (j % 3))
                for d in (-1, 1):
                    c.move_to(x, y)
                    c.rel_curve_to(
                        r * d,
                        -r * 0.8,
                        r * d,
                        -r * math.sin(t * 4 + j),
                        2 * r * d,
                        -r * 0.32,
                    )
                    c.set_source_rgba(*dark, 0.7)
                    c.set_line_width(max(0.75, r * 0.23))
                    c.stroke()
        self.bg.draw_ground(c, cam, t, self.tide)
        band = self.bg.water_band(self.tide)
        yf = cam.ground_y(band[1]) if band else cam.ground_y(62)
        if self.estuary:
            # River bank with several lines of vegetation and streaks of low mist.
            wash(
                c,
                hz - 1,
                yf + 3,
                W,
                (0, mix(dark, haze, 0.47)),
                (1, mix(dark, haze, 0.1)),
            )
            for j in range(3):
                base = yf + 4
                height = (yf - hz) * (1.23 - 0.41 * j) + H * 0.064
                self.layer(c, cam, 4, base, height, 4.3 + 2.1 * j, 0.58 + 0.2 * j)
            wash(c, yf - H * 0.06, yf + 2, W, (0, (*haze, 0)), (1, (*haze, 0.22)))
            # Lookout towers, flags and irregular shoreline on the far bank.
            for j in range(-1, 5):
                x = j * H * 0.87 - (cam.x * 6.3 % (H * 0.87))
                h = (
                    H
                    * (0.055 + 0.018 * ((j + int(cam.x * 6.3 // (H * 0.87))) % 2))
                    * (0.81 + 0.17 * cam.zoom)
                )
                y = yf - H * 0.009
                ink = (*mix(dark, haze, 0.12), 0.94)
                for d in (-1, 1):
                    line(
                        c,
                        x + d * h * 0.16,
                        y,
                        x + d * h * 0.14,
                        y - h * 0.84,
                        h * 0.048,
                        ink,
                    )
                    line(
                        c,
                        x + d * h * 0.16,
                        y,
                        x - d * h * 0.14,
                        y - h * 0.54,
                        h * 0.028,
                        ink,
                    )
                fill(c, x - 0.25 * h, y - h * 0.62, 0.5 * h, 0.12 * h, ink)
                c.move_to(x - h * 0.38, y - h * 0.76)
                c.line_to(x, y - h * 1.03)
                c.line_to(x + h * 0.38, y - h * 0.76)
                c.close_path()
                c.set_source_rgba(*ink)
                c.fill()
                line(c, x, y - h, x, y - h * 1.46, max(1, h * 0.022), ink)
                c.move_to(x, y - h * 1.44)
                c.line_to(x + 0.49 * h, y - h * (1.3 + 0.06 * math.sin(3 * t + x / H)))
                c.line_to(x, y - h * 1.21)
                c.set_source_rgba(0.61, 0.16, 0.08, 0.84)
                c.fill()
            for x, u, k in self.waves[:450]:
                xx = (x * W - cam.x * 8) % W
                line(
                    c,
                    xx,
                    yf,
                    xx + H * 0.001,
                    yf - H * 0.011 * u,
                    H * 0.0014,
                    (*dark, k),
                )
        else:
            plane = min(yf, cam.ground_y(61), H * 0.55)
            self.bg.draw_backdrop(c, cam, t, smoke, plane)
            wash(
                c,
                plane,
                H,
                W,
                (0, (*dark, 0.18)),
                (0.48, (*dark, 0.27)),
                (1, (*dark, 0.68)),
            )
            wash(
                c,
                plane - H * 0.055,
                plane + H * 0.09,
                W,
                (0, (*haze, 0)),
                (0.39, (*haze, 0.28)),
                (1, (*haze, 0)),
            )
            if self.bg.sid in ("BC08", "BC10"):
                self.layer(c, cam, 3, plane, H * 0.19, 2.15, 0.72)
                self.layer(c, cam, 4, plane, H * 0.13, 4.05, 0.88)
                self.grove(c, cam, t, plane)
            if not band:
                for i, (x, k, u) in enumerate(self.waves):
                    z = k * 55
                    y = cam.ground_y(z)
                    if plane < y < H:
                        X = (x * (W + 100) - cam.x * cam.scale(z)) % (W + 100) - 50
                        line(
                            c,
                            X,
                            y,
                            X + (u + 0.2) * cam.scale(z) * 0.52,
                            y + 0.4,
                            1 + u,
                            (*(dark if i % 2 else haze), 0.12 * u),
                        )
        strength = self.strength * (0.28 if self.tod == "night" else 1.0)
        wash(
            c,
            hz - H * 0.085,
            hz + H * 0.14,
            W,
            (0, (*haze, 0)),
            (0.42, (*haze, 0.21 + smoke * 0.13)),
            (1, (*haze, 0)),
        )
        for j in range(10):
            x = sx + (j - 4) * W * 0.073 + H * 0.025 * math.sin(t * 0.31 + j)
            end = max(yf, hz + H * 0.19)
            g = cairo.LinearGradient(sx, sy, x, end)
            g.add_color_stop_rgba(0, *sun, 0.008 * strength)
            g.add_color_stop_rgba(0.6, *sun, (0.018 + 0.019 * (j % 3)) * strength)
            g.add_color_stop_rgba(1, *sun, 0)
            c.move_to(sx, sy)
            c.line_to(x, end)
            c.line_to(x + W * (0.02 + 0.014 * (j % 4)), end)
            c.set_source(g)
            c.fill()
        if band:
            self.water(c, cam, t, band)
        if not self.estuary and not (band and band[1] >= 300):
            self.bg.draw_decor(c, cam, t, -10, 44)

    def grove(self, c, cam, t, plane):
        """Shade the road with staggered tree lines, leaving the action lane clear."""
        _, haze, _, dark, _ = self.pal
        H, W = cam.H, cam.W
        for i, (x, u, r) in enumerate(self.waves[:95]):
            z = 35 + u * 20
            X = ((x * 1.3 - cam.x * cam.scale(z) / W) % 1.3 - 0.15) * W
            Y = max(plane, cam.ground_y(z))
            # Keep tree height fixed as it moves across the screen during tracking.
            if not hasattr(self, "grove_origin"):
                self.grove_origin = cam.x
            depth = abs((x * 1.3 - self.grove_origin * cam.scale(z) / W) % 1.3 - 0.65)
            k = clamp((depth - 0.19) * 4, 0.12, 1)
            h = H * (0.09 + 0.32 * r) * k
            if h < 3:
                continue
            ink = mix(dark, haze, 0.09 + 0.22 * u)
            line(
                c,
                X,
                Y,
                X - self.side * h * 0.44,
                Y + h * 0.072,
                h * 0.062,
                (*dark, 0.26),
            )
            line(c, X, Y, X, Y - h * 0.85, max(1, h * 0.04), (*ink, 1))
            for j in (3, 2, 1, 0):
                top = Y - h * (1 - j * 0.135)
                dx = h * 0.022 * math.sin(t * 1.8 + i)
                width = h * (0.11 + 0.028 * j)
                for d in (-1, 1):
                    c.move_to(X + dx, top)
                    for n in range(1, 6):
                        c.line_to(X + width * d * n / 5, top + h * (n * 0.063 + 0.057))
                        c.line_to(X + width * d * (n - 0.86) / 5, top + h * n * 0.063)
                    c.line_to(X, top + h * 0.35)
                    c.close_path()
                    c.set_source_rgba(
                        *mix(ink, haze, 0.13 if d == self.side else 0), 0.92
                    )
                    c.fill()
        wash(
            c,
            plane - H * 0.05,
            plane + H * 0.1,
            W,
            (0, (*haze, 0)),
            (0.5, (*haze, 0.2)),
            (1, (*haze, 0)),
        )

    def water(self, c, cam, t, band):
        W, H = cam.W, cam.H
        _, haze, sun, dark, deep = self.pal
        wl = self.bg.water_level(self.tide)
        zn, zf = band
        yf = cam.ground_y(zf) if zf < 300 else cam.horizon
        yn = H + 2 if zf >= 300 else min(H + 2, cam.project(0, wl, zn)[1])
        self.bounds = yf, yn
        if yn <= yf or yf > H:
            return
        if self.estuary and yn < H:
            wash(
                c,
                yn,
                H,
                W,
                (0, mix(dark, haze, 0.2)),
                (0.40, dark),
                (1, mix(deep, (0, 0, 0), 0.56)),
            )
            for j, (x, u, k) in enumerate(self.waves[:600]):
                xx = (x * W - cam.x * 12) % (W + 60) - 30
                y = yn + (H - yn) * u**2
                line(c, xx, y, xx + H * 0.024 * k, y - 0.6, 1.2, (*haze, 0.065 * k))
        c.save()
        c.rectangle(0, yf, W, yn - yf)
        c.clip()
        wash(
            c,
            yf,
            yn,
            W,
            (0, mix(haze, deep, 0.44)),
            (0.28, mix(haze, deep, 0.75)),
            (1, deep),
        )
        if self.estuary:
            c.save()
            c.translate(0, 2 * yf)
            c.scale(1, -1)
            self.layer(c, cam, 2, yf, H * 0.16, 1.95, 0.3)
            c.restore()
        if self.water_glints:
            sx = self.sun * W
            glow(c, sx, yf, W * 0.28, haze, 0.48 * self.strength)
            for i, (x, u, k) in enumerate(self.waves):
                # Fixed phases keep the highlights coherent even on a long pan.
                y = yf + u * (yn - yf)
                width = H * (0.002 + 0.025 * k) * (0.5 + u)
                xx = (
                    (
                        x * 1.2
                        - cam.x * 7.1 * (1 + u) / W
                        + t * 0.004
                        + 0.003 * math.sin(t * 1.3 + i)
                    )
                    % 1.2
                    - 0.1
                ) * W
                glint = math.exp(-(((xx - sx) / (0.04 * W + 0.08 * W * u)) ** 2))
                a = (0.06 + 0.75 * glint) * (0.68 + 0.32 * math.cos(t * 2.4 + i * 2.1))
                line(
                    c,
                    xx - width,
                    y,
                    xx + width,
                    y + math.sin(i + t),
                    (0.5 + u + k) * H / 720,
                    (*(sun if i % 4 or glint > 0.2 else dark), a),
                )
        c.restore()

    def fringe(self, c, cam, t):
        """Reeds confined to corners, continuously fading away from the edges."""
        W, H = cam.W, cam.H
        _, haze, _, dark, deep = self.pal
        if self.bg.p.get("water") and self.bg.p["water"][1] >= 300:
            return
        for i, (x, y, k) in enumerate(self.clouds):
            xx = ((x - cam.x * 0.016) % 1.2 - 0.1) * W
            a = clamp((abs(xx / W - 0.5) - 0.30) * 10, 0, 1)
            if not a:
                continue
            h = (0.08 + y * 0.32) * H * (1 if self.estuary else 0.58)
            sw = (math.sin(t * 1.42 + i) * 0.021 + (k - 0.5) * 0.19) * H
            tip = xx + sw, H - h
            c.move_to(xx - 3, H + 2)
            c.curve_to(xx, H - h * 0.5, xx + sw * 0.48, H - h * 0.8, *tip)
            c.curve_to(
                xx + sw * 0.54, H - h * 0.78, xx + 5, H - h * 0.56, xx + 3, H + 2
            )
            c.set_source_rgba(*mix(deep, (0, 0, 0), 0.5), a)
            c.fill()
            if i % 4 == 0:
                line(
                    c,
                    *tip,
                    tip[0] + sw * 0.32,
                    tip[1] - 0.06 * H,
                    H * 0.007,
                    (*mix(dark, haze, 0.32), a),
                )
