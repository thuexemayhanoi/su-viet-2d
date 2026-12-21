# -*- coding: utf-8 -*-
"""MAP_P15 — cửa sông năm 981, hai cách đọc địa danh Chi Lăng, khung núi – sông cho phim P15 (mã tạm).

Preset:
- "bach_dang_981" (P15-S04, 540–576 s): "cửa sông tượng trưng, dòng chữ 981". Không bãi cọc, không cờ, không nhân vật
  năm 938 (lời dẫn: không đem câu chuyện bãi cọc 938 sang cuộc chiến 981).
- "hai_cach_doc"  (P15-S07, 1620–1764 s): hai tên Chi Lăng và Bạch Đằng hiện như hai cách giải thích (S34 giữ cách
  giải thích tại vùng Chi Lăng – Lạng Sơn; S33 cho rằng "sông Chi Lăng" có thể liên hệ Bạch Đằng, rồi kể tới Tây
  Kết); dòng chữ Lạng Sơn trong Việt sử lược; núi chuyển thành sông một cách tượng trưng. Nhịp 1764–1800 s ghi
  "không bản đồ" nên không dùng.
- "nui_song"      (P15-S08, 1944–1980 s): "chuyển khung núi và sông không mũi tên": Tống ở phương bắc, Đại Cồ Việt,
  Hoa Lư, vùng Lạng Sơn, Bạch Đằng; Chi Lăng và Tây Kết chưa xác định nên chỉ ghi trong khung riêng, không đặt điểm.
Không vị trí quân, không số quân, không trình tự tác chiến.

Dùng:
  m = engine.assets.load("maps", "MAP_P15")
  m.draw(ctx, W, H, t, preset="bach_dang_981"|"hai_cach_doc"|"nui_song", a=1.0, progress=p)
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

META = {"id": "MAP_P15", "ten": "Cửa sông 981, hai cách đọc Chi Lăng, khung núi – sông cho P15 (mã tạm)",
        "kind": "map", "provisional": True, "presets": ["bach_dang_981", "hai_cach_doc", "nui_song"],
        "scene_presets": {"P15-S04": "bach_dang_981", "P15-S07": "hai_cach_doc", "P15-S08": "nui_song"},
        "scene_windows": {"P15-S04": [[540, 576]], "P15-S07": [[1620, 1764]], "P15-S08": [[1944, 1980]]}}

_p = K.proj(101.0, 110.6, 18.3, 23.3)
_ESTUARY = [(-0.06, 0.40), (0.14, 0.44), (0.32, 0.52), (0.48, 0.55), (0.62, 0.60), (0.76, 0.62), (0.98, 0.66)]


def draw(ctx, W, H, t=0.0, preset="bach_dang_981", a=1.0, progress=1.0):
    fn = _PRESETS.get(preset, _bach_dang_981)
    K.frame(ctx, W, H, a, lambda c, w, h: fn(c, w, h, t, progress))


def _bach_dang_981(ctx, W, H, t, pr):
    def r(p0, dp=0.08):
        return K.reveal(pr, p0, dp)
    kt = r(0.04, 0.14)
    K.land(ctx, W, H, [[(-0.1, -0.1), (1.1, -0.1), (1.1, 1.1), (-0.1, 1.1)]], k=kt)
    mid = K.estuary(ctx, W, H, t, _ESTUARY, k=r(0.12, 0.14), w0=0.03, w1=0.12)
    K.sea_edge(ctx, W, H, t, 0.80, k=kt, side="right")
    K.reeds(ctx, W, H, t, mid, k=r(0.22, 0.12), n=22, w0=0.03, w1=0.12)
    K.mountains(ctx, W, H, [(0.10, 0.26), (0.17, 0.22), (0.24, 0.27), (0.60, 0.24), (0.67, 0.28)], k=r(0.18, 0.12),
                s=0.9)
    K.text(ctx, W, H, "Bạch Đằng", (0.30, 0.75), 0.044, k=r(0.30))
    K.text(ctx, W, H, "cửa sông tượng trưng", (0.30, 0.80), 0.027, k=r(0.34), bold=False, italic=True,
           rgb=K.INK_SOFT)
    K.region(ctx, W, H, "Biển", (0.90, 0.86), 0.040, k=r(0.26))
    kc = r(0.46)
    box = (0.585, 0.20, 0.24, 0.20)
    K.card(ctx, W, H, box, k=kc)
    K.card_text(ctx, W, H, box, [("981", 0.085, True, False, K.HL if r(0.80) > 0 else K.INK)], k=kc)
    K.tag(ctx, W, H, "không phải bãi cọc năm 938", (0.705, 0.455), k=r(0.62), size=0.026)
    K.title(ctx, W, H, "Bạch Đằng trong cuộc kháng chiến năm 981", k=r(0.0, 0.06))
    K.note(ctx, W, H, k=r(0.02, 0.06), extra="Mỗi sự kiện đối chiếu riêng: không bê chi tiết năm 938 sang năm 981",
           extra_k=r(0.86))


def _morph(ctx, W, H, y, x0, x1, m, k):
    """Đường núi (răng cưa) dần thành đường sóng nước khi m 0→1."""
    if k <= 0:
        return
    n = 60
    ctx.new_path()
    for i in range(n + 1):
        u = i / float(n)
        tri = 1.0 - abs(((u * 5.0) % 1.0) * 2.0 - 1.0)       # răng cưa 5 đỉnh
        mount = -tri * 0.075
        wave = math.sin(u * math.tau * 3.0) * 0.012
        yy = y + (mount * (1 - m) + wave * m)
        x = x0 + (x1 - x0) * u
        if i == 0:
            ctx.move_to(x * W, yy * H)
        else:
            ctx.line_to(x * W, yy * H)
    c0, c1 = (0.35, 0.28, 0.18), K.RIVER_EDGE
    col = [c0[j] + (c1[j] - c0[j]) * m for j in range(3)]
    ctx.set_source_rgba(col[0], col[1], col[2], k)
    ctx.set_line_width(H * (0.005 + 0.004 * m))
    ctx.set_line_join(K.cairo.LINE_JOIN_ROUND)
    ctx.stroke()


def _reading_card(ctx, W, H, rect, head, name, lines, source, k, icon, t):
    if k <= 0:
        return
    x, y, w, h = rect
    K.card(ctx, W, H, rect, k=k)
    K.text(ctx, W, H, head, (x + w / 2, y + 0.050), 0.026, k=k, bold=False, italic=True, rgb=K.INK_SOFT, halo=False)
    if icon == "nui":
        K.mountains(ctx, W, H, [(x + w / 2 - 0.05, y + 0.135), (x + w / 2, y + 0.115), (x + w / 2 + 0.05, y + 0.135)],
                    k=k, s=0.7)
    else:
        ctx.new_path()
        for j in range(3):
            yy = (y + 0.085 + j * 0.022) * H
            for i in range(25):
                xx = (x + w / 2 - 0.07 + 0.14 * i / 24.0) * W
                yv = yy + math.sin(i * 0.8 + t * 0.6 + j) * H * 0.005
                if i == 0:
                    ctx.move_to(xx, yv)
                else:
                    ctx.line_to(xx, yv)
        ctx.set_source_rgba(K.RIVER_EDGE[0], K.RIVER_EDGE[1], K.RIVER_EDGE[2], 0.9 * k)
        ctx.set_line_width(H * 0.0035)
        ctx.stroke()
    K.text(ctx, W, H, name, (x + w / 2, y + 0.215), K.fit(ctx, W, H, name, 0.056, w - 0.04), k=k, halo=False)
    for i, ln in enumerate(lines):
        K.text(ctx, W, H, ln, (x + w / 2, y + 0.275 + i * 0.042), K.fit(ctx, W, H, ln, 0.027, w - 0.03, False, False),
               k=k, bold=False, halo=False)
    K.text(ctx, W, H, source, (x + w / 2, y + h - 0.025), K.fit(ctx, W, H, source, 0.023, w - 0.03, False, True),
           k=k, bold=False, italic=True, rgb=K.INK_SOFT, halo=False)


def _hai_cach_doc(ctx, W, H, t, pr):
    def r(p0, dp=0.06):
        return K.reveal(pr, p0, dp)
    K.land(ctx, W, H, [[(-0.1, -0.1), (1.1, -0.1), (1.1, 1.1), (-0.1, 1.1)]], k=r(0.02, 0.08) * 0.6)
    _reading_card(ctx, W, H, (0.05, 0.17, 0.36, 0.44), "Cách đọc thứ nhất", "Chi Lăng",
                  ["vùng Lạng Sơn – cách kể truyền thống", "Kỷ yếu giữ cách giải thích này"],
                  "Kỷ yếu hội thảo Khu di tích Chi Lăng", r(0.06), "nui", t)
    _reading_card(ctx, W, H, (0.59, 0.17, 0.36, 0.44), "Cách đọc thứ hai", "Bạch Đằng",
                  ["«sông Chi Lăng» có thể liên hệ Bạch Đằng", "rồi kể tới Tây Kết"],
                  "Lịch sử tư tưởng quân sự Việt Nam, tập 1", r(0.18), "song", t)
    kq = r(0.30)
    K.qmark(ctx, W, H, (0.5, 0.36), 0.055, k=kq)
    K.text(ctx, W, H, "chưa xác quyết", (0.5, 0.47), 0.027, k=kq, bold=False, italic=True, rgb=K.DOT)
    kv = r(0.50)
    K.text(ctx, W, H, "Việt sử lược có chữ «Lạng Sơn» – cách hiểu cần đối chiếu", (0.5, 0.675), 0.030, k=kv,
           bold=False, italic=True)
    km = r(0.70, 0.04)
    m = K.reveal(pr, 0.76, 0.20)
    _morph(ctx, W, H, 0.81, 0.22, 0.78, m, km)
    K.title(ctx, W, H, "Chi Lăng: hai cách đọc địa danh", k=r(0.0, 0.06))
    K.note(ctx, W, H, k=r(0.02, 0.06))


def _nui_song(ctx, W, H, t, pr):
    def r(p0, dp=0.08):
        return K.reveal(pr, p0, dp)
    kt = r(0.04, 0.14)
    K.sea(ctx, W, H, k=kt)
    K.waves(ctx, W, H, t, (0.62, 0.62, 0.93, 0.86), n=12, k=kt)
    K.land(ctx, W, H, [K.P(_p, K.COAST), K.P(_p, K.HAINAN)], k=kt)
    K.mountains(ctx, W, H, [_p(102.4, 21.9), _p(103.1, 22.4), _p(103.6, 21.4), _p(104.2, 22.6),
                            _p(102.9, 20.6), _p(103.8, 20.3), _p(106.3, 22.15), _p(107.0, 22.35),
                            _p(107.4, 21.95), _p(108.3, 22.6)], k=r(0.10, 0.14))
    K.river(ctx, W, H, K.P(_p, K.HONG), 0.010, k=r(0.14, 0.14), t=t)
    K.river(ctx, W, H, K.P(_p, K.BACH_DANG), 0.008, k=r(0.16, 0.10), t=t)
    K.region(ctx, W, H, "Tống", _p(109.2, 22.35), 0.046, k=r(0.24), rgb=K.INK)
    K.text(ctx, W, H, "(phương bắc)", _p(109.2, 22.05), 0.026, k=r(0.26), bold=False, italic=True, rgb=K.INK_SOFT)
    K.region(ctx, W, H, "Đại Cồ Việt", _p(103.9, 21.75), 0.048, k=r(0.32), rgb=K.INK)
    K.dot(ctx, W, H, _p(105.9, 20.28), k=r(0.40), r=0.009)
    K.text(ctx, W, H, "Hoa Lư", _p(105.0, 20.25), 0.034, k=r(0.40))
    K.glow(ctx, W, H, _p(106.75, 21.85), 0.09, k=r(0.48))
    K.text(ctx, W, H, "Lạng Sơn", _p(106.75, 21.62), 0.034, k=r(0.50))
    K.text(ctx, W, H, "(vùng)", _p(106.75, 21.37), 0.025, k=r(0.52), bold=False, italic=True, rgb=K.INK_SOFT)
    K.leader(ctx, W, H, _p(107.55, 20.45), _p(106.86, 20.8), k=r(0.58))
    K.text(ctx, W, H, "Bạch Đằng", _p(108.2, 20.25), 0.034, k=r(0.58))
    kb = r(0.68)
    box = (0.69, 0.63, 0.28, 0.20)
    K.card(ctx, W, H, box, k=kb, dash=True)
    K.card_text(ctx, W, H, box, [("Chưa xác định vị trí", 0.026, False, True, K.DOT),
                                 ("Chi Lăng", 0.038, True, False, K.INK),
                                 ("Tây Kết", 0.038, True, False, K.INK)], k=kb)
    K.title(ctx, W, H, "Núi và sông năm 981 – sơ đồ khái quát", k=r(0.0, 0.06))
    K.note(ctx, W, H, k=r(0.02, 0.06), extra="Không mũi tên; tên chưa xác định không đặt lên nền", extra_k=r(0.86))


_PRESETS = {"bach_dang_981": _bach_dang_981, "hai_cach_doc": _hai_cach_doc, "nui_song": _nui_song}
