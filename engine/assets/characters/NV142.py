# -*- coding: utf-8 -*-
"""NV142 - Trần Nguyên Hãn, tướng Lam Sơn (1425). Vẽ cutout bằng cairo.

view="full": toàn thân, gốc ở điểm chạm đất, quay mặt sang phải (100 đơn vị = 1,8 m).
view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao ~60 đơn vị.
Chỉ dùng math, cairo và các hàm công khai/tiện ích của engine.rig."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, _weapon, pose,
                        hex2rgb, shade, mix, OUTLINE)

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

META = {"id": "NV142", "ten": "Trần Nguyên Hãn", "height": 1.0}

TAU = math.tau
INK = (0.10, 0.07, 0.05)
HAIR = (0.06, 0.04, 0.03)
MOUTH_IN = (0.22, 0.07, 0.07)
TEETH = (0.97, 0.95, 0.88)
BEARD = (0.20, 0.14, 0.09)
HAT_BROWN = (0.57, 0.39, 0.20)
BOOT = (0.12, 0.08, 0.06)
SASH = (0.95, 0.78, 0.25)

# brow: >0 giận (mày trong hạ); raise_: nâng cả hai; eye: độ mở; curve: khóe miệng; wrinkle: nếp trán
EXPR = {
    "neutral":    dict(brow=0.0, raise_=0.0, eye=1.0, curve=0.0, wrinkle=0.0),
    "angry":      dict(brow=2.6, raise_=0.0, eye=0.6, curve=-1.8, wrinkle=1.0),
    "determined": dict(brow=1.5, raise_=0.0, eye=0.8, curve=-0.6, wrinkle=0.5),
    "sad":        dict(brow=-2.0, raise_=0.0, eye=0.75, curve=-1.8, wrinkle=0.2),
    "shout":      dict(brow=0.6, raise_=1.8, eye=1.3, curve=-0.3, wrinkle=0.6),
    "smile":      dict(brow=-0.4, raise_=0.6, eye=0.55, curve=1.8, wrinkle=0.0),
    "fear":       dict(brow=-1.0, raise_=2.4, eye=1.6, curve=-0.8, wrinkle=0.3),
}

# Khẩu hình tiếng Việt: (độ mở h, độ rộng w, chu môi u) trong đơn vị đầu
VISEME = {
    "X": (0.0, 2.2, 0.0),   # ngậm m, b, p
    "A": (4.6, 3.2, 0.0),   # a, ă, â: mở rộng, hàm hạ
    "E": (2.6, 3.8, 0.0),   # e, ê: vừa, dẹt
    "I": (0.9, 4.4, 0.0),   # i, y: môi rất dẹt
    "O": (3.6, 2.2, 1.0),   # o, ô, ơ: tròn, chu môi
    "U": (2.0, 1.6, 1.0),   # u, ư: chu môi nhỏ
    "F": (1.2, 3.2, 0.0),   # ph, v: răng trên chạm môi dưới
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _lit(ctx, pts, base, dx=-2.5, dy=-2.0, lw=1.8):
    """Đa giác cắt giấy: nền tối, vùng sáng dịch về phía ánh sáng (trên-trái)."""
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    _c(ctx, shade(base, 0.72)); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    ctx.move_to(pts[0][0] + dx, pts[0][1] + dy)
    for q in pts[1:]:
        ctx.line_to(q[0] + dx, q[1] + dy)
    ctx.close_path()
    _c(ctx, base); ctx.fill()
    ctx.restore()
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()


def _head_lit(ctx, cx, cy, r, skin):
    """Đầu tròn: nền tối phía phải-dưới, mảng sáng trên-trái, viền nâu sẫm."""
    ctx.arc(cx, cy, r, 0, TAU)
    _c(ctx, shade(skin, 0.74)); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    ctx.arc(cx - 0.22 * r, cy - 0.2 * r, r * 0.92, 0, TAU)
    _c(ctx, skin); ctx.fill()
    ctx.restore()
    ctx.arc(cx, cy, r, 0, TAU)
    ctx.set_line_width(max(1.6, r * 0.09)); _c(ctx, OUTLINE); ctx.stroke()


def _hair(ctx, cx, cy, k):
    """Tóc đen: búi lớn sau gáy và tóc mai dài xuống sau tai, đọc được ở cỡ nhỏ."""
    def P(x, y):
        return (cx + x * k, cy + y * k)
    # tóc sau gáy (nửa trái đầu, cao tới tai)
    ctx.arc(cx, cy, 10.4 * k, math.radians(70), math.radians(265))
    ctx.close_path()
    _c(ctx, HAIR); ctx.fill_preserve()
    ctx.set_line_width(max(1.0, 1.0 * k)); _c(ctx, OUTLINE); ctx.stroke()
    # búi tóc sau đầu
    _circle(ctx, *P(-10.0, -3.5), 3.6 * k, HAIR, lw=max(1.0, 0.9 * k))
    # tóc mai hai bên
    _seg(ctx, P(-7.6, -5.0), P(-8.6, 3.2), max(1.4, 3.0 * k ** 0.6), HAIR, outline=False)


def _cap(ctx, cx, cy, k, trim):
    """Nón có vành cao hơn lông mày; chỏm nhọn; dải vàng ở vành."""
    def P(x, y):
        return (cx + x * k, cy + y * k)
    lw = max(1.2, 1.6 * k ** 0.5)
    _poly(ctx, [P(-9.5, -8.6), P(9.5, -8.6), P(1.5, -22.0)], HAT_BROWN, lw=lw)
    _poly(ctx, [P(-8.0, -9.0), P(-1.0, -9.0), P(-3.0, -18.0)], shade(HAT_BROWN, 1.18), outline=False)
    _poly(ctx, [P(-13.0, -6.2), P(13.0, -6.2), P(11.0, -8.8), P(-11.0, -8.8)], HAT_BROWN, lw=lw)
    _seg(ctx, P(-11.0, -8.6), P(11.0, -8.6), max(1.0, 1.2 * k ** 0.5), trim, outline=False)


def _face(ctx, cx, cy, k, expr, mouth, beard, skin, closed=False):
    """Mặt 3/4 quay sang phải. Tâm đầu (0,0), bán kính 9,5; k = tỉ lệ phóng."""
    E = EXPR.get(expr, EXPR["neutral"])
    kk = max(k, 0.5)

    def P(x, y):
        return (cx + x * k, cy + y * k)

    def W(w):
        return w * kk ** 0.6

    ear = shade(skin, 0.85)
    _circle(ctx, *P(-8.6, 0.8), 2.4 * k, ear, lw=max(1.0, 1.0 * k ** 0.5))

    # râu: chòm cằm rõ, nằm dưới khóe miệng
    if beard:
        pts = [P(2.0, 7.8), P(6.6, 7.2), P(7.2, 12.2), P(3.8, 13.0), P(1.4, 10.0)]
        _poly(ctx, pts, BEARD, lw=max(0.8, 0.8 * kk ** 0.5))
        _seg(ctx, P(3.4, 9.0), P(5.6, 9.0), W(0.8), mix(BEARD, (0.6, 0.5, 0.4), 0.45), outline=False)

    # nếp nhăn trán
    if E["wrinkle"] > 0.1:
        for dy in (-7.0, -5.9):
            _seg(ctx, P(0.6, dy), P(4.6, dy - 0.3 * E["wrinkle"]), W(0.6), shade(skin, 0.6), outline=False)

    # lông mày: dày, đầu trong (gần sống mũi) hạ khi giận, nâng khi sợ
    for ex in (2.6, 5.4):
        bo = P(ex - 1.9, -4.3 - 0.9 * E["raise_"] + 0.4 * E["brow"])
        bi = P(ex + 1.9, -3.6 + 1.0 * E["brow"] - 0.8 * E["raise_"])
        _seg(ctx, bo, bi, W(2.8), HAIR, outline=False)

    # mắt: lòng trắng, con ngươi, mí nghiêng theo cảm xúc
    for ex in (2.6, 5.4):
        if closed:
            _seg(ctx, P(ex - 1.8, -1.0), P(ex + 1.8, -1.0), W(1.6), INK, outline=False)
            continue
        ho = 1.5 * E["eye"]
        _poly(ctx, [P(ex - 1.9, -1.0), P(ex, -1.0 - ho), P(ex + 1.9, -1.0), P(ex, -1.0 + 0.9 * ho)],
              (0.97, 0.95, 0.90), lw=max(0.6, 0.5 * kk))
        _circle(ctx, *P(ex + 0.2, -0.9), 0.9 * ho * 0.6 + 0.4, (0.06, 0.04, 0.03), outline=False)
        # mí trên: đầu trong hạ xuống khi giận/quyết tâm, nâng khi sợ/buồn
        _seg(ctx, P(ex - 1.9, -1.6 - 0.4 * E["brow"]), P(ex + 1.9, -1.6 + 0.8 * E["brow"]), W(1.1), INK, outline=False)

    # sống mũi và cánh mũi
    _seg(ctx, P(6.8, -1.6), P(8.2, 1.8), W(1.4), shade(skin, 0.68), outline=False)
    _seg(ctx, P(6.2, 2.4), P(8.2, 2.4), W(1.1), shade(skin, 0.55), outline=False)

    # miệng: khẩu hình + độ cong biểu cảm
    h, w, rnd = VISEME.get(mouth, VISEME["X"])
    if expr == "shout":
        h, w = max(h, 5.5), max(w, 3.4)
    if expr == "fear" and mouth == "X":
        h, w = 2.4, 2.4
    mx, my = 5.6, 5.0
    curve = E["curve"]
    n = 12
    up, lo = [], []
    for i in range(n + 1):
        t = i / n
        s = 2 * t - 1
        x = mx - w / 2 + w * t - rnd * 0.5 * (1 - s * s)
        hh = (h / 2) * math.sqrt(max(0.0, 1 - s * s))
        corr = -curve * 0.8 * s * s
        up.append(P(x, my - hh + corr))
        lo.append(P(x, my + hh + corr))
    if h <= 0.01:
        ctx.set_line_width(W(1.8)); _c(ctx, INK)
        ctx.move_to(*up[0])
        for q in up[1:]:
            ctx.line_to(*q)
        ctx.stroke()
    else:
        _poly(ctx, up + lo[::-1], MOUTH_IN, lw=max(1.0, 1.1 * kk ** 0.5))
        if h >= 1.4 and mouth not in ("U", "O"):
            _poly(ctx, [P(mx - w * 0.3, my - h / 2 * 0.95), P(mx + w * 0.3, my - h / 2 * 0.95),
                        P(mx + w * 0.3, my - h / 2 * 0.2), P(mx - w * 0.3, my - h / 2 * 0.2)],
                  TEETH, outline=False)
        if mouth == "F":
            _poly(ctx, [P(mx - w * 0.35, my - 0.2), P(mx + w * 0.35, my - 0.2),
                        P(mx + w * 0.35, my + 0.8), P(mx - w * 0.35, my + 0.8)], TEETH, outline=False)
        if mouth in ("O", "U"):
            _circle(ctx, *P(mx, my), 0.5 * h * 0.3 + 0.2, shade(MOUTH_IN, 1.5), outline=False)

    # nếp nhăn mũi-miệng
    _seg(ctx, P(8.4, 5.4), P(7.4, 8.4), W(1.0), shade(skin, 0.58), outline=False)
    if expr in ("angry", "determined"):
        _seg(ctx, P(0.8, -5.4), P(3.6, -4.4), W(0.9), shade(skin, 0.5), outline=False)


def _arm_fn(ctx, sh, col, skin):
    def arm(a, col_):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 8.5, col_)
        _seg(ctx, e, h, 7.5, col_)
        _circle(ctx, h[0], h[1], 3.6, skin, lw=1.2)
        return h, a[0] + a[1]
    return arm


def _draw_full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    pants = shade(cloth, 0.6)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    else:
        # bóng đổ dưới chân (ánh sáng từ trên-trái đẩy bóng sang phải)
        ctx.save(); ctx.translate(4, 0); ctx.scale(1, 0.14)
        ctx.arc(0, 0, 50, 0, TAU); ctx.restore()
        ctx.set_source_rgba(0, 0, 0, 0.30); ctx.fill()

    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    arm = _arm_fn(ctx, sh, cloth, skin)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 11, col)
        _seg(ctx, k, f, 10, col)
        _poly(ctx, [(f[0] - 4, f[1] - 4), (f[0] + 10, f[1] - 3), (f[0] + 11, f[1] + 3), (f[0] - 4, f[1] + 3)],
              BOOT, lw=1)

    # áo choàng sau lưng
    _poly(ctx, [(sh[0] - 2, sh[1]), (sh[0] + 4, sh[1] + 1), (hip[0] - 12, hip[1] + 38),
                (hip[0] - 36, hip[1] + 30)], shade(cloth, 0.7), lw=1.5)

    # tay xa + kiếm
    hB, aB = arm(p["armB"], shade(cloth, 0.8))
    _weapon_if(ctx, "saber", hB, aB, kit)
    _circle(ctx, hB[0], hB[1], 3.6, shade(skin, 0.85), lw=1.2)
    leg(p["legB"], shade(pants, 0.85))

    # thân áo + áo giáp
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 12 * n[0], hip[1] - 12 * n[1]), (hip[0] + 12 * n[0], hip[1] + 12 * n[1]),
             (sh[0] + 10 * n[0], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _lit(ctx, torso, cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 11 * n[0] - 4 * n[1], mid[1] - 11 * n[1] + 4 * n[0]),
            (mid[0] + 11 * n[0] - 4 * n[1], mid[1] + 11 * n[1] + 4 * n[0]),
            (sh[0] + 10 * n[0] + 2 * n[1], sh[1] + 10 * n[1]), (sh[0] - 10 * n[0], sh[1] - 10 * n[1])]
    _lit(ctx, vest, armor, lw=1.5)
    for i in range(1, 3):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(armor, 0.6), outline=False)
    # cổ áo đối lập (viền vàng) và khuy
    _seg(ctx, _pt(sh, 180 + lean + 25, 9), _pt(sh, 180 + lean - 25, 9), 2.2, trim, outline=False)
    _circle(ctx, *mix(vest[0], vest[1], 0.5), 1.0, trim, outline=False)
    # đai áo vàng
    _poly(ctx, [(hip[0] - 13, hip[1] - 2), (hip[0] + 13, hip[1] - 2), (hip[0] + 16, hip[1] + 16),
                (hip[0] - 16, hip[1] + 16)], shade(cloth, 0.92), lw=1.5)
    _seg(ctx, (hip[0] - 13, hip[1] - 1), (hip[0] + 13, hip[1] - 1), 4, SASH, outline=False)
    leg(p["legF"], pants)

    # cổ, tóc, đầu, mặt, mũ
    _seg(ctx, sh, head, 7, shade(skin, 0.85))
    _hair(ctx, head[0], head[1], 1.0)
    _head_lit(ctx, head[0], head[1], 9.5, skin)
    _face(ctx, head[0], head[1], 1.0, expr, mouth, True, skin, closed=(anim == "dead"))
    _cap(ctx, head[0], head[1], 1.0, trim)

    # tay gần cầm kiếm
    hF, aF = arm(p["armF"], cloth)
    _circle(ctx, hF[0], hF[1], 3.6, skin, lw=1.2)
    ctx.restore()


def _draw_bust(ctx, kit, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFD54F"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    k = 3.2
    cx, cy = 2.0, -56.0
    # cổ (bóng tối dưới cằm)
    _poly(ctx, [(-9, -32), (9, -32), (10, -20), (-10, -20)], shade(skin, 0.8), lw=1.8)
    # vai và thân áo
    torso = [(-34, 10), (34, 10), (42, -12), (28, -24), (-28, -24), (-42, -12)]
    _lit(ctx, torso, cloth)
    # cổ áo đối lập và giáp
    _poly(ctx, [(-12, -24), (12, -24), (0, -10)], shade(cloth, 1.15), lw=1.4)
    vest = [(-26, -22), (26, -22), (30, 10), (-30, 10)]
    _lit(ctx, vest, armor, lw=1.6)
    for y in (-8, 2):
        _seg(ctx, (-24, y), (24, y), 1.2, shade(armor, 0.6), outline=False)
    _circle(ctx, 0, -14, 2.4, trim, lw=1)
    _seg(ctx, (-30, 9), (30, 9), 4.5, SASH, outline=False)
    # tóc, đầu, mặt, mũ
    _hair(ctx, cx, cy, k)
    _head_lit(ctx, cx, cy, 9.5 * k, skin)
    _face(ctx, cx, cy, k, expr, mouth, True, skin)
    _cap(ctx, cx, cy, k, trim)


def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Trần Nguyên Hãn.
    view="full": gốc tại điểm chạm đất; view="bust": gốc giữa ngực.
    anim: idle | walk | run | attack | die | dead ; ph ∈ [0, 1).
    expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VISEME:
        mouth = "X"
    if view == "bust":
        _draw_bust(ctx, kit, expr, mouth)
    else:
        _draw_full(ctx, kit, anim, ph % 1.0, expr, mouth)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
