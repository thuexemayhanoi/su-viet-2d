# -*- coding: utf-8 -*-
"""NV077 - Hoàng tử Chiêu Văn (Đại Việt, nhà Lý, 1077).
Tướng trẻ, giáp đỏ tươi, mũ đồng nón, khiên mây, kiếm, cưỡi ngựa.
Ánh sáng từ phía trên-trái (buổi trưa); mặt tối đổ về phía phải-dưới; có bóng dưới chân."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        pose, draw_human, draw_horse)

META = {"id": "NV077", "ten": "Hoàng tử Chiêu Văn", "height": 1.0}

TAU = math.tau
CHAR_RED = (0.753, 0.224, 0.169)       # #C0392B - màu nhận diện nhân vật
INK = (0.12, 0.08, 0.06)
TEETH = (0.97, 0.95, 0.88)
HAIR = (0.08, 0.06, 0.05)
LIP = (0.55, 0.22, 0.18)
MOUTH_IN = (0.30, 0.08, 0.08)
WHITE = (0.98, 0.97, 0.94)
SHADOW = (0.10, 0.07, 0.05)

KIT_DEFAULT = {
    "mu": "conical_bronze", "khien": "rattan_round",
    "mau_ao": "#C62828", "mau_giap": "#8D6E63", "mau_vien": "#FFD600",
    "mau_da": "#C68E5A", "mau_co": "#FFD600",
}

# slant (>0 đuôi lông trong xệ xuống), lift (<0 nhướng), eye (độ mở mắt),
# lid (>0 mí sụp che mắt), corner (>0 khóe miệng nhếch, <0 trễ)
EXPR = {
    "neutral":    dict(slant=0.0,  lift=0.0,  eye=1.00, lid=0.0,  corner=0.0),
    "angry":      dict(slant=0.9,  lift=0.2,  eye=0.70, lid=0.40, corner=-0.5),
    "determined": dict(slant=0.45, lift=0.0,  eye=0.85, lid=0.25, corner=-0.1),
    "sad":        dict(slant=-0.8, lift=0.2,  eye=0.85, lid=0.15, corner=-0.9),
    "shout":      dict(slant=0.5,  lift=-0.5, eye=1.25, lid=0.0,  corner=-0.2),
    "smile":      dict(slant=-0.1, lift=0.0,  eye=0.55, lid=0.35, corner=1.0),
    "fear":       dict(slant=-0.7, lift=-0.8, eye=1.30, lid=0.0,  corner=-0.3),
}

# khẩu hình tiếng Việt: (độ rộng, độ mở) theo đơn vị bán kính đầu R
VISEME = {
    "X": (0.20, 0.00),   # ngậm: m, b, p
    "A": (0.24, 0.50),   # a, ă, â (há rộng, dọc)
    "E": (0.34, 0.20),   # e, ê (ngang, mở vừa)
    "I": (0.40, 0.06),   # i, y (kéo ngang, gần khép)
    "O": (0.12, 0.40),   # o, ô, ơ (tròn, cao, hẹp)
    "U": (0.09, 0.14),   # u, ư (chu môi, rất hẹp)
    "F": (0.24, 0.10),   # ph, v (môi dưới chạm răng trên)
}


def _kit(kit):
    k = dict(KIT_DEFAULT)
    k.update(kit or {})
    return k


def _fill(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _lit_poly(ctx, pts, base, dark, dx=-5.0, dy=-6.0, lw=2.0):
    """Mảng phẳng có khối: vùng phải-dưới tối, vùng trái-trên sáng (nguồn sáng trên-trái)."""
    _poly(ctx, pts, dark, outline=False)
    ctx.save()
    _path(ctx, pts)
    ctx.clip()
    _poly(ctx, [(x + dx, y + dy) for x, y in pts], base, outline=False)
    ctx.restore()
    _path(ctx, pts)
    ctx.set_line_width(lw)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()


def _lit_circle(ctx, cx, cy, r, base, dark, dx=-0.30, dy=-0.34, lw=2.0):
    """Hình tròn có bóng khuyết phải-dưới (crescent) rõ."""
    ctx.arc(cx, cy, r, 0, TAU)
    _fill(ctx, dark)
    ctx.save()
    ctx.arc(cx, cy, r, 0, TAU)
    ctx.clip()
    ctx.arc(cx + dx * r, cy + dy * r, r * 1.04, 0, TAU)
    _fill(ctx, base)
    ctx.restore()
    ctx.arc(cx, cy, r, 0, TAU)
    ctx.set_line_width(lw)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()


def _ground(ctx, rx, dx=0.0):
    """Bóng đổ dưới chân: ellipse mềm (nhiều lớp mờ dần), lệch về phải-dưới."""
    for i, (k, a) in enumerate(((1.0, 0.14), (0.8, 0.14), (0.6, 0.16))):
        ctx.save()
        ctx.translate(dx + 3 * i * 0.2, 1)
        ctx.scale(rx * k, 6 * k)
        ctx.arc(0, 0, 1, 0, TAU)
        ctx.restore()
        _fill(ctx, SHADOW, a)


# ---------------------------------------------------------------- khuôn mặt
def _mouth(ctx, cx, cy, R, vis, corner, shout, feat=1.0):
    w, op = VISEME.get(vis, VISEME["X"])
    w *= R * feat
    op *= R * feat
    if shout:
        w = max(w, 0.22 * R * feat)
        op = max(op, 0.46 * R * feat)
    yc = cy - corner * 0.1 * R
    L, Rt = (cx - w, yc), (cx + w, yc)
    lw_lip = max(1.6, 0.13 * R * feat)
    if op < 0.02 * R:  # môi khép (ngậm): đường môi dày, hơi cong theo khóe
        ctx.move_to(*L)
        ctx.curve_to(cx - w * 0.3, yc + corner * 0.02 * R, cx + w * 0.3, yc + corner * 0.02 * R, *Rt)
        ctx.set_line_width(lw_lip)
        ctx.set_source_rgb(*LIP)
        ctx.stroke()
        return
    # hốc miệng: môi trên cong, môi dưới cong sâu
    ctx.move_to(*L)
    ctx.curve_to(cx - w * 0.3, yc - 0.06 * R, cx + w * 0.3, yc - 0.06 * R, *Rt)
    ctx.curve_to(cx + w * 0.7, cy + op, cx - w * 0.7, cy + op, *L)
    ctx.close_path()
    _fill(ctx, MOUTH_IN)
    if vis == "F":
        _poly(ctx, [(cx - w * 0.8, yc + 0.01 * R), (cx + w * 0.8, yc + 0.01 * R),
                    (cx + w * 0.8, yc + 0.13 * R), (cx - w * 0.8, yc + 0.13 * R)], TEETH, outline=False)
    elif op > 0.2 * R:  # răng trên lộ ra
        _poly(ctx, [(cx - w * 0.7, yc + 0.01 * R), (cx + w * 0.7, yc + 0.01 * R),
                    (cx + w * 0.7, yc + 0.11 * R), (cx - w * 0.7, yc + 0.11 * R)], TEETH, outline=False)
    if vis == "U":  # chu môi: viền môi trên sáng hơn
        ctx.move_to(*L)
        ctx.curve_to(cx - w * 0.3, yc - 0.06 * R, cx + w * 0.3, yc - 0.06 * R, *Rt)
        ctx.set_line_width(max(1.0, 0.07 * R * feat))
        ctx.set_source_rgb(*LIP)
        ctx.stroke()


def _eye(ctx, x, ey, R, e, feat, skin):
    """Mắt: lòng trắng, đồng tử nhìn về phía trước, phản quang, mí cong."""
    ew = 0.17 * R * feat
    eh = ew * max(0.25, e["eye"])
    ctx.save()
    ctx.translate(x, ey)
    ctx.scale(1.0, max(0.25, e["eye"]))
    ctx.arc(0, 0, ew, 0, TAU)
    ctx.restore()
    _fill(ctx, WHITE)
    ctx.set_line_width(max(0.8, 0.05 * R))
    ctx.set_source_rgb(*INK)
    ctx.stroke_preserve()
    ctx.new_path()
    _circle(ctx, x + 0.04 * R * feat, ey + 0.01 * R, ew * 0.58, INK, outline=False)
    _circle(ctx, x + 0.01 * R, ey - 0.03 * R, ew * 0.22, (1, 1, 1), outline=False)
    # mí trên: cung cong, sụp xuống khi lid > 0
    lid = e["lid"]
    top = ey - eh - 0.02 * R
    drop = lid * 0.22 * R
    ctx.move_to(x - ew - 0.02 * R, ey - 0.02 * R)
    ctx.curve_to(x - ew * 0.5, top + drop * 0.2, x + ew * 0.5, top + drop * 0.2, x + ew + 0.02 * R, ey - 0.02 * R)
    ctx.set_line_width(max(1.2, 0.07 * R * feat))
    ctx.set_source_rgb(*INK)
    ctx.stroke()
    if lid > 0.01:  # phần mí sụp bằng da, cong theo mắt
        ctx.move_to(x - ew - 0.02 * R, ey - 0.02 * R)
        ctx.curve_to(x - ew * 0.5, top + drop * 0.2, x + ew * 0.5, top + drop * 0.2, x + ew + 0.02 * R, ey - 0.02 * R)
        ctx.line_to(x + ew + 0.02 * R, ey - eh - 0.03 * R)
        ctx.line_to(x - ew - 0.02 * R, ey - eh - 0.03 * R)
        ctx.close_path()
        _fill(ctx, skin)


def _face(ctx, hx, hy, R, expr, mouth, skin, feat=1.0):
    """Mắt, lông mày, mũi, nếp mũi-miệng, miệng trên đầu bán kính R (tâm hx, hy)."""
    e = EXPR.get(expr, EXPR["neutral"])
    ey = hy + 0.02 * R
    by = hy - 0.28 * R + e["lift"] * 0.1 * R
    s = e["slant"]
    lw_brow = max(1.6, 0.16 * R * feat)
    shade_skin = shade(skin, 0.72)
    # má (hồng nhạt)
    _circle(ctx, hx + 0.30 * R, hy + 0.30 * R, 0.20 * R, mix(skin, (0.9, 0.4, 0.3), 0.25), outline=False)
    # bóng mặt phải (khối đầu)
    ctx.arc(hx + 0.46 * R, hy, 0.5 * R, -1.0, 0.9)
    ctx.set_line_width(max(1.2, 0.08 * R))
    ctx.set_source_rgba(shade_skin[0], shade_skin[1], shade_skin[2], 0.45)
    ctx.stroke()
    for x in (hx + 0.12 * R, hx + 0.42 * R):
        _eye(ctx, x, ey, R, e, feat, skin)
        # lông mày đậm, nghiêng theo cảm xúc
        _seg(ctx, (x - 0.24 * R, by - s * 0.14 * R), (x + 0.22 * R, by + s * 0.14 * R),
             lw_brow, HAIR, outline=False)
    # sống mũi (sáng bên trái, tối bên phải) và cánh mũi
    _seg(ctx, (hx + 0.50 * R, hy + 0.04 * R), (hx + 0.58 * R, hy + 0.26 * R),
         max(1.4, 0.10 * R), shade_skin, outline=False)
    _seg(ctx, (hx + 0.43 * R, hy + 0.27 * R), (hx + 0.61 * R, hy + 0.28 * R),
         max(1.3, 0.09 * R), shade_skin, outline=False)
    # nếp mũi-miệng (cười/quyết) rõ hơn khi khóe miệng nhếch
    if e["corner"] > 0.3:
        _seg(ctx, (hx + 0.56 * R, hy + 0.30 * R), (hx + 0.62 * R, hy + 0.44 * R),
             max(1.0, 0.06 * R), shade_skin, outline=False)
    _mouth(ctx, hx + 0.40 * R, hy + 0.46 * R, R, mouth, e["corner"], expr == "shout", feat)


# ---------------------------------------------------------------- toàn thân
def _face_standing(ctx, k, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    hip = (0, -50 - p["bob"])
    sh = _pt(hip, 180 + p["lean"], 30)
    hd = _pt(sh, 180 + p["lean"], 12)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    _face(ctx, hd[0], hd[1], 9.5, expr, mouth, hex2rgb(k["mau_da"]), feat=1.25)
    ctx.restore()


def _face_mounted(ctx, k, anim, ph, expr, mouth):
    """Khuôn mặt người cưỡi: tọa độ khớp với draw_horse (rider ngồi)."""
    run = anim in ("run", "attack")
    bob = (6 if run else 2) * abs(math.sin(TAU * ph))
    lean = pose("attack" if anim == "attack" else "idle", ph, "slash")["lean"]
    sh = _pt((0, -28), 180 + lean, 30)
    hd = _pt(sh, 180 + lean, 12)
    ctx.save()
    ctx.translate(-4, -70 - bob)
    _face(ctx, hd[0], hd[1], 9.5, expr, mouth, hex2rgb(k["mau_da"]), feat=1.45)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, k, expr, mouth):
    cloth = hex2rgb(k["mau_ao"])
    armor = mix(cloth, CHAR_RED, 0.4)
    trim = hex2rgb(k["mau_vien"])
    skin = hex2rgb(k["mau_da"])
    metal = mix(hex2rgb(k["mau_giap"]), (0.8, 0.6, 0.2), 0.45)

    # bóng đổ mềm, trong suốt, lệch phải-dưới (không phải đĩa đặc)
    for j, (rr, a) in enumerate(((86, 0.10), (80, 0.12), (72, 0.14))):
        ctx.save()
        ctx.translate(8 + j, 6 + j * 0.5)
        ctx.scale(1.0, 0.55)
        ctx.arc(0, -10, rr, 0, TAU)
        ctx.restore()
        _fill(ctx, SHADOW, a)
    # cổ (bóng cằm đổ xuống)
    _lit_poly(ctx, [(-13, -44), (13, -44), (13, -58), (-13, -58)], skin, shade(skin, 0.6), lw=1.5)
    # thân áo
    _lit_poly(ctx, [(-72, 0), (72, 0), (68, -26), (44, -42), (-44, -42), (-68, -26)],
              cloth, shade(cloth, 0.55))
    # giáp ngực, các dải giáp
    _lit_poly(ctx, [(-42, -38), (42, -38), (38, -4), (-38, -4)], armor, shade(armor, 0.55), lw=2.0)
    for i in range(1, 4):
        y = -38 + i * 8.5
        _seg(ctx, (-40, y), (40, y), 1.5, shade(trim, 0.8), outline=False)
    _seg(ctx, (-42, -40), (42, -40), 4, trim)
    _seg(ctx, (-38, -4), (38, -4), 3, trim, outline=False)
    # vai giáp
    _lit_circle(ctx, -56, -30, 14, armor, shade(armor, 0.55))
    _lit_circle(ctx, 56, -30, 14, armor, shade(armor, 0.55))
    _seg(ctx, (-56, -30), (-56, -22), 2, trim, outline=False)
    _seg(ctx, (56, -30), (56, -22), 2, trim, outline=False)

    # tóc hai bên (mai tóc, tóc mai)
    _poly(ctx, [(-31, -90), (-25, -90), (-23, -62), (-27, -54), (-32, -62)], HAIR, lw=1.2)
    _poly(ctx, [(31, -90), (25, -90), (24, -66), (29, -58)], HAIR, lw=1.2)
    # đầu, bóng phải-dưới
    _lit_circle(ctx, 0, -74, 30, skin, shade(skin, 0.68))
    # mũ nón đồng + bóng dưới vành
    _poly(ctx, [(-34, -92), (34, -92), (0, -128)], metal, lw=2.0)
    _poly(ctx, [(2, -92), (34, -92), (0, -128)], shade(metal, 0.7), outline=False)
    _poly(ctx, [(-30, -92), (30, -92), (30, -88), (-30, -88)], shade(metal, 0.45), outline=False)
    _seg(ctx, (-36, -92), (36, -92), 4, trim)
    _circle(ctx, 0, -130, 3.5, trim, lw=1.5)
    _seg(ctx, (-9, -110), (7, -110), 2, shade(metal, 1.15), outline=False)

    _face(ctx, 0, -74, 30, expr, mouth, skin, feat=1.0)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất (100 đơn vị = 1,8 m), mặt quay sang phải.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
    anim: idle | walk | run | attack | die | dead; expr và mouth theo quy ước của series."""
    k = _kit(kit)
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VISEME:
        mouth = "X"
    ph = float(ph) % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, k, expr, mouth)
    elif anim in ("die", "dead"):
        _ground(ctx, 60, dx=6)
        draw_human(ctx, k, "sword_shield", anim, ph, 1.0, cape=True)
        _face_standing(ctx, k, anim, ph, expr, mouth)
    else:
        _ground(ctx, 70, dx=8)
        draw_horse(ctx, k, anim, ph, rider_unit="sword_shield")
        _face_mounted(ctx, k, anim, ph, expr, mouth)
    ctx.restore()
