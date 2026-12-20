# -*- coding: utf-8 -*-
"""Mô phỏng chiến trường: đơn vị, đội hình, cận chiến, bắn tên/súng, thuyền, cọc, thủy triều, hiệu ứng.
Mọi thứ dùng RNG có seed nên render lại luôn ra đúng cùng một trận."""
import math
from .core import Rng, clamp

WALK, RUN = 1.5, 4.2
SPEC = {   # loại -> (máu, tầm đánh m, tốc độ nhân, bán kính chiếm chỗ)
    "spear": (1, 1.6, 1.0, 0.45), "sword_shield": (1, 1.2, 1.0, 0.45), "halberd": (1, 1.7, 0.95, 0.45),
    "archer": (1, 45.0, 1.0, 0.45), "crossbow": (1, 50.0, 0.95, 0.45), "musket": (1, 55.0, 0.95, 0.45),
    "firelance": (1, 4.0, 1.0, 0.45), "straw_shield": (3, 1.2, 0.8, 0.9), "flag": (1, 1.0, 1.0, 0.45),
    "general": (3, 2.0, 1.0, 0.5), "civilian": (1, 0.0, 1.0, 0.45),
    "cav_spear": (2, 2.2, 2.2, 1.2), "cav_archer": (2, 40.0, 2.2, 1.2), "cav_saber": (2, 1.8, 2.2, 1.2),
    "general_horse": (4, 2.2, 2.0, 1.2), "elephant": (10, 3.2, 1.1, 2.4), "elephant_white": (12, 3.2, 1.1, 2.4),
}
RANGED = {"archer", "crossbow", "musket", "cav_archer"}
BOAT = {"boat_light": (8, 12.0, 4.0), "boat_fire": (3, 9.0, 3.2), "boat_cannon": (12, 14.0, 4.6),
        "boat_dugout": (3, 6.0, 1.8), "boat_thai": (8, 13.0, 4.2), "boat_tower": (30, 22.0, 7.0), "boat_cargo": (14, 19.0, 6.0)}
#           loại -> (máu, chiều dài m, độ rộng chiếm chỗ m)


class Unit:
    __slots__ = ("id", "team", "kit", "kind", "x", "z", "y", "face", "state", "anim", "ph", "hp", "rng",
                 "range", "speed", "rad", "group", "slot", "target", "cool", "die_t", "retarget", "boat",
                 "stuck", "tilt", "sink", "burn", "length", "visible", "moving")

    def __init__(self, uid, team, kit, kind, x, z, face, group, slot):
        self.id, self.team, self.kit, self.kind = uid, team, kit, kind
        self.x, self.z, self.y = x, z, 0.0
        self.face = face
        self.state, self.anim, self.ph = "idle", "idle", (uid * 0.137) % 1.0
        self.boat = kind.startswith("boat_")
        if self.boat:
            hp, L, w = BOAT.get(kind, BOAT["boat_light"])
            self.hp, self.range, self.speed, self.rad, self.length = hp, 30.0, 1.0, w, L
        else:
            hp, rng_, sp, rad = SPEC.get(kind, SPEC["spear"])
            self.hp, self.range, self.speed, self.rad, self.length = hp, rng_, sp, rad, 0.0
        self.group, self.slot = group, slot
        self.target = None
        self.cool = 0.0
        self.die_t = None
        self.retarget = (uid % 17) * 0.03
        self.stuck = False
        self.tilt = self.sink = self.burn = 0.0
        self.visible = True
        self.moving = False

    @property
    def alive(self):
        return self.state not in ("dying", "dead")


class Group:
    def __init__(self, spec):
        self.id = spec["id"]
        self.team = spec["team"]
        self.kit = spec["kit"]
        self.kind = spec["unit"]
        self.units = []
        self.order = {"type": "hold"}
        self.cx = self.cz = 0.0
        self.face = spec.get("facing", 1)
        self.visible_from = spec.get("appear", 0.0)


class World:
    def __init__(self, script, bg, seed=1):
        self.s = script
        self.bg = bg
        self.rng = Rng(seed)
        self.units, self.groups = [], {}
        self.effects = []      # dict hiệu ứng
        self.props = []        # vật cố định: tường, lều, cờ
        self.stakes = []
        self.tide = 1.0
        self.t = 0.0
        uid = 0
        for g in script.get("groups", []):
            grp = Group(g)
            x0, x1, z0, z1 = g["area"]
            n = g["count"]
            rows = max(1, g.get("rows", int(round(math.sqrt(n * (z1 - z0) / max(0.1, x1 - x0)))) or 1))
            cols = max(1, math.ceil(n / rows))
            for i in range(n):
                r, c = divmod(i, cols)
                fx = (c + 0.5) / cols
                fz = (r + 0.5) / rows
                jit = g.get("jitter", 0.35)
                x = x0 + fx * (x1 - x0) + self.rng.uniform(-jit, jit)
                z = z0 + fz * (z1 - z0) + self.rng.uniform(-jit, jit)
                u = Unit(uid, grp.team, grp.kit, grp.kind, x, z, grp.face, grp, (x, z))
                uid += 1
                grp.units.append(u)
                self.units.append(u)
            grp.cx = (x0 + x1) / 2
            grp.cz = (z0 + z1) / 2
            self.groups[grp.id] = grp
        st = script.get("stakes")
        if st:
            for _ in range(st["count"]):
                self.stakes.append((self.rng.uniform(*st["x"]), self.rng.uniform(*st["z"]), self.rng.random()))
            self.stake_top = st.get("top", -0.35)
        for p in script.get("props", []):
            if p["type"] == "palisade":
                # tách tường thành từng cọc để sắp xếp đúng chiều sâu
                (ax, az), (bx, bz) = p["a"], p["b"]
                L = math.hypot(bx - ax, bz - az)
                n = max(2, int(L / p.get("step", 0.6)))
                br = p.get("breach")
                for i in range(n + 1):
                    f = i / n
                    post = dict(type="post", x=ax + (bx - ax) * f, z=az + (bz - az) * f, h=p.get("h", 2.8) + (i % 3) * 0.15)
                    if br and br[1] <= f <= br[2]:
                        post["gone"] = br[0]
                    self.props.append(post)
            else:
                self.props.append(dict(p))

    # ------------------------------------------------------------ lệnh
    def order(self, gid, o):
        g = self.groups[gid]
        o = dict(o)
        if o["type"] in ("move", "charge", "retreat", "advance") and "to" in o:
            # dời cả khối, giữ nguyên đội hình
            dx, dz = o["to"][0] - g.cx, o["to"][1] - g.cz
            for u in g.units:
                u.slot = (u.slot[0] + dx, u.slot[1] + dz)
            g.cx, g.cz = o["to"]
        g.order = o

    # ------------------------------------------------------------ tiện ích
    def _grid(self):
        grid = {}
        for u in self.units:
            if u.alive and u.visible and not u.boat:
                grid.setdefault((int(u.x // 4), int(u.z // 4)), []).append(u)
        self.grid = grid

    def _nearest_enemy(self, u, radius, prefer=None):
        best, bd = None, radius * radius
        if prefer is not None:
            pool = [v for v in prefer.units if v.alive and v.visible]
            for v in pool:
                d = (v.x - u.x) ** 2 + (v.z - u.z) ** 2
                if d < bd:
                    best, bd = v, d
            return best
        r = int(radius // 4) + 1
        cx, cz = int(u.x // 4), int(u.z // 4)
        for ix in range(cx - r, cx + r + 1):
            for iz in range(cz - r, cz + r + 1):
                for v in self.grid.get((ix, iz), ()):
                    if v.team != u.team:
                        d = (v.x - u.x) ** 2 + (v.z - u.z) ** 2
                        if d < bd:
                            best, bd = v, d
        return best

    def kill(self, v, cause="melee"):
        if not v.alive:
            return
        v.hp -= 1
        if v.hp > 0:
            return
        v.state, v.anim, v.ph, v.die_t = "dying", "die", 0.0, self.t
        if self.bg.water_band(self.tide) and not v.boat:
            band = self.bg.water_band(self.tide)
            if band[0] <= v.z <= band[1]:
                self.effects.append(dict(k="splash", x=v.x, z=v.z, t0=self.t, life=0.8))

    # ------------------------------------------------------------ bắn
    def shoot(self, u, v, kind=None, fire=False):
        kind = kind or ("bullet" if u.kind == "musket" else "arrow")
        d = math.hypot(v.x - u.x, v.z - u.z)
        fl = 0.35 + d / (60.0 if kind == "arrow" else 250.0)
        self.effects.append(dict(k=kind, x0=u.x, z0=u.z, y0=1.4 + u.y, x1=v.x + self.rng.uniform(-0.6, 0.6),
                                 z1=v.z + self.rng.uniform(-0.6, 0.6), t0=self.t, life=fl, fire=fire,
                                 arc=0.0 if kind == "bullet" else d * 0.18))
        if kind == "bullet" or u.kind == "musket":
            self.effects.append(dict(k="smoke", x=u.x + 0.9 * u.face, z=u.z, y=1.4, t0=self.t, life=2.5,
                                     r=self.rng.uniform(0.5, 0.9)))
        return fl

    def volley(self, gid, target_gid, n, fire=False, spread=1.0):
        g, tg = self.groups[gid], self.groups.get(target_gid)
        shooters = [u for u in g.units if u.alive]
        targets = [v for v in (tg.units if tg else []) if v.alive]
        if not shooters or not targets:
            return
        for i in range(n):
            u = shooters[self.rng.randrange(len(shooters))]
            v = targets[self.rng.randrange(len(targets))]
            fl = self.shoot(u, v, "arrow", fire)
            if v.boat:
                if fire and self.rng.random() < 0.25:
                    if (self.s.get('cinematic') or {}).get('version') == 3:
                        self.effects.append(dict(k="pending_fire", uid=v.id, at=self.t+fl))
                    else:
                        v.burn = max(v.burn, 0.3)
                if self.rng.random() < 0.15 * spread:
                    v.hp -= 1
            elif self.rng.random() < 0.18 * spread:
                self.effects.append(dict(k="pending_kill", uid=v.id, at=self.t + fl))

    # ------------------------------------------------------------ bước mô phỏng
    def step(self, dt):
        self.t += dt
        t = self.t
        self._grid()
        rng = self.rng
        wl = self.bg.water_level(self.tide)
        by_id = None
        for u in self.units:
            if not u.visible:
                if t >= u.group.visible_from:
                    u.visible = True
                else:
                    continue
            if u.state == "dying":
                u.ph += dt / 0.7
                if u.ph >= 1.0:
                    u.state, u.anim, u.ph = "dead", "dead", 0.0
                if u.boat:
                    u.sink += dt * 0.35
                continue
            if u.state == "dead":
                if u.boat:
                    u.sink = min(4.0, u.sink + dt * 0.3)
                continue
            if u.boat:
                self._boat(u, dt, wl)
                continue
            o = u.group.order
            ot = o["type"]
            speed = (RUN if o.get("run") or ot == "charge" else WALK) * u.speed * o.get("speed", 1.0)
            u.retarget -= dt
            moving = False
            if ot in ("charge", "attack", "fight"):
                if u.retarget <= 0 or (u.target is not None and not u.target.alive):
                    pref = self.groups.get(o.get("target")) if o.get("target") else None
                    u.target = self._nearest_enemy(u, o.get("seek", 30.0), pref)
                    u.retarget = 0.4 + rng.random() * 0.3
                v = u.target
                if v is not None and v.alive and u.kind not in RANGED:
                    dx, dz = v.x - u.x, v.z - u.z
                    d = math.hypot(dx, dz)
                    reach = u.range + v.rad * 0.5
                    if d > reach:
                        k = min(1.0, speed * dt / max(1e-6, d))
                        u.x += dx * k; u.z += dz * k * 0.6
                        u.face = 1 if dx > 0 else -1
                        moving = True
                    else:
                        u.face = 1 if dx > 0 else -1
                        if u.anim != "attack":
                            u.anim, u.ph = "attack", rng.random() * 0.3
                        u.cool -= dt
                        if u.cool <= 0:
                            u.cool = 0.7 + rng.random() * 0.6
                            p = o.get("power", 0.35) * (2.5 if u.kind.startswith("elephant") else 1.0)
                            if u.kind.startswith("elephant"):
                                for w in list(self.grid.get((int(u.x // 4), int(u.z // 4)), [])):
                                    if w.team != u.team and abs(w.x - u.x) < 3.5 and rng.random() < 0.5:
                                        self.kill(w)
                            elif rng.random() < p:
                                self.kill(v)
                        u.ph = (u.ph + dt * 1.3) % 1.0
                        u.moving = False
                        continue
                elif v is not None and v.alive and u.kind in RANGED:
                    self._ranged(u, v, dt, o)
                    u.anim = "attack"
                    u.ph = (u.ph + dt * 0.9) % 1.0
                    continue
                elif ot == "charge":
                    moving = self._to_slot(u, speed, dt)
            elif ot in ("move", "advance", "retreat"):
                moving = self._to_slot(u, speed, dt)
                if ot == "advance" and u.kind in RANGED:
                    v = self._nearest_enemy(u, u.range)
                    if v is not None and not moving:
                        self._ranged(u, v, dt, o)
                        u.anim = "attack"; u.ph = (u.ph + dt * 0.9) % 1.0
                        continue
            elif ot == "hold":
                moving = self._to_slot(u, WALK * u.speed, dt) if o.get("keep", True) else False
                if not moving and u.kind in RANGED and o.get("shoot", True):
                    v = self._nearest_enemy(u, u.range)
                    if v is not None:
                        self._ranged(u, v, dt, o)
                        u.anim = "attack"; u.ph = (u.ph + dt * 0.9) % 1.0
                        continue
                if not moving and "face" in o:
                    u.face = o["face"]
            elif ot == "flee":
                u.x += -u.face * RUN * 1.1 * dt if o.get("dir") is None else o["dir"] * RUN * 1.1 * dt
                u.face = o.get("dir", -u.face) if o.get("dir") else u.face
                moving = True
            u.moving = moving
            if moving:
                u.anim = "run" if speed > 2.5 else "walk"
                u.ph = (u.ph + dt * speed * 0.55) % 1.0
            else:
                if u.anim != "idle":
                    u.anim = "idle"
                u.ph = (u.ph + dt * 0.5) % 1.0
        # tách những người đứng chồng lên nhau
        if int(t * 24) % 3 == 0:
            for cell in self.grid.values():
                if len(cell) < 2:
                    continue
                for i in range(len(cell) - 1):
                    a, b = cell[i], cell[i + 1]
                    dx, dz = b.x - a.x, b.z - a.z
                    d = math.hypot(dx, dz) + 1e-6
                    m = a.rad + b.rad
                    if d < m:
                        push = (m - d) * 0.3
                        a.x -= dx / d * push; b.x += dx / d * push
                        a.z -= dz / d * push * 0.5; b.z += dz / d * push * 0.5
        # hiệu ứng
        alive = []
        for e in self.effects:
            if e["k"] in ("pending_kill", "pending_fire"):
                if t >= e["at"]:
                    if by_id is None:
                        by_id = {u.id: u for u in self.units}
                    v = by_id.get(e["uid"])
                    if v is not None:
                        if e["k"] == "pending_fire":
                            v.burn = max(v.burn,.3)
                        else:
                            self.kill(v)
                    continue
                alive.append(e)
                continue
            if t - e["t0"] < e["life"]:
                alive.append(e)
        self.effects = alive

    def _to_slot(self, u, speed, dt):
        dx, dz = u.slot[0] - u.x, u.slot[1] - u.z
        d = math.hypot(dx, dz)
        if d < 0.15:
            return False
        k = min(1.0, speed * dt / d)
        u.x += dx * k; u.z += dz * k
        if abs(dx) > 0.05:
            u.face = 1 if dx > 0 else -1
        return True

    def _ranged(self, u, v, dt, o):
        u.face = 1 if v.x > u.x else -1
        u.cool -= dt
        if u.cool <= 0:
            u.cool = (3.0 if u.kind == "musket" else 2.2) + self.rng.random() * 1.5
            fl = self.shoot(u, v, fire=o.get("fire", False))
            if self.rng.random() < o.get("accuracy", 0.12):
                self.effects.append(dict(k="pending_kill", uid=v.id, at=self.t + fl))

    def _boat(self, u, dt, wl):
        o = u.group.order
        ot = o["type"]
        # mắc cọc: triều thấp và có cọc dưới thân thuyền
        safe = u.team in self.s.get("stake_safe_teams", ["A"])
        if self.stakes and not safe and not u.stuck and wl < self.stake_top - 0.4:
            half = u.length * 0.5
            for (sx, sz, r) in self.stakes:
                if abs(sx - u.x) < half and abs(sz - u.z) < u.rad * 0.6:
                    u.stuck = True
                    self.effects.append(dict(k="splash", x=sx, z=sz, t0=self.t, life=1.0))
                    break
        if u.stuck:
            u.tilt = min(16.0, u.tilt + dt * 6.0)
            u.ph = (u.ph + dt * 0.1) % 1.0
            if self.rng.random() < dt * 0.25:
                u.hp -= 1
        else:
            if ot in ("move", "charge", "retreat", "advance", "flee"):
                speed = o.get("speed", 1.0) * (3.0 if o.get("run") or ot in ("charge", "flee") else 2.0)
                if ot == "flee":
                    u.x += o.get("dir", -u.face) * speed * dt
                    u.face = o.get("dir", -u.face)
                else:
                    self._to_slot(u, speed, dt)
                u.ph = (u.ph + dt * 0.8) % 1.0
            else:
                u.ph = (u.ph + dt * 0.25) % 1.0
        if u.burn > 0:
            u.burn = min(1.0, u.burn + dt * 0.08)
            if self.rng.random() < dt * 0.3:
                u.hp -= 1
            if self.rng.random() < dt * (3 + 6 * u.burn):
                self.effects.append(dict(k="flame", x=u.x + self.rng.uniform(-u.length * 0.4, u.length * 0.4),
                                         z=u.z, y=1.5 + self.rng.random() * 3 + u.y, t0=self.t, life=0.9 + self.rng.random() * 0.8,
                                         r=0.5 + u.burn * 1.1))
        if u.hp <= 0 and u.alive:
            u.state, u.anim, u.die_t, u.ph = "dying", "idle", self.t, 0.0
            for i in range(6):
                self.effects.append(dict(k="splash", x=u.x + self.rng.uniform(-u.length / 2, u.length / 2),
                                         z=u.z, t0=self.t + i * 0.3, life=1.2))
        u.y = wl + 0.2 - u.sink
