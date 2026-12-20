# -*- coding: utf-8 -*-
"""Dựng hàng loạt nhân vật, đạo cụ, con vật, phương tiện và bối cảnh bằng Claude API.

Với mỗi món trong series bible:
  1. Claude viết một module Python vẽ món đó bằng cairo (theo đúng quy ước của engine/rig.py).
  2. Script chạy thử module, render ảnh xem trước (nhiều tư thế, biểu cảm, khẩu hình).
  3. Claude xem ảnh và chấm theo bảng mục tiêu chất lượng; hạng mục nào dưới mục tiêu thì tự sửa code, render lại.
  4. Đạt mục tiêu (hoặc hết số vòng) thì lưu engine/assets/<loại>/<ID>.py + out/previews/<ID>.png.

Tiến độ ghi ở bible/assets_progress.json: chạy lại lệnh sẽ bỏ qua món đã đạt, nên dừng giữa chừng không mất gì.

Cài:   pip install anthropic pycairo
Khóa:  export ANTHROPIC_API_KEY=sk-ant-...

Ví dụ:
  python tools/claude_build_assets.py --type characters --rank A --limit 3          # thử 3 vai chính trước
  python tools/claude_build_assets.py --type characters --ids NV093,NV149           # Trần Hưng Đạo, Quang Trung
  python tools/claude_build_assets.py --type all --workers 4                         # chạy hết 254 món + 76 bối cảnh
  python tools/claude_build_assets.py --type settings --rounds 3 --model claude-opus-5-5
  python tools/claude_build_assets.py --dry-run --type all                           # chỉ đếm việc, không gọi API
"""
import argparse, base64, concurrent.futures as cf, importlib.util, json, os, re, sys, threading, time, traceback

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
ASSETS = os.path.join(ROOT, "engine", "assets")
PREV = os.path.join(ROOT, "out", "previews")
PROGRESS = os.path.join(ROOT, "bible", "assets_progress.json")
SPEND = os.path.join(ROOT, "bible", "api_spend.json")   # sổ chi phí API cộng dồn, không bao giờ ghi đè
LOCK = threading.Lock()

# giá USD / 1 triệu token: (vào, ra, ghi cache 1 giờ, đọc cache)
PRICES = {
    "claude-opus-5-5": (4.00, 20.00, 8.00, 0.20),
    "claude-sonnet-5-5": (2.00, 10.00, 4.00, 0.10),
    "claude-haiku-5-5": (0.10, 0.50, 0.20, 0.01),
}
SPENT = [0.0]          # tổng USD đã tiêu (kể cả các lần chạy trước, đọc từ tiến độ)
BUDGET = [float("inf")]


class BudgetExceeded(Exception):
    pass


def add_spend(c):
    """Cộng c USD vào sổ chi phí dưới khóa file, để nhiều tiến trình chạy song song không ghi đè nhau."""
    import fcntl
    with open(SPEND + ".lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        cur = json.load(open(SPEND))["usd"] if os.path.exists(SPEND) else 0.0
        cur += c
        with open(SPEND, "w", encoding="utf-8") as f:
            json.dump({"usd": round(cur, 4)}, f)
    return cur


def cost_of(model, use):
    pin, pout, pcw, pcr = PRICES.get(model, PRICES["claude-opus-5-5"])
    cw = getattr(use, "cache_creation_input_tokens", 0) or 0
    cr = getattr(use, "cache_read_input_tokens", 0) or 0
    return (use.input_tokens * pin + use.output_tokens * pout + cw * pcw + cr * pcr) / 1e6

# bảng mục tiêu của người dùng (điểm /10), áp dụng theo loại món
TARGETS = {
    "characters": {"Khuôn mặt nhân vật": 7, "Hình thể, trang phục": 7, "Biểu cảm, diễn xuất": 7,
                   "Chuyển động cơ thể": 7, "Khẩu hình tiếng Việt": 7, "Ánh sáng, bóng đổ": 7},
    "props":      {"Nội thất, đạo cụ": 7, "Ánh sáng, bóng đổ": 7},
    "animals":    {"Hình thể, trang phục": 7, "Chuyển động cơ thể": 7, "Ánh sáng, bóng đổ": 7},
    "settings":   {"Kiến trúc phim trường": 7, "Cây cối, thiên nhiên": 7, "Nội thất, đạo cụ": 7, "Ánh sáng, bóng đổ": 7},
}

CONTRACTS = {
    "characters": '''Module phải có:
META = {"id": ..., "ten": ..., "height": 1.0}          # height: tỉ lệ chiều cao so với người thường
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="X"):
    """view="full": toàn thân, gốc tọa độ ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1 của chu kỳ động tác.
       view="bust": cận cảnh nửa người cho cảnh thoại, gốc ở giữa ngực, đầu cao khoảng 60 đơn vị,
       expr: neutral | angry | determined | sad | shout | smile | fear
       mouth (khẩu hình tiếng Việt): X (ngậm: m, b, p) | A (a, ă, â) | E (e, ê) | I (i, y) | O (o, ô, ơ) | U (u, ư) | F (ph, v)."""''',
    "props": '''Module phải có:
META = {"id": ..., "ten": ..., "length_m": ..., "kind": "weapon" | "vehicle" | "prop"}
def draw(ctx, kit, anim="idle", ph=0.0, state="normal"):
    """gốc tọa độ ở chỗ cầm tay (vũ khí) hoặc điểm chạm đất/mặt nước (phương tiện, đạo cụ), hướng sang phải,
       100 đơn vị = 1,8 m. state: normal | burning | broken (nếu hợp lý)."""''',
    "animals": '''Module phải có:
META = {"id": ..., "ten": ..., "height_m": ...}
def draw(ctx, kit, anim="walk", ph=0.0, rider=None):
    """gốc ở điểm chạm đất, quay mặt sang phải, 100 đơn vị = 1,8 m.
       anim: idle | walk | run | attack | die | dead ; ph: pha 0..1. rider: hàm vẽ người cưỡi hoặc None
       (nếu có, gọi rider(ctx) sau khi translate tới chỗ ngồi)."""''',
    "settings": '''Module phải có:
META = {"id": ..., "ten": ..., "layers": ["sky", "far", "mid", "near"]}
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """vẽ bối cảnh 2D phong cách cắt giấy có chiều sâu, khung W x H pixel.
       layer: sky | far | mid | near | all ; cam_x: độ lệch máy quay (m) để làm thị sai: far dịch 5%, mid 25%, near 100%.
       tod: dawn | morning | noon | dusk | night (đổi màu trời, hướng nắng, độ dài bóng).
       Lớp near để trống khoảng giữa dưới (40–90% chiều cao) cho nhân vật đứng."""''',
}

STYLE = """Phong cách series "Sử Việt 2D": hoạt hình 2D kiểu cắt giấy (cutout) vẽ hoàn toàn bằng code cairo,
nét viền nâu sẫm, mảng màu phẳng có bóng đổ và ánh sáng rõ ràng (một nguồn sáng chính theo giờ trong ngày,
mặt tối đổ khối, bóng dưới chân), chi tiết lịch sử Việt Nam đúng thời kỳ, không máu me, không chữ Latin trên trang phục.
Nhân vật Việt và phương Bắc khác nhau rõ ở trang phục, mũ, màu cờ (lấy màu từ kit). Khuôn mặt có mắt, lông mày,
mũi, miệng, râu tóc riêng để khán giả nhận ra từng nhân vật; biểu cảm đọc được ở cỡ nhỏ.
Chỉ dùng thư viện chuẩn Python, math và cairo (pycairo). Không đọc file, không mạng, không random toàn cục
(nếu cần ngẫu nhiên, dùng random.Random(seed) cố định). Hàm phải chạy dưới 50 ms mỗi lần vẽ."""


def load_json(name):
    with open(os.path.join(ROOT, "data", name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def items_for(kind, args):
    chars, weapons, animals, settings, kits = (load_json(n) for n in ("characters", "weapons", "animals", "settings", "kits"))
    out = []
    if kind in ("characters", "all"):
        for k, v in chars.items():
            if args.rank and v.get("hang") not in args.rank.split(","):
                continue
            out.append(("characters", k, v))
    if kind in ("props", "all"):
        for k, v in weapons.items():
            out.append(("props", k, v))
        for k, v in animals.items():
            if v.get("loai") == "Phương tiện":
                out.append(("props", k, v))
    if kind in ("animals", "all"):
        for k, v in animals.items():
            if v.get("loai") != "Phương tiện":
                out.append(("animals", k, v))
    if kind in ("settings", "all"):
        for k, v in settings.items():
            out.append(("settings", k, v))
    if args.ids:
        want = set(args.ids.split(","))
        out = [x for x in out if x[1] in want]
    return out, kits


def kit_for(kind, row, kits):
    kid = (row.get("kit") or "").strip()
    if kid in kits:
        return kits[kid]
    return kits.get("K15")


# ------------------------------------------------------------------ render xem trước
def import_module(path):
    spec = importlib.util.spec_from_file_location("asset_" + os.path.basename(path)[:-3], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def preview(kind, path, kit, png):
    import cairo
    mod = import_module(path)
    W, H = 1600, 900
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(0.86, 0.82, 0.72); ctx.paint()
    t0 = time.time()
    if kind == "characters":
        for i, (anim, ph) in enumerate((("idle", 0.2), ("walk", 0.25), ("run", 0.6), ("attack", 0.45), ("die", 0.6))):
            ctx.save(); ctx.translate(110 + i * 150, 330); ctx.scale(1.4, 1.4)
            mod.draw(ctx, kit, anim, ph, view="full"); ctx.restore()
        for i, ex in enumerate(("neutral", "angry", "determined", "sad", "shout", "smile", "fear")):
            ctx.save(); ctx.translate(110 + i * 215, 560); ctx.scale(1.6, 1.6)
            mod.draw(ctx, kit, "idle", 0.0, view="bust", expr=ex, mouth="A" if ex == "shout" else "X"); ctx.restore()
        for i, m in enumerate(("X", "A", "E", "I", "O", "U", "F")):
            ctx.save(); ctx.translate(110 + i * 215, 800); ctx.scale(1.1, 1.1)
            mod.draw(ctx, kit, "idle", 0.0, view="bust", expr="neutral", mouth=m); ctx.restore()
    elif kind in ("props", "animals"):
        for i, (anim, ph) in enumerate((("idle", 0.0), ("walk", 0.25), ("run", 0.5), ("attack", 0.5))):
            ctx.save(); ctx.translate(200 + (i % 2) * 700, 380 + (i // 2) * 420)
            meta = getattr(mod, "META", {})
            L = float(meta.get("length_m") or meta.get("height_m") or 2.0)
            s = min(2.5, 3.0 / max(0.3, L))
            ctx.scale(s, s)
            mod.draw(ctx, kit, anim, ph); ctx.restore()
    else:
        for i, tod in enumerate(("morning", "dusk")):
            sub = cairo.ImageSurface(cairo.FORMAT_RGB24, 1280, 720)
            c2 = cairo.Context(sub)
            mod.draw(c2, 1280, 720, 2.0, 0.0, "all", tod)
            ctx.save(); ctx.translate(20 + i * 790, 220); ctx.scale(0.6, 0.6)
            ctx.set_source_surface(sub, 0, 0); ctx.paint(); ctx.restore()
    ms = (time.time() - t0) * 1000
    surf.write_to_png(png)
    return ms


# ------------------------------------------------------------------ Claude
def client():
    import anthropic
    key = os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("CLAUDE_API_KEY")
    return anthropic.Anthropic(api_key=key, base_url="https://api.anthropic.com", max_retries=4)


def system_blocks():
    rig = open(os.path.join(ROOT, "engine", "rig.py"), encoding="utf-8").read()
    text = (STYLE + "\n\nĐây là engine/rig.py hiện tại để bạn theo đúng quy ước tọa độ, màu kit và hàm tiện ích "
            "(bạn có thể import: from engine.rig import _seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE):\n\n"
            "```python\n" + rig + "\n```")
    return [{"type": "text", "text": text, "cache_control": {"type": "ephemeral", "ttl": "1h"}}]


TASK_BUDGET = 40000
THINK_NOTE = ("\n\nCách làm: lên kế hoạch ngắn (vài dòng) rồi viết code ngay; đừng nháp toàn bộ code trong phần suy nghĩ. "
              "Toàn bộ câu trả lời (suy nghĩ + code) phải gọn trong khoảng 40 nghìn token; module nên dưới 900 dòng.")


def ask(cl, model, system, content, effort="medium", max_tokens=64000):
    import anthropic
    for attempt in range(5):
        with LOCK:
            if os.path.exists(SPEND):
                SPENT[0] = json.load(open(SPEND))["usd"]
            if SPENT[0] >= BUDGET[0]:
                raise BudgetExceeded(f"đã tiêu {SPENT[0]:.2f} USD, chạm ngân sách {BUDGET[0]:.2f}")
        try:
            with cl.beta.messages.stream(model=model, max_tokens=max_tokens, system=system,
                                         betas=["task-budgets-2026-03-13"],
                                         output_config={"effort": effort,
                                                        "task_budget": {"type": "tokens", "total": TASK_BUDGET}},
                                         messages=[{"role": "user", "content": content}]) as st:
                msg = st.get_final_message()
            c = cost_of(model, msg.usage)
            with LOCK:
                SPENT[0] = add_spend(c)
            text = "".join(b.text for b in msg.content if b.type == "text")
            os.makedirs(os.path.join(ROOT, "out", "logs"), exist_ok=True)
            with open(os.path.join(ROOT, "out", "logs", f"{int(time.time()*1000)}_{model}.txt"), "w", encoding="utf-8") as f:
                f.write(f"stop={msg.stop_reason} usage={msg.usage}\n\n{text}")
            if msg.stop_reason != "end_turn":
                print(f"   {model}: stop_reason={msg.stop_reason}, ra {msg.usage.output_tokens} token, chữ {len(text)} ký tự",
                      flush=True)
            return text, msg.usage, c
        except (anthropic.BadRequestError, anthropic.AuthenticationError, anthropic.PermissionDeniedError):
            raise
        except Exception as e:      # quá tải / giới hạn tốc độ: chờ rồi thử lại
            wait = 10 * (attempt + 1)
            print(f"   API lỗi ({type(e).__name__}), thử lại sau {wait}s", flush=True)
            time.sleep(wait)
    raise RuntimeError("API lỗi 5 lần liên tiếp")


def extract_code(text):
    m = re.findall(r"```(?:python|py)\n(.*?)```", text, re.S)
    return max(m, key=len) if m else None


def build_prompt(kind, iid, row, kit):
    return (f"Hãy viết module Python vẽ món sau cho series.\nLoại: {kind}\nID: {iid}\n"
            f"Dữ liệu trong series bible:\n{json.dumps(row, ensure_ascii=False, indent=1)}\n"
            f"Quân phục (kit) dùng khi vẽ thử:\n{json.dumps(kit, ensure_ascii=False)}\n\n{CONTRACTS[kind]}\n\n"
            f"Mục tiêu chất lượng (điểm /10, chấm trên ảnh render): {json.dumps(TARGETS[kind], ensure_ascii=False)}\n"
            "Trả về đúng một khối ```python``` chứa toàn bộ module, không giải thích dài." + THINK_NOTE)


def review_prompt(kind, code, err, ms):
    head = ("Ảnh đính kèm là bản render thử module của bạn. " if not err else
            f"Module lỗi khi chạy:\n```\n{err[-3000:]}\n```\n")
    return (head + f"Thời gian vẽ: {ms:.0f} ms (giới hạn 50 ms mỗi lần vẽ).\n"
            f"Chấm từng hạng mục theo thang 10 so với mục tiêu {json.dumps(TARGETS[kind], ensure_ascii=False)}, "
            "thật khắt khe như một đạo diễn phim hoạt hình. Trả lời theo đúng mẫu:\n"
            '```json\n{"scores": {"<hạng mục>": <điểm>, ...}, "issues": ["..."]}\n```\n'
            "Nếu có hạng mục dưới mục tiêu hoặc có lỗi, hãy viết lại TOÀN BỘ module đã sửa trong một khối ```python```. "
            "Nếu tất cả đã đạt, không cần khối python." + THINK_NOTE + "\n\nCode hiện tại:\n```python\n" + code + "\n```")


def parse_scores(text):
    m = re.search(r"```json\n(.*?)```", text, re.S)
    try:
        return json.loads(m.group(1)) if m else {}
    except Exception:
        return {}


LOW_MIN = 5   # món khó: chấm hết các vòng vẫn dưới mục tiêu thì nhận nếu mọi tiêu chí >= 5 (người dùng đồng ý: "5 đến 10 là được")


def passed(kind, scores, low=False):
    sc = scores.get("scores", {})
    return bool(sc) and all(float(sc.get(k, 0)) >= (LOW_MIN if low else v) for k, v in TARGETS[kind].items())


def save_progress(iid, rec):
    import fcntl
    with LOCK, open(PROGRESS + ".lock", "w") as lk:     # khóa cả giữa các tiến trình chạy song song
        fcntl.flock(lk, fcntl.LOCK_EX)
        prog = json.load(open(PROGRESS, encoding="utf-8")) if os.path.exists(PROGRESS) else {}
        prog[iid] = rec
        with open(PROGRESS + ".tmp", "w", encoding="utf-8") as f:
            json.dump(prog, f, ensure_ascii=False, indent=1)
        os.replace(PROGRESS + ".tmp", PROGRESS)


def run_item(cl, system, kind, iid, row, kit, args):
    hero = kind == "characters" and row.get("hang") == "A"
    model = args.hero_model if hero else args.model
    effort = args.hero_effort if hero else args.effort
    os.makedirs(os.path.join(ASSETS, kind), exist_ok=True)
    os.makedirs(PREV, exist_ok=True)
    path = os.path.join(ASSETS, kind, f"{iid}.py")
    png = os.path.join(PREV, f"{iid}.png")
    tokens, cost = [0, 0], [0.0]
    scores, ok, good, issues = {}, False, None, []

    def call(content):
        text, use, c = ask(cl, model, system, content, effort)
        tokens[0] += use.input_tokens; tokens[1] += use.output_tokens; cost[0] += c
        return text

    improving = getattr(args, "improve", False) and os.path.exists(path)
    old_code = open(path, encoding="utf-8").read() if os.path.exists(path) else None
    _pr = json.load(open(PROGRESS, encoding="utf-8")).get(iid, {}) if os.path.exists(PROGRESS) else {}
    director_note = _pr.get("opus_duyet", {}).get("loi", "") if _pr.get("opus_duyet", {}).get("ket_luan") == "loi" else ""   # bản cũ, để trả lại nếu dựng mới hỏng
    best = [None, -1]                     # (code, tổng điểm) của bản chạy được có điểm cao nhất

    def note(c, sc):
        tot = sum(v for v in sc.get("scores", {}).values() if isinstance(v, (int, float)))
        if sc.get("scores") and tot > best[1]:
            best[0], best[1] = c, tot
            scores.clear(); scores.update(sc)

    try:
        if improving:
            code = open(path, encoding="utf-8").read()
        else:
            code = extract_code(call(build_prompt(kind, iid, row, kit)))
        for rnd in range(args.rounds + 1):
            if not code:
                break
            with open(path, "w", encoding="utf-8") as f:
                f.write(code)
            err, ms = None, 0.0
            try:
                ms = preview(kind, path, kit, png)
                good = code
            except Exception:
                err = traceback.format_exc()
            if rnd == args.rounds and not err:
                if improving:             # chấm bản cuối để so với các bản trước, không viết code mới
                    sc = parse_scores(call([
                        {"type": "image", "source": {"type": "base64", "media_type": "image/png",
                                                     "data": base64.b64encode(open(png, "rb").read()).decode()}},
                        {"type": "text", "text": review_prompt(kind, code, None, ms).replace(
                            "Nếu có hạng mục dưới mục tiêu hoặc có lỗi, hãy viết lại TOÀN BỘ module đã sửa trong một khối ```python```. ",
                            "Lần này CHỈ chấm điểm, KHÔNG viết code. ")}]))
                    note(code, sc)
                break
            rv = review_prompt(kind, code, err, ms)
            if improving and rnd == 0 and director_note:
                rv = ("Đạo diễn (Opus) đã duyệt ảnh bản hiện tại và ghi lỗi phải sửa: " + director_note +
                      "\nKhi viết lại, sửa đúng các lỗi này trước tiên.\n\n" + rv)
            content = [{"type": "text", "text": rv}]
            if not err:
                content.insert(0, {"type": "image", "source": {"type": "base64", "media_type": "image/png",
                                                                "data": base64.b64encode(open(png, "rb").read()).decode()}})
            text = call(content)
            if not err:
                sc = parse_scores(text)
                note(code, sc)
                if passed(kind, sc):
                    ok = True
                    break
            new = extract_code(text)
            if not new:
                break
            code = new
    except BudgetExceeded as e:
        issues.append(f"dừng giữa chừng: {e}")
    if best[0]:
        good = best[0]                    # giữ bản đã chấm có tổng điểm cao nhất (điểm ghi vào tiến độ khớp với file)
    # chỉ giữ code chạy được: bản lỗi không được để lại trong engine/assets
    if good:
        with open(path, "w", encoding="utf-8") as f:
            f.write(good)
        try:
            preview(kind, path, kit, png)
        except Exception:
            good = None
    old_rec = json.load(open(PROGRESS, encoding="utf-8")).get(iid, {}) if os.path.exists(PROGRESS) else {}
    old_tot = sum(v for v in old_rec.get("scores", {}).values() if isinstance(v, (int, float)))
    if old_code is not None and good and not improving and old_tot > best[1] >= 0 and old_rec.get("file"):
        with open(path, "w", encoding="utf-8") as f:
            f.write(old_code)                 # bản mới điểm thấp hơn bản cũ: giữ bản cũ
        print(f"[giữ bản cũ] {iid}: bản mới {best[1]} điểm < bản cũ {old_tot}", flush=True)
        return old_rec
    if not good and old_code is not None:
        with open(path, "w", encoding="utf-8") as f:
            f.write(old_code)                 # dựng lại không ra bản chạy được: giữ nguyên bản cũ
        old = json.load(open(PROGRESS, encoding="utf-8")).get(iid, {}) if os.path.exists(PROGRESS) else {}
        print(f"[giữ bản cũ] {iid}: dựng lại không ra bản chạy được", flush=True)
        return old
    if not good:
        ok = False
        if os.path.exists(path):
            os.remove(path)
        issues.append("không có bản code chạy được")
    low = False
    if good and not ok and passed(kind, scores, low=True):
        ok = low = True                   # đạt theo ngưỡng hạ cho món khó
    rec = {"kind": kind, "ten": row.get("ten"), "ok": ok, "nguong": (LOW_MIN if low else 7) if ok else None, "scores": scores.get("scores", {}),
           "issues": scores.get("issues", []) + issues, "model": model, "effort": effort, "tokens": tokens,
           "cost_usd": round(cost[0], 4), "file": os.path.relpath(path, ROOT) if good else None}
    save_progress(iid, rec)
    flag = "ĐẠT" if ok else "chưa đạt"
    print(f"[{flag}] {iid} {row.get('ten')}  điểm={rec['scores']}  {cost[0]:.3f} USD  "
          f"(tổng {SPENT[0]:.2f}/{BUDGET[0]:.0f})", flush=True)
    return rec


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--type", default="characters", choices=["characters", "props", "animals", "settings", "all"])
    ap.add_argument("--ids", help="danh sách ID, ngăn bằng dấu phẩy")
    ap.add_argument("--rank", help="chỉ nhân vật hạng A, B, C (vd A hoặc A,B)")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--rounds", type=int, default=2, help="số vòng chấm–sửa tối đa mỗi món")
    ap.add_argument("--model", default="claude-haiku-5-5", help="model cho món thường")
    ap.add_argument("--effort", default="high", help="effort cho món thường")
    ap.add_argument("--hero-model", default="claude-opus-5-5", help="model cho vai chính hạng A")
    ap.add_argument("--hero-effort", default="high", help="effort cho vai chính hạng A")
    ap.add_argument("--budget", type=float, default=48.0, help="trần chi phí USD cộng dồn mọi lần chạy")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--redo", action="store_true", help="làm lại cả món đã đạt")
    ap.add_argument("--improve", action="store_true", help="sửa tiếp từ file tài sản đang có thay vì viết lại từ đầu; giữ bản điểm cao nhất")
    ap.add_argument("--skip-tried", action="store_true", help="bỏ qua món đã thử (đạt hoặc chưa)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    items, kits = items_for(a.type, a)
    prog = json.load(open(PROGRESS, encoding="utf-8")) if os.path.exists(PROGRESS) else {}
    todo = [x for x in items if a.redo or not prog.get(x[1], {}).get("ok")]
    if a.skip_tried and not a.redo:
        todo = [x for x in todo if x[1] not in prog]
    if a.limit:
        todo = todo[: a.limit]
    print(f"{len(items)} món thuộc loại '{a.type}', cần làm {len(todo)} món "
          f"(đã đạt {sum(1 for x in items if prog.get(x[1], {}).get('ok'))}).")
    if a.dry_run or not todo:
        return
    if not (os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("CLAUDE_API_KEY")):
        sys.exit("Thiếu ANTHROPIC_API_KEY hoặc CLAUDE_API_KEY")
    SPENT[0] = json.load(open(SPEND))["usd"] if os.path.exists(SPEND) else sum(v.get("cost_usd", 0) for v in prog.values())
    BUDGET[0] = a.budget
    if SPENT[0] >= a.budget:
        sys.exit(f"Đã tiêu {SPENT[0]:.2f} USD, chạm ngân sách {a.budget:.2f} USD")
    cl, system = client(), system_blocks()
    with cf.ThreadPoolExecutor(a.workers) as ex:
        futs = [ex.submit(run_item, cl, system, k, i, r, kit_for(k, r, kits), a) for k, i, r in todo]
        for f in cf.as_completed(futs):
            try:
                f.result()
            except Exception as e:
                print("lỗi:", e, flush=True)
    prog = json.load(open(PROGRESS, encoding="utf-8"))
    ok = sum(1 for v in prog.values() if v.get("ok"))
    tin = sum(v["tokens"][0] for v in prog.values()); tout = sum(v["tokens"][1] for v in prog.values())
    print(f"Tổng: {ok}/{len(prog)} món đạt mục tiêu. Token đã dùng: vào {tin:,}, ra {tout:,}. "
          f"Chi phí API cộng dồn {SPENT[0]:.2f} USD. Ảnh xem trước: out/previews/")


if __name__ == "__main__":
    main()
