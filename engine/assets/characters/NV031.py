# -*- coding: utf-8 -*-
"""NV031 - Lý Phật Tử (Vạn Xuân, năm 545–550): tướng họ Lý trẻ, đầy tham vọng.
Cưỡi ngựa hồng, cầm kiếm, áo choàng màu #943126. Vẽ bằng cairo theo kiểu cắt giấy 2D.
Quy ước: gốc = điểm chạm đất (full) hoặc giữa ngực (bust); quay mặt sang phải."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix,
                        OUTLINE, pose, _helmet, _weapon)

META = {"id": "NV031", "ten": "Lý Phật Tử", "height": 1.0}

TAU = math.tau
MAU = hex2rgb("#943126")          # màu riêng của nhân vật: áo choàng, ngựa hồng
LIGHT = (1.0, 0.96, 0.85)         # ánh sáng mặt trời (nguồn sáng từ trên trái)
INK = (0.12, 0.07, 0.05)
SHADOW_A = 0.22

# khẩu hình tiếng Việt -> dạng miệng
MOUTH = {"X": "closed", "A": "open", "E": "mid", "I": "wide",
         "O": "round", "U": "pout", "F": "teeth"}

# tham số biểu cảm (đơn vị: bán kính đầu = 10)
#   lift: nâng lông mày; brow_in: đầu trong lông mày hạ xuống (+) hoặc nâng (-)
#   eye: độ mở mắt; corner: độ cong khóe miệng (+ cười, - nhăn);
#   mouth_k: cỡ miệng
EXPR = {
    "neutral":    dict(lift=0.0, brow_in=0.0, eye=1.0, corner=0.0),
    "angry":      dict(lift=-0.2, brow_in=1.5, eye=0.55, corner=-0.9),
    "determined": dict(lift=0.0, brow_in=0.7, eye=0.75, corner=-0.3),
    "sad":        dict(lift=0.0, brow_in=-1.2, eye=0.85, corner=-0.9),
    "shout":      dict(lift=0.9, brow_in=-0.3, eye=1.3, corner=0.2, mouth_k=1.5),
    "smile":      dict(lift=0.0, brow_in=-0.3, eye=0.45, corner=1.0),
    "fear":       dict(lift=1.0, brow_in=-1.0, eye=1.3, corner=-0.2, mouth_k=0.8),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    ctx.fill()


def _palette(kit):
    cloth = hex2rgb(kit.get("mau_ao", "#A1371B"))
    return dict(
        cloth=cloth,
        pants=shade(cloth, 0.6),
        armor=hex2rgb(kit.get("mau_giap", "#795548")),
        trim=hex2rgb(kit.get("mau_vien", "#FFD54F")),
        skin=hex2rgb(kit.get("mau_da", "#C68E5A")),
        saddle=hex2rgb(kit.get("mau_co", "#B71C1C")),
        cloak=MAU,
    )


def _shadow(ctx, w):
    ctx.save()
    ctx.translate(8, 0)            # bóng đổ về phía phải (nguồn sáng trên trái)
    ctx.scale(1, 0.16)
    ctx.arc(0, 0, w, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, SHADOW_A)
    ctx.fill()


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, col)
    _seg(ctx, e, h, 6, col)
    _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
    return h, a[0] + a[1]


def _leg(ctx, hip, lg, col, sit):
    if sit:
        k = (hip[0] + 18, hip[1] + 10)
        f = (hip[0] + 20, hip[1] + 34)
    else:
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
    _seg(ctx, hip, k, 9, col)
    _seg(ctx, k, f, 8, col)
    _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
          (0.15, 0.10, 0.07), lw=1)


# ---------------------------------------------------------------- ngựa hồng
def _horse(ctx, kit, anim, ph):
    run = anim in ("run", "attack")
    s = math.sin(TAU * ph)
    bob = (6 if run else 2) * abs(s)
    amp = 34 if run else 18
    coat = MAU
    dark = shade(MAU, 0.72)
    mane = (0.16, 0.08, 0.05)
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    cloth = hex2rgb(kit.get("mau_co", "#B71C1C"))

    def legs(xs, col, offs):
        for x, off in zip(xs, offs):
            a = amp * math.sin(TAU * (ph + off))
            top = (x, -70 - bob)
            k = _pt(top, a, 36)
            f = _pt(k, a - (30 if a > 0 else 5), 34)
            _seg(ctx, top, k, 9, col)
            _seg(ctx, k, f, 6, col)
            _poly(ctx, [(f[0] - 4, f[1] - 2), (f[0] + 5, f[1] - 2), (f[0] + 5, f[1] + 3), (f[0] - 4, f[1] + 3)],
                  (0.1, 0.07, 0.05), lw=1)

    legs((-48, 40), dark, (0.5, 0.0))                       # chân xa (tối hơn)
    ctx.move_to(-70, -92 - bob)                               # đuôi
    ctx.curve_to(-95, -80, -98, -50 + 6 * s, -92, -40 + 6 * s)
    ctx.set_line_width(7)
    _c(ctx, mane)
    ctx.stroke()
    ctx.save()                                                # thân
    ctx.translate(-5, -88 - bob)
    ctx.scale(1.0, 0.45)
    ctx.arc(0, 0, 68, 0, TAU)
    ctx.restore()
    _c(ctx, coat)
    ctx.fill_preserve()
    ctx.set_line_width(2)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _seg(ctx, (-60, -110 - bob), (-30, -100 - bob), 2, shade(MAU, 1.15), outline=False)  # ánh sáng lưng
    nod = 4 * s if run else 0
    _poly(ctx, [(40, -100 - bob), (62, -142 - bob + nod), (80, -136 - bob + nod), (62, -86 - bob)], coat)  # cổ
    _poly(ctx, [(62, -146 - bob + nod), (96, -126 - bob + nod), (94, -114 - bob + nod), (66, -124 - bob + nod)], coat)  # đầu
    _seg(ctx, (60, -144 - bob + nod), (36, -102 - bob), 6, mane, outline=False)  # bờm
    _circle(ctx, 74, -136 - bob + nod, 2, (0, 0, 0), outline=False)           # mắt ngựa
    legs((-38, 50), coat, (0.0, 0.5))                         # chân gần
    _poly(ctx, [(-28, -108 - bob), (22, -108 - bob), (18, -94 - bob), (-24, -94 - bob)], cloth)  # yên
    _seg(ctx, (-28, -95 - bob), (22, -95 - bob), 3, trim, outline=False)
    return bob


# ---------------------------------------------------------------- mặt
def _mouth(ctx, shape, x, y, c, k):
    lip = (0.58, 0.26, 0.20)
    dark = (0.22, 0.05, 0.04)
    if shape == "closed":                      # m, b, p: hai môi ngậm
        ctx.move_to(x - 1.6, y - 0.5 * c)
        ctx.curve_to(x - 0.6, y + 0.4, x + 0.6, y + 0.4, x + 1.6, y - 0.5 * c)
        ctx.set_line_width(0.7)
        _c(ctx, lip)
        ctx.stroke()
    elif shape == "open":                      # a, ă, â
        _ell(ctx, x, y + 0.2, 1.6 * k, 2.0 * k, dark)
    elif shape == "mid":                       # e, ê
        _ell(ctx, x, y - 0.2 * c, 2.2 * k, 1.2 * k, dark)
    elif shape == "wide":                      # i, y: môi kéo ngang
        _ell(ctx, x, y - 0.3 * c, 2.6 * k, 0.7 * k, dark)
    elif shape == "round":                     # o, ô, ơ
        _ell(ctx, x, y, 1.4 * k, 1.4 * k, lip)
        _ell(ctx, x, y, 0.9 * k, 0.9 * k, dark)
    elif shape == "pout":                      # u, ư: môi chu ra
        _ell(ctx, x + 0.4, y, 1.5 * k, 1.5 * k, lip)
        _ell(ctx, x + 0.4, y, 0.8 * k, 0.8 * k, dark)
    elif shape == "teeth":                     # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(x - 1.5, y - 0.2), (x + 1.5, y - 0.2), (x + 1.5, y + 0.5), (x - 1.5, y + 0.5)],
              (0.97, 0.95, 0.9), outline=False)
        _poly(ctx, [(x - 1.6, y + 0.6), (x + 1.6, y + 0.6), (x + 1.6, y + 1.1), (x - 1.6, y + 1.1)],
              dark, outline=False)


def _face(ctx, expr, mouth):
    """Vẽ nét mặt trong hệ tọa độ đầu (tâm = 0,0, bán kính ~10). Mặt quay sang phải."""
    e = EXPR.get(expr, EXPR["neutral"])
    lift = e.get("lift", 0.0)
    inn = e.get("brow_in", 0.0)
    ctx.set_line_cap(1)
    # lông mày: đầu trong (gần sống mũi) hạ xuống khi giận
    _c(ctx, INK)
    ctx.set_line_width(0.9)
    ctx.move_to(1.6, -2.3 - lift)
    ctx.line_to(5.4, -2.3 - lift + inn)
    ctx.stroke()
    ctx.move_to(-1.2, -2.0 - lift)
    ctx.line_to(1.4, -2.0 - lift + inn)
    ctx.stroke()
    # mắt
    for ex, ey in ((4.0, 0.3), (0.3, 0.1)):
        if expr == "smile":                    # mắt cong ∩ khi cười
            ctx.arc(ex, ey + 0.5, 0.9, math.pi * 1.15, math.pi * 1.85)
            ctx.set_line_width(0.5)
            _c(ctx, INK)
            ctx.stroke()
        else:
            _ell(ctx, ex, ey, 0.85, 0.85 * e.get("eye", 1.0), INK)
            if e.get("eye", 1.0) > 0.6:
                _circle(ctx, ex + 0.3, ey - 0.3, 0.25, (1, 1, 1), outline=False)
    # mũi
    _c(ctx, INK)
    ctx.set_line_width(0.6)
    ctx.move_to(5.6, 0.4)
    ctx.line_to(6.5, 2.4)
    ctx.line_to(5.8, 2.6)
    ctx.stroke()
    # má ửng nhẹ (thiếu niên, quyết chí)
    _ell(ctx, 2.6, 3.4, 1.4, 0.9, (0.80, 0.40, 0.32))
    # miệng: khẩu hình + độ cong khóe môi theo biểu cảm
    shape = MOUTH.get(mouth, "closed")
    _mouth(ctx, shape, 4.3, 4.8, e.get("corner", 0.0), e.get("mouth_k", 1.0))


def _head(ctx, hx, hy, kit, skin, expr, mouth):
    _circle(ctx, hx, hy, 9.5, skin)
    _helmet(ctx, kit.get("mu", "conical_bronze"), hx, hy, kit)
    ctx.save()
    ctx.translate(hx, hy)
    _face(ctx, expr, mouth)
    ctx.restore()


# ---------------------------------------------------------------- toàn thân
def _draw_full(ctx, kit, anim, ph, expr, mouth):
    pal = _palette(kit)
    mounted = anim in ("idle", "walk", "run", "attack")
    if mounted:
        p = pose("attack" if anim == "attack" else "idle", ph, "slash")
    else:
        p = pose(anim, ph, "slash")
    _shadow(ctx, 110 if mounted else 58)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    if mounted:
        hb = _horse(ctx, kit, anim, ph)
        hip = (0, -118 - hb)
    else:
        hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    cloth, pants, skin = pal["cloth"], pal["pants"], pal["skin"]

    # cánh tay xa + kiếm (sau thân)
    hB, aB = _arm(ctx, sh, p["armB"], shade(cloth, 0.8), skin)
    _weapon(ctx, "saber", hB, aB, kit, 0.0, ph)
    _leg(ctx, hip, p["legB"], shade(pants, 0.85), mounted)

    # áo choàng màu nhân vật (sau lưng, phất nhẹ khi di chuyển)
    flutter = 3 * math.sin(TAU * ph) if anim in ("walk", "run") else 0.0
    _poly(ctx, [(sh[0] - 3, sh[1] - 2), (sh[0] + 4, sh[1]),
                (hip[0] - 14, hip[1] + 36), (hip[0] - 36, hip[1] + 30 + flutter)],
          pal["cloak"], lw=1.6)
    _seg(ctx, (hip[0] - 14, hip[1] + 35), (hip[0] - 36, hip[1] + 29 + flutter), 2,
         pal["trim"], outline=False)

    # thân áo + giáp ngực
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, pal["armor"], lw=1.5)
    for i in (1, 2):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(pal["armor"], 0.7), outline=False)
    _seg(ctx, vest[0], vest[3], 1.8, mix(cloth, LIGHT, 0.3), outline=False)      # dải sáng bên trái
    # váy áo
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2),
                (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, pal["trim"], outline=False)
    _leg(ctx, hip, p["legF"], pants, mounted)

    _head(ctx, head[0], head[1], kit, skin, expr, mouth)

    # cánh tay gần (cầm dây cương hoặc đứng)
    _arm(ctx, sh, p["armF"], cloth, skin)
    ctx.restore()


# ---------------------------------------------------------------- bán thân
def _draw_bust(ctx, kit, expr, mouth):
    pal = _palette(kit)
    cloth, skin, armor, trim = pal["cloth"], pal["skin"], pal["armor"], pal["trim"]
    ctx.save()
    ctx.scale(3.0, 3.0)                      # gốc = giữa ngực; đầu cao ~60 đơn vị
    # áo choàng sau vai
    _poly(ctx, [(-17, -10), (17, -10), (19, 20), (-19, 20)], pal["cloak"], lw=0.8)
    # cổ
    _poly(ctx, [(-3.5, -16), (3.5, -16), (3.5, -9), (-3.5, -9)], skin, outline=False)
    # thân áo + giáp
    _poly(ctx, [(-13, -10), (13, -10), (15, 20), (-15, 20)], cloth, lw=0.8)
    _poly(ctx, [(-10, -8), (10, -8), (11, 20), (-11, 20)], armor, lw=0.8)
    for xx in (-4, 0, 4):
        _seg(ctx, (xx * 0.9, -6), (xx * 1.05, 18), 0.6, shade(armor, 0.7), outline=False)
    _seg(ctx, (-12, -9), (12, -9), 2.2, trim, outline=False)                    # viền cổ
    _seg(ctx, (-10, -7), (-11, 18), 1.0, mix(cloth, LIGHT, 0.3), outline=False)  # ánh sáng trái
    # cánh tay gần (lộ đoạn cổ tay, cầm chuôi kiếm)
    _seg(ctx, (12, -6), (17, 12), 4.5, cloth, outline=False)
    _circle(ctx, 17, 13, 2.0, skin, lw=0.6)
    # đầu
    _head(ctx, 0, -22, kit, skin, expr, mouth)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
       view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    kit = kit or {}
    ph = float(ph) % 1.0
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in MOUTH:
        mouth = "X"
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _draw_bust(ctx, kit, expr, mouth)
    else:
        if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
            anim = "idle"
        _draw_full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
