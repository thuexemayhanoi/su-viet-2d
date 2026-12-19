# -*- coding: utf-8 -*-
"""NV176 - La Sơn Phu Tử (Nguyễn Thiếp), ẩn sĩ hiến kế thời Tây Sơn (1788).
Cutout 2D bằng cairo. Ông đồ già: tóc bạc búi cao có trâm, râu bạc dài, áo the rộng.
Chỉ dùng engine.rig (pose, hàm tiện ích) và math/cairo; không đọc file, không mạng, không random toàn cục."""
import math
import cairo
from engine.rig import _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV176", "ten": "La Sơn Phu Tử (Nguyễn Thiếp)", "height": 1.0}

TAU = math.tau
HAIR = (0.88, 0.87, 0.85)
BEARD = (0.94, 0.93, 0.90)
INK = (0.14, 0.09, 0.06)
BROW = (0.66, 0.64, 0.62)
SHADE_RGBA = (0.16, 0.08, 0.04)
INNER_ROBE = "#5D6D7E"
SKIN = "#C68E5A"
TROUSER = "#3E2F28"

EXPR = {
    "neutral":    dict(brow=0.0,  lid=0.0,  eye=1.0, mc=0.0),
    "angry":      dict(brow=0.9,  lid=0.35, eye=0.8, mc=-0.8),
    "determined": dict(brow=0.5,  lid=0.15, eye=0.9, mc=0.0),
    "sad":        dict(brow=-0.9, lid=0.05, eye=0.85, mc=-1.0),
    "shout":      dict(brow=0.6,  lid=0.0,  eye=1.2, mc=0.0, big=True),
    "smile":      dict(brow=-0.1, lid=0.25, eye=0.6, mc=1.0),
    "fear":       dict(brow=-1.0, lid=0.0,  eye=1.4, mc=-0.3, big=True),
}

# khẩu hình: (rx, ry, kiểu) – đơn vị đầu (R = 10); tâm miệng nằm dưới bộ ria
VISEME = {
    "X": None,
    "A": (2.4, 2.0, "open"),
    "E": (2.6, 1.3, "open"),
    "I": (3.2, 0.8, "wide"),
    "O": (1.5, 1.8, "round"),
    "U": (1.1, 1.2, "pout"),
    "F": (1.7, 0.9, "teeth"),
}
MOUTH_CX, MOUTH_CY = 6.0, 4.5


def _rgba(rgb, a=1.0):
    return (rgb[0], rgb[1], rgb[2], a)


def _sg(ctx, p, q, w, rgb, a=1.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(w)
    ctx.set_source_rgba(*_rgba(rgb, a))
    ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()


def _oseg(ctx, p, q, w, rgb, lw=0.7):
    """Đoạn có viền nâu: viền nằm ngoài, nét rộng w + 2*lw."""
    _sg(ctx, p, q, w + 2 * lw, OUTLINE)
    _sg(ctx, p, q, w, rgb)


def _path_fill(ctx, pts, rgb, a=1.0, lw=0.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source_rgba(*_rgba(rgb, a))
    if lw > 0:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgba(*_rgba(OUTLINE))
        ctx.stroke()
    else:
        ctx.fill()


def _poly(ctx, pts, rgb, lw=0.7):
    _path_fill(ctx, pts, rgb, 1.0, lw)


def _lit(ctx, pts, base, lw=0.7):
    """Mảng màu gradient: nguồn sáng trên-trái, sáng bên trái, tối bên phải."""
    xs = [p[0] for p in pts]
    g = cairo.LinearGradient(min(xs), 0, max(xs), 0)
    g.add_color_stop_rgba(0.0, *_rgba(shade(base, 1.08)))
    g.add_color_stop_rgba(0.55, *_rgba(base))
    g.add_color_stop_rgba(1.0, *_rgba(shade(base, 0.70)))
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    ctx.set_source_rgba(*_rgba(OUTLINE))
    ctx.stroke()


def _circ(ctx, x, y, r, rgb, lw=0.7, a=1.0):
    ctx.arc(x, y, r, 0, TAU)
    ctx.set_source_rgba(*_rgba(rgb, a))
    if lw > 0:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgba(*_rgba(OUTLINE))
        ctx.stroke()
    else:
        ctx.fill()


def _ell(ctx, x, y, rx, ry, rgb, lw=0.6, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1.0, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(*_rgba(rgb, a))
    if lw > 0:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        ctx.set_source_rgba(*_rgba(OUTLINE, a))
        ctx.stroke()
    else:
        ctx.fill()


def _arc_pts(cx, cy, r, a0, a1, n=14):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def _mouth(ctx, ex, vis, cx=MOUTH_CX, cy=MOUTH_CY):
    spec = VISEME.get(vis)
    if spec is None:  # ngậm: đường môi theo cảm xúc
        mc = ex["mc"]
        ctx.move_to(cx - 2.2, cy - 0.6 * mc)
        ctx.curve_to(cx - 0.8, cy + 0.9 * mc, cx + 0.8, cy + 0.9 * mc, cx + 2.2, cy - 0.6 * mc)
        ctx.set_line_width(0.7)
        ctx.set_source_rgba(*_rgba(INK))
        ctx.stroke()
        if ex.get("big"):
            _ell(ctx, cx, cy + 0.8, 1.3, 1.2, (0.25, 0.08, 0.06), lw=0.4)
        return
    rx, ry, kind = spec
    if kind == "open":
        _ell(ctx, cx, cy, rx, ry, (0.30, 0.10, 0.08), lw=0.6)
        _ell(ctx, cx, cy + ry * 0.45, rx * 0.55, ry * 0.35, (0.80, 0.38, 0.36), lw=0)
    elif kind == "wide":
        _ell(ctx, cx, cy, rx, ry, (0.30, 0.10, 0.08), lw=0.5)
    elif kind == "round":
        _ell(ctx, cx, cy, rx, ry, (0.22, 0.07, 0.05), lw=0.6)
        _ell(ctx, cx, cy + 0.3, rx * 0.5, ry * 0.4, (0.10, 0.04, 0.03), lw=0)
    elif kind == "pout":
        _ell(ctx, cx + 0.6, cy, rx, ry, (0.22, 0.07, 0.05), lw=0.7)
    elif kind == "teeth":
        _poly(ctx, [(cx - 1.7, cy - 0.7), (cx + 1.7, cy - 0.7), (cx + 1.7, cy + 0.2), (cx - 1.7, cy + 0.2)],
              (0.97, 0.96, 0.92), lw=0.4)
        _poly(ctx, [(cx - 1.4, cy + 0.2), (cx + 1.4, cy + 0.2), (cx + 1.4, cy + 1.3), (cx - 1.4, cy + 1.3)],
              (0.80, 0.45, 0.40), lw=0.4)


def _head(ctx, expr, vis, blink):
    """Đầu trong hệ tọa độ đầu: tâm (0,0), bán kính 10, mặt hướng phải (x+)."""
    R = 10.0
    ex = EXPR.get(expr, EXPR["neutral"])
    skin = hex2rgb(SKIN)
    trim = hex2rgb("#FFE082")
    # búi tóc + trâm
    _circ(ctx, -9.0, -8.0, 4.2, HAIR, lw=0.6)
    _sg(ctx, (-10.5, -10.0), (-15.5, -16.0), 0.9, trim)
    # tai
    _circ(ctx, -1.8, 0.8, 2.2, shade(skin, 0.92), lw=0.5)
    # đầu + bóng đổ mặt phải
    _circ(ctx, 0, 0, R, skin, lw=0.7)
    _path_fill(ctx, _arc_pts(0, 0, R - 0.3, -80, 80, 10) + _arc_pts(-3.5, 0, R - 0.3, 80, -80, 10),
               SHADE_RGBA, 0.22)
    # bóng dưới cằm (nguồn sáng trên-trái)
    _path_fill(ctx, _arc_pts(0, 0, R - 0.5, 30, 130, 10) + _arc_pts(0, 0, R - 2.6, 130, 30, 10),
               SHADE_RGBA, 0.14)
    # tóc bạc đỉnh và gáy
    _path_fill(ctx, _arc_pts(0, 0, R + 0.2, 150, 335, 16) + _arc_pts(-1.5, -1.0, 7.5, 335, 150, 16),
               HAIR, lw=0.6)
    _sg(ctx, (4.8, -5.4), (-1.2, -7.6), 0.6, shade(HAIR, 0.8))
    # mắt
    for x in (2.8, 6.2):
        y = -2.5
        if blink:
            _sg(ctx, (x - 1.2, y), (x + 1.2, y), 0.6, INK)
            continue
        _ell(ctx, x, y, 1.5, 1.1 * ex["eye"], (0.98, 0.97, 0.94), lw=0.4)
        _circ(ctx, x + 0.4, y + 0.1 * ex["eye"], 0.8, INK, lw=0)
        _circ(ctx, x + 0.7, y - 0.25, 0.25, (1, 1, 1), lw=0)
        if ex["lid"] > 0:
            lidy = y - 1.2 + 3.2 * ex["lid"]
            _poly(ctx, [(x - 1.8, y - 1.3), (x + 1.8, y - 1.3), (x + 1.8, lidy), (x - 1.8, lidy)], skin, lw=0)
            _sg(ctx, (x - 1.6, lidy), (x + 1.6, lidy), 0.5, INK)
        _sg(ctx, (x - 1.9, y + 1.6), (x - 2.7, y + 1.9), 0.4, INK)
    # lông mày bạc, đuôi trong theo brow
    for x in (2.8, 6.2):
        b = ex["brow"]
        _sg(ctx, (x - 2.2, -4.2 - b * 0.4), (x + 2.0, -4.2 + b), 1.4, BROW)
    # sống mũi, cánh mũi
    _sg(ctx, (5.2, -1.8), (8.8, 0.5), 0.7, shade(skin, 0.80))
    _path_fill(ctx, [(7.6, 1.0), (9.2, 1.5), (8.0, 2.8)], shade(skin, 0.86), lw=0)
    _sg(ctx, (7.0, 0.8), (8.0, 3.4), 0.5, shade(skin, 0.76))
    # ria mép (ngắn, phía trên môi)
    _path_fill(ctx, [(3.8, 2.6), (8.9, 2.4), (8.6, 3.6), (4.0, 3.8)], BEARD, lw=0.5)
    # râu dài: bắt đầu dưới môi, tách hẳn khỏi vùng miệng
    _path_fill(ctx, [(3.0, 6.4), (8.2, 6.4), (8.8, 8.0), (7.0, 13.6),
                     (5.0, 17.2), (3.2, 12.8), (2.0, 8.6)], BEARD, lw=0.6)
    _sg(ctx, (4.8, 8.6), (5.4, 13.2), 0.4, shade(BEARD, 0.78))
    _mouth(ctx, ex, vis)


def _robe_arm(ctx, sh, el, hd, cloth, skin_rgb):
    _oseg(ctx, sh, el, 12, cloth)
    _oseg(ctx, el, hd, 11, cloth)
    _circ(ctx, hd[0], hd[1], 3.2, skin_rgb, lw=0.6)


def _legs(ctx, hip, fB, fF, dead):
    """Quần ống rộng ló dưới gấu áo, vẽ trước áo để bước đi đọc được."""
    if dead:
        return
    tr = hex2rgb(TROUSER)
    top = (hip[0], hip[1] + 30)
    for f in (fB, fF):
        _oseg(ctx, top, f, 11, shade(tr, 0.85))
        _poly(ctx, [(f[0] - 5, f[1] - 2), (f[0] + 8, f[1] - 2), (f[0] + 9, f[1] + 1.5), (f[0] - 5, f[1] + 1.5)],
              (0.14, 0.10, 0.08), lw=0.6)


def _robe_body(ctx, hip, sh, kit, arms):
    cloth = hex2rgb(kit.get("mau_ao", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    inner = hex2rgb(INNER_ROBE)
    skin = hex2rgb(SKIN)
    _ell(ctx, 0, 0, 30, 5, (0, 0, 0), lw=0, a=0.25)
    if arms:
        _robe_arm(ctx, sh, arms[0][1], arms[0][0], shade(cloth, 0.78), shade(skin, 0.9))
    # thân áo the: vai rộng, gấu loe
    robe = [(sh[0] - 11, sh[1] + 1), (sh[0] + 11, sh[1] + 1), (hip[0] + 16, hip[1] + 42), (hip[0] - 16, hip[1] + 42)]
    _lit(ctx, robe, cloth)
    # cổ áo chữ V lót xanh xám
    _lit(ctx, [(sh[0] - 4, sh[1] + 1), (sh[0] + 9, sh[1] + 1), (hip[0] + 4, hip[1] + 22), (hip[0] - 1, hip[1] + 10)],
         inner, lw=0.6)
    _sg(ctx, (sh[0] + 9, sh[1] + 1), (hip[0] + 4, hip[1] + 22), 0.9, trim)
    # thắt lưng
    _sg(ctx, (hip[0] - 14, hip[1] + 8), (hip[0] + 14, hip[1] + 8), 2.6, trim)
    _sg(ctx, (hip[0] - 14, hip[1] + 10), (hip[0] + 14, hip[1] + 10), 0.8, shade(trim, 0.7))
    if len(arms) > 1:
        _robe_arm(ctx, sh, arms[1][1], arms[1][0], cloth, skin)
        h = arms[1][0]
        _poly(ctx, [(h[0] - 1, h[1] - 6), (h[0] + 6, h[1] - 7), (h[0] + 6, h[1] - 1), (h[0] - 1, h[1] - 0.5)],
              (0.94, 0.90, 0.80), lw=0.6)


def _feet(ctx, feet):
    for f in feet:
        _poly(ctx, [(f[0] - 4, f[1] - 2.5), (f[0] + 6, f[1] - 2.5), (f[0] + 7, f[1] + 1.5), (f[0] - 4, f[1] + 1.5)],
              (0.16, 0.12, 0.09), lw=0.6)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc chạm đất, quay mặt phải, 100 đơn vị = 1,8 m.
    anim: idle | walk | run | attack | die | dead ; ph: pha 0..1.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
    expr: neutral | angry | determined | sad | shout | smile | fear
    mouth: X | A | E | I | O | U | F."""
    ph = ph % 1.0
    blink = anim in ("idle", "walk") and 0.90 < ph < 0.95
    if view == "bust":
        _draw_bust(ctx, kit, ph, expr, mouth, blink)
        return
    # tấn công thật: dùng động tác 'slash' của engine; đứng yên dùng 'idle'
    atk = "slash" if anim == "attack" else "idle"
    p = pose(anim if anim in ("idle", "walk", "run", "attack", "die", "dead") else "idle", ph, atk)
    dead = anim in ("die", "dead")
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))
    hip = (0, -50 - p["bob"])
    lean = p["lean"]
    sh = _pt(hip, 180 + lean, 30)
    head = _pt(sh, 180 + lean, 12)
    # chân: từ hông xuống đất (dài ~50 đơn vị)
    lh = (hip[0], hip[1] + 30)
    fB = _pt(lh, p["legB"][0], 50 - (hip[1] + 30) * 0 - 0)
    fF = _pt(lh, p["legF"][0], 50)
    fB = (fB[0], min(fB[1], -1.5)); fF = (fF[0], min(fF[1], -1.5))
    # tay: khuỷu từ vai, bàn tay từ khuỷu (góc tích lũy)
    eB = _pt(sh, p["armB"][0], 14)
    hB = _pt(eB, p["armB"][0] + p["armB"][1], 14)
    eF = _pt(sh, p["armF"][0], 14)
    hF = _pt(eF, p["armF"][0] + p["armF"][1], 14)
    _legs(ctx, hip, fB, fF, dead)
    if not dead:
        _feet(ctx, [fB, fF])
    _robe_body(ctx, hip, sh, kit, [(hB, eB), (hF, eF)])
    ctx.save()
    ctx.translate(head[0], head[1])
    _head(ctx, expr, mouth, blink)
    ctx.restore()
    ctx.restore()


def _draw_bust(ctx, kit, ph, expr, mouth, blink):
    cloth = hex2rgb(kit.get("mau_ao", "#795548"))
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    inner = hex2rgb(INNER_ROBE)
    skin = hex2rgb(SKIN)
    bob = 1.2 * math.sin(TAU * ph)
    # thân: vai tròn, gấu mở ra ngoài khung
    body = [(-44, 60), (-46, 2 + bob), (-36, -16 + bob), (-18, -25 + bob), (18, -25 + bob),
            (36, -16 + bob), (46, 2 + bob), (48, 60)]
    _lit(ctx, body, cloth, lw=1.6)
    # cổ áo V lót xanh xám + viền vàng
    _lit(ctx, [(-14, -25 + bob), (16, -25 + bob), (2, 4 + bob)], inner, lw=1.0)
    _sg(ctx, (16, -25 + bob), (2, 4 + bob), 1.3, trim)
    _sg(ctx, (-44, 30 + bob), (46, 30 + bob), 3.0, trim)
    # cổ + bóng dưới cằm
    _path_fill(ctx, [(-9, -40 + bob), (9, -40 + bob), (10, -20 + bob), (-10, -20 + bob)], skin, lw=1.0)
    _path_fill(ctx, [(-9, -40 + bob), (9, -40 + bob), (9, -34 + bob), (-9, -34 + bob)], SHADE_RGBA, 0.25)
    # tay cử chỉ: vai -> khuỷu -> bàn tay, có khuỷu rõ
    g = math.sin(TAU * ph) * 4
    shoulder = (36, -14 + bob)
    elbow = (46, 12 + g)
    hand = (34, 28 + g)
    _oseg(ctx, shoulder, elbow, 17, cloth, lw=1.0)
    _oseg(ctx, elbow, hand, 15, cloth, lw=1.0)
    _circ(ctx, elbow[0], elbow[1], 4.0, shade(cloth, 0.8), lw=0.8)
    _circ(ctx, hand[0], hand[1] + 1, 6.0, skin, lw=1.0)
    # đầu ~60 đơn vị
    ctx.save()
    ctx.translate(0, -62 + bob)
    ctx.scale(3.0, 3.0)
    _head(ctx, expr, mouth, blink)
    ctx.restore()
