# -*- coding: utf-8 -*-
"""NV030 – Lý Thiên Bảo (Anh Lý Nam Đế), phe Vạn Xuân, năm 545–550.
Cắt giấy 2D bằng cairo. Gốc (0,0) = điểm chạm đất (view full) hoặc giữa ngực (view bust).
Ánh sáng: một nguồn từ phía trên bên trái; bóng đổ sang phải; bóng dưới chân."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, _helmet, _weapon, pose,
                        hex2rgb, shade, mix, OUTLINE)

META = {"id": "NV030", "ten": "Lý Thiên Bảo", "height": 1.0}

TAU = math.tau
MAU_NHAN_VAT = "#943126"
DEFAULT_KIT = {"id": "K06", "mu": "conical_bronze", "khien": "rattan_round",
               "mau_ao": "#A1371B", "mau_giap": "#795548", "mau_vien": "#FFD54F",
               "mau_da": "#C68E5A", "mau_co": "#B71C1C", "chu_tren_co": "Vạn Xuân"}
INK = (0.12, 0.08, 0.06)
HAIR = (0.08, 0.06, 0.05)
WHITE = (0.96, 0.94, 0.88)

# bi/bo: lông mày trong/ngoài (y); eo: độ mở mắt; lid: mí trên xệ (0..1);
# mo: độ mở miệng; corner: độ cong khóe miệng (âm = nhếch lên)
EXPR = {
    "neutral":    dict(bi=-3.6, bo=-4.6, eo=1.00, lid=0.0, mo=0.0,  corner=0.0),
    "angry":      dict(bi=-0.6, bo=-6.8, eo=0.55, lid=0.8, mo=0.5,  corner=1.2),
    "determined": dict(bi=-2.4, bo=-5.4, eo=0.72, lid=0.5, mo=0.1,  corner=0.3),
    "sad":        dict(bi=-6.6, bo=-2.6, eo=0.85, lid=0.3, mo=0.4,  corner=-1.4),
    "shout":      dict(bi=-4.6, bo=-6.6, eo=1.30, lid=0.0, mo=1.6,  corner=0.0),
    "smile":      dict(bi=-3.8, bo=-5.0, eo=0.45, lid=0.4, mo=-0.6, corner=-1.6),
    "fear":       dict(bi=-7.0, bo=-7.2, eo=1.45, lid=0.0, mo=0.9,  corner=0.0),
}


def _kit(kit):
    k = dict(DEFAULT_KIT)
    if kit:
        k.update(kit)
    return k


def _fill(ctx, pts, rgba):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.set_source_rgba(*rgba)
    ctx.fill()


def _ell(ctx, cx, cy, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(cx, cy); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _shadow(ctx, rx, dx=10):
    """Bóng đổ dưới chân: nguồn sáng trên-trái nên bóng lệch sang phải."""
    ctx.save()
    ctx.translate(dx, 0); ctx.scale(rx, rx * 0.12)
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.35)
    ctx.fill()


def _light_edge(ctx, pts, rgb):
    """Viền sáng nguồn trên-trái."""
    _seg(ctx, pts[0], pts[1], 1.4, mix(rgb, (1, 1, 1), 0.45), outline=False)


# ---------------------------------------------------------------- khuôn mặt
def _mouth(ctx, viseme, expr, skin):
    """Khẩu hình tiếng Việt, đơn vị đầu (bán kính 9.5). Kích thước tăng để đọc được khi nhỏ."""
    mx, my = 6.4, 5.0
    e = EXPR[expr]
    mo = e["mo"]
    lip = mix(skin, (0.55, 0.18, 0.16), 0.5)
    upper = shade(lip, 0.8)
    shout = expr == "shout"
    # khóe miệng: corner dương = cụp xuống (buồn/giận), âm = nhếch lên (cười)
    cy = e["corner"]
    if viseme == "X":          # môi khép, hơi lệch theo cảm xúc
        _seg(ctx, (mx - 3.0, my - cy * 0.3), (mx + 3.0, my + cy * 0.3), 1.5, INK, outline=False)
        _seg(ctx, (mx - 3.2, my - cy * 0.3 - 0.4), (mx + 3.2, my + cy * 0.3 - 0.4), 0.8, upper, outline=False)
    elif viseme == "A":        # mở rộng, lưỡi thấp
        ry = 3.6 if shout else 3.0
        _ell(ctx, mx, my, 3.1, ry + 0.5, lip)
        _ell(ctx, mx, my, 2.6, ry, INK)
        _ell(ctx, mx, my + ry * 0.45, 1.8, ry * 0.35, (0.7, 0.2, 0.2))
        _ell(ctx, mx, my - ry * 0.55, 1.9, ry * 0.25, WHITE)
    elif viseme == "E":        # mở vừa, khóe kéo ngang
        ry = 2.2 if shout else 1.9
        _ell(ctx, mx, my + mo * 0.3, 3.5, ry + 0.3, lip)
        _ell(ctx, mx, my + mo * 0.3, 3.0, ry, INK)
        _ell(ctx, mx, my + mo * 0.3 - ry * 0.5, 2.0, ry * 0.3, WHITE)
    elif viseme == "I":        # kéo rộng, mỏng
        _ell(ctx, mx, my + mo * 0.2, 4.0, 1.1, lip)
        _ell(ctx, mx, my + mo * 0.2, 3.5, 0.6, INK)
        _ell(ctx, mx, my + mo * 0.2 - 0.6, 2.4, 0.3, WHITE)
    elif viseme == "O":        # tròn
        _ell(ctx, mx, my, 2.9, 3.2, lip)
        _ell(ctx, mx, my, 2.1, 2.4, INK)
        _ell(ctx, mx, my - 1.0, 1.2, 0.5, WHITE)
    elif viseme == "U":        # chu môi nhỏ
        _ell(ctx, mx + 0.5, my, 2.2, 2.0, lip)
        _ell(ctx, mx + 0.5, my, 1.3, 1.2, INK)
    elif viseme == "F":        # răng trên chạm môi dưới
        _ell(ctx, mx, my + 0.8, 3.0, 1.3, lip)
        _poly(ctx, [(mx - 2.6, my - 0.8), (mx + 2.4, my - 0.8), (mx + 2.4, my + 0.4), (mx - 2.6, my + 0.4)],
              WHITE, outline=False)
        _seg(ctx, (mx - 2.8, my + 0.4), (mx + 2.6, my + 0.4), 0.8, INK, outline=False)
    else:
        _seg(ctx, (mx - 2.4, my), (mx + 2.4, my + mo), 1.2, INK, outline=False)


def _face(ctx, expr, viseme, skin):
    """Đầu trong hệ đơn vị đầu: tâm (0,0), bán kính 9.5. Mặt hướng sang phải."""
    e = EXPR.get(expr, EXPR["neutral"])
    # tóc phía sau và búi
    _circle(ctx, -7.4, -6.2, 3.3, HAIR, lw=1.0)
    _circle(ctx, -0.5, -0.7, 9.7, HAIR, outline=False)
    _circle(ctx, 0.4, 0.6, 8.8, skin, lw=1.4)
    _ell(ctx, -1.6, 1.4, 1.8, 2.2, shade(skin, 0.88))          # tai
    # má và hàm: bóng nhẹ phía phải (nguồn sáng trên-trái)
    _ell(ctx, 4.8, 3.2, 3.2, 2.2, shade(skin, 0.92), 0.6)
    _seg(ctx, (-3.0, -4.0), (3.0, -6.0), 1.2, mix(HAIR, (1, 1, 1), 0.2), outline=False)  # ánh tóc
    # lông mày: dày và có độ nghiêng theo cảm xúc
    _seg(ctx, (7.2, e["bi"]), (3.4, e["bo"]), 2.0, HAIR, outline=False)
    _seg(ctx, (-1.2, e["bi"] + 0.4), (-4.8, e["bo"] + 0.4), 1.7, HAIR, outline=False)
    # mắt
    for ex, ey, sc in ((5.8, -1.4, 1.35), (-1.6, -1.0, 1.1)):
        ctx.save(); ctx.translate(ex, ey); ctx.scale(sc, sc * e["eo"])
        ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
        ctx.set_source_rgba(*WHITE, 1.0); ctx.fill()
        ctx.save(); ctx.translate(ex + 0.25, ey); ctx.scale(0.75 * sc, 0.8 * sc * e["eo"])
        ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
        ctx.set_source_rgba(*INK, 1.0); ctx.fill()
        _circle(ctx, ex + 0.5, ey - 0.3, 0.3 * sc, WHITE, outline=False)
        # mí trên: đường mí cong xuống cho giận/quyết/cười
        if e["lid"] > 0:
            _seg(ctx, (ex - 1.8 * sc, ey - 0.7 * sc), (ex + 1.8 * sc, ey - 1.0 * sc - e["lid"] * 0.6),
                 1.2 + e["lid"], HAIR, outline=False)
        else:
            _seg(ctx, (ex - 1.4 * sc, ey - 1.2 * sc), (ex + 1.4 * sc, ey - 1.2 * sc), 0.6, INK, outline=False)
    # sống mũi và cánh mũi
    _seg(ctx, (8.8, -1.0), (10.0, 2.4), 1.0, shade(skin, 0.78), outline=False)
    _seg(ctx, (8.2, 3.0), (9.8, 2.9), 0.8, shade(skin, 0.7), outline=False)
    # nếp mũi-miệng khi giận/cười
    if expr in ("angry", "shout", "smile"):
        _seg(ctx, (8.4, 0.6), (7.8, 3.6), 0.6, shade(skin, 0.7), outline=False)
    # râu mép và râu cằm
    _seg(ctx, (9.0, 3.6), (5.0, 4.0), 1.8, HAIR, outline=False)
    _poly(ctx, [(4.4, 6.9), (8.8, 6.6), (7.0, 11.4)], HAIR, outline=False)
    _mouth(ctx, viseme, expr, skin)


# ---------------------------------------------------------------- người (full)
def _rider(ctx, K, anim, ph, p, hip, seated, expr, viseme):
    skin = hex2rgb(K["mau_da"]); ao = hex2rgb(K["mau_ao"])
    giap = hex2rgb(K["mau_giap"]); vien = hex2rgb(K["mau_vien"])
    mau = hex2rgb(MAU_NHAN_VAT)
    pants = shade(ao, 0.6)
    lean = p["lean"]
    bob = 0 if seated else p["bob"]
    hip = (hip[0], hip[1] - bob)
    sh = _pt(hip, 180 + lean, 30)
    hd = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        if seated:
            # chân ngồi trên lưng ngựa, gối đưa ra trước, đong đưa theo nhịp bước
            sw = 2.5 * math.sin(TAU * ph) * (1 if lg is p["legF"] else -1)
            k = (hip[0] + 18, hip[1] + 2); f = (hip[0] + 24, hip[1] + 20 + sw)
        else:
            k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col); _seg(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.0, skin, lw=1)
        return h, a[0] + a[1]

    flut = 3 * math.sin(TAU * ph) if anim != "idle" else 1.0
    _poly(ctx, [(sh[0] - 4, sh[1] + 1), (sh[0] + 3, sh[1]), (hip[0] - 12, hip[1] + 38),
                (hip[0] - 36 + flut, hip[1] + 30)], shade(mau, 0.8), lw=1.6)
    hB, aB = arm(p["armB"], shade(ao, 0.8))
    leg(p["legB"], shade(pants, 0.82))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, ao)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, giap, lw=1.4)
    for i in range(1, 4):
        t = i / 4
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 0.9, shade(giap, 0.6), outline=False)
    _circle(ctx, sh[0] - 6 * n[0] + 1, sh[1] - 2, 5.5, shade(giap, 1.1), lw=1.2)
    _light_edge(ctx, torso[0:2], ao)
    _fill(ctx, [mid, torso[1], torso[2], (sh[0], sh[1])], (0, 0, 0, 0.18))
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3.2, mau, outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(ao, 0.92), lw=1.4)
    _seg(ctx, (hip[0] - 14, hip[1] + 15), (hip[0] + 15, hip[1] + 15), 2.2, vien, outline=False)
    leg(p["legF"], pants)
    ctx.save(); ctx.translate(*hd)
    _face(ctx, expr, viseme, skin)
    # mũ gắn sát đỉnh đầu (tâm mặt -7.5 đơn vị đầu so với đầu)
    ctx.save(); ctx.translate(0, -8.6)
    _helmet(ctx, K["mu"], 0, 0, K)
    ctx.restore()
    ctx.restore()
    hF, aF = arm(p["armF"], ao)
    _weapon(ctx, "saber", hF, aF, K, 0, ph)
    return hF, aF


def _horse(ctx, K, anim, ph):
    coat = (0.36, 0.24, 0.15); dark = shade(coat, 0.72); mane = (0.12, 0.08, 0.06)
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph); bob = (5 if run else 1.8) * abs(s)
    amp = 30 if run else 14

    def leg(x, off, col):
        a = amp * math.sin(TAU * (ph + off))
        top = (x, -72 - bob); k = _pt(top, a, 36); f = _pt(k, a - 25, 34)
        _seg(ctx, top, k, 10, col); _seg(ctx, k, f, 7, col)
        # móng
        _poly(ctx, [(f[0] - 4, f[1] + 1), (f[0] + 5, f[1] + 1), (f[0] + 5, f[1] + 5), (f[0] - 4, f[1] + 5)],
              INK, lw=0.8)

    leg(-48, 0.5, dark); leg(40, 0.0, dark)
    # đuôi
    ctx.move_to(-70, -92 - bob); ctx.curve_to(-96, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7); ctx.set_source_rgba(*mane, 1); ctx.stroke()
    # thân: khối bầu dục có bóng phía dưới bên phải
    ctx.save(); ctx.translate(-5, -88 - bob); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 68, 0, TAU); ctx.restore()
    ctx.set_source_rgba(*coat, 1); ctx.fill_preserve(); ctx.set_line_width(2)
    ctx.set_source_rgba(*OUTLINE, 1); ctx.stroke()
    _seg(ctx, (-40, -116 - bob), (30, -112 - bob), 3, shade(coat, 1.25), outline=False)  # ánh lưng
    _seg(ctx, (-30, -84 - bob), (30, -80 - bob), 6, dark, outline=False)                 # bóng bụng
    # cổ, bờm, đầu
    nod = 4 * s if run else 0
    _poly(ctx, [(40, -100 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], coat)
    _seg(ctx, (44, -102 - bob), (62, -142 - bob + nod), 5, mane, outline=False)           # bờm
    _poly(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)], coat)
    _seg(ctx, (60, -144 - bob + nod), (36, -102 - bob), 6, mane, outline=False)
    _circle(ctx, 76, -136 - bob + nod, 1.8, INK, outline=False)                         # mắt ngựa
    _seg(ctx, (84, -126 - bob + nod), (94, -124 - bob + nod), 1.2, dark, outline=False)  # mũi
    leg(-38, 0.0, coat); leg(50, 0.5, coat)
    trim = hex2rgb(K["mau_vien"])
    _poly(ctx, [(-28, -110 - bob), (22, -110 - bob), (18, -94 - bob), (-24, -94 - bob)], hex2rgb(K["mau_co"]))
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, trim, outline=False)
    return -110 - bob


def _full(ctx, K, anim, ph, expr, viseme):
    mounted = anim not in ("die", "dead")
    p = pose(anim, ph, "slash" if anim == "attack" else "walk")
    _shadow(ctx, 82 if mounted else 42)
    ctx.save()
    if mounted:
        ctx.save(); _horse(ctx, K, anim, ph); ctx.restore()
        ctx.save(); ctx.translate(-4, -106)
        _rider(ctx, K, anim, ph, p, (0, -28), True, expr, viseme)
        ctx.restore()
    else:
        if p["rot"]:
            ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
        _rider(ctx, K, anim, ph, p, (0, -50), False, expr, viseme)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, K, ph, expr, viseme):
    skin = hex2rgb(K["mau_da"]); ao = hex2rgb(K["mau_ao"])
    giap = hex2rgb(K["mau_giap"]); vien = hex2rgb(K["mau_vien"])
    mau = hex2rgb(MAU_NHAN_VAT)
    br = 1.2 * math.sin(TAU * ph)
    ctx.save(); ctx.translate(0, br)
    _poly(ctx, [(-56, -18), (-40, -22), (-44, 44), (-64, 44)], shade(ao, 0.85), lw=2.2)
    _poly(ctx, [(40, -22), (56, -18), (64, 44), (44, 44)], shade(ao, 0.7), lw=2.2)
    _circle(ctx, -54, 46, 6, skin, lw=1.5)
    _circle(ctx, 54, 46, 6, shade(skin, 0.8), lw=1.5)
    _poly(ctx, [(-9, -46), (9, -46), (10, -30), (-10, -30)], shade(skin, 0.9), lw=1.5)
    _poly(ctx, [(-40, -36), (-22, -44), (22, -44), (40, -36), (58, -24), (60, 60), (-60, 60), (-58, -24)], ao, lw=2.5)
    for y in range(-14, 60, 13):
        _seg(ctx, (-56, y), (56, y + 2), 1.6, shade(giap, 0.65), outline=False)
    _poly(ctx, [(-14, -44), (0, -20), (14, -44)], vien, lw=1.2)
    _circle(ctx, -46, -30, 15, giap, lw=2.2)
    _circle(ctx, 46, -30, 15, shade(giap, 0.82), lw=2.2)
    _light_edge(ctx, [(-40, -44), (-22, -44)], giap)
    _poly(ctx, [(-50, -30), (-30, -28), (-36, 60), (-68, 60)], shade(mau, 0.9), lw=2.2)
    _seg(ctx, (-60, 24), (60, 24), 6, mau, outline=False)
    _seg(ctx, (-60, 22), (60, 22), 1.2, vien, outline=False)
    _fill(ctx, [(4, -30), (54, -30), (60, 60), (4, 60)], (0, 0, 0, 0.2))
    ctx.save(); ctx.translate(0, -56 + br * 0.5); ctx.scale(3.4, 3.4)
    _face(ctx, expr, viseme, skin)
    ctx.save(); ctx.translate(0, -8.6)
    _helmet(ctx, K["mu"], 0, 0, K)
    ctx.restore()
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc chạm đất. view="bust": cận cảnh, gốc giữa ngực.
    anim: idle | walk | run | attack | die | dead ; expr: neutral | angry | determined |
    sad | shout | smile | fear ; mouth: X | A | E | I | O | U | F."""
    K = _kit(kit)
    if expr not in EXPR:
        expr = "neutral"
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, K, ph, expr, mouth)
    else:
        _full(ctx, K, anim, ph, expr, mouth)
    ctx.restore()
