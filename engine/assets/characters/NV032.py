# -*- coding: utf-8 -*-
"""NV032 · Tiêu Tư, Thứ sử Giao Châu (Nhà Lương, 542–544).
Quan béo, nhút nhát. Mũ cánh chuồn ngắn, quan phục K29 (văn quan phương Bắc).
Nguồn sáng chính từ trên-trái. Chỉ dùng math và engine.rig (cairo)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE, pose

META = {"id": "NV032", "ten": "Tiêu Tư", "height": 1.0}

TAU = math.tau
INK = (0.12, 0.09, 0.07)
LIP = (0.56, 0.22, 0.20)
MOUTH_IN = (0.20, 0.05, 0.05)
TONGUE = (0.80, 0.36, 0.38)
CAP = (0.09, 0.08, 0.08)
CAP_HI = (0.26, 0.24, 0.24)
TEETH = (0.97, 0.96, 0.92)
SASH_DEFAULT = "#2E4053"
LIGHT = (-0.6, -0.8)  # hướng nguồn sáng (trên-trái)

# Lông mày: (y phía sau, y phía gần mũi, độ dày)
BROW = {
    "neutral": (-5.0, -5.5, 1.0),
    "angry": (-8.0, -3.0, 1.6),
    "determined": (-6.0, -5.0, 1.8),
    "sad": (-4.5, -8.0, 1.0),
    "shout": (-8.5, -8.5, 1.3),
    "smile": (-5.5, -6.0, 1.0),
    "fear": (-6.0, -9.0, 1.0),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _ell_path(ctx, x, y, rx, ry, rot=0.0):
    ctx.new_path()
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()


def _ell(ctx, x, y, rx, ry, rgb, outline=True, lw=2.0, rot=0.0):
    _ell_path(ctx, x, y, rx, ry, rot)
    _c(ctx, rgb)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _c(ctx, OUTLINE)
        ctx.stroke()
    else:
        ctx.fill()


def _lit_ell(ctx, x, y, rx, ry, rgb, lw=2.0, rot=0.0):
    """Khối có ánh sáng: bóng tối bên phải-dưới, vùng sáng lệch trên-trái."""
    _ell(ctx, x, y, rx, ry, shade(rgb, 0.78), lw=lw, rot=rot)
    _ell(ctx, x + LIGHT[0] * rx * 0.22, y + LIGHT[1] * ry * 0.22, rx * 0.78, ry * 0.78,
         rgb, outline=False)


def _shadow(ctx, rx, ry=4.0):
    """Bóng đổ dưới chân: ellipse đen mờ, không viền."""
    ctx.save()
    _c(ctx, (0, 0, 0), 0.35)
    _ell_path(ctx, 0, 1, rx, ry)
    ctx.fill()
    ctx.restore()


def _mouth(ctx, mx, my, shape, expr, k):
    """Khẩu hình: lớn hơn để đọc được; có viền môi và lòng miệng."""
    cv = {"sad": 1.0, "smile": -0.9, "angry": 0.5}.get(expr, 0.0)
    big = 1.25 if expr == "shout" else 1.0
    if shape == "A":          # a, ă, â: mở lớn
        _ell(ctx, mx, my, 3.6 * big, 4.0 * big, LIP, lw=0.9 * k)
        _ell(ctx, mx, my, 2.7 * big, 3.1 * big, MOUTH_IN, outline=False)
        _ell(ctx, mx, my + 1.6 * big, 1.9 * big, 1.1 * big, TONGUE, outline=False)
    elif shape == "E":        # e, ê: nửa mở, ngang
        _ell(ctx, mx, my, 4.4, 2.6 * big, LIP, lw=0.9 * k)
        _ell(ctx, mx, my, 3.4, 1.8 * big, MOUTH_IN, outline=False)
    elif shape == "I":        # i, y: khóe kéo ngang, hở nhẹ
        _seg(ctx, (mx - 4.5, my - 0.5), (mx + 4.5, my + cv * 0.6 - 0.5), 2.2 * k, LIP, outline=False)
        _seg(ctx, (mx - 3.4, my + 0.5), (mx + 3.4, my + 0.5 + cv * 0.6), 1.2 * k, MOUTH_IN, outline=False)
    elif shape == "O":        # o, ô, ơ: tròn
        _ell(ctx, mx, my, 3.4 * big, 3.6 * big, LIP, lw=0.9 * k)
        _ell(ctx, mx, my, 2.5 * big, 2.7 * big, MOUTH_IN, outline=False)
    elif shape == "U":        # u, ư: chu môi
        _ell(ctx, mx + 1.2, my, 2.8, 2.6, LIP, lw=0.9 * k)
        _ell(ctx, mx + 1.2, my, 1.7, 1.5, MOUTH_IN, outline=False)
    elif shape == "F":        # ph, v: răng trên chạm môi dưới
        _poly(ctx, [(mx - 3.6, my - 0.8), (mx + 2.6, my - 0.8), (mx + 2.6, my + 0.9), (mx - 3.6, my + 0.9)],
              TEETH, outline=False)
        _seg(ctx, (mx - 3.6, my + 2.0 + cv * 0.3), (mx + 2.6, my + 2.0), 1.6 * k, LIP, outline=False)
    else:                     # X: m, b, p: môi khép
        _seg(ctx, (mx - 3.6, my), (mx + 3.6, my + cv), 1.6 * k, LIP, outline=False)
        _ell(ctx, mx, my + 1.2, 2.0, 0.9, mix(LIP, (1, 1, 1), 0.18), outline=False)


def _head(ctx, hx, hy, kit, expr, mouth, k):
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    brow_y0, brow_y1, brow_w = BROW.get(expr, BROW["neutral"])

    # tai phía sau
    _lit_ell(ctx, hx - 2.0, hy + 1.0, 3.0, 3.7, skin, lw=1.4 * k)

    # mặt tròn béo, ánh sáng trên-trái
    _lit_ell(ctx, hx, hy, 12.5, 11.5, skin, lw=2.0 * k)
    # cằm đôi
    _lit_ell(ctx, hx - 1.5, hy + 7.2, 9.5, 5.0, skin, lw=1.4 * k)
    _seg(ctx, (hx - 8, hy + 6.5), (hx - 4, hy + 9.2), 0.9 * k, shade(skin, 0.6), outline=False)

    # râu dê: chòm mảnh dính cằm, không tách rời
    _poly(ctx, [(hx + 3.5, hy + 10.5), (hx + 8.0, hy + 9.4), (hx + 6.2, hy + 15.5), (hx + 4.5, hy + 13.0)],
          (0.16, 0.13, 0.10), lw=0.8 * k)

    # mũ cánh chuồn ngắn: cánh sau nhỏ, chỏm tròn, dải vàng
    _poly(ctx, [(hx - 9, hy - 8), (hx - 22, hy - 13), (hx - 20, hy - 7), (hx - 10, hy - 4)], CAP, lw=1.2 * k)
    ctx.new_path()
    ctx.arc(hx, hy - 6, 12.5, math.pi, TAU)
    ctx.close_path()
    _c(ctx, CAP)
    ctx.fill_preserve()
    ctx.set_line_width(2.0 * k)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _seg(ctx, (hx - 9, hy - 9), (hx - 3, hy - 13), 1.6 * k, CAP_HI, outline=False)  # điểm sáng trên chỏm
    _seg(ctx, (hx - 12, hy - 6), (hx + 13, hy - 6), 3.2 * k, CAP, outline=False)
    _seg(ctx, (hx - 11, hy - 7.6), (hx + 12, hy - 7.6), 1.0 * k, trim, outline=False)
    _poly(ctx, [(hx + 5, hy - 10), (hx + 14, hy - 16), (hx + 15, hy - 11), (hx + 6, hy - 6)], CAP, lw=1.1 * k)

    # mắt nhỏ nhút nhát + lông mày
    ex, ey = hx + 5.0, hy - 2.0
    if expr == "smile":
        _seg(ctx, (ex - 2.4, ey + 0.4), (ex + 2.0, ey - 0.8), 1.3 * k, INK, outline=False)
    elif expr in ("angry", "determined"):
        _ell(ctx, ex, ey, 2.0, 0.9, INK, outline=False)
    elif expr == "fear":
        _ell(ctx, ex, ey, 1.8, 2.2, (0.97, 0.95, 0.9), lw=0.8 * k)
        _ell(ctx, ex + 0.3, ey, 1.0, 1.2, INK, outline=False)
    else:
        _ell(ctx, ex, ey, 1.8, 1.4, INK, outline=False)
    _seg(ctx, (hx + 1.8, hy + brow_y0), (hx + 9.0, hy + brow_y1), brow_w * k, (0.10, 0.07, 0.05), outline=False)

    # má ửng và nếp mũi nhỏ
    _ell(ctx, hx + 4.5, hy + 4.0, 2.2, 1.4, mix(skin, (0.9, 0.45, 0.4), 0.35), outline=False)
    _seg(ctx, (hx + 9.5, hy - 1.5), (hx + 11.2, hy + 1.8), 1.0 * k, shade(skin, 0.6), outline=False)
    _seg(ctx, (hx + 10.5, hy + 2.2), (hx + 9.0, hy + 3.0), 1.0 * k, shade(skin, 0.6), outline=False)

    if expr == "fear":
        _ell(ctx, hx + 13.0, hy - 8.5, 1.3, 1.9, (0.62, 0.82, 0.95), lw=0.8 * k)

    _mouth(ctx, hx + 6.5, hy + 5.5, mouth, expr, k)


def _full(ctx, kit, anim, ph, expr, mouth):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    boots = shade(hex2rgb(kit.get("mau_giap", "#4E342E")), 0.45)
    sash = hex2rgb(SASH_DEFAULT)
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    cloth_dk = shade(cloth, 0.6)

    p = pose("attack", ph, "wave") if anim == "attack" else pose(anim, ph)
    wob = 2.5 * math.sin(TAU * ph) if anim in ("walk", "run") else 0.0
    lean = p["lean"] + wob
    bob = p["bob"]

    _shadow(ctx, 40 if p["rot"] else 30, 4.5)
    ctx.save()
    if p["rot"]:
        ctx.translate(-10, 0)
        ctx.rotate(math.radians(p["rot"]))

    hip = (0.0, -52.0 - bob)
    sh = _pt(hip, 180 + lean, 32)
    head = _pt(sh, 180 + lean, 14)
    n = (math.cos(math.radians(lean)), math.sin(math.radians(lean)))

    def leg(lg, col):
        k_ = _pt(hip, lg[0], 24)
        f = _pt(k_, lg[0] - lg[1], 22)
        _seg(ctx, hip, k_, 14, col)
        _seg(ctx, k_, f, 12, col)
        _poly(ctx, [(f[0] - 4, f[1] - 3), (f[0] + 10, f[1] - 2), (f[0] + 10, f[1] + 3), (f[0] - 4, f[1] + 3)],
              boots, lw=1.2)

    def arm(a, col):
        e = _pt(sh, a[0], 16)
        h = _pt(e, a[0] + a[1], 14)
        _seg(ctx, sh, e, 14, col)
        _seg(ctx, e, h, 11, col)
        _circle(ctx, h[0], h[1], 4.0, skin, lw=1.2)
        return h

    # phần xa (khuất ánh sáng)
    arm(p["armB"], cloth_dk)
    leg(p["legB"], shade(cloth, 0.5))

    # vạt áo dài xòe xuống
    robe = [(hip[0] - 20 * n[0], hip[1] - 20 * n[1]), (hip[0] + 20 * n[0], hip[1] + 20 * n[1]),
            (hip[0] + 27 * n[0], hip[1] + 30), (hip[0] - 27 * n[0], hip[1] + 30)]
    _path(ctx, robe)
    _c(ctx, cloth)
    ctx.fill_preserve()
    ctx.set_line_width(2.0)
    _c(ctx, OUTLINE)
    ctx.stroke()
    _seg(ctx, (hip[0] - 27 * n[0], hip[1] + 28), (hip[0] + 27 * n[0], hip[1] + 28), 2.8, trim)

    # thân béo: đường cong bụng (bầu) thay vì khối chữ nhật
    bel = mix(hip, sh, 0.45)
    torso = [(hip[0] - 20 * n[0], hip[1] - 20 * n[1]),
             (hip[0] + 22 * n[0], hip[1] + 22 * n[1]),
             (bel[0] + 24 * n[0], bel[1] + 2 * n[1]),
             (sh[0] + 17 * n[0], sh[1] + 17 * n[1]),
             (sh[0] - 17 * n[0], sh[1] - 17 * n[1]),
             (bel[0] - 22 * n[0], bel[1] + 0 * n[1])]
    _path(ctx, torso)
    _c(ctx, cloth)
    ctx.fill_preserve()
    ctx.set_line_width(2.0)
    _c(ctx, OUTLINE)
    ctx.stroke()
    # ánh sáng trái, bóng phải
    ctx.save()
    _path(ctx, torso)
    ctx.clip()
    _path(ctx, [(bel[0] + 12 * n[0], bel[1] - 40), (bel[0] + 60 * n[0], bel[1] - 40),
                (bel[0] + 60 * n[0], bel[1] + 40), (bel[0] + 12 * n[0], bel[1] + 40)])
    _c(ctx, cloth_dk, 0.85)
    ctx.fill()
    ctx.restore()
    _ell(ctx, bel[0] - 2 * n[0] - 4, bel[1] + 2, 6, 8, mix(cloth, (1, 1, 1), 0.10), outline=False)

    # cổ áo chéo viền vàng + dải lụa
    cc = mix(sh, hip, 0.35)
    _seg(ctx, (sh[0] + 2 * n[0], sh[1] + 1), (cc[0] + 12 * n[0], cc[1] + 12 * n[1]), 2.4, trim)
    _seg(ctx, (sh[0] - 4 * n[0], sh[1] + 1), (cc[0] + 2 * n[0], cc[1] + 14), 1.4, sash, outline=False)
    bl = mix(hip, sh, 0.12)
    _seg(ctx, (bl[0] - 19 * n[0], bl[1] - 1), (bl[0] + 19 * n[0], bl[1] - 1), 4.5, trim)
    _seg(ctx, (bl[0] + 10 * n[0], bl[1] + 2), (bl[0] + 12 * n[0], bl[1] + 20), 3.2, sash)

    _head(ctx, head[0], head[1], kit, expr, mouth, 1.0)

    leg(p["legF"], cloth)
    arm(p["armF"], cloth)
    ctx.restore()


def _bust(ctx, kit, expr, mouth, ph):
    cloth = hex2rgb(kit.get("mau_ao", "#4E342E"))
    trim = hex2rgb(kit.get("mau_vien", "#FFC107"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    s = 2.7
    k = 1.0 / s
    ctx.save()
    ctx.scale(s, s)
    body = [(-15, -16), (15, -16), (27, -11), (31, 6), (32, 22), (-32, 22), (-31, 6), (-27, -11)]
    _path(ctx, body)
    _c(ctx, cloth)
    ctx.fill_preserve()
    ctx.set_line_width(2.0 * k)
    _c(ctx, OUTLINE)
    ctx.stroke()
    ctx.save()
    _path(ctx, body)
    ctx.clip()
    _path(ctx, [(6, -16), (40, -16), (40, 22), (8, 22)])
    _c(ctx, shade(cloth, 0.7), 0.9)
    ctx.fill()
    ctx.restore()
    _seg(ctx, (-9, -15), (0, -4), 2.2 * k, trim)
    _seg(ctx, (9, -15), (0, -4), 2.2 * k, trim)
    _seg(ctx, (-30, 20), (30, 20), 3.0 * k, trim)
    # bóng đổ dưới bụng, tay chắp trong tay áo
    _ell(ctx, 0, 9, 13, 3.0, (0, 0, 0), outline=False)
    _ell(ctx, 0, 5, 12, 7, shade(cloth, 1.1), lw=1.6 * k)
    _lit_ell(ctx, -5, 7, 3.0, 2.4, skin, lw=1.0 * k)
    _lit_ell(ctx, 5, 7, 3.0, 2.4, skin, lw=1.0 * k)
    _head(ctx, 0, -24, kit, expr, mouth, k)
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc ở điểm chạm đất (100 đơn vị = 1,8 m), quay mặt sang phải.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
    anim: idle | walk | run | attack | die | dead; expr: neutral | angry | determined | sad | shout | smile | fear;
    mouth: X | A | E | I | O | U | F."""
    kit = kit or {}
    ph = float(ph) % 1.0
    if expr not in BROW:
        expr = "neutral"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth, ph)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
