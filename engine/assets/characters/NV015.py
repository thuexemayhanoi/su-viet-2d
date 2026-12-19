# -*- coding: utf-8 -*-
"""NV015 - Đoàn Chí, Lâu thuyền tướng quân nhà Đông Hán (năm 40–41).
Cutout 2D bằng cairo. Gầy yếu, lưng hơi khom, áo choàng thủy quân màu #444444,
giáp vảy đen, áo đỏ trong cổ, cầm kiếm. Mặt quay sang phải.
Ánh sáng: nguồn chính phía trên-trái; mặt sáng ở trái, mặt tối đổ về phải."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        pose, _helmet, _weapon)

META = {"id": "NV015", "ten": "Đoàn Chí", "height": 0.97}
TAU = math.tau
MAU_DANH = (0.267, 0.267, 0.267)          # #444444: màu nhận diện, dùng cho áo choàng
LIP = (0.36, 0.13, 0.11)
DARK = (0.12, 0.09, 0.08)
TEETH = (0.96, 0.95, 0.90)
MOUTH_IN = (0.20, 0.14, 0.12)             # khoang miệng: tối, trung tính, không đỏ máu

# Biểu cảm: ey = nửa chiều cao mắt; bb/bf = độ cao lông mày đầu/cuối (âm = cao);
# bw = độ dày lông mày; curl > 0 = khóe miệng xuống, < 0 = khóe miệng lên.
EXPR = {
    "neutral":    dict(ey=0.70, bb=-4.0, bf=-4.2, bw=0.8, curl=0.0),
    "angry":      dict(ey=0.45, bb=-4.8, bf=-3.0, bw=1.3, curl=0.5),
    "determined": dict(ey=0.55, bb=-4.2, bf=-3.6, bw=1.1, curl=0.2),
    "sad":        dict(ey=0.60, bb=-3.6, bf=-5.0, bw=1.0, curl=0.8),
    "shout":      dict(ey=1.10, bb=-5.0, bf=-5.2, bw=1.0, curl=0.3),
    "smile":      dict(ey=0.40, bb=-4.2, bf=-4.4, bw=0.8, curl=-0.9),
    "fear":       dict(ey=1.10, bb=-4.4, bf=-5.4, bw=0.9, curl=0.5),
}

# Khẩu hình: (nửa rộng, độ mở, loại) loại 0 = thường, 1 = tròn môi, 2 = răng trên chạm môi dưới
VISEME = {
    "X": (2.0, 0.0, 0),   # m, b, p: ngậm
    "A": (2.6, 3.6, 0),   # a, ă, â
    "E": (3.0, 2.2, 0),   # e, ê
    "I": (2.9, 1.2, 0),   # i, y
    "O": (1.7, 3.0, 1),   # o, ô, ơ
    "U": (1.4, 1.7, 1),   # u, ư
    "F": (2.4, 0.9, 2),   # ph, v
}


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _limb(ctx, p, q, w, col):
    """Chi có bóng: viền + phần tối bên phải, dải sáng lệch về phía nguồn sáng (trên-trái)."""
    _seg(ctx, p, q, w, shade(col, 0.66))
    o = w * 0.22
    _seg(ctx, (p[0] - o, p[1] - o), (q[0] - o, q[1] - o), w * 0.55, col, outline=False)
    _seg(ctx, (p[0] - o * 1.6, p[1] - o * 1.6), (q[0] - o * 1.6, q[1] - o * 1.6), w * 0.2,
         shade(col, 1.25), outline=False)


def _form(ctx, pts, col, lw=1.5):
    """Khối có ánh sáng: thân tô màu gốc, dải sáng trái, dải tối phải."""
    _poly(ctx, pts, col, lw=lw)
    xs = [p[0] for p in pts]
    x0, x1 = min(xs), max(xs)
    w = x1 - x0
    ctx.save()
    ctx.move_to(x0, 0)
    ctx.restore()
    # dải sáng: nửa trái, bóng bị cắt bởi biên đa giác qua clip
    ctx.save()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path(); ctx.clip()
    _poly(ctx, [(x0 - 2, -400), (x0 + w * 0.30, -400), (x0 + w * 0.18, 400), (x0 - 2, 400)],
          shade(col, 1.22), outline=False)
    _poly(ctx, [(x0 + w * 0.70, -400), (x1 + 2, -400), (x1 + 2, 400), (x0 + w * 0.84, 400)],
          shade(col, 0.62), outline=False)
    ctx.restore()


def _shadow(ctx, rx):
    ctx.save()
    ctx.scale(1.0, 0.16)
    ctx.arc(0, 0, rx, 0, TAU)
    _rgba(ctx, (0, 0, 0), 0.28)
    ctx.fill()
    ctx.restore()


def _head(ctx, kit, expr, mouth, big=False):
    """Đầu vẽ quanh gốc, bán kính R=9,5, mặt quay sang phải.
    big=True: cận cảnh, đường nét mảnh hơn và chi tiết lớn hơn để đọc được cảm xúc."""
    E = EXPR.get(expr, EXPR["neutral"])
    vis = VISEME.get(mouth, VISEME["X"])
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    R = 9.5
    _circle(ctx, 0, 0, R, skin, lw=1.4)
    _helmet(ctx, kit.get("mu", "han_cap"), 0, 0, kit)      # mũ Hán: mũ đen, dây trang trí
    # ánh sáng trên đầu: dải sáng trái trên
    _circle(ctx, -3.2, -3.4, 2.6, mix(skin, (1, 1, 1), 0.25), outline=False)
    # tai
    _circle(ctx, -1.2, 0.6, 1.8, shade(skin, 0.9), lw=0.8)
    _circle(ctx, -1.6, 0.0, 0.7, shade(skin, 1.1), outline=False)
    # mũi (nhô ra, nhìn nghiêng) + cánh mũi tối
    _poly(ctx, [(8.6, -1.3), (10.7, 1.0), (8.4, 1.9)], skin, lw=0.9)
    _seg(ctx, (8.2, 1.4), (9.6, 1.1), 0.5, shade(skin, 0.6), outline=False)
    # má hõm (gầy) và bóng dưới gò má
    ctx.move_to(5.2, 1.6); ctx.curve_to(4.2, 3.2, 3.8, 4.4, 4.6, 6.0)
    ctx.set_line_width(0.5); _rgba(ctx, shade(skin, 0.6)); ctx.stroke()
    # lông mày
    _seg(ctx, (1.6, E["bb"]), (4.6, E["bf"]), E["bw"], DARK, outline=False)
    # mắt: lòng trắng + con ngươi + mí trên đậm
    ex, ey = 3.2, -1.6
    ctx.save(); ctx.translate(ex, ey); ctx.scale(1.4, E["ey"]); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _rgba(ctx, (0.96, 0.94, 0.90)); ctx.fill_preserve()
    ctx.set_line_width(0.35); _rgba(ctx, OUTLINE); ctx.stroke()
    _circle(ctx, ex + 0.35, ey + 0.1, min(0.6, E["ey"] * 0.85), DARK, outline=False)
    _seg(ctx, (ex - 1.4, ey - 0.9 * E["ey"]), (ex + 1.4, ey - 0.9 * E["ey"]), 0.5, DARK, outline=False)
    # râu: ria mỏng + râu dê dài, đen
    _seg(ctx, (6.4, 3.6), (8.0, 3.8), 0.5, DARK, outline=False)
    _seg(ctx, (5.8, 5.2), (5.0, 11.6), 1.4, (0.16, 0.13, 0.11), outline=False)
    # miệng
    mx, my = 5.8, 4.3
    w, o, kind = vis
    curl = E["curl"]
    if expr == "shout" and o < 1.0:
        o = 2.8                              # hét: há miệng
    if o < 0.05:                              # ngậm: đường môi cong theo cảm xúc
        ctx.move_to(mx - w, my + curl)
        ctx.curve_to(mx - w / 3, my, mx + w / 3, my, mx + w, my + curl)
        ctx.set_line_width(0.7); _rgba(ctx, LIP); ctx.stroke()
    else:
        oo = o + (0.6 if expr == "shout" else 0.0)
        cy = my + oo / 2 + curl * 0.3
        ctx.save(); ctx.translate(mx, cy); ctx.scale(w, max(oo, 0.3) / 2)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _rgba(ctx, MOUTH_IN); ctx.fill()
        if kind == 2:                        # răng trên chạm môi dưới (ph, v)
            _poly(ctx, [(mx - w * 0.7, my + 0.05), (mx + w * 0.6, my + 0.05),
                        (mx + w * 0.6, my + 0.7), (mx - w * 0.7, my + 0.7)], TEETH, outline=False)
        if kind == 1:                        # môi tròn chu ra
            ctx.save(); ctx.translate(mx, cy); ctx.scale(w, max(oo, 0.3) / 2)
            ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
            ctx.set_line_width(0.8); _rgba(ctx, LIP); ctx.stroke()
        ctx.move_to(mx - w, my + curl * 0.5)  # môi trên
        ctx.curve_to(mx - w / 2, my - 0.5, mx + w / 2, my - 0.5, mx + w, my + curl * 0.5)
        ctx.set_line_width(0.7); _rgba(ctx, LIP); ctx.stroke()


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    robe = hex2rgb(kit.get("mau_ao", "#212121"))
    armor = hex2rgb(kit.get("mau_giap", "#424242"))
    red = hex2rgb(kit.get("mau_vien", "#D32F2F"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    pants = shade(robe, 1.35)
    cloth = MAU_DANH
    _shadow(ctx, 90 if anim == "dead" else 55)
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]) if not p["sit"] else (0, -28)
    lean = -8 + p["lean"]                    # lưng khom, mặt chúc về trước
    sh = _pt(hip, 180 + lean, 28)
    head = _pt(sh, 180 + lean, 12)
    flutter = 2.5 * math.sin(TAU * ph) if anim in ("walk", "run") else 1.2 * math.sin(TAU * ph)

    def leg(lg, col):
        k = _pt(hip, lg[0], 24)
        f = _pt(k, lg[0] - lg[1], 23)
        _limb(ctx, hip, k, 7, col); _limb(ctx, k, f, 6, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 8, f[1] - 2), (f[0] + 8, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.12, 0.08, 0.06), lw=0.9)

    def arm(a, col):
        e = _pt(sh, a[0], 14)
        h = _pt(e, a[0] + a[1], 14)
        _limb(ctx, sh, e, 6, col); _limb(ctx, e, h, 5, col)
        _circle(ctx, h[0], h[1], 2.8, skin, lw=0.9)
        return h, a[0] + a[1]

    # áo choàng phía sau (mặt tối, viền đỏ)
    cloak = [(sh[0] + 2, sh[1] - 4), (sh[0] - 6, sh[1] + 2), (hip[0] - 24, hip[1] + 38 + flutter),
             (hip[0] + 3, hip[1] + 40 - flutter)]
    _form(ctx, cloak, shade(cloth, 0.85), lw=1.6)
    _seg(ctx, (hip[0] - 24, hip[1] + 38 + flutter), (hip[0] + 3, hip[1] + 40 - flutter), 1.6, red, outline=False)
    # cánh tay xa + kiếm
    hB, aB = arm(p["armB"], shade(robe, 0.8))
    _weapon(ctx, "saber", hB, aB, kit)
    leg(p["legB"], shade(pants, 0.85))
    # thân gầy
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 8 * n[0], hip[1] - 8 * n[1]), (hip[0] + 8 * n[0], hip[1] + 8 * n[1]),
             (sh[0] + 7 * n[0], sh[1] + 7 * n[1]), (sh[0] - 7 * n[0], sh[1] - 7 * n[1])]
    _form(ctx, torso, robe, lw=1.5)
    # giáp vảy đen
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 8 * n[0] - 3 * n[1], mid[1] - 8 * n[1] + 3 * n[0]),
            (mid[0] + 8 * n[0] - 3 * n[1], mid[1] + 8 * n[1] + 3 * n[0]),
            (sh[0] + 7 * n[0] + 1.5 * n[1], sh[1] + 7 * n[1]), (sh[0] - 7 * n[0], sh[1] - 7 * n[1])]
    _form(ctx, vest, armor, lw=1.2)
    for i in range(1, 4):
        t = i / 4
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 0.8, shade(armor, 0.6), outline=False)
    # áo đỏ trong cổ
    cz = (sh[0] + 4 * n[0], sh[1] + 4 * n[1])
    _poly(ctx, [(sh[0] - 3 * n[0], sh[1] - 3 * n[1]), (sh[0] + 3 * n[0], sh[1] + 3 * n[1]),
                (cz[0] + 3 * n[1], cz[1] + 6)], red, lw=0.8)
    # váy áo
    _form(ctx, [(hip[0] - 9, hip[1] - 2), (hip[0] + 9, hip[1] - 2), (hip[0] + 11, hip[1] + 14),
                (hip[0] - 11, hip[1] + 14)], shade(robe, 0.95), lw=1.2)
    _seg(ctx, (hip[0] - 9, hip[1] - 1), (hip[0] + 9, hip[1] - 1), 2, red, outline=False)
    leg(p["legF"], pants)
    # đầu
    ctx.save(); ctx.translate(head[0] + 2, head[1]); _head(ctx, kit, expr, mouth); ctx.restore()
    # cánh tay gần (cầm kiếm)
    arm(p["armF"], robe)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, expr, mouth, ph):
    robe = hex2rgb(kit.get("mau_ao", "#212121"))
    armor = hex2rgb(kit.get("mau_giap", "#424242"))
    red = hex2rgb(kit.get("mau_vien", "#D32F2F"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    bob = 1.0 * math.sin(TAU * ph)
    ctx.translate(0, bob)
    # áo choàng phía sau vai
    _form(ctx, [(-60, 62), (-54, 6), (-20, -8), (20, -8), (54, 6), (60, 62)], shade(MAU_DANH, 0.85), lw=2.2)
    _seg(ctx, (-60, 62), (60, 62), 3, red, outline=False)
    # cổ: kéo dài lên tới đáy đầu để không bị hở
    _poly(ctx, [(-8, -34), (8, -34), (8, -6), (-8, -6)], shade(skin, 0.85), lw=1.2)
    _poly(ctx, [(-8, -10), (8, -10), (5, -6), (-5, -6)], shade(skin, 0.6), outline=False)
    # thân áo đen có khối
    _form(ctx, [(-30, 62), (-33, 4), (-12, -10), (12, -10), (33, 4), (30, 62)], robe, lw=2.2)
    # giáp vảy
    _form(ctx, [(-28, 62), (-30, 12), (-10, 6), (0, 22), (10, 6), (30, 12), (28, 62)], armor, lw=1.8)
    for i in range(3):
        y = 22 + i * 12
        _seg(ctx, (-27 + i, y), (27 - i, y), 1.2, shade(armor, 0.6), outline=False)
    # áo đỏ trong cổ
    _poly(ctx, [(-12, -10), (12, -10), (0, 24)], red, lw=1.2)
    # tay phải nắm đấm khi quát, giận, quyết tâm (tay áo rộng + cổ tay)
    if expr in ("shout", "angry", "determined"):
        e = (-52, 18)
        h = (-48, -14 + 2 * math.sin(TAU * ph))
        _limb(ctx, (-34, 14), e, 15, shade(MAU_DANH, 0.9))
        _limb(ctx, e, h, 13, shade(MAU_DANH, 0.9))
        _poly(ctx, [(h[0] - 4, h[1] + 3), (h[0] + 3, h[1] + 4), (h[0] + 4, h[1] - 3), (h[0] - 2, h[1] - 5)],
              skin, lw=1.0)
        _seg(ctx, (h[0] - 1, h[1] - 3), (h[0] + 3, h[1] - 1), 0.8, shade(skin, 0.6), outline=False)
    # đầu lớn hơn (k≈2,9); gáy đã nối bằng cổ
    k = 2.9
    ctx.save(); ctx.translate(0, -52); ctx.scale(k, k)
    _head(ctx, kit, expr, mouth, big=True)
    ctx.restore()


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead; ph: pha 0..1.
    expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VISEME:
        mouth = "X"
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        _bust(ctx, kit, expr, mouth, ph % 1.0)
    else:
        if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
            anim = "idle"
        ctx.scale(META["height"], META["height"])
        _full(ctx, kit, anim, ph % 1.0, expr, mouth)
    ctx.restore()
