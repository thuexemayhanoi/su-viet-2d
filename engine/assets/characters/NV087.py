# -*- coding: utf-8 -*-
"""NV087 – Trần Thái Tông (1257–1258): long bào đỏ khoác ngoài giáp, trẻ, cương nghị, cầm kiếm.
Nguồn sáng chính: trên-phải phía trước; mặt tối đổ về sau-trái, bóng đổ dưới chân."""
import math
import cairo
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

TAU = math.tau
META = {"id": "NV087", "ten": "Trần Thái Tông", "height": 1.0}
GOLD = (0.93, 0.72, 0.18)
HAIR = (0.07, 0.05, 0.04)
LIP = (0.62, 0.30, 0.25)
RIM = (1.0, 0.88, 0.62)
LIGHT = (0.6, -0.8)


def _rgb(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _limb(ctx, p, q, w, col):
    _seg(ctx, p, q, w, col)
    ox, oy = -LIGHT[0] * w * 0.26, -LIGHT[1] * w * 0.26
    ctx.set_line_cap(1); ctx.set_line_width(w * 0.42); _rgb(ctx, shade(col, 0.66), 0.9)
    ctx.move_to(p[0] + ox, p[1] + oy); ctx.line_to(q[0] + ox, q[1] + oy); ctx.stroke()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _shaded_poly(ctx, pts, col, lw=2.0, dark=0.66):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    g = cairo.LinearGradient(min(xs), max(ys), max(xs), min(ys))
    g.add_color_stop_rgb(0, *shade(col, dark)); g.add_color_stop_rgb(0.55, *col)
    g.add_color_stop_rgb(1, *mix(col, (1, 0.95, 0.85), 0.2))
    _path(ctx, pts); ctx.set_source(g); ctx.fill_preserve()
    ctx.set_line_width(lw); _rgb(ctx, OUTLINE); ctx.stroke()


def _rim(ctx, p, q, w=1.4):
    ctx.set_line_cap(1); ctx.set_line_width(w); _rgb(ctx, RIM, 0.75)
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _ground_shadow(ctx, w=34, dead=False):
    ctx.save(); ctx.translate(-30 if dead else -10, 0); ctx.scale(1.0, 0.16)
    r = w * (2.0 if dead else 1.0)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, r)
    g.add_color_stop_rgba(0, 0.05, 0.03, 0.02, 0.5); g.add_color_stop_rgba(1, 0.05, 0.03, 0.02, 0)
    ctx.arc(0, 0, r, 0, TAU); ctx.set_source(g); ctx.fill(); ctx.restore()


# ---------------------------------------------------------------- mặt
# (độ mở mắt, mi trên hạ)
EYE = {"neutral": (1.0, 0.0), "angry": (0.75, 0.35), "determined": (0.85, 0.2), "sad": (0.75, -0.2),
       "shout": (1.1, 0.3), "smile": (0.5, 0.0), "fear": (1.45, -0.1)}
# (độ nghiêng trong, nâng) của lông mày
BROW = {"neutral": (0.0, 0.0), "angry": (0.38, 0.08), "determined": (0.16, 0.02), "sad": (-0.32, -0.06),
        "shout": (0.3, -0.06), "smile": (-0.06, -0.06), "fear": (-0.34, -0.16)}
MOUTH = {"X": (1.0, 0.0), "A": (1.0, 0.7), "E": (1.35, 0.32), "I": (1.45, 0.12),
         "O": (0.62, 0.55), "U": (0.42, 0.3), "F": (0.95, 0.08)}


def _face(ctx, cx, cy, R, skin, expr, mouth, ph):
    lw = max(0.8, R * 0.08)
    _poly(ctx, [(cx - 1.0 * R, cy - 0.3 * R), (cx - 0.3 * R, cy - 0.95 * R), (cx + 0.1 * R, cy - 0.9 * R),
                (cx - 0.5 * R, cy + 0.05 * R), (cx - 0.92 * R, cy + 0.5 * R)], HAIR, lw=max(1, R * 0.1))
    ctx.save(); ctx.translate(cx, cy); ctx.scale(0.95, 1.08); ctx.arc(0, 0, R, 0, TAU); ctx.restore()
    g = cairo.RadialGradient(cx + 0.45 * R, cy - 0.35 * R, R * 0.1, cx + 0.1 * R, cy, R * 1.15)
    g.add_color_stop_rgb(0, *mix(skin, (1, 0.93, 0.8), 0.3)); g.add_color_stop_rgb(0.6, *skin)
    g.add_color_stop_rgb(1, *shade(skin, 0.6))
    ctx.set_source(g); ctx.fill_preserve(); ctx.save(); ctx.clip()
    ctx.rectangle(cx - 2 * R, cy - 1.2 * R, 4 * R, 0.55 * R); _rgb(ctx, (0.25, 0.1, 0.05), 0.35); ctx.fill()
    ctx.arc(cx - 0.8 * R, cy + 0.25 * R, 0.55 * R, 0, TAU); _rgb(ctx, shade(skin, 0.6), 0.45); ctx.fill()
    ctx.restore()
    ctx.set_line_width(max(1.2, R * 0.14)); _rgb(ctx, OUTLINE); ctx.stroke()
    # viền sáng phía nguồn sáng
    ctx.save(); ctx.translate(cx, cy); ctx.scale(0.95, 1.08); ctx.arc(0, 0, R * 0.9, -1.2, 0.1); ctx.restore()
    ctx.set_line_width(max(0.8, R * 0.06)); _rgb(ctx, RIM, 0.6); ctx.stroke()
    _poly(ctx, [(cx - 0.75 * R, cy - 0.7 * R), (cx - 0.35 * R, cy - 0.78 * R), (cx - 0.42 * R, cy - 0.15 * R),
                (cx - 0.6 * R, cy + 0.15 * R)], HAIR, outline=False)
    ctx.save(); ctx.translate(cx - 0.6 * R, cy + 0.1 * R); ctx.scale(0.55, 1.0); ctx.arc(0, 0, 0.19 * R, 0, TAU); ctx.restore()
    _rgb(ctx, shade(skin, 0.82)); ctx.fill_preserve(); ctx.set_line_width(lw); _rgb(ctx, OUTLINE); ctx.stroke()
    op, lid = EYE.get(expr, (1.0, 0.0))
    tilt, lift = BROW.get(expr, (0, 0))
    blink = 0.12 if (ph % 1.0) > 0.93 else 1.0
    pr = 0.3 if expr == "fear" else 0.48
    for ex, ew, far in ((cx + 0.3 * R, 0.22 * R, False), (cx + 0.78 * R, 0.13 * R, True)):
        ey = cy - 0.06 * R; eh = ew * 0.65 * op * blink
        ctx.move_to(ex - ew, ey)
        ctx.curve_to(ex - ew * 0.4, ey - eh * 1.2, ex + ew * 0.5, ey - eh * 1.2, ex + ew, ey)
        ctx.curve_to(ex + ew * 0.4, ey + eh, ex - ew * 0.4, ey + eh, ex - ew, ey)
        ctx.close_path(); _rgb(ctx, (0.97, 0.95, 0.9)); ctx.fill_preserve()
        ctx.save(); ctx.clip()
        py = ey + (0.04 * R if expr == "sad" else 0)
        _circle(ctx, ex + ew * 0.28, py, ew * pr * 1.25, (0.03, 0.02, 0.01), outline=False)
        _circle(ctx, ex + ew * 0.45, py - ew * 0.22, ew * 0.16, (1, 1, 1), outline=False)
        if lid:  # mi trên hạ chéo theo cảm xúc
            ctx.move_to(ex - ew, ey - eh * 1.3 + (lid * eh * 1.6 if lid < 0 else 0))
            ctx.line_to(ex + ew, ey - eh * 1.3 + (lid * eh * 2.2 if lid > 0 else 0))
            ctx.line_to(ex + ew, ey - eh * 2); ctx.line_to(ex - ew, ey - eh * 2); ctx.close_path()
            _rgb(ctx, shade(skin, 0.8)); ctx.fill()
        ctx.restore()
        ctx.move_to(ex - ew * 1.05, ey + 0.01 * R)
        ctx.curve_to(ex - ew * 0.4, ey - eh * 1.25, ex + ew * 0.5, ey - eh * 1.25, ex + ew * 1.1, ey)
        ctx.set_line_width(lw * (1.6 if not far else 1.1)); _rgb(ctx, OUTLINE); ctx.stroke()
        by = ey - 0.3 * R - lift * R
        inner, outer = (ex + ew * 1.0, ex - ew * 1.2) if not far else (ex - ew * 1.1, ex + ew * 1.0)
        ctx.move_to(outer, by - 0.02 * R); ctx.line_to(inner, by + tilt * R * 0.6)
        ctx.set_line_width(max(1.6, R * (0.13 if not far else 0.09))); ctx.set_line_cap(1)
        _rgb(ctx, HAIR); ctx.stroke()
    # mũi: nêm gọn ở mép phải
    ctx.move_to(cx + 0.62 * R, cy - 0.02 * R); ctx.line_to(cx + 0.98 * R, cy + 0.3 * R)
    ctx.line_to(cx + 0.7 * R, cy + 0.36 * R)
    ctx.set_line_width(lw * 1.1); _rgb(ctx, OUTLINE); ctx.stroke()
    _circle(ctx, cx + 0.72 * R, cy + 0.42 * R, 0.07 * R, shade(skin, 0.6), outline=False)
    # miệng
    mx, my = cx + 0.5 * R, cy + 0.62 * R
    wf, hf = MOUTH.get(mouth, (1.0, 0.0))
    if expr == "shout":
        wf, hf = max(wf, 1.1), max(hf, 0.7)
    elif expr == "fear":
        hf = max(hf, 0.22)
    mw = 0.3 * R * wf
    corner = {"smile": -0.14, "sad": 0.14, "angry": 0.1, "determined": 0.05, "fear": 0.08}.get(expr, 0.0) * R
    if mouth in ("O", "U") and expr != "shout":
        mh = R * hf * 0.5
        ctx.save(); ctx.translate(mx, my + mh * 0.3); ctx.scale(mw, mh); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _rgb(ctx, (0.30, 0.06, 0.05)); ctx.fill_preserve()
        ctx.set_line_width(lw * (2.6 if mouth == "U" else 2.0)); _rgb(ctx, LIP); ctx.stroke_preserve()
        ctx.set_line_width(lw * 0.8); _rgb(ctx, OUTLINE); ctx.stroke()
    elif mouth == "F" and expr != "shout":
        ctx.rectangle(mx - mw, my - 0.05 * R, 2 * mw, 0.07 * R); _rgb(ctx, (0.96, 0.94, 0.88)); ctx.fill()
        ctx.move_to(mx - mw, my + 0.05 * R); ctx.curve_to(mx - mw * 0.3, my, mx + mw * 0.3, my, mx + mw, my + 0.05 * R)
        ctx.set_line_width(lw * 2); _rgb(ctx, LIP); ctx.stroke()
    elif hf <= 0.01:
        ctx.move_to(mx - mw, my + corner)
        ctx.curve_to(mx - mw * 0.3, my - corner * 0.3, mx + mw * 0.3, my - corner * 0.3, mx + mw, my + corner)
        ctx.set_line_width(lw * 1.6); _rgb(ctx, OUTLINE); ctx.stroke()
    else:
        mh = R * hf * 0.55
        ctx.move_to(mx - mw, my + corner * 0.5)
        ctx.curve_to(mx - mw * 0.5, my - mh * 0.35, mx + mw * 0.5, my - mh * 0.35, mx + mw, my + corner * 0.5)
        ctx.curve_to(mx + mw * 0.7, my + mh, mx - mw * 0.7, my + mh, mx - mw, my + corner * 0.5)
        ctx.close_path(); _rgb(ctx, (0.30, 0.06, 0.05)); ctx.fill_preserve()
        ctx.save(); ctx.clip()
        ctx.rectangle(mx - mw, my - mh, 2 * mw, mh * 0.6 + 0.03 * R); _rgb(ctx, (0.96, 0.94, 0.88)); ctx.fill()
        if mouth == "A" or expr == "shout":
            _circle(ctx, mx, my + mh * 0.9, mw * 0.5, (0.78, 0.33, 0.32), outline=False)
        ctx.restore()
        ctx.set_line_width(lw * 1.4); _rgb(ctx, OUTLINE); ctx.stroke()
    ctx.move_to(mx - mw * 1.05 - 0.05 * R, my - 0.1 * R)
    ctx.curve_to(mx - mw * 0.3, my - 0.2 * R, mx + mw * 0.3, my - 0.2 * R, mx + mw * 1.05 + 0.04 * R, my - 0.08 * R)
    ctx.set_line_width(max(1, R * 0.07)); _rgb(ctx, HAIR); ctx.stroke()
    cy2 = my + (0.28 + hf * 0.5) * R
    _poly(ctx, [(mx - 0.08 * R, cy2 - 0.04 * R), (mx + 0.1 * R, cy2 - 0.04 * R), (mx + 0.01 * R, cy2 + 0.17 * R)], HAIR, outline=False)
    if expr == "smile":
        _circle(ctx, cx + 0.22 * R, cy + 0.32 * R, 0.13 * R, (0.9, 0.48, 0.4), outline=False)
    if expr in ("angry", "shout"):
        ctx.move_to(cx + 0.55 * R, cy - 0.34 * R); ctx.line_to(cx + 0.52 * R, cy - 0.48 * R)
        ctx.set_line_width(lw); _rgb(ctx, shade(skin, 0.5)); ctx.stroke()
    if expr == "fear":
        _circle(ctx, cx - 0.1 * R, cy - 0.45 * R, 0.09 * R, (0.75, 0.88, 1.0), lw=lw * 0.5)


def _helmet(ctx, cx, cy, R, ph):
    lw = max(1.2, R * 0.14)
    top = cy - 0.4 * R
    ctx.arc(cx, top, 1.05 * R, math.pi, TAU); ctx.close_path()
    g = cairo.LinearGradient(cx - R, top, cx + R, top - R)
    g.add_color_stop_rgb(0, 0.55, 0.38, 0.10); g.add_color_stop_rgb(0.6, *GOLD); g.add_color_stop_rgb(1, 1, 0.93, 0.6)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(lw); _rgb(ctx, OUTLINE); ctx.stroke()
    _poly(ctx, [(cx - 1.3 * R, top + 0.05 * R), (cx + 1.25 * R, top + 0.05 * R), (cx + 1.45 * R, top - 0.18 * R),
                (cx + 1.05 * R, top - 0.12 * R), (cx - 1.05 * R, top - 0.12 * R), (cx - 1.5 * R, top - 0.2 * R)],
          shade(GOLD, 0.8), lw=lw * 0.8)
    _seg(ctx, (cx - 0.95 * R, top - 0.3 * R), (cx + 0.95 * R, top - 0.3 * R), R * 0.14, (0.72, 0.1, 0.1), outline=False)
    _circle(ctx, cx + 0.5 * R, top - 0.32 * R, 0.13 * R, (0.2, 0.7, 0.5), lw=lw * 0.5)
    _poly(ctx, [(cx + 0.3 * R, top - 0.55 * R), (cx + 0.55 * R, top - 1.25 * R), (cx + 0.72 * R, top - 0.6 * R)], GOLD, lw=lw * 0.6)
    tip = (cx, top - 1.05 * R)
    _seg(ctx, tip, (cx, tip[1] - 0.35 * R), R * 0.12, GOLD)
    sw = math.sin(TAU * ph) * 0.15 * R
    for i in range(3):
        _seg(ctx, (cx, tip[1] - 0.35 * R), (cx - 0.3 * R - i * 0.2 * R + sw, tip[1] + 0.25 * R + i * 0.12 * R),
             R * 0.13, (0.80, 0.08 + i * 0.04, 0.06), outline=(i == 0))


def _sword(ctx, hand, ang):
    a = math.radians(ang); d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    tip = (hand[0] + d[0] * 46, hand[1] + d[1] * 46)
    base = (hand[0] + d[0] * 6, hand[1] + d[1] * 6)
    _poly(ctx, [(base[0] + n[0] * 2.2, base[1] + n[1] * 2.2), (tip[0] + n[0] * 0.8 - d[0] * 4, tip[1] + n[1] * 0.8 - d[1] * 4),
                tip, (base[0] - n[0] * 2.2, base[1] - n[1] * 2.2)], (0.82, 0.84, 0.88), lw=1.2)
    _seg(ctx, (base[0] - n[0] * 5, base[1] - n[1] * 5), (base[0] + n[0] * 5, base[1] + n[1] * 5), 2.5, GOLD)
    _seg(ctx, (hand[0] - d[0] * 8, hand[1] - d[1] * 8), base, 3, (0.45, 0.12, 0.08))


def _medal(ctx, x, y, r):
    """long văn trong khung tròn: thân rồng uốn sóng + mây, không thành chữ."""
    _circle(ctx, x, y, r, shade(GOLD, 0.55), lw=1.2)
    ctx.arc(x, y, r * 0.8, 0, TAU); ctx.set_line_width(r * 0.1); _rgb(ctx, GOLD); ctx.stroke()
    ctx.move_to(x - r * 0.6, y + r * 0.2)
    ctx.curve_to(x - r * 0.2, y - r * 0.6, x + r * 0.1, y + r * 0.6, x + r * 0.55, y - r * 0.2)
    ctx.set_line_width(r * 0.2); ctx.set_line_cap(1); _rgb(ctx, GOLD); ctx.stroke()
    _circle(ctx, x + r * 0.55, y - r * 0.25, r * 0.16, GOLD, outline=False)


def _full(ctx, kit, anim, ph, expr, mouth):
    robe = mix(hex2rgb(kit.get("mau_ao", "#B71C1C")), hex2rgb("#C0392B"), 0.5)
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = (0.22, 0.14, 0.10)
    p = pose(anim, ph, "slash")
    dead = anim in ("die", "dead")
    _ground_shadow(ctx, 30, anim == "dead")
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]); lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    nod = 3 * math.sin(TAU * ph * 2) if anim in ("walk", "run") else 0
    head = _pt(sh, 180 + lean + nod, 13)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 10, col); _limb(ctx, k, f, 8.5, col)
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 2), (f[0] - 4, f[1] + 2)], (0.12, 0.08, 0.06), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 8.5, col); _limb(ctx, e, h, 7.5, col)
        _circle(ctx, h[0], h[1], 3.6, skin, lw=1)
        return h, a[0] + a[1]

    fl = 6 * math.sin(TAU * ph + 1.0) + (12 if anim == "run" else 4 if anim == "walk" else 0)
    _shaded_poly(ctx, [(sh[0] - 6, sh[1] - 2), (sh[0] + 3, sh[1]), (hip[0] - 16 - fl * 0.3, hip[1] + 40),
                       (hip[0] - 38 - fl, hip[1] + 30 + fl * 0.4)], shade(robe, 0.7), dark=0.6)
    hB, aB = arm(p["armB"], shade(robe, 0.78))
    _sword(ctx, hB, aB)
    leg(p["legB"], shade(pants, 0.8))
    torso = [(hip[0] - 13 * n[0], hip[1] - 13 * n[1]), (hip[0] + 13 * n[0], hip[1] + 13 * n[1]),
             (sh[0] + 11 * n[0], sh[1] + 11 * n[1]), (sh[0] - 11 * n[0], sh[1] - 11 * n[1])]
    _shaded_poly(ctx, torso, robe)
    _shaded_poly(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hip[0] + 17, hip[1] + 16), (hip[0] - 16, hip[1] + 16)], robe, lw=1.5)
    _seg(ctx, (hip[0] - 16, hip[1] + 15), (hip[0] + 17, hip[1] + 15), 2, GOLD, outline=False)
    _seg(ctx, (sh[0] - 7 * n[0], sh[1] - 7 * n[1]), mix(sh, hip, 0.45), 2.5, GOLD, outline=False)
    _seg(ctx, (sh[0] + 7 * n[0], sh[1] + 7 * n[1]), mix(sh, hip, 0.3), 2.5, GOLD, outline=False)
    c = mix(sh, hip, 0.6)
    _circle(ctx, c[0] - 2, c[1], 3.5, GOLD, lw=0.8)
    _seg(ctx, (hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), 3.5, GOLD)
    _shaded_poly(ctx, [(sh[0] - 10, sh[1] - 3), (sh[0] + 10, sh[1] - 3), (sh[0] + 12, sh[1] + 7), (sh[0] - 12, sh[1] + 7)], armor, lw=1.4)
    _rim(ctx, (torso[2][0] - 1, torso[2][1] + 3), (torso[1][0] - 1, torso[1][1] - 2))
    leg(p["legF"], pants)
    _limb(ctx, sh, _pt(sh, 180 + lean, 6), 6, skin)
    e = "fear" if dead and expr == "neutral" else expr
    _face(ctx, head[0], head[1], 9.5, skin, e, "X" if anim == "dead" else mouth, ph)
    _helmet(ctx, head[0], head[1], 9.5, ph)
    arm(p["armF"], robe)
    ctx.restore()


def _bust(ctx, kit, anim, ph, expr, mouth):
    robe = mix(hex2rgb(kit.get("mau_ao", "#B71C1C")), hex2rgb("#C0392B"), 0.5)
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    s = math.sin(TAU * ph)
    br = s * (1.2 if anim == "idle" else 2.5)
    lean = {"shout": 6, "angry": 4, "fear": -6, "sad": -2, "smile": 1}.get(expr, 0) + 1.2 * s
    drop = {"sad": 5, "fear": -3, "shout": -2}.get(expr, 0)
    sq = {"fear": -5, "shout": -3, "sad": 3}.get(expr, 0)   # nhún vai
    ctx.save(); ctx.translate(0, br * 0.4)
    armed = expr in ("angry", "determined", "shout")
    if armed:
        _seg(ctx, (-58, -42), (-44, -16), 5, (0.45, 0.12, 0.08)); _seg(ctx, (-53, -24), (-41, -30), 3, GOLD)
    _shaded_poly(ctx, [(-58, 70), (-54, -10 + sq), (56, -10 + sq), (62, 70)], shade(robe, 0.6), dark=0.5)
    body = [(-50, 70), (-52, -6 + sq), (-26, -28 + sq), (28, -28 + sq), (52, -6 + sq), (54, 70)]
    _shaded_poly(ctx, body, robe, lw=2.5)
    # cánh tay trên áp sườn
    for x0, col in ((-44, shade(robe, 0.72)), (46, robe)):
        _shaded_poly(ctx, [(x0 - 9, 0 + sq), (x0 + 9, 0 + sq), (x0 + 11, 70), (x0 - 11, 70)], col, lw=2)
    if armed:
        _seg(ctx, (-40, -22 + sq), (30, 60), 3, (0.35, 0.2, 0.1))
    for sx, d in ((-40, -1), (42, 1)):
        y0 = -22 + sq
        _shaded_poly(ctx, [(sx - 16, y0), (sx + 16, y0), (sx + 18 + 4 * d, y0 + 28), (sx - 18 + 4 * d, y0 + 28)], armor, lw=2)
        for r in range(2):
            for j in range(4):
                ctx.arc(sx - 12 + j * 8 + d * r, y0 + 8 + r * 9, 4, 0, math.pi)
            ctx.set_line_width(1.2); _rgb(ctx, shade(armor, 0.55)); ctx.stroke()
        _seg(ctx, (sx - 18 + 4 * d, y0 + 27), (sx + 18 + 4 * d, y0 + 27), 2.5, GOLD, outline=False)
    _poly(ctx, [(-20, -28 + sq), (-12, -28 + sq), (18, 30), (10, 34)], GOLD, lw=1.5)
    _poly(ctx, [(28, -28 + sq), (20, -28 + sq), (4, 6), (10, 10)], shade(GOLD, 0.85), lw=1.5)
    _medal(ctx, -18, 30, 11)
    _circle(ctx, 30, 42, 5, GOLD, lw=1.2); _circle(ctx, 30, 42, 2.2, (0.2, 0.6, 0.45), outline=False)
    _rim(ctx, (30, -27 + sq), (52, -6 + sq), 2); _rim(ctx, (53, 0 + sq), (55, 66), 2)
    hx, hy = 4 + lean, -64 + drop
    _shaded_poly(ctx, [(-8, -26 + sq), (14, -26 + sq), (14 + lean, -48 + drop), (-6 + lean, -48 + drop)], skin, lw=2)
    # bóng cằm đổ xuống cổ và ngực
    ctx.save(); ctx.translate(4 + lean * 0.5, -34 + drop * 0.5); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 20, 0, TAU); ctx.restore()
    _rgb(ctx, (0.12, 0.04, 0.02), 0.3); ctx.fill()
    _face(ctx, hx, hy, 26, skin, expr, mouth, ph)
    _helmet(ctx, hx, hy, 26, ph)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 = 1,8 m.
       view="bust": nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
       expr: neutral|angry|determined|sad|shout|smile|fear ; mouth: X|A|E|I|O|U|F."""
    ph = ph % 1.0
    ctx.save(); ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, anim, ph, expr, mouth)
    else:
        if anim == "attack" and expr == "neutral":
            expr = "angry"
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
