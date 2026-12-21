# -*- coding: utf-8 -*-
"""Cache sprite: mỗi (loại, kit, động tác, khung, cỡ, hướng, sương) vẽ một lần rồi dán lại.
Con vật/phương tiện dùng tài sản engine/assets nếu có, không thì vẽ bằng rig."""
import json, math, os
import cairo
from .rig import draw_human, draw_elephant, draw_horse, draw_boat
from . import assets
from .film_cast import mount_scale

FRAMES = {"idle": 4, "walk": 8, "run": 8, "attack": 8, "die": 8, "dead": 1, "row": 8, "carry": 8}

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
_ANIM_OK = ("idle", "walk", "run", "attack", "die", "dead")

_TYPES = None


def _types():
    """engine_type -> [(ID, chuỗi phe)] dựng một lần từ data/animals.json."""
    global _TYPES
    if _TYPES is None:
        _TYPES = {}
        try:
            p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "animals.json")
            with open(p, encoding="utf-8") as f:
                for k, v in json.load(f).items():
                    _TYPES.setdefault(v.get("engine_type"), []).append((k, (v.get("phe") or "").lower()))
        except Exception as e:
            print("CẢNH BÁO: không đọc được data/animals.json:", e)
    return _TYPES


def _union(a, b):
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))


class SpriteCache:
    def __init__(self, kits, max_items=6000):
        self.kits = kits
        self.cache = {}
        self.max_items = max_items
        self.pick = {}
        self.shader = None

    @staticmethod
    def body_of(unit):
        if unit in ("elephant", "elephant_white"):
            return "elephant"
        if unit.startswith("cav_") or unit == "general_horse":
            return "horse"
        if unit.startswith("boat_"):
            return unit
        return "human"

    def _asset_for(self, unit, kit_id, kit):
        """(kind, module) của tài sản thay cho thân ngựa/voi/thuyền, hoặc None."""
        key = (unit, kit_id)
        if key in self.pick:
            return self.pick[key]
        body = self.body_of(unit)
        if body == "horse":
            fam = ["horse_mongol"] if kit.get("mu") == "mongol_fur" else ["horse_war", "horse_small", "horse_armored", "horse_mongol"]
        elif body == "elephant":
            fam = ["elephant_white"] if unit == "elephant_white" else ["elephant_war", "elephant_general"]
        elif body.startswith("boat_"):
            fam = [unit]
        else:
            fam = []
        text = " ".join(str(v) for v in kit.values()).lower()
        best, bs = None, -1
        for et in fam:
            for iid, phe in _types().get(et, []):
                kind = "props" if body.startswith("boat_") else "animals"
                try:
                    mod = assets.load(kind, iid)
                except Exception as e:
                    print(f"CẢNH BÁO: tài sản {iid} lỗi:", e); mod = None
                if mod is None:
                    continue
                sc = sum(1 for tok in phe.replace(";", ",").split(",") if tok.strip() and tok.strip() in text)
                if sc > bs:
                    best, bs = (kind, mod), sc
        self.pick[key] = best
        return best

    def _bbox(self, unit, body, asset, char):
        bb = BBOX[body]
        if char is not None:
            m = getattr(char, "META", {})
            if m.get("bbox"):
                return tuple(m["bbox"])
            h = float(m.get("height", 1.0) or 1.0)
            bb = (bb[0] * h, bb[1] * h, bb[2] * h, bb[3])
            # Mọi nhân vật đều chừa chỗ một người cưỡi ngựa: 58 tài sản tướng cưỡi ngựa không khai "mounted",
            # khung người đứng (cao 3,15 m) cắt mất đầu người trên lưng ngựa trong cận cảnh (máy 3, máy 5 báo 21/12).
            bb = _union(bb, _union(BBOX["horse"], BBOX["elephant"]))
            return bb
        if asset is not None:
            m = getattr(asset[1], "META", {})
            if asset[0] == "animals":
                hu = float(m.get("height_m", 2.0) or 2.0) / UNIT_H * 100
                bb = _union(bb, (-0.9 * hu - 40, -1.25 * hu - 110, 0.9 * hu + 60, 25))
            else:
                L = float(m.get("length_m", 10) or 10) / UNIT_H * 100
                bb = _union(bb, (-0.65 * L, -max(270, 0.55 * L), 0.65 * L + 40, 120))
        return bb

    def get(self, unit, kit_id, anim, ph, px_per_m, flip, fog=0, extra=0, uid=None):
        nf = FRAMES.get(anim, 8)
        fi = int(ph * nf) % nf
        q = round(math.log(max(px_per_m, 0.5)) / math.log(1.06))
        look = (int(uid) % 6) + 1 if (uid is not None and unit == "civilian") else 0
        key = (unit, kit_id, anim, fi, q, flip, fog, extra, look)
        hit = self.cache.get(key)
        if hit is not None:
            return hit
        if len(self.cache) > self.max_items:
            self.cache.clear()
        pxm = 1.06 ** q
        k = pxm * UNIT_H / 100.0
        body = self.body_of(unit)
        kit = self.kits[kit_id]
        char = assets.load("characters", unit) if unit.startswith("NV") else None
        asset = self._asset_for(unit, kit_id, kit) if char is None and body != "human" else None
        x0, y0, x1, y1 = self._bbox(unit, body, asset, char)
        w, h = int((x1 - x0) * k) + 4, int((y1 - y0) * k) + 4
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, max(2, w), max(2, h))
        ctx = cairo.Context(surf)
        ctx.set_antialias(cairo.ANTIALIAS_GOOD)
        if flip:
            ctx.translate(w, 0); ctx.scale(-1, 1)
        ctx.translate(2 - x0 * k, 2 - y0 * k)
        ctx.scale(k, k)
        phq = (fi + 0.5) / nf
        a_anim = anim if anim in _ANIM_OK else "walk"
        drawn = False
        if char is not None:
            mk = mount_scale(char, kit)
            if mk < 1.0:
                # tướng cưỡi ngựa (tài sản nhân vật): thu về cỡ thật bên lính đứng, gốc chân giữ nguyên (mount-2)
                ctx.scale(mk, mk)
            char.draw(ctx, kit, anim, phq, view="full")
            drawn = True
        elif asset is not None:
            try:
                ctx.save()
                self._draw_asset(ctx, asset, unit, body, kit, anim, a_anim, phq)
                ctx.restore()
                drawn = True
            except Exception as e:
                ctx.restore()
                print(f"CẢNH BÁO: tài sản cho {unit} lỗi ({e}); dùng rig")
                self.pick[(unit, kit_id)] = None
                ctx.save(); ctx.set_operator(cairo.OPERATOR_CLEAR); ctx.paint(); ctx.restore()
        if not drawn:
            if body == "human":
                general = unit == "general"
                draw_human(ctx, kit, unit, anim, phq, 1.15 if general else 1.0, cape=general, beard=general, look=look)
            elif body == "elephant":
                draw_elephant(ctx, kit, anim, phq, white=(unit == "elephant_white"))
            elif body == "horse":
                draw_horse(ctx, kit, anim, phq, self._rider_unit(unit), mongol=(kit.get("mu") == "mongol_fur"),
                           general=(unit == "general_horse"))
            else:
                draw_boat(ctx, kit, unit, phq, crew=8 if unit != "boat_tower" else 10)
        if fog:
            ctx.identity_matrix()
            ctx.set_operator(cairo.OPERATOR_ATOP)
            ctx.set_source_rgba(0.78, 0.80, 0.82, 0.18 * fog)
            ctx.paint()
        ox, oy = 2 - x0 * k, 2 - y0 * k
        if flip:
            ox = w - ox
        if self.shader:
            self.shader(surf, body, oy)
        item = (surf, ox, oy)
        self.cache[key] = item
        return item

    @staticmethod
    def _rider_unit(unit):
        return {"cav_spear": "spear", "cav_archer": "archer", "cav_saber": "sword_shield",
                "general_horse": "general"}.get(unit, "spear")

    def _draw_asset(self, ctx, asset, unit, body, kit, anim, a_anim, phq):
        kind, mod = asset
        ratk = "attack" if anim == "attack" else "idle"
        if body == "horse":
            ru, gen = self._rider_unit(unit), unit == "general_horse"

            def rider(c):
                c.save(); c.translate(0, 28)       # hông người ngồi (rig) nằm ở y=-28 -> đặt đúng chỗ ngồi
                draw_human(c, kit, ru, ratk, phq, 1.0, cape=gen, beard=gen, seated=True)
                c.restore()
            mod.draw(ctx, kit, a_anim, phq, rider=rider)
        elif body == "elephant":
            def rider(c):
                for i in range(2):
                    c.save(); c.translate(-20 + i * 40, 0); c.scale(0.9, 0.9)
                    draw_human(c, kit, "spear" if i else "archer", ratk, (phq + i * 0.3) % 1, 1.0)
                    c.restore()
            mod.draw(ctx, kit, a_anim, phq, rider=rider)
        else:
            L = float(getattr(mod, "META", {}).get("length_m", 10) or 10) / UNIT_H * 100
            crew = 10 if unit == "boat_tower" else (3 if unit == "boat_dugout" else 8)
            for i in range(crew):              # thủy thủ sau mạn, thân thuyền che nửa dưới
                x = -L * 0.36 + i * (L * 0.72 / max(1, crew - 1))
                ctx.save(); ctx.translate(x, -40)
                draw_human(ctx, kit, "rower", "row", (phq + i * 0.08) % 1, 0.8)
                ctx.restore()
            mod.draw(ctx, kit, "row" if anim == "row" else a_anim, phq, state="normal")
