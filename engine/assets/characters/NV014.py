# -*- coding: utf-8 -*-
"""NV014 - Lưu Long, phó tướng Đông Hán (năm 40-41). Cutout 2D vẽ bằng cairo.

Gốc (0,0): điểm chạm đất khi view="full"; giữa ngực khi view="bust".
Nguồn sáng: trên bên trái. Chỉ dùng math và engine.rig. Không đọc file, không random toàn cục.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose, _weapon

META = {"id": "NV014", "ten": "Lưu Long", "height": 1.0}

TAU = math.tau
HAIR_RGB = hex2rgb("#333333")          # màu tóc, râu, lông mày (từ series bible)
DARK = (0.08, 0.05, 0.04)
LIP = (0.62, 0.30, 0.26)
TEETH = (0.97, 0.96, 0.92)

# Khẩu hình tiếng Việt: (rộng, cao) theo đơn vị R (bán kính đầu)
VISEMES = {
    "X": (0.50, 0.00),   # ngậm: m, b, p
    "A": (0.34, 0.46),   # a, ă, â
    "E": (0.46, 0.24),   # e, ê
    "I": (0.52, 0.10),   # i, y: môi kéo ngang, khe răng hẹp
    "O": (0.24, 0.28),   # o, ô, ơ
    "U": (0.16, 0.14),   # u, ư
    "F": (0.40, 0.08),   # ph, v: răng trên chạm môi dưới
}

# Lông mày: (độ nghiêng phần trong, độ nhô)
BROW = {
    "neutral": (0.00, 0.00), "smile": (-0.04, 0.04), "angry": (0.22, -0.02),
    "determined": (0.10, 0.00), "shout": (0.26, 0.04), "sad": (-0.22, 0.06),
    "fear": (-0.06, 0.16),
}
# Độ cong khóe miệng (dương = cười)
CORNER = {"neutral": 0.0, "smile": 0.18, "sad": -0.16, "angry": -0.08,
          "determined": -0.03, "shout": -0.06, "fear": -0.02}
MOUTH_SCALE = {"shout": 1.35, "fear": 1.15, "determined": 0.9}


def _colors(kit):
    return {
        "cloth": hex2rgb(kit.get("mau_ao", "#212121")),
        "armor": hex2rgb(kit.get("mau_giap", "#424242")),
        "red": hex2rgb(kit.get("mau_vien", "#D32F2F")),
        "skin": hex2rgb(kit.get("mau_da", "#D9B38C")),
        "black": hex2rgb(kit.get("mau_co", "#000000")),
    }


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


# ---------------------------------------------------------------- mặt
def _eye(ctx, ex, ey, R, expr):
    if expr == "fear":                       # mắt mở to, lòng trắng + đồng tử
        _circle(ctx, ex, ey, 0.15 * R, (0.97, 0.96, 0.92), lw=1)
        _circle(ctx, ex, ey, 0.08 * R, DARK, outline=False)
    elif expr == "smile":                    # mắt cong cười (hình vòm)
        ctx.arc(ex, ey + 0.06 * R, 0.13 * R, math.pi * 1.15, math.pi * 1.85)
        ctx.set_line_width(max(1.0, 0.09 * R)); _c(ctx, DARK); ctx.stroke()
    elif expr in ("angry", "determined", "shout"):   # mắt híp, mí trên sụp
        _poly(ctx, [(ex - 0.16 * R, ey), (ex, ey - 0.07 * R), (ex + 0.16 * R, ey),
                    (ex + 0.1 * R, ey + 0.07 * R), (ex - 0.1 * R, ey + 0.07 * R)], DARK, outline=False)
    elif expr == "sad":                      # mắt rủ, mí trên hạ xuống ngoài
        _poly(ctx, [(ex - 0.14 * R, ey - 0.06 * R), (ex + 0.14 * R, ey - 0.01 * R),
                    (ex + 0.12 * R, ey + 0.07 * R), (ex - 0.12 * R, ey + 0.07 * R)], DARK, outline=False)
    else:
        _circle(ctx, ex, ey, 0.10 * R, DARK, outline=False)


def _mouth(ctx, mx, my, R, expr, mouth):
    w0, h0 = VISEMES.get(mouth, VISEMES["X"])
    w = w0 * R
    h = h0 * R * MOUTH_SCALE.get(expr, 1.0)
    c = CORNER.get(expr, 0.0) * R
    lw = max(1.2, 0.12 * R)
    if mouth == "X" or h < 0.06 * R:           # môi khép: một vạch đậm, môi dưới hơi đỏ
        ctx.move_to(mx - w / 2, my - c)
        ctx.curve_to(mx, my + 0.03 * R, mx, my + 0.03 * R, mx + w / 2, my - c)
        ctx.set_line_width(lw); _c(ctx, DARK); ctx.stroke()
        if mouth == "F":                       # răng trên chạm môi dưới
            _poly(ctx, [(mx - w * 0.4, my - c - 0.03 * R), (mx + w * 0.4, my - c - 0.03 * R),
                        (mx + w * 0.4, my - c + 0.01 * R), (mx - w * 0.4, my - c + 0.01 * R)],
                  TEETH, outline=False)
        if mouth == "I":                       # khe răng hẹp, mép kéo ngang
            _seg(ctx, (mx - w * 0.45, my - c - 0.01 * R), (mx + w * 0.45, my - c - 0.01 * R),
                 max(1.0, 0.07 * R), (0.97, 0.96, 0.92), outline=False)
        return
    # miệng mở: viền elip có độ cong khóe, môi màu hồng sẫm
    pts = []
    for i in range(16):
        t = TAU * i / 16
        cs, sn = math.cos(t), math.sin(t)
        pts.append((mx + w / 2 * cs, my + h / 2 * sn - c * cs * cs))
    _poly(ctx, pts, LIP, lw=max(1.0, 0.1 * R))
    inner = [(mx + (x - mx) * 0.78, my + (y - my) * 0.74) for x, y in pts]
    _poly(ctx, inner, (0.22, 0.07, 0.06), outline=False)
    if h > 0.2 * R and mouth != "U":        # răng trên thấp
        _poly(ctx, [(mx - w / 2 * 0.7, my - h / 2 * 0.55 - c * 0.4), (mx + w / 2 * 0.7, my - h / 2 * 0.55 - c * 0.4),
                    (mx + w / 2 * 0.7, my - h / 2 * 0.1), (mx - w / 2 * 0.7, my - h / 2 * 0.1)],
              TEETH, outline=False)
    if mouth == "U":                          # môi chu lại
        _circle(ctx, mx, my, max(0.8, h / 2 + 0.03 * R), LIP, outline=False)
        _circle(ctx, mx, my, max(0.6, h / 2 - 0.01 * R), (0.22, 0.07, 0.06), outline=False)


def _head(ctx, cx, cy, R, expr, mouth, C):
    skin = C["skin"]
    ctx.save()
    ctx.arc(cx, cy, R, 0, TAU); ctx.clip()
    _c(ctx, shade(skin, 0.80)); ctx.paint()              # phần tối bên phải
    _c(ctx, skin); ctx.arc(cx - 0.2 * R, cy - 0.2 * R, 0.95 * R, 0, TAU); ctx.fill()
    # bóng đổ dưới vành mũ trên trán
    _c(ctx, shade(skin, 0.6), 0.55)
    ctx.rectangle(cx - R, cy - 0.5 * R, 2 * R, 0.14 * R); ctx.fill()
    # bóng dưới cằm
    _c(ctx, shade(skin, 0.7), 0.5)
    ctx.arc(cx, cy + 1.05 * R, 0.6 * R, 0, TAU); ctx.fill()
    ctx.restore()
    ctx.arc(cx, cy, R, 0, TAU); ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    # tai
    _circle(ctx, cx - R * 0.95, cy + 0.05 * R, 0.22 * R, shade(skin, 0.9), lw=1.2)
    # quai nón hai bên (sát tai, không che miệng)
    _poly(ctx, [(cx - 0.62 * R, cy + 0.10 * R), (cx - 0.42 * R, cy + 0.10 * R),
                (cx - 0.30 * R, cy + 0.62 * R), (cx - 0.55 * R, cy + 0.60 * R)], HAIR_RGB, lw=1.0)
    # mũi
    _seg(ctx, (cx + 0.05 * R, cy - 0.05 * R), (cx + 0.14 * R, cy + 0.22 * R), max(1.0, 0.09 * R),
         shade(skin, 0.72), outline=False)
    # ria mép ngay trên khóe miệng
    _seg(ctx, (cx - 0.02 * R, cy + 0.36 * R), (cx + 0.34 * R, cy + 0.34 * R), max(1.2, 0.12 * R),
         HAIR_RGB, outline=False)
    # râu cằm: chỉ dưới đường môi dưới, không đè lên miệng
    _poly(ctx, [(cx - 0.22 * R, cy + 0.84 * R), (cx + 0.22 * R, cy + 0.84 * R),
                (cx + 0.14 * R, cy + 1.14 * R), (cx - 0.14 * R, cy + 1.14 * R)], HAIR_RGB, lw=1.0)
    # mắt và lông mày
    lx, rx = cx - 0.36 * R, cx + 0.36 * R
    ey = cy - 0.1 * R
    _eye(ctx, lx, ey, R, expr)
    _eye(ctx, rx, ey, R, expr)
    tilt, raise_ = BROW.get(expr, (0.0, 0.0))
    by = cy - 0.3 * R - raise_ * R
    bw = max(1.0, 0.09 * R)
    _seg(ctx, (lx - 0.22 * R, by - tilt * 0.4 * R), (lx + 0.22 * R, by + tilt * R), bw, HAIR_RGB, outline=False)
    _seg(ctx, (rx - 0.22 * R, by + tilt * R), (rx + 0.22 * R, by - tilt * 0.4 * R), bw, HAIR_RGB, outline=False)
    # miệng
    _mouth(ctx, cx + 0.04 * R, cy + 0.5 * R, R, expr, mouth)
    # mũ trụ đen (Han): vỏ, dải đỏ, tua đỏ phía sau
    _seg(ctx, (cx - 0.95 * R, cy - 0.2 * R), (cx - 1.35 * R, cy + 0.35 * R), max(1.5, 0.14 * R), C["red"])
    _circle(ctx, cx - 1.38 * R, cy + 0.4 * R, 0.1 * R, C["red"], lw=1)
    ctx.move_to(cx - 1.05 * R, cy - 0.42 * R)
    ctx.arc(cx, cy - 0.02 * R, 1.06 * R, math.pi, TAU)
    ctx.line_to(cx + 1.06 * R, cy - 0.42 * R)
    ctx.close_path()
    _c(ctx, C["armor"]); ctx.fill_preserve()
    ctx.set_line_width(2); _c(ctx, OUTLINE); ctx.stroke()
    # mặt tối của mũ (bên phải) và dải đỏ
    _poly(ctx, [(cx + 0.2 * R, cy - 0.9 * R), (cx + 1.0 * R, cy - 0.5 * R),
                (cx + 1.0 * R, cy - 0.42 * R), (cx + 0.2 * R, cy - 0.42 * R)], shade(C["armor"], 0.6), outline=False)
    _poly(ctx, [(cx - 1.06 * R, cy - 0.42 * R), (cx + 1.06 * R, cy - 0.42 * R),
                (cx + 1.06 * R, cy - 0.31 * R), (cx - 1.06 * R, cy - 0.31 * R)], C["red"], lw=1.2)
    # phản quang trên đỉnh mũ bên trái
    _seg(ctx, (cx - 0.5 * R, cy - 0.85 * R), (cx - 0.1 * R, cy - 0.95 * R), max(1.0, 0.08 * R),
         mix(C["armor"], (1, 1, 1), 0.35), outline=False)


# ---------------------------------------------------------------- thân
def _scales(ctx, quad, armor):
    """Hàng vảy: vạch ngang tối và đổ khối nửa phải (ngược nguồn sáng)."""
    dark = shade(armor, 0.65)
    for i in range(1, 4):
        t = i / 4
        a1 = mix(quad[0], quad[3], t); a2 = mix(quad[1], quad[2], t)
        _seg(ctx, a1, a2, 1.2, dark, outline=False)
    mid = ((quad[1][0] + quad[2][0]) / 2, (quad[1][1] + quad[2][1]) / 2)
    _poly(ctx, [mid, quad[1], quad[2], (quad[2][0] + 3, quad[2][1])], shade(armor, 0.72), outline=False)


def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 15)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7, col)
    _seg(ctx, e, h, 6, col)
    return e, h, a[0] + a[1]


# ---------------------------------------------------------------- toàn thân
def _draw_full(ctx, kit, anim, ph, expr, mouth, C):
    p = pose(anim, ph, "thrust")          # kích: đâm/chém theo bộ tấn công giáo
    pants = mix(C["cloth"], (0.3, 0.3, 0.3), 0.2)
    lean, bob = p["lean"], p["bob"]

    # bóng đổ dưới chân (lệch về phải theo nguồn sáng trái trên)
    ctx.save()
    ctx.translate(6, 1); ctx.scale(1.0, 0.14); ctx.arc(0, 0, 40, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.38); ctx.fill()

    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - bob)
    sh = _pt(hip, 180 + lean, 30)
    hd = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col); _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.12, 0.10, 0.08), lw=1)

    # tay xa + kích
    eB, hB, aB = _arm(ctx, sh, p["armB"], shade(C["cloth"], 0.7), C["skin"])
    _circle(ctx, hB[0], hB[1], 3.2, C["skin"], lw=1)
    _weapon(ctx, "halberd", hB, aB, kit, 0.0, ph)
    leg(p["legB"], shade(pants, 0.7))

    # thân: giáp vảy đen, đổ khối phải; áo đỏ trong ở cổ và gấu
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, C["armor"])
    _scales(ctx, torso, C["armor"])
    _seg(ctx, (sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), 3, C["red"], outline=False)
    # váy giáp và gấu đỏ
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(C["armor"], 0.85), lw=1.5)
    _seg(ctx, (hip[0] - 14, hip[1] + 15), (hip[0] + 14, hip[1] + 15), 3, C["red"], outline=False)
    leg(p["legF"], pants)

    # cổ + đầu
    _seg(ctx, (hd[0] - 1, hd[1] + 6), (sh[0], sh[1] - 2), 4, shade(C["skin"], 0.85), outline=False)
    _head(ctx, hd[0], hd[1], 9.5, expr, mouth, C)

    # tay gần: cổ tay đỏ ở đầu bàn tay
    eF, hF, aF = _arm(ctx, sh, p["armF"], C["cloth"], C["skin"])
    _seg(ctx, _pt(eF, aF, 11), hF, 4.0, C["red"], outline=False)
    _circle(ctx, hF[0], hF[1], 3.2, C["skin"], lw=1)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _draw_bust(ctx, kit, expr, mouth, C):
    armor, red = C["armor"], C["red"]
    quad = [(-62, -18), (-30, -30), (30, -30), (62, -18), (70, 80), (-70, 80)]
    ctx.save()
    ctx.move_to(*quad[0])
    for q in quad[1:]:
        ctx.line_to(*q)
    ctx.close_path(); ctx.clip()
    _c(ctx, shade(armor, 0.6)); ctx.paint()                # nửa phải tối
    _c(ctx, armor); ctx.arc(-35, 10, 105, 0, TAU); ctx.fill()
    _c(ctx, mix(armor, (1, 1, 1), 0.18), 0.6)              # phản quang vai trái
    ctx.arc(-50, -22, 22, 0, TAU); ctx.fill()
    ctx.restore()
    # vảy đen
    for i in range(6):
        y = -6 + i * 16
        _seg(ctx, (-68, y), (68, y), 1.4, shade(armor, 0.6), outline=False)
        for j in range(-4, 5):
            x = j * 16 + (8 if i % 2 else 0)
            _seg(ctx, (x, y), (x, y + 8), 1.0, shade(armor, 0.55), outline=False)
    ctx.move_to(*quad[0]); ctx.line_to(*quad[1]); ctx.line_to(*quad[2]); ctx.line_to(*quad[3])
    ctx.line_to(*quad[4]); ctx.line_to(*quad[5]); ctx.close_path()
    ctx.set_line_width(2.5); _c(ctx, OUTLINE); ctx.stroke()
    # khóa vai
    _circle(ctx, -58, -18, 14, shade(armor, 1.1), lw=2)
    _circle(ctx, 58, -18, 14, shade(armor, 1.1), lw=2)
    # áo đỏ trong (cổ chữ V)
    _poly(ctx, [(-22, -30), (22, -30), (0, -4)], red, lw=1.5)
    # cổ: bóng đổ dưới cằm lên cổ
    _poly(ctx, [(-13, -34), (13, -34), (13, -18), (-13, -18)], shade(C["skin"], 0.85), lw=1.5)
    _head(ctx, 0, -54, 27, expr, mouth, C)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Lưu Long. Xem mô tả ở đầu module."""
    if expr not in BROW:
        expr = "neutral"
    if mouth not in VISEMES:
        mouth = "X"
    C = _colors(kit)
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit, expr, mouth, C)
    else:
        _draw_full(ctx, kit, anim, ph, expr, mouth, C)
    ctx.restore()
