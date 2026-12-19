# -*- coding: utf-8 -*-
"""NV020 – Đô Dương, thủ lĩnh Cửu Chân (năm 42–43), series "Sử Việt 2D".

Vẽ bằng cairo theo kiểu cắt giấy: nét viền nâu sẫm, mảng màu phẳng,
một nguồn sáng từ phía trên-trái (bóng đổ ở phải-dưới), bóng dưới chân.
Không máu me, không chữ Latin trên trang phục.
"""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV020", "ten": "Đô Dương", "height": 1.0}

TAU = math.tau
CHAR_MAU = "#795548"          # màu nhân vật (dải thắt lưng, gam râu)
DARK = (0.16, 0.10, 0.07)     # màu nét và đồng tử
LIGHT_DIR = (-0.45, -0.55)    # hướng tới nguồn sáng (trên-trái), đã chuẩn hóa thô
VISEMES = ("X", "A", "E", "I", "O", "U", "F")

# Lông mày: (y đầu trong, y đầu ngoài) — đơn vị mặt, đầu bán kính 10
BROW = {
    "neutral": (-4.0, -4.2), "smile": (-4.6, -4.6), "angry": (-1.6, -5.4),
    "determined": (-2.6, -4.9), "sad": (-5.6, -3.2), "fear": (-6.0, -6.0),
    "shout": (-4.8, -6.0),
}
# Mí trên: độ hạ mí (0 = mở, +1 = sụp mạnh)
LID = {"neutral": 0.0, "smile": 0.25, "angry": 0.7, "determined": 0.5,
       "sad": 0.45, "fear": -0.2, "shout": 0.1}
# Độ nhếch khóe miệng khi khẩu hình đóng (âm = cười, dương = buồn/giận)
LIFT = {"neutral": 0.0, "smile": -1.1, "angry": 0.6, "determined": 0.2,
        "sad": 1.2, "fear": 0.3, "shout": 0.0}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _palette(kit):
    def g(k, d):
        return hex2rgb(kit.get(k, d))
    cloth = g("mau_ao", "#8D4925")
    return {
        "cloth": cloth,
        "armor": g("mau_giap", "#6D4C41"),
        "trim": g("mau_vien", "#E53935"),
        "skin": g("mau_da", "#C68E5A"),
        "flag": g("mau_co", "#C62828"),
        "sash": hex2rgb(CHAR_MAU),
        "beard": shade(hex2rgb(CHAR_MAU), 0.55),
        "xa": mix(cloth, (0.90, 0.85, 0.75), 0.30),
    }


# ---------------------------------------------------------------- ánh sáng
def _lit_disc(ctx, cx, cy, r, rgb, k=0.35, alpha=0.5):
    """Khối tròn: bóng khuất ở phải-dưới, vùng sáng nhạt ở trái-trên."""
    ctx.save()
    ctx.arc(cx, cy, r, 0, TAU)
    ctx.clip()
    ctx.new_path()
    ctx.rectangle(cx - 2 * r, cy - 2 * r, 4 * r, 4 * r)
    ctx.new_sub_path()
    ctx.arc(cx + LIGHT_DIR[0] * r * k, cy + LIGHT_DIR[1] * r * k, r * 1.02, 0, TAU)
    ctx.set_fill_rule(1)
    _c(ctx, rgb, alpha)
    ctx.fill()
    ctx.new_path()
    ctx.arc(cx + LIGHT_DIR[0] * r * 0.45, cy + LIGHT_DIR[1] * r * 0.45, r * 0.42, 0, TAU)
    _c(ctx, (1, 0.95, 0.85), 0.16)
    ctx.fill()
    ctx.restore()


def _clip_shade(ctx, pts, rgb, alpha=0.4, edge="right"):
    """Bóng đổ bên phải của một hình đa giác (dải sát mép phải)."""
    xs = [p[0] for p in pts]
    x0, x1 = min(xs), max(xs)
    ctx.save()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.clip()
    w = (x1 - x0) * 0.30
    ctx.rectangle(x1 - w, x0 - 200, w + 200, 400)
    _c(ctx, rgb, alpha)
    ctx.fill()
    ctx.restore()


def _ground_shadow(ctx, x, rx=60, alpha=0.28):
    ctx.save()
    ctx.translate(x, 0)
    ctx.scale(1.0, 0.12)
    ctx.arc(0, 0, rx, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, alpha)
    ctx.fill()


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, cx, cy, R, pal, expr, mouth):
    """Đầu với khuôn mặt. Đơn vị nội bộ: đầu bán kính 10, mặt hướng phải."""
    f = R / 10.0
    skin = pal["skin"]
    _circle(ctx, cx, cy, R, skin)
    _lit_disc(ctx, cx, cy, R, shade(skin, 0.6), k=0.22, alpha=0.5)

    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(f, f)
    # râu quai nón
    beard = [(-1.8, -0.5), (0.8, 4.8), (2.8, 8.4), (5.2, 10.8), (7.6, 8.6), (9.4, 4.6),
             (9.6, 0.4), (8.4, 1.6), (7.4, 4.0), (5.2, 5.8), (3.0, 4.4), (1.2, 2.2), (-0.2, 0.6)]
    _poly(ctx, beard, pal["beard"], lw=1.2)
    _seg(ctx, (1.6, 6.6), (3.2, 9.0), 0.6, shade(pal["beard"], 1.5), outline=False)

    # lông mày: cong theo biểu cảm
    yi, yo = BROW.get(expr, BROW["neutral"])
    _seg(ctx, (2.2, yo), (4.5, yi), 1.0, DARK, outline=False)
    _seg(ctx, (5.5, yi), (7.9, yo), 1.0, DARK, outline=False)

    # mắt: lòng trắng, đồng tử, mí trên
    eye_r = 1.3 if expr in ("fear", "shout") else 1.0
    pup = 0.4 if expr == "fear" else 0.7
    lid = LID.get(expr, 0.0)
    for ex, ey in ((3.4, -1.9), (6.6, -1.7)):
        _circle(ctx, ex, ey, eye_r, (0.96, 0.94, 0.90), outline=False)
        _circle(ctx, ex + 0.3, ey + 0.1, pup, DARK, outline=False)
        if lid > 0:  # mí sụp: che phần trên lòng trắng
            _poly(ctx, [(ex - 1.5, ey - 1.6), (ex + 1.5, ey - 1.6),
                        (ex + 1.5, ey - 1.6 + 2.0 * lid), (ex - 1.5, ey - 1.6 + 1.2 * lid + 0.4)],
                  skin, outline=False)
            _seg(ctx, (ex - 1.4, ey - 1.6 + 1.2 * lid), (ex + 1.4, ey - 1.6 + 2.0 * lid), 0.4, DARK, outline=False)

    # mũi, má
    _seg(ctx, (5.6, -1.4), (5.1, 1.9), 0.6, shade(skin, 0.72), outline=False)
    _seg(ctx, (4.5, 2.4), (5.6, 2.3), 0.5, shade(skin, 0.6), outline=False)
    if expr in ("smile", "shout"):
        ctx.set_source_rgba(0.85, 0.35, 0.25, 0.4)
        ctx.arc(4.2, 1.3, 1.1, 0, TAU); ctx.fill()

    _mouth(ctx, 6.0, 3.4, mouth, expr)

    # khăn đỏ, đuôi khăn về phía sau
    trim = pal["trim"]
    _poly(ctx, [(-9.6, -6.2), (-13.8, -2.8), (-14.8, 1.8), (-11.2, -0.4), (-9.2, -4.2)], shade(trim, 0.85))
    _poly(ctx, [(-9.8, -3.2), (9.8, -4.0), (9.2, -8.0), (-9.4, -7.4)], trim)
    _seg(ctx, (-9.4, -5.6), (9.2, -6.2), 0.6, shade(trim, 0.6), outline=False)
    ctx.restore()


def _mouth(ctx, mx, my, v, expr):
    """Khẩu hình tiếng Việt, cỡ lớn để đọc được ở toàn thân."""
    if v not in VISEMES:
        v = "X"
    dark_mouth = (0.28, 0.07, 0.06)
    if expr == "shout" and v == "X":
        v = "A"
    if v == "A":      # a, ă, â: há rộng
        ctx.save(); ctx.translate(mx, my); ctx.scale(1.2, 2.0); ctx.arc(0, 0, 1.1, 0, TAU); ctx.restore()
        _c(ctx, dark_mouth); ctx.fill()
        _seg(ctx, (mx - 0.9, my + 1.0), (mx + 0.9, my + 1.0), 0.5, (0.9, 0.85, 0.8), outline=False)
    elif v == "E":    # e, ê: há vừa, mép kéo ngang
        ctx.save(); ctx.translate(mx, my); ctx.scale(1.6, 1.0); ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
        _c(ctx, dark_mouth); ctx.fill()
    elif v == "I":    # i, y: môi dẹt kéo ngang, răng lộ
        _poly(ctx, [(mx - 2.2, my - 0.3), (mx + 2.2, my - 0.5), (mx + 2.0, my + 0.6), (mx - 2.0, my + 0.5)],
              dark_mouth, outline=False)
        _seg(ctx, (mx - 1.6, my - 0.1), (mx + 1.6, my - 0.2), 0.5, (0.95, 0.93, 0.88), outline=False)
    elif v == "O":    # o, ô, ơ: môi tròn lớn
        _circle(ctx, mx, my, 1.4, dark_mouth, outline=False)
        ctx.arc(mx, my, 1.4, 0, TAU); _c(ctx, (0.85, 0.4, 0.35)); ctx.set_line_width(0.4); ctx.stroke()
    elif v == "U":    # u, ư: môi chu ra, viền môi rõ, hẹp hơn O
        ctx.save(); ctx.translate(mx, my); ctx.scale(0.7, 1.0); ctx.arc(0, 0, 1.5, 0, TAU); ctx.restore()
        _c(ctx, (0.62, 0.30, 0.25)); ctx.fill()
        _circle(ctx, mx + 0.1, my, 0.8, dark_mouth, outline=False)
    elif v == "F":    # ph, v: răng trên chạm môi dưới, lộ rõ
        _poly(ctx, [(mx - 1.6, my - 1.2), (mx + 1.6, my - 1.2), (mx + 1.6, my - 0.1), (mx - 1.6, my - 0.1)],
              (0.97, 0.95, 0.90), lw=0.4)
        _seg(ctx, (mx - 1.8, my + 0.8), (mx + 1.8, my + 0.8), 1.3, (0.55, 0.22, 0.16), outline=False)
    else:             # X: môi ngậm (m, b, p)
        lift = LIFT.get(expr, 0.0)
        ctx.move_to(mx - 1.6, my + lift)
        ctx.curve_to(mx - 0.5, my + 0.4 - 0.5 * lift + 0.2, mx + 0.5, my + 0.4 - 0.5 * lift + 0.2, mx + 1.6, my + lift)
        ctx.set_line_width(0.9); _c(ctx, DARK); ctx.stroke()


# ---------------------------------------------------------------- vũ khí: giáo
def _spear(ctx, hand, ang, pal):
    a = math.radians(ang - 8)
    f = (math.sin(a), math.cos(a))
    n = (-f[1], f[0])
    back = (hand[0] - f[0] * 40, hand[1] - f[1] * 40)
    tip = (hand[0] + f[0] * 88, hand[1] + f[1] * 88)
    _seg(ctx, back, tip, 3, (0.45, 0.30, 0.15))
    _poly(ctx, [(tip[0] + f[0] * 14, tip[1] + f[1] * 14),
                (tip[0] + n[0] * 4.5, tip[1] + n[1] * 4.5),
                (tip[0] - n[0] * 4.5, tip[1] - n[1] * 4.5)], (0.78, 0.78, 0.80), lw=1.2)
    c = (hand[0] + f[0] * 72, hand[1] + f[1] * 72)
    _poly(ctx, [(c[0] + n[0] * 2, c[1] + n[1] * 2),
                (c[0] + n[0] * 2 - f[0] * 14, c[1] + n[1] * 2 - f[1] * 14),
                (c[0] - n[1] * 0 - n[0] * 1, c[1] - n[1] * 1 - f[1] * 12)], pal["trim"], lw=1.0)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    pal = _palette(kit)
    p = pose(anim, ph, "thrust")
    cloth, armor, trim, skin = pal["cloth"], pal["armor"], pal["trim"], pal["skin"]
    pants = shade(cloth, 0.6)

    _ground_shadow(ctx, 0, rx=60 if anim != "dead" else 95)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]) if not p["sit"] else (0, -28)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 8, col); _seg(ctx, e, h, 6.5, col)   # khuỷu dày hơn để có khớp
        _circle(ctx, e[0], e[1], 3.6, col, lw=1)
        _circle(ctx, h[0], h[1], 3.6, skin, lw=1)
        return h, a[0] + a[1]

    def leg(lg):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9.5, pants)
        _circle(ctx, k[0], k[1], 4.5, pants, lw=1)
        _seg(ctx, k, f, 8.5, pants)
        for t in (0.35, 0.6, 0.85):
            m = mix(k, f, t)
            _seg(ctx, (m[0] - 4.8, m[1]), (m[0] + 4.8, m[1]), 1.8, pal["xa"], outline=False)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    hB, aB = arm(p["armB"], shade(cloth, 0.75))
    _spear(ctx, hB, aB, pal)
    leg(p["legB"])

    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    _clip_shade(ctx, torso, (0.2, 0.1, 0.05), alpha=0.35)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    _clip_shade(ctx, vest, (0.1, 0.05, 0.02), alpha=0.45)
    _seg(ctx, mix(vest[0], vest[3], 0.2), mix(vest[1], vest[2], 0.2), 1.4, (0.85, 0.7, 0.6), outline=False)
    for i in range(1, 3):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(armor, 0.65), outline=False)
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2),
                (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3.5, pal["sash"], outline=False)
    _seg(ctx, (hip[0] - 12, hip[1] + 1), (hip[0] + 12, hip[1] + 1), 0.9, trim, outline=False)
    leg(p["legF"])

    _face(ctx, head[0], head[1], 10.5, pal, expr, mouth)

    hF, aF = arm(p["armF"], cloth)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, expr, mouth):
    pal = _palette(kit)
    cloth, armor, trim, skin = pal["cloth"], pal["armor"], pal["trim"], pal["skin"]
    _spear_bust(ctx, (60, 44), pal)
    # thân áo: vẽ trước, giáp đè lên
    body = [(-62, 80), (-64, -14), (-40, -28), (-14, -32), (14, -32), (40, -28), (64, -14), (62, 80)]
    _poly(ctx, body, cloth)
    _clip_shade(ctx, body, (0.2, 0.1, 0.05), alpha=0.35)
    vest = [(-48, 80), (-50, -6), (-24, -18), (0, -14), (24, -18), (50, -6), (48, 80)]
    _poly(ctx, vest, armor, lw=2.5)
    _clip_shade(ctx, vest, (0.1, 0.05, 0.02), alpha=0.42)
    _seg(ctx, (-34, -12), (-30, 60), 4, shade(armor, 1.35), outline=False)   # vệt sáng trái
    for row in range(5):
        y = -4 + row * 17
        _seg(ctx, (-46, y), (46, y), 1.2, shade(armor, 0.62), outline=False)
        for col in range(-3, 4):
            x = col * 14 + (7 if row % 2 else 0)
            _poly(ctx, [(x - 4, y + 2), (x + 4, y + 2), (x + 4, y + 9), (x - 4, y + 9)], shade(armor, 0.82), lw=0.8)
    _poly(ctx, [(-64, -14), (-40, -28), (-44, -10), (-66, 2)], shade(armor, 0.95))
    _poly(ctx, [(64, -14), (40, -28), (44, -10), (66, 2)], shade(armor, 0.7))
    # dải thắt lưng cắt theo thân
    _poly(ctx, [(-63, 44), (63, 44), (63, 56), (-63, 56)], pal["sash"], lw=1.2)
    _seg(ctx, (-62, 46), (62, 46), 1.6, trim, outline=False)
    _poly(ctx, [(-13, -30), (13, -30), (15, -18), (-15, -18)], shade(skin, 0.85))
    _face(ctx, 0, -54, 30, pal, expr, mouth)


def _spear_bust(ctx, hand, pal):
    tip = (hand[0] + 58, hand[1] - 134)
    _seg(ctx, (hand[0] - 10, hand[1] + 16), tip, 4.5, (0.45, 0.30, 0.15))
    L = math.hypot(58, 134)
    f = (58 / L, -134 / L)
    n = (-f[1], f[0])
    _poly(ctx, [(tip[0] + f[0] * 18, tip[1] + f[1] * 18), (tip[0] + n[0] * 5.5, tip[1] + n[1] * 5.5),
          (tip[0] - n[0] * 5.5, tip[1] - n[1] * 5.5)], (0.78, 0.78, 0.80), lw=1.5)
    c = (hand[0] + 30, hand[1] - 67)
    _poly(ctx, [(c[0] + n[0] * 3, c[1] + n[1] * 3), (c[0] + n[0] * 3 - f[0] * 22, c[1] + n[1] * 3 - f[1] * 22),
                (c[0] - n[0] * 2 - f[0] * 16, c[1] - n[1] * 2 - f[1] * 16)], pal["trim"], lw=1.2)
    # cánh tay tới bàn tay: khuỷu bo tròn
    _seg(ctx, (40, -10), (hand[0] - 2, hand[1] + 2), 14, shade(pal["cloth"], 0.85))
    _seg(ctx, (40, -10), (hand[0] - 2, hand[1] + 2), 11, pal["cloth"], outline=False)
    # bàn tay: lòng bàn tay tròn + các ngón cong quanh cán
    _circle(ctx, hand[0], hand[1], 8, pal["skin"], lw=1.5)
    for i in range(3):
        _seg(ctx, (hand[0] - 6 + i * 6, hand[1] + 3), (hand[0] - 6 + i * 6, hand[1] + 11), 3.2, pal["skin"], outline=False)
    _seg(ctx, (hand[0] - 7, hand[1] - 3), (hand[0] + 7, hand[1] - 3), 0.7, shade(pal["skin"], 0.6), outline=False)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Đô Dương.
    view="full": toàn thân, gốc tại điểm chạm đất, mặt hướng phải, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
    anim: idle | walk | run | attack | die | dead. ph: pha 0..1.
    expr: neutral | angry | determined | sad | shout | smile | fear.
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
