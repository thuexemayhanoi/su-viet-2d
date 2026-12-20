# -*- coding: utf-8 -*-
"""Bọc Background cũ: nếu có engine/assets/settings/<BC>.py thì dùng nó vẽ sky/far/mid (trên chân trời) và near."""
import time
import cairo
from . import assets

_WARNED = set()


def _warn(msg):
    if msg not in _WARNED:
        _WARNED.add(msg)
        print("CẢNH BÁO:", msg, flush=True)


class SettingBackground:
    def __init__(self, base, setting_id, tod, align_horizon=False):
        self._base, self.sid, self.tod_name = base, setting_id, tod
        self.mod = None
        self.align_horizon = align_horizon
        try:
            self.mod = assets.load("settings", setting_id) if setting_id else None
        except Exception as e:
            _warn(f"bối cảnh {setting_id} lỗi khi nạp ({e}); dùng nền cũ")
        layers = getattr(self.mod, "META", {}).get("layers", ["sky", "far", "mid", "near"]) if self.mod else []
        self.layers = set(layers)
        self.cache, self.slow = {}, set()

    def __getattr__(self, k):
        return getattr(self._base, k)

    def _layer(self, layer, W, H, t, cam_x):
        if layer == "sky":
            key = ("sky", W, H, self.tod_name)
        elif layer in self.slow:
            key = (layer, W, H, self.tod_name, round(cam_x * 2) / 2)
        else:
            key = None
        if key is not None and key in self.cache:
            return self.cache[key]
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(surf)
        t0 = time.time()
        options = {"cinematic": True} if self.align_horizon and getattr(self.mod, "META", {}).get("cinematic_style") else {}
        self.mod.draw(c, W, H, 0.0 if layer == "sky" else t, cam_x, layer, self.tod_name, **options)
        if layer != "sky" and time.time() - t0 > 0.012 and layer not in self.slow:
            self.slow.add(layer)
            key = (layer, W, H, self.tod_name, round(cam_x * 2) / 2)
        if key is not None:
            if len(self.cache) > 64:
                self.cache.clear()
            self.cache[key] = surf
        return surf

    def draw_sky(self, ctx, cam, t, smoke=0.0):
        if self.mod is not None:
            try:
                W, H = cam.W, cam.H
                surfs = [self._layer(l, W, H, t, cam.x) for l in ("sky", "far", "mid") if l in self.layers]
                ctx.save()
                ctx.rectangle(0, 0, W, max(0, cam.horizon) + 2); ctx.clip()
                if self.align_horizon:
                    # Backfill and map only layers whose horizon is documented.
                    self._base.draw_sky(ctx, cam, t, smoke)
                    hz = getattr(self.mod, "META", {}).get("horizon_ratio")
                    if hz and cam.horizon > 1:
                        ctx.scale(1, cam.horizon / (H * hz))
                for s in surfs:
                    ctx.set_source_surface(s, 0, 0); ctx.paint()
                if smoke > 0:
                    ctx.set_source_rgba(0.35, 0.34, 0.33, 0.35 * smoke); ctx.paint()
                ctx.restore()
                return
            except Exception as e:
                _warn(f"bối cảnh {self.sid} lỗi khi vẽ ({e}); dùng nền cũ")
                self.mod = None
        self._base.draw_sky(ctx, cam, t, smoke)

    def draw_near(self, ctx, cam, t):
        if self.mod is None or "near" not in self.layers:
            return
        try:
            ctx.set_source_surface(self._layer("near", cam.W, cam.H, t, cam.x), 0, 0); ctx.paint()
        except Exception as e:
            _warn(f"lớp near của {self.sid} lỗi ({e}); bỏ qua")
            self.layers.discard("near")

    def draw_backdrop(self,ctx,cam,t,smoke,depth):
        """Fit the painted ground line to the far plane, even in a high shot."""
        if not self.mod:
            self.draw_sky(ctx,cam,t,smoke)
            return
        ratio = {'BC01':.68,'BC08':.66,'BC10':.55,'BC45':.51,'BC70':.695,'BC71':.75}
        hz = ratio.get(self.sid,getattr(self.mod,'META',{}).get('horizon_ratio',.61))
        width,height = cam.W,cam.H
        # Offset from the first camera pose rather than absolute coordinates.
        # BC71 and other fortifications are finite, unlike the tiled landscape.
        if not hasattr(self,'origin'):
            self.origin = cam.x
        offset = (cam.x-self.origin)*.45
        ctx.save()
        try:
            ctx.rectangle(0,0,width,depth+1)
            ctx.clip()
            ctx.scale(1,depth/max(1,height*hz))
            for layer in ('sky','far','mid'):
                if layer in self.layers:
                    surf = self._layer(layer,width,height,t,offset)
                    ctx.set_source_surface(surf,0,0)
                    ctx.paint()
            if smoke:
                ctx.set_source_rgba(.28,.26,.24,.31*smoke)
                ctx.paint()
        except Exception as exc:
            _warn(f'V3 {self.sid}: {exc}')
            self.mod = None
        finally:
            ctx.restore()
        if not self.mod:
            self.draw_sky(ctx,cam,t,smoke)
