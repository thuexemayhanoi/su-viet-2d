# -*- coding: utf-8 -*-
"""NV095 – Trần Quốc Toản (Hoài Văn hầu, 1282–1284).
Thiếu niên cưỡi ngựa hạt dẻ, cầm giáo, cờ đỏ 'Phá cường địch, báo hoàng ân'.
Kiểu cắt giấy 2D bằng cairo. Chỉ dùng math và engine.rig. Không đọc file, không ngẫu nhiên.
Nguồn sáng: trên-trái (cố định cho mọi bóng đổ và mảng sáng/tối)."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix,
                        OUTLINE, pose, _helmet, _weapon)

META = {"id": "NV095", "ten": "Trần Quốc Toản", "height": 0.9}

TAU = math.tau
ACCENT = hex2rgb("#E67E22")
COAT = (0.45, 0.28, 0.15)
HAIR = (0.07, 0.05, 0.04)
MOUTH_IN = (0.22, 0.07, 0.06)
LIP = (0.62, 0.30, 0.24)
WHITE = (0.96, 0.94, 0.90)
GOLD = (1, 0.92, 0.55)
LIGHT_DIR = (-0.6, -0.8)   # hướng ánh sáng (trên-trái), dùng cho mọi bóng đổ

# expr -> (độ cao lông mày, độ nghiêng lông mày, kiểu mắt, độ cong khóe miệng)
EXPR = {
    "neutral":    (-5.2, 0.0, "dot", 0.0),
    "angry":      (-5.8, 2.6, "narrow", -0.8),
    "determined": (-5.4, 1.4, "narrow", 0.0),
    "sad":        (-4.6, -2.6, "sad", -1.2),
    "shout":      (-6.4, 0.0, "wide", 0.0),
    "smile":      (-5.5, 0.4, "smile", 1.2),
    "fear":       (-6.6, -1.6, "wide", -0.4),
}
# viseme -> (dạng miệng, rx, ry); kích thước đủ lớn để đọc ở cỡ nhỏ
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
    """Bóng đổ dưới chân: lệch nhẹ về phải-dưới so với nguồn trên-trái."""
    ctx.save(); ctx.translate(x - LIGHT_DIR[0] * 2, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgba(0, 0, 0, a); ctx.fill()


def _lit_side(ctx, pts, base, amt=0.78):
    """Khối tối phía phải (đối diện nguồn sáng), không viền."""
    _poly(ctx, pts, shade(base, amt), outline=False)


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, cx, cy, R, kit, expr="neutral", mouth="X"):
    """Đầu trong hệ đơn vị r=10, co giãn theo R, gốc tại (cx, cy)."""
    k = R / 10.0
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    lw = 2.0 / k
    brow_y, tilt, eye, corner = EXPR.get(expr, EXPR["neutral"])
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)

    # tóc sau + búi tóc phía sau đầu
    _circle(ctx, -6.8, -5.0, 5.2, HAIR, lw=lw)
    _circle(ctx, 6.5, -8.2, 2.6, HAIR, lw=lw * 0.8)                   # búi tóc sau gáy
    _circle(ctx, 0, 0, 10, skin, lw=lw)                               # mặt
    # tóc đỉnh đầu: dải tóc ôm trán, để lộ trán và thái dương
    _poly(ctx, _arcpts(0, 0, 10.4, 160, 350) + _arcpts(0, 0, 8.2, 350, 160),
          HAIR, lw=lw * 0.7)
    _poly(ctx, [(-8.6, -3.2), (-6.0, -6.6), (-2.2, -4.8), (0.8, -7.4), (3.6, -5.2),
                (2.0, -3.8), (-1.6, -4.2), (-5.2, -1.2)], HAIR, lw=lw * 0.5)
    # tóc mai rũ hai bên (nhận dạng nhân vật)
    _seg(ctx, (-8.4, -2.0), (-8.8, 2.2), 1.6, HAIR, outline=False)
    # bóng đổ mặt: nguồn trên-trái, vùng phải-dưới tối
    ctx.set_line_width(1.6); _c(ctx, shade(skin, 0.78))
    ctx.arc(0, 0, 9.0, math.radians(-20), math.radians(120)); ctx.stroke()
    _ell(ctx, -4.0, -2.8, 2.0, 1.1, mix(skin, WHITE, 0.3))            # điểm sáng trán
    _ell(ctx, -1.2, 1.2, 1.5, 2.0, shade(skin, 0.85), outline=True, lw=lw * 0.7)   # tai

    if expr in ("smile", "shout"):
        _ell(ctx, 3.8, 3.4, 1.4, 0.9, mix(skin, (0.9, 0.4, 0.35), 0.45))     # má hồng

    for ex in (2.0, 5.6):
        ey = -1.4
        if eye == "dot":
            _ell(ctx, ex, ey, 1.8, 1.9, HAIR)
            _circle(ctx, ex + 0.6, ey - 0.6, 0.6, WHITE, outline=False)
        elif eye == "wide":
            _ell(ctx, ex, ey, 2.1, 2.3, WHITE, outline=True, lw=lw * 0.6)
            _circle(ctx, ex + 0.2, ey + 0.2, 1.4, HAIR, outline=False)
        elif eye == "narrow":
            _seg(ctx, (ex - 1.8, ey), (ex + 1.8, ey + 0.3), 2.0, HAIR, outline=False)
        elif eye == "sad":
            _ell(ctx, ex, ey + 0.3, 1.7, 1.4, HAIR)
            _seg(ctx, (ex - 1.8, ey - 0.4), (ex + 1.2, ey - 1.2), 0.7, HAIR, outline=False)
        elif eye == "smile":
            ctx.new_path(); ctx.arc(ex, ey + 0.5, 1.8, math.radians(200), math.radians(340))
            ctx.set_line_width(1.4); _c(ctx, HAIR); ctx.stroke()
        # lông mày dày, nghiêng theo cảm xúc
        _seg(ctx, (ex - 2.2, brow_y - tilt * 0.6), (ex + 2.2, brow_y + tilt * 0.8), 2.2, HAIR, outline=False)

    _seg(ctx, (8.4, -1.0), (9.5, 1.2), 1.0, shade(skin, 0.72), outline=False)   # mũi

    mx, my = 6.0, 3.8
    if mouth in VISEME:
        shape, rx, ry = VISEME[mouth]
        if expr == "shout":
            ry *= 1.15
        if shape in ("open", "round"):
            _ell(ctx, mx, my, rx, ry, MOUTH_IN, outline=True, lw=lw * 0.6)
            if shape == "open":                                  # răng trên
                _seg(ctx, (mx - rx * 0.6, my - ry * 0.5), (mx + rx * 0.6, my - ry * 0.5), 1.0, WHITE, outline=False)
        elif shape == "wide":
            _ell(ctx, mx, my, rx, ry, MOUTH_IN, outline=True, lw=lw * 0.6)
            _seg(ctx, (mx - rx, my - 0.2), (mx - rx - 0.6, my - 1.2), 1.0, OUTLINE, outline=False)
            _seg(ctx, (mx + rx, my - 0.2), (mx + rx + 0.6, my - 1.2), 1.0, OUTLINE, outline=False)
        elif shape == "pout":                                    # u: môi chu tròn
            _ell(ctx, mx + 0.5, my, rx + 0.9, ry + 0.8, LIP, outline=True, lw=lw * 0.6)
            _ell(ctx, mx + 0.5, my, rx - 0.2, ry - 0.2, MOUTH_IN)
        elif shape == "lip":                                     # f/v: răng trên chạm môi dưới
            _poly(ctx, [(mx - 2.4, my - 1.3), (mx + 2.4, my - 1.3), (mx + 2.4, my - 0.1), (mx - 2.4, my - 0.1)],
                  WHITE, lw=lw * 0.5)
            _ell(ctx, mx + 0.2, my + 0.9, 2.6, 1.3, LIP, outline=True, lw=lw * 0.6)
    else:  # X: ngậm môi (m, b, p), khóe miệng theo cảm xúc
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


# ---------------------------------------------------------------- cờ đỏ
def _banner(ctx, kit, ph):
    flag = hex2rgb(kit.get("mau_co", "#B71C1C"))
    x0, y0 = -44, -110
    top = (x0, -262)
    _seg(ctx, (x0, y0), top, 3.5, (0.42, 0.28, 0.14))
    w = math.sin(TAU * ph) * 5
    ctx.move_to(top[0], top[1])
    ctx.curve_to(top[0] - 18, top[1] + w, top[0] - 34, top[1] - w, top[0] - 52, top[1] + w)
    ctx.line_to(top[0] - 52, top[1] + 80 + w)
    ctx.curve_to(top[0] - 34, top[1] + 80 - w, top[0] - 18, top[1] + 80 + w, top[0], top[1] + 80)
    ctx.close_path(); _c(ctx, flag); ctx.fill_preserve()
    ctx.set_line_width(1.5); _c(ctx, OUTLINE); ctx.stroke()
    # dải sáng trên-trái của cờ (nguồn trên-trái)
    ctx.set_line_width(2.0); _c(ctx, mix(flag, WHITE, 0.2), 0.6)
    ctx.move_to(top[0] - 3, top[1] + 4); ctx.line_to(top[0] - 3, top[1] + 74); ctx.stroke()
    ctx.set_line_width(1.2); _c(ctx, ACCENT)
    ctx.move_to(top[0] - 6, top[1] + 4); ctx.line_to(top[0] - 46, top[1] + 4); ctx.stroke()
    # chữ Hán lớn hơn để đọc ở toàn cảnh
    ctx.select_font_face("Noto Serif CJK SC", 0, 1)
    ctx.set_font_size(18)
    for col, chars in enumerate(("破強敵", "報皇恩")):
        cx = top[0] - 16 - col * 20
        for i, ch in enumerate(chars):
            ext = ctx.text_extents(ch)
            ctx.move_to(cx - ext.width / 2, top[1] + 20 + i * 19)
            _c(ctx, GOLD); ctx.show_text(ch)
    ctx.set_font_size(14)
    ext = ctx.text_extents("陳")
    ctx.move_to(top[0] - 28 - ext.width / 2, top[1] + 74)
    _c(ctx, GOLD); ctx.show_text("陳")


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
                  (0.10, 0.07, 0.04), lw=1.2)           # móng

    legs((-48, 40), (0.5, 0.0), dark)
    ctx.move_to(-70, -92 - bob)                          # đuôi
    ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7); _c(ctx, (0.1, 0.07, 0.05)); ctx.stroke()
    # thân: ellipse + khối tối dưới bụng (nguồn trên-trái)
    ctx.save(); ctx.translate(-5, -88 - bob); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    _c(ctx, COAT); ctx.fill_preserve(); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    ctx.save(); ctx.translate(-5, -74 - bob); ctx.scale(1.0, 0.2); ctx.arc(0, 0, 62, 0, math.pi); ctx.restore()
    _c(ctx, shade(COAT, 0.7), 0.8); ctx.fill()
    ctx.save(); ctx.translate(-12, -106 - bob); ctx.scale(1.0, 0.12); ctx.arc(0, 0, 40, math.pi, TAU); ctx.restore()
    _c(ctx, mix(COAT, WHITE, 0.22), 0.6); ctx.fill()
    nod = 4 * s if run else 0
    # cổ nối thân và đầu
    _poly(ctx, [(36, -104 - bob), (58, -144 - bob + nod), (78, -138 - bob + nod), (62, -86 - bob)], COAT)
    _poly(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)], COAT)
    _seg(ctx, (60, -144 - bob + nod), (36, -102 - bob), 6, (0.1, 0.07, 0.05), outline=False)   # bờm
    _circle(ctx, 74, -136 - bob + nod, 2, (0, 0, 0), outline=False)
    legs((-38, 50), (0.0, 0.5), COAT)
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)],
          hex2rgb(kit.get("mau_co", "#B71C1C")))
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, ACCENT, outline=False)


# ---------------------------------------------------------------- người cưỡi (toàn thân)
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
        _weapon(ctx, "spear", hB, aB, kit, 0, ph)
    knee = (hip[0] + 20, hip[1] + 2)                     # đùi xa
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
    _face(ctx, head[0], head[1], 9.5, kit, expr, mouth)
    _helmet(ctx, kit.get("mu", "conical_bronze"), head[0], head[1] - 6, kit)
    hF, aF = _arm(ctx, sh, p["armF"], cloth, skin)
    _weapon(ctx, "spear", hF, aF, kit, p["flash"], ph)
    kf = (hip[0] + 24, hip[1] + 20)                      # đùi gần
    _seg(ctx, hip, kf, 10, pants)
    _seg(ctx, kf, (kf[0] - 2, kf[1] + 16), 8, pants)
    _poly(ctx, [(kf[0] - 4, kf[1] + 15), (kf[0] + 5, kf[1] + 15), (kf[0] + 5, kf[1] + 19), (kf[0] - 4, kf[1] + 19)],
          (0.15, 0.10, 0.07), lw=1)


# ---------------------------------------------------------------- bust
def _bust(ctx, kit, expr, mouth, ph):
    """Cận cảnh nửa người: gốc giữa ngực, đầu r=30, tâm đầu (0, -62)."""
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    dy = 1.2 * math.sin(TAU * ph)
    _shadow(ctx, 0, 62, 56, 7, 0.22)
    ctx.save(); ctx.translate(0, dy)
    _poly(ctx, [(-11, -40), (11, -40), (12, -20), (-12, -20)], shade(skin, 0.82), lw=2)   # cổ, tối dưới cằm
    _poly(ctx, [(-44, -22), (-26, -30), (26, -30), (44, -22), (50, 60), (-50, 60)], cloth, lw=3)
    _lit_side(ctx, [(18, -28), (42, -20), (48, 60), (24, 60)], cloth)                     # khối tối phải
    _poly(ctx, [(-44, -22), (-26, -30), (-22, -20), (-40, -12)], mix(cloth, WHITE, 0.18), outline=False)  # sáng vai trái
    _poly(ctx, [(-30, -24), (30, -24), (34, 10), (-34, 10)], armor, lw=2.5)
    _seg(ctx, (-48, 14), (48, 14), 6, ACCENT)
    _seg(ctx, (-36, -2), (36, -2), 1.2, shade(armor, 0.7), outline=False)
    _face(ctx, 0, -62, 30, kit, expr, mouth)
    # mũ ôm đỉnh đầu: đáy mũ đè nhẹ lên tóc (đỉnh đầu y = -92), bóng mũ đổ xuống trán
    _poly(ctx, [(-22, -86), (22, -86), (20, -92), (-20, -92)], shade(HAIR, 1.0), outline=False)
    ctx.save(); ctx.translate(0, -72.6); ctx.scale(2.2, 2.2)
    _helmet(ctx, kit.get("mu", "conical_bronze"), 0, -4, kit)
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- vẽ chính
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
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
