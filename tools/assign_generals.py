# -*- coding: utf-8 -*-
"""Gắn tướng có tên (NVxxx) vào kịch bản trận battles/T??_*.json.

  python tools/assign_generals.py            # ghi lại các file battles/*.json
  python tools/assign_generals.py --dry-run  # chỉ in bảng trận -> tướng

Nguồn chỉ đọc: data/battles.json (chi_huy_viet, chi_huy_dich), data/characters.json.
Chạy lại nhiều lần cho cùng kết quả (xóa group tuong_* cũ trước khi gắn)."""
import glob, json, os, re, sys, unicodedata

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSET_DIR = os.path.join(ROOT, "engine", "assets", "characters")
MAX_PER_SIDE = 2
RANK = {"A": 0, "B": 1, "C": 2}
DEADLY = {"kill", "ignite", "die", "drown", "explode", "massacre"}
SKIP_NAMES = {"không rõ", "-", "", "?"}
PREFIX = "tuong_"


def norm(s):
    s = unicodedata.normalize("NFC", s or "")
    return re.sub(r"\s+", " ", s).strip().casefold()


def load(name):
    with open(os.path.join(ROOT, "data", name + ".json"), encoding="utf-8") as f:
        d = json.load(f)
    if isinstance(d, list):
        d = {r.get("id"): r for r in d if isinstance(r, dict) and r.get("id")}
    return d


def char_keys(ten):
    """tên đầy đủ, tên chính (trước ngoặc), các tên trong ngoặc."""
    ten = ten or ""
    keys = {norm(ten), norm(re.sub(r"\(.*?\)", "", ten))}
    for inner in re.findall(r"\((.*?)\)", ten):
        for part in inner.split(","):
            keys.add(norm(part))
    keys.discard("")
    return keys


def films_of(c):
    return {p.strip() for p in str(c.get("phim") or "").split(",") if p.strip()}


def build_index(C):
    idx = {}
    for nid, c in C.items():
        for k in char_keys(c.get("ten")):
            idx.setdefault(k, []).append(nid)
    return idx


def has_asset(nid):
    return os.path.isfile(os.path.join(ASSET_DIR, nid + ".py"))


def match_name(name, film, C, idx):
    """-> danh sách NV ứng viên đã sắp theo ưu tiên (cùng phim, hạng)."""
    keys = {norm(name), norm(re.sub(r"\(.*?\)", "", name))}
    keys.discard("")
    cands = {nid for k in keys for nid in idx.get(k, [])}
    if not cands:  # dự phòng: "Hoằng Chân" ~ "Hoàng tử Hoằng Chân" (chỉ cùng phim)
        for k in keys:
            if len(k.split()) < 2:
                continue
            for nid, c in C.items():
                main = norm(re.sub(r"\(.*?\)", "", c.get("ten") or ""))
                if film in films_of(c) and main.endswith(" " + k):
                    cands.add(nid)
    return sorted(cands, key=lambda n: (film not in films_of(C[n]), RANK.get(C[n].get("hang"), 9), n))


def split_names(s):
    s = s or ""
    out, depth, cur = [], 0, ""
    for ch in s:  # tách theo dấu phẩy ngoài ngoặc
        depth += (ch == "(") - (ch == ")")
        if ch == "," and depth == 0:
            out.append(cur); cur = ""
        else:
            cur += ch
    out.append(cur)
    return [x.strip() for x in out if norm(x) not in SKIP_NAMES]


def ev_groups(ev):
    g = ev.get("group")
    if g is None:
        return []
    return list(g) if isinstance(g, list) else [g]


def strip_old(sc):
    old = {g["id"] for g in sc.get("groups", []) if str(g.get("id", "")).startswith(PREFIX)}
    sc["groups"] = [g for g in sc.get("groups", []) if g.get("id") not in old]
    for ev in sc.get("events", []):
        if "group" not in ev or not isinstance(ev["group"], list):
            continue
        keep = [x for x in ev["group"] if x not in old]
        if len(keep) != len(ev["group"]):
            ev["group"] = keep[0] if len(keep) == 1 else keep


def is_land_troop(g):
    u = str(g.get("unit") or "")
    return not (u.startswith("boat_") or u == "elephant" or u.startswith("general")
                or re.fullmatch(r"NV\d+", u) or str(g.get("id", "")).startswith(PREFIX))


def pick_anchor(sc, team):
    gs = [g for g in sc.get("groups", []) if g.get("team") == team]
    for cond in (lambda g: is_land_troop(g) and (g.get("count") or 0) > 0, is_land_troop,
                 lambda g: str(g.get("unit") or "").startswith("general")):
        for g in gs:
            if cond(g):
                return g
    return None


def rear_area(anchor, i, n, width):
    x0, x1, y0, y1 = (list(anchor.get("area") or [0, 0, 0, 0]) + [0, 0, 0, 0])[:4]
    face = anchor.get("facing", 1) or 1
    back = 4 + 2 * i
    xb = (min(x0, x1) - back) if face > 0 else (max(x0, x1) + back)
    xb = max(2.0, min(float(width) - 2.0, xb))
    lo, hi = min(y0, y1), max(y0, y1)
    yc = (lo + hi) / 2 + (i - (n - 1) / 2) * 4
    yc = max(lo, min(hi, yc))
    ya, yb = max(lo, yc - 1), min(hi, yc + 1)
    return [round(xb - 1, 2), round(xb + 1, 2), round(ya, 2), round(yb, 2)]


def is_deadly(ev):
    return ev.get("type") in DEADLY or "frac" in ev


def assign(sc, row, C, idx, report):
    film = sc.get("film") or row.get("phim")
    picked, used = {}, set()
    for team, col in (("A", "chi_huy_viet"), ("B", "chi_huy_dich")):
        lst = []
        for name in split_names(row.get(col)):
            if len(lst) >= MAX_PER_SIDE:
                break
            cands = match_name(name, film, C, idx)
            if not cands:
                report["unmatched"].add(name); continue
            ok = [n for n in cands if has_asset(n) and n not in used]
            if not ok:
                report["no_asset"].add(f"{name} ({cands[0]})"); continue
            used.add(ok[0]); lst.append(ok[0])
        picked[team] = lst
    width = sc.get("width", 420)
    added = []
    for team, lst in picked.items():
        if not lst:
            continue
        anchor = pick_anchor(sc, team)
        if anchor is None:
            report["skipped"].append(f"{sc.get('id')} phe {team}: không có group trên bộ")
            continue
        for i, nid in enumerate(lst):
            gid = f"{PREFIX}{team}_{nid}"
            sc["groups"].append({"id": gid, "team": team, "kit": anchor.get("kit"), "unit": nid, "count": 1,
                                 "rows": 1, "area": rear_area(anchor, i, len(lst), width),
                                 "facing": anchor.get("facing", 1)})
            for ev in sc.get("events", []):
                gs = ev_groups(ev)
                if anchor["id"] in gs and gid not in gs and not is_deadly(ev):
                    ev["group"] = gs + [gid]
            added.append((team, nid, C[nid].get("ten"), anchor["id"]))
    return added


def main():
    dry = "--dry-run" in sys.argv
    B, C = load("battles"), load("characters")
    idx = build_index(C)
    report = {"unmatched": set(), "no_asset": set(), "skipped": []}
    n_ok = n_files = 0
    for path in sorted(glob.glob(os.path.join(ROOT, "battles", "T*_*.json"))):
        with open(path, encoding="utf-8") as f:
            raw = f.read()
        sc = json.loads(raw)
        tid = sc.get("id") or os.path.basename(path).split("_")[0]
        row = B.get(tid)
        if row is None:
            print(f"{tid}: không có trong data/battles.json"); continue
        n_files += 1
        strip_old(sc)
        added = assign(sc, row, C, idx, report)
        if added:
            n_ok += 1
        desc = "; ".join(f"{t}:{n} {ten} ←{a}" for t, n, ten, a in added) or "—"
        print(f"{tid:4} {sc.get('title', '')[:28]:28} | {desc}")
        if not dry:
            out = json.dumps(sc, ensure_ascii=False, indent=1)
            if out != raw:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(out)
    print("\n=== Tóm tắt ===")
    print(f"Trận gắn được tướng: {n_ok}/{n_files}" + (" (dry-run, không ghi file)" if dry else ""))
    print("Tên không khớp:", ", ".join(sorted(report["unmatched"])) or "—")
    print("Khớp nhưng thiếu file tài sản:", ", ".join(sorted(report["no_asset"])) or "—")
    for s in report["skipped"]:
        print("Bỏ qua:", s)


if __name__ == "__main__":
    main()
