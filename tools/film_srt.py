# -*- coding: utf-8 -*-
"""Chia lời thoại cho TTS và dựng/kiểm phụ đề SRT tiếng Việt cho tools/film_build.py.

Không gọi engine, không gọi TTS: chỉ xử lý văn bản và mốc thời gian (giây).
- tts_pieces(text): tách một cue dài thành các câu/đoạn ngắn để VieNeu đọc từng phần
  (thời điểm từng câu dùng lại cho phụ đề, đồng bộ tốt hơn chia đều cả cue).
- subtitle_blocks(text): chia một câu thành các khối phụ đề ≤ 2 dòng × 42 ký tự.
- build_srt(timed_cues): từ mốc thật của từng đoạn giọng → danh sách khối SRT không chồng nhau.
- parse_srt / check_srt: đọc lại file và kiểm lỗi (QA).
"""
import math
import re
import unicodedata

MAX_LINE = 42
MAX_LINES = 2
GAP_HOLD = 0.25        # giữ phụ đề thêm tối đa chừng này giây vào khoảng lặng sau câu
CUE_HOLD = 0.45        # giữ khối cuối của một cue thêm chừng này giây nếu chưa tới câu sau
MIN_BLOCK = 0.8        # khối ngắn hơn được kéo dài vào khoảng lặng phía sau (nếu còn chỗ)

_SENT = re.compile(r"(?<=[.!?…])[\"”’)]*\s+")
_CLAUSE = re.compile(r"(?<=[,;:])\s+")


def nfc(s):
    return unicodedata.normalize("NFC", s or "").strip()


def clen(s):
    """số ký tự hiển thị (NFC)."""
    return len(unicodedata.normalize("NFC", s))


def split_sentences(text):
    t = re.sub(r"\s+", " ", nfc(text))
    return [p.strip() for p in _SENT.split(t) if p.strip()]


def _split_long(s, max_chars):
    """cắt câu quá dài ở dấu phẩy/chấm phẩy gần giữa nhất; không có thì ở khoảng trắng gần giữa."""
    if clen(s) <= max_chars:
        return [s]
    mid = clen(s) / 2
    cuts = [m.start() for m in _CLAUSE.finditer(s)]
    if not cuts:
        cuts = [m.start() for m in re.finditer(r"\s+", s)]
    if not cuts:
        return [s]
    k = min(cuts, key=lambda c: abs(c - mid))
    a, b = s[:k].strip(), s[k:].strip()
    if not a or not b:
        return [s]
    return _split_long(a, max_chars) + _split_long(b, max_chars)


def tts_pieces(text, max_chars=180, min_chars=28):
    """các đoạn để đọc riêng: theo câu; câu dài > max_chars cắt ở dấu phẩy; câu quá ngắn gộp với câu sau."""
    out = []
    for s in split_sentences(text):
        out.extend(_split_long(s, max_chars))
    merged = []
    for p in out:
        if merged and (clen(merged[-1]) < min_chars) and clen(merged[-1]) + 1 + clen(p) <= max_chars:
            merged[-1] = merged[-1] + " " + p
        else:
            merged.append(p)
    if len(merged) > 1 and clen(merged[-1]) < min_chars and clen(merged[-2]) + 1 + clen(merged[-1]) <= max_chars:
        last = merged.pop()
        merged[-1] = merged[-1] + " " + last
    return merged or ([nfc(text)] if nfc(text) else [])


def wrap(text, width=MAX_LINE):
    """ngắt dòng cân bằng: số dòng tối thiểu, các dòng dài gần bằng nhau, mỗi dòng ≤ width."""
    words = nfc(text).split()
    if not words:
        return []
    if clen(" ".join(words)) <= width:
        return [" ".join(words)]
    # số dòng tối thiểu theo cách xếp tham lam
    lines, cur = [], ""
    for w in words:
        if cur and clen(cur) + 1 + clen(w) > width:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w) if cur else w
    lines.append(cur)
    n = len(lines)
    if n == 2:  # chọn điểm ngắt cân bằng nhất mà cả hai dòng ≤ width
        best = None
        for i in range(1, len(words)):
            a, b = " ".join(words[:i]), " ".join(words[i:])
            if clen(a) <= width and clen(b) <= width:
                score = abs(clen(a) - clen(b)) - (6 if a.endswith((",", ";", ":")) else 0)
                if words[i - 1][:1].isupper() and words[i][:1].isupper():
                    score += 12          # không tách tên riêng nhiều âm tiết (Đại | La, Ngô | Quyền)
                if best is None or score < best[0]:
                    best = (score, [a, b])
        if best:
            return best[1]
    return lines


def subtitle_blocks(text, max_line=MAX_LINE, max_lines=MAX_LINES):
    """chia một đoạn văn thành các khối phụ đề, mỗi khối ≤ max_lines dòng × max_line ký tự."""
    blocks = []
    for sent in split_sentences(text):
        if len(wrap(sent, max_line)) <= max_lines:
            blocks.append(sent)
        else:
            blocks.extend(_dp_blocks(sent.split(), max_line, max_lines))
    return blocks


def _dp_blocks(words, max_line, max_lines):
    """chia câu dài thành ít khối nhất có thể, độ dài đều, ưu tiên ngắt sau dấu phẩy/chấm phẩy (quy hoạch động)."""
    n = len(words)
    cap = max_line * max_lines
    total = clen(" ".join(words))
    kmin = max(2, math.ceil(total / 66))      # khối ~55–66 ký tự dễ đọc trên điện thoại hơn khối đầy 84
    ideal = total / kmin
    INF = float("inf")
    best = [INF] * (n + 1)
    back = [0] * (n + 1)
    best[0] = 0.0
    for j in range(1, n + 1):
        for i in range(j - 1, -1, -1):
            txt = " ".join(words[i:j])
            L = clen(txt)
            if L > cap + max_line:          # chắc chắn quá dài, dừng lùi i
                break
            if len(wrap(txt, max_line)) > max_lines:
                continue
            c = 1.0 + 4.0 * ((L - ideal) / ideal) ** 2
            if j < n and not words[j - 1].endswith((",", ";", ":", "–", "-")):
                c += 2.5
            if L < 14:
                c += 6.0
            if best[i] + c < best[j]:
                best[j], back[j] = best[i] + c, i
    if best[n] == INF:                       # một từ dài bất thường: trả nguyên câu, QA sẽ báo
        return [" ".join(words)]
    cuts, j = [], n
    while j > 0:
        cuts.append((back[j], j)); j = back[j]
    return [" ".join(words[a:b]) for a, b in reversed(cuts)]


def _weight(s):
    return max(1, clen(s.replace(" ", "")))


def build_srt(timed_cues, max_line=MAX_LINE, max_lines=MAX_LINES):
    """timed_cues: [{"pieces": [{"text", "start", "end"} ...]} ...] theo giây thật trên phim (đã sắp xếp hoặc chưa).
    Trả về [{"start", "end", "lines": [...]}] không chồng nhau, theo mốc thật của từng câu đã đọc."""
    pieces = []
    for c in timed_cues:
        ps = c.get("pieces") or []
        for j, p in enumerate(ps):
            pieces.append({"text": p["text"], "start": float(p["start"]), "end": float(p["end"]),
                           "last": j == len(ps) - 1})
    pieces.sort(key=lambda p: p["start"])
    out = []
    for i, p in enumerate(pieces):
        nxt = pieces[i + 1]["start"] if i + 1 < len(pieces) else p["end"] + 5.0
        hold = CUE_HOLD if p["last"] else GAP_HOLD
        end_limit = max(p["end"], min(nxt - 0.04, p["end"] + hold))
        texts = subtitle_blocks(p["text"], max_line, max_lines)
        tot = sum(_weight(t) for t in texts)
        t = p["start"]
        span = max(0.01, p["end"] - p["start"])
        for k, txt in enumerate(texts):
            dur = span * _weight(txt) / tot
            s, e = t, t + dur
            if k == len(texts) - 1:
                e = end_limit
            out.append({"start": s, "end": e, "lines": wrap(txt, max_line)})
            t += dur
    # kéo dài khối quá ngắn vào khoảng lặng phía sau; cắt chỗ chồng (nếu có) cho chắc chắn
    for i, b in enumerate(out):
        nxt = out[i + 1]["start"] if i + 1 < len(out) else b["end"] + 5.0
        if b["end"] - b["start"] < MIN_BLOCK:
            b["end"] = min(nxt - 0.02, b["start"] + MIN_BLOCK)
        if b["end"] > nxt:
            b["end"] = nxt
        b["start"] = round(b["start"], 3)
        b["end"] = round(max(b["end"], b["start"] + 0.04), 3)
    for a, b in zip(out, out[1:]):      # làm tròn có thể gây chồng 1 ms
        if b["start"] < a["end"]:
            a["end"] = b["start"]
    return out


def ts(sec):
    ms = int(round(max(0.0, sec) * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def to_srt(blocks):
    parts = []
    for i, b in enumerate(blocks, 1):
        parts.append(f"{i}\n{ts(b['start'])} --> {ts(b['end'])}\n" + "\n".join(b["lines"]) + "\n")
    return "\n".join(parts)


_TS = re.compile(r"(\d+):(\d\d):(\d\d)[,.](\d{3})")


def _sec(s):
    m = _TS.fullmatch(s.strip())
    if not m:
        raise ValueError(f"mốc thời gian sai: {s!r}")
    h, mi, se, ms = map(int, m.groups())
    return h * 3600 + mi * 60 + se + ms / 1000


def parse_srt(text):
    blocks = []
    for chunk in re.split(r"\n\s*\n", text.replace("\r\n", "\n").strip()):
        rows = chunk.strip().split("\n")
        if not rows or not rows[0].strip():
            continue
        if len(rows) < 3:
            raise ValueError(f"khối SRT thiếu dòng: {chunk[:60]!r}")
        idx = int(rows[0].strip())
        a, b = [x.strip() for x in rows[1].split("-->")]
        blocks.append({"index": idx, "start": _sec(a), "end": _sec(b), "lines": rows[2:]})
    return blocks


def check_srt(blocks, max_line=MAX_LINE, max_lines=MAX_LINES, cps_warn=22.0, cps_fail=30.0):
    """kiểm cấu trúc phụ đề. Trả về {"errors": [...], "warnings": [...], "stats": {...}}."""
    errors, warnings = [], []
    prev_end, prev_idx = -1.0, 0
    cps_max = 0.0
    for b in blocks:
        if b["index"] != prev_idx + 1:
            errors.append(f"#{b['index']}: số thứ tự không liên tục")
        prev_idx = b["index"]
        if b["end"] <= b["start"]:
            errors.append(f"#{b['index']}: kết thúc không sau bắt đầu")
        if b["start"] < prev_end - 1e-3:
            errors.append(f"#{b['index']}: chồng lên khối trước ({b['start']:.3f} < {prev_end:.3f})")
        prev_end = b["end"]
        if len(b["lines"]) > max_lines:
            errors.append(f"#{b['index']}: {len(b['lines'])} dòng (> {max_lines})")
        for ln in b["lines"]:
            if clen(ln) > max_line:
                errors.append(f"#{b['index']}: dòng {clen(ln)} ký tự (> {max_line})")
            if not ln.strip():
                errors.append(f"#{b['index']}: dòng trống")
        chars = sum(clen(x) for x in b["lines"])
        cps = chars / max(1e-3, b["end"] - b["start"])
        cps_max = max(cps_max, cps)
        if cps > cps_fail:
            errors.append(f"#{b['index']}: {cps:.1f} ký tự/giây (> {cps_fail})")
        elif cps > cps_warn:
            warnings.append(f"#{b['index']}: {cps:.1f} ký tự/giây (> {cps_warn})")
    return {"errors": errors, "warnings": warnings,
            "stats": {"blocks": len(blocks), "cps_max": round(cps_max, 1),
                      "first": blocks[0]["start"] if blocks else None, "last": blocks[-1]["end"] if blocks else None}}
