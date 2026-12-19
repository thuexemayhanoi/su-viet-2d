# -*- coding: utf-8 -*-
"""NV077 - Hoàng tử Chiêu Văn, tướng trẻ nhà Lý (1077). Giáp đỏ tươi, kiếm, cưỡi ngựa.
Gốc (0,0) ở điểm chạm đất (view full) hoặc giữa ngực (view bust). Quay mặt sang phải."""
import math
from engine.rig import (pose, _helmet, _weapon, _shield, draw_horse,
                        _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE)

META = {"id": "NV077", "ten": "Hoàng tử Chiêu Văn", "height": 1.0}
TAU = math.tau
BROW = (0.12, 0.08, 0.06)
LIP = (0.58, 0.24, 0.20)
TEETH = (0.97, 0.96, 0.92)
LIGHT = (-0.7, -0.7)  # nguồn sáng từ trên-trái

# tilt: đuôi lông mày (+ chau), lift: nâng mày, eye: độ mở mắt, curve: + cười / - buồn
EXPR = {
    "neutral":    dict(tilt=0.0, lift=0.0, eye=1.0, curve=0.0),
    "angry":      dict(tilt=3.0, lift=-0.6, eye=0.55, curve=-1.2),
    "determined": dict(tilt=1.6, lift=0.0, eye=0.75, curve=-0.2),
    "sad":        dict(tilt=-2.4, lift=0.6, eye=0.8, curve=-1.8),
    "shout":      dict(tilt=0.6, lift=-1.2, eye=1.25, curve=-0.4),
    "smile":      dict(tilt=-0.5, lift=0.2, eye=0.5, curve=1.8),
    "fear":       dict(tilt=-1.8, lift=-1.8, eye=1.4, curve=-0.8),
}

# khẩu hình: (nửa rộng w, nửa cao h) theo đơn vị đầu
VISEME = {
    "X": (2.2, 0.0),   # m, b, p: khép môi
    "A": (2.4, 2.4),   # a, ă, â
    "E": (3.0, 1.3),   # e, ê
    "I": (3.0, 0.5),   # i, y: môi kéo ngang
    "O": (1.5, 1.6),   # o, ô, ơ
    "U": (1.1, 0.9),   # u, ư: chu nhỏ
    "F": (2.4, 0.0),   # ph, v: răng trên chạm môi dưới
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _eye(ctx, x, y, k, openn, tilt):
    h = 1.4 * k * openn
    # lòng trắng + mí trên đậm (viền)
    _poly(ctx, [(x - 1.9 * k, y), (x, y - h), (x + 1.9 * k, y), (x, y + h * 0.8)], TEETH, lw=0.9)
    _circle(ctx, x + 0.5 * k, y + 0.1 * k, 1.0 * k, (0.05, 0.03, 0.02), outline=False)
    _circle(ctx, x + 0.1 * k, y - 0.35 * k, 0.33 * k, (1, 1, 1), outline=False)
    # mí trên dày, nghiêng theo biểu cảm
    _seg(ctx, (x - 2.1 * k, y - 1.0 * k - tilt * 0.3 * k), (x + 2.1 * k, y - 1.0 * k + tilt * 0.3 * k),
         1.3 * k, BROW, outline=False)


def _mouth(ctx, x, y, k, vis, curve):
    w, h = VISEME.get(vis, VISEME["X"])
    w, h = w * k, h * k
    c = curve * k
    Lc, Rc = (x - w, y - c * 0.9), (x + w, y - c * 0.9)
    if vis == "F":
        _poly(ctx, [(x - w * 0.8, y - 0.2 * k), (x + w * 0.8, y - 0.2 * k), (x + w * 0.8, y + 0.9 * k),
                    (x - w * 0.8, y + 0.9 * k)], TEETH, lw=0.7)
        _seg(ctx, (x - w, y + 0.9 * k), (x + w, y + 0.9 * k), 1.2 * k, LIP, outline=False)
        return
    if h <= 0.01:  # môi khép: đường cong có viền tối
        ctx.move_to(*Lc)
        ctx.curve_to(x - w * 0.3, y + 0.3 * k - c * 0.2, x + w * 0.3, y + 0.3 * k - c * 0.2, *Rc)
        ctx.set_line_width(1.8 * k); _c(ctx, OUTLINE); ctx.stroke_preserve()
        ctx.set_line_width(1.1 * k); _c(ctx, LIP); ctx.stroke()
        return
    ctx.move_to(*Lc)
    ctx.curve_to(x - w * 0.5, y - h * 1.1, x + w * 0.5, y - h * 1.1, *Rc)
    ctx.curve_to(x + w * 0.6, y + h * 1.3, x - w * 0.6, y + h * 1.3, *Lc)
    ctx.close_path()
    _c(ctx, (0.22, 0.07, 0.06)); ctx.fill_preserve()
    ctx.set_line_width(1.2 * k); _c(ctx, OUTLINE); ctx.stroke()
    if h > 1.2 * k:  # lưỡi gợi ý
        _circle(ctx, x, y + h * 0.7, 0.8 * k, (0.75, 0.35, 0.35), outline=False)


def _head(ctx, cx, cy, kit, expr, mouth, k=1.0, r=9.5):
    """Đầu mặt phải. k = tỉ lệ so với đầu chuẩn (r=9.5). Ánh sáng từ trên-trái."""
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    E = EXPR.get(expr, EXPR["neutral"])

    def P(x, y):
        return (cx + x * k, cy + y * k)

    _circle(ctx, cx, cy, r * k, skin, lw=1.6)
    # vùng sáng trên-trái, vùng tối phía phải-dưới (nhất quán với LIGHT)
    _circle(ctx, *P(-3.2, -3.4), 3.0 * k, mix(skin, (1, 1, 1), 0.28), outline=False)
    ctx.save()
    ctx.arc(*P(0, 0), r * k - 0.6 * k, 0, TAU); ctx.clip()
    _circle(ctx, *P(8.5, 6.5), 5.0 * k, shade(skin, 0.78), outline=False)
    ctx.restore()
    _circle(ctx, *P(-1.6, 0.8), 1.7 * k, shade(skin, 0.9), lw=0.9)  # tai
    ctx.set_source_rgba(0.85, 0.35, 0.3, 0.30)
    ctx.arc(*P(3.6, 3.2), 1.5 * k, 0, TAU); ctx.fill()  # má hồng
    # lông mày
    _seg(ctx, P(1.6, -5.4 + E["tilt"] * 0.7 + E["lift"]), P(7.2, -5.4 - E["tilt"] * 0.7 + E["lift"]),
         1.5 * k, BROW, outline=False)
    _eye(ctx, *P(4.6, -1.8), k, E["eye"], E["tilt"])
    _seg(ctx, P(7.8, -0.8), P(8.4, 2.4), 1.1 * k, shade(skin, 0.7), outline=False)  # mũi
    _mouth(ctx, *P(5.4, 5.0), k, mouth, E["curve"])
    _circle(ctx, *P(2.6, 8.4), 0.7 * k, shade(skin, 0.85), outline=False)  # cằm


def _figure(ctx, kit, anim, ph, expr, mouth):
    """Người đứng/chạy/tấn công/ngã, khớp với rig."""
    p = pose(anim, ph, "slash")
    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    armor = hex2rgb(kit.get("mau_giap", "#8D6E63"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD600"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = shade(cloth, 0.55)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        k_ = _pt(hip, lg[0], 25)
        f = _pt(k_, lg[0] - lg[1], 24)
        _seg(ctx, hip, k_, 9, col); _seg(ctx, k_, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col); _seg(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], shade(cloth, 0.8))
    if anim == "attack":
        _weapon(ctx, "saber", hB, aB, kit, 0, ph)
    leg(p["legB"], shade(pants, 0.85))
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    # giáp vảy: dải ngang tối + đường viền vàng; mảng tối bên phải (ngược nguồn sáng)
    vest = [(hip[0] - 9 * n[0] - 3 * n[1], hip[1] - 9 * n[1] + 3 * n[0]),
            (hip[0] + 9 * n[0] - 3 * n[1], hip[1] + 9 * n[1] + 3 * n[0]),
            (sh[0] + 8 * n[0], sh[1] + 8 * n[1]), (sh[0] - 8 * n[0], sh[1] - 8 * n[1])]
    _poly(ctx, vest, shade(armor, 0.9), lw=1.4)
    for i in range(1, 4):
        t = i / 4
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1.2, shade(armor, 0.55), outline=False)
    _seg(ctx, (hip[0] - 8, hip[1] - 2), (sh[0] - 7 * n[0], sh[1] + 2), 1.4, trim, outline=False)
    _poly(ctx, [(hip[0] + 5, hip[1] + 2), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
                (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] + 3, sh[1] + 3)],
          (0.12, 0.03, 0.03), outline=False)
    # váy giáp
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)
    leg(p["legF"], pants)
    _head(ctx, head[0], head[1], kit, expr, mouth)
    _helmet(ctx, kit.get("mu", "conical_bronze"), head[0], head[1] - 9, kit)
    hF, aF = arm(p["armF"], cloth)
    if anim == "attack":
        _shield(ctx, kit.get("khien", "rattan_round"), hF, kit)
    ctx.restore()


def _bust(ctx, kit, ph, expr, mouth):
    """Cận cảnh nửa người, gốc giữa ngực."""
    cloth = hex2rgb(kit.get("mau_ao", "#C62828"))
    armor = hex2rgb(kit.get("mau_giap", "#8D6E63"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD600"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    breathe = 1.2 * math.sin(TAU * ph)
    # bóng đổ dưới cổ/ vai (đổ về phía phải-dưới)
    ctx.set_source_rgba(0, 0, 0, 0.2)
    ctx.save(); ctx.translate(8, 46); ctx.scale(1.0, 0.1); ctx.arc(0, 0, 70, 0, TAU); ctx.restore(); ctx.fill()
    _poly(ctx, [(-52, 50), (-50, -8 + breathe), (-36, -22 + breathe), (36, -22 + breathe),
                (50, -8 + breathe), (52, 50)], cloth)
    _poly(ctx, [(-30, -10), (30, -10), (34, 50), (-34, 50)], shade(armor, 0.9), lw=1.6)
    for i in range(3):
        _seg(ctx, (-30, 2 + i * 12), (30, 2 + i * 12), 1.3, shade(armor, 0.55), outline=False)
    _seg(ctx, (-30, -9), (30, -9), 3, trim, outline=False)
    _poly(ctx, [(20, -20), (36, -22), (50, -8), (52, 50), (34, 50)], (0.1, 0.02, 0.02), outline=False)
    # cổ, có bóng đổ dưới cằm (nguồn sáng trên-trái)
    _poly(ctx, [(-10, -36), (10, -36), (12, -20), (-12, -20)], shade(skin, 0.85), lw=1.5)
    _poly(ctx, [(-10, -36), (10, -36), (10, -31), (-10, -31)], shade(skin, 0.7), outline=False)
    hx, hy = 0.0, -62.0 + breathe * 0.3
    ctx.save(); ctx.translate(hx, hy); ctx.scale(3.0, 3.0)
    _head(ctx, 0, 0, kit, expr, mouth, k=1.0)
    _helmet(ctx, kit.get("mu", "conical_bronze"), 0, -9, kit)
    ctx.restore()


def _shadow(ctx, w=60):
    ctx.set_source_rgba(0, 0, 0, 0.26)
    ctx.save(); ctx.translate(4, 1); ctx.scale(1.0, 0.12); ctx.arc(0, 0, w, 0, TAU); ctx.restore(); ctx.fill()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    ph = ph % 1.0
    if view == "bust":
        _bust(ctx, kit, ph, expr, mouth)
        return
    ctx.save()
    if anim in ("die", "dead"):
        _shadow(ctx, 70)
        _figure(ctx, kit, anim, ph, expr, mouth)
        ctx.restore()
        return
    horse_anim = anim if anim in ("walk", "run", "attack") else "idle"
    _shadow(ctx, 90)
    draw_horse(ctx, kit, horse_anim, ph, rider_unit="civilian", general=True)
    # đầu người cưỡi khớp với vị trí của rig (lean=0, hip=(0,-28) trong hệ yên ngựa)
    run = horse_anim in ("run", "attack")
    bob = (6 if run else 2) * abs(math.sin(TAU * ph))
    hx, hy = -4.0, -140.0 - bob
    _head(ctx, hx, hy, kit, expr, mouth)
    _helmet(ctx, kit.get("mu", "conical_bronze"), hx, hy - 9, kit)
    sh = (hx, hy + 12)
    a = 25 if horse_anim != "attack" else 25 - 60 * max(0.0, math.sin(TAU * ph))
    e = _pt(sh, a, 15)
    hand = _pt(e, a + 40, 15)
    _weapon(ctx, "saber", hand, a + 40, kit)
    ctx.restore()
