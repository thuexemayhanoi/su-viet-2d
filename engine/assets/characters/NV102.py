# -*- coding: utf-8 -*-
"""NV102 - Đỗ Hành, tướng Trần (bắt Ô Mã Nhi, 1288), lính thủy cầm giáo.
Cutout 2D bằng cairo. Gốc: điểm chạm đất (view full) hoặc giữa ngực (view bust).
Ánh sáng chính: mặt trời buổi chiều từ phía trên-trái; mặt tối đổ về phải-dưới."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        pose, _helmet, _weapon)

META = {"id": "NV102", "ten": "Đỗ Hành", "height": 1.0}

TAU = math.tau
CHAR_RGB = hex2rgb("#A04000")          # màu nhận diện: đai lưng và băng tay
HAIR = (0.10, 0.07, 0.05)
BEARD_C = (0.16, 0.11, 0.08)
TEETH = (0.97, 0.95, 0.90)
MOUTH_C = (0.12, 0.02, 0.02)
LIP_HI = (0.92, 0.62, 0.52)
LIGHT_OFF = (-2.8, -3.2)               # nguồn sáng chính (trên-trái), lệch mạnh để khối rõ
MOUTH_K = 1.7                          # phóng khẩu hình để đọc ở cỡ nhỏ
FACE_K_FULL = 1.35                     # phóng đầu ở view full để nét mặt đọc được

EXPR_BROW = {                          # (dy đuôi ngoài, dy đuôi trong)
    "neutral": (0.0, 0.0), "smile": (-0.5, -0.4), "angry": (-1.4, 3.4),
    "determined": (0.3, 1.8), "sad": (1.6, -2.8), "shout": (-3.2, -3.0), "fear": (-3.6, -3.6),
}
EXPR_TILT = {"neutral": 0.0, "smile": -0.9, "angry": 0.8, "determined": 0.3,
             "sad": 1.0, "shout": 0.0, "fear": 0.0}


# ---------------------------------------------------------------- chiếu sáng
def _path(ctx, pts, dx=0.0, dy=0.0):
    ctx.move_to(pts[0][0] + dx, pts[0][1] + dy)
    for x, y in pts[1:]:
        ctx.line_to(x + dx, y + dy)
    ctx.close_path()


def _lit(ctx, build, base, lw=2.0):
    """Nền tối đậm; lớp sáng dịch về nguồn sáng, cắt theo hình gốc; viền sau cùng."""
    ctx.new_path(); build(0.0, 0.0)
    ctx.set_source_rgba(*shade(base, 0.55), 1.0); ctx.fill()
    ctx.save()
    ctx.new_path(); build(0.0, 0.0); ctx.clip()
    ctx.new_path(); build(LIGHT_OFF[0], LIGHT_OFF[1])
    ctx.set_source_rgba(*base, 1.0); ctx.fill()
    ctx.restore()
    ctx.new_path(); build(0.0, 0.0)
    ctx.set_line_width(lw); ctx.set_source_rgba(*OUTLINE, 1.0); ctx.stroke()


def _lit_poly(ctx, pts, base, lw=2.0):
    _lit(ctx, lambda dx, dy: _path(ctx, pts, dx, dy), base, lw)


def _lit_circle(ctx, x, y, r, base, lw=2.0):
    _lit(ctx, lambda dx, dy: ctx.arc(x + dx, y + dy, r, 0, TAU), base, lw)


def _limb(ctx, p, q, w, base):
    """Chi: tối ở mép phải-dưới, sáng ở mép trái-trên."""
    _seg(ctx, p, q, w, shade(base, 0.55))
    o = (LIGHT_OFF[0] * 0.8, LIGHT_OFF[1] * 0.8)
    _seg(ctx, (p[0] + o[0], p[1] + o[1]), (q[0] + o[0], q[1] + o[1]), w * 0.6, base, outline=False)


def _ground_shadow(ctx, rx=58):
    """Bóng dài lệch về phải, đậm ở gần chân."""
    ctx.save()
    ctx.translate(10, 0); ctx.scale(1.0, 0.13)
    ctx.arc(0, 0, rx, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0.04, 0.02, 0.02, 0.45)
    ctx.fill()


def _c_rgb(ctx, rgb):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], 1.0)


# ---------------------------------------------------------------- khuôn mặt (hệ cục bộ, đầu r=10, nhìn sang phải)
def _face(ctx, skin, expr, mouth, beard):
    dark_skin = shade(skin, 0.65)
    _circle(ctx, -0.8, 1.2, 1.9, shade(skin, 0.85), lw=0.8)          # tai
    # mũi: sống mũi tối + cánh mũi
    ctx.move_to(7.4, -1.2); ctx.line_to(9.2, 2.0); ctx.line_to(7.2, 2.6)
    ctx.set_line_width(0.9); _c_rgb(ctx, dark_skin); ctx.stroke()
    if beard:
        # ria mép dày + chòm râu cằm có viền: dấu hiệu nhận diện
        _poly(ctx, [(3.8, 4.4), (9.8, 3.8), (9.2, 6.2), (4.4, 6.6)], BEARD_C, lw=0.8)
        _poly(ctx, [(4.6, 8.0), (8.8, 7.6), (7.6, 13.4), (5.6, 14.2), (4.0, 11.2)], BEARD_C, lw=0.8)
    if expr in ("angry", "shout", "determined", "fear"):
        _seg(ctx, (3.4, -7.4), (6.8, -8.2), 0.7, dark_skin, outline=False)
        _seg(ctx, (6.2, -6.8), (8.8, -7.6), 0.7, dark_skin, outline=False)
    # mắt: lòng trắng + đồng tử để đọc ở cỡ nhỏ
    for ex, ey in [(2.6, -1.6), (6.2, -1.4)]:
        if expr == "smile":
            ctx.arc(ex, ey + 0.5, 1.7, math.pi, TAU)
            ctx.set_line_width(1.3); _c_rgb(ctx, HAIR); ctx.stroke()
        elif expr == "determined":
            _circle(ctx, ex, ey, 1.8, (0.97, 0.95, 0.92), lw=0.7)
            _circle(ctx, ex + 0.3, ey + 0.2, 1.1, HAIR, outline=False)
        elif expr == "fear":
            _circle(ctx, ex, ey - 0.2, 2.3, (0.98, 0.96, 0.93), lw=0.8)
            _circle(ctx, ex, ey - 0.4, 0.9, HAIR, outline=False)
        elif expr == "shout":
            _circle(ctx, ex, ey, 1.9, (0.97, 0.95, 0.92), lw=0.8)
            _circle(ctx, ex + 0.2, ey, 1.2, HAIR, outline=False)
        else:
            _circle(ctx, ex, ey, 1.6, (0.97, 0.95, 0.92), lw=0.7)
            _circle(ctx, ex + 0.2, ey + 0.1, 1.0, HAIR, outline=False)
            if expr == "sad":
                _seg(ctx, (ex - 1.2, ey + 2.2), (ex + 1.2, ey + 2.3), 0.7, dark_skin, outline=False)
                _circle(ctx, ex - 0.6, ey + 3.8, 0.7, (0.65, 0.82, 0.95), outline=False)
    # lông mày dày
    base_y = -4.6
    od, idy = EXPR_BROW.get(expr, (0, 0))
    for ox, ix in ((1.0, 3.8), (4.6, 7.6)):
        _seg(ctx, (ox, base_y + od), (ix, base_y + idy), 2.2, HAIR, outline=False)
    _mouth(ctx, mouth, expr, skin)


def _mouth(ctx, kind, expr, skin):
    """Khẩu hình trong hệ cục bộ, tâm tại (mx, my), phóng MOUTH_K."""
    mx, my = 5.8, 5.8
    tilt = EXPR_TILT.get(expr, 0.0)
    if expr == "shout" and kind == "X":
        kind = "A"
    if expr == "fear" and kind == "X":
        kind = "O"
    ctx.save(); ctx.translate(mx, my); ctx.scale(MOUTH_K, MOUTH_K)
    if kind == "X":              # m, b, p: môi khép
        ctx.move_to(-2.2, tilt); ctx.line_to(0, 0.4); ctx.line_to(2.2, tilt)
        ctx.set_line_width(1.0); _c_rgb(ctx, MOUTH_C); ctx.stroke()
    elif kind == "A":            # a, ă, â: há to
        k = 1.25 if expr == "shout" else 1.0
        ctx.save(); ctx.translate(0, 0.4); ctx.scale(1.1 * k, 1.5 * k)
        ctx.arc(0, 0, 1.7, 0, TAU); ctx.restore()
        _c_rgb(ctx, MOUTH_C); ctx.fill()
        _seg(ctx, (-1.0, 1.2), (1.0, 1.2), 1.0, (0.72, 0.32, 0.32), outline=False)
    elif kind == "E":            # e, ê: há ngang
        ctx.save(); ctx.translate(0, 0.2); ctx.scale(2.3, 1.0)
        ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
        _c_rgb(ctx, MOUTH_C); ctx.fill()
        _seg(ctx, (-1.3, -0.6), (1.3, -0.6), 0.7, TEETH, outline=False)
    elif kind == "I":            # i, y: môi kéo ngang
        ctx.move_to(-2.6, -0.8 + tilt)
        ctx.curve_to(-1.0, 1.4, 1.0, 1.4, 2.6, -0.8 + tilt)
        ctx.set_line_width(1.2); _c_rgb(ctx, MOUTH_C); ctx.stroke()
    elif kind == "O":            # o, ô, ơ: tròn môi
        ctx.save(); ctx.scale(1.0, 1.3)
        ctx.arc(0, 0, 1.4, 0, TAU); ctx.restore()
        _c_rgb(ctx, MOUTH_C); ctx.fill()
    elif kind == "U":            # u, ư: môi chu ra
        _circle(ctx, 0.5, 0, 2.0, shade(skin, 0.86), lw=0.7)
        ctx.save(); ctx.translate(0.5, 0); ctx.scale(0.8, 0.65)
        ctx.arc(0, 0, 1.1, 0, TAU); ctx.restore()
        _c_rgb(ctx, MOUTH_C); ctx.fill()
    elif kind == "F":            # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(-1.9, -1.0), (1.7, -1.0), (1.7, 0.1), (-1.9, 0.1)], TEETH, outline=False)
        ctx.save(); ctx.translate(-0.1, 0.9); ctx.scale(2.0, 0.75)
        ctx.arc(0, 0, 1.0, 0, TAU); ctx.restore()
        _c_rgb(ctx, shade(skin, 0.8)); ctx.fill()
        ctx.set_line_width(0.6); _c_rgb(ctx, MOUTH_C); ctx.stroke()
    ctx.restore()


def _head(ctx, skin, expr, mouth, beard):
    """Đầu cục bộ r=10. Búi tóc đặt lùi ra sau, mặt ở phía phải."""
    _lit_circle(ctx, 0, 0, 10, skin)
    _circle(ctx, -7.0, -4.5, 4.6, HAIR, outline=False)     # búi tóc
    _face(ctx, skin, expr, mouth, beard)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    pants = shade(cloth, 0.6)
    p = pose(anim, ph, "thrust")

    _ground_shadow(ctx) if p["rot"] == 0 else _ground_shadow(ctx, 62)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
    hip = (0.0, -50 - p["bob"])
    lean = p["lean"] + (4 if anim == "attack" else 0)
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _limb(ctx, hip, k, 9, col); _limb(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.12, 0.08, 0.05), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _limb(ctx, sh, e, 7, col); _limb(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1], e

    hB, aB, _ = arm(p["armB"], shade(cloth, 0.75))
    _weapon(ctx, "spear", hB, aB, kit, p["flash"], ph)
    leg(p["legB"], shade(pants, 0.8))

    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _lit_poly(ctx, torso, cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _lit_poly(ctx, vest, armor, lw=1.5)
    for i in (1, 2):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(armor, 0.55), outline=False)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3.5, CHAR_RGB)
    _lit_poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2),
                    (hip[0] + 15, hip[1] + 16), (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.92), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] + 15), (hip[0] + 15, hip[1] + 15), 2.2, trim, outline=False)
    leg(p["legF"], pants)

    # đầu: phóng để biểu cảm và khẩu hình đọc được ở view full
    ctx.save(); ctx.translate(head[0], head[1]); ctx.scale(FACE_K_FULL, FACE_K_FULL)
    _head(ctx, skin, expr, mouth, True)
    ctx.restore()
    _helmet(ctx, kit.get("mu", "conical_bronze"), head[0], head[1], kit)

    # tay gần + băng tay (dấu hiệu nhận diện, dày và rõ)
    hF, aF, eF = arm(p["armF"], cloth)
    a0 = (sh[0] + 0.22 * (eF[0] - sh[0]), sh[1] + 0.22 * (eF[1] - sh[1]))
    a1 = (sh[0] + 0.62 * (eF[0] - sh[0]), sh[1] + 0.62 * (eF[1] - sh[1]))
    _seg(ctx, a0, a1, 8.0, trim, outline=False)
    _seg(ctx, a0, a1, 4.0, CHAR_RGB, outline=False)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh nửa người
def _bust(ctx, kit, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    armor = hex2rgb(kit.get("mau_giap", "#5D4037"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    hc = (0.0, -44.0)
    s = 2.5

    _lit_poly(ctx, [(-8, -26), (8, -26), (9, -14), (-9, -14)], shade(skin, 0.9), lw=1.5)
    _lit_poly(ctx, [(-60, 46), (-64, 10), (-50, -10), (-22, -20), (0, -22),
                    (22, -20), (50, -10), (64, 10), (60, 46)], cloth, lw=2.5)
    _lit_poly(ctx, [(-40, 46), (-42, 0), (-22, -12), (0, -14), (22, -12), (42, 0), (40, 46)], armor, lw=2)
    for y in (6, 22, 38):
        _seg(ctx, (-40, y), (40, y), 1.5, shade(armor, 0.55), outline=False)
    _seg(ctx, (-52, 14), (52, 14), 6, CHAR_RGB)
    _seg(ctx, (-22, -18), (0, -10), 3, trim, outline=False)
    _seg(ctx, (22, -18), (0, -10), 3, trim, outline=False)

    ctx.save(); ctx.translate(hc[0], hc[1]); ctx.scale(s, s)
    _head(ctx, skin, expr, mouth, True)
    ctx.restore()
    _helmet(ctx, kit.get("mu", "conical_bronze"), hc[0], hc[1], kit)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    kit = kit or {}
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
