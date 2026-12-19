# -*- coding: utf-8 -*-
"""NV042 - Cao Chính Bình (Nhà Đường, đô hộ An Nam). Quan già, lo âu, mũ cánh chuồn, không binh khí.
Vẽ bằng cairo theo kiểu cắt giấy: nét viền nâu sẫm, mảng màu phẳng, ánh sáng từ trên-trái."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV042", "ten": "Cao Chính Bình", "height": 1.0}
TAU = math.tau
ACC = (0.384, 0.396, 0.404)          # #626567: đai lưng, tóc/râu bạc pha xám
DARK = (0.08, 0.05, 0.04)
MOUTH_DARK = (0.22, 0.08, 0.06)
TEETH = (0.95, 0.93, 0.86)
VISEMES = ("X", "A", "E", "I", "O", "U", "F")


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=1.2):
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


def _cfg(kit):
    kit = kit or {}
    robe = hex2rgb(kit.get("mau_ao", "#4E342E"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    hair = mix(ACC, (0.93, 0.93, 0.91), 0.55)   # tóc và râu đã bạc
    return {
        "robe": robe, "skin": skin, "trim": trim, "hair": hair,
        "pants": shade(robe, 0.6), "hat": (0.10, 0.09, 0.08), "acc": ACC,
    }


# ---------------------------------------------------------------- mắt, mày, miệng
def _eye(ctx, x, y, R, expr, side, blink):
    """side=+1: mắt gần người xem (inner bên phải), -1: mắt xa (inner bên trái)."""
    w = 0.17 * R
    lw = max(1.0, 0.075 * R)
    if blink or expr == "smile":
        ctx.set_line_width(lw); ctx.set_line_cap(1)
        if expr == "smile" and not blink:
            ctx.arc(x, y + 0.08 * R, w, math.pi * 1.15, math.pi * 1.85); _c(ctx, DARK); ctx.stroke()
        else:
            _seg(ctx, (x - w, y), (x + w, y), lw, DARK, outline=False)
        return
    if expr in ("fear", "shout"):
        _ell(ctx, x, y, w * 1.05, w * 0.85, (0.97, 0.96, 0.92), lw=1.0)
        _circle(ctx, x + side * 0.02 * R, y, 0.07 * R, DARK, outline=False)
        return
    # mí trên: độ nghiêng theo cảm xúc (inner = phía sống mũi)
    inner_dy = {"angry": 0.07, "sad": -0.06, "determined": 0.02}.get(expr, 0.0)
    outer_dy = {"angry": -0.03, "sad": 0.03}.get(expr, 0.0)
    lid_y = y - 0.04 * R
    _seg(ctx, (x - side * w, lid_y + outer_dy * R), (x + side * w, lid_y + inner_dy * R), lw, DARK, outline=False)
    _circle(ctx, x + side * 0.02 * R, y + 0.03 * R, 0.06 * R, DARK, outline=False)


def _brows(ctx, cx, cy, R, expr, hair):
    base = -0.34 * R
    # cảm xúc điều khiển chân mày trong; "lo âu" luôn nhếch nhẹ
    inner = {"angry": 0.14, "determined": 0.02, "sad": -0.16, "fear": -0.22,
             "shout": 0.06, "smile": -0.04, "neutral": -0.08}.get(expr, -0.08)
    outer = {"angry": -0.08, "fear": -0.12, "shout": -0.1}.get(expr, 0.0)
    lw = max(1.2, 0.1 * R)
    for ex, side in ((cx + 0.05 * R, 1), (cx + 0.42 * R, -1)):
        x_in = ex + side * 0.2 * R
        x_out = ex - side * 0.22 * R
        _seg(ctx, (x_out, cy + base + outer * R), (x_in, cy + base + inner * R), lw, hair, outline=False)


def _mouth(ctx, x, y, R, shape, expr):
    if shape == "X" and expr == "shout":
        shape = "A"
    lw = max(1.0, 0.085 * R)
    if shape == "A":
        _ell(ctx, x, y, 0.2 * R, 0.2 * R, MOUTH_DARK, lw=1.0)
    elif shape == "E":
        _ell(ctx, x, y, 0.22 * R, 0.12 * R, MOUTH_DARK, lw=1.0)
    elif shape == "I":
        _ell(ctx, x, y, 0.28 * R, 0.06 * R, MOUTH_DARK, lw=1.0)
    elif shape == "O":
        _ell(ctx, x, y, 0.13 * R, 0.14 * R, MOUTH_DARK, lw=1.0)
    elif shape == "U":
        _ell(ctx, x, y, 0.09 * R, 0.09 * R, MOUTH_DARK, lw=1.2)
    elif shape == "F":
        _poly(ctx, [(x - 0.14 * R, y - 0.13 * R), (x + 0.12 * R, y - 0.13 * R),
                    (x + 0.12 * R, y - 0.03 * R), (x - 0.14 * R, y - 0.03 * R)], TEETH, outline=False)
        _ell(ctx, x, y + 0.03 * R, 0.2 * R, 0.08 * R, (0.55, 0.28, 0.22), lw=1.0)
    else:  # X: ngậm môi, đổi theo cảm xúc
        if expr == "smile":
            ctx.set_line_width(lw); ctx.set_line_cap(1)
            ctx.arc(x, y - 0.2 * R, 0.26 * R, math.pi * 0.2, math.pi * 0.8)
            _c(ctx, MOUTH_DARK); ctx.stroke()
        elif expr == "sad" or expr == "fear":
            ctx.set_line_width(lw); ctx.set_line_cap(1)
            ctx.arc(x, y + 0.22 * R, 0.25 * R, math.pi * 1.2, math.pi * 1.8)
            _c(ctx, MOUTH_DARK); ctx.stroke()
        else:
            tilt = 0.03 * R if expr == "angry" else 0.0
            _seg(ctx, (x - 0.2 * R, y), (x + 0.2 * R, y + tilt), lw, MOUTH_DARK, outline=False)


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, x, y, R, cfg, expr, mouth, blink):
    skin, hair = cfg["skin"], cfg["hair"]
    # tóc sau gáy, ánh sáng từ trên-trái nên bóng ở phải
    _circle(ctx, x - 0.2 * R, y - 0.12 * R, 1.04 * R, hair)
    # da: nền tối, phần sáng ở trái
    _circle(ctx, x, y, R, shade(skin, 0.86))
    _circle(ctx, x - 0.14 * R, y - 0.12 * R, 0.8 * R, mix(skin, (1, 1, 1), 0.10), outline=False)
    _circle(ctx, x - 0.25 * R, y + 0.12 * R, 0.2 * R, shade(skin, 0.9), lw=1.0)   # tai
    # râu: cằm và ria mép bạc
    beard = [(x - 0.62 * R, y + 0.08 * R), (x - 0.3 * R, y + 0.58 * R), (x + 0.1 * R, y + 0.98 * R),
             (x + 0.5 * R, y + 0.86 * R), (x + 0.82 * R, y + 0.44 * R), (x + 0.55 * R, y + 0.34 * R),
             (x + 0.3 * R, y + 0.44 * R), (x - 0.02 * R, y + 0.44 * R), (x - 0.42 * R, y + 0.3 * R)]
    _poly(ctx, beard, hair, lw=1.2)
    _poly(ctx, [(x + 0.18 * R, y + 0.3 * R), (x + 0.68 * R, y + 0.22 * R), (x + 0.62 * R, y + 0.36 * R),
                (x + 0.2 * R, y + 0.38 * R)], shade(hair, 0.85), outline=False)
    # nếp nhăn: trán và má (vẻ già, lo âu)
    wr = shade(skin, 0.6)
    lw1 = max(0.8, 0.05 * R)
    for k in (0, 1):
        _seg(ctx, (x - 0.1 * R, y - (0.62 + 0.14 * k) * R), (x + 0.5 * R, y - (0.62 + 0.14 * k) * R + 0.02 * R),
             lw1, wr, outline=False)
    _seg(ctx, (x + 0.56 * R, y + 0.06 * R), (x + 0.64 * R, y + 0.36 * R), lw1 + 0.4, wr, outline=False)
    # mắt, mày, mũi
    _eye(ctx, x + 0.05 * R, y - 0.12 * R, R, expr, 1, blink)
    _eye(ctx, x + 0.42 * R, y - 0.1 * R, R, expr, -1, blink)
    _brows(ctx, x, y, R, expr, hair)
    _seg(ctx, (x + 0.62 * R, y - 0.08 * R), (x + 0.7 * R, y + 0.14 * R), lw1 + 0.3, wr, outline=False)
    _seg(ctx, (x + 0.7 * R, y + 0.14 * R), (x + 0.6 * R, y + 0.18 * R), lw1, wr, outline=False)
    # miệng
    _mouth(ctx, x + 0.42 * R, y + 0.5 * R, R, mouth, expr)


def _hat(ctx, x, y, R, cfg):
    """Mũ cánh chuồn: chóp đen, hai cánh ngang, viền vàng."""
    hat, trim = cfg["hat"], cfg["trim"]
    # cánh chuồn xa (sau đầu, tối hơn)
    _poly(ctx, [(x - 0.5 * R, y - 0.95 * R), (x - 1.9 * R, y - 0.92 * R), (x - 1.85 * R, y - 0.7 * R),
                (x - 0.5 * R, y - 0.72 * R)], shade(hat, 1.4), lw=1.2)
    _poly(ctx, [(x - 0.8 * R, y - 0.7 * R), (x - 0.8 * R, y - 1.3 * R), (x + 0.7 * R, y - 1.3 * R),
                (x + 0.8 * R, y - 0.7 * R)], hat, lw=1.5)
    _seg(ctx, (x - 0.75 * R, y - 1.22 * R), (x + 0.75 * R, y - 1.22 * R), max(1.0, 0.07 * R), trim, outline=False)
    # cánh chuồn gần (sang phải nhìn về phía trước), có viền vàng
    _poly(ctx, [(x + 0.4 * R, y - 0.95 * R), (x + 1.7 * R, y - 0.9 * R), (x + 1.6 * R, y - 0.68 * R),
                (x + 0.5 * R, y - 0.72 * R)], hat, lw=1.5)
    _seg(ctx, (x + 0.45 * R, y - 0.86 * R), (x + 1.65 * R, y - 0.8 * R), max(1.0, 0.06 * R), trim, outline=False)


# ---------------------------------------------------------------- toàn thân
def _shadow(ctx, sx=44):
    ctx.save()
    ctx.translate(0, 1)
    ctx.scale(sx, 6)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()


def _draw_full(ctx, cfg, anim, ph, expr, mouth, blink):
    pose_anim = "idle" if anim == "attack" else anim
    p = pose(pose_anim, ph)
    if anim == "attack":                      # quan chỉ tay quát tháo, không binh khí
        s = math.sin(TAU * ph)
        p["armF"] = (75 + 8 * s, 15)
        p["armB"] = (20, 40)
        p["lean"] = 4
    p["lean"] = p["lean"] + 5                 # lưng hơi khòm
    robe, skin, trim, pants = cfg["robe"], cfg["skin"], cfg["trim"], cfg["pants"]
    sleeve = shade(robe, 0.8)
    _shadow(ctx)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    lean = p["lean"]
    hip = (0, -50 - p["bob"])
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col)
        _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.10, 0.07, 0.05), lw=1)

    def arm(a, col, w=8):
        e = _pt(sh, a[0], 16)
        h = _pt(e, a[0] + a[1], 14)
        _seg(ctx, sh, e, w, col)
        _seg(ctx, e, h, w - 1, col)
        return h

    # chân xa và tay xa (sau thân)
    leg(p["legB"], shade(pants, 0.8))
    hB = arm(p["armB"], shade(sleeve, 0.85), 8)
    _circle(ctx, hB[0], hB[1], 3, shade(skin, 0.9), lw=1)
    # chân gần (áo dài che phần lớn)
    leg(p["legF"], pants)
    # thân áo dài
    hem_y = hip[1] + 34
    body = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1]),
            (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
            (hip[0] + 17, hem_y), (hip[0] - 17, hem_y)]
    _poly(ctx, body, robe, lw=2)
    # bóng phần phải (ánh sáng từ trên-trái)
    _poly(ctx, [(sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
                (hip[0] + 17, hem_y), (hip[0] + 6, hem_y), (sh[0] + 2 * n[0], sh[1] + 2 * n[1])],
          shade(robe, 0.7), outline=False)
    # cổ áo, đai (màu chủ đạo ACC), viền gấu vàng
    cy0 = sh[1] + 1
    _seg(ctx, (sh[0] - 8 * n[0], cy0), (sh[0] + 2, cy0 + 6), 2.2, trim, outline=False)
    _seg(ctx, (sh[0] + 8 * n[0], cy0), (sh[0] + 2, cy0 + 6), 2.2, trim, outline=False)
    belt_y = hip[1] - 2
    _seg(ctx, (hip[0] - 12, belt_y), (hip[0] + 12, belt_y), 4, cfg["acc"], outline=False)
    _seg(ctx, (hip[0] - 16, hem_y - 1), (hip[0] + 16, hem_y - 1), 3, trim, outline=False)
    # đầu
    hx, hy = head
    _face(ctx, hx, hy, 9.5, cfg, expr, mouth, blink)
    _hat(ctx, hx, hy, 9.5, cfg)
    # tay gần: tay áo rộng
    hF = arm(p["armF"], robe, 9)
    _circle(ctx, hF[0], hF[1], 3.2, skin, lw=1)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _draw_bust(ctx, cfg, expr, mouth, blink):
    robe, skin, trim, acc = cfg["robe"], cfg["skin"], cfg["trim"], cfg["acc"]
    R = 24.0
    hx, hy = 0.0, -44.0
    # thân áo: vai, áo cổ đứng
    torso = [(-60, 70), (-62, 20), (-50, -12), (-24, -22), (24, -22), (50, -12), (62, 20), (60, 70)]
    _poly(ctx, torso, robe, lw=2.5)
    _poly(ctx, [(30, -20), (50, -12), (62, 20), (60, 70), (36, 70), (44, 20)], shade(robe, 0.72), outline=False)
    # cổ và viền cổ áo (V)
    _poly(ctx, [(-10, -28), (10, -28), (12, -14), (-12, -14)], shade(skin, 0.9), lw=1.5)
    _seg(ctx, (-24, -22), (0, -6), 4, trim, outline=False)
    _seg(ctx, (24, -22), (0, -6), 4, trim, outline=False)
    # đai và viền gấu
    _seg(ctx, (-58, 34), (58, 34), 7, acc, outline=False)
    _seg(ctx, (-60, 68), (60, 68), 4, trim, outline=False)
    # tay buông trong ống tay áo, chắp trước bụng
    _ell(ctx, 0, 50, 34, 13, shade(robe, 1.05), lw=2)
    _circle(ctx, -9, 46, 6, shade(skin, 0.92), lw=1.2)
    _circle(ctx, 9, 46, 6, skin, lw=1.2)
    _seg(ctx, (-30, 40), (-34, 60), 1.5, OUTLINE, outline=False)
    # đầu lớn, mũ
    _face(ctx, hx, hy, R, cfg, expr, mouth, blink)
    _hat(ctx, hx, hy, R, cfg)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
    anim: idle | walk | run | attack | die | dead ; expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    cfg = _cfg(kit)
    if mouth not in VISEMES:
        mouth = "X"
    blink = view == "full" and 0.46 < (ph % 1.0) < 0.5 and anim == "idle"
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, cfg, expr, mouth, blink)
    else:
        _draw_full(ctx, cfg, anim, ph % 1.0, expr, mouth, blink)
    ctx.restore()
