# -*- coding: utf-8 -*-
"""NV040 Đỗ Anh Hàn – văn nhân, mưu sĩ khởi nghĩa (Chính sử, phim P08).
Áo thụng nâu, nón lá, râu bạc; vẽ bằng cairo theo kiểu cắt giấy 2D."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV040", "ten": "Đỗ Anh Hàn", "height": 1.0}

TAU = math.tau
DARK = (0.12, 0.08, 0.06)
MAU_NV = hex2rgb("#7E5109")          # màu nhân vật: dây thắt lưng, khăn đeo
HAT = (0.86, 0.79, 0.52)             # nón lá
HAT_HI = (0.96, 0.92, 0.70)          # mảng sáng nón (phía nguồn sáng)
HAT_SH = (0.60, 0.50, 0.28)
BEARD = (0.86, 0.84, 0.80)           # râu bạc
HAIR = (0.10, 0.09, 0.08)
EYE_WHITE = (0.96, 0.94, 0.88)
LIGHT_DIR = (-0.6, -0.8)             # nguồn sáng: trên-trái (buổi sáng sớm/nắng nhẹ)

# Khẩu hình tiếng Việt: (rộng, mở trên, mở dưới, có răng, lệch x)
VISEME = {
    "X": (1.8, 0.15, 0.15, False, 0.0),   # ngậm: m, b, p
    "A": (1.9, 2.0, 1.6, True, 0.0),      # a, ă, â
    "E": (2.4, 1.1, 0.9, True, 0.0),      # e, ê
    "I": (2.8, 0.45, 0.45, False, 0.0),   # i, y (môi bẹt ngang)
    "O": (1.1, 1.7, 1.4, False, -0.2),    # o, ô, ơ
    "U": (1.0, 0.9, 0.9, False, 0.6),     # u, ư (môi chu ra)
    "F": (2.0, 0.2, 0.9, True, 0.0),      # ph, v (răng trên chạm môi dưới)
}

# Biểu cảm: lông mày (trái, phải), mí (trái, phải), độ mở mắt, độ chảy khóe miệng (+ = xuống)
EXPR = {
    "neutral":    {"brow": (0.0, 0.0),   "lid": (0.0, 0.0), "open": 1.0, "c": 0.0},
    "angry":      {"brow": (-1.2, 1.2),  "lid": (0.3, 1.0), "open": 0.7, "c": 0.5},
    "determined": {"brow": (-0.2, 0.6),  "lid": (0.2, 0.4), "open": 0.6, "c": 0.3},
    "sad":        {"brow": (1.0, -1.4),  "lid": (0.8, 0.1), "open": 0.8, "c": 1.0},
    "shout":      {"brow": (-1.4, -1.4), "lid": (-0.4, -0.4), "open": 1.5, "c": 0.6},
    "smile":      {"brow": (-0.4, -0.4), "lid": (0.0, 0.0), "open": 0.2, "c": -1.0},
    "fear":       {"brow": (-1.8, -1.8), "lid": (-0.8, -0.8), "open": 1.6, "c": 0.2},
}


def _rgba(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _shade_side(ctx, pts, a=0.18):
    """Lớp tối phía bóng (bên phải, ngược nguồn sáng)."""
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _rgba(ctx, (0.20, 0.10, 0.05), a)
    ctx.fill()


# ---------------------------------------------------------------- khuôn mặt (đơn vị đầu: R = 10)
def _eye(ctx, ex, ey, e, expr):
    if expr == "smile":
        ctx.arc(ex, ey + 0.8, 1.1, math.pi * 1.15, math.pi * 1.85)
        ctx.set_line_width(0.7)
        _rgba(ctx, DARK)
        ctx.stroke()
        return
    o = e["open"]
    rw = 0.85 + 0.25 * o
    # lòng trắng + đồng tử (nhìn về phía trước, hơi xuống)
    _circle(ctx, ex, ey, rw, EYE_WHITE, outline=False)
    _circle(ctx, ex + 0.2, ey + 0.15, 0.45 + 0.12 * o, DARK, outline=False)
    _circle(ctx, ex + 0.05, ey - 0.1, 0.13, (1, 1, 1), outline=False)   # điểm sáng mắt
    # mí trên: đường tối tạo cảm xúc (ll/lr dương = sụp, âm = mở to)
    ll, lr = e["lid"]
    top = ey - rw
    _seg(ctx, (ex - rw - 0.3, top + 0.2 + ll), (ex + rw + 0.3, top + 0.2 + lr), 0.75, DARK, outline=False)


def _mouth(ctx, vis, c, mx=5.4, my=6.4):
    w, top, bot, teeth, dx = VISEME.get(vis, VISEME["X"])
    mx += dx
    if top < 0.3 and bot < 0.3:          # ngậm môi
        ctx.move_to(mx - w, my + c)
        ctx.curve_to(mx - w * 0.4, my + 0.4, mx + w * 0.4, my + 0.4, mx + w, my - c)
        ctx.set_line_width(0.7)
        _rgba(ctx, DARK)
        ctx.stroke()
        return
    pts = [(mx - w, my + c), (mx - w * 0.5, my - top), (mx, my - top * 1.05), (mx + w * 0.5, my - top),
           (mx + w, my - c), (mx + w * 0.5, my + bot), (mx, my + bot * 1.05), (mx - w * 0.5, my + bot)]
    _poly(ctx, pts, (0.30, 0.09, 0.08), outline=True, lw=0.6)
    if teeth:
        _poly(ctx, [(mx - w * 0.7, my - top + 0.2), (mx + w * 0.7, my - top + 0.2),
                    (mx + w * 0.7, my - top + 0.9), (mx - w * 0.7, my - top + 0.9)],
              (0.96, 0.94, 0.88), outline=False)
    # viền môi trên sáng nhẹ để khẩu hình đọc được ở cỡ nhỏ
    _seg(ctx, (mx - w * 0.8, my - c - 0.2), (mx + w * 0.8, my - c - 0.2), 0.35, (0.85, 0.55, 0.45), outline=False)


def _hat(ctx):
    """Nón lá: chóp ở trên, vành mỏng phía dưới, sườn tối bên phải, mảng sáng bên trái."""
    ctx.move_to(-14, -8.5)
    ctx.curve_to(-9, -14, -4, -18, -1, -22)
    ctx.curve_to(3, -18, 9, -14, 13, -8.5)
    ctx.close_path()
    _rgba(ctx, HAT)
    ctx.fill_preserve()
    ctx.set_line_width(0.9)
    _rgba(ctx, OUTLINE)
    ctx.stroke()
    _poly(ctx, [(-1, -22), (3, -18), (9, -14), (13, -8.5), (3, -10)], HAT_SH, outline=False)
    _poly(ctx, [(-1, -21.5), (-6, -17), (-11, -12.5), (-8, -10.5), (-1, -14)], HAT_HI, outline=False)
    for x in (-9, -4, 3, 8):
        _seg(ctx, (-1, -21.5), (x, -9.0), 0.35, (0.50, 0.42, 0.22), outline=False)
    ctx.save()
    ctx.translate(-0.5, -8.6)
    ctx.scale(15, 2.2)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _rgba(ctx, HAT)
    ctx.fill_preserve()
    ctx.set_line_width(0.8)
    _rgba(ctx, OUTLINE)
    ctx.stroke()


def _head(ctx, kit, expr, mouth, ph):
    """Vẽ đầu quanh gốc (tâm đầu), đơn vị đầu; tỉ lệ do ctx.scale quyết định."""
    e = EXPR.get(expr, EXPR["neutral"])
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    # búi tóc sau gáy (nằm dưới nón)
    _circle(ctx, -8, -6, 3.2, HAIR, outline=False)
    # mặt
    _circle(ctx, 0, 0, 10, skin, lw=0.9)
    # bóng đổ khối: nửa phải tối, viền sáng bên trái
    ctx.arc(0, 0, 10, -math.pi / 2, math.pi / 2)
    ctx.close_path()
    _rgba(ctx, (0.25, 0.12, 0.05), 0.24)
    ctx.fill()
    _circle(ctx, -2.6, 1.0, 2.2, shade(skin, 0.92), outline=False)     # tai
    # râu bạc (bắt đầu dưới miệng, không che miệng)
    _poly(ctx, [(1.0, 7.8), (8.5, 7.8), (7.8, 10.5), (5.0, 17.0), (2.2, 19.0), (-0.5, 11.5)], BEARD, lw=0.6)
    for x in (3.0, 5.0, 7.0):
        _seg(ctx, (x, 10.5), (x - 0.8, 16.0 - (x - 3) * 0.6), 0.35, (0.62, 0.60, 0.56), outline=False)
    # ria mép đen tách bạch
    _seg(ctx, (3.2, 4.4), (7.8, 4.6), 0.9, HAIR, outline=False)
    # mũi
    _seg(ctx, (7.4, -2.0), (8.6, 1.4), 0.6, shade(skin, 0.8), outline=False)
    _seg(ctx, (8.6, 1.4), (7.0, 2.0), 0.45, shade(skin, 0.75), outline=False)
    # lông mày (trái: mắt xa; phải: đuôi gần sống mũi)
    by = -5.8
    bl, br = e["brow"]
    for ex in (2.4, 6.0):
        _seg(ctx, (ex - 1.8, by + bl), (ex + 1.8, by + br), 1.0, DARK, outline=False)
    # mắt
    _eye(ctx, 2.4, -3.0, e, expr)
    _eye(ctx, 6.0, -3.2, e, expr)
    # miệng (khẩu hình + biểu cảm)
    _mouth(ctx, mouth.upper() if mouth else "X", e["c"])
    _hat(ctx)


# ---------------------------------------------------------------- toàn thân
def _arm(ctx, sh, a, col, skin):
    e = _pt(sh, a[0], 17)
    h = _pt(e, a[0] + a[1], 15)
    _seg(ctx, sh, e, 7.5, col)
    _seg(ctx, e, h, 7, col)
    _circle(ctx, h[0], h[1], 2.8, skin, lw=0.8)
    return h


def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    sandal = (0.30, 0.20, 0.12)
    p = pose(anim if anim in ("idle", "walk", "run", "attack", "die", "dead") else "idle", ph, "thrust")
    # bóng đổ dưới chân (nguồn sáng trên-trái nên bóng lệch về phải)
    ctx.save()
    ctx.translate(4, 0)
    ctx.scale(1.0, 0.12)
    ctx.arc(0, 0, 40, 0, TAU)
    ctx.restore()
    _rgba(ctx, (0, 0, 0), 0.30)
    ctx.fill()
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
        # bóng đổ dưới thân khi ngã
        _rgba(ctx, (0, 0, 0), 0.15)
        ctx.rectangle(-20, -6, 70, 8)
        ctx.fill()
    hip = (0, -52 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 13)
    # guốc thò dưới áo
    for lg in (p["legB"], p["legF"]):
        fx = 22 * math.sin(math.radians(lg[0]))
        _poly(ctx, [(fx - 5, -5), (fx + 9, -5), (fx + 10, -1), (fx - 5, -1)], sandal, lw=1)
    # tay xa (sau thân)
    _arm(ctx, sh, p["armB"], shade(cloth, 0.7), skin)
    # thân áo thụng
    _poly(ctx, [(sh[0] - 10, sh[1] + 2), (sh[0] + 10, sh[1] + 2), (17, -3), (-17, -3)], cloth, lw=2.0)
    _shade_side(ctx, [(sh[0] + 4, sh[1] + 2), (sh[0] + 10, sh[1] + 2), (17, -3), (4, -3)], 0.24)
    # vạt áo sáng bên trái (đón nguồn sáng)
    _poly(ctx, [(sh[0] - 9, sh[1] + 3), (sh[0] - 4, sh[1] + 3), (-9, -3), (-14, -3)], mix(cloth, (1, 1, 0.9), 0.15), outline=False)
    # cổ áo chữ V và dây thắt lưng
    _seg(ctx, (sh[0] - 6, sh[1] + 2), (sh[0], sh[1] + 14), 2, trim, outline=False)
    _seg(ctx, (sh[0] + 6, sh[1] + 2), (sh[0], sh[1] + 14), 2, trim, outline=False)
    _seg(ctx, (-15, -46), (15, -46), 4, MAU_NV, outline=False)
    _seg(ctx, (9, -44), (13, -30), 3, MAU_NV, outline=False)
    _seg(ctx, (-17, -3), (17, -3), 2.2, trim, outline=False)
    # tay gần (trước thân)
    _arm(ctx, sh, p["armF"], cloth, skin)
    # đầu
    ctx.save()
    ctx.translate(head[0], head[1])
    _head(ctx, kit, expr, mouth, ph)
    ctx.restore()
    ctx.restore()


# ---------------------------------------------------------------- cận cảnh nửa người
def _bust(ctx, kit, expr, mouth, ph):
    cloth = hex2rgb(kit.get("mau_ao", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))
    s = math.sin(TAU * ph)
    # thân áo thụng (vai ở -14, cắt khung dưới)
    _poly(ctx, [(-46, -14), (46, -14), (60, 60), (-60, 60)], cloth, lw=2.5)
    _shade_side(ctx, [(10, -14), (46, -14), (60, 60), (14, 60)], 0.24)
    _poly(ctx, [(-46, -14), (-30, -14), (-34, 60), (-60, 60)], mix(cloth, (1, 1, 0.9), 0.12), outline=False)
    # cổ và cổ áo chữ V
    _seg(ctx, (0, -26), (0, -12), 13, skin, outline=False)
    _poly(ctx, [(-14, -14), (0, 6), (14, -14), (8, -14), (0, -2), (-8, -14)], trim, lw=1.0)
    # dây thắt lưng màu nhân vật
    _seg(ctx, (-60, 30), (60, 30), 9, MAU_NV, outline=False)
    _seg(ctx, (40, 34), (46, 60), 6, MAU_NV, outline=False)
    # tay phải gesture giơ tay giảng giải
    e = (48, 30)
    h = (28 + 4 * s, 6 - 14 * abs(s))
    _seg(ctx, (42, -6), e, 14, shade(cloth, 0.9))
    _seg(ctx, e, h, 12, shade(cloth, 0.9))
    _circle(ctx, h[0], h[1], 5, skin, lw=1.2)
    # đầu cận cảnh
    ctx.save()
    ctx.translate(0, -44)
    ctx.scale(2.6, 2.6)
    _head(ctx, kit, expr, mouth, ph)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân quanh điểm chạm đất; view="bust": cận cảnh nửa người quanh giữa ngực."""
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth, ph)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
