# -*- coding: utf-8 -*-
"""V06 - Nỏ thần tý (nỏ đạp của quân Tống, thế kỷ 11) vẽ bằng cairo theo phong cách cắt giấy.

Gốc (0, 0) = chỗ tay cầm báng nỏ. Hướng sang phải = hướng bắn. 100 đơn vị = 1,8 m.
Chỉ dùng math và cairo (qua engine.rig). Không đọc file, không mạng, không random toàn cục.
Ánh sáng: nguồn chính từ phía trên-trái; bóng đổ nhẹ xuống phải-dưới."""
import math
from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE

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
WOOD_LIGHT = mix(WOOD, (1.0, 0.95, 0.85), 0.25)
WOOD_DARK = shade(WOOD, 0.62)
IRON = (0.42, 0.40, 0.38)
STRING = (0.90, 0.88, 0.80)
BOLT_IRON = (0.62, 0.62, 0.66)
BOW_Y = -4.0          # trục đứng của cung trên báng
NOCK_REST_X = 27.0    # vị trí dây khi thả lỏng
NOCK_COCK_DX = 15.0   # dây bị kéo lùi thêm khi lên cò


def _rgb(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _limb_path(ctx, tip_y):
    """Đường cong một nhánh cung, từ trục cung (32, BOW_Y) tới đầu cung (27, tip_y)."""
    dy = tip_y - BOW_Y
    ctx.move_to(32, BOW_Y)
    ctx.curve_to(40, BOW_Y + dy * 0.35, 39, BOW_Y + dy * 0.80, 27, tip_y)


def _limb(ctx, tip_y, rgb, mono=None):
    """Vẽ một nhánh cung: viền nâu sẫm + gỗ + vệt sáng phía trên (ánh sáng từ trên-trái)."""
    ctx.set_line_cap(1)
    if mono is not None:
        _limb_path(ctx, tip_y)
        ctx.set_line_width(5.5); _rgb(ctx, mono); ctx.stroke()
        return
    _limb_path(ctx, tip_y)
    ctx.set_line_width(7.5); _rgb(ctx, OUTLINE); ctx.stroke()
    _limb_path(ctx, tip_y)
    ctx.set_line_width(4.5); _rgb(ctx, rgb); ctx.stroke()
    ctx.save()
    ctx.translate(0, -1.1)
    _limb_path(ctx, tip_y)
    ctx.set_line_width(1.3); _rgb(ctx, WOOD_LIGHT, 0.85); ctx.stroke()
    ctx.restore()


def _load_state(anim, ph, state):
    """Trả về (độ kéo dây 0..1, có mũi tên trên máng, mũi tên đang bay bao xa, dây đứt/hỏng)."""
    broken = state == "broken"
    if broken:
        return 0.0, False, 0.0, True
    if anim == "reload":
        return min(1.0, ph / 0.7), ph > 0.8, 0.0, False
    if anim == "fire":
        snapped = ph >= 0.5
        pull = 0.0 if snapped else 1.0
        fly = (ph - 0.5) / 0.5 * 75.0 if snapped else 0.0
        flying = snapped and ph < 0.95
        return pull, (not snapped), (fly if flying else 0.0), False
    # idle / aim / mặc định: nỏ đã lên cò, sẵn sàng bắn
    return 1.0, True, 0.0, False


def _parts(ctx, anim, ph, state, kit, mono=None):
    """Vẽ toàn bộ nỏ. Nếu mono != None thì vẽ một màu phẳng (dùng cho bóng đổ)."""
    bronze = hex2rgb(kit.get("mau_vien", "#C8A02A")) if mono is None else mono
    cord_col = hex2rgb(kit.get("mau_co", "#B71C1C")) if mono is None else mono
    iron = IRON if mono is None else mono
    pull, loaded, fly, broken = _load_state(anim, ph, state)
    up_tip = BOW_Y - (14.0 if broken else 25.0) - 4.0 + 4.0 * 0  # đầu cung trên
    up_tip = -18.0 if broken else -29.0
    down_tip = 21.0
    nock_x = NOCK_REST_X - NOCK_COCK_DX * pull
    nock_y = BOW_Y + (6.0 if broken else 0.0)

    def P(pts, rgb, lw=1.6, outline=True):
        if mono is None:
            _poly(ctx, pts, rgb, outline=outline, lw=lw)
        else:
            _poly(ctx, pts, mono, outline=False)

    def S(p, q, w, rgb, outline=True):
        if mono is None:
            _seg(ctx, p, q, w, rgb, outline=outline)
        else:
            _seg(ctx, p, q, w, mono, outline=False)

    def C(x, y, r, rgb, outline=True):
        if mono is None:
            _circle(ctx, x, y, r, rgb, outline=outline)
        else:
            _circle(ctx, x, y, r, mono, outline=False)

    def L(pts, w, rgb):
        ctx.set_line_cap(1); ctx.set_line_join(1)
        ctx.move_to(*pts[0])
        for p in pts[1:]:
            ctx.line_to(*p)
        ctx.set_line_width(w)
        _rgb(ctx, rgb if mono is None else mono)
        ctx.stroke()

    # --- cung (nhánh trên và dưới), sau báng
    _limb(ctx, up_tip, WOOD, mono)
    _limb(ctx, down_tip, WOOD, mono)
    if broken:
        # mảnh cung vỡ văng ra phía trên-phải
        P([(33, -22), (39, -31), (37, -20)], WOOD, lw=1.2)

    # --- báng nỏ
    P([(-16, -7), (32, -6), (40, -4), (36, 2), (20, 6), (-12, 7), (-16, 1)], WOOD)
    if mono is None:
        # vệt sáng trên (nguồn sáng trên-trái)
        P([(-15, -6.5), (32, -5.5), (38, -4), (-15, -3.5)], WOOD_LIGHT, outline=False)
        # vùng bóng dưới báng
        P([(-12, 4.5), (20, 5), (35, 1.5), (36, 2), (20, 6), (-12, 7)], WOOD_DARK, outline=False)
        # đường rãnh tên
        S((-12, -5), (38, -4.5), 1.0, WOOD_DARK, outline=False)
        # đầu báng
        P([(-16, -7), (-12, -7), (-12, 7), (-16, 1)], shade(WOOD, 0.55), lw=1.2)
        # tua đỏ (màu cờ) treo ở đuôi báng
        S((-14, 2), (-16, 12), 3, cord_col)
        C(-16, 13, 2.5, cord_col)
        # chốt đồng giữa báng
        P([(24, -7), (28, -6.5), (28, 6), (24, 6)], bronze, lw=1.0)
    else:
        P([(-16, -7), (32, -6), (40, -4), (36, 2), (20, 6), (-12, 7), (-16, 1)], WOOD)

    # --- bệ cung (núm đồng)
    C(32, BOW_Y, 3.5, bronze)

    # --- dây cung
    if broken:
        L([(27, up_tip), (nock_x, nock_y + 3), (27, down_tip)], 1.4, STRING)
    else:
        L([(27, up_tip), (nock_x, nock_y), (27, down_tip)], 1.4, STRING)

    # --- mũi tên (nằm trên máng khi đã lên dây, hoặc đang bay)
    if loaded or fly > 0:
        bx = nock_x + fly
        tail = bx - 4
        tip = bx + 18
        L([(tail, -4), (tip - 6, -4)], 2.4, (0.55, 0.38, 0.20))
        P([(tip - 7, -6.8), (tip, -4), (tip - 7, -1.2)], BOLT_IRON, lw=1.0)
        if mono is None:
            P([(tail, -4), (tail - 3, -7.5), (tail + 2.5, -4)], (0.85, 0.82, 0.70), lw=0.9)

    # --- tay cầm, cò, vòng đạp
    P([(-4, 6), (4, 6), (3, 18), (-3, 18)], shade(WOOD, 0.85))
    S((1, 6), (3, 12), 1.5, iron)
    S((2, 7), (4, 11), 1.2, iron, outline=False)
    # bàn đạp (vòng sắt phía trước báng để chân đạp lên dây)
    S((16, 7), (16, 17), 2.5, iron)
    S((16, 17), (26, 17), 2.5, iron)
    S((26, 17), (26, 7), 2.5, iron)


def _flames(ctx, ph):
    """Lửa bùng trên báng và cung khi bị cháy (vẽ không viền, nhấp nháy theo ph)."""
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

    # bóng đổ nhẹ, lệch về phải-dưới so với nguồn sáng trên-trái
    ctx.save()
    ctx.translate(4, 6)
    ctx.push_group()
    _parts(ctx, anim, ph, state, kit, mono=(0.08, 0.05, 0.03))
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(0.20)
    ctx.restore()

    # thân nỏ chính
    _parts(ctx, anim, ph, state, kit)

    if state == "burning":
        _flames(ctx, ph)
    elif state == "broken":
        # vết nứt trên báng
        _seg(ctx, (6, -6), (10, 6), 1.2, WOOD_DARK, outline=False)

    ctx.restore()
