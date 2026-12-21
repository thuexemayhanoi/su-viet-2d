# -*- coding: utf-8 -*-
"""Render một kịch bản trận (battles/*.json) ra MP4.

  python -m engine.render battles/T21_bach_dang_938.json --out out/T21.mp4 --res 1280x720 --fps 24
  python -m engine.render battles/T21_bach_dang_938.json --stills 3,12,25   # chỉ xuất vài khung PNG để duyệt

Kịch bản gồm: nền (preset), các nhóm quân, cọc, vật cố định, và dòng thời gian sự kiện:
camera, thủy triều, lệnh hành quân/xung phong, loạt tên, phóng hỏa, tiêu đề, phụ đề, bản đồ chiến thuật."""
import argparse, json, math, os, subprocess, sys, time
import cairo
from .core import Camera, keyframes, clamp, smooth, hex2rgb
from .background import Background
from .setting_bg import SettingBackground
from .cinematic import ShotTrack, CinematicLight
from .director_v3 import DollyCamera, ActionTrack
from .world import World
from .sprites import SpriteCache
from . import hud

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def load_data(name):
    with open(os.path.join(ROOT, "data", name + ".json"), encoding="utf-8") as f:
        return json.load(f)


class Director:
    def __init__(self, script, W, H, fps):
        self.s = script
        self.W, self.H, self.fps = W, H, fps
        from .kit_patch import patch_kits
        self.kits = patch_kits(load_data("kits"), script.get("film"))
        settings = load_data("settings")
        bc = settings.get(script.get("setting", ""), {})
        preset = script.get("preset") or bc.get("preset") or "plain"
        self.bg = Background(preset, script.get("time_of_day", "morning"), script.get("width", 400), script.get("seed", 1),
                             water=script.get("water"))
        # có engine/assets/settings/<BC>.py thì vẽ trời, núi xa, cảnh giữa và tiền cảnh bằng tài sản; không có thì như cũ
        self.bg = SettingBackground(self.bg, script.get("setting", ""), script.get("time_of_day", "morning"), align_horizon=bool(script.get("cinematic")))
        self.world = World(script, self.bg, script.get("seed", 1))
        self.cam = Camera(W, H, script.get("cam_h", 12.0))
        cinema = script.get("cinematic") or {}
        self.shots = ShotTrack(cinema["shots"], script["duration"]) if cinema.get("shots") else None
        self.light = CinematicLight(cinema.get("lighting", {}), script.get("time_of_day", "morning")) if cinema.get("lighting") else None
        self.v3 = cinema.get("version") == 3
        if self.v3:
            self.cam = DollyCamera(W, H)
            self.shots = ActionTrack(script)
            for unit in self.world.units:
                unit.visible = unit.group.visible_from <= 0
        self.sprites = SpriteCache(self.kits)
        if self.v3:
            from .lighting_v3 import LightingV3, shade_sprite
            self.light = LightingV3(cinema.get("lighting", {}), self.bg, script.get("seed",1))
            self.sprites.shader = lambda surf, body, oy: shade_sprite(surf, self.light, body, oy)
        self.events = sorted(script.get("events", []), key=lambda e: e["t"])
        self.ev_i = 0
        self.t = 0.0
        # nhật ký cho bộ âm thanh: thống kê từng khung + sự kiện có vị trí
        self.log = {"fps": fps, "preset": preset, "frames": [], "events": []}

    # ------------------------------------------------------------ sự kiện
    def _fire_events(self):
        w = self.world
        while self.ev_i < len(self.events) and self.events[self.ev_i]["t"] <= self.t:
            e = self.events[self.ev_i]
            self.ev_i += 1
            k = e["type"]
            if k == "order":
                o = dict(e)
                o["type"] = e.get("order", "move" if "to" in e else "hold")
                for gid in ([e["group"]] if isinstance(e["group"], str) else e["group"]):
                    w.order(gid, o)
                    g = w.groups[gid]
                    self.log["events"].append([round(self.t, 3), "order", o["type"], g.kind, g.team, round(g.cx, 1)])
            elif k == "volley":
                gids = e["group"] if isinstance(e["group"], list) else [e["group"]]
                for i, gid in enumerate(gids):
                    n = e.get("n", 40) // len(gids) + (i < e.get("n", 40) % len(gids))
                    if n > 0:
                        w.volley(gid, e["target"], n, e.get("fire", False), e.get("hit", 1.0))
            elif k == "ignite":
                for u in w.groups[e["group"]].units:
                    if w.rng.random() < e.get("p", 1.0):
                        u.burn = max(u.burn, 0.2)
            elif k == "kill":
                us = [u for u in w.groups[e["group"]].units if u.alive]
                for u in us[: int(len(us) * e.get("frac", 0.5))]:
                    w.kill(u); w.kill(u); w.kill(u)
            elif k == "cannon":
                g = w.groups[e["group"]]
                for u in g.units:
                    if u.alive:
                        w.effects.append(dict(k="smoke", x=u.x + 1.5 * u.face, z=u.z, y=1.2, t0=w.t, life=3.5, r=1.6))
                        w.effects.append(dict(k="flash", x=u.x + 1.5 * u.face, z=u.z, y=1.2, t0=w.t, life=0.15))
                tg = w.groups.get(e.get("target"))
                if tg:
                    for _ in range(e.get("hits", 6)):
                        vs = [v for v in tg.units if v.alive]
                        if not vs:
                            break
                        v = vs[w.rng.randrange(len(vs))]
                        w.effects.append(dict(k="burst", x=v.x, z=v.z, y=0.5, t0=w.t + 0.3, life=0.9))
                        w.effects.append(dict(k="pending_kill", uid=v.id, at=w.t + 0.35))

    def _log_frame(self, t, dt):
        w = self.world
        mv = me = cav = el = bo = alive = 0
        for u in w.units:
            if not u.visible or not u.alive:
                continue
            alive += 1
            if u.boat:
                bo += u.group.order["type"] in ("move", "charge", "flee", "advance") and not u.stuck
            elif u.kind.startswith("elephant"):
                el += u.moving or u.anim == "attack"
            elif u.kind.startswith("cav") or u.kind == "general_horse":
                cav += u.moving
            elif u.anim == "attack" and u.kind not in ("archer", "crossbow", "musket", "cav_archer"):
                me += 1
            elif u.moving:
                mv += 1
        fl = sum(1 for e in w.effects if e["k"] == "flame")
        cx = self.cam.x
        self.log["frames"].append([round(t, 3), mv, me, cav, el, bo, fl, alive, round(cx, 1), round(self.cam.zoom, 2)])
        names = {"arrow": "arrow", "bullet": "shot", "flash": "cannon", "splash": "splash", "burst": "impact"}
        for e in w.effects:
            k = names.get(e["k"])
            # Orders are dispatched before world.step, so projectiles can have
            # a birth time exactly one dt before the first frame that sees them.
            if k and getattr(self, "v3", False):
                if e.get("_logged") or e["t0"] > t:
                    continue
                e["_logged"] = True
            if k and (self.v3 or t - dt < e["t0"] <= t):
                self.log["events"].append([round(e["t0"], 3), k, round(e.get("x", e.get("x0", 0)), 1), round(e.get("z", e.get("z0", 0)), 1)])

    # ------------------------------------------------------------ vẽ
    def frame(self, ctx, dt):
        s, W, H = self.s, self.W, self.H
        self.t += dt
        t = self.t
        self._fire_events()
        tide = keyframes(s.get("tide", [[0, 1.0]]), t)
        self.world.tide = tide
        self.world.step(dt)
        shake = keyframes(s.get("shake", [[0, 0]]), t, ease=False)
        shot = {}
        if self.v3:
            shot = self.shots.update(self.cam, self.world, t, dt)
            self.log.setdefault("camera_v3", []).append(
                [round(t,4), shot["angle"], round(self.cam.x,4), round(self.cam.z,4),
                 round(self.cam.horizon/H,5), round(self.cam.travel,4)])
        elif self.shots:
            pose, shot = self.shots.at(t)
            self.cam.set(*pose[:3], shake * shot.get("shake", 1.0), t, cam_h=pose[3], anchor=pose[4])
        else:
            cam = keyframes(s["camera"], t)
            self.cam.set(cam[0], cam[1], cam[2], shake, t)
        self._log_frame(t, dt)
        if ctx is None:  # Deterministic audio replay without painting pixels.
            return
        smoke = keyframes(s.get("smoke_sky", [[0, 0]]), t)
        if self.v3:
            self.light.begin(ctx,self.cam,t,self.world,smoke)
        else:
            self.bg.draw_sky(ctx, self.cam, t, smoke)
            self.bg.draw_ground(ctx, self.cam, t, tide)
            if self.light:
                self.light.background(ctx, self.cam, self.bg, tide, t)
            self.bg.draw_decor(ctx, self.cam, t, -100, 1000)
        self._draw_world(ctx, t)
        if not self.v3 and shot.get("foreground", True):
            self.bg.draw_near(ctx, self.cam, t)
        if self.v3:
            self.light.post(ctx,self.cam,self.world,t,smoke,shot)
            if self.shots.dip:
                ctx.set_source_rgba(.04,.056,.065,self.shots.dip)
                ctx.paint()
        elif self.light:
            self.light.finish(ctx, self.cam, self.world, t, smoke)
        # bản đồ, chữ
        for m in s.get("maps", []):
            a = hud._alpha(t, m["t0"], m["t1"] - m["t0"], 0.6)
            if a > 0:
                hud.tactical_map(ctx, W, H, m, t - m["t0"], a)
        for c in s.get("captions", []):
            hud.caption(ctx, W, H, c["text"], hud._alpha(t, c["t"], c.get("dur", 4)))
        for c in s.get("titles", []):
            hud.title_card(ctx, W, H, c["text"], c.get("sub", ""), hud._alpha(t, c["t"], c.get("dur", 4), 0.8))
        for c in s.get("ost", []):
            a = hud._alpha(t, c["t"], c["dur"], 0.5)
            if a > 0:
                hud.ost_card(ctx, W, H, c["kind"], c["lines"], a)
        for c in s.get("subs", []):
            subtitle = hud.mobile_subtitle if self.v3 else hud.subtitle
            subtitle(ctx, W, H, c["text"], hud._alpha(t,c["t"],c.get("dur",4),.14 if self.v3 else .3))
        for c in s.get("shouts", []):
            if c.get("sub", True):
                hud.speech(ctx, W, H, c.get("who", ""), c["text"], hud._alpha(t, c["t"], c.get("dur", 2), 0.15))
        fade = keyframes(s.get("fade", [[0, 0]]), t)
        if fade and fade > 0:
            ctx.set_source_rgba(0, 0, 0, fade); ctx.paint()

    def _draw_world(self, ctx, t):
        cam, w, W, H = self.cam, self.world, self.W, self.H
        wl = self.bg.water_level(w.tide)
        items = []
        for u in w.units:
            if not u.visible:
                continue
            if u.state == "dead" and not u.boat and (t - (u.die_t or 0)) > 25:
                continue
            items.append((u.z, 0, u))
        for st in w.stakes:
            items.append((st[1], 1, st))
        for p in w.props:
            items.append((p["z"], 2, p))
        for e in w.effects:
            if e["k"] in ("arrow", "bullet"):
                items.append((min(e["z0"], e["z1"]) - 0.1, 3, e))
            elif "z" in e:
                items.append((e["z"] - 0.2, 3, e))
        items.sort(key=lambda it: -it[0])
        for z, kind, obj in items:
            if z < -18:
                continue
            if kind == 0:
                self._draw_unit(ctx, obj, t, wl)
            elif kind == 1:
                self._draw_stake(ctx, obj, wl)
            elif kind == 2:
                self._draw_prop(ctx, obj, t)
            else:
                self._draw_effect(ctx, obj, t)

    def _draw_unit(self, ctx, u, t, wl):
        cam = self.cam
        if self.v3:
            return self.light.draw_unit(ctx,cam,self.sprites,u,t,wl)
        y = u.y if u.boat else 0.0
        sx, sy, s = cam.project(u.x, y, u.z)
        if sx < -s * 25 or sx > self.W + s * 25 or sy < cam.horizon - 5 or sy > self.H + s * 4:
            return
        fog = 2 if u.z > 55 else (1 if u.z > 30 else 0)
        flip = u.face < 0
        anim = u.anim if not u.boat else "row"
        surf, ox, oy = self.sprites.get(u.kind, u.kit, anim, u.ph, s, flip, fog, uid=u.id)
        if self.light:
            self.light.ground_shadow(ctx, cam, u, wl)
        if u.boat and (u.tilt or u.sink):
            ctx.save()
            if u.sink > 0 and self.bg.water_band(self.world.tide):
                # cắt phần thân đã chìm dưới mặt nước
                wy = cam.project(u.x, wl, u.z)[1]
                ctx.rectangle(0, 0, self.W, wy + s * 0.3)
                ctx.clip()
            ctx.translate(sx, sy)
            ctx.rotate(math.radians(u.tilt * (1 if not flip else -1)))
            if self.light:
                self.light.sprite(ctx, surf, -ox, -oy, u.burn)
            else:
                ctx.set_source_surface(surf, -ox, -oy)
                ctx.paint()
            ctx.restore()
        else:
            if self.light:
                self.light.sprite(ctx, surf, sx - ox, sy - oy, u.burn)
            else:
                ctx.set_source_surface(surf, sx - ox, sy - oy)
                ctx.paint()
        if u.boat:   # gợn nước quanh thân thuyền
            wy = cam.project(u.x, wl, u.z)[1]
            ctx.set_source_rgba(0.9, 0.95, 1, 0.35)
            ctx.set_line_width(max(1, s * 0.08))
            L = u.length * s * 0.55
            ctx.move_to(sx - L, wy); ctx.line_to(sx + L, wy); ctx.stroke()

    def _draw_stake(self, ctx, st, wl):
        x, z, r = st
        top = self.world.stake_top + r * 0.25
        base = min(wl, top) if self.bg.water_band(self.world.tide) else -1.0
        if wl >= top:      # triều lên: cọc chìm, chỉ có gợn nước nhẹ
            sx, sy, s = self.cam.project(x, wl, z)
            ctx.set_source_rgba(0.75, 0.85, 0.9, 0.25)
            ctx.arc(sx, sy, max(0.8, s * 0.18), 0, math.tau); ctx.fill()
            return
        x0, y0, s = self.cam.project(x, base, z)
        x1, y1, _ = self.cam.project(x + 0.25, top, z)
        if x0 < -20 or x0 > self.W + 20:
            return
        ctx.set_line_width(max(1.2, s * 0.22))
        ctx.set_source_rgb(0.22, 0.14, 0.08)
        ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.stroke()
        ctx.set_source_rgb(0.55, 0.55, 0.58)
        ctx.move_to(x1 - s * 0.1, y1 + s * 0.25); ctx.line_to(x1 + s * 0.03, y1 - s * 0.2); ctx.line_to(x1 + s * 0.14, y1 + s * 0.25)
        ctx.close_path(); ctx.fill()
        ctx.set_source_rgba(0.85, 0.92, 0.95, 0.5)
        ctx.set_line_width(max(1, s * 0.05))
        ctx.move_to(x0 - s * 0.25, y0); ctx.line_to(x0 + s * 0.25, y0); ctx.stroke()

    def _draw_prop(self, ctx, p, t):
        cam = self.cam
        k = p["type"]
        if self.v3 and k == "torch":
            return self.light.torch(ctx,cam,p,t)
        if k == "post":         # một cọc của tường đồn (kèm ụ đất)
            if p.get("gone") is not None and t >= p["gone"]:
                return
            b = cam.project(p["x"], 0, p["z"]); s = b[2]
            if b[0] < -20 or b[0] > self.W + 20:
                return
            ctx.set_source_rgb(0.45, 0.35, 0.22)
            ctx.rectangle(b[0] - s * 0.45, b[1] - s * 1.0, s * 0.9, s * 1.0); ctx.fill()
            tp = cam.project(p["x"], p["h"], p["z"])
            ctx.set_line_width(max(1.2, s * 0.28)); ctx.set_source_rgb(0.36, 0.25, 0.13)
            ctx.move_to(b[0], b[1] - s * 0.9); ctx.line_to(tp[0], tp[1]); ctx.stroke()
            ctx.move_to(tp[0] - s * 0.14, tp[1] + s * 0.2); ctx.line_to(tp[0], tp[1] - s * 0.25); ctx.line_to(tp[0] + s * 0.14, tp[1] + s * 0.2)
            ctx.close_path(); ctx.fill()
        elif k == "palisade":     # tường cọc tre / lũy đồn (kiểu cũ, song song trục x)
            x0, x1, z, h = p["x0"], p["x1"], p["z"], p.get("h", 2.6)
            broken = p.get("breach")
            gap = broken and t >= broken[0]
            a0, a1 = cam.project(x0, 0, z), cam.project(x1, 0, z)
            if a1[0] < -50 or a0[0] > self.W + 50:
                return
            # ụ đất
            e0, e1 = cam.project(x0, 1.0, z), cam.project(x1, 1.0, z)
            ctx.move_to(a0[0], a0[1]); ctx.line_to(e0[0], e0[1]); ctx.line_to(e1[0], e1[1]); ctx.line_to(a1[0], a1[1])
            ctx.close_path(); ctx.set_source_rgb(0.45, 0.35, 0.22); ctx.fill()
            step = 0.55
            n = int((x1 - x0) / step)
            ctx.set_line_width(max(1, cam.scale(z) * 0.2))
            for i in range(n):
                x = x0 + i * step
                if gap and broken[1] <= x <= broken[2]:
                    continue
                b = cam.project(x, 0.9, z); tp = cam.project(x, h + (i % 3) * 0.12, z)
                if b[0] < -10 or b[0] > self.W + 10:
                    continue
                ctx.set_source_rgb(0.40, 0.28, 0.15)
                ctx.move_to(b[0], b[1]); ctx.line_to(tp[0], tp[1]); ctx.stroke()
        elif k == "flagpole":
            b = cam.project(p["x"], 0, p["z"]); tp = cam.project(p["x"], p.get("h", 8), p["z"])
            s = b[2]
            ctx.set_line_width(max(1, s * 0.12)); ctx.set_source_rgb(0.3, 0.2, 0.1)
            ctx.move_to(b[0], b[1]); ctx.line_to(tp[0], tp[1]); ctx.stroke()
            col = hex2rgb(p.get("color", "#b71c1c"))
            wv = math.sin(t * 3) * s * 0.3
            d = p.get("dir", 1)
            ctx.move_to(tp[0], tp[1])
            ctx.curve_to(tp[0] + d * s, tp[1] + wv, tp[0] + d * s * 2, tp[1] - wv, tp[0] + d * s * 3, tp[1] + wv)
            ctx.line_to(tp[0] + d * s * 3, tp[1] + s * 1.8 + wv)
            ctx.curve_to(tp[0] + d * s * 2, tp[1] + s * 1.8 - wv, tp[0] + d * s, tp[1] + s * 1.8 + wv, tp[0], tp[1] + s * 1.8)
            ctx.close_path(); ctx.set_source_rgb(*col); ctx.fill()
            if p.get("text"):
                ctx.select_font_face("Noto Serif CJK SC" if any(ord(ch) > 0x2E80 for ch in p["text"]) else "DejaVu Serif", 0, 1); ctx.set_font_size(s * 0.8)
                e = ctx.text_extents(p["text"])
                ctx.move_to(tp[0] + d * s * 1.5 - e.x_advance / 2, tp[1] + s * 1.15)
                ctx.set_source_rgb(1, 0.9, 0.5); ctx.show_text(p["text"])
        elif k == "tent":
            b = cam.project(p["x"], 0, p["z"]); s = b[2]
            w_, h_ = s * p.get("w", 3), s * p.get("h", 2.5)
            ctx.move_to(b[0] - w_ / 2, b[1]); ctx.line_to(b[0], b[1] - h_); ctx.line_to(b[0] + w_ / 2, b[1]); ctx.close_path()
            ctx.set_source_rgb(*hex2rgb(p.get("color", "#d7ccc8"))); ctx.fill_preserve()
            ctx.set_source_rgb(0.2, 0.15, 0.1); ctx.set_line_width(max(1, s * 0.05)); ctx.stroke()
        elif k == "rock":
            b = cam.project(p["x"], 0, p["z"]); s = b[2]
            r = s * p.get("r", 3)
            ctx.move_to(b[0] - r, b[1]); ctx.curve_to(b[0] - r, b[1] - r * 1.6, b[0] + r * 0.6, b[1] - r * 2.2, b[0] + r, b[1])
            ctx.close_path(); ctx.set_source_rgb(0.42, 0.42, 0.40); ctx.fill()

    def _draw_effect(self, ctx, e, t):
        cam = self.cam
        if self.v3 and self.light.effect(ctx,cam,e,t):
            return
        age = t - e["t0"]
        if age < 0:
            return
        u = age / e["life"]
        k = e["k"]
        if k in ("arrow", "bullet"):
            x = e["x0"] + (e["x1"] - e["x0"]) * u
            z = e["z0"] + (e["z1"] - e["z0"]) * u
            y = e["y0"] * (1 - u) + 0.6 * u + e["arc"] * 4 * u * (1 - u)
            sx, sy, s = cam.project(x, y, z)
            if k == "bullet":
                return
            dx = (e["x1"] - e["x0"]) / e["life"]
            dy = (0.6 - e["y0"]) / e["life"] + e["arc"] * 4 * (1 - 2 * u) / e["life"]
            ang = math.atan2(-dy, dx)
            L = s * 0.8
            ctx.set_line_width(max(0.8, s * 0.04))
            ctx.set_source_rgb(0.15, 0.10, 0.05)
            ctx.move_to(sx - math.cos(ang) * L, sy - math.sin(ang) * L); ctx.line_to(sx, sy); ctx.stroke()
            if e.get("fire"):
                ctx.set_source_rgba(1, 0.6, 0.1, 0.9); ctx.arc(sx, sy, max(1.5, s * 0.12), 0, math.tau); ctx.fill()
        elif k == "smoke":
            sx, sy, s = cam.project(e["x"] + age * 0.4, e["y"] + age * 0.6, e["z"])
            ctx.set_source_rgba(0.85, 0.85, 0.82, 0.55 * (1 - u))
            ctx.arc(sx, sy, s * e["r"] * (0.6 + age * 0.9), 0, math.tau); ctx.fill()
        elif k == "flame":
            sx, sy, s = cam.project(e["x"] + age * 0.3, e["y"] + age * 1.8, e["z"])
            r = s * e["r"] * (1.0 - u * 0.5)
            if r < 0.8:
                return
            # ngọn lửa hình giọt nước, lõi vàng, viền cam đỏ, tắt dần thành khói
            g = cairo.RadialGradient(sx, sy + r * 0.3, r * 0.05, sx, sy, r * 1.2)
            a = (1 - u) ** 1.3
            g.add_color_stop_rgba(0, 1.0, 0.95, 0.6, 0.95 * a)
            g.add_color_stop_rgba(0.35, 1.0, 0.55, 0.1, 0.85 * a)
            g.add_color_stop_rgba(0.75, 0.75, 0.12, 0.02, 0.45 * a)
            g.add_color_stop_rgba(1, 0.5, 0.05, 0.0, 0)
            ctx.move_to(sx, sy - r * 1.9)
            ctx.curve_to(sx + r * 0.9, sy - r * 0.6, sx + r * 1.0, sy + r * 0.8, sx, sy + r)
            ctx.curve_to(sx - r * 1.0, sy + r * 0.8, sx - r * 0.9, sy - r * 0.6, sx, sy - r * 1.9)
            ctx.set_source(g); ctx.fill()
            if u > 0.45:
                ctx.set_source_rgba(0.22, 0.20, 0.19, 0.30 * (1 - u))
                ctx.arc(sx + r * 0.3, sy - r * 2.2, r * (1.0 + u), 0, math.tau); ctx.fill()
        elif k == "splash":
            sx, sy, s = cam.project(e["x"], 0, e["z"])
            ctx.set_source_rgba(0.9, 0.95, 1, 0.8 * (1 - u))
            ctx.set_line_width(max(1, s * 0.07))
            for i in range(5):
                a = -math.pi / 2 + (i - 2) * 0.35
                r = s * (0.4 + 1.4 * u)
                ctx.move_to(sx, sy); ctx.line_to(sx + math.cos(a) * r, sy + math.sin(a) * r * (1 - u * 0.5)); ctx.stroke()
        elif k == "flash":
            sx, sy, s = cam.project(e["x"], e["y"], e["z"])
            ctx.set_source_rgba(1, 0.9, 0.5, 1 - u); ctx.arc(sx, sy, s * 1.2, 0, math.tau); ctx.fill()
        elif k == "burst":
            sx, sy, s = cam.project(e["x"], e["y"] + age, e["z"])
            ctx.set_source_rgba(0.45, 0.38, 0.30, 0.7 * (1 - u)); ctx.arc(sx, sy, s * (0.6 + 2.5 * u), 0, math.tau); ctx.fill()


def render(script_path, out, res="1280x720", fps=24, stills=None, start=0.0, end=None, cinematic_v3=None):
    with open(script_path, encoding="utf-8") as f:
        script = json.load(f)
    if cinematic_v3:
        config = {"version": 3}
        if cinematic_v3 != "auto":
            with open(cinematic_v3, encoding="utf-8") as f:
                config.update(json.load(f))
            if config["version"] != 3:
                raise ValueError("Expected a version 3 camera/lighting profile")
        script["cinematic"] = config
    W, H = map(int, res.lower().split("x"))
    d = Director(script, W, H, fps)
    dur = end if end is not None else script["duration"]
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    n = int(round(dur * fps))
    dt = 1.0 / fps
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    proc = None
    if not stills:
        proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                                 "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                                 "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                                stdin=subprocess.PIPE)
    want = sorted(float(x) for x in stills.split(",")) if stills else []
    t0 = time.time()
    for i in range(n):
        d.frame(ctx, dt)
        tt = (i + 1) * dt
        if tt < start:
            continue
        if proc:
            surf.flush()
            proc.stdin.write(bytes(surf.get_data()))
        while want and tt >= want[0]:
            p = out.replace(".mp4", "") + f"_{want[0]:05.1f}s.png"
            surf.write_to_png(p)
            print("still", p)
            want.pop(0)
        if stills and not want:
            break
        if i % (fps * 5) == 0:
            el = time.time() - t0
            print(f"  {tt:6.1f}s / {dur}s   {el / (i + 1) * 1000:5.0f} ms/khung   lính còn sống: "
                  f"{sum(1 for u in d.world.units if u.alive)}", flush=True)
    if proc:
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("ffmpeg failed to encode the video")
        with open(out.replace(".mp4", "") + "_events.json", "w", encoding="utf-8") as f:
            json.dump(d.log, f)
        print("xong:", out, f"({time.time() - t0:.0f}s)")


def main():
    ap = argparse.ArgumentParser(description="Render kịch bản trận đánh 2D")
    ap.add_argument("script")
    ap.add_argument("--out", default=None)
    ap.add_argument("--res", default="1280x720")
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--stills", default=None, help="danh sách giây để xuất PNG, vd 3,10,20")
    ap.add_argument("--end", type=float, default=None)
    ap.add_argument("--cinematic-v3", nargs="?", const="auto", metavar="PROFILE",
                    help="V3: tự dựng theo events hoặc dùng tệp cấu hình riêng")
    a = ap.parse_args()
    out = a.out or os.path.join(ROOT, "out", os.path.splitext(os.path.basename(a.script))[0] + ".mp4")
    render(a.script, out, a.res, a.fps, a.stills, end=a.end, cinematic_v3=a.cinematic_v3)


if __name__ == "__main__":
    main()
