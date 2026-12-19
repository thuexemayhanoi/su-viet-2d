# -*- coding: utf-8 -*-
"""Cache sprite: mỗi (loại, kit, động tác, khung, cỡ, hướng, sương) vẽ một lần rồi dán lại.
Nhờ vậy một khung hình nghìn lính chỉ tốn nghìn lần dán ảnh, không phải vẽ lại vector."""
import math
import cairo
from .rig import draw_human, draw_elephant, draw_horse, draw_boat
from . import assets

FRAMES = {"idle": 4, "walk": 8, "run": 8, "attack": 8, "die": 8, "dead": 1, "row": 8, "carry": 8}

# hộp bao (đơn vị rig) cho từng loại thân
BBOX = {
    "human": (-110, -175, 150, 20),
    "elephant": (-190, -350, 280, 20),
    "horse": (-130, -260, 170, 20),
    "boat_light": (-330, -270, 360, 120),
    "boat_fire": (-250, -270, 300, 120),
    "boat_cannon": (-360, -270, 400, 120),
    "boat_dugout": (-200, -270, 200, 90),
    "boat_thai": (-340, -270, 380, 120),
    "boat_tower": (-560, -440, 640, 60),
    "boat_cargo": (-480, -440, 560, 60),
}
UNIT_H = 1.8  # 100 đơn vị rig = 1,8 m


class SpriteCache:
    def __init__(self, kits, max_items=6000):
        self.kits = kits
        self.cache = {}
        self.max_items = max_items

    @staticmethod
    def body_of(unit):
        if unit in ("elephant", "elephant_white"):
            return "elephant"
        if unit.startswith("cav_") or unit == "general_horse":
            return "horse"
        if unit.startswith("boat_"):
            return unit
        return "human"

    def get(self, unit, kit_id, anim, ph, px_per_m, flip, fog=0, extra=0):
        nf = FRAMES.get(anim, 8)
        fi = int(ph * nf) % nf
        # lượng tử hóa cỡ theo bước 6% để dùng lại cache
        q = round(math.log(max(px_per_m, 0.5)) / math.log(1.06))
        key = (unit, kit_id, anim, fi, q, flip, fog, extra)
        hit = self.cache.get(key)
        if hit is not None:
            return hit
        if len(self.cache) > self.max_items:
            self.cache.clear()
        pxm = 1.06 ** q
        k = pxm * UNIT_H / 100.0                 # pixel trên mỗi đơn vị rig
        body = self.body_of(unit)
        x0, y0, x1, y1 = BBOX[body]
        w, h = int((x1 - x0) * k) + 4, int((y1 - y0) * k) + 4
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, max(2, w), max(2, h))
        ctx = cairo.Context(surf)
        ctx.set_antialias(cairo.ANTIALIAS_GOOD)
        if flip:
            ctx.translate(w, 0); ctx.scale(-1, 1)
        ctx.translate(2 - x0 * k, 2 - y0 * k)
        ctx.scale(k, k)
        kit = self.kits[kit_id]
        phq = (fi + 0.5) / nf
        char = assets.load("characters", unit) if unit.startswith("NV") else None
        if char is not None:            # nhân vật có tên đã dựng riêng (vd unit "NV093" = Trần Hưng Đạo)
            char.draw(ctx, kit, anim, phq, view="full")
        elif body == "human":
            general = unit == "general"
            draw_human(ctx, kit, unit, anim, phq, 1.15 if general else 1.0, cape=general, beard=general)
        elif body == "elephant":
            draw_elephant(ctx, kit, anim, phq, white=(unit == "elephant_white"))
        elif body == "horse":
            rider = {"cav_spear": "spear", "cav_archer": "archer", "cav_saber": "sword_shield",
                     "general_horse": "general"}.get(unit, "spear")
            draw_horse(ctx, kit, anim, phq, rider, mongol=(kit.get("mu") == "mongol_fur"), general=(unit == "general_horse"))
        else:
            draw_boat(ctx, kit, unit, phq, crew=8 if unit != "boat_tower" else 10)
        if fog:
            # phủ màu sương cho lính ở xa (phối cảnh không khí)
            ctx.identity_matrix()
            ctx.set_operator(cairo.OPERATOR_ATOP)
            ctx.set_source_rgba(0.78, 0.80, 0.82, 0.18 * fog)
            ctx.paint()
        ox, oy = 2 - x0 * k, 2 - y0 * k
        if flip:
            ox = w - ox
        item = (surf, ox, oy)
        self.cache[key] = item
        return item
