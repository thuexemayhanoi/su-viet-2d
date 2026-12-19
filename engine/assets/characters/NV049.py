# -*- coding: utf-8 -*-
"""NV049 – Kiều Công Tiễn (Việt, phản). Nha tướng phản chủ, thế kỷ 10 (931–937).
Áo xám #4D5656, mũ vải xám, mắt hẹp, kiếm, cưỡi ngựa.
Vẽ bằng cairo, dùng lại thư viện rig (người, ngựa, hàm tiện ích)."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix,
                        OUTLINE, draw_human, draw_horse, pose)

TAU = math.tau
META = {"id": "NV049", "ten": "Kiều Công Tiễn", "height": 1.0}

ROBE = (0x4D / 255, 0x56 / 255, 0x56 / 255)     # #4D5656 – màu nhận diện
INK = (0.10, 0.07, 0.05)
LIP = (0.55, 0.28, 0.24)
TEETH = (0.96, 0.94, 0.88)

# Biểu cảm: (độ mở mắt, độ nghiêng mắt, lông mày trong, lông mày ngoài, độ cong khóe miệng)
EXPR = {
    "neutral":    (0.55, 0.0, -3.6, -3.9, 0.0),
    "angry":      (0.40, -0.4, -2.4, -4.4, -0.8),
    "determined": (0.45, 0.0, -3.4, -3.5, -0.2),
    "sad":        (0.50, 0.6, -4.6, -3.6, -1.0),
    "shout":      (0.90, 0.0, -4.8, -4.9, 0.0),
    "smile":      (0.20, -0.2, -3.9, -4.1, 1.2),
    "fear":       (1.00, 0.0, -5.0, -5.1, -0.4),
}
VISEMES = ("X", "A", "E", "I", "O", "U", "F")


def _kit(kit):
    """Quân phục của Tiễn: áo xám, mũ vải xám, viền đồng xỉn, không khiên."""
    k = dict(kit)
    k["mau_ao"] = "#4D5656"
    k["mau_vien"] = "#8D8D7A"
    k["mu"] = "headwrap"
    k["khien"] = "none"
    return k


def _ground(ctx, cx, rx):
    """Bóng đổ dưới chân; nguồn sáng từ bên trái nên bóng lệch sang phải."""
    ctx.save()
    ctx.translate(cx, 0)
    ctx.scale(rx, 8)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.30)
    ctx.fill()


def _ell(ctx, cx, cy, rx, ry, rgb, a=1.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)
    ctx.fill()


def _face(ctx, expr, mouth):
    """Vẽ mặt trong hệ tọa độ gốc = tâm đầu, đơn vị px (bán kính đầu ~9,5).
    Nhân vật quay mặt sang phải."""
    op, tilt, bin_, bout, corner = EXPR.get(expr, EXPR["neutral"])
    # --- mắt hẹp (mắt nhìn nghiêng, mí dày)
    midc = -1.2 + tilt * 0.5
    top = midc - (0.35 + 1.1 * op)
    bot = midc + (0.25 + 0.6 * op)
    ctx.move_to(2.2, -1.2)
    ctx.curve_to(3.0, top, 5.4, top + tilt * 0.6, 6.6, -1.2 + tilt)
    ctx.curve_to(5.4, bot + tilt * 0.6, 3.0, bot, 2.2, -1.2)
    ctx.set_source_rgb(*INK)
    ctx.fill()
    # mí trên (nếp mắt)
    ctx.move_to(2.0, -1.9)
    ctx.curve_to(3.2, top - 0.6, 5.4, top - 0.4, 6.9, -1.9 + tilt)
    ctx.set_line_width(0.5)
    ctx.set_source_rgb(*INK)
    ctx.stroke()
    # --- lông mày
    ctx.move_to(1.4, bin_)
    ctx.line_to(7.2, bout)
    ctx.set_line_width(1.1)
    ctx.set_line_cap(1)
    ctx.set_source_rgb(*INK)
    ctx.stroke()
    # --- sống mũi
    ctx.move_to(8.0, -0.8)
    ctx.line_to(9.0, 2.0)
    ctx.line_to(7.9, 2.6)
    ctx.set_line_width(0.7)
    ctx.stroke()
    # --- miệng (theo khẩu hình; biểu cảm điều khiển khi ngậm)
    my = 4.6
    if mouth == "A":
        _ell(ctx, 5.8, my, 1.5, 2.1, INK)
        _ell(ctx, 5.8, my + 0.9, 0.9, 0.5, (0.62, 0.28, 0.27))
    elif mouth == "E":
        _ell(ctx, 5.8, my, 2.1, 1.1, INK)
    elif mouth == "I":
        _ell(ctx, 5.8, my, 2.6, 0.55, INK)
        _ell(ctx, 3.4, my - 0.4, 0.4, 0.4, INK)
        _ell(ctx, 8.1, my - 0.4, 0.4, 0.4, INK)
    elif mouth == "O":
        _ell(ctx, 5.6, my, 1.3, 1.5, INK)
    elif mouth == "U":
        _ell(ctx, 6.1, my, 1.4, 1.2, LIP)
        _ell(ctx, 6.1, my, 0.85, 0.7, INK)
    elif mouth == "F":
        _ell(ctx, 5.4, my - 0.7, 2.1, 0.5, TEETH)
        ctx.set_source_rgb(*INK)
        ctx.rectangle(3.3, my - 1.1, 4.2, 0.25)
        ctx.set_line_width(0.3)
        ctx.stroke()
        _ell(ctx, 5.4, my + 0.7, 2.0, 0.65, LIP)
    else:  # X: ngậm (m, b, p) hoặc khép miệng theo biểu cảm
        if expr == "shout":
            _ell(ctx, 5.6, my, 1.6, 2.4, INK)
        else:
            ctx.move_to(3.4, my + 0.2)
            ctx.curve_to(5.0, my + 0.5, 6.4, my + 0.5, 7.3, my - corner * 0.8)
            ctx.set_line_width(0.8)
            ctx.set_line_cap(1)
            ctx.set_source_rgb(*INK)
            ctx.stroke()


def _shade_disc(ctx, cx, cy, r, dx=0.5, a=0.22):
    """Bóng đổ bên phải (ánh sáng từ trái) trong một đĩa tròn."""
    ctx.save()
    ctx.arc(cx, cy, r, 0, TAU)
    ctx.clip()
    ctx.arc(cx + dx * r, cy - 0.1 * r, r * 1.1, 0, TAU)
    ctx.set_source_rgba(0.15, 0.08, 0.04, a)
    ctx.fill()
    ctx.restore()


def _head_full(ctx, hx, hy, expr, mouth):
    """Lớp mặt phủ lên đầu đã vẽ bởi rig (đặt trong hệ tọa độ nhân vật)."""
    ctx.save()
    ctx.translate(hx, hy)
    _face(ctx, expr, mouth)
    ctx.restore()


def _draw_full(ctx, kit, anim, ph, expr, mouth):
    k = _kit(kit)
    mounted = anim in ("idle", "walk", "run", "attack")
    if mounted:
        run = anim in ("run", "attack")
        bob_h = (6 if run else 2) * abs(math.sin(TAU * ph))
        _ground(ctx, 0, 100)
        draw_horse(ctx, k, anim, ph, rider_unit="sword_shield")
        # người cưỡi: gốc = (-4, -70 - bob_h), hông (0,-28)
        rider_anim = "attack" if anim == "attack" else "idle"
        p = pose(rider_anim, ph, "slash")
        lean = p["lean"]
        hip = (0, -28)
        sh = _pt(hip, 180 + lean, 30)
        head = _pt(sh, 180 + lean, 12)
        ctx.save()
        ctx.translate(-4, -70 - bob_h)
        _head_full(ctx, head[0], head[1], expr, mouth)
        ctx.restore()
    else:
        p = pose(anim, ph, "slash")
        _ground(ctx, 10, 40)
        draw_human(ctx, k, "sword_shield", anim, ph, 1.0)
        lean = p["lean"]
        hip = (0, -50 - p["bob"])
        sh = _pt(hip, 180 + lean, 30)
        head = _pt(sh, 180 + lean, 12)
        ctx.save()
        if p["rot"]:
            ctx.translate(-10, 0)
            ctx.rotate(math.radians(p["rot"]))
        _head_full(ctx, head[0], head[1], expr, mouth)
        ctx.restore()


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.close_path()


def _draw_bust(ctx, kit, ph, expr, mouth):
    """Cận cảnh nửa người: gốc giữa ngực, đầu cao ~60 đơn vị."""
    k = _kit(kit)
    robe = ROBE
    trim = hex2rgb(k.get("mau_vien", "#8D8D7A"))
    skin = hex2rgb(k.get("mau_da", "#C68E5A"))
    cloth_hi = shade(robe, 1.12)
    by = 1.2 * math.sin(TAU * ph)          # nhịp thở nhẹ
    ctx.save()
    ctx.translate(0, by)
    # cổ
    _poly(ctx, [(-11, -48), (11, -48), (11, -30), (-11, -30)], skin, lw=1.5)
    # thân áo
    torso = [(-60, 50), (-56, -24), (-32, -37), (0, -33), (32, -37), (56, -24), (60, 50)]
    _poly(ctx, torso, robe, lw=2.5)
    # bóng đổ phải trên thân áo (clip theo hình áo)
    ctx.save()
    _path(ctx, torso)
    ctx.clip()
    _path(ctx, [(20, -40), (64, -20), (64, 52), (20, 52)])
    ctx.set_source_rgba(0.1, 0.1, 0.1, 0.22)
    ctx.fill()
    ctx.restore()
    # cổ áo chữ V viền đồng xỉn
    _seg(ctx, (-16, -36), (2, -12), 4, trim, outline=False)
    _seg(ctx, (16, -36), (2, -12), 4, trim, outline=False)
    # tai
    _circle(ctx, -25, -70, 5, skin, lw=1.5)
    # đầu
    _circle(ctx, 0, -72, 27, skin, lw=2.0)
    # khăn đội đầu: phần trên đầu (cắt ở y = -82)
    ctx.save()
    ctx.arc(0, -72, 28, 0, TAU)
    ctx.clip()
    ctx.rectangle(-40, -112, 80, 30)
    ctx.set_source_rgb(*cloth_hi)
    ctx.fill()
    ctx.restore()
    _seg(ctx, (-27, -83), (-41, -74), 4, cloth_hi)
    _shade_disc(ctx, 0, -72, 27)
    # mặt (phóng to 2,8 lần)
    ctx.save()
    ctx.translate(0, -72)
    ctx.scale(2.8, 2.8)
    _face(ctx, expr, mouth)
    ctx.restore()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tại điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
       view="bust": cận cảnh nửa người cho cảnh thoại, gốc ở giữa ngực, đầu cao ~60 đơn vị.
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth: X | A | E | I | O | U | F"""
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VISEMES:
        mouth = "X"
    ph = float(ph) % 1.0
    ctx.save()
    if view == "bust":
        _draw_bust(ctx, kit, ph, expr, mouth)
    else:
        if anim not in ("idle", "walk", "run", "attack", "die", "dead"):
            anim = "idle"
        _draw_full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
