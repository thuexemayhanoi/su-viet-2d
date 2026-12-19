# -*- coding: utf-8 -*-
"""NV160 - Mã Kỳ, tướng hoạn quan nhà Minh (1426). Vẽ bằng cairo, dựa trên engine.rig.
Không chữ Latin trên trang phục; giáp xích đỏ son theo kit K20; màu nhận diện #B03A2E.
Nguồn sáng chung: trên-trái. Mặt tối đổ khối bên phải nhân vật; bóng đổ lệch về phải."""
import math
import cairo
from engine.rig import draw_human, draw_horse, pose, _seg, _poly, _circle, _pt, _helmet, hex2rgb, shade, mix

META = {"id": "NV160", "ten": "Mã Kỳ", "height": 1.0}
MAU = "#B03A2E"
TAU = math.tau
INK = (0.09, 0.06, 0.05)
SCLERA = (0.96, 0.93, 0.86)
FACE_K = 1.55          # phóng to khuôn mặt cho cảnh toàn thân/cưỡi ngựa
LIGHT_A = (-70.0, -90.0)  # điểm sáng (trên-trái)
LIGHT_B = (70.0, 70.0)    # điểm tối (dưới-phải)

# biểu cảm: mở mắt, lông mày (trong, ngoài), độ dày nét mày, độ cong miệng (+ cười, - buồn), mí
EXPR = {
    "neutral":    dict(eye=1.0, brow=(0.0, 0.2), bw=1.8, mc=0.0, lid=0.0),
    "angry":      dict(eye=0.6, brow=(3.2, -1.6), bw=2.8, mc=-1.0, lid=1.4),
    "determined": dict(eye=0.85, brow=(1.6, 0.0), bw=2.4, mc=0.0, lid=0.6),
    "sad":        dict(eye=0.9, brow=(-3.0, 1.2), bw=1.8, mc=-1.6, lid=0.3),
    "shout":      dict(eye=1.6, brow=(-2.0, -2.2), bw=2.0, mc=0.0, lid=-0.3),
    "smile":      dict(eye=0.4, brow=(-0.4, -0.3), bw=1.6, mc=1.6, lid=0.6),
    "fear":       dict(eye=1.9, brow=(-3.4, -3.0), bw=1.6, mc=-0.3, lid=-0.5),
}

# khẩu hình tiếng Việt: (bán kính ngang, bán kính dọc) của miệng mở
VIS = {"A": (2.2, 2.6), "E": (2.9, 1.2), "I": (3.2, 0.7),
       "O": (1.6, 1.9), "U": (1.1, 1.2), "F": (2.0, 0.9)}

# hộp bao quanh nhân vật (đơn vị cục bộ) để giới hạn vùng ánh sáng
BOX_MOUNTED = (-200, -350, 400, 400)
BOX_FOOT = (-150, -270, 300, 300)


def _ink(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _kit(kit):
    """Kit K20 với chỉnh riêng của Mã Kỳ: viền đỏ nhận diện, không khiên (cầm kiếm một tay)."""
    k = dict(kit)
    k.setdefault("mu", "pointed_iron")
    k.setdefault("mau_da", "#D9B38C")
    k.setdefault("mau_co", "#B71C1C")
    k["mau_vien"] = MAU
    k["khien"] = "none"
    k["chu_tren_co"] = kit.get("chu_tren_co", "明")
    return k


def _head_xy(p, seated):
    """Tâm đầu theo đúng công thức của draw_human (cùng hệ tọa độ đã translate)."""
    hip = (0, -28) if seated else (0, -50 - p["bob"])
    sh = _pt(hip, 180 + p["lean"], 30)
    return _pt(sh, 180 + p["lean"], 12)


def _light(ctx, strength):
    """Tối bên phải-dưới theo đường chéo từ trên-trái. Chỉ chạy trong clip của nhân vật."""
    gr = cairo.LinearGradient(LIGHT_A[0], LIGHT_A[1], LIGHT_B[0], LIGHT_B[1])
    gr.add_color_stop_rgba(0.0, 0.0, 0.0, 0.0, 0.0)
    gr.add_color_stop_rgba(0.42, 0.0, 0.0, 0.0, 0.0)
    gr.add_color_stop_rgba(1.0, 0.10, 0.04, 0.04, strength)
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_ATOP)
    ctx.set_source(gr)
    ctx.paint()
    ctx.restore()


def _highlight(ctx, x, y, r):
    """Điểm sáng trên-trái trên mũ/vai, cùng hướng nguồn sáng."""
    _circle(ctx, x - r * 0.35, y - r * 0.4, r * 0.35, (1, 0.97, 0.9), outline=False)


def _figure(ctx, fn, box, strength=0.3):
    """Vẽ nhân vật trong group có clip theo hộp; tô tối trong clip rồi dán một lần.
    Tránh ATOP trên toàn canvas (nguyên nhân chính làm chậm)."""
    ctx.save()
    ctx.rectangle(box[0], box[1], box[2], box[3])
    ctx.clip()
    ctx.push_group()
    fn()
    _light(ctx, strength)
    ctx.pop_group_to_source()
    ctx.paint()
    ctx.restore()


def _face(ctx, cx, cy, k, expr, mouth, skin, blink=False):
    """Khuôn mặt nhìn nghiêng sang phải. Gốc = tâm đầu, bán kính 9,5, phóng to bằng k."""
    e = EXPR.get(expr, EXPR["neutral"])
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(k, k)
    ctx.set_line_cap(1)
    # mặt tối đổ khối bên phải đầu
    ctx.save()
    ctx.arc(0, 0, 9.5, 0, TAU); ctx.clip()
    ctx.rectangle(3.5, -10, 10, 20)
    _ink(ctx, (0.12, 0.05, 0.04), 0.24); ctx.fill()
    ctx.restore()
    _circle(ctx, -1.2, 1.2, 1.8, shade(skin, 0.85), lw=0.8)              # tai
    _seg(ctx, (-3.0, 5.0), (3.5, 7.2), 0.9, shade(skin, 0.6), outline=False)  # hàm gầy
    _seg(ctx, (-5.0, -4.6), (-1.5, -5.6), 0.8, shade(skin, 0.7), outline=False)  # gò má phẳng
    # lông mày: nét đậm, đủ đọc ở cỡ nhỏ
    bi, bo = e["brow"]
    by = -2.3
    _seg(ctx, (1.0, by + bi), (7.4, by + bo), e["bw"], INK, outline=False)
    # mắt: lòng trắng, tròng đen, điểm sáng, mí trên
    ex, ey = 4.4, 0.4
    if blink:
        _seg(ctx, (ex - 2.0, ey + 0.2), (ex + 2.0, ey - 0.1), 1.2, INK, outline=False)
    else:
        eh = e["eye"]
        ctx.save(); ctx.translate(ex, ey); ctx.scale(2.4, max(0.45, eh) * 0.95)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _ink(ctx, SCLERA); ctx.fill()
        ctx.save(); ctx.translate(ex + 0.5, ey + 0.1); ctx.scale(1.2, max(0.4, eh) * 0.95)
        ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        _ink(ctx, INK); ctx.fill()
        _circle(ctx, ex + 1.0, ey - 0.4 * eh, 0.45, (1, 1, 1), outline=False)
        lid = e["lid"]
        _seg(ctx, (ex - 2.6, ey - 0.3 + lid * 0.4), (ex + 2.4, ey - 0.9 - lid * 0.2 - 0.4 * eh), 1.1, INK, outline=False)
    # mũi cao, gầy
    _seg(ctx, (8.0, 0.6), (9.6, 3.2), 1.3, shade(skin, 0.6), outline=False)
    _circle(ctx, 8.6, 3.4, 0.55, INK, outline=False)
    # ria mép mảnh (hoạn quan: không râu rậm)
    _seg(ctx, (5.2, 4.6), (8.4, 4.9), 0.8, INK, outline=False)
    # miệng
    mx, my = 5.0, 6.4
    if mouth in VIS:
        rw, rh = VIS[mouth]
    elif expr == "shout":
        rw, rh = 1.9, 2.4
    elif expr == "fear":
        rw, rh = 1.3, 1.5
    else:
        rw = None
    if rw is None:  # môi khép theo cảm xúc
        c = e["mc"]
        ctx.move_to(mx - 2.6, my - 1.0 * c)
        ctx.curve_to(mx - 0.8, my + 1.1, mx + 0.8, my + 1.1, mx + 2.6, my - 1.0 * c)
        ctx.set_line_width(1.2); _ink(ctx, INK); ctx.stroke()
    else:
        ctx.save(); ctx.translate(mx, my); ctx.scale(rw, rh); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()
        ctx.set_line_width(0.7); _ink(ctx, shade(skin, 0.5)); ctx.stroke_preserve()
        _ink(ctx, INK); ctx.fill()
        if mouth == "F":  # răng trên chạm môi dưới
            _poly(ctx, [(mx - 1.8, my - 1.4), (mx + 1.8, my - 1.4), (mx + 1.8, my - 0.3), (mx - 1.8, my - 0.3)],
                  (0.95, 0.93, 0.88), outline=False)
        elif mouth == "U":  # môi chu: điểm sáng môi dưới
            _circle(ctx, mx + 0.2, my + 0.5, 0.5, mix(skin, (1, 1, 1), 0.3), outline=False)
    ctx.restore()


def _shadow(ctx, rx):
    """Bóng đổ dưới chân, lệch về phải (đối diện nguồn sáng trên-trái)."""
    ctx.save()
    ctx.translate(rx * 0.22, 0)
    ctx.scale(1.0, 0.14)
    ctx.arc(0, 0, rx, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.32)
    ctx.fill()


def _mounted(ctx, k, anim, ph, expr, mouth, blink):
    run = anim in ("run", "attack")
    bob = (6 if run else 2) * abs(math.sin(TAU * ph))
    skin = hex2rgb(k["mau_da"])
    _shadow(ctx, 120)

    def body():
        draw_horse(ctx, k, anim=anim, ph=ph, rider_unit="sword_shield")
        rp = pose("attack" if anim == "attack" else "idle", ph, "slash")
        ctx.save()
        ctx.translate(-4, -70 - bob)  # cùng gốc với draw_horse
        hx, hy = _head_xy(rp, True)
        _face(ctx, hx, hy, FACE_K, expr, mouth, skin, blink)
        ctx.restore()

    _figure(ctx, body, BOX_MOUNTED, strength=0.28)


def _foot(ctx, k, anim, ph, expr, mouth, blink):
    skin = hex2rgb(k["mau_da"])
    _shadow(ctx, 60)

    def body():
        draw_human(ctx, k, "sword_shield", anim, ph, 1.0, cape=True)
        p = pose(anim, ph, "slash")
        ctx.save()
        if p["rot"]:
            ctx.translate(-10, 0); ctx.rotate(math.radians(p["rot"]))
        hx, hy = _head_xy(p, False)
        _face(ctx, hx, hy, FACE_K, expr, mouth, skin, blink)
        ctx.restore()

    _figure(ctx, body, BOX_FOOT, strength=0.28)


def _bust(ctx, k, expr, mouth, ph):
    """Cận cảnh nửa người: gốc giữa ngực, đầu cao khoảng 60 đơn vị (x3)."""
    cl = hex2rgb(k["mau_ao"]); ar = hex2rgb(k["mau_giap"]); tr = hex2rgb(k["mau_vien"])
    sk = hex2rgb(k["mau_da"]); cape = hex2rgb(MAU)
    blink = 0.93 <= ph < 0.97
    ctx.save(); ctx.scale(3.0, 3.0)
    ctx.rectangle(-50, -70, 100, 110); ctx.clip()
    ctx.push_group()
    # áo choàng đỏ phía sau (bên trái, phía ánh sáng)
    _poly(ctx, [(-24, -24), (-14, -27), (-24, 34), (-40, 32)], shade(cape, 0.7))
    # thân áo: nửa sáng trái, nửa tối phải
    _poly(ctx, [(-20, -24), (20, -24), (24, 34), (-24, 34)], cl)
    _poly(ctx, [(0, -24), (20, -24), (24, 34), (0, 34)], shade(cl, 0.78), outline=False)
    # giáp xích ngực, viền cổ đỏ
    _poly(ctx, [(-22, -22), (22, -22), (22, -6), (-22, -6)], ar, lw=1.2)
    _seg(ctx, (-22, -14), (22, -14), 0.8, shade(ar, 0.7), outline=False)
    _seg(ctx, (-20, -24), (20, -24), 1.6, tr)
    # vai giáp
    _circle(ctx, -20, -20, 5.5, ar)
    _circle(ctx, 20, -20, 5.5, shade(ar, 0.85))
    _highlight(ctx, -20, -20, 5.5)
    # cổ và đầu
    _poly(ctx, [(-4, -27), (4, -27), (4, -21), (-4, -21)], shade(sk, 0.9))
    _circle(ctx, 0, -32, 9.5, sk)
    _helmet(ctx, k.get("mu", "pointed_iron"), 0, -32, k)
    _highlight(ctx, 0, -38, 9.0)
    _face(ctx, 0, -32, 1.0, expr, mouth, sk, blink)
    _light(ctx, 0.25)
    ctx.pop_group_to_source()
    ctx.paint()
    ctx.restore()


def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    k = _kit(kit)
    if expr not in EXPR:
        expr = "neutral"
    if mouth not in VIS and mouth != "X":
        mouth = "X"
    blink = anim == "idle" and 0.93 <= ph < 0.97
    if view == "bust":
        _bust(ctx, k, expr, mouth, ph)
    elif anim in ("die", "dead"):
        _foot(ctx, k, anim, ph, expr, mouth, blink)
    else:
        _mounted(ctx, k, anim, ph, expr, mouth, blink)
