# -*- coding: utf-8 -*-
"""NV073 - Lý Nhân Tông (1075), hoàng đế nhỏ tuổi, long bào vàng.
Cắt giấy 2D bằng cairo. Gốc (0,0) = điểm chạm đất, quay mặt sang phải.
Kit K28 (văn quan, dân Việt) cho viền cổ, đai, yếm trong; màu áo lấy từ META.
Mũ cánh chuồn và họa tiết rồng thêu là chi tiết riêng của nhân vật (không lấy từ kit)."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

META = {"id": "NV073", "ten": "Lý Nhân Tông", "height": 0.8}

TAU = math.tau
ROBE = hex2rgb("#F1C40F")
HAT = (0.12, 0.11, 0.13)
INK = (0.12, 0.08, 0.06)
MOUTH_INK = (0.28, 0.06, 0.06)
TEETH = (0.97, 0.95, 0.9)

# khẩu hình tiếng Việt: (rộng, cao) của miệng mở; (0,0) = ngậm
VISEME = {
    "X": (0.0, 0.0), "A": (4.4, 4.8), "E": (5.6, 2.6), "I": (5.4, 1.2),
    "O": (2.8, 3.4), "U": (2.2, 2.2), "F": (4.2, 1.8),
}
# lực nâng khóe miệng theo biểu cảm (dương = cười)
CORNER = {"neutral": 0.0, "smile": 1.6, "angry": -1.0, "determined": -0.6,
          "sad": -1.8, "shout": 0.0, "fear": -0.8}
# (ngoài, trong) độ lệch của lông mày theo biểu cảm; ngoài = phía tai, trong = phía sống mũi
BROW = {"neutral": (0.0, 0.0), "smile": (-0.8, -0.8), "angry": (-1.5, 1.6),
        "determined": (0.0, 0.9), "sad": (1.0, -1.6), "shout": (-2.6, -2.6),
        "fear": (-2.2, -2.6)}
EYE_H = {"neutral": 1.25, "smile": 0.0, "angry": 0.9, "determined": 1.1,
         "sad": 1.05, "shout": 1.6, "fear": 1.7}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _pose(anim, ph):
    s = math.sin(TAU * ph)
    c = math.cos(TAU * ph)
    p = dict(bob=0.0, amp=0.0, lift=0.0, rot=0.0, drop=0.0,
             armF=(24, -75), armB=(20, -55), hem=0.0)
    if anim == "idle":
        p["bob"] = 0.5 * s
        p["hem"] = 0.6 * s
    elif anim == "walk":
        p["amp"] = 10.0
        p["bob"] = 1.2 * abs(s)
        p["armF"] = (24 + 3 * s, -75)
        p["armB"] = (20 - 3 * s, -55)
    elif anim == "run":
        p["amp"] = 16.0
        p["bob"] = 2.4 * abs(s)
        p["armF"] = (30 + 6 * s, -60)
        p["armB"] = (14 - 6 * s, -50)
    elif anim == "attack":          # giơ tay chỉ hiệu lệnh
        k = min(1.0, ph * 2.0)
        p["armF"] = (120 + 40 * k, -20)
        p["armB"] = (20, -55)
        p["bob"] = 0.8 * math.sin(math.pi * min(1.0, ph))
    elif anim == "die":
        k = min(1.0, ph * 1.2)
        p["rot"] = -95 * k
        p["drop"] = 30 * k
        p["armF"] = (60 + 50 * k, 30)
        p["armB"] = (80, 20)
    elif anim == "dead":
        p["rot"] = -95
        p["drop"] = 30
        p["armF"] = (120, 30)
        p["armB"] = (90, 10)
    return p


def _shadow(ctx):
    ctx.save()
    ctx.translate(-4, 0)
    ctx.scale(1.0, 0.22)
    ctx.arc(0, 0, 38, 0, TAU)
    ctx.restore()
    _c(ctx, (0, 0, 0), 0.28)
    ctx.fill()


def _arm(ctx, sh, up, fore, cloth, trim, skin):
    """Tay áo rộng: cánh tay là đoạn dày màu áo, cổ tay có viền vàng, bàn tay thò ra."""
    e = _pt(sh, up, 22)
    h = _pt(e, up + fore, 18)
    _seg(ctx, sh, e, 11, cloth)
    _seg(ctx, e, h, 12, cloth)
    cuff = _pt(e, up + fore, 13)
    _seg(ctx, (cuff[0] - 4, cuff[1] - 1), (cuff[0] + 4, cuff[1] + 1), 2.2, trim, outline=False)
    hand = _pt(h, up + fore, 3)
    _circle(ctx, hand[0], hand[1], 3.4, skin, lw=1.0)
    return hand


def _shoes(ctx, amp, s, c):
    for base, sg in ((8.0, 1.0), (-8.0, -1.0)):
        x = base + amp * s * sg
        lift = 4.0 * max(0.0, -c * sg)
        _poly(ctx, [(x - 6, -5 - lift), (x + 10, -5 - lift), (x + 11, -1 - lift), (x - 6, -1 - lift)],
              INK, lw=1.2)


def _robe(ctx, bob, inner, trim, belt, cloth, hem):
    top = -72 - bob
    light = cloth
    dark = shade(cloth, 0.8)
    # thân áo long bào
    _poly(ctx, [(-11, top), (11, top), (18, -40), (24 + hem, -2), (-24 + hem, -2), (-18, -40)], light)
    # nửa phải tối (ánh sáng từ trái trên)
    _poly(ctx, [(1, top), (11, top), (18, -40), (24 + hem, -2), (4 + hem, -2), (3, -40)], dark, outline=False)
    # cổ áo trong màu kit và viền vàng
    _poly(ctx, [(-10, top), (1, -58 - bob), (11, top), (8, top - 2), (-8, top - 2)], inner, lw=1.2)
    _seg(ctx, (-10, top), (1, -58 - bob), 1.6, trim, outline=False)
    _seg(ctx, (11, top), (1, -58 - bob), 1.6, trim, outline=False)
    # đai lưng
    _poly(ctx, [(-17, -47), (17, -47), (16, -39), (-16, -39)], belt, lw=1.2)
    _circle(ctx, 0, -43, 2.6, trim, lw=1.0)
    # viền gấu vàng
    _poly(ctx, [(-24 + hem, -6), (24 + hem, -6), (24 + hem, -2), (-24 + hem, -2)], trim, lw=1.0)
    # họa tiết rồng thêu nhỏ (cuộn vàng)
    for (x, y) in ((-5, -62 - bob), (3, -36), (-8, -30)):
        _circle(ctx, x, y, 2.4, trim, outline=False)
    _seg(ctx, (-3, -54 - bob), (6, -50 - bob), 1.2, trim, outline=False)
    _seg(ctx, (-9, -24), (-3, -20), 1.2, trim, outline=False)
    # vai rồng thêu
    _circle(ctx, -9, top + 4, 2.2, trim, outline=False)
    _circle(ctx, 9, top + 4, 2.2, trim, outline=False)


def _hat(ctx, hx, hy, trim):
    # cánh chuồn phía sau (bên trái khi quay mặt sang phải)
    _poly(ctx, [(hx - 10, hy - 12), (hx - 27, hy - 21), (hx - 31, hy - 15), (hx - 21, hy - 7), (hx - 9, hy - 6)],
          HAT, lw=1.6)
    _seg(ctx, (hx - 26, hy - 18), (hx - 14, hy - 9), 1.0, trim, outline=False)
    # thân mũ
    _poly(ctx, [(hx - 12.5, hy - 2), (hx - 11.5, hy - 9), (hx - 6, hy - 15.5), (hx + 2, hy - 17),
                (hx + 8, hy - 13.5), (hx + 12.5, hy - 4), (hx + 12.5, hy - 2)], HAT, lw=1.8)
    _seg(ctx, (hx - 12, hy - 3), (hx + 12, hy - 3.5), 1.6, trim, outline=False)


def _face(ctx, hx, hy, expr, mouth, skin):
    dark = (0.10, 0.07, 0.05)
    _circle(ctx, hx, hy, 12, skin)
    _circle(ctx, hx - 2, hy + 1, 2.4, shade(skin, 0.88), lw=0.9)          # tai
    # má hồng nhẹ của trẻ nhỏ
    ctx.arc(hx + 5, hy + 4.5, 2.6, 0, TAU)
    _c(ctx, (0.93, 0.50, 0.42), 0.30)
    ctx.fill()
    # lông mày
    out, inn = BROW.get(expr, (0.0, 0.0))
    by = hy - 5.5
    for ex in (hx + 4, hx + 9):
        _seg(ctx, (ex - 2.3, by + out), (ex + 2.3, by + inn), 1.4, dark, outline=False)
    # mắt
    ey = hy - 1.0
    for ex in (hx + 4, hx + 9):
        if expr == "smile":
            ctx.arc(ex, ey + 0.8, 1.7, math.pi + 0.35, TAU - 0.35)
            ctx.set_line_width(1.2); _c(ctx, dark); ctx.stroke()
        else:
            eh = EYE_H.get(expr, 1.25)
            ctx.save(); ctx.translate(ex, ey); ctx.scale(1.3, eh)
            ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
            _c(ctx, dark); ctx.fill()
            if eh > 1.0:
                _circle(ctx, ex + 0.4, ey - eh * 0.4, 0.45, (1, 1, 1), outline=False)
    # mũi
    _seg(ctx, (hx + 11.5, hy), (hx + 12.6, hy + 3.6), 1.2, shade(skin, 0.75), outline=False)
    # miệng theo khẩu hình + biểu cảm
    mx, my = hx + 8.0, hy + 7.5
    c = CORNER.get(expr, 0.0)
    w, h = VISEME.get(mouth, (0.0, 0.0))
    if expr == "shout":
        h = max(h, 3.6)
        w = max(w, 3.0)
    if h < 0.5:  # ngậm hoặc bật môi: đường cong khóe miệng
        ctx.move_to(mx - 3.0, my - c * 0.5)
        ctx.curve_to(mx - 1.0, my + 0.6, mx + 1.0, my + 0.6, mx + 3.0, my - c * 0.5)
        ctx.set_line_width(1.2); _c(ctx, dark); ctx.stroke()
    else:
        ctx.save(); ctx.translate(mx, my - c * 0.4); ctx.scale(w / 2, h / 2)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _c(ctx, MOUTH_INK); ctx.fill()
        if mouth == "F":   # răng trên chạm môi dưới
            _poly(ctx, [(mx - w / 2 + 0.6, my - c * 0.4 - h / 2 + 0.2), (mx + w / 2 - 0.6, my - c * 0.4 - h / 2 + 0.2),
                        (mx + w / 2 - 0.6, my - c * 0.4 - h / 2 + 1.4), (mx - w / 2 + 0.6, my - c * 0.4 - h / 2 + 1.4)],
                  TEETH, outline=False)
        elif h > 3.0:      # lưỡi hồng ở đáy miệng
            ctx.save(); ctx.translate(mx, my - c * 0.4 + h * 0.2); ctx.scale(w * 0.3, h * 0.18)
            ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
            _c(ctx, (0.85, 0.42, 0.42)); ctx.fill()


def _head(ctx, hx, hy, expr, mouth, kit, skin, trim):
    # cánh chuồn phía sau đã có trong _hat; vẽ đầu rồi mũ
    _face(ctx, hx, hy, expr, mouth, skin)
    _hat(ctx, hx, hy, trim)


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    bust = view == "bust"
    p = _pose(anim, ph)
    s = math.sin(TAU * ph)
    c = math.cos(TAU * ph)
    cloth = ROBE
    trim = hex2rgb(kit.get("mau_vien", "#FFE082"))
    inner = hex2rgb(kit.get("mau_ao", "#795548"))
    belt = hex2rgb(kit.get("mau_giap", "#795548"))
    skin = hex2rgb(kit.get("mau_da", "#C68E5A"))

    ctx.save()
    if bust:
        # cận cảnh: gốc ở giữa ngực, đầu ~60 đơn vị, cắt dưới thắt lưng
        ctx.scale(2.6, 2.6)
        ctx.translate(0, 62)
        ctx.rectangle(-40, -140, 80, 110)
        ctx.clip()
    else:
        _shadow(ctx)
        ctx.scale(META["height"], META["height"])
        if p["rot"]:
            ctx.translate(0, p["drop"])
            ctx.translate(0, -44)
            ctx.rotate(math.radians(p["rot"]))
            ctx.translate(0, 44)

    bob = p["bob"]
    hip_y = -44 - bob
    sh = (0, -74 - bob)
    head = (0, -92 - bob)

    if not bust:
        _shoes(ctx, p["amp"], s, c)

    # tay xa (sau thân)
    _arm(ctx, (-4, -72 - bob), p["armB"][0], p["armB"][1], shade(cloth, 0.85), trim, skin)
    # thân áo
    _robe(ctx, bob, inner, trim, belt, cloth, p["hem"])
    # đầu, mặt, mũ
    _head(ctx, head[0], head[1], expr, mouth, kit, skin, trim)
    # tay gần (trước thân)
    _arm(ctx, (4, -72 - bob), p["armF"][0], p["armF"][1], cloth, trim, skin)

    ctx.restore()
