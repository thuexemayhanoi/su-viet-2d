# -*- coding: utf-8 -*-
"""Sơ đồ ước lệ động cho cảnh phim (dùng bởi engine/film_scene.py).

Tài sản bản đồ engine/assets/maps/MAP_<phim>.py vẽ nền (giấy, biển, đất, núi, lòng sông, nhãn sông/biển).
Module này thêm phần diễn tiến, khớp lời dẫn đang đọc:
  - hàng cọc hiện lần lượt từng hàng (đầu bịt sắt), chìm khi triều lên, nhô lên khi triều rút;
  - mũi tên con nước: vào (ngược sông) khi triều lên, lật ra (xuôi ra biển) khi triều rút;
  - thuyền nhẹ ra cửa khiêu chiến rồi quay vào; thuyền giặc từ biển theo vào trong hàng cọc, triều rút
    thì trôi ngược ra và dừng lại ở hàng cọc (chỉ ký hiệu, không thương vong);
  - tựa và chú thích "Sơ đồ ước lệ…" vẽ theo khung hình (không bị máy đẩy cắt mất).
Mốc thời gian lấy theo từ khóa trong lời dẫn: có mốc từng đoạn TTS thật (pieces) thì nội suy trong đoạn,
không có thì ước theo số âm tiết + nghỉ ở dấu câu trên cả cue; không thấy từ khóa thì dùng tỉ lệ dự phòng.
Chỉ hoạt họa khi spec có "zones" (khu cọc) và "channel" (lòng sông); các mẫu khác chỉ thêm tựa/chú thích.
"""
import math
import re
import unicodedata

import cairo

from .core import clamp, smooth, lerp

INK = (0.24, 0.15, 0.07)
HALO = (0.95, 0.90, 0.76)
FONT = "DejaVu Serif"

# (mốc, các cụm từ thay thế, tỉ lệ dự phòng trên lời dẫn) — tìm lần lượt, mốc sau tìm sau mốc trước
KEYS = [
    ("stake0", ("đem cọc", "đóng cọc", "cọc"), 0.10),
    ("stake1", ("cửa biển", "biển"), 0.24),
    ("tide_in", ("triều lên", "nước lên", "triều dâng"), 0.27),
    ("light", ("thuyền nhẹ", "khiêu chiến"), 0.31),
    ("feint", ("giả thua",), 0.38),
    ("lure", ("nhử",), 0.40),
    ("lure1", ("hàng cọc", "vào trong"), 0.46),
    ("tide_out", ("triều rút", "nước rút"), 0.49),
    ("emerge", ("nhô lên", "lộ ra"), 0.53),
    ("stuck", ("mắc lại", "mắc cọc", "mắc"), 0.57),
    ("stuck1", ("thoát ra",), 0.62),
]


def _nfc(s):
    return unicodedata.normalize("NFC", s or "").lower()


def word_times(pieces):
    """[(từ, t_đầu, t_cuối)] cho các đoạn [(câu, t0, t1)]: âm tiết nặng 1, phẩy 0,6, chấm 1,4."""
    out = []
    for text, a, b in pieces:
        toks = re.findall(r"\w+|[,;:]|[.!?…]", _nfc(text))
        while toks and not re.match(r"\w", toks[-1]):
            toks.pop()
        items, w = [], 0.0
        for tk in toks:
            if tk in ",;:":
                w += 0.6
            elif tk in ".!?…":
                w += 1.4
            else:
                items.append((tk, w))
                w += 1.0
        tot = max(w, 1e-6)
        for tk, w0 in items:
            out.append((tk, a + (b - a) * w0 / tot, a + (b - a) * (w0 + 1.0) / tot))
    return out


def keyword_times(pieces, t0, t1, keys=KEYS):
    """{mốc: giây} — mốc theo từ khóa trong lời dẫn, không tìm thấy thì theo tỉ lệ; luôn không giảm."""
    words = word_times(pieces)
    toks = [w[0] for w in words]
    cur, prev, out, found = 0, t0, {}, {}
    for name, phrases, frac in keys:
        hit = None
        for ph in phrases:
            pw = _nfc(ph).split()
            for i in range(cur, len(toks) - len(pw) + 1):
                if toks[i:i + len(pw)] == pw:
                    hit = (i, i + len(pw))
                    break
            if hit:
                break
        if hit:
            tm = words[hit[0]][1]
            cur = hit[1]
            found[name] = True
        else:
            tm = t0 + frac * (t1 - t0)
        tm = max(prev, tm)
        out[name] = prev = tm
    out["_found"] = sorted(found)
    return out


# ---------------------------------------------------------------- hình học lòng sông
def _banks(channel):
    """chia đa giác lòng sông thành bờ trái (thượng → cửa) và bờ phải (thượng → cửa)."""
    i = max(range(len(channel)), key=lambda k: channel[k][1])
    left = channel[:i + 1]
    right = list(reversed(channel[i + 1:]))
    return left, right


def _x_at(bank, y):
    for (x0, y0), (x1, y1) in zip(bank, bank[1:]):
        if (y0 - y) * (y1 - y) <= 0 and y1 != y0:
            return lerp(x0, x1, (y - y0) / (y1 - y0))
    return bank[0][0] if y < bank[0][1] else bank[-1][0]


class RiverMap:
    """hình học + kịch bản diễn tiến cho một mẫu sơ đồ có khu cọc."""

    def __init__(self, spec, times):
        self.spec = spec
        self.T = times
        self.left, self.right = _banks(spec["channel"])
        z = spec["zones"][0]
        self.zone = tuple(z["at"])
        self.zr = float(z.get("r", 0.045))
        ylim = min(self.left[-1][1], self.right[-1][1])
        self.mouth = ((self.left[-1][0] + self.right[-1][0]) / 2, (self.left[-1][1] + self.right[-1][1]) / 2)
        self.ymax = ylim
        zy = self.zone[1]
        dy = max(0.032, self.zr * 0.9)
        self.rows = [zy - dy, zy, zy + dy]
        self.labels_state = {}
        c = self.center
        sea = (min(1.05, self.mouth[0] + 0.40), min(1.05, self.mouth[1] + 0.24))
        sea_mid = (lerp(self.mouth[0], sea[0], 0.5), lerp(self.mouth[1], sea[1], 0.45))
        up = max(0.20, self.rows[0] - 0.10)
        self.enemy_path = [sea, sea_mid, self.mouth] + [c(y) for y in (ylim - 0.02, self.rows[2], self.rows[1], self.rows[0], up)]
        out = (lerp(self.mouth[0], sea[0], 0.35), lerp(self.mouth[1], sea[1], 0.35))
        top = max(0.12, up - 0.14)
        self.light_out = [c(y) for y in (up + 0.02, self.rows[0], self.rows[2], ylim - 0.02)] + [self.mouth, out]
        self.light_back = list(reversed(self.light_out))[:-1] + [c(up + 0.02), c(top)]
        segs = [math.hypot(b[0] - a[0], (b[1] - a[1]) * 0.5625) for a, b in zip(self.enemy_path, self.enemy_path[1:])]
        self.u_mouth = sum(segs[:2]) / (sum(segs) or 1.0)

    def width(self, y):
        return _x_at(self.right, y) - _x_at(self.left, y)

    def center(self, y, off=0.0):
        xl, xr = _x_at(self.left, y), _x_at(self.right, y)
        return (lerp(xl, xr, 0.5 + off), y)

    # ---- mốc
    def water(self, t):
        """mực triều 0..1 (1 = cọc chìm)."""
        T = self.T
        up = smooth(clamp((t - T["tide_in"]) / 2.0, 0, 1))
        down = smooth(clamp((t - T["tide_out"]) / max(0.8, T["emerge"] - T["tide_out"] + 0.6), 0, 1))
        return up * (1 - down)

    def tide_dir(self, t):
        """(+1 vào / -1 ra, độ hiện 0..1)."""
        T = self.T
        if t < T["tide_in"]:
            return 1, 0.0
        if t < T["tide_out"]:
            return 1, smooth(clamp((t - T["tide_in"]) / 0.6, 0, 1)) * (1 - smooth(clamp((t - T["tide_out"] + 0.3) / 0.3, 0, 1)))
        return -1, smooth(clamp((t - T["tide_out"]) / 0.5, 0, 1))

    def stake_k(self, row, i, n, t):
        T = self.T
        s0, s1 = T["stake0"], max(T["stake1"], T["stake0"] + 2.4)
        start = lerp(s0, s1, row / 3.0 + 0.05) + i * 0.07
        return smooth(clamp((t - start) / 0.35, 0, 1))

    # ---- thuyền
    @staticmethod
    def _along(path, u):
        segs = [math.hypot(b[0] - a[0], (b[1] - a[1]) * 0.5625) for a, b in zip(path, path[1:])]
        tot = sum(segs) or 1.0
        d = clamp(u, 0, 1) * tot
        for (a, b), L in zip(zip(path, path[1:]), segs):
            if d <= L or L == segs[-1]:
                f = d / L if L > 0 else 0.0
                return (lerp(a[0], b[0], f), lerp(a[1], b[1], f)), (b[0] - a[0], b[1] - a[1])
            d -= L
        return path[-1], (path[-1][0] - path[-2][0], path[-1][1] - path[-2][1])

    def enemy(self, t):
        """[(x, y, hướng_x, độ_hiện, mắc)] cho 3 thuyền giặc: từ biển vào cửa, theo thuyền nhẹ vượt qua
        hàng cọc (đang chìm), triều rút thì trôi ngược ra và dừng ở hàng cọc."""
        T = self.T
        a0 = T["light"]
        am = max(T["feint"] + 0.6, a0 + 1.6)
        a1 = max(T["lure1"] + 1.0, am + 1.8)
        out = []
        for k in range(3):
            lag = 0.06 * k
            if t < am:
                u = self.u_mouth * smooth(clamp((t - a0) / (am - a0), 0, 1))
            else:
                u = lerp(self.u_mouth, 1.0, smooth(clamp((t - am) / (a1 - am), 0, 1)))
            vis = smooth(clamp((t - a0 - k * 0.35) / 0.6, 0, 1))
            if vis <= 0:
                continue
            (x, y), d = self._along(self.enemy_path, max(0.0, u - lag))
            off = (k - 1) * 0.10
            if y < self.ymax:
                x += off * self.width(y)
            stuck = False
            if t > T["tide_out"]:
                rest_y = self.rows[k] - 0.012
                f = smooth(clamp((t - T["tide_out"]) / max(1.0, T["stuck"] - T["tide_out"] + 0.6), 0, 1))
                tx, ty = self.center(rest_y, (k - 1) * 0.27)
                x, y = lerp(x, tx, f), lerp(y, ty, f)
                d = (1.0, 1.0)
                stuck = f >= 0.999
            out.append((x, y, -1 if d[0] < 0 else 1, vis, stuck))
        return out

    def light(self, t):
        """[(x, y, hướng_x, độ_hiện)] cho 2 thuyền nhẹ: chờ trên hàng cọc, ra cửa khiêu chiến khi triều
        lên, giả thua quay vào, chạy qua hàng cọc lên thượng nguồn."""
        T = self.T
        b0 = T["tide_in"] + 0.3
        b1 = max(T["feint"], b0 + 1.8)
        c1 = max(T["lure1"] + 0.3, b1 + 2.2)
        out = []
        for k in range(2):
            lag = 0.05 * k
            if t < b1:
                u = smooth(clamp((t - b0) / (b1 - b0), 0, 1)) - lag
                (x, y), d = self._along(self.light_out, max(0.0, u))
                if t < b0:
                    d = (-1.0, 0.0)
            else:
                u = smooth(clamp((t - b1) / (c1 - b1), 0, 1)) - lag
                (x, y), d = self._along(self.light_back, max(0.0, u))
            vis = smooth(clamp((t - T["stake1"]) / 0.6, 0, 1)) * (1 - smooth(clamp((t - c1 - 0.6) / 0.8, 0, 1)))
            if vis > 0:
                out.append((x + (k - 0.5) * 0.016, y, -1 if d[0] < 0 else 1, vis))
        return out


# ---------------------------------------------------------------- vẽ (tọa độ bản đồ, đơn vị khung W×H)
def _boat(ctx, x, y, H, face, size, hull, sail, a, tilt=0.0, small=False):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(tilt))
    ctx.scale(face * size * H, size * H)
    # thân (nhìn ngang, ước lệ)
    ctx.move_to(-0.95, -0.05)
    ctx.line_to(0.95, -0.12)
    ctx.curve_to(0.78, 0.30, 0.45, 0.42, 0.0, 0.42)
    ctx.curve_to(-0.50, 0.42, -0.82, 0.30, -0.95, -0.05)
    ctx.close_path()
    ctx.set_source_rgba(*hull, a)
    ctx.fill_preserve()
    ctx.set_source_rgba(*INK, a)
    ctx.set_line_width(0.07)
    ctx.stroke()
    ctx.move_to(0.0, -0.10); ctx.line_to(0.0, -1.35)
    ctx.set_line_width(0.07); ctx.stroke()
    if small:   # thuyền nhẹ: cờ tam giác
        ctx.move_to(0.04, -1.30); ctx.line_to(0.62, -1.05); ctx.line_to(0.04, -0.80); ctx.close_path()
    else:       # thuyền lớn: buồm có nẹp
        ctx.rectangle(-0.52, -1.25, 0.95, 0.98)
    ctx.set_source_rgba(*sail, a)
    ctx.fill_preserve()
    ctx.set_source_rgba(*INK, a)
    ctx.set_line_width(0.06)
    ctx.stroke()
    if not small:
        for yy in (-1.0, -0.76, -0.52):
            ctx.move_to(-0.52, yy); ctx.line_to(0.43, yy)
        ctx.set_line_width(0.035); ctx.stroke()
    ctx.restore()


def _arrow(ctx, x0, y0, x1, y1, w, a):
    ang = math.atan2(y1 - y0, x1 - x0)
    L = math.hypot(x1 - x0, y1 - y0)
    ctx.save()
    ctx.translate(x0, y0)
    ctx.rotate(ang)
    ctx.move_to(0, -w * 0.32); ctx.line_to(L - w * 1.1, -w * 0.32); ctx.line_to(L - w * 1.1, -w * 0.85)
    ctx.line_to(L, 0); ctx.line_to(L - w * 1.1, w * 0.85); ctx.line_to(L - w * 1.1, w * 0.32)
    ctx.line_to(0, w * 0.32); ctx.close_path()
    ctx.set_source_rgba(0.96, 0.98, 1.0, 0.92 * a)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.12, 0.26, 0.36, a)
    ctx.set_line_width(max(1.0, w * 0.16))
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()
    ctx.restore()


def draw_overlay(ctx, W, H, t, rm):
    """phần động trong tọa độ bản đồ (đã nằm trong phép biến đổi máy quay)."""
    T = rm.T
    # dòng chảy: nét mảnh trôi theo con nước (cho mặt nước không đứng im)
    d, ka = rm.tide_dir(t)
    flow = d if ka > 0 else 0
    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(9):
        y = lerp(0.22, rm.ymax - 0.02, (i + 0.5) / 9)
        x, _ = rm.center(y, 0.28 * (1 if i % 2 else -1))
        ph = ((t * 0.35 * (flow or 0.25) + i * 0.37) % 1.0)
        yy = y - 0.03 * (ph - 0.5) * (flow or 1)
        xx, _ = rm.center(yy, 0.28 * (1 if i % 2 else -1))
        ctx.move_to(xx * W, yy * H)
        ctx.line_to((xx - 0.006) * W, (yy - 0.022) * H)
    ctx.set_source_rgba(0.92, 0.97, 1.0, 0.55)
    ctx.set_line_width(max(1.0, H * 0.0025))
    ctx.stroke()
    ctx.restore()
    # hàng cọc
    wl = rm.water(t)
    for r, y in enumerate(rm.rows):
        xl, xr = _x_at(rm.left, y), _x_at(rm.right, y)
        n = 7
        for i in range(n):
            k = rm.stake_k(r, i, n, t)
            if k <= 0:
                continue
            f = (i + 0.5 + (0.25 if r % 2 else -0.25)) / n
            x = lerp(xl + 0.10 * (xr - xl), xr - 0.10 * (xr - xl), clamp(f, 0.02, 0.98)) * W
            yy = y * H
            hgt = H * 0.021 * k * (1.0 - 0.45 * wl)
            a = (1.0 - 0.62 * wl)
            ctx.move_to(x, yy + H * 0.004)
            ctx.line_to(x - H * 0.002, yy - hgt)
            ctx.set_source_rgba(0.30, 0.17, 0.07, a)
            ctx.set_line_width(H * 0.0062)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.stroke()
            ctx.move_to(x - H * 0.0062, yy - hgt + H * 0.004)
            ctx.line_to(x - H * 0.002, yy - hgt - H * 0.006)
            ctx.line_to(x + H * 0.0035, yy - hgt + H * 0.004)
            ctx.close_path()
            ctx.set_source_rgba(0.42, 0.45, 0.48, a)      # đầu bịt sắt
            ctx.fill()
        if wl > 0.02 and rm.stake_k(r, 6, 7, t) > 0:
            # mặt nước phủ trên hàng cọc khi triều lên
            ctx.new_path()
            x = xl + 0.06 * (xr - xl)
            while x < xr - 0.06 * (xr - xl):
                ctx.move_to(x * W, y * H - H * 0.012)
                ctx.curve_to((x + 0.006) * W, y * H - H * 0.018, (x + 0.012) * W, y * H - H * 0.006,
                             (x + 0.018) * W, y * H - H * 0.012)
                x += 0.022
            ctx.set_source_rgba(0.93, 0.97, 1.0, 0.85 * wl)
            ctx.set_line_width(max(1.0, H * 0.003))
            ctx.stroke()
    # nhô lên: vòng sáng ngắn quanh khu cọc
    e = clamp((t - T["emerge"]) / 1.2, 0, 1)
    if 0 < e < 1:
        ctx.save()
        ctx.translate(rm.zone[0] * W, rm.zone[1] * H)
        ctx.scale(1.0, 0.55)
        ctx.arc(0, 0, rm.zr * W * (1.05 + 0.35 * e), 0, math.tau)
        ctx.restore()
        ctx.set_source_rgba(0.98, 0.92, 0.55, 0.8 * (1 - e))
        ctx.set_line_width(H * 0.005)
        ctx.stroke()
    # mũi tên con nước
    if ka > 0:
        for yy, off in ((rm.rows[0] - 0.085, 0.30), (rm.rows[0] - 0.17, 0.30), (rm.ymax + 0.03, 0.0)):
            if yy > rm.ymax:
                x0, y0 = rm.mouth[0] + 0.10, rm.mouth[1] + 0.07
                x1, y1 = rm.mouth[0] + 0.035, rm.mouth[1] + 0.02
            else:
                x0, y0 = rm.center(yy + 0.035, off)
                x1, y1 = rm.center(yy - 0.035, off)
            if d < 0:
                x0, y0, x1, y1 = x1, y1, x0, y0
            _arrow(ctx, x0 * W, y0 * H, x1 * W, y1 * H, H * 0.022, ka)
    # thuyền nhẹ rồi thuyền giặc
    for x, y, face, a in rm.light(t):
        bob = H * 0.002 * math.sin(t * 3.1 + x * 20)
        _boat(ctx, x * W, y * H + bob, H, face, 0.024, (0.66, 0.44, 0.20), (0.86, 0.26, 0.12), a, small=True)
    for x, y, face, a, stuck in rm.enemy(t):
        bob = 0.0 if stuck else H * 0.0025 * math.sin(t * 2.3 + x * 17)
        tilt = 9.0 * face if stuck else 0.0
        _boat(ctx, x * W, y * H + bob, H, face, 0.030, (0.20, 0.22, 0.30), (0.62, 0.64, 0.66), a, tilt=tilt)


# ---------------------------------------------------------------- chữ theo khung hình
def label(ctx, W, H, text, x, y, size, a, bold=True, anchor="center"):
    """chữ mực có quầng giấy; (x, y) là đường chân chữ, toạ độ khung hình."""
    if a <= 0.01 or not text:
        return 0.0
    ctx.save()
    ctx.select_font_face(FONT, 0, 1 if bold else 0)
    ctx.set_font_size(H * size)
    e = ctx.text_extents(text)
    if anchor == "center":
        x -= e.x_advance / 2
    elif anchor == "right":
        x -= e.x_advance
    ctx.move_to(x, y)
    ctx.text_path(text)
    ctx.set_source_rgba(*HALO, 0.9 * a)
    ctx.set_line_width(H * size * 0.22)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()
    ctx.move_to(x, y)
    ctx.set_source_rgba(*INK, a)
    ctx.show_text(text)
    ctx.restore()
    return e.x_advance


def caption_strip(ctx, W, H, text, a):
    """chú thích chân khung (mọi shot sơ đồ): dải giấy mờ + chữ."""
    if a <= 0.01 or not text:
        return
    ctx.save()
    ctx.select_font_face(FONT, 0, 0)
    ctx.set_font_size(H * 0.034)
    e = ctx.text_extents(text)
    w, h = e.x_advance + H * 0.05, H * 0.056
    x, y = (W - w) / 2, H * 0.935 - h * 0.72
    ctx.rectangle(x, y, w, h)
    ctx.set_source_rgba(0.93, 0.87, 0.70, 0.78 * a)
    ctx.fill()
    ctx.restore()
    label(ctx, W, H, text, W / 2, H * 0.935, 0.034, a, bold=False)


def _overlap(r, q):
    w = min(r[2], q[2]) - max(r[0], q[0])
    h = min(r[3], q[3]) - max(r[1], q[1])
    return w * h if w > 0 and h > 0 else 0.0


def screen_labels(ctx, W, H, t, rm, project, t_beat, title_rect=None):
    """mọi nhãn của sơ đồ động vẽ theo khung (cỡ chữ cố định, đọc được trên điện thoại), xếp tránh
    nhau và tránh thuyền/cọc/mũi tên; nhãn giữ chỗ cũ khi còn trống để không nhảy qua lại."""
    T = rm.T
    placed = [(W * 0.26, H * 0.875, W * 0.74, H * 0.98)]           # dải chú thích chân khung
    if title_rect:
        placed.append(title_rect)
    obst = []

    def box(mx, my, rx, ry):
        sx, sy = project(mx, my)
        dx, dy = project(mx + rx, my + ry)
        return (sx - abs(dx - sx), sy - abs(dy - sy), sx + abs(dx - sx), sy + abs(dy - sy))

    if rm.stake_k(0, 0, 7, t) > 0:
        xl, xr = _x_at(rm.left, rm.rows[1]), _x_at(rm.right, rm.rows[1])
        obst.append(box((xl + xr) / 2, rm.rows[1] - 0.01, (xr - xl) / 2, 0.06))
    boats = [(x, y, 0.03) for x, y, _, _, _ in rm.enemy(t)] + [(x, y, 0.022) for x, y, _, _ in rm.light(t)]
    for x, y, r in boats:
        obst.append(box(x, y - r * 0.9, r * 0.75, r * 1.1))
    items = []
    for lb in rm.spec.get("labels") or []:
        if "cọc" in lb.get("text", ""):
            continue
        k = clamp((t - t_beat - lb.get("t0", 0.0)) / 0.6, 0, 1)
        items.append((lb["text"], lb["at"], 0.037 if lb.get("size", 0.03) < 0.038 else 0.042, k, False,
                      [(0, 0), (0, -2.2), (0, 2.2), (-1, 0), (1, 0)]))
    k_st = smooth(clamp((t - T["stake0"] - 0.6) / 0.6, 0, 1)) * (1 - smooth(clamp((t - T["tide_in"] - 0.5) / 0.6, 0, 1)))
    k_em = smooth(clamp((t - T["emerge"]) / 0.6, 0, 1))
    if max(k_st, k_em) > 0:
        items.append(("hàng cọc ngầm (ước lệ)", (_x_at(rm.left, rm.zone[1]), rm.zone[1]), 0.037, max(k_st, k_em), True,
                      [(-1, 0.3), (-1, -1.6), (-1, 2.0), (0, 3.2), (0, -2.8), (1, 2.6)]))
    d, ka = rm.tide_dir(t)
    if ka > 0:
        # nhãn con nước đặt cạnh mũi tên ngoài cửa sông (luôn trong khung ở mọi cỡ cảnh)
        ax, ay = rm.mouth[0] + 0.075, rm.mouth[1] + 0.06
        obst.append(box(ax, ay, 0.045, 0.04))
        items.append(("triều lên" if d > 0 else "triều rút", (ax, ay + 0.02), 0.037, ka, False,
                      [(0, 2.6), (1, 1.2), (-1, 2.2), (1, -1.4), (0, -2.6)]))
    en = rm.enemy(t)
    if en:
        x, y, _, a, _ = en[0]
        items.append(("thuyền Nam Hán", (x, y - 0.045), 0.037, a, True,
                      [(1, -1.0), (-1, -1.0), (1, 1.2), (-1, 1.2), (0, -2.4), (0, 2.6)]))
    li = rm.light(t)
    if li and T["stake1"] <= t < T["lure1"] + 0.5:
        x, y, _, a = li[0]
        items.append(("thuyền nhẹ", (x, y - 0.035), 0.035, a * (1 - smooth(clamp((t - T["lure1"]) / 0.5, 0, 1))), True,
                      [(-1, -0.8), (1, -0.8), (-1, 1.2), (1, 1.2), (0, -2.4)]))
    m = 0.02 * W
    state = rm.labels_state
    for text, (mx, my), size, a, lead, cands in items:
        if a <= 0.01:
            continue
        sx, sy = project(mx, my)
        if not (-0.05 * W < sx < 1.05 * W and -0.05 * H < sy < 1.05 * H):
            continue
        f = H * size
        ctx.save()
        ctx.select_font_face(FONT, 0, 1)
        ctx.set_font_size(f)
        w = ctx.text_extents(text).x_advance
        ctx.restore()

        def rect(ci):
            cx, cy = cands[ci]
            tx = sx + cx * (w / 2 + f * 0.9)
            ty = sy + cy * f * 0.75
            tx = clamp(tx, m + w / 2, W - m - w / 2)
            ty = clamp(ty, H * 0.17 + f, H * 0.87)
            return (tx - w / 2 - f * 0.2, ty - f * 0.95, tx + w / 2 + f * 0.2, ty + f * 0.3), tx, ty

        def cost(ci):
            r = rect(ci)[0]
            return sum(_overlap(r, q) for q in placed) * 3 + sum(_overlap(r, q) for q in obst)

        best = state.get(text)
        if best is None or best >= len(cands) or cost(best) > 0:
            scores = [cost(ci) for ci in range(len(cands))]
            ci = min(range(len(cands)), key=lambda c: (scores[c], c))
            if best is None or best >= len(cands) or scores[ci] < cost(best) - 1.0:
                best = ci
            state[text] = best
        r, tx, ty = rect(best)
        placed.append(r)
        if lead and math.hypot(tx - sx, ty - f * 0.35 - sy) > f * 1.6:
            ex = clamp(sx, r[0], r[2])
            ey = clamp(sy, r[1], r[3])
            ctx.move_to(ex, ey)
            ctx.line_to(sx, sy)
            ctx.set_source_rgba(*INK, 0.65 * a)
            ctx.set_line_width(max(1.0, H * 0.0022))
            ctx.stroke()
        label(ctx, W, H, text, tx, ty, size, a)


def draw_base(mod, ctx, W, H, t, preset, strip_zones, progress=None):
    """nền bản đồ từ tài sản, bỏ tựa/chú thích (vẽ lại theo khung) và — khi hoạt họa — bỏ khu cọc,
    đường dẫn và nhãn khu cọc (vẽ lại theo diễn tiến). Spec gốc được trả lại ngay sau khi vẽ.
    progress (0→1, chỉ gửi khi tài sản nhận): hiện dần nhãn/mũi tên/ký hiệu theo cửa sổ nhịp."""
    specs = getattr(mod, "SPECS", None)
    kw = {"preset": preset} if preset else {}
    if progress is not None:
        kw["progress"] = progress
    if not isinstance(specs, dict) or preset not in specs:
        mod.draw(ctx, W, H, t, a=1.0, **kw)
        return
    orig = specs[preset]
    base = dict(orig)
    base["title"], base["note"] = "", ""
    if strip_zones:
        base["zones"], base["leaders"], base["labels"] = [], [], []
    specs[preset] = base
    try:
        mod.draw(ctx, W, H, t, a=1.0, **kw)
    finally:
        specs[preset] = orig
