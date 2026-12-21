# -*- coding: utf-8 -*-
"""NV095 – Trần Quốc Toản (Hoài Văn hầu, 1282–1284).
Thiếu niên cưỡi ngựa hạt dẻ, cầm giáo, cờ đỏ 'Phá cường địch, báo hoàng ân'.
Kiểu cắt giấy 2D bằng cairo. Chỉ dùng math và engine.rig. Không đọc file, không ngẫu nhiên.
Nguồn sáng: trên-trái (cố định cho mọi bóng đổ và mảng sáng/tối)."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix,
                        OUTLINE, pose, _helmet, _weapon, show_text_upright,
                        mirrored, TEXTFLIP_VERSION)

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

META = {"id": "NV095", "ten": "Trần Quốc Toản", "height": 0.9}

TAU = math.tau
ACCENT = hex2rgb("#E67E22")
COAT = (0.45, 0.28, 0.15)
HAIR = (0.07, 0.05, 0.04)
MOUTH_IN = (0.22, 0.07, 0.06)
LIP = (0.62, 0.30, 0.24)
WHITE = (0.96, 0.94, 0.90)
GOLD = (1, 0.92, 0.55)
LIGHT_DIR = (-0.6, -0.8)

EXPR = {
    "neutral":    (-5.2, 0.0, "dot", 0.0),
    "angry":      (-5.8, 2.6, "narrow", -0.8),
    "determined": (-5.4, 1.4, "narrow", 0.0),
    "sad":        (-4.6, -2.6, "sad", -1.2),
    "shout":      (-6.4, 0.0, "wide", 0.0),
    "smile":      (-5.5, 0.4, "smile", 1.2),
    "fear":       (-6.6, -1.6, "wide", -0.4),
}
VISEME = {"A": ("open", 3.2, 3.6), "E": ("wide", 3.6, 1.8), "I": ("wide", 3.8, 1.2),
          "O": ("round", 2.4, 2.8), "U": ("pout", 1.9, 1.9), "F": ("lip", 2.8, 1.7)}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=1.5):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _arcpts(cx, cy, r, a0, a1, n=14):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def _shadow(ctx, x, y, rx, ry, a=0.24):
    ctx.save(); ctx.translate(x - LIGHT_DIR[0] * 2, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, a); ctx.fill()


def _lit_side(ctx, pts, base, amt=0.78):
    _poly(ctx, pts, shade(base, amt), outline=False)


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, cx, cy, R, kit, expr="neutral", mouth="X"):
    k = R / 10.0
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    lw = 2.0 / k
    brow_y, tilt, eye, corner = EXPR.get(expr, EXPR["neutral"])
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)

    _circle(ctx, -6.8, -5.0, 5.2, HAIR, lw=lw)
    _circle(ctx, 6.5, -8.4, 2.4, HAIR, lw=lw * 0.8)
    _circle(ctx, 0, 0, 10, skin, lw=lw)
    _poly(ctx, _arcpts(0, 0, 10.4, 160, 350) + _arcpts(0, 0, 8.2, 350, 160), HAIR, lw=lw * 0.7)
    _poly(ctx, [(-8.6, -3.2), (-6.0, -6.6), (-2.2, -4.8), (0.8, -7.4), (3.6, -5.2),
                (2.0, -3.8), (-1.6, -4.2), (-5.2, -1.2)], HAIR, lw=lw * 0.5)
    _seg(ctx, (-8.4, -2.0), (-8.8, 2.2), 1.6, HAIR, outline=False)
    ctx.set_line_width(1.6); _c(ctx, shade(skin, 0.78))
    ctx.arc(0, 0, 9.0, math.radians(-20), math.radians(120)); ctx.stroke()
    _ell(ctx, -3.6, -2.8, 2.0, 1.1, mix(skin, WHITE, 0.3))
    _ell(ctx, -2.0, 1.4, 1.4, 2.0, shade(skin, 0.85), outline=True, lw=lw * 0.7)

    if expr in ("smile", "shout"):
        _ell(ctx, 3.0, 3.6, 1.4, 0.9, mix(skin, (0.9, 0.4, 0.35), 0.45))

    for ex in (1.4, 5.4):
        ey = -1.2
        if eye == "dot":
            _ell(ctx, ex, ey, 1.7, 1.9, HAIR)
            _circle(ctx, ex + 0.6, ey - 0.6, 0.6, WHITE, outline=False)
        elif eye == "wide":
            _ell(ctx, ex, ey, 2.0, 2.3, WHITE, outline=True, lw=lw * 0.6)
            _circle(ctx, ex + 0.2, ey + 0.2, 1.3, HAIR, outline=False)
        elif eye == "narrow":
            _seg(ctx, (ex - 1.8, ey), (ex + 1.8, ey + 0.3), 2.0, HAIR, outline=False)
        elif eye == "sad":
            _ell(ctx, ex, ey + 0.3, 1.6, 1.4, HAIR)
            _seg(ctx, (ex - 1.8, ey - 0.4), (ex + 1.2, ey - 1.2), 0.7, HAIR, outline=False)
        elif eye == "smile":
            ctx.new_path(); ctx.arc(ex, ey + 0.5, 1.7, math.radians(200), math.radians(340))
            ctx.set_line_width(1.4); _c(ctx, HAIR); ctx.stroke()
        _seg(ctx, (ex - 2.1, brow_y - tilt * 0.6), (ex + 2.1, brow_y + tilt * 0.8), 2.2, HAIR, outline=False)

    # mũi: sống mũi và cánh mũi nhỏ
    _seg(ctx, (7.6, -0.8), (8.8, 1.6), 1.0, shade(skin, 0.72), outline=False)
    _seg(ctx, (8.8, 1.6), (7.6, 1.9), 0.9, shade(skin, 0.7), outline=False)

    mx, my = 5.6, 4.4
    if mouth in VISEME:
        shape, rx, ry = VISEME[mouth]
        if expr == "shout":
            ry *= 1.15
        if shape in ("open", "round"):
            _ell(ctx, mx, my, rx, ry, MOUTH_IN, outline=True, lw=lw * 0.6)
            if shape == "open":
                _seg(ctx, (mx - rx * 0.6, my - ry * 0.5), (mx + rx * 0.6, my - ry * 0.5), 1.0, WHITE, outline=False)
        elif shape == "wide":
            _ell(ctx, mx, my, rx, ry, MOUTH_IN, outline=True, lw=lw * 0.6)
            _seg(ctx, (mx - rx, my - 0.2), (mx - rx - 0.6, my - 1.2), 1.0, OUTLINE, outline=False)
            _seg(ctx, (mx + rx, my - 0.2), (mx + rx + 0.6, my - 1.2), 1.0, OUTLINE, outline=False)
        elif shape == "pout":
            _ell(ctx, mx + 0.5, my, rx + 0.9, ry + 0.8, LIP, outline=True, lw=lw * 0.6)
            _ell(ctx, mx + 0.5, my, rx - 0.2, ry - 0.2, MOUTH_IN)
        elif shape == "lip":
            _poly(ctx, [(mx - 2.4, my - 1.3), (mx + 2.4, my - 1.3), (mx + 2.4, my - 0.1), (mx - 2.4, my - 0.1)],
                  WHITE, lw=lw * 0.5)
            _ell(ctx, mx + 0.2, my + 0.9, 2.6, 1.3, LIP, outline=True, lw=lw * 0.6)
    else:
        ctx.new_path()
        ctx.move_to(mx - 2.0, my - 0.6 * corner)
        ctx.curve_to(mx - 0.6, my + 1.1, mx + 0.6, my + 1.1, mx + 2.0, my - 0.6 * corner)
        ctx.set_line_width(1.4); _c(ctx, OUTLINE); ctx.stroke()
    ctx.restore()


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, col)
    _seg(ctx, e, h, 6, col)
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
    return h, a[0] + a[1]


# ---------------------------------------------------------------- cờ đỏ (thu nhỏ, nằm trong khung)
def _banner(ctx, kit, ph):
    flag = hex2rgb(kit.get("mau_co", "#B71C1C"))
    x0, y0 = -44, -100
    top = (x0, -212)
    FH = 62
    _seg(ctx, (x0, y0), top, 3.5, (0.42, 0.28, 0.14))
    _circle(ctx, top[0], top[1] - 2, 3.2, ACCENT, lw=1.2)
    w = math.sin(TAU * ph) * 4
    ctx.move_to(top[0], top[1])
    ctx.curve_to(top[0] - 16, top[1] + w, top[0] - 30, top[1] - w, top[0] - 46, top[1] + w)
    ctx.line_to(top[0] - 46, top[1] + FH + w)
    ctx.curve_to(top[0] - 30, top[1] + FH - w, top[0] - 16, top[1] + FH + w, top[0], top[1] + FH)
    ctx.close_path(); _c(ctx, flag); ctx.fill_preserve()
    ctx.set_line_width(1.5); _c(ctx, OUTLINE); ctx.stroke()
    ctx.set_line_width(2.0); _c(ctx, mix(flag, WHITE, 0.2), 0.6)
    ctx.move_to(top[0] - 3, top[1] + 4); ctx.line_to(top[0] - 3, top[1] + FH - 4); ctx.stroke()
    ctx.set_line_width(1.2); _c(ctx, ACCENT)
    ctx.move_to(top[0] - 6, top[1] + 4); ctx.line_to(top[0] - 42, top[1] + 4); ctx.stroke()
    ctx.select_font_face("Noto Serif CJK SC", 0, 1)
    ctx.set_font_size(13)
    # chữ dọc đọc từ phải sang: cột đầu sát cán cờ; khi hình lật ngang (quay trái) cán cờ nằm bên trái nên đổi chỗ hai
    # cột để cột "破強敵" vẫn nằm bên phải
    flip = bool(TEXTFLIP_VERSION) and mirrored(ctx)
    for col, chars in enumerate(("破強敵", "報皇恩")):
        cx = top[0] - 14 - ((1 - col) if flip else col) * 17
        for i, ch in enumerate(chars):
            ext = ctx.text_extents(ch)
            ctx.move_to(cx - ext.width / 2, top[1] + 18 + i * 14)
            _c(ctx, GOLD); show_text_upright(ctx, ch)


# ---------------------------------------------------------------- ngựa
def _horse(ctx, kit, anim, ph):
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (6 if run else 2) * abs(s)
    amp = 34 if run else 18
    dark = shade(COAT, 0.7)

    def legs(xs, offs, col):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -78 - bob)
            kn = _pt(top, a, 36)
            f = _pt(kn, a - (30 if a > 0 else 5), 34)
            _seg(ctx, top, kn, 12, col)
            _seg(ctx, kn, f, 8, col)
            _poly(ctx, [(f[0] - 5, f[1] - 1), (f[0] + 8, f[1] - 1), (f[0] + 8, f[1] + 5), (f[0] - 5, f[1] + 5)],
                  (0.10, 0.07, 0.04), lw=1.2)

    legs((-48, 40), (0.5, 0.0), dark)
    ctx.move_to(-70, -92 - bob)
    ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7); _c(ctx, (0.1, 0.07, 0.05)); ctx.stroke()
    ctx.save(); ctx.translate(-5, -88 - bob); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    _c(ctx, COAT); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    ctx.save(); ctx.translate(-5, -74 - bob); ctx.scale(1.0, 0.2); ctx.arc(0, 0, 62, 0, math.pi); ctx.restore()
    _c(ctx, shade(COAT, 0.7), 0.8); ctx.fill()
    ctx.save(); ctx.translate(-12, -106 - bob); ctx.scale(1.0, 0.12); ctx.arc(0, 0, 40, math.pi, TAU); ctx.restore()
    _c(ctx, mix(COAT, WHITE, 0.22), 0.6); ctx.fill()
    nod = 4 * s if run else 0
    _poly(ctx, [(36, -104 - bob), (58, -144 - bob + nod), (78, -138 - bob + nod), (62, -86 - bob)], COAT)
    _poly(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)], COAT)
    _seg(ctx, (60, -144 - bob + nod), (36, -102 - bob), 6, (0.1, 0.07, 0.05), outline=False)
    _circle(ctx, 74, -136 - bob + nod, 2, (0, 0, 0), outline=False)
    legs((-38, 50), (0.0, 0.5), COAT)
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)],
          hex2rgb(kit.get("mau_co", "#B71C1C")))
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, ACCENT, outline=False)


# ---------------------------------------------------------------- người cưỡi
def _rider(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "thrust")
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = shade(cloth, 0.6)
    hip = (0, -28)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 28)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    hB, aB = _arm(ctx, sh, p["armB"], shade(cloth, 0.8), skin)
    if anim == "attack":
        _weapon_if(ctx, "spear", hB, aB, kit, 0, ph)
    knee = (hip[0] + 20, hip[1] + 2)
    _seg(ctx, hip, knee, 10, shade(pants, 0.85))
    _seg(ctx, knee, (knee[0] + 4, knee[1] + 20), 8, shade(pants, 0.8))
    _poly(ctx, [(knee[0] + 2, knee[1] + 19), (knee[0] + 10, knee[1] + 20), (knee[0] + 9, knee[1] + 24),
                (knee[0] + 1, knee[1] + 23)], (0.15, 0.10, 0.07), lw=1)
    torso = [(hip[0] - 10 * n[0], hip[1] - 10 * n[1]), (hip[0] + 10 * n[0], hip[1] + 10 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    _lit_side(ctx, [(hip[0] + 3, hip[1]), (hip[0] + 10, hip[1]), (sh[0] + 9, sh[1]), (sh[0] + 3, sh[1])], cloth)
    _poly(ctx, [(hip[0] - 8, hip[1] - 4), (hip[0] + 8, hip[1] - 4), (sh[0] + 8, sh[1] + 6), (sh[0] - 8, sh[1] + 6)],
          armor, lw=1.4)
    _seg(ctx, (hip[0] - 11, hip[1] - 2), (hip[0] + 11, hip[1] - 2), 3, ACCENT, outline=False)
    _seg(ctx, (sh[0], sh[1] + 2), (head[0], head[1] + 4), 7, shade(skin, 0.85))   # cổ
    _face(ctx, head[0], head[1], 9.5, kit, expr, mouth)
    _helmet(ctx, kit.get("mu", "conical_bronze"), head[0], head[1] - 6, kit)
    hF, aF = _arm(ctx, sh, p["armF"], cloth, skin)
    _weapon_if(ctx, "spear", hF, aF, kit, p["flash"], ph)
    kf = (hip[0] + 24, hip[1] + 20)
    _seg(ctx, hip, kf, 10, pants)
    _seg(ctx, kf, (kf[0] - 2, kf[1] + 16), 8, pants)
    _poly(ctx, [(kf[0] - 4, kf[1] + 15), (kf[0] + 5, kf[1] + 15), (kf[0] + 5, kf[1] + 19), (kf[0] - 4, kf[1] + 19)],
          (0.15, 0.10, 0.07), lw=1)


# ---------------------------------------------------------------- bust
def _bust(ctx, kit, expr, mouth, ph):
    """Cận cảnh nửa người: gốc giữa ngực, đầu r=30, tâm đầu (0, -70)."""
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    dy = 1.2 * math.sin(TAU * ph)
    _shadow(ctx, 0, 62, 56, 7, 0.22)
    ctx.save(); ctx.translate(0, dy)
    # thân: vai bo tròn, thu vào cổ
    ctx.move_to(-50, 60)
    ctx.line_to(-48, -6)
    ctx.curve_to(-48, -24, -38, -28, -20, -30)
    ctx.line_to(20, -30)
    ctx.curve_to(38, -28, 48, -24, 48, -6)
    ctx.line_to(50, 60)
    ctx.close_path()
    _c(ctx, cloth); ctx.fill_preserve(); ctx.set_line_width(3); _c(ctx, OUTLINE); ctx.stroke()
    _lit_side(ctx, [(22, -29), (40, -24), (47, -6), (49, 60), (28, 60)], cloth)
    _poly(ctx, [(-47, -8), (-44, -20), (-34, -26), (-30, -14)], mix(cloth, WHITE, 0.2), outline=False)
    # cổ: nối cằm với ngực
    _poly(ctx, [(-13, -50), (13, -50), (15, -26), (-15, -26)], shade(skin, 0.88), lw=2)
    _poly(ctx, [(-13, -50), (13, -50), (13, -42), (-13, -40)], shade(skin, 0.7), outline=False)  # bóng cằm
    # giáp ngực bo góc, cổ áo chéo
    ctx.move_to(-32, 60); ctx.line_to(-34, -4)
    ctx.curve_to(-34, -16, -26, -22, -16, -26)
    ctx.line_to(16, -26)
    ctx.curve_to(26, -22, 34, -16, 34, -4)
    ctx.line_to(32, 60); ctx.close_path()
    _c(ctx, armor); ctx.fill_preserve(); ctx.set_line_width(2.5); _c(ctx, OUTLINE); ctx.stroke()
    _lit_side(ctx, [(14, -24), (28, -16), (33, -4), (31, 60), (16, 60)], armor, 0.72)
    for yy in (-4, 12, 28, 44):
        _seg(ctx, (-33, yy), (33, yy), 1.2, shade(armor, 0.68), outline=False)
    _poly(ctx, [(-16, -27), (0, -8), (0, 2), (-20, -20)], ACCENT, lw=1.6)      # cổ áo chéo
    _poly(ctx, [(16, -27), (0, -8), (0, 2), (20, -20)], shade(ACCENT, 0.8), lw=1.6)
    _seg(ctx, (-50, 24), (50, 24), 6, ACCENT)
    _face(ctx, 0, -70, 30, kit, expr, mouth)
    ctx.save(); ctx.translate(0, -80.6); ctx.scale(2.2, 2.2)
    _helmet(ctx, kit.get("mu", "conical_bronze"), 0, -4, kit)
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- vẽ chính
def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    if view == "bust":
        _bust(ctx, kit, expr, mouth, ph)
        return
    ctx.save()
    _shadow(ctx, 0, 0, 120, 10)
    if anim in ("die", "dead"):
        p0 = pose(anim, ph)
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p0["rot"]))
        hanim, ranim = "idle", "idle"
    else:
        hanim = anim if anim in ("walk", "run", "attack") else "idle"
        ranim = anim
    _banner(ctx, kit, ph)
    _horse(ctx, kit, hanim, ph)
    ctx.save(); ctx.translate(-4, -70)
    _rider(ctx, kit, ranim, ph, expr, mouth)
    ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
