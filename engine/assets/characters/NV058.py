# -*- coding: utf-8 -*-
"""NV058 – Trinh sát Bạch Đằng (năm 938).
Cutout 2D bằng cairo. Nguồn sáng trên-trái, mảng tối bên phải, bóng dưới chân.
view="full": gốc ở điểm chạm đất, 100 đơn vị = 1,8 m, quay mặt sang phải.
view="bust": cận cảnh nửa người, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

TAU = math.tau
META = {"id": "NV058", "ten": "Trinh sát Bạch Đằng", "height": 1.0}

ACCENT = hex2rgb("#2E86C1")      # màu nhân vật: sash và dải thắt lưng
IRON = (0.80, 0.82, 0.85)
WOOD = (0.42, 0.28, 0.16)
BRONZE = (0.66, 0.52, 0.24)
RATTAN = (0.62, 0.48, 0.25)
HAIR = (0.08, 0.06, 0.05)
LIP = (0.55, 0.24, 0.18)
MOUTH_IN = (0.22, 0.07, 0.05)
WHITE = (0.96, 0.95, 0.92)
PUPIL = (0.05, 0.03, 0.02)
LEATHER = (0.25, 0.16, 0.10)
LIGHT_EDGE = (1.0, 0.92, 0.75)


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.5):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _limb(ctx, p, q, w, col):
    """Chi có bóng: lớp tối lệch về phải, lớp sáng đè lên."""
    _seg(ctx, (p[0] + 1.5, p[1] + 1), (q[0] + 1.5, q[1] + 1), w, shade(col, 0.68))
    _seg(ctx, p, q, w, col)


def _ground(ctx, rx, ry=6):
    ctx.save()
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()


def _kit(kit):
    def h(k, d):
        return hex2rgb(kit.get(k) or d)
    K = dict(ao=h("mau_ao", "#1565C0"), giap=h("mau_giap", "#5D4037"), vien=h("mau_vien", "#FFCA28"),
             da=h("mau_da", "#C68E5A"), mu=kit.get("mu") or "conical_bronze",
             khien=kit.get("khien") or "rattan_round")
    K["tunic"] = shade(K["ao"], 0.62)     # áo ngắn tối màu
    K["pants"] = shade(K["ao"], 0.42)
    return K


# ---------------------------------------------------------------- tư thế
def _pose(anim, ph):
    s = math.sin(TAU * ph)
    p = dict(bob=0.0, lean=0.0, legF=(0, 4), legB=(0, 4), armF=(12, 28), armB=(30, 50), rot=0.0)
    if anim == "idle":
        p["bob"] = 0.8 * s
        p["armB"] = (32, 52)
    elif anim in ("walk", "run"):
        run = anim == "run"
        amp = 36 if run else 24
        lift = 30 if run else 16
        c = max(0.0, -math.cos(TAU * ph))
        d = max(0.0, math.cos(TAU * ph))
        p["legF"] = (amp * s, 8 + lift * c)
        p["legB"] = (-amp * s, 8 + lift * d)
        p["bob"] = 2.5 * abs(s) * (1.6 if run else 1.0)
        p["lean"] = 12 if run else 4
        sw = (34 if run else 18) * s
        p["armF"] = (10 - sw, 70 if run else 25)
        p["armB"] = (30 + sw, 70 if run else 45)
    elif anim == "attack":          # chém dao: bổ từ trên xuống
        p["legF"] = (22, 10)
        p["legB"] = (-18, 6)
        if ph < 0.35:
            k = ph / 0.35
            p["armF"] = (40 + 110 * k, 35)
            p["lean"] = -2 * k
        elif ph < 0.65:
            k = (ph - 0.35) / 0.3
            p["armF"] = (150 - 125 * k, 20 - 15 * k)
            p["lean"] = 12 * k
        else:
            k = (ph - 0.65) / 0.35
            p["armF"] = (25 + 10 * k, 25)
            p["lean"] = 12 * (1 - k)
        p["armB"] = (60, 40)
    elif anim == "die":
        p["rot"] = -95 * min(1.0, ph * 1.3)
        p["armF"] = (60 + 60 * ph, 30)
        p["armB"] = (80, 20)
        p["legF"] = (20 * ph, 20)
        p["legB"] = (-10, 10)
    elif anim == "dead":
        p["rot"] = -95
        p["armF"] = (120, 30)
        p["armB"] = (90, 10)
        p["legF"] = (20, 20)
        p["legB"] = (-10, 10)
    return p


# ---------------------------------------------------------------- mặt
def _face(ctx, cx, cy, R, expr, mouth, skin):
    def P(x, y):
        return (cx + x * R, cy + y * R)

    lid = {"angry": 0.35, "determined": 0.30, "smile": 0.25, "sad": 0.10}.get(expr, 0.0)
    er = {"fear": 0.15, "shout": 0.13}.get(expr, 0.12)
    # mắt (gần và xa)
    for ex, sc in ((0.2, 1.0), (-0.2, 0.8)):
        ec = P(ex, -0.1)
        r = er * R * sc
        _circle(ctx, ec[0], ec[1], r, WHITE, outline=False)
        _circle(ctx, ec[0] + 0.03 * R, ec[1], 0.07 * R, PUPIL, outline=False)
        _circle(ctx, ec[0] + 0.05 * R, ec[1] - 0.03 * R, 0.02 * R, (1, 1, 1), outline=False)
        if lid > 0:
            top = ec[1] - r - 1
            bot = ec[1] - r + 2 * r * lid
            _poly(ctx, [(ec[0] - r - 1, top), (ec[0] + r + 1, top), (ec[0] + r + 1, bot), (ec[0] - r - 1, bot)],
                  skin, outline=False)
            _seg(ctx, (ec[0] - r, bot), (ec[0] + r, bot), 1.6, OUTLINE, outline=False)
        else:
            _seg(ctx, (ec[0] - r, ec[1] - r * 0.9), (ec[0] + r, ec[1] - r * 0.9), 1.4, OUTLINE, outline=False)
    # lông mày theo biểu cảm (đậm hơn để đọc ở cỡ nhỏ)
    brow = {
        "angry": ((-0.12, -0.36), (0.12, -0.22)),
        "sad": ((-0.12, -0.24), (0.12, -0.36)),
        "fear": ((-0.12, -0.36), (0.12, -0.42)),
        "shout": ((-0.12, -0.36), (0.12, -0.36)),
        "smile": ((-0.12, -0.32), (0.12, -0.36)),
        "determined": ((-0.12, -0.29), (0.12, -0.29)),
    }.get(expr, ((-0.12, -0.30), (0.12, -0.30)))
    for ex in (0.2, -0.2):
        a, b = brow
        _seg(ctx, P(ex + a[0], a[1]), P(ex + b[0], b[1]), 3.2 if expr != "determined" else 4.0,
             HAIR, outline=False)
    # mũi
    _seg(ctx, P(0.30, -0.06), P(0.38, 0.10), 1.8, shade(skin, 0.8), outline=False)
    _seg(ctx, P(0.29, 0.13), P(0.37, 0.14), 1.4, shade(skin, 0.7), outline=False)
    _mouth(ctx, cx, cy, R, mouth, expr)


def _mouth(ctx, cx, cy, R, code, expr):
    """Khẩu hình tiếng Việt: X ngậm, A, E, I, O, U, F (răng trên chạm môi dưới)."""
    lift = {"smile": -0.035, "sad": 0.035, "angry": 0.02, "fear": 0.02}.get(expr, 0.0)
    k = 1.25 if expr == "shout" else 1.0
    mx, my = 0.26, 0.44

    def P(x, y):
        return (cx + x * R, cy + y * R)

    if code == "A":
        _ell(ctx, *P(mx, my), 0.08 * k * R, 0.11 * k * R, MOUTH_IN, lw=1.2)
        _ell(ctx, *P(mx, my + 0.05 * k), 0.04 * k * R, 0.025 * k * R, (0.75, 0.35, 0.35), False)
    elif code == "E":
        _ell(ctx, *P(mx, my + lift * 0.5), 0.09 * k * R, 0.055 * k * R, MOUTH_IN, lw=1.2)
    elif code == "I":
        _poly(ctx, [P(mx - 0.11, my + lift), P(mx, my - 0.01), P(mx + 0.11, my + lift), P(mx, my + 0.05)],
              MOUTH_IN, lw=1.3)
    elif code == "O":
        _ell(ctx, *P(mx, my), 0.075 * k * R, 0.09 * k * R, LIP, lw=1.3)
        _ell(ctx, *P(mx, my), 0.05 * k * R, 0.065 * k * R, MOUTH_IN, False)
    elif code == "U":
        _ell(ctx, *P(mx, my), 0.065 * k * R, 0.055 * k * R, LIP, lw=1.3)
        _ell(ctx, *P(mx, my), 0.035 * k * R, 0.03 * k * R, MOUTH_IN, False)
    elif code == "F":
        _poly(ctx, [P(mx - 0.09, my - 0.03), P(mx + 0.09, my - 0.03), P(mx + 0.09, my + 0.01),
                    P(mx - 0.09, my + 0.01)], WHITE, lw=1.2)
        _ell(ctx, *P(mx, my + 0.035), 0.1 * k * R, 0.035 * k * R, LIP, lw=1.2)
    else:  # X: ngậm, môi khép (m, b, p) – viền nâu đậm để đọc được
        _seg(ctx, P(mx - 0.10, my + lift * 0.6), P(mx + 0.10, my + lift * 0.6), 3.4, OUTLINE, outline=False)
        _seg(ctx, P(mx - 0.09, my + lift * 0.6), P(mx + 0.09, my + lift * 0.6), 2.2, LIP, outline=False)
        _ell(ctx, *P(mx, my + 0.035), 0.05 * R, 0.014 * R, OUTLINE, False)


def _hat(ctx, cx, cy, R, style, K):
    if style == "conical_bronze":
        top = (cx + 0.1 * R, cy - 2.0 * R)
        _poly(ctx, [(cx - 1.5 * R, cy - 0.42 * R), (cx + 1.5 * R, cy - 0.42 * R), top], BRONZE)
        # bóng bên phải nón
        _poly(ctx, [(cx + 0.2 * R, cy - 0.42 * R), (cx + 1.5 * R, cy - 0.42 * R), top], shade(BRONZE, 0.7),
              outline=False)
        _seg(ctx, (cx - 1.5 * R, cy - 0.42 * R), (cx + 1.5 * R, cy - 0.42 * R), 2.5, K["vien"], outline=False)
        _circle(ctx, top[0], top[1] + 0.05 * R, 0.14 * R, K["vien"], lw=1.0)
    else:  # khăn đầu dự phòng
        _poly(ctx, [(cx - 1.1 * R, cy - 0.5 * R), (cx + 1.1 * R, cy - 0.45 * R),
                    (cx + 1.0 * R, cy - 0.8 * R), (cx - 1.0 * R, cy - 0.85 * R)], K["ao"])


def _head(ctx, hc, R, K, expr, mouth):
    # tai: vẽ trước đầu, ở mép sau, chỉ nửa ngoài lộ ra. 21/12 lần 2, báo cáo máy 2 (P12 ~33:00): tai ở
    # (−0,66; 0,04) bán kính 0,17R nằm trọn trong mặt (đầu bán kính R), viền tai và lõi tối thành vòng quanh mắt
    _ell(ctx, hc[0] - 0.96 * R, hc[1] + 0.08 * R, 0.15 * R, 0.21 * R, K["da"], lw=1.2)
    _seg(ctx, (hc[0] - 1.02 * R, hc[1] + 0.0 * R), (hc[0] - 1.0 * R, hc[1] + 0.16 * R), 1.0,
         shade(K["da"], 0.72), outline=False)
    _circle(ctx, hc[0], hc[1], R, shade(K["da"], 0.8))              # nửa tối
    _circle(ctx, hc[0] - 0.5, hc[1] - 0.5, R - 0.9, K["da"], outline=False)  # nửa sáng
    # búi tóc nối với tóc gáy (sau đầu, dưới nón)
    _circle(ctx, hc[0] - 0.62 * R, hc[1] - 0.80 * R, 0.42 * R, HAIR, outline=False)
    _seg(ctx, (hc[0] - 0.9 * R, hc[1] - 0.45 * R), (hc[0] - 0.55 * R, hc[1] - 0.8 * R), 0.5 * R, HAIR, outline=False)
    _face(ctx, hc[0], hc[1], R, expr, mouth, K["da"])
    _hat(ctx, hc[0], hc[1], R, K["mu"], K)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, K, anim, ph, expr, mouth):
    p = _pose(anim, ph)
    dead = anim in ("dead", "die")
    _ground(ctx, 60 if dead else 34, 6)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0.0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    hc = _pt(sh, 180 + lean, 14)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 9, col)
        _limb(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)
        return f

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 7, col)
        _limb(ctx, e, h, 6, col)
        return h

    # khiên mây đeo sau lưng
    _circle(ctx, sh[0] - 12, sh[1] + 14, 12, RATTAN)
    _circle(ctx, sh[0] - 12, sh[1] + 14, 3, K["vien"], outline=False)
    # cánh tay xa và chân xa
    hB = arm(p["armB"], shade(K["tunic"], 0.8))
    _circle(ctx, hB[0], hB[1], 3.2, shade(K["da"], 0.85), lw=1)
    leg(p["legB"], shade(K["pants"], 0.7))
    # thân áo ngắn
    tl = (hip[0] - 11 * n[0], hip[1] - 11 * n[1])
    tr = (hip[0] + 11 * n[0], hip[1] + 11 * n[1])
    sr = (sh[0] + 9 * n[0], sh[1] + 9 * n[1])
    sl = (sh[0] - 9 * n[0], sh[1] - 9 * n[1])
    _poly(ctx, [tl, tr, sr, sl], K["tunic"])
    _poly(ctx, [mix(tl, tr, 0.4), tr, sr, mix(sl, sr, 0.4)], shade(K["tunic"], 0.7), outline=False)
    # áo giáp da bên ngoài
    vest = [mix(tl, tr, 0.12), mix(tl, tr, 0.88), mix(sl, sr, 0.88), mix(sl, sr, 0.12)]
    _poly(ctx, vest, K["giap"], lw=1.2)
    # viền sáng cạnh trái (nguồn sáng trên-trái)
    _seg(ctx, mix(sl, sr, 0.2), mix(tl, tr, 0.2), 1.6, mix(K["giap"], LIGHT_EDGE, 0.35), outline=False)
    # dải sash màu nhân vật, kẹp trong thân
    ctx.save()
    ctx.move_to(*tl); ctx.line_to(*tr); ctx.line_to(*sr); ctx.line_to(*sl); ctx.close_path(); ctx.clip()
    _seg(ctx, (hip[0] - 14, hip[1] - 3), (hip[0] + 14, hip[1] - 3), 4, ACCENT, outline=False)
    ctx.restore()
    # vạt áo ngắn
    _poly(ctx, [(hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), (hip[0] + 14, hip[1] + 12),
                (hip[0] - 14, hip[1] + 12)], shade(K["tunic"], 0.9), lw=1.4)
    _seg(ctx, (hip[0] - 14, hip[1] + 12), (hip[0] + 14, hip[1] + 12), 2, K["vien"], outline=False)
    # dao đeo hông khi không chiến đấu
    if anim not in ("attack",):
        _seg(ctx, (hip[0] - 6, hip[1] - 2), (hip[0] - 15, hip[1] + 14), 3, LEATHER, outline=False)
    # chân gần, cổ, đầu
    leg(p["legF"], K["pants"])
    _seg(ctx, sh, hc, 6, shade(K["da"], 0.85))
    _head(ctx, hc, 11.0, K, expr, mouth)
    # cánh tay gần và dao (cổ tay nối chuôi dao)
    hF = arm(p["armF"], K["tunic"])
    _circle(ctx, hF[0], hF[1], 3.2, K["da"], lw=1)
    if anim == "attack":
        a = math.radians(p["armF"][0])
        d = (math.sin(a), math.cos(a))
        _dagger(ctx, hF, d, K)
    ctx.restore()


def _dagger(ctx, h, d, K):
    """Dao ngắn: cán gỗ nối tay, tsuba (vành) màu viền, lưỡi sắt."""
    tip = (h[0] + d[0] * 30, h[1] + d[1] * 30)
    _seg(ctx, (h[0] - d[0] * 6, h[1] - d[1] * 6), h, 3.5, WOOD)
    n = (-d[1], d[0])
    _seg(ctx, (h[0] + n[0] * 5, h[1] + n[1] * 5), (h[0] - n[0] * 5, h[1] - n[1] * 5), 2, K["vien"])
    _seg(ctx, (h[0] + d[0] * 2, h[1] + d[1] * 2), (tip[0] - d[0] * 3, tip[1] - d[1] * 3), 3.2, IRON)
    _poly(ctx, [(tip[0] - d[0] * 3 + n[0] * 2.2, tip[1] - d[1] * 3 + n[1] * 2.2), tip,
                (tip[0] - d[0] * 3 - n[0] * 2.2, tip[1] - d[1] * 3 - n[1] * 2.2)], IRON, lw=1)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, K, ph, expr, mouth):
    s = math.sin(TAU * ph)
    ctx.translate(0, 1.2 * s)
    # cổ (trước thân để thân che chân cổ)
    _poly(ctx, [(-8, -40), (8, -40), (9, -50), (-9, -50)], shade(K["da"], 0.85), lw=1.2)
    # thân áo: vai bo tròn, nền tối
    body = [(-40, 70), (-42, -28), (-30, -42), (-14, -46), (14, -46), (30, -42), (42, -28), (40, 70)]
    _poly(ctx, body, K["tunic"])
    ctx.save()
    ctx.move_to(*body[0])
    for q in body[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.clip()
    # mảng sáng bên trái (nguồn sáng trên-trái) và tối bên phải
    _poly(ctx, [(-40, -40), (-6, -46), (-6, 70), (-40, 70)], mix(K["tunic"], (1, 1, 1), 0.08), outline=False)
    _poly(ctx, [(10, -46), (42, -28), (40, 70), (8, 70)], shade(K["tunic"], 0.7), outline=False)
    # áo giáp da
    _poly(ctx, [(-30, -30), (-2, -36), (-4, 66), (-34, 66)], K["giap"], lw=1.2)
    _seg(ctx, (-28, -26), (-30, 60), 1.4, mix(K["giap"], LIGHT_EDGE, 0.35), outline=False)
    # sash màu nhân vật, kẹp trong thân
    _seg(ctx, (-44, 12), (44, 12), 7, ACCENT, outline=False)
    _seg(ctx, (-44, 9), (44, 9), 1.6, shade(ACCENT, 1.25), outline=False)
    ctx.restore()
    # viền thân
    ctx.move_to(*body[0])
    for q in body[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    _c(ctx, OUTLINE); ctx.set_line_width(1.8); ctx.stroke()
    # cánh tay gần: nối vai, khuỷu, bàn tay trên thân (không lơ lửng)
    sh, el, hd = (32, -34), (44, 6), (40, 36)
    _limb(ctx, sh, el, 13, K["tunic"])
    _limb(ctx, el, hd, 11, K["tunic"])
    _circle(ctx, hd[0], hd[1] + 2, 6, K["da"], lw=1.5)
    _circle(ctx, sh[0], sh[1], 6.5, K["tunic"], lw=1.5)
    _head(ctx, (0, -66), 22, K, expr, mouth)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    K = _kit(kit)
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, K, ph, expr, mouth)
    else:
        _full(ctx, K, anim, ph, expr, mouth)
    ctx.restore()
