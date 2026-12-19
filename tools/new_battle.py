# -*- coding: utf-8 -*-
"""Tạo khung kịch bản trận từ một dòng của sheet Tran_danh.

  python tools/new_battle.py T44            # -> battles/T44_tay_ket.json
  python tools/new_battle.py --all          # tạo khung cho mọi trận chưa có file

Khung đã có: nền theo bối cảnh, hai phe với quân phục đúng thời kỳ, số lính theo cột Sprite,
dòng thời gian 3 pha (lời dẫn lấy từ cột Pha 1–3), camera, tiêu đề cuối. Sau đó bạn chỉnh tay cho sát diễn biến."""
import json, os, re, sys, unicodedata

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

# phim -> (kit phía Việt, kit đối phương, kit kỵ/đặc chủng đối phương)
FILM_KITS = {}
for p, a, b in [
    ((1,), "K01", "K02"), ((2, 3, 4, 5), "K03", "K04"), ((6, 7), "K06", "K07"), ((8,), "K08", "K09"),
    ((9, 10, 11, 12, 13), "K10", "K11"), ((14, 15), "K12", "K13"), ((16, 17, 18, 19, 20), "K14", "K13"),
    (tuple(range(21, 33)), "K15", "K16"), ((33,), "K18", "K20"), ((34, 35), "K19", "K20"),
    ((36, 37, 38, 39), "K21", "K20"), ((40, 41, 42, 43, 44, 45), "K22", "K20"), ((46,), "K23", "K27"),
    ((47,), "K23", "K24"), ((48, 49, 50), "K23", "K25")]:
    for n in p:
        FILM_KITS[f"P{n:02d}"] = (a, b)
FILM_KITS["P05"] = ("K03", "K05")

NAVAL_PRESETS = {"naval_stakes", "naval_battle", "river_fight", "river_ambush", "fire_attack"}
TOD = {"Đêm": "night", "Bình minh": "dawn", "Hoàng hôn": "dusk", "Chiều": "dusk", "Sáng": "morning"}


def slug(s):
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def load(name):
    with open(os.path.join(ROOT, "data", name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def build(tid, B, S, F):
    b = B[tid]
    film = b["phim"]
    ka, kb = FILM_KITS.get(film, ("K10", "K11"))
    st = S.get(b["boi_canh"], {})
    preset = b.get("preset") or "field_clash"
    naval = preset in NAVAL_PRESETS or (b.get("loai") == "Thủy chiến")
    tod = next((v for k, v in TOD.items() if k in (st.get("gio_thoi_tiet") or "")), "morning")
    nv, nd = max(0, int(b.get("sprite_viet") or 0)), max(0, int(b.get("sprite_dich") or 0))
    dur = max(30, min(120, int((b.get("phut") or 8) * 60 * 0.2)))  # khung ban đầu; kéo dài khi viết chi tiết
    t1, t2, t3 = 8, 8 + (dur - 16) * 0.35, 8 + (dur - 16) * 0.7
    g, ev = [], []
    if naval:
        g += [{"id": "dich_thuyen", "team": "B", "kit": kb, "unit": "boat_tower", "count": max(2, nd // 150), "rows": 3,
               "area": [40, 140, 14, 34], "facing": 1, "jitter": 3},
              {"id": "dich_nhe", "team": "B", "kit": kb, "unit": "boat_light", "count": max(2, nd // 200), "rows": 3,
               "area": [20, 150, 10, 36], "facing": 1, "jitter": 3},
              {"id": "viet_thuyen", "team": "A", "kit": ka, "unit": "boat_light", "count": max(3, nv // 120), "rows": 3,
               "area": [300, 380, 12, 34], "facing": -1, "jitter": 2},
              {"id": "viet_bo", "team": "A", "kit": ka, "unit": "archer", "count": min(200, nv // 6), "rows": 3,
               "area": [140, 270, 41.5, 45], "facing": -1}]
        ev += [{"t": t1, "type": "order", "group": ["dich_thuyen", "dich_nhe"], "to": [200, 23], "run": True, "speed": 1.6},
               {"t": t2, "type": "order", "group": "viet_thuyen", "to": [270, 23], "run": True, "speed": 1.5},
               {"t": t2 + 1, "type": "volley", "group": "viet_bo", "target": "dich_thuyen", "n": 80, "fire": True},
               {"t": t3, "type": "ignite", "group": "dich_thuyen", "p": 0.5},
               {"t": t3 + 4, "type": "kill", "group": "dich_thuyen", "frac": 0.5}]
        cam = [[0, [100, 25, 0.6]], [t1, [120, 25, 0.6]], [t2, [190, 20, 0.8]], [t3, [205, 14, 1.5]], [dur, [210, 26, 0.5]]]
        extra = {"cam_h": 25}
        if (st.get("preset") or "").startswith("river"):
            extra["water"] = [6, 40]
        if preset == "naval_stakes":
            extra.update(stakes={"x": [150, 255], "z": [10, 36], "count": 140, "top": -0.35},
                         tide=[[0, 1.0], [t2 - 2, 1.0], [t2 + 6, 0.12]])
    else:
        dich_unit = "cav_archer" if kb == "K16" else ("musket" if kb in ("K25", "K24") else "halberd")
        g += [{"id": "dich_chinh", "team": "B", "kit": kb, "unit": dich_unit, "count": int(nd * 0.45), "rows": 4,
               "area": [230, 262, 3, 45], "facing": -1},
              {"id": "dich_giao", "team": "B", "kit": kb, "unit": "spear", "count": int(nd * 0.5), "rows": 5,
               "area": [266, 300, 3, 45], "facing": -1},
              {"id": "dich_tuong", "team": "B", "kit": kb, "unit": "general", "count": 1, "area": [305, 305, 24, 24], "facing": -1},
              {"id": "viet_xung", "team": "A", "kit": ka, "unit": "sword_shield", "count": int(nv * 0.5), "rows": 5,
               "area": [120, 160, 3, 45], "facing": 1},
              {"id": "viet_giao", "team": "A", "kit": ka, "unit": "spear", "count": int(nv * 0.3), "rows": 4,
               "area": [90, 118, 3, 45], "facing": 1},
              {"id": "viet_cung", "team": "A", "kit": ka, "unit": "crossbow", "count": int(nv * 0.15), "rows": 2,
               "area": [70, 85, 6, 40], "facing": 1},
              {"id": "viet_tuong", "team": "A", "kit": ka, "unit": "general_horse", "count": 1, "area": [60, 60, 3, 3], "facing": 1}]
        if "Voi" in (b.get("con_vat") or ""):
            g.append({"id": "viet_voi", "team": "A", "kit": ka, "unit": "elephant", "count": 6, "rows": 2,
                      "area": [60, 85, 10, 38], "facing": 1})
            ev.append({"t": t2, "type": "order", "group": "viet_voi", "order": "charge", "to": [220, 24], "seek": 60})
        ev += [{"t": t1, "type": "order", "group": ["viet_xung", "viet_giao"], "to": [190, 24], "run": True},
               {"t": t1, "type": "order", "group": "viet_cung", "order": "advance", "to": [165, 24]},
               {"t": t2, "type": "order", "group": ["viet_xung", "viet_giao"], "order": "charge", "seek": 60},
               {"t": t2, "type": "order", "group": ["dich_chinh", "dich_giao"], "order": "fight", "seek": 15},
               {"t": t3 + 4, "type": "order", "group": ["dich_chinh", "dich_giao"], "order": "flee", "dir": 1},
               {"t": t3 + 5, "type": "kill", "group": "dich_tuong", "frac": 1.0}]
        cam = [[0, [170, 22, 0.75]], [t1, [180, 22, 0.75]], [t2, [215, 14, 1.5]], [t3, [235, 16, 1.2]], [dur, [240, 22, 0.7]]]
        extra = {"cam_h": 16}
    sc = {
        "id": tid, "film": film, "title": b["ten"], "setting": b["boi_canh"], "preset": st.get("preset") or ("river" if naval else "plain"),
        "time_of_day": tod, "duration": dur, "seed": int(re.sub(r"\D", "", tid) or 1) * 97, "width": 420,
        "camera": cam, "fade": [[0, 1], [0.8, 0], [dur - 1.4, 0], [dur, 1]], "groups": g, "events": ev,
        "captions": [{"t": 1, "dur": 5, "text": f"{st.get('ten', b['boi_canh'])} – {b['nam']}"}],
        "subs": [{"t": 1.5, "dur": 6, "text": b.get("chien_thuat") or ""},
                 {"t": t1 + 0.5, "dur": 5.5, "text": b.get("pha1") or ""},
                 {"t": t2 + 0.5, "dur": 5.5, "text": b.get("pha2") or ""},
                 {"t": t3 + 0.5, "dur": 5.5, "text": b.get("pha3") or ""},
                 {"t": t3 + 7, "dur": 5, "text": b.get("ket_qua") or ""}],
        "titles": [{"t": dur - 7, "dur": 6.5, "text": b["ten"].upper(), "sub": f"Phim {film[1:]} – {F.get(film, {}).get('ten', '')}"}],
    }
    sc.update(extra)
    return sc


def main():
    B, S, F = load("battles"), load("settings"), load("films")
    ids = list(B) if "--all" in sys.argv else [a for a in sys.argv[1:] if a.startswith("T")]
    if not ids:
        print(__doc__); return
    for tid in ids:
        name = f"{tid}_{slug(B[tid]['ten'])}.json"
        path = os.path.join(ROOT, "battles", name)
        if "--all" in sys.argv and any(f.startswith(tid + "_") for f in os.listdir(os.path.join(ROOT, "battles"))):
            continue
        with open(path, "w", encoding="utf-8") as f:
            json.dump(build(tid, B, S, F), f, ensure_ascii=False, indent=1)
        print("tạo", path)


if __name__ == "__main__":
    main()
