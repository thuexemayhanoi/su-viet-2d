# -*- coding: utf-8 -*-
"""MAP_P17 — bảng tên Côn Lôn quan và khung chuyển tiếp 1075–1076 → Như Nguyệt cho phim P17 (mã tạm).

Preset:
- "con_lon_quan" (P17-S02, 180–240 s): khung núi chậm, tên Côn Lôn quan hiện độc lập; dòng chữ Trương Thủ Tiết (lời dẫn:
  lực lượng nhà Tống được cử ứng cứu gắn với tên này). Lời dẫn nói rõ không dùng bản đồ hiện đại để thế vào vị trí lịch sử
  của Côn Lôn quan, nên nền chỉ là dãy núi gợi không gian, tên ghi "vị trí lịch sử chưa xác định". Không ghi chức vụ
  (lời dẫn không nêu).
- "ung_cuu"      (P17-S02, 270–300 s): như trên, đã hiện sẵn, thêm chữ "ứng cứu Ung Châu" — không mũi tên, không đường đi.
- "chuyen_tiep"  (P17-S11, 3100–3260 s): chữ chiến dịch 1075–1076 kết thúc, quan hệ vẫn căng; tên Khâm, Liêm, Ung lần lượt
  trôi khỏi màn; hình nước hòa vào tiêu đề Như Nguyệt; chân trời sông ước lệ, không bản đồ tác chiến.
P17-S05 trong ASSET_GAP là câu phủ định ("không trình bày sơ đồ công trình") nên không gắn.

Dùng:
  m = engine.assets.load("maps", "MAP_P17")
  m.draw(ctx, W, H, t, preset="con_lon_quan"|"ung_cuu"|"chuyen_tiep", a=1.0, progress=p)
Nguồn: vẽ bằng code trong repo, không dùng ảnh.
"""
import importlib.util
import math
import os
import sys


def _kit():
    name = "_asset_kit_bando_giaycu"
    mod = sys.modules.get(name)
    if mod is None:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_bando_giaycu.py")
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return mod


K = _kit()

META = {"id": "MAP_P17", "ten": "Bảng tên Côn Lôn quan và khung chuyển tiếp Như Nguyệt cho P17 (mã tạm)", "kind": "map",
        "provisional": True, "presets": ["con_lon_quan", "ung_cuu", "chuyen_tiep"],
        "scene_presets": {"P17-S02": "con_lon_quan", "P17-S11": "chuyen_tiep"},
        "scene_windows": {"P17-S02": [[180, 240, "con_lon_quan"], [270, 300, "ung_cuu"]],
                          "P17-S11": [[3100, 3260, "chuyen_tiep"]]}}

_p = K.proj(104.2, 111.2, 20.0, 23.85)
_NAMES = [("Khâm Châu", (0.555, 0.490)), ("Liêm Châu", (0.765, 0.600)), ("Ung Châu", (0.585, 0.260))]


def draw(ctx, W, H, t=0.0, preset="con_lon_quan", a=1.0, progress=1.0):
    fn = _PRESETS.get(preset, _con_lon_quan)
    K.frame(ctx, W, H, a, lambda c, w, h: fn(c, w, h, t, progress))


# ---------------------------------------------------------------- Côn Lôn quan
def _ridges(ctx, W, H, t, k):
    """Ba lớp dãy núi gợi không gian (không phải địa hình một nơi cụ thể)."""
    if k <= 0:
        return
    layers = [(0.58, 0.07, 0.30, (0.62, 0.60, 0.48), 0.55), (0.68, 0.06, 0.55, (0.52, 0.52, 0.38), 0.70),
              (0.80, 0.05, 0.90, (0.44, 0.44, 0.30), 0.85)]
    for i, (y0, amp, ph, col, al) in enumerate(layers):
        ki = max(0.0, min(1.0, k * 3 - i * 0.6))
        if ki <= 0:
            continue
        ctx.new_path()
        ctx.move_to(-10, H + 10)
        n = 48
        for j in range(n + 1):
            u = j / float(n)
            y = y0 - amp * (0.55 * abs(math.sin(u * 7.0 + ph)) + 0.45 * abs(math.sin(u * 15.0 + ph * 2.3)))
            ctx.line_to(u * W, (y + (1 - ki) * 0.05) * H)
        ctx.line_to(W + 10, H + 10)
        ctx.close_path()
        ctx.set_source_rgba(col[0], col[1], col[2], al * ki)
        ctx.fill()
    g = K.cairo.LinearGradient(0, 0.50 * H, 0, 0.75 * H)          # sương mỏng trôi nhẹ
    g.add_color_stop_rgba(0, 0.95, 0.92, 0.82, 0.0)
    g.add_color_stop_rgba(0.5, 0.95, 0.92, 0.82, (0.22 + 0.06 * math.sin(t * 0.3)) * k)
    g.add_color_stop_rgba(1, 0.95, 0.92, 0.82, 0.0)
    ctx.new_path()
    ctx.rectangle(0, 0.50 * H, W, 0.25 * H)
    ctx.set_source(g)
    ctx.fill()


def _foot(ctx, W, H, k):
    """Dải giấy mờ ở đáy để dòng chú thích đọc rõ trên nền tối."""
    if k <= 0:
        return
    g = K.cairo.LinearGradient(0, 0.84 * H, 0, 0.90 * H)
    g.add_color_stop_rgba(0, 0.93, 0.88, 0.76, 0.0)
    g.add_color_stop_rgba(1, 0.93, 0.88, 0.76, 0.82 * k)
    ctx.new_path()
    ctx.rectangle(0, 0.84 * H, W, 0.16 * H)
    ctx.set_source(g)
    ctx.fill()


def _con_lon(ctx, W, H, t, pr):
    def r(p0, dp=0.08):
        return K.reveal(pr, p0, dp)
    _ridges(ctx, W, H, t, r(0.03, 0.20))
    _foot(ctx, W, H, r(0.02, 0.06))
    kn = r(0.14)
    box = (0.22, 0.165, 0.56, 0.235)
    K.card(ctx, W, H, box, k=kn)
    K.text(ctx, W, H, "Côn Lôn quan", (0.5, 0.265), 0.072, k=kn, halo=False)
    K.text(ctx, W, H, "được nhắc trong ngữ cảnh khu vực Ung Châu", (0.5, 0.325), 0.030, k=r(0.22), bold=False,
           italic=True, rgb=K.INK_SOFT, halo=False)
    K.text(ctx, W, H, "vị trí lịch sử chưa xác định", (0.5, 0.372), 0.027, k=r(0.28), bold=False, italic=True,
           rgb=K.DOT, halo=False)
    kt = r(0.42)
    box2 = (0.05, 0.47, 0.44, 0.15)
    K.card(ctx, W, H, box2, k=kt)
    K.card_text(ctx, W, H, box2, [("Trương Thủ Tiết", 0.044, True, False, K.INK),
                                  ("được sử liệu nhắc trong lực lượng ứng cứu của nhà Tống", 0.027, False, True,
                                   K.INK_SOFT)], k=kt)
    ku = r(0.66)
    box3 = (0.56, 0.47, 0.39, 0.15)
    K.card(ctx, W, H, box3, k=ku, edge=K.HL)
    K.card_text(ctx, W, H, box3, [("ứng cứu Ung Châu", 0.046, True, False, K.HL),
                                  ("không vẽ mũi tên hay đường đi", 0.027, False, True, K.INK_SOFT)], k=ku)
    K.title(ctx, W, H, "Côn Lôn quan – tên trong sử liệu", k=r(0.0, 0.06))
    K.note(ctx, W, H, k=r(0.02, 0.06), extra="Nền núi chỉ gợi không gian; không dùng bản đồ hiện đại để thế vào vị trí",
           extra_k=r(0.36))


def _con_lon_quan(ctx, W, H, t, pr):
    """Nhịp 180–240 s: tên Côn Lôn quan, rồi Trương Thủ Tiết (chưa hiện chữ ứng cứu)."""
    _con_lon(ctx, W, H, t, min(pr, 1.0) * 0.60)


def _ung_cuu(ctx, W, H, t, pr):
    """Nhịp 270–300 s: phần trước đã có sẵn, hiện thêm chữ ứng cứu Ung Châu."""
    _con_lon(ctx, W, H, t, 0.60 + 0.40 * pr)


# ---------------------------------------------------------------- chuyển tiếp 1075–1076 → Như Nguyệt
def _chuyen_tiep(ctx, W, H, t, pr):
    def r(p0, dp=0.08):
        return K.reveal(pr, p0, dp)
    k_map = 1.0 - 0.8 * r(0.50, 0.14)                   # bản đồ mờ dần thành nền nước
    ctx.push_group()
    kt = r(0.0, 0.08)
    K.sea(ctx, W, H, k=kt)
    K.waves(ctx, W, H, t, (0.40, 0.70, 0.70, 0.86), n=10, k=kt)
    K.land(ctx, W, H, [K.P(_p, K.COAST), K.P(_p, K.HAINAN)], k=kt)
    K.mountains(ctx, W, H, [_p(105.0, 22.9), _p(105.9, 23.2), _p(106.6, 22.5), _p(107.4, 23.1), _p(109.4, 23.0),
                            _p(110.4, 22.4), _p(107.6, 22.0)], k=kt)
    K.river(ctx, W, H, K.P(_p, K.HONG), 0.010, k=kt, t=t)
    kr = 1.0 - r(0.30, 0.20)
    K.region(ctx, W, H, "Đại Việt", _p(105.55, 21.75), 0.048, k=kt * kr, rgb=K.INK)
    K.region(ctx, W, H, "Tống", _p(110.3, 23.05), 0.048, k=kt * kr, rgb=K.INK)
    for i, (name, at) in enumerate(_NAMES):            # tên địa danh lần lượt trôi khỏi màn
        d = r(0.28 + 0.06 * i, 0.14)
        x, y = at[0] + 0.55 * d * d, at[1] - 0.10 * d
        k = kt * (1.0 - d)
        if k <= 0:
            continue
        w = K.text_w(ctx, H, name, 0.040) / W + 0.04
        K.card(ctx, W, H, (x - w / 2, y - 0.054, w, 0.078), k=k, radius=0.03, dash=True, alpha=0.75)
        K.text(ctx, W, H, name, (x, y), 0.040, k=k, halo=False)
    kc = r(0.06) * (1.0 - r(0.40, 0.12))
    box = (0.035, 0.165, 0.36, 0.15)
    K.card(ctx, W, H, box, k=kc)
    K.card_text(ctx, W, H, box, [("1075–1076", 0.044, True, False, K.INK),
                                 ("chiến dịch kết thúc, quan hệ vẫn căng", 0.026, False, True, K.INK_SOFT)], k=kc)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(k_map)
    kw = r(0.52, 0.16)                                  # chân trời sông ước lệ
    if kw > 0:
        g = K.cairo.LinearGradient(0, 0.55 * H, 0, H)
        g.add_color_stop_rgba(0, K.RIVER[0], K.RIVER[1], K.RIVER[2], 0.0)
        g.add_color_stop_rgba(0.25, K.RIVER[0], K.RIVER[1], K.RIVER[2], 0.55 * kw)
        g.add_color_stop_rgba(1, K.RIVER_EDGE[0], K.RIVER_EDGE[1], K.RIVER_EDGE[2], 0.65 * kw)
        ctx.new_path()
        ctx.rectangle(0, 0.58 * H, W, 0.42 * H)
        ctx.set_source(g)
        ctx.fill()
        ctx.new_path()
        ctx.move_to(0, 0.62 * H)
        ctx.line_to(W, 0.62 * H)
        ctx.set_source_rgba(K.RIVER_EDGE[0], K.RIVER_EDGE[1], K.RIVER_EDGE[2], 0.7 * kw)
        ctx.set_line_width(H * 0.003)
        ctx.stroke()
        for j in range(7):                              # vệt nước chuyển động nhẹ
            yy = (0.66 + j * 0.035) * H
            ctx.new_path()
            for i in range(41):
                xx = W * i / 40.0
                yv = yy + math.sin(i * 0.55 + t * (0.6 + 0.07 * j) + j) * H * (0.004 + 0.001 * j)
                if i == 0:
                    ctx.move_to(xx, yv)
                else:
                    ctx.line_to(xx, yv)
            ctx.set_dash([H * (0.05 + 0.01 * j), H * 0.03], -t * H * 0.02 * (1 + j * 0.2))
            ctx.set_source_rgba(0.92, 0.96, 0.97, (0.35 + 0.04 * j) * kw)
            ctx.set_line_width(H * 0.0028)
            ctx.stroke()
            ctx.set_dash([])
    kn = r(0.62, 0.12)
    K.text(ctx, W, H, "Như Nguyệt", (0.5, 0.47 + 0.03 * (1 - kn)), 0.10, k=kn)
    K.text(ctx, W, H, "tên sẽ trở lại xuyên suốt ba tập tiếp theo", (0.5, 0.545), 0.032, k=r(0.72), bold=False,
           italic=True, rgb=K.INK_SOFT)
    K.tag(ctx, W, H, "tách điều tài liệu ghi nhận với truyền thuyết kể về sau", (0.5, 0.78), k=r(0.82), size=0.028,
          rgb=K.INK)
    _foot(ctx, W, H, kw)
    K.title(ctx, W, H, "1075–1076: khép lại chặng Ung Châu", k=r(0.0, 0.06) * (1.0 - r(0.50, 0.10)))
    K.title(ctx, W, H, "Tập tiếp theo", k=r(0.60, 0.10))
    K.note(ctx, W, H, k=r(0.02, 0.06), extra="Không bản đồ tác chiến, không đường đi", extra_k=r(0.88))


_PRESETS = {"con_lon_quan": _con_lon_quan, "ung_cuu": _ung_cuu, "chuyen_tiep": _chuyen_tiep}
