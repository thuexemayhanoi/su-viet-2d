# -*- coding: utf-8 -*-
"""NV063 - Đinh Điền (979-980), đại thần dấy binh nhà Đinh.
Giáp đồng phiến, nón đồng vành vàng, kiếm, khiên mây; quân phục K12 (Đinh-Tiền Lê).
Vẽ bằng cairo theo kiểu cắt giấy. Không chữ Latin trên trang phục.
Ánh sáng: nguồn chính từ trên-trái; mặt tối đổ về phải. Chỉ dùng engine.rig, math."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV063", "ten": "Đinh Điền", "height": 1.0}

TAU = math.tau
SIGNATURE = hex2rgb("#7D6608")
INK = (0.12, 0.08, 0.05)
BEARD = (0.16, 0.11, 0.08)
WHITE = (0.96, 0.94, 0.90)
IRON = (0.78, 0.80, 0.84)
TROUSER = (0.22, 0.16, 0.11)
WOOD = (0.32, 0.20, 0.10)
LIGHT = (1.0, 0.95, 0.80)
LIP = (0.66, 0.30, 0.28)

# biểu cảm -> (độ mở mí, hạ đuôi mày ngoài, hạ đầu mày trong; +: hạ xuống)
EXPR_EYE = {"neutral": (1.0, 0.0, 0.0), "angry": (0.70, 0.06, 0.30), "determined": (0.80, 0.03, 0.18),
            "sad": (0.95, -0.02, -0.22), "shout": (1.30, -0.05, -0.08), "smile": (0.45, 0.0, -0.03),
            "fear": (1.45, -0.10, -0.20)}
# biểu cảm -> độ nâng khóe miệng (+ cong lên)
EXPR_MOUTH = {"neutral": 0.0, "smile": 0.16, "sad": -0.16, "angry": -0.08,
              "determined": -0.02, "shout": 0.0, "fear": -0.04}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(max(rx, 0.05), max(ry, 0.05))
    ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _line(ctx, pts, rgb, w):
    ctx.set_line_cap(1); ctx.set_line_join(1)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_line_width(w); _c(ctx, rgb); ctx.stroke()


def _palette(kit):
    cloth = hex2rgb(kit.get("mau_ao", "#B26A00"))
    giap = mix(hex2rgb(kit.get("mau_giap", "#6D4C41")), (0.78, 0.58, 0.25), 0.55)
    return {
        "cloth": cloth, "giap": giap, "dark": shade(giap, 0.62),
        "gold": hex2rgb(kit.get("mau_vien", "#FFEB3B")),
        "skin": hex2rgb(kit.get("mau_da", "#C68E5A")),
    }


# ---------------------------------------------------------------- nón đồng
def _hat(ctx, pal, hx, top_y, r):
    bronze = mix(pal["giap"], (0.92, 0.72, 0.32), 0.45)
    base = top_y + 0.10 * r
    apex = top_y - 1.30 * r
    lw = max(0.6, 0.12 * r)
    _poly(ctx, [(hx - 0.80 * r, base), (hx + 0.80 * r, base), (hx + 0.12 * r, apex + 0.2 * r), (hx - 0.1 * r, apex)],
          bronze, lw=lw)
    _line(ctx, [(hx - 0.45 * r, base - 0.2 * r), (hx - 0.18 * r, apex + 0.35 * r)], mix(bronze, LIGHT, 0.5), lw)
    _poly(ctx, [(hx - 0.85 * r, base), (hx + 0.85 * r, base), (hx + 0.85 * r, base + 0.14 * r),
                (hx - 0.85 * r, base + 0.14 * r)], pal["gold"], lw=lw)
    _circle(ctx, hx, apex, max(0.8, 0.18 * r), pal["gold"], lw=max(0.5, 0.08 * r))


# ---------------------------------------------------------------- mắt, mày
def _eyes(ctx, cx, cy, r, expr):
    op, out_drop, in_drop = EXPR_EYE.get(expr, EXPR_EYE["neutral"])
    lw_lid = max(0.9, 0.13 * r)
    for ex, inner in ((cx + 0.22 * r, True), (cx + 0.62 * r, False)):
        ey = cy - 0.08 * r
        # lòng trắng mắt rộng hơn, đồng tử to để đọc được ở cỡ nhỏ
        _ell(ctx, ex, ey, 0.22 * r, 0.16 * r * op, WHITE, outline=r > 15, lw=0.6)
        pr = 0.12 * r * (0.85 if expr == "fear" else 1.0)
        _circle(ctx, ex + 0.05 * r, ey + 0.03 * r, pr, INK, outline=False)
        # mí trên: đường đậm, nghiêng theo biểu cảm, nằm sát mắt
        tilt = (in_drop if inner else out_drop) * r
        lid_y = ey - 0.16 * r * op
        _line(ctx, [(ex - 0.24 * r, lid_y + (tilt if inner else 0)),
                    (ex + 0.24 * r, lid_y + (0 if inner else tilt))], INK, lw_lid)
        # lông mày: cao hơn hẳn mí (tránh tạo chữ X), đầu trong hạ khi giận
        by = cy - 0.50 * r
        if inner:
            pts = [(ex - 0.26 * r, by - tilt * 0.8), (ex + 0.24 * r, by + tilt * 1.2)]
        else:
            pts = [(ex - 0.24 * r, by + tilt * 1.2), (ex + 0.26 * r, by - 0.04 * r)]
        _line(ctx, pts, BEARD, max(0.9, 0.14 * r))


# ---------------------------------------------------------------- khẩu hình
def _mouth(ctx, mx, my, r, vis, expr):
    lift = EXPR_MOUTH.get(expr, 0.0) * r
    lw = max(0.8, 0.085 * r)
    w = 0.42 * r
    x0, x1 = mx - w / 2, mx + w / 2
    if vis == "A":                        # mở rộng, to, môi dưới thấy lưỡi
        _ell(ctx, mx, my + 0.02 * r, 0.24 * r, 0.26 * r, INK, outline=r > 15, lw=0.6)
        _ell(ctx, mx, my + 0.14 * r, 0.14 * r, 0.07 * r, LIP)
    elif vis == "O":                      # tròn nhỏ, viền môi sáng
        _ell(ctx, mx, my, 0.15 * r, 0.19 * r, LIP, outline=r > 15, lw=0.7)
        _ell(ctx, mx, my, 0.08 * r, 0.11 * r, INK)
    elif vis == "U":                      # chu môi hẹp, ngang
        _ell(ctx, mx, my, 0.20 * r, 0.09 * r, LIP, outline=r > 15, lw=0.7)
        _ell(ctx, mx, my, 0.10 * r, 0.03 * r, INK)
    elif vis == "E":                      # hé ngang, răng sáng
        ctx.move_to(x0, my + lift)
        ctx.curve_to(x0 + w / 3, my - 0.05 * r, x1 - w / 3, my - 0.05 * r, x1, my + lift)
        ctx.curve_to(x1 - w / 3, my + 0.18 * r, x0 + w / 3, my + 0.18 * r, x0, my + lift)
        ctx.close_path(); _c(ctx, INK); ctx.fill()
        _line(ctx, [(x0 + 0.08 * r, my + lift + 0.03 * r), (x1 - 0.08 * r, my + lift + 0.03 * r)], WHITE,
              max(0.6, 0.06 * r))
    elif vis == "I":                      # cười: khóe kéo lên, lộ răng
        ctx.move_to(x0 - 0.06 * r, my + lift)
        ctx.curve_to(mx, my + 0.24 * r, mx, my + 0.24 * r, x1 + 0.06 * r, my + lift)
        ctx.curve_to(mx, my + 0.10 * r, mx, my + 0.10 * r, x0 - 0.06 * r, my + lift)
        ctx.close_path(); _c(ctx, INK); ctx.fill()
        _line(ctx, [(x0 + 0.04 * r, my + 0.04 * r), (x1 - 0.04 * r, my + 0.04 * r)], WHITE, max(0.6, 0.06 * r))
    elif vis == "F":                      # răng trên chạm môi dưới
        _poly(ctx, [(mx - 0.16 * r, my - 0.05 * r), (mx + 0.16 * r, my - 0.05 * r),
                    (mx + 0.16 * r, my + 0.06 * r), (mx - 0.16 * r, my + 0.06 * r)], WHITE, outline=False)
        _line(ctx, [(x0, my + 0.13 * r), (mx, my + 0.15 * r), (x1, my + 0.13 * r)], INK, lw)
    else:                                 # X: môi khép (m, b, p) và nghỉ
        ctx.move_to(x0, my + lift)
        ctx.curve_to(x0 + w / 3, my + lift * 0.5 + 0.02 * r, x1 - w / 3, my + lift * 0.5 + 0.02 * r, x1, my + lift)
        ctx.set_line_width(lw * 1.2); ctx.set_line_cap(1); _c(ctx, INK); ctx.stroke()


# ---------------------------------------------------------------- đầu
def _head(ctx, pal, cx, cy, r, expr, mouth):
    skin = pal["skin"]
    lw = max(0.6, 0.10 * r)
    _circle(ctx, cx, cy, r, skin, lw=lw)
    ctx.save(); ctx.arc(cx, cy, r, 0, TAU); ctx.clip()
    ctx.rectangle(cx + 0.35 * r, cy - r, r, 2 * r); _c(ctx, shade(skin, 0.68), 0.6); ctx.fill()
    _ell(ctx, cx - 0.35 * r, cy - 0.45 * r, 0.35 * r, 0.22 * r, LIGHT); ctx.restore()
    _circle(ctx, cx - 0.22 * r, cy + 0.12 * r, 0.22 * r, shade(skin, 0.9), lw=lw)
    _eyes(ctx, cx, cy, r, expr)
    _line(ctx, [(cx + 0.48 * r, cy - 0.04 * r), (cx + 0.82 * r, cy + 0.20 * r), (cx + 0.60 * r, cy + 0.26 * r)],
          shade(skin, 0.7), max(0.6, 0.07 * r))
    # ria mỏng nối với râu cằm để thành một khối
    ctx.move_to(cx + 0.30 * r, cy + 0.42 * r)
    ctx.curve_to(cx + 0.45 * r, cy + 0.36 * r, cx + 0.62 * r, cy + 0.40 * r, cx + 0.72 * r, cy + 0.46 * r)
    ctx.set_line_width(max(0.8, 0.09 * r)); ctx.set_line_cap(1); _c(ctx, BEARD); ctx.stroke()
    ctx.move_to(cx + 0.22 * r, cy + 0.66 * r)
    ctx.curve_to(cx + 0.38 * r, cy + 1.12 * r, cx + 0.60 * r, cy + 1.14 * r, cx + 0.68 * r, cy + 0.70 * r)
    ctx.curve_to(cx + 0.60 * r, cy + 0.76 * r, cx + 0.40 * r, cy + 0.76 * r, cx + 0.22 * r, cy + 0.66 * r)
    ctx.close_path(); _c(ctx, BEARD); ctx.fill()
    _mouth(ctx, cx + 0.50 * r, cy + 0.56 * r, r, mouth, expr)
    _hat(ctx, pal, cx, cy - r, r)


def _shadow(ctx, rx, alpha=0.35):
    for k, a in ((1.0, alpha), (0.7, alpha * 0.6)):
        ctx.save(); ctx.scale(rx * k, rx * k * 0.16)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        ctx.set_source_rgba(0.08, 0.05, 0.03, a); ctx.fill()


def _armor_torso(ctx, pal, hip, sh, lean, cloth):
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, shade(cloth, 0.85))
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    plate = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
             (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
             (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, plate, pal["giap"], lw=1.4)
    _poly(ctx, [mix(plate[0], plate[1], 0.55), plate[1], plate[2], mix(plate[3], plate[2], 0.55)], pal["dark"], outline=False)
    for t in (1 / 3, 2 / 3):
        _line(ctx, [mix(plate[0], plate[3], t), mix(plate[1], plate[2], t)], pal["dark"], 1.0)
    _seg(ctx, (hip[0] - 12 * n[0], hip[1] - 12 * n[1] + 4), (hip[0] + 12 * n[0], hip[1] + 12 * n[1] + 4),
         3.5, SIGNATURE, outline=False)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, pal, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    if not p["rot"]:
        _shadow(ctx, 46)
        # bóng tiếp xúc đậm dưới mỗi bàn chân đứng
        ctx.set_source_rgba(0.06, 0.04, 0.02, 0.35)
        ctx.arc(0, 0, 4, 0, TAU); ctx.fill()
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]) if not p["sit"] else (0, -28)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    cloth = pal["cloth"]

    def leg(lg, col):
        k = _pt(hip, lg[0], 25); f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)], INK, lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15); h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col); _seg(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, pal["skin"], lw=1)
        return h, a[0] + a[1]

    def sword(hand, ang):
        a = math.radians(ang); d = (math.sin(a), math.cos(a)); n = (-d[1], d[0])
        tip = (hand[0] + d[0] * 46, hand[1] + d[1] * 46)
        mid = (hand[0] + d[0] * 24, hand[1] + d[1] * 24)
        _poly(ctx, [mid, (tip[0] + n[0] * 1.6, tip[1] + n[1] * 1.6), tip,
                    (mid[0] - n[0] * 2.8, mid[1] - n[1] * 2.8), (hand[0] + n[0] * 2.2, hand[1] + n[1] * 2.2),
                    (hand[0] - n[0] * 2.2, hand[1] - n[1] * 2.2)], IRON, lw=1.0)
        g = (hand[0] + d[0] * 4, hand[1] + d[1] * 4)
        _seg(ctx, (g[0] + n[0] * 7, g[1] + n[1] * 7), (g[0] - n[0] * 7, g[1] - n[1] * 7), 2.6, pal["gold"])
        _seg(ctx, (hand[0] - d[0] * 6, hand[1] - d[1] * 6), hand, 3.6, WOOD)

    hB, aB = arm(p["armB"], shade(cloth, 0.8))
    sword(hB, aB)
    leg(p["legB"], shade(TROUSER, 0.85))
    if anim in ("run", "walk"):
        wave = 4 * math.sin(TAU * ph)
        _poly(ctx, [(sh[0] - 3, sh[1] - 2), (sh[0] + 4, sh[1]), (hip[0] - 14, hip[1] + 34 + wave),
                    (hip[0] - 34, hip[1] + 26 + wave)], shade(SIGNATURE, 0.85), lw=1.2)
    _armor_torso(ctx, pal, hip, sh, lean, cloth)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.92), lw=1.5)
    leg(p["legF"], TROUSER)
    _head(ctx, pal, head[0], head[1], 9.5, expr, mouth)
    hF, aF = arm(p["armF"], cloth)
    _circle(ctx, hF[0] + 4, hF[1] - 4, 17, (0.62, 0.48, 0.25))
    for r in (12, 7):
        ctx.arc(hF[0] + 4, hF[1] - 4, r, 0, TAU); ctx.set_line_width(1.2); _c(ctx, (0.40, 0.28, 0.12)); ctx.stroke()
    _circle(ctx, hF[0] + 4, hF[1] - 4, 3, pal["gold"], outline=False)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, pal, expr, mouth):
    cloth = pal["cloth"]
    r = 27.0
    head = (0, -50)
    _poly(ctx, [(-10, -30), (10, -30), (13, -16), (-13, -16)], shade(pal["skin"], 0.8), lw=1.2)
    _poly(ctx, [(-62, 70), (-58, 10), (-40, -14), (0, -22), (40, -14), (58, 10), (62, 70)], cloth, lw=2.5)
    _poly(ctx, [(4, -18), (40, -14), (58, 10), (62, 70), (6, 70)], shade(cloth, 0.78), outline=False)
    _poly(ctx, [(-16, -20), (16, -20), (0, 12)], shade(cloth, 1.12), lw=1.5)
    _poly(ctx, [(-40, -14), (-14, -20), (-10, 32), (-48, 40)], pal["giap"], lw=2)
    _poly(ctx, [(14, -20), (40, -14), (48, 40), (10, 32)], pal["dark"], lw=2)
    for y in (4, 16, 28):
        _line(ctx, [(-44, y + 4), (-12, y - 2)], shade(pal["giap"], 0.7), 1.0)
        _line(ctx, [(12, y - 2), (44, y + 4)], shade(pal["dark"], 0.7), 1.0)
    _poly(ctx, [(-34, 26), (34, 26), (30, 36), (-30, 36)], SIGNATURE, lw=1.2)
    for x in (-22, -6, 10, 26):
        _circle(ctx, x * 0.9, 16, 2.6, pal["gold"], outline=False)
    _poly(ctx, [(-60, -6), (-46, -22), (-30, -20), (-30, -4), (-40, 10), (-56, 12)], pal["giap"], lw=2)
    _line(ctx, [(-52, -4), (-36, -10)], shade(pal["giap"], 0.6), 1.0)
    _poly(ctx, [(60, -6), (46, -22), (30, -20), (30, -4), (40, 10), (56, 12)], pal["dark"], lw=2)
    _line(ctx, [(52, -4), (36, -10)], shade(pal["dark"], 0.6), 1.0)
    _head(ctx, pal, head[0], head[1], r, expr, mouth)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở chạm đất, mặt quay sang phải, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead; expr: neutral | angry | determined | sad | shout | smile | fear;
    mouth: X | A | E | I | O | U | F."""
    pal = _palette(kit)
    if expr not in EXPR_EYE:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, pal, expr, mouth)
    else:
        _full(ctx, pal, anim, ph, expr, mouth)
    ctx.restore()
