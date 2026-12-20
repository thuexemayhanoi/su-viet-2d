# -*- coding: utf-8 -*-
"""Optional CPU-only camera cuts and 2.5D lighting. No changes to world simulation.

Camera shots have [x, z, zoom, height, anchor] start/end poses. A shot's
right edge belongs to the next shot; interpolate only inside each shot.
Lighting is painted before HUD, and masks the existing sprite alpha.
"""
import math
from bisect import bisect_right
import cairo
from .core import clamp, lerp, smooth

# color, screen direction of sun, shadow reach, brightness
LIGHT = {
    'dawn': ((1.0, .72, .43), -1, 1.55, .92),
    'morning': ((1.0, .88, .65), -1, 1.05, 1.0),
    'noon': ((1.0, .96, .84), -1, .45, 1.0),
    'dusk': ((1.0, .63, .35), 1, 1.6, .85),
    'night': ((.60, .76, 1.0), 1, .45, .45),
    'smoke': ((.87, .78, .63), -1, .70, .65),
}

class ShotTrack:
    def __init__(self, shots, duration):
        self.shots = list(shots)
        self.starts = []
        end = 0.0
        for s in self.shots:
            a, b = float(s['start']), float(s['end'])
            if not math.isfinite(a) or not math.isfinite(b) or abs(a-end) > 1e-6 or b <= a:
                raise ValueError('Camera shots must be contiguous, ordered, positive-length intervals')
            for k in ('from', 'to'):
                v = s[k]
                if (len(v) != 5 or not all(math.isfinite(n) for n in v) or
                    not (-15 <= v[1] <= 200 and .15 <= v[2] <= 4 and 2 <= v[3] <= 45 and .30 <= v[4] <= .85)):
                    raise ValueError(f'Invalid camera pose: {v}')
                horizon = v[4] - v[3] * .74 * v[2] / (v[1]+20)
                if not .02 <= horizon <= .75:
                    raise ValueError(f'Camera horizon outside safe area: {v}')
            self.starts.append(a)
            end = b
        if not self.shots or abs(end-duration) > 1e-6:
            raise ValueError('Camera shots must cover the whole scene')

    def at(self, t):
        i = max(0, min(len(self.shots)-1, bisect_right(self.starts, t)-1))
        s = self.shots[i]
        u = clamp((t-s['start'])/(s['end']-s['start']),0.0,1.0)
        ease = smooth(u) if s.get('ease','smooth') == 'smooth' else u
        pose = [lerp(a,b,ease) for a,b in zip(s['from'],s['to'])]
        return pose, s


class CinematicLight:
    def __init__(self, config, tod):
        self.tod = tod
        self.color, self.side, self.reach, self.day = LIGHT.get(tod, LIGHT['morning'])
        self.strength = clamp(float(config.get('strength', 1.0)),0,1.5)
        self.vignette = clamp(float(config.get('vignette',.18)),0,.35)
        self.water_glints = bool(config.get('water_glints', True))
        self.shadow = bool(config.get('shadows', True))
        self._vig = {}

    def background(self, ctx, cam, bg, tide, t):
        if not self.water_glints or self.day < .5 or not self.strength:
            return
        band = bg.water_band(tide)
        if not band:
            return
        # Soft directional reflection plus moving broken glints, clipped to water.
        zn, zf = band
        W, H = cam.W, cam.H
        yf = max(0, cam.ground_y(zf))
        yn = min(H, cam.ground_y(zn))
        if yn <= yf:
            return
        cx = W*(.22 if self.side < 0 else .78)
        ctx.save(); ctx.rectangle(0,yf,W,yn-yf); ctx.clip()
        rg = cairo.RadialGradient(cx,yf,0,cx,(yf+yn)*.5,max(W*.40,H*.30))
        rg.add_color_stop_rgba(0,*self.color,.27*self.strength)
        rg.add_color_stop_rgba(.44,*self.color,.10*self.strength)
        rg.add_color_stop_rgba(1,*self.color,0)
        ctx.set_source(rg); ctx.paint()
        for j in range(24):
            u = (j+.5)/24
            y = yf+(yn-yf)*u
            x = cx+math.sin(j*2.31+t*.9)*(9+W*.07*u)
            width=(7+W*.04*u)*(.6+.4*math.sin(j*1.4+t*1.15)**2)
            ctx.set_line_width(.7+1.7*u)
            ctx.set_source_rgba(*self.color,.13*self.strength*(.5+.5*u))
            ctx.move_to(x-width,y);ctx.line_to(x+width,y);ctx.stroke()
        ctx.restore()

    def ground_shadow(self, ctx, cam, u, water_level):
        if not self.shadow or not self.strength or not u.visible:
            return
        x, y, s = cam.project(u.x, water_level if u.boat else 0, u.z)
        if x < -s*30 or x > cam.W+s*30 or y < cam.horizon or y > cam.H+s*4:
            return
        # Soft footprint on ground/water, then long cast shadow opposite sun.
        is_horse=u.kind.startswith('cav_') or u.kind=='general_horse'
        is_elephant=u.kind.startswith('elephant')
        rx=s*(u.length*.46 if u.boat else (1.55 if is_horse else 2.1 if is_elephant else .36))
        ry=max(1.1,s*(.34 if u.boat else .18 if not (is_horse or is_elephant) else .34))
        alpha=(.22 if u.boat else .36)*self.strength*self.day
        self._ellipse(ctx,x,y+ry*.2,rx,ry,alpha)
        if u.boat or u.state=='dead' or s<2:
            return
        h=3.0 if is_horse else 4.0 if is_elephant else 1.7
        length=s*h*self.reach
        dx=-self.side*length
        ctx.save()
        ctx.move_to(x-rx*.65,y-ry*.3);ctx.line_to(x+rx*.65,y+ry*.35)
        ctx.line_to(x+dx+rx*.25,y+length*.18);ctx.line_to(x+dx-rx*.25,y+length*.18)
        ctx.close_path()
        g=cairo.LinearGradient(x,y,x+dx,y+length*.18)
        g.add_color_stop_rgba(0,.025,.047,.075,alpha*.66)
        g.add_color_stop_rgba(1,.025,.047,.075,0)
        ctx.set_source(g);ctx.fill();ctx.restore()

    @staticmethod
    def _ellipse(ctx,x,y,rx,ry,alpha):
        if rx<=0 or ry<=0:return
        ctx.save();ctx.translate(x,y);ctx.scale(rx,ry)
        g=cairo.RadialGradient(0,0,0,0,0,1)
        g.add_color_stop_rgba(0,.025,.045,.06,alpha)
        g.add_color_stop_rgba(.55,.025,.045,.06,alpha*.7)
        g.add_color_stop_rgba(1,.025,.045,.06,0)
        ctx.arc(0,0,1,0,math.tau);ctx.set_source(g);ctx.fill();ctx.restore()

    def sprite(self, ctx, surf, x, y, burn=0):
        ctx.set_source_surface(surf,x,y);ctx.paint()
        if not self.strength:return
        # Light/shade only pixels of the original art (preserve silhouettes).
        w,h=surf.get_width(),surf.get_height()
        if w<8 or h<8:return
        sx=x if self.side<0 else x+w
        ex=x+w if self.side<0 else x
        g=cairo.LinearGradient(sx,y,ex,y+h*.48)
        g.add_color_stop_rgba(0,*self.color,.24*self.day*self.strength)
        g.add_color_stop_rgba(.38,*self.color,.055*self.day*self.strength)
        g.add_color_stop_rgba(.65,.06,.10,.16,.045*self.strength)
        g.add_color_stop_rgba(1,.035,.065,.11,.30*self.strength)
        ctx.set_source(g);ctx.mask_surface(surf,x,y)
        if burn>.1:
            a=clamp(burn,.0,1.0)*.23*self.strength
            fire=cairo.LinearGradient(x,y+h,x,y)
            fire.add_color_stop_rgba(0,1,.31,.06,a)
            fire.add_color_stop_rgba(1,1,.31,.06,0)
            ctx.set_source(fire);ctx.mask_surface(surf,x,y)

    def finish(self, ctx, cam, world, t, smoke):
        W,H=cam.W,cam.H
        ctx.save()
        # Local fire spill, follows burning vessels, not full-frame orange filter.
        active=sorted((u for u in world.units if u.visible and u.burn>.1 and u.boat),key=lambda u:u.burn,reverse=True)[:10]
        for u in active:
            x,y,s=cam.project(u.x,u.y+1.0,u.z)
            r=max(10,min(W*.23,s*u.length*.44))
            if not (-r<x<W+r and -r<y<H+r):continue
            a=.16*min(1.,u.burn+.25)*self.strength*(.84+.16*math.sin(t*9+u.id))
            g=cairo.RadialGradient(x,y,0,x,y,r)
            g.add_color_stop_rgba(0,1,.52,.15,a)
            g.add_color_stop_rgba(.5,1,.34,.06,a*.38)
            g.add_color_stop_rgba(1,1,.30,.05,0)
            ctx.rectangle(x-r,y-r,2*r,2*r);ctx.set_source(g);ctx.fill()
        if self.strength:
            # High-key warm source on one side and cool shadow opposite, low opacity.
            x0=0 if self.side<0 else W;x1=W-x0
            g=cairo.LinearGradient(x0,0,x1,H*.8)
            g.add_color_stop_rgba(0,*self.color,.105*self.day*self.strength)
            g.add_color_stop_rgba(.42,*self.color,.012*self.strength)
            g.add_color_stop_rgba(.72,.06,.11,.18,.025*self.strength)
            g.add_color_stop_rgba(1,.04,.07,.13,.14*self.strength)
            ctx.set_source(g);ctx.paint()
            # Depth haze around horizon. Leaves the near field crisp.
            hz=clamp(cam.horizon,0,H)
            fog=cairo.LinearGradient(0,max(0,hz-H*.07),0,min(H,hz+H*.22))
            fog.add_color_stop_rgba(0,.82,.84,.80,0)
            fog.add_color_stop_rgba(.27,.78,.81,.79,.08*self.strength+(smoke or 0)*.055)
            fog.add_color_stop_rgba(1,.78,.81,.79,0)
            ctx.set_source(fog);ctx.rectangle(0,max(0,hz-H*.07),W,H*.29);ctx.fill()
        if self.vignette:
            # Soft edge falloff before text overlays.
            key=(W,H)
            if key not in self._vig:
                v=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H);vc=cairo.Context(v)
                vc.translate(W*.5,H*.48);vc.scale(W*.62,H*.72)
                g=cairo.RadialGradient(0,0,.30,0,0,1.17)
                g.add_color_stop_rgba(0,.015,.025,.05,0)
                g.add_color_stop_rgba(.62,.015,.025,.05,.025)
                g.add_color_stop_rgba(1,.015,.025,.05,self.vignette)
                vc.set_source(g);vc.paint();self._vig[key]=v
            ctx.set_source_surface(self._vig[key],0,0);ctx.paint()
        ctx.restore()
