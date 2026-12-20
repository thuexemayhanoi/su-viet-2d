"""Generate short lighting tests derived from battle assets. No writes to battles/."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = [
    (1, "morning", "viet_giao", "medium", "Cổ Loa • Buổi sáng"),
    (4, "noon", "viet_xung", "high", "Đường núi • Giữa trưa"),
    (6, "dusk", "viet_voi", "medium", "Rừng • Hoàng hôn"),
    (46, "morning", "dich_thuyen", "low", "Vân Đồn • Biển đảo"),
    (78, "night", "viet_xung", "low", "Hà Hồi • Đuốc đêm"),
    (79, "dawn", "th_sung", "medium", "Ngọc Hồi • Pháo kích"),
]


def sample(n, tod, gid, angle, label):
    s = json.loads(next((ROOT / "battles").glob(f"T{n:02d}_*.json")).read_text())
    g = next(g for g in s["groups"] if g["id"] == gid)
    g["count"] = min(g["count"], 42)
    g["rows"] = min(g.get("rows", 4), 4)
    if n != 46:
        g.update(area=[120, 147, 9, 29], jitter=0.38)
    x = 90 if n == 46 else 133
    events = [{"t": 0, "type": "order", "group": gid, "to": [x + 16, 20], "run": True}]
    if n == 79:
        events += [{"t": 0.75, "type": "cannon", "group": gid}]
        g.update(count=8, rows=2)
    props = (
        [{"type": "torch", "x": X, "z": 12, "h": 2.4} for X in (126, 137, 146)]
        if n == 78
        else []
    )
    beat = {"t": 0, "angle": angle, "group": gid, "pan": [-1, 2]}
    if n == 46:
        beat.update(zoom=1.38)
    if n == 6:
        beat.update(zoom=2.6)
    if n == 4:
        beat.update(zoom=2.48, height=10, anchor=0.66)
    if n == 79:
        beat.update(zoom=4.3, height=4, anchor=0.64)
    return {
        "id": f"QA_{s['setting']}",
        "setting": s["setting"],
        "preset": s["preset"],
        "time_of_day": tod,
        "seed": s.get("seed", n),
        "duration": 2.5,
        "width": s["width"],
        "groups": [g],
        "props": props,
        "events": events,
        "camera": [[0, [x, 20, 1]]],
        "fade": [[0, 1], [0.17, 0], [2.33, 0], [2.5, 1]],
        "captions": [{"t": 0, "dur": 2.5, "text": f"{s['setting']}  /  {label}"}],
        "cinematic": {"version": 3, "beats": [beat]},
    }


if __name__ == "__main__":
    folder = ROOT / "out" / "scenes"
    folder.mkdir(exist_ok=True, parents=True)
    for case in CASES:
        scene = sample(*case)
        (folder / (scene["id"] + ".json")).write_text(
            json.dumps(scene, ensure_ascii=False, indent=2)
        )
