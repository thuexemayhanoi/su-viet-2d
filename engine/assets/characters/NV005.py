# -*- coding: utf-8 -*-
"""NV005 – Triệu Đà, vua Nam Việt (khoảng 208–179 TCN). Già, râu bạc, mũ quan Tần–Hán, áo thâm viền đỏ, kiếm thẳng."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV005", "ten": "Triệu Đà", "height": 0.97}
TAU = math.tau
ROBE = hex2rgb("#2F4F4F")
WHITE_HAIR = (0.93, 0.92, 0.88)
HAIR_SH = (0.68, 0.68, 0.66)
BLACK = (0.08, 0.08, 0.09)
GOLD = (0.85, 0.68, 0.25)
IRON = (0.78, 0.79, 0.82)
LIGHT = (1.0, 0.95, 0.82)
SHD = (0.05, 0.04, 0.03)
EXPR = {"neutral": (0.0, 1.0, 0.0, 0.0), "angry": (2.0, 0.8, -0.9, 0.0),
        "determined": (0.9, 0.9, -0.2, 0.0), "sad": (-1.8, 0.75, -1.0, 0.0),
        "shout": (1.8, 1.15, -0.5, 2.8), "smile": (-0.5, 0.65, 1.3, 0.0),
        "fear": (-2.0, 1.4, -0.7, 1.0)}
MOUTH = {"X": (4.0, 0.0, 0), "A": (5.2, 4.6, 0), "E": (6.0, 2.2, 0), "I": (5.6, 1.2, 0),
         "O": (3.6, 4.0, 1), "U": (2.6, 2.8, 1), "F": (4.4, 1.0, 0)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, max(0.01, ry)); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()


def _head_paths(ctx):
    ctx.arc(0, -1, 9.5, 0, TAU)
    ctx.move_to(-1, 3); ctx.line_to(8.8, 0.5); ctx.curve_to(10.8, 4, 10.4, 8, 7, 10)
    ctx.curve_to(4, 11, 1, 9.5, -1, 7); ctx.close_path()


def _head(ctx, x, y, s, expr, mouth, ph, skin, trim, rot=0.0):
    br, eo, cu, ex = EXPR.get(expr, EXPR["neutral"])
    mw, mo, rnd = MOUTH.get(mouth, MOUTH["X"])
    mo += ex
    if expr == "shout":
        mw += 1.0
    if (ph * 3.0) % 1.0 < 0.05 and expr not in ("shout", "fear"):
        eo = 0.08
    jaw = mo * 0.5
    ctx.save(); ctx.translate(x, y); ctx.rotate(math.radians(rot)); ctx.scale(s, s)
    _circle(ctx, -6, -9, 4.2, WHITE_HAIR, lw=1.0)
    _ell(ctx, -6.8, -8, 2.5, 2.4); _c(ctx, HAIR_SH); ctx.fill()
    _ell(ctx, -1.5, 0.5, 2.2, 3.2); _c(ctx, shade(skin, 0.85)); ctx.fill_preserve()
    ctx.set_line_width(1.0); _c(ctx, OUTLINE); ctx.stroke()
    for fill in (False, True):
        ctx.save(); ctx.translate(0, jaw * 0.35); _head_paths(ctx); ctx.restore()
        _head_paths(ctx)
        if fill:
            _c(ctx, skin); ctx.fill()
        else:
            ctx.set_line_width(2.2); _c(ctx, OUTLINE); ctx.stroke()
    ctx.save(); _head_paths(ctx); ctx.translate(0, jaw * 0.35); _head_paths(ctx); ctx.restore()
    ctx.save(); _head_paths(ctx); ctx.clip()
    ctx.move_to(-12, -12); ctx.line_to(-1, -12); ctx.curve_to(-4, -2, -3, 6, 2, 13); ctx.line_to(-12, 13); ctx.close_path()
    _c(ctx, shade(skin, 0.7)); ctx.fill()
    ctx.rectangle(-11, -9.5, 22, 3.4); _c(ctx, SHD, 0.3); ctx.fill()
    _ell(ctx, 5.5, -3.8, 3.2, 1.1); _c(ctx, LIGHT, 0.35); ctx.fill()
    _ell(ctx, 7.2, 3.2, 1.8, 1.2); _c(ctx, (0.85, 0.45, 0.35), 0.3); ctx.fill()
    ctx.restore()
    _poly(ctx, [(-3.2, -5.5), (-0.6, -6.0), (-1.2, -1.5), (-2.8, 0.5)], WHITE_HAIR, lw=0.7)
    ctx.set_line_width(0.45); _c(ctx, shade(skin, 0.55))
    for i in range(2):
        ctx.move_to(3.0, -6.6 + i * 0.9 + 0.2 * br); ctx.line_to(7.5, -6.8 + i * 0.9); ctx.stroke()
    ctx.move_to(8.6, 2.4); ctx.curve_to(7.4, 4.3, 7.0, 5.3, 6.6, 6.4 + cu * 0.3); ctx.stroke()
    # mắt: lòng trắng nhỏ, con ngươi to, mi trên đậm
    exx, eyy = 5.8, -1.2
    if eo > 0.15:
        _ell(ctx, exx, eyy, 1.7, 1.35 * eo); _c(ctx, (0.96, 0.93, 0.86)); ctx.fill()
        ctx.save(); _ell(ctx, exx, eyy, 1.7, 1.35 * eo); ctx.clip()
        _circle(ctx, exx + 0.6, eyy + 0.1, 1.15 if expr != "fear" else 0.75, (0.1, 0.06, 0.04), outline=False)
        _circle(ctx, exx + 0.95, eyy - 0.35, 0.32, (1, 1, 1), outline=False)
        ctx.restore()
    ctx.set_line_width(1.3); _c(ctx, OUTLINE)
    ctx.move_to(exx - 2.0, eyy + 0.3); ctx.curve_to(exx - 0.8, eyy - 1.7 * eo, exx + 0.9, eyy - 1.7 * eo, exx + 2.1, eyy)
    ctx.stroke()
    ctx.set_line_width(0.5); ctx.move_to(exx - 1.3, eyy + 1.6); ctx.curve_to(exx, eyy + 1.1 + (0.4 if cu > 0.5 else 0), exx + 1, eyy + 1.1, exx + 1.8, eyy + 1.3); ctx.stroke()
    # lông mày tách hẳn khỏi mắt, có viền tối
    b0 = (2.8, -4.9 + 0.9 * br); b1 = (8.8, -5.3 - 0.5 * br)
    _seg(ctx, b0, b1, 2.0, WHITE_HAIR)
    _seg(ctx, b0, (b0[0] - 1.3, b0[1] + 1.5), 1.0, WHITE_HAIR, outline=False)
    if br > 0.5:
        ctx.set_line_width(0.55); _c(ctx, shade(skin, 0.5))
        ctx.move_to(2.2, -3.8); ctx.line_to(2.6, -2.3); ctx.stroke()
    _poly(ctx, [(8.6, -2.8), (12.6, 2.4), (11.4, 3.3), (8.9, 3.0)], skin, lw=1.1)
    _poly(ctx, [(8.6, -2.8), (9.4, 3.1), (8.8, 3.0)], shade(skin, 0.72), outline=False)
    # miệng to, đặt thấp, ria ngắn để lộ khẩu hình
    mx, my = 8.2, 6.6 + jaw * 0.5
    if mo < 0.35:
        ctx.set_line_width(1.2); _c(ctx, (0.35, 0.1, 0.08))
        ctx.move_to(mx - mw / 2, my - cu * 0.8); ctx.curve_to(mx - 0.5, my + cu * 0.5, mx + 0.5, my + cu * 0.5, mx + mw / 2, my - cu * 0.8)
        ctx.stroke()
        if mouth == "F":
            ctx.rectangle(mx - 1.5, my - 0.3, 3.0, 0.9); _c(ctx, (0.97, 0.96, 0.9)); ctx.fill()
    else:
        w = mw * (0.72 if rnd else 1.0)
        top = my - mo * 0.35 - cu * 0.2
        if rnd:
            _ell(ctx, mx, my + mo * 0.25, w / 2, mo * 0.6)
        else:
            ctx.move_to(mx - w / 2, my - cu * 0.5)
            ctx.curve_to(mx - w / 3, top, mx + w / 3, top, mx + w / 2, my - cu * 0.5)
            ctx.curve_to(mx + w / 3, my + mo, mx - w / 3, my + mo, mx - w / 2, my - cu * 0.5)
            ctx.close_path()
        _c(ctx, (0.28, 0.05, 0.05)); ctx.fill_preserve()
        ctx.set_line_width(1.0); _c(ctx, OUTLINE); ctx.stroke()
        if not rnd:
            ctx.rectangle(mx - w / 3, top + 0.15, w * 2 / 3, 0.85); _c(ctx, (0.95, 0.93, 0.85)); ctx.fill()
        if mouth in ("A", "O") or ex > 1:
            _ell(ctx, mx, my + mo * 0.62, w * 0.3, mo * 0.2); _c(ctx, (0.78, 0.32, 0.3)); ctx.fill()
    rl = 0.5 if rnd else 0.8
    for sgn in (-1, 1):
        ctx.move_to(9.8, 4.4)
        ctx.curve_to(9.8 + sgn * 1.5 * rl, 4.0, 9.8 + sgn * 3.2 * rl, 4.8, 9.8 + sgn * 4.0 * rl - 2.0, 6.0 - jaw * 0.1)
    ctx.set_line_width(2.2); _c(ctx, OUTLINE); ctx.stroke_preserve()
    ctx.set_line_width(1.4); _c(ctx, WHITE_HAIR); ctx.stroke()
    bj = jaw * 1.0 + 0.5
    beard = [(1.5, 6.5 + bj * 0.3), (4.0, 8.8 + bj), (5.8, 9.2 + bj), (9.6, 8.8 + bj), (8.4, 14 + bj),
             (6.2, 20.5 + bj), (4.0, 15.5 + bj), (2.0, 11.0 + bj)]
    _poly(ctx, beard, WHITE_HAIR, lw=1.0)
    _poly(ctx, [(2.0, 8.5 + bj), (4.0, 15.5 + bj), (6.2, 20.5 + bj), (4.6, 12 + bj)], HAIR_SH, outline=False)
    # mũ tiến hiền quan, mặt tối phía sau + viền sáng phía trước
    _poly(ctx, [(-9.4, -5.5), (8.6, -7.2), (7.4, -10.6), (-8.2, -10.2)], BLACK, lw=1.2)
    _poly(ctx, [(-4.0, -10.0), (3.5, -10.6), (11.0, -20.5), (6.5, -21.5), (-1.5, -13.5)], (0.16, 0.16, 0.17), lw=1.2)
    _poly(ctx, [(-4.0, -10.0), (-1.5, -13.5), (6.5, -21.5), (4.5, -21.0), (-3.0, -12.5)], (0.02, 0.02, 0.03), outline=False)
    _seg(ctx, (3.5, -10.6), (11.0, -20.5), 0.9, trim, outline=False)
    _seg(ctx, (-11.5, -11.5), (9.0, -13.0), 0.9, GOLD)
    _seg(ctx, (1.0, -7.4), (8.2, -8.0), 0.6, (0.45, 0.45, 0.5), outline=False)
    ctx.restore()


def _sword(ctx, hand, ang, trim, sheathed=False):
    a = math.radians(ang); d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
    if sheathed:
        end = (hand[0] + d[0] * 40, hand[1] + d[1] * 40)
        _seg(ctx, hand, end, 4.0, (0.20, 0.12, 0.08))
        _seg(ctx, end, (end[0] + d[0] * 3, end[1] + d[1] * 3), 4.4, GOLD, outline=False)
        _seg(ctx, (hand[0] - d[0] * 9, hand[1] - d[1] * 9), hand, 2.8, (0.3, 0.1, 0.08))
        _seg(ctx, (hand[0] - n[0] * 4, hand[1] - n[1] * 4), (hand[0] + n[0] * 4, hand[1] + n[1] * 4), 2.2, GOLD)
        return
    tip = (hand[0] + d[0] * 52, hand[1] + d[1] * 52); base = (hand[0] + d[0] * 4, hand[1] + d[1] * 4)
    _poly(ctx, [(base[0] + n[0] * 2, base[1] + n[1] * 2), (tip[0] + n[0] * 0.6, tip[1] + n[1] * 0.6),
                (tip[0] + d[0] * 4, tip[1] + d[1] * 4), (tip[0] - n[0] * 0.6, tip[1] - n[1] * 0.6),
                (base[0] - n[0] * 2, base[1] - n[1] * 2)], IRON, lw=1.2)
    _seg(ctx, base, tip, 0.8, (1, 1, 1), outline=False)
    _seg(ctx, (base[0] - n[0] * 5, base[1] - n[1] * 5), (base[0] + n[0] * 5, base[1] + n[1] * 5), 2.4, GOLD)
    _seg(ctx, (hand[0] - d[0] * 9, hand[1] - d[1] * 9), hand, 2.8, (0.3, 0.1, 0.08))
    _circle(ctx, hand[0] - d[0] * 10, hand[1] - d[1] * 10, 1.6, GOLD, lw=0.8)


def _sleeve(ctx, sh, e, h, col, trim, skin, w=1.0):
    _seg(ctx, sh, e, 9 * w, col)
    d = (h[0] - e[0], h[1] - e[1]); L = math.hypot(*d) or 1; d = (d[0] / L, d[1] / L); nn = (-d[1], d[0])
    cf = (h[0] - d[0] * 3 * w, h[1] - d[1] * 3 * w)
    _poly(ctx, [(e[0] + nn[0] * 4 * w, e[1] + nn[1] * 4 * w), (cf[0] + nn[0] * 7 * w, cf[1] + nn[1] * 7 * w),
                (cf[0] - nn[0] * 5 * w, cf[1] - nn[1] * 5 * w), (e[0] - nn[0] * 4 * w, e[1] - nn[1] * 4 * w)], col, lw=1.6)
    _seg(ctx, (e[0] - nn[0] * 3 * w, e[1] - nn[1] * 3 * w), (cf[0] - nn[0] * 4 * w, cf[1] - nn[1] * 4 * w),
         1.4 * w, mix(col, LIGHT, 0.35), outline=False)
    _seg(ctx, (cf[0] + nn[0] * 6 * w, cf[1] + nn[1] * 6 * w), (cf[0] - nn[0] * 4 * w, cf[1] - nn[1] * 4 * w), 2 * w, trim, outline=False)
    _circle(ctx, h[0], h[1], 3.3 * w, skin, lw=1)


def _full(ctx, kit, anim, ph, expr, mouth):
    trim = hex2rgb(kit.get("mau_vien", "#B71C1C"))
    under = hex2rgb(kit.get("mau_giap", "#263238"))
    skin = mix(hex2rgb(kit.get("mau_da", "#D2A679")), (0.93, 0.85, 0.78), 0.2)
    p = pose(anim, ph, "slash")
    if anim == "idle":
        p["armB"] = (22 + 3 * math.sin(TAU * ph), 48); p["armF"] = (14, 35); p["lean"] = 3
    if anim in ("walk", "run"):
        p["lean"] += 3
    if anim in ("die", "dead") and expr == "neutral":
        expr = "fear" if anim == "die" else "sad"
    _ell(ctx, -6, 0, 30 if not p["rot"] else 50, 5); _c(ctx, SHD, 0.32); ctx.fill()
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]); lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30); neck = _pt(sh, 180 + lean, 4); head = _pt(sh, 180 + lean, 13)
    nrm = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
        return f

    def shoe(f):
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 8, f[1] - 4), (f[0] + 12, f[1] - 6), (f[0] + 10, f[1] + 2), (f[0] - 4, f[1] + 2)], BLACK, lw=1)
        _seg(ctx, (f[0] + 1, f[1] - 3.5), (f[0] + 9, f[1] - 4.5), 1, (0.35, 0.35, 0.38), outline=False)

    def arm(a):
        e = _pt(sh, a[0], 15); return e, _pt(e, a[0] + a[1], 15), a[0] + a[1]

    attack = anim == "attack"
    eF, hF, _ = arm(p["armF"])
    _sleeve(ctx, sh, eF, hF, shade(ROBE, 0.6), shade(trim, 0.7), shade(skin, 0.72))
    belt = _pt(sh, lean, 19)
    if not attack:
        _sword(ctx, (belt[0] - 6, belt[1] + 2), -30, trim, sheathed=True)
    fB = leg(p["legB"], shade(under, 0.7)); fF = leg(p["legF"], under)
    sw = 4 * math.sin(TAU * ph) if anim in ("walk", "run") else 0
    hb = max(hip[0] - 20, min(fB[0], fF[0]) - 6) - sw; hf = min(hip[0] + 22, max(fB[0], fF[0]) + 6) - sw
    hem_y = max(fB[1], fF[1]) - 11
    robe = [(sh[0] - 11 * nrm[0], sh[1] - 11 * nrm[1]), (sh[0] + 10 * nrm[0], sh[1] + 10 * nrm[1]),
            (hip[0] + 13, hip[1]), (hf + 3, hem_y - 1), ((hb + hf) / 2, hem_y + 2 + abs(sw) * 0.5), (hb - 4, hem_y + 1), (hip[0] - 14, hip[1] + 2)]
    _poly(ctx, robe, ROBE, lw=2)
    ctx.save(); _path(ctx, robe); ctx.clip()
    _poly(ctx, [(sh[0] - 14, sh[1] - 4), (sh[0] - 3, sh[1]), (hip[0] - 4, hip[1]), (hb + 4, hem_y + 4), (hb - 12, hem_y + 4)],
          shade(ROBE, 0.62), outline=False)
    _seg(ctx, (sh[0] + 9 * nrm[0], sh[1] + 2), (hip[0] + 12, hip[1]), 2.4, mix(ROBE, LIGHT, 0.4), outline=False)
    _seg(ctx, (hip[0] + 13, hip[1] + 2), (hf + 2, hem_y), 2.0, mix(ROBE, LIGHT, 0.3), outline=False)
    for t in (0.35, 0.7):
        _seg(ctx, (hip[0] - 6 + 12 * t, hip[1] + 6), (hb + (hf - hb) * t - sw, hem_y), 0.9, shade(ROBE, 0.5), outline=False)
    _ell(ctx, sh[0] + 2, sh[1] + 4, 9, 4.5); _c(ctx, SHD, 0.28); ctx.fill()
    ctx.restore()
    shoe(fB); shoe(fF)
    _seg(ctx, (hb - 4, hem_y + 1), ((hb + hf) / 2, hem_y + 2 + abs(sw) * 0.5), 3, trim)
    _seg(ctx, ((hb + hf) / 2, hem_y + 2 + abs(sw) * 0.5), (hf + 3, hem_y - 1), 3, trim)
    _seg(ctx, (sh[0] - 4 * nrm[0], sh[1]), _pt(sh, lean + 8, 18), 3.2, trim, outline=False)
    _seg(ctx, (belt[0] - 12, belt[1] + 1), (belt[0] + 12, belt[1] - 1), 4.5, trim)
    _circle(ctx, belt[0] + 3, belt[1], 2.2, GOLD, lw=0.8)
    _seg(ctx, sh, neck, 6, shade(skin, 0.7), outline=False)
    tilt = {"sad": 8, "shout": -6, "fear": -4, "angry": 3}.get(expr, 0) + lean * 0.3
    _head(ctx, head[0], head[1] - 1, 1.08, expr, mouth, ph, skin, trim, tilt)
    eN, hN, aN = arm(p["armB"])
    _seg(ctx, (eN[0] - 2, eN[1] + 3), (hN[0] - 2, hN[1] + 3), 6, SHD, outline=False) if False else None
    ctx.save(); ctx.translate(-2, 3); _path(ctx, robe); ctx.clip()
    _seg(ctx, sh, eN, 8, SHD, outline=False); _seg(ctx, eN, hN, 7, SHD, outline=False)
    ctx.restore()
    _sleeve(ctx, sh, eN, hN, ROBE, trim, skin)
    if attack:
        _sword(ctx, hN, aN, trim)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    trim = hex2rgb(kit.get("mau_vien", "#B71C1C"))
    under = hex2rgb(kit.get("mau_giap", "#263238"))
    skin = mix(hex2rgb(kit.get("mau_da", "#D2A679")), (0.93, 0.85, 0.78), 0.2)
    br = 1.2 * math.sin(TAU * ph)
    talk = MOUTH.get(mouth, MOUTH["X"])[1] / 4.6
    ctx.save(); ctx.translate(0, -br * 0.5)
    body = [(-36, 45), (-34, -6), (-22, -16), (-4, -21), (12, -21), (28, -14), (38, -2), (40, 45)]
    _poly(ctx, body, ROBE, lw=2.4)
    ctx.save(); _path(ctx, body); ctx.clip()
    _poly(ctx, [(-40, -20), (-12, -20), (-18, 50), (-40, 50)], shade(ROBE, 0.6), outline=False)
    _poly(ctx, [(22, -16), (36, -6), (38, 50), (30, 50)], mix(ROBE, LIGHT, 0.25), outline=False)
    _seg(ctx, (14, -20), (37, -3), 2.5, mix(ROBE, LIGHT, 0.5), outline=False)
    _seg(ctx, (-20, 0), (-24, 40), 1, shade(ROBE, 0.45), outline=False)
    ctx.restore()
    _poly(ctx, [(-4, -32), (10, -32), (11, -16), (-3, -16)], shade(skin, 0.75), lw=1.6)
    _poly(ctx, [(-6, -19), (14, -19), (4, 6)], under, lw=1.5)
    _poly(ctx, [(-10, -20), (-3, -21), (24, 26), (16, 30)], trim, lw=1.5)
    _poly(ctx, [(18, -20), (12, -21), (2, 2), (6, 6)], shade(trim, 0.75), lw=1.5)
    _ell(ctx, 10, -14, 16, 6); _c(ctx, SHD, 0.3); ctx.fill()
    _seg(ctx, (-36, 32), (40, 30), 7, trim)
    _seg(ctx, (10, 29), (40, 28), 1.5, mix(trim, LIGHT, 0.4), outline=False)
    _circle(ctx, 8, 31, 3.5, GOLD, lw=1)
    sh = (26, -10)
    if expr in ("shout", "angry"):
        k = 0.5 + 0.5 * math.sin(TAU * ph * 2)
        el, hd = (40, 8), (52 - 4 * k, -12 - 6 * k - 3 * talk)
    elif expr == "determined":
        el, hd = (34, 16), (14, 26)
        _sword(ctx, (10, 24), 60, trim, sheathed=True)
    elif expr == "fear":
        el, hd = (36, 10), (30, -8)
    else:
        el, hd = (34 + 3 * talk, 18 - 4 * talk), (22 + 2 * br + 10 * talk, 22 - 12 * talk)
    ctx.save(); _path(ctx, body); ctx.clip()
    _seg(ctx, (el[0] - 4, el[1] + 4), (hd[0] - 4, hd[1] + 5), 14, SHD, outline=False)
    ctx.restore()
    _sleeve(ctx, sh, el, hd, ROBE, trim, skin, 1.6)
    _seg(ctx, (hd[0] + 1, hd[1] - 3), (hd[0] + 4, hd[1] + 2), 1.0, shade(skin, 0.6), outline=False)
    tilt = {"sad": 7, "shout": -7, "fear": -4, "angry": 3, "smile": -2}.get(expr, 0) + 1.5 * math.sin(TAU * ph) - 2 * talk
    _head(ctx, 4, -42, 2.1, expr, mouth, ph, skin, trim, tilt)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, quay phải, 100 đơn vị = 1,8 m.
       view="bust": nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị."""
    kit = kit or {}
    ph = ph % 1.0
    ctx.save(); ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
    else:
        ctx.scale(META["height"], META["height"])
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
