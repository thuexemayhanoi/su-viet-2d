# -*- coding: utf-8 -*-
"""MAP_P02 — sơ đồ ước lệ vùng sông Hát cho phim P02 (mã tạm, chờ mã chính thức trong Excel).

Theo beat P02-S07 (1080–1224 s): sông Hát cách điệu, tên Hát Môn và Phong Châu xuất hiện riêng; hình người tụ
họp ở bờ (không khẳng định số người); cờ khởi nghĩa quy ước; chữ "Năm 40 sau Công nguyên". Lời dẫn: sử Việt gắn
khởi nghĩa với vùng Mê Linh, Phong Châu và ký ức lễ thề ở Hát Môn; "vùng sông Hát trong cảnh phim là một phục
dựng nghệ thuật, không phải bức ảnh địa hình thế kỷ thứ nhất".
Không định vị theo địa lý thật (chỉ vị trí tương đối), không mũi tên, không sơ đồ lực lượng, cờ không chữ.

Dùng:
  m = engine.assets.load("maps", "MAP_P02")
  m.draw(ctx, W, H, t, preset="song_hat", a=1.0, progress=p)
Nguồn: vẽ bằng code trong repo, không dùng ảnh.
"""
import importlib.util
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

META = {"id": "MAP_P02", "ten": "Sơ đồ ước lệ sông Hát – Hát Môn cho P02 (mã tạm)", "kind": "map",
        "provisional": True, "presets": ["song_hat"],
        "scene_presets": {"P02-S07": "song_hat"},
        "scene_windows": {"P02-S07": [[1080, 1224]]}}

_RIVER = [(-0.02, 0.70), (0.16, 0.66), (0.34, 0.60), (0.50, 0.63), (0.66, 0.70), (0.84, 0.68), (1.02, 0.62)]
_FIELDS = [(0.10, 0.82), (0.30, 0.84), (0.55, 0.85), (0.75, 0.83), (0.88, 0.80)]


def draw(ctx, W, H, t=0.0, preset="song_hat", a=1.0, progress=1.0):
    K.frame(ctx, W, H, a, lambda c, w, h: _song_hat(c, w, h, t, progress))


def _fields(ctx, W, H, k):
    """Ô ruộng ước lệ: các nét ngang ngắn."""
    if k <= 0:
        return
    ctx.new_path()
    for fx, fy in _FIELDS:
        for j in range(3):
            x, y = fx * W, (fy + j * 0.022) * H
            ctx.move_to(x - H * 0.05, y)
            ctx.line_to(x + H * 0.05, y)
    ctx.set_source_rgba(0.40, 0.42, 0.22, 0.45 * k)
    ctx.set_line_width(H * 0.003)
    ctx.stroke()


def _song_hat(ctx, W, H, t, pr):
    def r(p0, dp=0.08):
        return K.reveal(pr, p0, dp)
    kt = r(0.04, 0.12)
    K.land(ctx, W, H, [[(-0.1, -0.1), (1.1, -0.1), (1.1, 1.1), (-0.1, 1.1)]], k=kt)
    K.mountains(ctx, W, H, [(0.08, 0.34), (0.14, 0.30), (0.20, 0.36), (0.27, 0.31), (0.88, 0.26),
                            (0.93, 0.31)], k=r(0.08, 0.12))
    _fields(ctx, W, H, r(0.10, 0.12))
    K.river(ctx, W, H, _RIVER, 0.045, k=r(0.10, 0.16), t=t)
    K.text(ctx, W, H, "Sông Hát", (0.17, 0.745), 0.034, k=r(0.22), italic=True)
    # Hát Môn và Phong Châu hiện riêng, rồi Mê Linh
    K.dot(ctx, W, H, (0.43, 0.555), k=r(0.30), r=0.010)
    K.text(ctx, W, H, "Hát Môn", (0.43, 0.505), 0.040, k=r(0.30))
    K.text(ctx, W, H, "ký ức lễ thề", (0.43, 0.455), 0.026, k=r(0.34), bold=False, italic=True, rgb=K.INK_SOFT)
    K.region(ctx, W, H, "Phong Châu", (0.20, 0.235), 0.042, k=r(0.40), rgb=K.INK)
    K.region(ctx, W, H, "Mê Linh", (0.72, 0.235), 0.042, k=r(0.46), rgb=K.INK)
    K.text(ctx, W, H, "(vùng)", (0.20, 0.285), 0.024, k=r(0.42), bold=False, italic=True, rgb=K.INK_SOFT)
    K.text(ctx, W, H, "(vùng)", (0.72, 0.285), 0.024, k=r(0.48), bold=False, italic=True, rgb=K.INK_SOFT)
    # người tụ họp ở bờ: ký hiệu, không đếm
    K.people(ctx, W, H, (0.60, 0.53), k=r(0.52, 0.12), s=0.9, spread=0.12)
    K.flag(ctx, W, H, (0.70, 0.58), h=0.14, k=r(0.62), t=t)
    K.text(ctx, W, H, "cờ quy ước", (0.735, 0.615), 0.025, k=r(0.66), bold=False, italic=True,
           rgb=K.INK_SOFT, align="l")
    kc = r(0.74)
    box = (0.765, 0.355, 0.20, 0.135)
    K.card(ctx, W, H, box, k=kc)
    K.card_text(ctx, W, H, box, [("Năm 40", 0.050, True, False, K.INK),
                                 ("sau Công nguyên", 0.028, False, True, K.INK_SOFT)], k=kc)
    K.title(ctx, W, H, "Sông Hát, Hát Môn – sơ đồ ước lệ", k=r(0.0, 0.06))
    K.note(ctx, W, H, k=r(0.02, 0.06), extra="Phục dựng nghệ thuật: vị trí tương đối, không phải địa hình thế kỷ I",
           extra_k=r(0.84))


_PRESETS = {"song_hat": _song_hat}
