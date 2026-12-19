# -*- coding: utf-8 -*-
"""NV041 - Dương Tư Húc, tướng nhà Đường (hoạn quan cầm quân, mặt lạnh).
Vẽ bằng cairo theo phong cách cắt giấy "Sử Việt 2D".
Ánh sáng: một nguồn chính phía trên-trái (buổi chiều), mặt phải đổ bóng mềm.
Kit mặc định K09 (quân nhà Đường). Áo choàng xám lấy từ màu nhân vật #7B7D7D.
"""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix,
                        OUTLINE, pose, _weapon)

META = {"id": "NV041", "ten": "Dương Tư Húc", "height": 1.0}

TAU = math.tau
ROBE = hex2rgb("#7B7D7D")            # áo choàng xám (màu nhân vật)
DARK = (0.10, 0.07, 0.05)
LIP = (0.52, 0.27, 0.22)
TEETH = (0.95, 0.94, 0.90)
SHADOW_A = 0.22

# expr -> (độ mở mắt, (lông mày trong dy, lông mày ngoài dy) theo R, độ cong khóe miệng)
EXPR = {
    "neutral":    (0.55, (0.00, 0.00), 0.00),
    "angry":      (0.40, (0.14, -0.06), 0.35),
    "determined": (0.42, (0.05, 0.05), 0.12),
    "sad":        (0.50, (-0.14, 0.03), 0.45),
    "shout":      (1.00, (-0.18, -0.18), 0.00),
    "smile":      (0.30, (-0.05, -0.05), -0.60),
    "fear":       (1.00, (-0.28, -0.20), 0.20),
}

VIS_OPEN = {
    "A": (0.85, 1.00, (0.30, 0.10, 0.10)),
    "E": (1.15, 0.45, (0.30, 0.10, 0.10)),
    "I": (1.25, 0.22, (0.35, 0.12, 0.12)),
    "O": (0.60, 0.70, (0.28, 0.08, 0.08)),
    "U": (0.40, 0.40, (0.28, 0.08, 0.08)),
}


def _ellipse(ctx, x, y, rx, ry, rgb, outline=True, lw=1.2):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(*rgb, 1.0)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgba(*OUTLINE, 1.0)
        ctx.stroke()
    else:
        ctx.fill()


def _shadow_ground(ctx, rx=46, ry=7):
    ctx.save()
    ctx.translate(0, 2)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.30)
    ctx.fill()


# ---------------------------------------------------------------- mũ Đường
def _head_gear(ctx, cx, cy, R, kit):
    """Mũ cánh chuồn nhà Đường: chỏm đen bóng, vành đỏ, hai cánh hai bên.
    Vành đặt ở cy-0.66R để lông mày (cy-0.36R) và trán vẫn lộ ra."""
    lacquer = hex2rgb(kit.get("mau_giap", "#1E1B1A"))
    trim = hex2rgb(kit.get("mau_vien", "#F44336"))
    by = cy - 0.66 * R                 # đường vành
    # cánh chuồn (sau đầu, hai bên)
    for sx in (-1, 1):
        _poly(ctx, [(cx + sx * 0.80 * R, by - 0.05 * R), (cx + sx * 1.75 * R, by - 0.42 * R),
                    (cx + sx * 1.55 * R, by + 0.08 * R), (cx + sx * 0.90 * R, by + 0.10 * R)],
              shade(lacquer, 1.1), lw=max(1.0, R * 0.07))
    # chỏm mũ: nửa vòm trên đầu
    ctx.new_path()
    ctx.arc(cx, by, 0.98 * R, math.pi, TAU)
    ctx.close_path()
    ctx.set_source_rgba(*lacquer, 1.0)
    ctx.fill_preserve()
    ctx.set_line_width(max(1.0, R * 0.09))
    ctx.set_source_rgba(*OUTLINE, 1.0)
    ctx.stroke()
    # ánh sáng trên chỏm (trái-trên)
    _seg(ctx, (cx - 0.55 * R, by - 0.62 * R), (cx - 0.20 * R, by - 0.82 * R), max(1.0, R * 0.08),
         (0.55, 0.53, 0.52), outline=False)
    # vành đỏ
    _poly(ctx, [(cx - 1.22 * R, by), (cx + 1.22 * R, by), (cx + 1.18 * R, by + 0.20 * R),
                (cx - 1.18 * R, by + 0.20 * R)], trim, lw=max(1.0, R * 0.07))


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, cx, cy, R, expr, mouth, skin):
    """Đầu 3/4 hướng phải. Mọi kích thước tính theo bán kính R."""
    open_k, (bin_dy, bout_dy), corner = EXPR.get(expr, EXPR["neutral"])
    lw = max(1.0, R * 0.09)

    # tai phía sau (bên trái)
    _circle(ctx, cx - R * 0.92, cy + R * 0.12, R * 0.20, shade(skin, 0.92), lw=lw * 0.6)
    # đầu
    _circle(ctx, cx, cy, R, skin, lw=max(1.2, R * 0.10))

    # bóng đổ mềm: lưỡi liềm ở mặt phải, nguồn sáng trái-trên
    ctx.save()
    ctx.new_path()
    ctx.arc(cx, cy, R, 0, TAU)
    ctx.clip()
    ctx.set_source_rgba(0.12, 0.05, 0.02, SHADOW_A)
    ctx.paint()
    ctx.set_source_rgba(*skin, 1.0)
    ctx.new_path()
    ctx.arc(cx - 0.22 * R, cy - 0.05 * R, R * 1.02, 0, TAU)
    ctx.fill()
    ctx.restore()

    # mắt
    ey = cy - 0.12 * R
    eyes = [cx - 0.02 * R, cx + 0.46 * R]
    for ex in eyes:
        if expr == "smile":
            ctx.new_path()
            ctx.arc(ex, ey + R * 0.04, R * 0.16, math.pi * 1.15, math.pi * 1.85)
            ctx.set_line_width(lw * 1.2)
            ctx.set_source_rgba(*DARK, 1.0)
            ctx.stroke()
        else:
            eh = R * 0.13 * open_k * 1.6
            _ellipse(ctx, ex, ey, R * 0.15, max(eh, R * 0.06), DARK, outline=False)
            if open_k > 0.6:
                _circle(ctx, ex + R * 0.05, ey - R * 0.05, R * 0.04, (1, 1, 1), outline=False)
            _seg(ctx, (ex - R * 0.18, ey - eh - R * 0.04), (ex + R * 0.18, ey - eh - R * 0.04),
                 lw * 1.1, DARK, outline=False)

    # lông mày: trong (phía sống mũi) và ngoài
    by = cy - 0.36 * R
    for ex in eyes:
        ix, ox = ex + 0.12 * R, ex - 0.17 * R
        _seg(ctx, (ix, by + bin_dy * R), (ox, by + bout_dy * R), max(1.4, R * 0.11), DARK, outline=False)

    # sống mũi + cánh mũi (cạnh phải tối hơn)
    nx, ny = cx + 0.58 * R, cy + 0.14 * R
    _seg(ctx, (cx + 0.40 * R, cy - 0.06 * R), (nx, ny), lw * 0.8, shade(skin, 0.78), outline=False)
    _seg(ctx, (nx - 0.05 * R, ny + 0.02 * R), (nx + 0.02 * R, ny + 0.03 * R), lw * 0.9, shade(skin, 0.70), outline=False)

    # miệng: hạ xuống dưới mũi, cỡ lớn hơn để đọc ở cỡ nhỏ
    mx, my = cx + 0.36 * R, cy + 0.66 * R
    u = 0.24 * R
    _mouth(ctx, mx, my, u, mouth, corner, expr, lw)

    # cằm
    _seg(ctx, (cx + 0.10 * R, cy + 0.84 * R), (cx + 0.40 * R, cy + 0.88 * R),
         lw * 0.5, shade(skin, 0.80), outline=False)


def _mouth(ctx, mx, my, u, vis, corner, expr, lw):
    shout, fear = expr == "shout", expr == "fear"
    lip_w = max(1.0, lw * 1.1)
    if vis == "F":                       # răng trên cắn môi dưới: ph, v
        _poly(ctx, [(mx - 0.9 * u, my - 0.22 * u), (mx + 0.9 * u, my - 0.22 * u),
                    (mx + 0.9 * u, my + 0.02 * u), (mx - 0.9 * u, my + 0.02 * u)], TEETH, lw=0.8)
        _ellipse(ctx, mx, my + 0.22 * u, 0.9 * u, 0.26 * u, LIP, lw=1.0)
        return
    if vis in VIS_OPEN:
        rx, ry, inner = VIS_OPEN[vis]
        if vis == "U":
            mx -= 0.25 * u               # môi chu ra
        if shout:
            rx, ry = rx * 1.10, ry * 1.30
        if fear:
            ry = max(ry, 0.8) * 1.15
        _ellipse(ctx, mx, my, rx * u, ry * u, LIP, lw=1.2)
        _ellipse(ctx, mx, my + 0.05 * u, rx * u * 0.72, ry * u * 0.72, inner, outline=False)
        if vis in ("A", "E", "I"):
            _seg(ctx, (mx - 0.6 * u, my - 0.35 * u), (mx, my - 0.42 * u), lw * 0.7, DARK, outline=False)
        return
    if shout or fear:
        _ellipse(ctx, mx, my, 0.8 * u, 0.75 * u, LIP, lw=1.2)
        _ellipse(ctx, mx, my + 0.05 * u, 0.6 * u, 0.55 * u, (0.28, 0.08, 0.08), outline=False)
        return
    # X: môi khép (m, b, p); khóe môi theo biểu cảm
    c = corner * u * 0.5
    left, mid, right = (mx - u, my + c), (mx, my + 0.2 * c), (mx + u, my + c)
    _seg(ctx, left, mid, lip_w * 1.2, LIP, outline=False)
    _seg(ctx, mid, right, lip_w * 1.2, LIP, outline=False)
    _seg(ctx, (mx - u * 0.9, my + 0.2 * u), (mx + u * 0.9, my + 0.2 * u), lip_w * 0.6,
         shade(LIP, 0.8), outline=False)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth):
    p = pose(anim, ph, "slash")
    cloth = hex2rgb(kit.get("mau_ao", "#6D4C41"))
    armor = hex2rgb(kit.get("mau_giap", "#9E9E9E"))
    trim = hex2rgb(kit.get("mau_vien", "#F44336"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    pants = shade(cloth, 0.6)

    _shadow_ground(ctx, 46 if anim not in ("die", "dead") else 58, 7)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))

    hip = (0, -50 - p["bob"])
    # đòn chém: nghiêng thân tới trước theo pha, không cộng dồn
    lean = p["lean"] + (5 * math.sin(math.pi * ph) if anim == "attack" else 0)
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    sway = 4 * math.sin(TAU * ph) if anim in ("walk", "run") else 2 * math.sin(TAU * ph)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col)
        _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.12, 0.09, 0.07), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 7, col)
        _seg(ctx, e, h, 6, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1]

    # áo choàng xám phía sau
    _poly(ctx, [(sh[0] - 4, sh[1]), (sh[0] + 5, sh[1] + 2), (hip[0] + 13, hip[1] + 36),
                (hip[0] - 30 + sway, hip[1] + 34)], shade(ROBE, 0.78), lw=1.6)

    # tay xa + kiếm (sau thân), đưa xa đầu
    hB, aB = arm(p["armB"], shade(cloth, 0.8))
    _weapon(ctx, "sword", hB, aB, kit, 0, ph)
    leg(p["legB"], shade(pants, 0.85))

    # thân áo + giáp minh quang
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    vest = [(mid[0] - 10 * n[0] - 4 * n[1], mid[1] - 10 * n[1] + 4 * n[0]),
            (mid[0] + 10 * n[0] - 4 * n[1], mid[1] + 10 * n[1] + 4 * n[0]),
            (sh[0] + 9 * n[0] + 2 * n[1], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, vest, armor, lw=1.5)
    for i in range(1, 3):
        t = i / 3
        _seg(ctx, mix(vest[0], vest[3], t), mix(vest[1], vest[2], t), 1, shade(armor, 0.7), outline=False)
    _seg(ctx, (vest[0][0] + 2, vest[0][1] + 3), (vest[3][0] + 2, vest[3][1] + 2), 1.5,
         (1, 1, 1), outline=False)
    _poly(ctx, [(hip[0] + 4, hip[1] + 6), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
                (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] + 3, sh[1] + 4)],
          (0.05, 0.03, 0.02), outline=False)
    # váy áo + dây thắt lưng viền đỏ
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2),
                (hip[0] + 16, hip[1] + 18), (hip[0] - 16, hip[1] + 18)], shade(ROBE, 0.95), lw=1.5)
    _seg(ctx, (hip[0] - 12, hip[1] - 1), (hip[0] + 12, hip[1] - 1), 3, trim, outline=False)
    leg(p["legF"], pants)

    # đầu, mặt, mũ cánh chuồn Đường
    fr = 9.5
    _face(ctx, head[0], head[1], fr, expr, mouth, skin)
    _head_gear(ctx, head[0], head[1], fr, kit)

    # tay gần
    arm(p["armF"], ROBE)
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, expr, mouth, ph):
    cloth = hex2rgb(kit.get("mau_ao", "#6D4C41"))
    armor = hex2rgb(kit.get("mau_giap", "#9E9E9E"))
    trim = hex2rgb(kit.get("mau_vien", "#F44336"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    R = 28.0
    hc = (0.0, -60.0)
    breathe = 0.8 * math.sin(TAU * ph)

    # áo choàng xám phía sau
    _poly(ctx, [(-66, 8 + breathe), (-44, -20), (44, -20), (66, 8 + breathe),
                (70, 62), (-70, 62)], shade(ROBE, 0.80), lw=2.2)
    # thân áo
    _poly(ctx, [(-50, 8 + breathe), (-44, -22), (44, -22), (50, 8 + breathe),
                (40, 62), (-40, 62)], cloth, lw=2.2)
    # giáp ngực minh quang
    _poly(ctx, [(-34, -18), (34, -18), (30, 30), (-30, 30)], armor, lw=1.8)
    for i in range(1, 4):
        y = -18 + i * 12
        _seg(ctx, (-33 + i, y), (33 - i, y), 1.4, shade(armor, 0.7), outline=False)
    _seg(ctx, (-26, -14), (-12, 20), 2.2, (1, 1, 1), outline=False)
    # bóng đổ mềm mặt phải thân áo
    _poly(ctx, [(20, -20), (44, -22), (50, 8), (40, 62), (22, 62), (30, 20)],
          (0.05, 0.03, 0.02), outline=False)
    _seg(ctx, (-40, -18), (40, -18), 3, trim, outline=False)
    _seg(ctx, (-40, 46), (40, 46), 4, trim)
    _circle(ctx, -40, -14, 10, armor, lw=1.6)
    _circle(ctx, 40, -14, 10, armor, lw=1.6)
    _poly(ctx, [(-12, -22), (12, -22), (12, -34), (-12, -34)], shade(skin, 0.95), lw=1.2)

    # đầu, mặt, mũ (cùng hình học với toàn thân, phóng theo R)
    _face(ctx, hc[0], hc[1], R, expr, mouth, skin)
    _head_gear(ctx, hc[0], hc[1], R, kit)


# ---------------------------------------------------------------- API
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view='full': toàn thân, gốc ở điểm chạm đất, 100 đơn vị = 1,8 m, quay mặt phải.
    view='bust': cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị."""
    kit = kit or {}
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in ("X", "A", "E", "I", "O", "U", "F"):
        mouth = "X"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth, ph % 1.0)
    else:
        _full(ctx, kit, anim, ph % 1.0, expr, mouth)
    ctx.restore()
