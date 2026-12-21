# -*- coding: utf-8 -*-
"""MAP_P16 — sơ đồ địa danh khái quát Khâm Châu, Liêm Châu, Ung Châu năm 1075 cho phim P16 (mã tạm).

Preset:
- "kham_liem_ung" (P16-S04, 540–660 s): toàn sơ đồ địa danh khái quát, không mũi tên chiến thuật; lần lượt hiện chữ
  Khâm Châu, Liêm Châu, Ung Châu; đường viền mềm tách ba nhãn; chú thích "chỉ mang tính minh họa". Lời dẫn: sơ đồ chỉ
  giúp không nhầm tên địa danh, không tái hiện vị trí hay các bước hành động.
- "ung_chau"      (P16-S10, 2220–2310 s): timeline 1075 và ba địa danh hiện riêng; "hai chặng đầu đã qua"; làm mờ
  Khâm, Liêm, làm rõ Ung.
Tên Đại Việt và Tống chỉ là chữ vùng, không vẽ biên giới hiện đại (beat P16-S01). Không chấm, không ghim, không mũi tên;
quầng mờ và khung chữ chỉ cho biết ba tên thuộc cùng một vùng, không định vị chính xác.

Dùng:
  m = engine.assets.load("maps", "MAP_P16")
  m.draw(ctx, W, H, t, preset="kham_liem_ung"|"ung_chau", a=1.0, progress=p)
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

META = {"id": "MAP_P16", "ten": "Sơ đồ địa danh Khâm – Liêm – Ung năm 1075 cho P16 (mã tạm)", "kind": "map",
        "provisional": True, "presets": ["kham_liem_ung", "ung_chau"],
        "scene_presets": {"P16-S04": "kham_liem_ung", "P16-S10": "ung_chau"},
        "scene_windows": {"P16-S04": [[540, 660]], "P16-S10": [[2220, 2310]]}}

_p = K.proj(104.2, 111.2, 20.0, 23.85)
# vị trí nhãn tương đối (Ung ở phía bắc, Khâm ở phía tây Liêm, gần biển); không phải tọa độ thành
NAMES = {"kham": ("Khâm Châu", (0.555, 0.490)),
         "liem": ("Liêm Châu", (0.765, 0.600)),
         "ung": ("Ung Châu", (0.585, 0.260))}


def draw(ctx, W, H, t=0.0, preset="kham_liem_ung", a=1.0, progress=1.0):
    fn = _PRESETS.get(preset, _kham_liem_ung)
    K.frame(ctx, W, H, a, lambda c, w, h: fn(c, w, h, t, progress))


def base(ctx, W, H, t, r, k_names=1.0):
    kt = r(0.04, 0.14)
    K.sea(ctx, W, H, k=kt)
    K.waves(ctx, W, H, t, (0.40, 0.70, 0.70, 0.86), n=10, k=kt)
    K.land(ctx, W, H, [K.P(_p, K.COAST), K.P(_p, K.HAINAN)], k=kt)
    K.mountains(ctx, W, H, [_p(105.0, 22.9), _p(105.9, 23.2), _p(106.6, 22.5), _p(107.4, 23.1), _p(109.4, 23.0),
                            _p(110.4, 22.4), _p(106.9, 22.15)], k=r(0.10, 0.12))
    K.river(ctx, W, H, K.P(_p, K.HONG), 0.010, k=r(0.12, 0.14), t=t)
    K.region(ctx, W, H, "Đại Việt", _p(105.55, 21.75), 0.048, k=r(0.22) * k_names, rgb=K.INK)
    K.region(ctx, W, H, "Tống", _p(110.3, 23.05), 0.048, k=r(0.26) * k_names, rgb=K.INK)


def label(ctx, W, H, key, k, dim=1.0, hl=0.0, t=0.0, dx=0.0, dy=0.0):
    """Quầng mờ + chữ trong khung viền mềm (đường viền mềm tách ba nhãn)."""
    if k <= 0:
        return
    name, at = NAMES[key]
    K.glow(ctx, W, H, (at[0], at[1] - 0.015), 0.10 + 0.03 * hl, k=k * dim * (1 + 0.8 * hl), rgb=(0.62, 0.30, 0.12))
    x, y = at[0] + dx, at[1] + dy
    sz = 0.040
    w = K.text_w(ctx, H, name, sz) / W + 0.04
    col = K.HL if hl > 0.3 else K.INK
    K.card(ctx, W, H, (x - w / 2, y - sz * 1.35, w, sz * 1.95), k=k, radius=0.03, dash=True, alpha=0.80,
           edge=col)
    K.text(ctx, W, H, name, (x, y), sz, k=k * (0.30 + 0.70 * dim), rgb=col, halo=False)
    if hl > 0:
        pulse = 0.5 + 0.5 * math.sin(t * 2.4)
        K.zone(ctx, W, H, (x, y - sz * 0.38), w * 0.62 + 0.01 * pulse, sz * 1.25 + 0.01 * pulse, k=hl * 0.8,
               rgb=K.HL, fill=0.0, dash=False, lw=1.2)


def legend(ctx, W, H, k):
    box = (0.035, 0.735, 0.34, 0.115)
    K.card(ctx, W, H, box, k=k)
    K.card_text(ctx, W, H, box, [("Chú thích: sơ đồ chỉ mang tính minh họa", 0.026, True, False, K.INK),
                                 ("không tái hiện vị trí hay bước hành động", 0.024, False, True, K.INK_SOFT)], k=k)


def _kham_liem_ung(ctx, W, H, t, pr):
    def r(p0, dp=0.08):
        return K.reveal(pr, p0, dp)
    base(ctx, W, H, t, r)
    kc = r(0.30)
    box = (0.035, 0.165, 0.17, 0.10)
    K.card(ctx, W, H, box, k=kc)
    K.card_text(ctx, W, H, box, [("Năm 1075", 0.038, True, False, K.INK)], k=kc)
    label(ctx, W, H, "kham", r(0.38))
    label(ctx, W, H, "liem", r(0.48))
    label(ctx, W, H, "ung", r(0.58))
    legend(ctx, W, H, r(0.74))
    K.title(ctx, W, H, "Khâm Châu, Liêm Châu, Ung Châu – sơ đồ địa danh", k=r(0.0, 0.06))
    K.note(ctx, W, H, k=r(0.02, 0.06))


def _ung_chau(ctx, W, H, t, pr):
    def r(p0, dp=0.08):
        return K.reveal(pr, p0, dp)
    base(ctx, W, H, t, r)
    kc = r(0.12)
    box = (0.035, 0.165, 0.17, 0.10)
    K.card(ctx, W, H, box, k=kc)
    K.card_text(ctx, W, H, box, [("Năm 1075", 0.038, True, False, K.INK)], k=kc)
    fade = r(0.52, 0.14)
    hl = r(0.62, 0.14)
    label(ctx, W, H, "kham", r(0.18), dim=1.0 - 0.6 * fade)
    label(ctx, W, H, "liem", r(0.26), dim=1.0 - 0.6 * fade)
    label(ctx, W, H, "ung", r(0.34), hl=hl, t=t)
    kd = r(0.42) * (1.0 - 0.5 * fade)
    K.tag(ctx, W, H, "hai chặng đầu đã qua", (0.66, 0.705), k=kd, size=0.028, rgb=K.INK_SOFT)
    K.tag(ctx, W, H, "chặng tiếp theo", (0.585, 0.355), k=r(0.74), size=0.026)
    K.title(ctx, W, H, "1075 – ba địa danh của cùng một chiến dịch", k=r(0.0, 0.06))
    K.note(ctx, W, H, k=r(0.02, 0.06), extra="Sơ đồ chỉ giúp nhận tên địa danh; không tái hiện vị trí, hành động",
           extra_k=r(0.86))


_PRESETS = {"kham_liem_ung": _kham_liem_ung, "ung_chau": _ung_chau}
