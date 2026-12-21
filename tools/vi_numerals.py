#!/usr/bin/env python3
"""Đổi năm viết bằng chữ sang chữ số trong phụ đề: "năm chín trăm ba mươi tám" → "năm 938".

Kịch bản viết số bằng chữ để VieNeu-TTS đọc đúng; phụ đề trên điện thoại thì cần chữ số cho dễ đọc.
Chỉ đổi cụm đứng sau chữ "năm" chỉ niên đại (không đụng "mười vạn quân", "ba người"...), và chỉ khi cụm
có từ chỉ hàng (mười/mươi/trăm/nghìn/ngàn) — "năm ba" hay "năm năm" giữ nguyên. Cụm theo sau là "tuổi"
(tuổi tác) cũng giữ nguyên. Không đổi gì trong lời đọc.
"""
import re

UNITS = {"không": 0, "một": 1, "mốt": 1, "hai": 2, "ba": 3, "bốn": 4, "tư": 4, "năm": 5, "lăm": 5,
         "nhăm": 5, "sáu": 6, "bảy": 7, "bẩy": 7, "tám": 8, "chín": 9}
MULT = {"mười", "mươi", "trăm", "nghìn", "ngàn"}
SKIP = {"linh", "lẻ"}
NUMWORDS = set(UNITS) | MULT | SKIP
AFTER_BLOCK = {"tuổi", "trời", "tháng", "ngày", "lần"}


def parse(tokens):
    """số từ dãy từ số tiếng Việt; None nếu không hợp lệ."""
    value, group, last = 0, 0, 0
    seen_mult = False
    prev = None
    for t in tokens:
        if t in UNITS:
            if prev in UNITS:            # hai chữ số liền nhau ("ba bốn") → không phải một số
                return None
            if t in ("mốt", "lăm", "nhăm", "tư") and prev not in ("mươi", "mười") and not (t == "tư" and prev == "trăm"):
                return None
            group += UNITS[t]
            last = UNITS[t]
        elif t == "mười":
            group += 10
            last = 0
            seen_mult = True
        elif t == "mươi":
            if prev not in UNITS:
                return None
            group += last * 9
            last = 0
            seen_mult = True
        elif t == "trăm":
            if prev not in UNITS:
                return None
            group += last * 99
            last = 0
            seen_mult = True
        elif t in ("nghìn", "ngàn"):
            if group == 0:
                return None
            value += group * 1000
            group, last = 0, 0
            seen_mult = True
        elif t in SKIP:
            pass
        else:
            return None
        prev = t
    if not seen_mult:
        return None
    return value + group


_WORD = re.compile(r"\w+", re.UNICODE)


def subs_numerals(text):
    """đổi các cụm 'năm <số bằng chữ>' trong một dòng phụ đề sang chữ số."""
    toks = [(m.group(0), m.start(), m.end()) for m in _WORD.finditer(text)]
    out, pos, i = [], 0, 0
    last_year_end = -1          # vị trí từ cuối của niên đại vừa đổi: "năm 1287 và một nghìn hai trăm…"
    while i < len(toks):
        w = toks[i][0]
        cont = w.lower() in ("và", "đến", "tới", "hoặc", "sang") and i - 1 == last_year_end
        if (w.lower() == "năm" or cont) and i + 1 < len(toks):
            j = i + 1
            while j < len(toks) and toks[j][0].lower() in NUMWORDS:
                # chỉ nối các từ cách nhau bằng khoảng trắng (không qua dấu phẩy/chấm)
                if text[toks[j - 1][2]:toks[j][1]].strip():
                    break
                j += 1
            # bỏ bớt đuôi cho tới khi đọc được (vd "năm chín trăm ba mươi tám năm" → bỏ "năm" cuối)
            k = j
            while k > i + 1:
                words = [t[0].lower() for t in toks[i + 1:k]]
                n = parse(words)
                nxt = toks[k][0].lower() if k < len(toks) else ""
                if n is not None:
                    if nxt in AFTER_BLOCK:       # "năm mười hai tuổi": không phải niên đại → giữ nguyên
                        k = i + 1
                        break
                    out.append(text[pos:toks[i + 1][1]])
                    if cont and n < 100:     # "và mười" sau một năm: không chắc là niên đại
                        k = i + 1
                        break
                    out.append(str(n))
                    pos = toks[k - 1][2]
                    last_year_end = k - 1
                    i = k
                    break
                k -= 1
            if k == i + 1:
                i += 1
            continue
        i += 1
    out.append(text[pos:])
    return "".join(out)


if __name__ == "__main__":
    import sys
    for line in sys.argv[1:] or sys.stdin:
        print(subs_numerals(line.rstrip("\n")))
