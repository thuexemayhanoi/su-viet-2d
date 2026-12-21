# -*- coding: utf-8 -*-
"""NV094 - Trần Nhật Duật (Chiêu Văn vương, 1285). Cutout 2D bằng cairo.

Gốc (view="full"): điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
Gốc (view="bust"): giữa ngực, đầu cao khoảng 60 đơn vị.
Ánh sáng: một nguồn từ trên trái, phần tối đổ về phải-dưới.
Chỉ dùng math, cairo và các hàm tiện ích của engine.rig."""
import math

from engine.rig import ear, _seg, _poly, _circle, _pt, _weapon, pose, hex2rgb, shade, mix, OUTLINE

_ARMED = [True]     # draw(..., armed=False): cảnh trong nhà / đời thường → cất vũ khí


def _weapon_if(*args, **kw):
    if _ARMED[0]:
        return _weapon(*args, **kw)

TAU = math.tau
META = {"id": "NV094", "ten": "Trần Nhật Duật", "height": 1.0}

CHAR_COLOR = "#A93226"   # màu nhân vật: dải lưng/khăn đai
HEAD_R = 9.5             # bán kính đầu trong không gian đơn vị đầu
LIP = (0.52, 0.20, 0.16)

# Biểu cảm: (độ mở mắt, y lông mày trong, y lông mày ngoài, độ cong khóe miệng)
EXPR = {
    "neutral":    (1.00, -2.6, -3.0, 0.0),
    "angry":      (0.78, -0.9, -5.0, -0.9),
    "determined": (0.70, -1.7, -3.8, -0.4),
    "sad":        (0.92, -3.8, -1.8, -1.4),
    "shout":      (1.25, -3.8, -4.8, 0.0),
    "smile":      (0.50, -2.8, -3.4, 1.6),
    "fear":       (1.32, -4.2, -4.4, -0.3),
}

# Khẩu hình: (độ mở, độ rộng, hình dạng)
VISEME = {
    "X": (0.0, 2.9, "line"),     # m, b, p: ngậm môi
    "A": (3.8, 3.4, "wide"),     # a, ă, â
    "E": (2.4, 3.8, "wide"),     # e, ê
    "I": (0.9, 4.6, "line"),     # i, y: môi kéo ngang
    "O": (3.2, 2.0, "round"),    # o, ô, ơ
    "U": (2.2, 1.8, "pout"),     # u, ư: môi chu ra
    "F": (1.0, 3.2, "teeth"),    # ph, v: răng trên chạm môi dưới
}


def _rgba(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _clip_poly(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.clip()


def _cols(kit):
    """Lấy màu từ kit, có giá trị mặc định khi thiếu."""
    cloth = hex2rgb(kit.get("mau_ao", "#B71C1C"))
    return {
        "cloth": cloth,
        "pants": shade(cloth, 0.5),
        "metal": hex2rgb(kit.get("mau_giap", "#5D4037")),
        "trim": hex2rgb(kit.get("mau_vien", "#FFC107")),
        "skin": hex2rgb(kit.get("mau_da", "#C68E5A")),
        "char": hex2rgb(CHAR_COLOR),
        "dark": (0.10, 0.07, 0.05),
        "beard": (0.16, 0.14, 0.13),
        "shadow_cloth": shade(cloth, 0.62),
    }


# ---------------------------------------------------------------- mặt
def _eye(ctx, x, y, open_, cols):
    """Mắt phượng: lòng trắng ấm, con ngươi tối, mí trên đậm."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(0.85, max(0.18, open_ * 0.72))     # 21/12 (P26): hai mắt từng chạm nhau, trông như đeo kính
    ctx.arc(0, 0, 1.8, 0, TAU)
    ctx.restore()
    _rgba(ctx, (0.97, 0.95, 0.90))
    ctx.fill_preserve()
    ctx.set_line_width(0.5)
    _rgba(ctx, OUTLINE)
    ctx.stroke()
    _circle(ctx, x + 0.5, y + 0.1, 0.8, cols["dark"], outline=False)
    if open_ < 1.0:   # mí trên
        _seg(ctx, (x - 1.6, y - 1.0 * open_), (x + 1.6, y - 1.0 * open_), 1.0, OUTLINE, outline=False)


def _mouth(ctx, mouth, expr):
    open_, w, shape = VISEME.get(mouth, VISEME["X"])
    corner = EXPR[expr][3]
    x, y = 4.6, 6.4
    if expr == "shout":
        open_ = max(open_, 4.4); w = max(w, 3.6); shape = "wide"
    if expr == "fear" and mouth == "X":
        open_, w, shape = 1.8, 2.4, "round"
    lw = w / 2
    cy_end = -corner * 0.8
    if shape in ("round", "pout") and open_ > 0.3:
        dx = 0.7 if shape == "pout" else 0.0
        ctx.save()
        ctx.translate(x + dx, y)
        ctx.scale(lw * 0.55, open_ * 0.55)
        ctx.arc(0, 0, 1.0, 0, TAU)
        ctx.restore()
        _rgba(ctx, (0.30, 0.08, 0.06)); ctx.fill_preserve()
        ctx.set_line_width(0.9); _rgba(ctx, LIP); ctx.stroke()
        return
    if open_ < 0.3:  # ngậm môi / môi thẳng
        ctx.move_to(x - lw, y + cy_end)
        ctx.curve_to(x - lw / 2, y + 0.6, x + lw / 2, y + 0.6, x + lw, y + cy_end)
        ctx.set_line_width(1.3); _rgba(ctx, OUTLINE); ctx.stroke()
        if shape == "line" and mouth == "X":
            _seg(ctx, (x - lw * 0.6, y + 0.9), (x + lw * 0.6, y + 0.9), 0.7, LIP, outline=False)
        return
    top = y - open_ / 2
    bot = y + open_ / 2
    _poly(ctx, [(x - lw, y + cy_end), (x, top), (x + lw, y + cy_end), (x, bot)], (0.30, 0.09, 0.07), lw=1.0)
    _seg(ctx, (x - lw, y + cy_end), (x + lw, y + cy_end), 0.6, LIP, outline=False)
    if shape == "teeth":
        _poly(ctx, [(x - lw * 0.6, top), (x + lw * 0.6, top), (x + lw * 0.5, top + 1.0), (x - lw * 0.5, top + 1.0)],
              (0.97, 0.96, 0.92), lw=0.4)


def _mustache_beard(ctx, cols):
    _seg(ctx, (3.0, 4.2), (7.4, 4.6), 1.1, cols["beard"], outline=False)
    _poly(ctx, [(3.0, 9.4), (6.8, 9.0), (6.0, 15.5), (4.8, 21.0), (3.4, 15.0)], cols["beard"], lw=0.9)
    _seg(ctx, (4.9, 11.0), (4.4, 18.0), 0.5, (0.42, 0.40, 0.38), outline=False)


def _head(ctx, expr, mouth, kit, cols):
    """Vẽ đầu trong không gian đơn vị đầu, tâm (0,0), mặt hướng phải."""
    if expr not in EXPR:
        expr = "neutral"
    open_, bin_, bout, _ = EXPR[expr]
    skin = cols["skin"]
    _circle(ctx, -6.5, -7.5, 4.6, cols["dark"], outline=False)
    ctx.save()
    ctx.arc(0, 0, HEAD_R, 0, TAU)
    ctx.clip()
    _rgba(ctx, shade(skin, 0.72)); ctx.paint()
    ctx.arc(-1.8, -1.6, HEAD_R - 0.3, 0, TAU)
    _rgba(ctx, skin); ctx.fill()
    ctx.restore()
    ctx.arc(0, 0, HEAD_R, 0, TAU)
    _rgba(ctx, OUTLINE); ctx.set_line_width(2); ctx.stroke()
    ear(ctx, -4.8, 2.2, 1.9, skin)   # tai lùi về sau và thấp hơn mắt (21/12, P26)
    bronze = mix(cols["metal"], (0.8, 0.6, 0.2), 0.45)
    _poly(ctx, [(-8.6, -3.8), (8.6, -3.8), (5.0, -12.6), (-5.4, -12.6)], bronze)
    _poly(ctx, [(-8.6, -3.8), (-2.0, -3.8), (-3.4, -12.0), (-5.4, -12.6)], shade(bronze, 1.15), outline=False)
    _seg(ctx, (-8.6, -3.8), (8.6, -3.8), 2.0, cols["trim"], outline=False)
    _circle(ctx, -0.4, -13.2, 1.2, cols["trim"], outline=False)
    _seg(ctx, (0.6, bin_), (6.6, bout), 1.5, cols["dark"], outline=False)
    _eye(ctx, 1.8, 0.3, open_, cols)
    _eye(ctx, 5.6, 0.1, open_, cols)
    shadow_skin = mix(skin, (0.3, 0.15, 0.1), 0.35)
    _seg(ctx, (5.2, 1.4), (6.8, 4.0), 1.0, shadow_skin, outline=False)
    _seg(ctx, (6.2, 4.1), (7.0, 4.1), 0.8, shadow_skin, outline=False)
    _mustache_beard(ctx, cols)
    _mouth(ctx, mouth if mouth in VISEME else "X", expr)


# ---------------------------------------------------------------- toàn thân
def _full(ctx, kit, anim, ph, expr, mouth, cols):
    p = pose(anim, ph, "slash")
    cloth, pants, trim, skin = cols["cloth"], cols["pants"], cols["trim"], cols["skin"]
    ctx.save()
    ctx.translate(12, 0); ctx.scale(1.0, 0.16)
    ctx.arc(0, 0, 46, 0, TAU)
    ctx.restore()
    _rgba(ctx, (0.05, 0.03, 0.02), 0.38); ctx.fill()

    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"]) if not p["sit"] else (0, -28)
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)

    def leg(lg, col):
        k = _pt(hip, lg[0], 25)
        f = _pt(k, lg[0] - lg[1], 24)
        _seg(ctx, hip, k, 9, col)
        _seg(ctx, k, f, 8, col)
        _poly(ctx, [(f[0] - 3, f[1] - 3), (f[0] + 9, f[1] - 2), (f[0] + 9, f[1] + 3), (f[0] - 3, f[1] + 3)],
              (0.12, 0.08, 0.06), lw=1)

    def arm(a, col):
        e = _pt(sh, a[0], 15)
        h = _pt(e, a[0] + a[1], 15)
        _seg(ctx, sh, e, 9, col)
        _seg(ctx, e, h, 8, col)
        _circle(ctx, h[0], h[1], 3.2, skin, lw=1)
        return h, a[0] + a[1]

    hB, aB = arm(p["armB"], shade(cloth, 0.72))
    _weapon_if(ctx, "saber", hB, aB, kit, 0.0, ph)
    leg(p["legB"], shade(pants, 0.8))

    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))
    torso = [(hip[0] - 11 * n[0], hip[1] - 11 * n[1]), (hip[0] + 11 * n[0], hip[1] + 11 * n[1]),
             (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), (sh[0] - 9 * n[0], sh[1] - 9 * n[1])]
    _poly(ctx, torso, cloth)
    ctx.save()
    _clip_poly(ctx, torso)
    strip = [(hip[0] + 5 * n[0], hip[1] + 5 * n[1]), (hip[0] + 14 * n[0], hip[1] + 14 * n[1]),
             (sh[0] + 14 * n[0], sh[1] + 14 * n[1]), (sh[0] + 5 * n[0], sh[1] + 5 * n[1])]
    _poly(ctx, strip, cols["shadow_cloth"], outline=False)
    ctx.restore()
    mid = ((hip[0] + sh[0]) / 2, (hip[1] + sh[1]) / 2)
    _seg(ctx, (sh[0] - 9 * n[0], sh[1] - 9 * n[1]), (sh[0] + 9 * n[0], sh[1] + 9 * n[1]), 2.4, trim, outline=False)
    _seg(ctx, (mid[0] - 11 * n[0], mid[1] - 11 * n[1]), (mid[0] + 11 * n[0], mid[1] + 11 * n[1]),
         4.5, cols["char"])
    _poly(ctx, [(hip[0] - 12, hip[1] - 2), (hip[0] + 12, hip[1] - 2), (hip[0] + 16, hip[1] + 18),
                (hip[0] - 16, hip[1] + 18)], shade(cloth, 0.92), lw=1.5)
    _seg(ctx, (hip[0] - 16, hip[1] + 17), (hip[0] + 16, hip[1] + 17), 2.5, trim, outline=False)
    leg(p["legF"], pants)

    ctx.save()
    ctx.translate(head[0], head[1])
    _head(ctx, expr, mouth, kit, cols)
    ctx.restore()

    arm(p["armF"], cloth)


# ---------------------------------------------------------------- cận cảnh
def _bust(ctx, kit, expr, mouth, cols):
    """Đầu ~60 đơn vị (tỉ lệ 3,2), vai hẹp ±52, thân thu gọn trong khung."""
    cloth, trim, skin = cols["cloth"], cols["trim"], cols["skin"]
    # tay áo hai bên, nằm gọn sau thân
    _poly(ctx, [(-44, 12), (-68, 38), (-72, 104), (-54, 108), (-44, 44)], shade(cloth, 0.86), lw=2)
    _poly(ctx, [(44, 12), (68, 38), (72, 104), (54, 108), (44, 44)], shade(cloth, 0.62), lw=2)
    # cổ
    _poly(ctx, [(-10, -8), (10, -8), (12, 16), (-12, 16)], shade(skin, 0.88), lw=1.5)
    # thân áo
    body = [(-24, 8), (0, 12), (24, 8), (52, 16), (60, 52), (62, 110), (-62, 110), (-60, 52), (-52, 16)]
    _poly(ctx, body, cloth, lw=2.5)
    ctx.save()
    _clip_poly(ctx, body)
    # mảng tối bên phải (đối nguồn sáng trên trái)
    _poly(ctx, [(26, 4), (56, 8), (70, 112), (36, 112), (38, 50)], cols["shadow_cloth"], outline=False)
    # sáng nhẹ vai trái
    _poly(ctx, [(-52, 16), (-24, 8), (-30, 30), (-58, 40)], shade(cloth, 1.12), outline=False)
    # dải đai chéo nằm gọn trong thân (bị cắt theo thân)
    _seg(ctx, (-46, 26), (46, 72), 10, cols["char"], outline=True)
    _seg(ctx, (-46, 24), (46, 70), 1.8, trim, outline=False)
    ctx.restore()
    ctx.arc(0, 0, 0, 0, 0)
    # cổ áo chữ V viền vàng
    _poly(ctx, [(-17, 8), (17, 8), (0, 32)], trim, lw=1.8)
    _poly(ctx, [(-10, 8), (10, 8), (0, 24)], shade(skin, 0.85), outline=False)
    # đầu: tâm (0,-26), bán kính ~30 → cao ~60, chừa lề phía trên
    ctx.save()
    ctx.translate(0, -26)
    ctx.scale(3.2, 3.2)
    _head(ctx, expr, mouth, kit, cols)
    ctx.restore()


def _draw_impl(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """Vẽ Trần Nhật Duật. Xem docstring module để biết quy ước tọa độ."""
    kit = kit or {}
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VISEME:
        mouth = "X"
    if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
        anim = "idle"
    cols = _cols(kit)
    ctx.save()
    try:
        if view == "bust":
            _bust(ctx, kit, expr, mouth, cols)
        else:
            _full(ctx, kit, anim, ph, expr, mouth, cols)
    finally:
        ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X", armed=True):
    """như _draw_impl; armed=False: cất vũ khí (cảnh trong nhà, đời thường)."""
    _ARMED[0] = bool(armed)
    try:
        return _draw_impl(ctx, kit, anim, ph, view, expr, mouth)
    finally:
        _ARMED[0] = True
