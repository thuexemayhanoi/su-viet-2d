# -*- coding: utf-8 -*-
"""V06 - Nỏ thần tý (nỏ đạp của quân Tống, thế kỷ 11) vẽ bằng cairo theo phong cách cắt giấy.

Gốc (0, 0) = chỗ tay cầm báng nỏ. Hướng sang phải = hướng bắn. 100 đơn vị = 1,8 m.
Chỉ dùng math và cairo (qua engine.rig). Không đọc file, không mạng, không random toàn cục.
Ánh sáng: nguồn chính phía trên-trái; mặt tối đổ về phải-dưới; bóng đổ mềm lệch phải-dưới,
kèm bóng tiếp xúc mặt đất dưới báng và vòng đạp."""
import math
from engine.rig import _seg, _poly, _circle, hex2rgb, shade, mix, OUTLINE

TAU = math.tau

META = {
    "id": "V06",
    "ten": "Nỏ thần tý",
    "length_m": 0.9,
    "kind": "prop",
    "engine_type": "crossbow",
    "pham_vi": "Xa",
    "phe": "Tống",
}

WOOD = (0.50, 0.32, 0.17)
WOOD_LIGHT = mix(WOOD, (1.0, 0.95, 0.85), 0.35)
WOOD_DARK = shade(WOOD, 0.60)
IRON = (0.42, 0.40, 0.38)
IRON_HI = (0.74, 0.74, 0.78)
STRING = (0.93, 0.91, 0.84)
STRING_DARK = (0.55, 0.52, 0.46)
BOLT_IRON = (0.62, 0.62, 0.66)
BOW_Y = -4.0
NOCK_REST_X = 27.0
NOCK_COCK_DX = 15.0
SHADOW_RGB = (0.08, 0.05, 0.03)


class _Paint:
    """Bộ vẽ: nếu mono != None thì mọi nét/mảng dùng một màu phẳng, không viền (dùng cho bóng)."""

    def __init__(self, ctx, mono=None):
        self.ctx = ctx
        self.mono = mono

    def col(self, rgb, a=1.0):
        c = self.mono if self.mono is not None else rgb
        self.ctx.set_source_rgba(c[0], c[1], c[2], a)

    def poly(self, pts, rgb, lw=1.6, outline=True):
        if self.mono is not None:
            _poly(self.ctx, pts, self.mono, outline=False)
        else:
            _poly(self.ctx, pts, rgb, outline=outline, lw=lw)

    def seg(self, p, q, w, rgb, outline=True):
        if self.mono is not None:
            _seg(self.ctx, p, q, w, self.mono, outline=False)
        else:
            _seg(self.ctx, p, q, w, rgb, outline=outline)

    def circ(self, x, y, r, rgb, outline=True, lw=1.6):
        if self.mono is not None:
            _circle(self.ctx, x, y, r, self.mono, outline=False)
        else:
            _circle(self.ctx, x, y, r, rgb, outline=outline, lw=lw)

    def line(self, pts, w, rgb, a=1.0):
        c = self.ctx
        c.set_line_cap(1)
        c.set_line_join(1)
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.set_line_width(w)
        self.col(rgb, a)
        c.stroke()


def _limb_path(ctx, tip_y):
    """Đường cong một nhánh cung, từ trục cung (32, BOW_Y) tới đầu cung (27, tip_y)."""
    dy = tip_y - BOW_Y
    ctx.move_to(32, BOW_Y)
    ctx.curve_to(40, BOW_Y + dy * 0.35, 39, BOW_Y + dy * 0.80, 27, tip_y)


def _limb(P, tip_y, rgb):
    """Nhánh cung có khối: viền, mặt tối (dưới-phải), mặt chính, vệt sáng (trên-trái)."""
    ctx = P.ctx
    ctx.set_line_cap(1)
    if P.mono is not None:
        _limb_path(ctx, tip_y)
        ctx.set_line_width(5.5); P.col(rgb); ctx.stroke()
        return
    _limb_path(ctx, tip_y)
    ctx.set_line_width(7.5); P.col(OUTLINE); ctx.stroke()
    _limb_path(ctx, tip_y)
    ctx.set_line_width(4.6); P.col(shade(rgb, 0.60)); ctx.stroke()
    ctx.save(); ctx.translate(0, -1.2)
    _limb_path(ctx, tip_y)
    ctx.set_line_width(3.0); P.col(rgb); ctx.stroke()
    ctx.restore()
    ctx.save(); ctx.translate(0, -2.3)
    _limb_path(ctx, tip_y)
    ctx.set_line_width(1.0); P.col(WOOD_LIGHT, 0.95); ctx.stroke()
    ctx.restore()


def _load_state(anim, ph, state):
    """Trả về (độ kéo dây 0..1, có mũi tên trên máng, quãng bay, dây đứt)."""
    if state == "broken":
        return 0.0, False, 0.0, True
    if anim == "reload":
        # đạp dây: dây bị kéo dần xuống cò, mũi tên được đặt lên máng ở cuối
        return min(1.0, ph / 0.7), ph > 0.8, 0.0, False
    if anim == "fire":
        snapped = ph >= 0.5
        pull = 0.0 if snapped else 1.0
        fly = (ph - 0.5) / 0.5 * 75.0 if snapped else 0.0
        flying = snapped and ph < 0.95
        return pull, (not snapped), (fly if flying else 0.0), False
    return 1.0, True, 0.0, False


def _stock(P, bronze, cord_col):
    """Báng gỗ: mặt sáng trên, mặt tối dưới, vân gỗ, đầu báng, chốt đồng, tua đỏ."""
    body = [(-16, -7), (32, -6), (40, -4), (36, 2), (20, 6), (-12, 7), (-16, 1)]
    P.poly(body, WOOD)
    if P.mono is None:
        # mặt sáng trên và vệt sáng cạnh trên (nguồn trên-trái)
        P.poly([(-15, -6.5), (32, -5.6), (38, -4.2), (-15, -3.6)], WOOD_LIGHT, outline=False)
        P.seg((-14, -6.1), (34, -5.2), 0.7, (1.0, 0.96, 0.88), outline=False)
        # mặt tối dưới (đổ về phải-dưới)
        P.poly([(-12, 4.2), (20, 4.8), (35, 1.2), (36, 2), (20, 6), (-12, 7)], WOOD_DARK, outline=False)
        # vân gỗ theo chiều dài báng
        P.seg((-10, -2.6), (30, -2.1), 0.6, WOOD_DARK, outline=False)
        P.seg((-8, 2.0), (22, 2.6), 0.5, WOOD_DARK, outline=False)
        P.seg((2, -4.5), (18, -4.2), 0.4, mix(WOOD, (0.2, 0.1, 0.05), 0.4), outline=False)
        # đầu báng và chốt đồng có điểm sáng
        P.poly([(-16, -7), (-12, -7), (-12, 7), (-16, 1)], shade(WOOD, 0.55), lw=1.2)
        P.poly([(24, -7), (28, -6.5), (28, 6), (24, 6)], bronze, lw=1.0)
        P.seg((25, -5.5), (25, 5), 0.7, mix(bronze, (1, 1, 1), 0.55), outline=False)
        P.seg((-14, 2), (-16, 12), 3, cord_col)
        P.circ(-16, 13, 2.5, cord_col)
    else:
        P.poly([(-16, -7), (-12, -7), (-12, 7), (-16, 1)], P.mono)
        P.poly([(24, -7), (28, -6.5), (28, 6), (24, 6)], P.mono)
        P.seg((-14, 2), (-16, 12), 3, P.mono)
        P.circ(-16, 13, 2.5, P.mono)


def _bolt(P, nock_x, fly, loaded):
    """Mũi tên trên máng (hoặc đang bay): thân gỗ, đầu sắt có điểm sáng, lông đuôi."""
    if not (loaded or fly > 0):
        return
    bx = nock_x + fly
    tail, tip = bx - 4, bx + 18
    P.line([(tail, -4), (tip - 6, -4)], 2.6, (0.55, 0.38, 0.20))
    P.poly([(tip - 7, -6.8), (tip, -4), (tip - 7, -1.2)], BOLT_IRON, lw=1.0)
    if P.mono is None:
        P.poly([(tip - 6, -5.6), (tip - 1, -4), (tip - 6, -4.6)], IRON_HI, outline=False)
        P.poly([(tail, -4), (tail - 3, -7.5), (tail + 2.5, -4)], (0.88, 0.85, 0.74), lw=0.9)
        P.poly([(tail, -4), (tail - 3, -0.5), (tail + 2.5, -4)], (0.88, 0.85, 0.74), lw=0.9)


def _streak(ctx, nock_x, fly):
    """Vệt chuyển động phía sau mũi tên đang bay: ba nét mờ dần."""
    if fly <= 0:
        return
    bx = nock_x + fly
    for i in range(3):
        x1 = bx - 12 - i * 12
        ctx.set_line_cap(1)
        ctx.set_line_width(1.2 - 0.3 * i)
        ctx.set_source_rgba(0.95, 0.93, 0.85, 0.45 - 0.13 * i)
        ctx.move_to(x1 - 8, -4 + 0.4 * i); ctx.line_to(x1, -4 + 0.4 * i)
        ctx.stroke()


def _parts(ctx, anim, ph, state, kit, mono=None):
    """Vẽ toàn bộ nỏ. mono != None: vẽ một màu phẳng để làm bóng đổ."""
    P = _Paint(ctx, mono)
    bronze = hex2rgb(kit.get("mau_vien", "#C8A02A"))
    cord_col = hex2rgb(kit.get("mau_co", "#B71C1C"))
    pull, loaded, fly, broken = _load_state(anim, ph, state)
    up_tip = -18.0 if broken else -29.0
    down_tip = 21.0
    nock_x = NOCK_REST_X - NOCK_COCK_DX * pull
    nock_y = BOW_Y + (6.0 if broken else 0.0)

    # cung (sau báng)
    _limb(P, up_tip, WOOD)
    _limb(P, down_tip, WOOD)
    if broken:
        P.poly([(33, -22), (39, -31), (37, -20)], WOOD, lw=1.2)

    # báng
    _stock(P, bronze, cord_col)

    # bóng tối khớp cung vào báng (ambient occlusion)
    if mono is None:
        P.poly([(26, -8), (36, -8), (34, -3), (26, -3)], shade(WOOD, 0.45), outline=False)

    # bệ cung: núm đồng có điểm sáng
    P.circ(32, BOW_Y, 3.6, bronze)
    if mono is None:
        P.circ(31.0, BOW_Y - 1.3, 1.1, mix(bronze, (1, 1, 1), 0.6), outline=False)

    # dây cung: viền tối dày + dây sáng + vệt sáng
    sag = 3 if broken else 0
    pts = [(27, up_tip), (nock_x, nock_y + sag), (27, down_tip)]
    if mono is None:
        P.line([(x, y + 0.9) for x, y in pts], 2.6, STRING_DARK, a=0.55)
    P.line(pts, 2.0, STRING)
    if mono is None:
        P.line([(x - 0.4, y) for x, y in pts], 0.6, (1.0, 1.0, 0.96))

    _bolt(P, nock_x, fly, loaded)

    # cò và tay cầm
    P.poly([(-4, 6), (4, 6), (3, 18), (-3, 18)], shade(WOOD, 0.85))
    P.seg((1, 6), (3, 12), 1.5, IRON)
    if mono is None:
        P.seg((1.6, 6.6), (2.6, 10.5), 0.6, IRON_HI, outline=False)

    # vòng đạp (bàn đạp sắt phía trước báng)
    P.seg((16, 7), (16, 17), 2.5, IRON)
    P.seg((16, 17), (26, 17), 2.5, IRON)
    P.seg((26, 17), (26, 7), 2.5, IRON)
    if mono is None:
        P.seg((16.5, 15.5), (25, 15.5), 0.7, IRON_HI, outline=False)


def _ground_shadow(ctx, anim, ph, state):
    """Bóng tiếp xúc mặt đất: ellipse mỏng dưới báng và vòng đạp, nhạt dần về phía trước."""
    _, _, fly, _ = _load_state(anim, ph, state)
    alpha = 0.34 - min(0.2, fly / 400.0)
    for cx, rx, a in ((4.0, 22.0, alpha), (22.0, 12.0, alpha * 0.8)):
        ctx.save()
        ctx.translate(cx, 19.0)
        ctx.scale(1.0, 0.16)
        ctx.arc(0, 0, rx, 0, TAU)
        ctx.restore()
        ctx.set_source_rgba(SHADOW_RGB[0], SHADOW_RGB[1], SHADOW_RGB[2], a)
        ctx.fill()


def _flames(ctx, ph):
    """Lửa bùng trên báng và cung khi bị cháy (không viền, nhấp nháy theo ph)."""
    for i in range(8):
        x = -10 + i * 6.0
        k = 0.5 + 0.5 * math.sin(TAU * ph * 2 + i * 1.7)
        h = 8 + 9 * k
        _circle(ctx, x, -8 - h * 0.5, 3.8 + 2.5 * k, (1.0, 0.45 + 0.2 * (i % 2), 0.08), outline=False)
        _circle(ctx, x, -6 - h * 0.4, 2.2 + 1.4 * k, (1.0, 0.92, 0.45), outline=False)
    for i, ty in enumerate((-22, -14)):
        k = 0.5 + 0.5 * math.sin(TAU * ph * 2 + i * 2.3 + 1.0)
        _circle(ctx, 34, ty, 3.0 + 2.5 * k, (1.0, 0.5, 0.1), outline=False)
        _circle(ctx, 34, ty + 1, 1.6 + 1.0 * k, (1.0, 0.9, 0.4), outline=False)


def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """Vẽ nỏ thần tý. Gốc = chỗ cầm tay; hướng bắn sang phải; 100 đơn vị = 1,8 m.

    anim: idle | aim | reload (đạp dây lên cò) | fire (nhả dây, tên bay).
    state: normal | burning | broken.
    """
    kit = kit or {}
    ph = ph % 1.0
    ctx.save()

    # bóng tiếp xúc mặt đất (đặt dưới cùng)
    _ground_shadow(ctx, anim, ph, state)

    # bóng đổ: hai lớp mềm, lệch về phải-dưới (nguồn sáng trên-trái)
    for dx, dy, a in ((7, 8, 0.10), (4, 5, 0.16)):
        ctx.save()
        ctx.translate(dx, dy)
        ctx.push_group()
        _parts(ctx, anim, ph, state, kit, mono=SHADOW_RGB)
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)
        ctx.restore()

    # vệt chuyển động khi tên đang bay (dưới thân nỏ)
    _, loaded, fly, broken = _load_state(anim, ph, state)
    if fly > 0:
        _streak(ctx, NOCK_REST_X - NOCK_COCK_DX * 0.0, fly)

    # thân nỏ chính
    _parts(ctx, anim, ph, state, kit)

    if state == "burning":
        _flames(ctx, ph)
    elif state == "broken":
        # vết nứt trên báng
        _seg(ctx, (6, -6), (10, 6), 1.2, WOOD_DARK, outline=False)

    ctx.restore()
