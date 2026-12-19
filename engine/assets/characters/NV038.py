# -*- coding: utf-8 -*-
"""NV038 – Phùng Hải (Việt, khởi nghĩa, thế kỷ 8). Vẽ cắt giấy 2D bằng cairo.
Trang phục: áo vải thô, khăn đen (headwrap), giáp nhẹ, dây lưng màu #873600, cầm giáo.
Ánh sáng: nguồn chính từ trên-trái; mặt/thân phải tối; bóng dưới chân và bóng cằm.
Không chữ Latin trên trang phục; không máu me."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        pose, _helmet, draw_human)

META = {"id": "NV038", "ten": "Phùng Hải", "height": 1.0}

TAU = math.tau
MAU_DAI = hex2rgb("#873600")          # màu nhận diện (dây lưng/thắt đai)
BROW = (0.12, 0.08, 0.05)
TEETH = (0.96, 0.95, 0.90)
MOUTH_DARK = (0.24, 0.08, 0.06)
TONGUE = (0.70, 0.32, 0.30)
BODY_SCALE = 1.06                     # vạm vỡ hơn người thường một chút
SHADOW_RGBA = (0.08, 0.03, 0.02)

# Biểu cảm: by=độ cao lông mày, tl/tr=độ nghiêng trái/phải, c=độ cong miệng,
# sq=độ mở mắt, lid=độ nghiêng mí trên (+ = đuôi mắt trong hạ xuống), omin=mở miệng tối thiểu
EXPR = {
    "neutral":    dict(by=-1.0, tl=0.0,  tr=0.0,  c=0.0,  sq=1.00, lid=0.0,  omin=0.0),
    "angry":      dict(by=-0.9, tl=1.2,  tr=-0.3, c=-0.6, sq=0.66, lid=1.1,  omin=0.0),
    "determined": dict(by=-1.0, tl=0.5,  tr=0.3,  c=-0.2, sq=0.78, lid=0.5,  omin=0.0),
    "sad":        dict(by=-0.8, tl=-1.0, tr=0.5,  c=-0.9, sq=0.95, lid=-0.6, omin=0.0),
    "shout":      dict(by=-1.6, tl=-0.3, tr=-0.3, c=0.0,  sq=1.20, lid=0.0,  omin=3.6),
    "smile":      dict(by=-1.2, tl=-0.2, tr=-0.2, c=1.0,  sq=0.80, lid=0.0,  omin=0.0),
    "fear":       dict(by=-2.0, tl=-0.6, tr=-0.6, c=-0.3, sq=1.35, lid=0.0,  omin=1.4),
}

# Khẩu hình: (độ rộng môi, độ mở miệng) theo đơn vị đầu (bán kính đầu 9.5)
VISEME = {
    "X": (2.6, 0.0),   # m, b, p: ngậm môi
    "A": (3.4, 3.4),   # a, ă, â: miệng mở rộng theo chiều dọc
    "E": (4.2, 1.7),   # e, ê: miệng vừa, ngang
    "I": (4.6, 0.7),   # i, y: môi căng ngang
    "O": (2.2, 3.0),   # o, ô, ơ: môi tròn mở
    "U": (1.6, 1.8),   # u, ư: môi chu
    "F": (3.2, 0.9),   # ph, v: răng trên chạm môi dưới
}


def _path(ctx, pts):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _eye(ctx, x, y, r, e, far):
    """Mắt: lòng trắng, đồng tử, mí trên nghiêng theo biểu cảm."""
    sq = e["sq"]
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1.0, sq)
    ctx.new_path()
    ctx.arc(0, 0, r, 0, TAU)
    ctx.set_source_rgb(0.97, 0.95, 0.91)
    ctx.fill_preserve()
    ctx.set_line_width(0.5)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    ctx.new_path()
    ctx.arc(0.4, 0.15, r * 0.55, 0, TAU)
    ctx.set_source_rgb(*OUTLINE)
    ctx.fill()
    ctx.restore()
    # mí trên: đường tối phủ phần trên mắt khi biểu cảm hạ mí
    if sq < 1.0 or e["lid"]:
        lid = e["lid"] * (0.6 if far else 1.0)
        top = y - r * sq * 0.95
        ctx.set_line_cap(1)
        ctx.set_line_width(1.1)
        ctx.set_source_rgb(*OUTLINE)
        ctx.move_to(x - r * 1.1, top - lid * 0.8)
        ctx.line_to(x + r * 1.1, top + lid * 0.8)
        ctx.stroke()


def _brow(ctx, x, y, e, w=0.9, side="tl"):
    ctx.set_line_cap(1)
    ctx.set_line_width(w)
    ctx.set_source_rgb(*BROW)
    ctx.new_path()
    ctx.move_to(x - 1.8, y + e[side])
    ctx.line_to(x + 1.8, y + e["tr"] if side == "tl" else y - e["tl"])
    ctx.stroke()


def _mouth(ctx, vis, e):
    """Khẩu hình: mỗi hình được tạo path riêng và tô ngay, không lẫn màu."""
    w, o = VISEME.get(vis, VISEME["X"])
    o = max(o, e["omin"])
    c = e["c"]
    mx, my = 4.6, 5.2
    ctx.save()
    if o < 0.35:                       # khép môi, cong theo biểu cảm
        ctx.new_path()
        ctx.set_line_cap(1)
        ctx.set_line_width(1.0)
        ctx.set_source_rgb(*OUTLINE)
        ctx.move_to(mx - w / 2, my - 0.6 * c)
        ctx.curve_to(mx - w / 4, my + 0.9 * c, mx + w / 4, my + 0.9 * c, mx + w / 2, my - 0.6 * c)
        ctx.stroke()
        ctx.restore()
        return
    cy = my + o * 0.45 - 0.3 * c
    ry = max(o, 0.5) / 2
    # lòng miệng
    ctx.new_path()
    ctx.save(); ctx.translate(mx, cy); ctx.scale(w / 2, ry); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
    ctx.set_source_rgb(*MOUTH_DARK)
    ctx.fill_preserve()
    ctx.set_line_width(0.6)
    ctx.set_source_rgb(*OUTLINE)
    ctx.stroke()
    # lưỡi (tô riêng, nằm trong lòng miệng)
    if o > 1.2:
        ctx.new_path()
        ctx.save(); ctx.translate(mx, cy + ry * 0.45); ctx.scale(w * 0.28, ry * 0.45)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        ctx.set_source_rgb(*TONGUE)
        ctx.fill()
    # răng trên cho âm F và miệng mở vừa
    if vis == "F" or (o > 0.9 and vis in ("A", "E", "I")):
        ctx.new_path()
        ctx.rectangle(mx - w * 0.38, cy - ry, w * 0.76, 0.6)
        ctx.set_source_rgb(*TEETH)
        ctx.fill()
    ctx.restore()


def _draw_head(ctx, kit, expr, mouth):
    """Vẽ đầu quanh gốc (0,0), bán kính 9.5. Mặt quay sang phải."""
    e = EXPR.get(expr, EXPR["neutral"])
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    _circle(ctx, 0, 0, 9.5, skin, lw=1.6)
    # bóng khối: vùng phải của mặt tối, clip trong đầu
    ctx.save()
    ctx.new_path()
    ctx.arc(0, 0, 9.4, 0, TAU)
    ctx.clip()
    _path(ctx, [(3.0, -10), (10, -10), (10, 10), (3.0, 10)])
    ctx.set_source_rgba(SHADOW_RGBA[0], SHADOW_RGBA[1], SHADOW_RGBA[2], 0.30)
    ctx.fill()
    ctx.restore()
    _helmet(ctx, kit.get("mu", "headwrap"), 0, 0, kit)
    # mũi: khối nhỏ bóng ở cánh phải
    _seg(ctx, (5.2, 0.8), (6.6, 3.0), 1.0, shade(skin, 0.72), outline=False)
    # mắt xa (nhỏ) và mắt gần
    far, near = (-0.4, 0.8, 1.2), (3.8, 0.6, 1.5)
    for ex, ey, r in (far, near):
        _eye(ctx, ex, ey, r, e, far=(ex == far[0]))
    # lông mày: mắt gần dày hơn để đọc được ở cỡ nhỏ
    _brow(ctx, far[0], e["by"] + 0.2, e, 0.7, side="tl")
    _brow(ctx, near[0], e["by"], e, 1.0, side="tr")
    _mouth(ctx, mouth, e)


def _shadow(ctx, anim):
    spread = 52 if anim in ("die", "dead") else 40
    ctx.save()
    ctx.translate(0, 1)
    ctx.scale(1.0, 0.15)
    ctx.new_path()
    ctx.arc(0, 0, spread, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.fill()


def _full(ctx, kit, anim, ph, expr, mouth):
    _shadow(ctx, anim)
    p = pose(anim, ph, "thrust")
    ctx.save()
    ctx.scale(BODY_SCALE, BODY_SCALE)
    draw_human(ctx, kit, "spear", anim, ph, 1.0)
    # overlay đầu và dây lưng nhận diện; đặt đúng khớp với rig
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    sh = _pt(hip, 180 + p["lean"], 30)
    hd = _pt(sh, 180 + p["lean"], 12)
    _seg(ctx, (hip[0] - 10, hip[1] - 2), (hip[0] + 10, hip[1] - 2), 3.2, MAU_DAI)
    ctx.save()
    ctx.translate(*hd)
    _draw_head(ctx, kit, expr, mouth)
    ctx.restore()
    ctx.restore()


def _bust(ctx, kit, expr, mouth, ph):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    armor = hex2rgb(kit.get("mau_giap", "#3E2723"))
    trim = hex2rgb(kit.get("mau_vien", "#FF7043"))
    skin = hex2rgb(kit.get("mau_da", "#B07A4F"))
    breath = 1.2 * math.sin(TAU * ph)
    ctx.save()
    ctx.translate(0, breath)
    # cổ, có bóng cằm để đầu không dính phẳng vào thân
    _poly(ctx, [(-11, -44), (11, -44), (12, -10), (-12, -10)], skin, lw=1.5)
    _poly(ctx, [(-11, -40), (11, -40), (11, -30), (-11, -30)], shade(skin, 0.7), outline=False)
    torso = [(-70, 170), (-64, 14), (-40, -10), (0, -16), (40, -10), (64, 14), (70, 170)]
    # thân áo vải thô
    _poly(ctx, torso, cloth)
    # khối tối bên phải, clip đúng trong áo (ánh sáng trên-trái)
    ctx.save()
    _path(ctx, torso)
    ctx.clip()
    _path(ctx, [(8, -20), (80, -20), (80, 180), (8, 180), (30, 60)])
    ctx.set_source_rgba(SHADOW_RGBA[0], SHADOW_RGBA[1], SHADOW_RGBA[2], 0.30)
    ctx.fill()
    ctx.restore()
    # giáp nhẹ (áo ghép)
    _poly(ctx, [(-40, -8), (0, 14), (40, -8), (50, 60), (-50, 60)], armor, lw=1.5)
    _seg(ctx, (-36, 20), (36, 20), 1, shade(armor, 0.7), outline=False)
    _seg(ctx, (-30, 40), (30, 40), 1, shade(armor, 0.7), outline=False)
    # viền cổ
    _seg(ctx, (-38, -9), (0, 2), 2.5, trim, outline=False)
    _seg(ctx, (38, -9), (0, 2), 2.5, trim, outline=False)
    # dây lưng/thắt đai màu nhận diện chéo ngực
    _seg(ctx, (-52, 40), (46, 118), 9, MAU_DAI)
    # đầu, phóng to 2.6 lần
    ctx.save()
    ctx.translate(0, -62)
    ctx.scale(2.6, 2.6)
    _draw_head(ctx, kit, expr, mouth)
    ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất (100 đv = 1,8 m).
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đv.
    anim: idle | walk | run | attack | die | dead ; expr: neutral | angry | determined |
    sad | shout | smile | fear ; mouth: X | A | E | I | O | U | F."""
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VISEME:
        mouth = "X"
    ph = ph % 1.0
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth, ph)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
