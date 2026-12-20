"""Opt-in 2.5D camera. Use metres for the dolly and a separate focal length."""

import math

from .core import D0, Camera, keyframes, lerp, smooth


class DollyCamera(Camera):
    travel = 0.0

    def update(self):
        self.F = self.H * 0.74 * self.zoom
        self.horizon = self.H * self.anchor - self.cam_h * self.scale(self.z)

    def scale(self, z):
        return self.F / max(1.0, z + D0 + self.travel)

    def project(self, x, y, z):
        s = self.scale(z)
        return (
            self.W * 0.5 + (x - self.x) * s + self._sx,
            self.horizon + (self.cam_h - y) * s + self._sy,
            s,
        )

    def ground_y(self, z):
        return self.horizon + self.cam_h * self.scale(z) + self._sy

    def z_at_screen_y(self, sy):
        return super().z_at_screen_y(sy) - self.travel


# Focal scale, camera height, focus ordinate, movement in metres.
ANGLES = {
    "wide": (0.83, 22, 0.61, 3),
    "high": (1.36, 21, 0.55, -2),
    "medium": (1.85, 8, 0.61, 2),
    "low": (2.39, 3.9, 0.62, 2),
    "close": (3.45, 6.3, 0.66, -2),
    "reveal": (0.92, 22, 0.58, -4),
}


def plan(script):
    """Editorial beats are optional. Otherwise cut on action, preserving holds."""
    duration = script["duration"]
    beats = script["cinematic"].get("beats")
    if beats is None:
        beats = [{"t": 0, "angle": "wide"}]
        cues = []
        populated = {g["id"] for g in script.get("groups", []) if g["count"]}
        for e in script.get("events", []):
            k = e["type"]
            if k == "order" and (
                e.get("order") == "hold" or ("to" not in e and not e.get("order"))
            ):
                continue
            angle = {
                "volley": "high",
                "cannon": "medium",
                "ignite": "close",
                "kill": "medium",
                "order": "low",
            }.get(k)
            if angle:
                group = e.get("target") if k == "volley" else e.get("group")
                choices = group if isinstance(group, list) else [group]
                group = next((g for g in choices if g in populated), None)
                if not group:
                    continue
                cues.append(
                    {"t": max(0.0, e["t"] - 0.28), "angle": angle, "group": group}
                )
        cues += [{"t": e["t"], "angle": "reveal"} for e in script.get("titles", [])]
        cues.sort(key=lambda e: e["t"])
        # Leave time to read a shot. A movement order just before an attack
        # must not consume the cut that shows the target being hit.
        for i, cue in enumerate(cues):
            if cue["t"] - beats[-1]["t"] < 2.25 or duration - cue["t"] < 1.6:
                continue
            if cue["angle"] == "low":
                defer = False
                for j in range(i + 1, len(cues)):
                    following = cues[j]
                    if following["t"] - cue["t"] > 0.65:
                        break
                    if following["angle"] != "low" and duration - following["t"] >= 1.6:
                        defer = True
                        break
                if defer:
                    continue
            prev = beats[-1]
            if cue["angle"] == prev["angle"] and cue.get("group") == prev.get("group"):
                continue
            if cue["t"] - prev["t"] >= 6 and prev["angle"] == "low":
                beats.append(dict(prev, angle="medium", t=(prev["t"] + cue["t"]) / 2))
            if cue["angle"] == beats[-1]["angle"] == "close":
                cue = dict(cue, angle="medium")
            beats.append(cue)
    if not beats or beats[0]["t"] != 0:
        raise ValueError("V3 beats must start at 0")
    groups = {g["id"]: g for g in script.get("groups", [])}
    for i, b in enumerate(beats):
        if b["angle"] not in ANGLES or not (0 <= b["t"] < duration):
            raise ValueError(f"Invalid V3 beat: {b}")
        if i and b["t"] <= beats[i - 1]["t"]:
            raise ValueError("V3 beats must be strictly increasing")
        pan = b.get("pan", [0, 0])
        if (
            len(pan) != 2
            or not all(math.isfinite(x) for x in [*pan, b.get("dz", 0)])
            or not 0.15 <= b.get("zoom", 1) <= 7
            or not 1 <= b.get("height", 10) <= 45
            or not 0.28 <= b.get("anchor", 0.6) <= 0.8
            or not isinstance(b.get("index", 0), int)
        ):
            raise ValueError(f"Invalid V3 pose: {b}")
        if b.get("group") is not None:
            spec = groups.get(b["group"])
            if not spec or not 0 <= b.get("index", 0) < spec["count"]:
                raise ValueError(f"Invalid V3 subject: {b}")
    return beats


class ActionTrack:
    def __init__(self, script):
        self.script = script
        self.beats = plan(script)
        self.active = self.subject = None
        self.dip = 0.0

    def update(self, cam, world, t, dt):
        idx = max(i for i, b in enumerate(self.beats) if b["t"] <= t + 1e-8)
        b = self.beats[idx]
        end = (
            self.beats[idx + 1]["t"]
            if idx + 1 < len(self.beats)
            else self.script["duration"]
        )
        f = smooth((t - b["t"]) / (end - b["t"]))
        angle = b["angle"]
        zoom, height, anchor, travel = ANGLES[angle]
        ref = keyframes(self.script.get("camera"), t) or [
            self.script.get("width", 400) / 2,
            22,
            1,
        ]
        if b is not self.active:
            self.active, self.subject = b, None

            if b.get("group"):
                group = world.groups[b["group"]]
                if "index" in b:
                    self.subject = group.units[b["index"]]
                else:
                    # Lock for the shot. Prefer a clear near rank over a hidden centroid.
                    valid = [u for u in group.units if u.visible and u.alive]
                    if valid:
                        mx = sum(u.x for u in valid) / len(valid)
                        self.subject = min(
                            valid, key=lambda u: abs(u.x - mx) + 0.68 * u.z
                        )
            self.x, self.z = ref[:2]
            if self.subject is not None and self.subject.visible:
                self.x, self.z = self.subject.x, self.subject.z
        u = self.subject
        if u is not None and u.visible:
            target = u.x, u.z
            if not u.boat:
                zoom *= 1.75
        else:
            target = ref[:2]
        # Suppress velocity discontinuities from stop, charge and grounding.
        follow = 1 - math.exp(-dt * (9 if u else 4))
        self.x, self.z = (lerp(a, v, follow) for a, v in zip((self.x, self.z), target))
        z = max(-8.0, self.z + b.get("dz", 0))
        cam.travel = travel * (0.5 - f)
        zoom = b.get("zoom", zoom) * (
            1 + (0.115 if angle != "reveal" else -0.14) * (f - 0.5)
        )
        anchor = b.get("anchor", anchor)
        height = min(
            b.get("height", height),
            (anchor - 0.105) * (z + D0 + cam.travel) / (0.74 * zoom),
        )
        x = self.x + lerp(*b.get("pan", [-2, 2]), f)
        cam.set(x, z, zoom, 0, t, cam_h=height, anchor=anchor)
        # A brief dip into shadow for the last reveal. Keep action cuts clean.
        self.dip = 0.0
        if idx + 1 < len(self.beats) and self.beats[idx + 1]["angle"] == "reveal":
            self.dip = 0.65 * smooth(1 - (end - t) / 0.23)
        if angle == "reveal" and idx:
            self.dip = 0.65 * smooth(1 - (t - b["t"]) / 0.30)
        return b
