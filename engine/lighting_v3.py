"""Camera-space lighting passes. Sprite work is cached at discrete raster resolutions."""

import math

import cairo
import numpy as np
from scipy.ndimage import gaussian_filter

from .core import clamp, mix
from .landscape_v3 import Landscape, glow, line, wash


LAMPDIR = True      # đêm: ánh đuốc chiếu một phía người (không phủ cam đều cả thân thành tượng nâu)


def lamp_light(c, img, ox, oy, u, lamps, t, strength, night):
    """Warm bounce from the nearest practical light (torch, burning hull) on a sprite drawn at (-ox, -oy).
    At night the bounce falls off across the body away from the lamp, so clothes keep their colours."""
    lx, lz, _ = min(lamps, key=lambda L: (L[0] - u.x) ** 2 + (L[1] - u.z) ** 2)
    d = (lx - u.x) ** 2 + (lz - u.z) ** 2
    if d >= 90:
        return
    k = (0.24 + 0.03 * math.sin(t * 12 + u.id)) * (1 - d / 90) * strength
    if LAMPDIR and night:
        w = img.get_width()
        side = 1 if lx >= u.x else -1
        x0 = -ox + (w if side > 0 else 0)
        g = cairo.LinearGradient(x0, 0, x0 - side * w, 0)
        g.add_color_stop_rgba(0.0, 1, 0.46, 0.12, k * 0.85)
        g.add_color_stop_rgba(0.5, 1, 0.42, 0.10, k * 0.30)
        g.add_color_stop_rgba(1.0, 1, 0.40, 0.08, k * 0.06)
        c.set_source(g)
    else:
        c.set_source_rgba(1, 0.38, 0.04, k)
    c.mask_surface(img, -ox, -oy)


def shade_sprite(surface, light, body, oy):
    """Shade premultiplied pixels, preserving alpha. A mask gradient catches rims."""
    h, w = surface.get_height(), surface.get_width()
    pixels = np.frombuffer(surface.get_data(), np.uint8).reshape(h, w, 4)
    boat = body.startswith("boat_")
    if body == "boat_tower":
        # CV17 has a rectangular painted water swatch below its local origin.
        pixels[round(oy) :] = 0
        surface.mark_dirty()
    if not light.strength:
        return
    a = pixels[:, :, 3].astype(np.float32) / 255
    y, x = np.ogrid[:h, :w]
    grad = (x / w - 0.5) * light.side - (y / h - 0.52) * 0.78
    # Inner edges only. A second, broad normal gives the hull a rounded shoulder.
    soft = gaussian_filter(a, 1.25)
    gy, gx = np.gradient(soft)
    rim = np.clip(gy * 2.7 - light.side * gx * 2.2, 0, 1)
    f = light.strength
    intensity = np.clip(
        1 + f * (0.49 * grad - 0.13 - (1 - light.day) * 0.88), 0.2, 1.25
    )
    if boat:
        rng = np.random.default_rng(w * 7 + h)
        grain = gaussian_filter(rng.normal(size=a.shape).astype("f"), (0.35, 3.0))
        intensity += f * (
            grain * 0.105 + 0.028 * np.sin(y * 0.85) + 0.10 * np.cos((x / w - 0.5) * 5)
        )
    for i, key in enumerate(light.pal[2][::-1]):
        fill_light = (0.10, 0.057, 0.023)[i]
        v = pixels[:, :, i] * intensity + (255 * a * f) * (
            rim * key * 0.76 + fill_light * (1 - grad) * 0.57
        )
        pixels[:, :, i] = np.clip(v, 0, 255 * a)
    surface.mark_dirty()


class LightingV3(Landscape):
    def begin(self, c, cam, t, world, smoke):
        self.tide = world.tide
        self.bounds = None
        self.sky(c, cam, t, smoke)
        self.lamps = [
            (p["x"], p["z"], p.get("h", 2.1))
            for p in world.props
            if p["type"] == "torch"
        ]
        self.lamps += [
            (u.x, u.z, 1.8) for u in world.units if u.visible and u.burn > 0.1
        ][:12]

    def draw_unit(self, c, cam, cache, u, t, wl):
        # Raster size is quantised only for cache reuse. Display size is continuous.
        boat = u.boat
        y = wl + 0.06 - u.sink if boat else 0
        sx, sy, s = cam.project(u.x, y, u.z)
        span = s * (u.length * 0.65 if boat else 4)
        if sx < -span or sx > cam.W + span or sy - s * 9 > cam.H:
            return
        raster = 2 ** math.ceil(math.log2(clamp(s, 8, 64)))
        img, ox, oy = cache.get(
            u.kind, u.kit, "row" if boat else u.anim, u.ph, raster, u.face < 0, uid=u.id
        )
        scale = s / (1.06 ** round(math.log(raster, 1.06)))
        self.ground_shadow(c, cam, u, wl)
        if not boat and u.moving and self.tod != "night":
            f = (t * 1.7 + u.id * 0.37) % 1
            glow(
                c,
                sx - u.face * s * f,
                sy - s * 0.36 * f,
                s * (0.43 + 0.66 * f),
                self.pal[1],
                0.16 * (1 - f),
            )
        angle = 0
        if boat:
            angle = math.radians(u.tilt * u.face + 0.48 * math.sin(t * 2.7 + u.id))
            sy += s * 0.042 * math.sin(t * 3.5 + u.id)
            wy = cam.project(u.x, wl, u.z)[1]
            if self.bounds and self.bounds[0] <= wy < self.bounds[1]:
                self.reflect(c, img, sx, sy, ox, oy, scale, angle, wy, s, t, u)
        c.save()
        if boat:
            c.rectangle(0, 0, cam.W, wy + 1)
            c.clip()
        c.translate(sx, sy)
        c.rotate(angle)
        c.scale(scale, scale)
        c.set_source_surface(img, -ox, -oy)
        c.paint()
        # Cool aerial fill and warm, distance-limited bounce from practical lights.
        fog = clamp((u.z - 19) * 0.008, 0, 0.45)
        if fog:
            c.set_source_rgba(*mix(self.pal[0], self.pal[1], 0.44), fog)
            c.mask_surface(img, -ox, -oy)
        if self.lamps:
            lamp_light(c, img, ox, oy, u, self.lamps, t, self.strength, self.tod == "night")
        c.restore()
        if boat and self.bounds and self.bounds[0] <= wy < self.bounds[1]:
            self.wake(c, sx, wy, s, t, u)
        if boat and u.burn and wy < cam.H * 1.2:
            self.deck_fire(c, u, sx, sy, wy, s, angle, t)

    def reflect(self, c, img, x, y, ox, oy, scale, angle, wy, s, t, u):
        h = min(s * 3.2, self.bounds[1] - wy)
        if h < 1:
            return
        width = img.get_width() * scale
        c.save()
        c.rectangle(x - width * 0.58, wy, width * 1.16, h)
        c.clip()
        # Draw a mirrored hull in broken strips displaced by passing ripples.
        for i in range(9):
            frac = i / 9
            c.save()
            c.rectangle(x - width * 0.58, wy + frac * h, width * 1.16, h / 9 + 0.2)
            c.clip()
            shift = math.sin(i * 4.1 + t * 3.8 + u.id) * s * (0.05 + frac * 0.25)
            c.translate(x + shift, wy + (wy - y) * 0.52)
            c.scale(1, -0.52)
            c.rotate(angle)
            c.scale(scale, scale)
            c.set_source_surface(img, -ox, -oy)
            c.paint_with_alpha(0.46 * (1 - frac))
            c.restore()
        if u.burn:
            glow(c, x, wy, s * 4, (1, 0.27, 0.04), u.burn * 0.45)
            for j in range(19):
                xx = x + s * math.sin(j * 32 + t * 1.6) * 3.4
                yy = wy + h * j / 19
                line(
                    c,
                    xx,
                    yy,
                    xx + s * (0.4 + j % 3),
                    yy,
                    1.3,
                    (1, 0.55, 0.09, u.burn * (1 - j / 19)),
                )
        c.restore()

    def wake(self, c, x, y, s, t, u):
        speed = 0 if u.stuck or u.group.order["type"] == "hold" else 1
        r = u.length * 0.43
        for j in range(17):
            f = (j * 0.618 + t * 0.66) % 1
            k = (j - 8) / 8
            xx = x + s * (k * r - u.face * f * speed * 1.8)
            yy = y + s * (0.04 + f * (0.25 + speed * 0.34))
            a = (0.35 + 0.26 * speed) * math.sin(math.pi * f)
            line(
                c,
                xx,
                yy,
                xx + s * (0.55 + 0.3 * math.cos(j * 2)),
                yy + 0.65,
                max(1, s * 0.048),
                (0.95, 0.92, 0.78, a),
            )
        if speed:
            for j in range(16):
                f = (t * 1.64 + j * 0.37) % 1
                xx = x + u.face * s * (r * 0.93 + math.sin(j) * 0.34 - f * 1.4)
                yy = y - s * f * (1 - f) * ((j % 4) + 0.5)
                line(
                    c,
                    xx,
                    yy,
                    xx + s * 0.08,
                    yy + 0.5,
                    max(1, s * 0.08),
                    (1, 0.96, 0.83, 0.78 * (1 - f)),
                )

    def torch(self, c, cam, p, t):
        x, y, s = cam.project(p["x"], p.get("h", 2.1), p["z"])
        line(c, x, y, x, cam.ground_y(p["z"]), s * 0.085, (0.22, 0.11, 0.05))
        self.flame(c, x, y, s * 0.39, t, p["x"], 1)

    def deck_fire(self, c, u, x, y, wy, s, angle, t):
        # Burn at fixed points ON the inclined deck. The world simulation still
        # controls the heat, lifetime and emission rate of drifting particles.
        tower = u.kind == "boat_tower"
        c.save()
        c.rectangle(0, 0, c.get_target().get_width(), wy)
        c.clip()
        for j in range(5 if tower else 3):
            p = j * 9.2 + u.id * 17
            dx = (
                u.length
                * s
                * ((j / (4 if tower else 2) - 0.5) * 0.73 + 0.028 * math.sin(p))
            )
            dy = -s * ((2.05 + (j % 3) * 1.05) if tower else 0.71)
            X = x + math.cos(angle) * dx - math.sin(angle) * dy
            Y = y + math.sin(angle) * dx + math.cos(angle) * dy
            r = (
                s
                * (0.34 + u.burn * 0.93)
                * (0.86 + 0.36 * math.sin(p))
                * (1 if tower else 0.66)
            )
            if X < -r * 5 or X > c.get_target().get_width() + r * 5:
                continue
            self.flame(c, X, Y, r, t, p, min(1, u.burn * 2.7))
            for k in range(5):
                f = (t * 0.54 + p * 0.36 + k * 0.2) % 1
                glow(
                    c,
                    X + r * (f * 2 + 0.46 * math.sin(p + k + f * 7)),
                    Y - r * (1.8 + f * 5.5),
                    r * (1.2 + 2.3 * f),
                    (0.11, 0.095, 0.104),
                    0.45 * math.sin(math.pi * f),
                )
        c.restore()

    def flame(self, c, x, y, r, t, phase, a):
        glow(c, x, y - r * 0.7, r * 3.4, (1, 0.29, 0.018), a * 0.86)
        for k in range(5):
            p = t * 6.1 + phase + k * 3.79
            X = x + (k - 2) * r * 0.42
            Y = y + r * 0.22 * math.cos(p)
            h = r * (
                1.54 + 0.7 * math.sin(p) + 0.64 * math.cos(0.67 * p) + 0.56 * (k % 2)
            )
            b = r * (0.36 + 0.16 * math.sin(p * 1.4))
            d = h * (0.19 + 0.32 * math.sin(p * 0.7))
            c.move_to(X - b, Y + r * 0.18)
            c.curve_to(
                X - b * 1.6, Y - h * 0.6, X + d + b, Y - h * 0.61, X + d, Y - h * 1.4
            )
            c.curve_to(
                X + d + b * 2,
                Y - h * 0.72,
                X + b * 0.6,
                Y - h * 0.66,
                X + b,
                Y + r * 0.18,
            )
            g = cairo.LinearGradient(X, Y + r * 0.17, X + d, Y - h * 1.4)
            g.add_color_stop_rgba(0, 1, 0.3, 0.01, 0)
            g.add_color_stop_rgba(0.19, 1, 0.97, 0.5, 0.96 * a)
            g.add_color_stop_rgba(0.43, 1, 0.48, 0.022, 0.93 * a)
            g.add_color_stop_rgba(0.86, 0.99, 0.12, 0.006, 0.71 * a)
            g.add_color_stop_rgba(1, 0.92, 0.12, 0.008, 0)
            c.set_source(g)
            c.fill()
        glow(c, x, y - r * 0.64, r * 1.46, (1, 0.58, 0.026), a * 0.72)

    def effect(self, c, cam, e, t):
        k, age = e["k"], t - e["t0"]
        if k not in ("flame", "smoke", "splash", "burst", "flash", "arrow"):
            return False
        f = age / e["life"]
        if not 0 <= f <= 1:
            return True
        if k == "arrow":
            if not e.get("fire"):
                return False

            def point(u):
                y = e["y0"] * (1 - u) + 0.6 * u + e["arc"] * 4 * u * (1 - u)
                return cam.project(
                    e["x0"] * (1 - u) + e["x1"] * u, y, e["z0"] * (1 - u) + e["z1"] * u
                )

            x, y, s = point(f)
            x0, y0, _ = point(max(0, f - 0.046 / e["life"]))
            line(c, x0, y0, x, y, max(1, s * 0.07), (0.44, 0.12, 0.01, 0.94))
            line(
                c,
                (x + x0) / 2,
                (y + y0) / 2,
                x,
                y,
                max(1, s * 0.055),
                (1, 0.79, 0.19, 0.95),
            )
            glow(c, x, y, max(4, s * 0.42), (1, 0.46, 0.02), 0.96)
            return True
        x, y, s = cam.project(
            e["x"], e.get("y", self.bg.water_level(self.tide)), e["z"]
        )
        if x < -10 * s or x > cam.W + 10 * s:
            return True
        p = e["x"] * 11 + e["z"]
        if k == "splash":
            for j in range(20):
                dx = math.sin(j * 7.1 + p) * s * 2.5
                dy = s * (1 + j % 5) * 0.62
                X, Y = x + f * dx, y - 4 * f * (1 - f) * dy
                line(
                    c,
                    X,
                    Y,
                    X - 0.045 * dx,
                    Y + 0.1 * dy * (1 - 2 * f),
                    max(1, 0.08 * s),
                    (0.91, 0.95, 1, 0.85 * (1 - f)),
                )
        elif k == "flash":
            glow(c, x, y, 2.25 * s, (1, 0.54, 0.11), 0.9 * (1 - f))
            for i in range(9):
                theta = 2.3 * i + p
                length = (1.6 + math.sin(i)) * s
                xx, yy = length * math.cos(theta), length * math.sin(theta) * 0.52
                line(
                    c,
                    x + xx * f,
                    y + yy * f,
                    x + xx * (f + 0.18),
                    y + yy * (f + 0.18),
                    max(1, s * 0.05),
                    (1, 0.83, 0.37, 1 - f),
                )
            glow(c, x, y, 0.65 * s, (1, 0.99, 0.8), 1 - f)
        else:
            if k == "flame":
                r = s * e["r"]
                x += s * (age * 0.45 + 0.16 * math.sin(p + t * 5))
                y -= s * age * 1.36
                glow(c, x, y, r, (1, 0.46, 0.06), 0.22 * (1 - f))
                for j in range(3):
                    z = (f + j * 0.33) % 1
                    X = x + r * (math.sin(j + p + z * 4) + z)
                    Y = y - r * (1 + z * 3)
                    line(c, X, Y, X + 1, Y - r * 0.17, 1.45, (1, 0.74, 0.17, 1 - z))
                y -= 1.65 * r
            for j in range(4):
                dx = s * (age * 1.1 + 0.76 * math.sin(p + j * 13))
                dy = s * (
                    age * (1.05 if k == "smoke" else 2.3) + 0.55 * math.cos(p + j * 6.8)
                )
                r = s * (0.7 + 2.1 * f) * e.get("r", 1)
                color = (0.14, 0.115, 0.13) if k == "flame" else (0.54, 0.48, 0.4)
                if k == "smoke":
                    color = (0.25, 0.27, 0.29) if j % 2 else (0.87, 0.83, 0.75)
                glow(
                    c,
                    x + dx,
                    y - dy,
                    r,
                    color,
                    (0.11 if k == "flame" else 0.43) * (1 - f),
                )
        return True

    def post(self, c, cam, w, t, smoke, beat):
        if beat.get("foreground", True):
            self.fringe(c, cam, t)
        for x, z, h in self.lamps:
            X, Y, s = cam.project(x, h, z)
            glow(
                c,
                X,
                Y,
                s * 4,
                (1, 0.39, 0.06),
                (0.14 + 0.035 * math.sin(t * 12 + x)) * self.strength,
            )
        super().finish(c, cam, w, t, smoke)
        # Warm highlights, cool shadows. The HUD is composited afterwards.
        wash(
            c,
            cam.H * 0.68,
            cam.H,
            cam.W,
            (0, (0.02, 0.04, 0.06, 0)),
            (1, (0.01, 0.025, 0.04, 0.49)),
        )
