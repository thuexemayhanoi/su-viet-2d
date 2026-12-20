# -*- coding: utf-8 -*-
"""Tiện ích chung: màu, easing, RNG cố định, camera phối cảnh 2.5D.

Hệ tọa độ thế giới (mét): x ngang, z chiều sâu (0 = sát máy quay), y hướng lên.
Camera nhìn ngang hơi chúc xuống, nên lính ở xa nhỏ hơn và cao hơn trên màn."""
import math, random

D0 = 20.0      # khoảng cách từ máy quay tới hàng z = 0 (m)
CAM_H = 12.0   # độ cao máy quay (m)


def hex2rgb(h, a=None):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return (r, g, b) if a is None else (r, g, b, a)


def mix(c1, c2, t):
    return tuple(a + (b - a) * t for a, b in zip(c1, c2))


def shade(c, k):
    """k < 1 tối đi, k > 1 sáng lên."""
    return tuple(max(0.0, min(1.0, v * k)) for v in c)


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def smooth(t):
    t = clamp(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def keyframes(track, t, ease=True):
    """track: [[t, v], ...] hoặc [[t, [v1, v2..]], ...]; nội suy theo thời gian."""
    if not track:
        return None
    if t <= track[0][0]:
        return track[0][1]
    for (t0, v0), (t1, v1) in zip(track, track[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / max(1e-6, t1 - t0)
            u = smooth(u) if ease else u
            if isinstance(v0, (list, tuple)):
                return [lerp(a, b, u) for a, b in zip(v0, v1)]
            return lerp(v0, v1, u)
    return track[-1][1]


class Rng(random.Random):
    pass


class Camera:
    def __init__(self, W, H, cam_h=CAM_H):
        self.W, self.H = W, H
        self.cam_h = cam_h
        self.anchor = 0.62
        self.x, self.z, self.zoom = 0.0, 15.0, 1.0
        self.shake = 0.0
        self._sx = self._sy = 0.0
        self.update()

    def set(self, x, z, zoom, shake=0.0, t=0.0, cam_h=None, anchor=None):
        if cam_h is not None:
            self.cam_h = cam_h
        if anchor is not None:
            self.anchor = anchor
        self.x, self.z, self.zoom, self.shake = x, z, zoom, shake
        if shake > 0:
            self._sx = math.sin(t * 53.0) * shake * self.H * 0.004
            self._sy = math.cos(t * 41.0) * shake * self.H * 0.003
        else:
            self._sx = self._sy = 0.0
        self.update()

    def update(self):
        self.F = self.H * 0.74 * self.zoom
        # giữ điểm mặt đất ở độ sâu z của camera tại 62% chiều cao khung hình
        self.horizon = self.H * self.anchor - self.cam_h * self.F / (self.z + D0)

    def scale(self, z):
        """số pixel cho 1 mét ở độ sâu z"""
        return self.F / (z + D0)

    def project(self, x, y, z):
        s = self.F / (z + D0)
        return (self.W * 0.5 + (x - self.x) * s + self._sx,
                self.horizon + (self.cam_h - y) * s + self._sy, s)

    def ground_y(self, z):
        return self.horizon + self.cam_h * self.F / (z + D0) + self._sy

    def z_at_screen_y(self, sy):
        """độ sâu của mặt đất tại dòng quét sy (dùng để tô nền)."""
        dy = sy - self.horizon - self._sy
        if dy <= 0.5:
            return 1e6
        return self.cam_h * self.F / dy - D0

    def visible_x(self, z, margin=4.0):
        s = self.F / (z + D0)
        half = self.W * 0.5 / s
        return self.x - half - margin, self.x + half + margin
