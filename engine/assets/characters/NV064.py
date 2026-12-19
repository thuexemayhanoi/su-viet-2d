# -*- coding: utf-8 -*-
"""NV064 – Nguyễn Bặc (Định quốc công, dấy binh năm 979–980).
Cutout 2D bằng cairo. Gốc (0,0) = điểm chạm đất (full) hoặc giữa ngực (bust).
Tóc bạc, râu trắng, nếp nhăn tuổi già; đao và khiên mây (rattan_round); mũ đồng hình nón.
Đai lưng lấy màu meta #7E5109. Không vẽ chữ lên cờ/trang phục (kit.chu_tren_co bị bỏ qua)."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        pose, _helmet, _shield, _weapon)

META = {"id": "NV064", "ten": "Nguyễn Bặc", "height": 1.0}

TAU = math.tau
HAIR = (0.84, 0.82, 0.78)
HAIR_SHADE = (0.60, 0.58, 0.55)
BEARD = (0.90, 0.88, 0.84)
LIP = (0.55, 0.26, 0.20)
DARK = (0.08, 0.05, 0.04)
WHITE = (0.97, 0.96, 0.92)
SASH_DEFAULT = "#7E5109"
VISEMES = ("X", "A", "E", "I", "O", "U", "F")

# b = (x0,y0,x1,y1) lông mày; op = độ mở mắt; c = độ cong khóe miệng (+ cười, - buồn)
EXPR = {
    "neutral":    dict(b=(1.8, -2.3, 6.2, -2.4), op=1.0,  c=0.0),
    "angry":      dict(b=(1.8, -3.4, 6.4, -1.5), op=0.7,  c=-0.6),
    "determined": dict(b=(1.8, -2.8, 6.2, -2.6), op=0.6,  c=0.0),
    "sad":        dict(b=(1.8, -1.6, 6.2, -3.6), op=0.85, c=-1.0),
    "shout":      dict(b=(1.8, -3.9, 6.2, -4.1), op=1.2,  c=0.0),
    "smile":      dict(b=(1.8, -2.4, 6.2, -2.8), op=0.5,  c=1.0),
    "fear":       dict(b=(1.8, -3.2, 6.2, -4.6), op=1.25, c=-0.4),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, outline=False, lw=1.0, a=1.0):
    """Ellipse đặt bằng ctx.scale tạm, đường nét vẽ trong hệ tọa độ hiện tại."""
    ctx.save()
    ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    if outline:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


# ---------------------------------------------------------------- khuôn mặt
def _eye(ctx, x, y, op, front, skin):
    rx = 1.5 if front else 1.1
    h = max(0.35, 1.0 * op)
    _ell(ctx, x, y, rx, h, WHITE, outline=True, lw=0.6)
    _ell(ctx, x + 0.35, y + 0.05, 0.62, 0.62 if op > 0.5 else 0.45, DARK)
    if op < 0.95:  # mí trên sụp xuống
        _seg(ctx, (x - rx - 0.1, y - h * 0.45), (x + rx + 0.1, y - h * 0.3), 1.1, skin, outline=False)
        _seg(ctx, (x - rx, y - h * 0.5), (x + rx, y - h * 0.4), 0.7, DARK, outline=False)
    if front:  # nếp nhăn đuôi mắt
        for k in (0, 1):
            yy = y - 0.5 + k * 1.0
            _seg(ctx, (x + rx + 0.4, yy), (x + rx + 1.5, yy - 0.3 + 0.2 * k), 0.4, shade(skin, 0.6), outline=False)


def _mouth(ctx, mx, my, vis, c, expr, skin):
    if expr == "shout" and vis == "X":
        vis = "A"
    if expr == "fear" and vis == "X":
        vis = "O"
    if vis == "X":  # ngậm môi: m, b, p
        pts = [(mx - 2.2, my - 0.7 * c), (mx, my + 0.3 * c), (mx + 2.2, my - 0.7 * c)]
        _seg(ctx, pts[0], pts[1], 0.9, LIP, outline=False)
        _seg(ctx, pts[1], pts[2], 0.9, LIP, outline=False)
    elif vis == "A":  # a, ă, â: há to
        _ell(ctx, mx, my, 1.6, 1.9, DARK)
        _ell(ctx, mx, my + 1.0, 1.0, 0.5, (0.75, 0.35, 0.30), a=0.9)
    elif vis == "E":  # e, ê: dẹt rộng
        _ell(ctx, mx + 0.3, my, 2.4, 1.0 - 0.2 * c, DARK)
        _seg(ctx, (mx - 2.3, my - 0.8 * c), (mx - 2.7, my - 0.9 * c), 0.6, LIP, outline=False)
    elif vis == "I":  # i, y: hẹp ngang
        _ell(ctx, mx + 0.3, my, 2.1, 0.55, DARK)
    elif vis == "O":  # o, ô, ơ: tròn
        _ell(ctx, mx, my, 1.3, 1.4, DARK, outline=True, lw=0.7)
        _ell(ctx, mx, my, 1.3, 1.4, LIP, a=0.0)
    elif vis == "U":  # u, ư: chu môi nhỏ
        _ell(ctx, mx + 0.7, my, 0.95, 0.9, DARK, outline=True, lw=0.7)
    elif vis == "F":  # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(mx - 1.8, my - 0.7), (mx + 1.8, my - 0.7), (mx + 1.8, my + 0.2), (mx - 1.8, my + 0.2)],
              WHITE, outline=True, lw=0.5)
        _ell(ctx, mx + 0.2, my + 0.8, 1.7, 0.8, LIP, outline=True, lw=0.5)


def _head(ctx, hx, hy, kit, expr, mouth, skin):
    """Đầu vẽ trong hệ rig (bán kính 9.5). Thứ tự: tóc, đầu, râu, mũi, mắt, lông mày, miệng, mũ."""
    e = EXPR.get(expr, EXPR["neutral"])
    ctx.save()
    ctx.translate(hx, hy)
    # tóc bạc sau gáy và búi tóc
    _poly(ctx, [(-8.6, -3.0), (-10.8, 3.0), (-7.2, 8.6), (-2.0, 6.5), (-1.0, -6.0)], HAIR, lw=1.3)
    _circle(ctx, -9.6, -6.6, 3.3, HAIR, lw=1.2)
    _seg(ctx, (-9.0, -7.2), (-7.6, -6.4), 0.5, HAIR_SHADE, outline=False)
    # đầu
    _circle(ctx, 0, 0, 9.5, skin, lw=1.8)
    _ell(ctx, -1.6, 1.4, 1.8, 2.5, shade(skin, 0.85), outline=True, lw=0.8)
    # râu trắng dài dưới cằm, ria mép
    _poly(ctx, [(2.6, 5.6), (7.0, 6.0), (7.4, 7.8), (5.6, 12.6), (2.8, 10.4)], BEARD, lw=1.0)
    _seg(ctx, (3.4, 8.6), (5.0, 11.2), 0.5, HAIR_SHADE, outline=False)
    _poly(ctx, [(4.6, 4.6), (7.6, 4.6), (7.0, 5.7), (4.9, 5.7)], BEARD, outline=False)
    # mũi
    _poly(ctx, [(6.2, 1.4), (8.4, 3.4), (6.6, 3.9)], shade(skin, 0.9), lw=0.7)
    # mắt và nếp nhăn
    _eye(ctx, 4.4, 0.4, e["op"], True, skin)
    _eye(ctx, 1.1, 0.2, e["op"], False, skin)
    x0, y0, x1, y1 = e["b"]
    _seg(ctx, (x0, y0), (x1, y1), 1.4, HAIR_SHADE, outline=False)
    _seg(ctx, (x0 + 0.5, y0 - 0.8), (x1 - 0.3, y1 - 0.9), 0.5, HAIR_SHADE, outline=False)  # chân mày bạc
    _seg(ctx, (3.0, -4.6), (5.8, -4.4), 0.4, shade(skin, 0.6), outline=False)  # nếp trán
    # miệng
    _mouth(ctx, 6.0, 5.6, mouth, e["c"], expr, skin)
    ctx.restore()
    # mũ đồng hình nón (vẽ sau mặt, phủ phần trên trán)
    _helmet(ctx, kit.get("mu", "conical_bronze"), hx, hy, kit)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#B26A00"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    sash = hex2rgb(kit.get("mau_dai", SASH_DEFAULT))
    pants = shade(cloth, 0.6)
    p = pose(anim, ph, "slash")
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    # bóng đổ dưới chân: nguồn sáng ở trên-trái nên bóng lệch sang phải
    _ell(ctx, 6, 0.5, 36, 5, DARK, a=0.28)
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col)
        _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.15, 0.10, 0.07), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col)
        _seg(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1]

    # cánh tay xa + đao (sau thân)
    hB, aB = arm(p["armB"], shade(cloth, 0.8))
    _weapon(ctx, "saber", hB, aB, kit, 0.0, ph)
    leg(p["legB"], shade(pants, 0.85))
    # thân áo
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    # mảng tối bên phải (nguồn sáng từ trái)
    _poly(ctx, [sh, torso[2], torso[1], hip], shade(cloth, 0.8), outline=False)
    # áo giáp che ngực
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    _seg(ctx, vest[0], vest[1], 1.2, trim, outline=False)
    # váy và đai lưng màu meta
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 15, hip[1] + 16),
                (hip[0] - 15, hip[1] + 16)], shade(cloth, 0.9), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3.5, sash, outline=False)
    leg(p["legF"], pants)
    # đầu
    _head(ctx, head[0], head[1], kit, expr, mouth, skin)
    # cánh tay gần + khiên mây
    hF, aF = arm(p["armF"], cloth)
    _shield(ctx, "rattan_round", hF, kit)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#B26A00"))
    armor = hex2rgb(kit.get("mau_giap", "#6D4C41"))
    trim = hex2rgb(kit.get("mau_vien", "#FFEB3B"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    sash = hex2rgb(kit.get("mau_dai", SASH_DEFAULT))
    b = 0.6 * math.sin(TAU * ph)  # nhịp thở
    # tay gần (phía người xem), nằm nghiêng
    _seg(ctx, (12, -2 + b), (19, 22), 9, shade(cloth, 0.85))
    # thân
    _poly(ctx, [(-18, -8 + b), (18, -8 + b), (24, 30), (-24, 30)], cloth)
    _poly(ctx, [(0, -8 + b), (18, -8 + b), (24, 30), (0, 30)], shade(cloth, 0.8), outline=False)
    _circle(ctx, -18, -8 + b, 7, cloth, lw=1.6)
    _circle(ctx, 18, -8 + b, 7, shade(cloth, 0.85), lw=1.6)
    _poly(ctx, [(-14, -6 + b), (14, -6 + b), (16, 30), (-16, 30)], armor, lw=1.5)
    _seg(ctx, (-16, 16), (16, 16), 1.2, trim, outline=False)
    _seg(ctx, (-24, 20), (24, 20), 4.0, sash, outline=False)  # đai lưng
    # cổ
    _poly(ctx, [(-4, -14 + b), (4, -14 + b), (5, -7 + b), (-5, -7 + b)], shade(skin, 0.9), lw=1.2)
    # đầu (tâm ở -24)
    _head(ctx, 0, -24 + b, kit, expr, mouth, skin)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph ∈ [0,1).
       view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao khoảng 60 đơn vị.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X | A | E | I | O | U | F (khẩu hình tiếng Việt)."""
    kit = kit or {}
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VISEMES:
        mouth = "X"
    ph = ph % 1.0
    ctx.save()
    ctx.set_line_join(1)
    if view == "bust":
        ctx.scale(3.0, 3.0)
        _bust(ctx, kit, ph, expr, mouth)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
