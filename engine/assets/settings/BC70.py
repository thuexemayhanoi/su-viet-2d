# -*- coding: utf-8 -*-
"""BC70 - Đồn Hà Hồi (preset fort_small, phim P49, cảnh đêm).
Bối cảnh cắt giấy 2D, 4 lớp parallax (sky, far, mid, near). Chỉ dùng math, random.Random(seed) cố định và pycairo.
Khung tham chiếu thiết kế 1280x720, tỉ lệ theo H."""
import math
import random
import cairo

META = {"id": "BC70", "ten": "Đồn Hà Hồi", "layers": ["sky", "far", "mid", "near"]}

PX_PER_M = 8.0
PARALLAX = {"sky": 0.0, "far": 0.05, "mid": 0.25, "near": 1.0}
OUT = (0.10, 0.07, 0.05)
TRAN_RED = (0.72, 0.11, 0.11)
TRAN_GOLD = (1.0, 0.76, 0.03)
WOOD = (0.42, 0.30, 0.18)
EARTH = (0.46, 0.37, 0.26)
GRASS = (0.26, 0.38, 0.20)
BANYAN = (0.14, 0.28, 0.14)

TOD = {
    "dawn": dict(top=(0.30, 0.36, 0.52), bot=(0.96, 0.66, 0.46), sun=(0.98, 0.62, 0.36), sx=0.14, sh=0.14,
                 light=(1.0, 0.78, 0.60), lum=0.62, stars=0.25, glow=0.6, moon=False, shadow=1.6),
    "morning": dict(top=(0.46, 0.68, 0.88), bot=(0.86, 0.92, 0.96), sun=(1.0, 0.95, 0.78), sx=0.22, sh=0.36,
                    light=(1.0, 0.96, 0.86), lum=0.95, stars=0.0, glow=0.0, moon=False, shadow=0.8),
    "noon": dict(top=(0.36, 0.62, 0.92), bot=(0.78, 0.90, 1.0), sun=(1.0, 1.0, 0.92), sx=0.50, sh=0.90,
                 light=(1.0, 1.0, 0.97), lum=1.0, stars=0.0, glow=0.0, moon=False, shadow=0.25),
    "dusk": dict(top=(0.26, 0.20, 0.38), bot=(0.96, 0.48, 0.28), sun=(1.0, 0.55, 0.30), sx=0.86, sh=0.12,
                 light=(1.0, 0.60, 0.38), lum=0.70, stars=0.3, glow=0.9, moon=False, shadow=1.7),
    "night": dict(top=(0.02, 0.03, 0.09), bot=(0.10, 0.13, 0.24), sun=(0.80, 0.84, 0.95), sx=0.72, sh=0.66,
                  light=(0.55, 0.65, 0.95), lum=0.42, stars=1.0, glow=1.0, moon=True, shadow=0.9),
}

_R = random.Random(11)
STARS = [(_R.random(), _R.random() * 0.5, 0.6 + _R.random() * 1.2, _R.random() * 6.28) for _ in range(90)]
_R = random.Random(3)
CLOUDS = [(_R.random(), _R.random() * 0.35, 0.6 + _R.random() * 0.6) for _ in range(6)]
_R = random.Random(7)
TUFTS = [(_R.random() * 0.9, 0.80 + _R.random() * 0.18, 0.6 + _R.random() * 0.8) for _ in range(160)]
_R = random.Random(19)
GRASS_BLADES = [(_R.random(), 0.86 + _R.random() * 0.12) for _ in range(40)]
PN = 0.9


# ---------------------------------------------------------------- tiện ích
def _env(tod):
    T = TOD.get(tod, TOD["morning"])
    e = dict(T)
    e["sdir"] = 1 if T["sx"] < 0.5 else -1      # nắng trái -> bóng đổ sang phải
    return e


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _lit(env, c, k=1.0):
    L = env["light"]
    return tuple(min(1.0, max(0.0, c[i] * env["lum"] * k * L[i])) for i in range(3))


def _rgb(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)


def _rect(ctx, x, y, w, h, c, a=1.0):
    ctx.rectangle(x, y, w, h)
    _rgb(ctx, c, a)
    ctx.fill()


def _poly(ctx, pts, c, outline=False, lw=1.5, a=1.0):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    _rgb(ctx, c, a)
    if outline:
        ctx.fill_preserve()
        ctx.set_line_width(lw)
        _rgb(ctx, OUT)
        ctx.stroke()
    else:
        ctx.fill()


def _ellipse(ctx, x, y, rx, ry, c, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(0.01, rx), max(0.01, ry))
    ctx.arc(0, 0, 1, 0, math.tau)
    ctx.restore()
    _rgb(ctx, c, a)
    ctx.fill()


def _shadow(ctx, env, x, y, h, w, k=1.0):
    """Bóng đổ phẳng, đậm hơn và dài theo ánh sáng; có vệt mờ ở đầu."""
    L = h * env["shadow"] * env["sdir"] * k
    a = 0.42 if env["moon"] else 0.34
    pts = [(x - w / 2, y), (x + w / 2, y), (x + w / 2 + L * 0.6, y + 4 * k), (x - w / 2 + L, y + 8 * k)]
    _poly(ctx, pts, (0.02, 0.02, 0.03), a=a)
    _poly(ctx, [(x - w / 2 + L, y + 8 * k), (x + w / 2 + L * 0.6, y + 4 * k), (x + w / 2 + L * 0.2, y + 10 * k)],
          (0.02, 0.02, 0.03), a=a * 0.5)


def _face_shade(ctx, env, pts_rect, strength):
    """Mặt khuất sáng: phủ lớp tối lên cạnh xa nguồn sáng của một khối chữ nhật (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = pts_rect
    if env["sdir"] > 0:
        xa = x1 - (x1 - x0) * 0.32
        _poly(ctx, [(xa, y0), (x1, y0), (x1, y1), (xa, y1)], (0.03, 0.02, 0.02), a=strength)
    else:
        xa = x0 + (x1 - x0) * 0.32
        _poly(ctx, [(x0, y0), (xa, y0), (xa, y1), (x0, y1)], (0.03, 0.02, 0.02), a=strength)


# ---------------------------------------------------------------- trời
def _sky(ctx, W, H, env, t):
    HZ = H * 0.56
    g = cairo.LinearGradient(0, 0, 0, HZ)
    g.add_color_stop_rgb(0, *env["top"])
    g.add_color_stop_rgb(1, *env["bot"])
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    if env["stars"] > 0:
        for sx, sy, r, ph in STARS:
            tw = 0.55 + 0.45 * math.sin(t * 2.0 + ph)
            _ellipse(ctx, sx * W, sy * HZ, r, r, (1, 1, 0.95), a=env["stars"] * tw)
    cx = env["sx"] * W
    cy = HZ * (1.0 - env["sh"] * 0.85)
    sun = env["sun"]
    gl = cairo.RadialGradient(cx, cy, 4, cx, cy, H * 0.26)
    gl.add_color_stop_rgba(0, sun[0], sun[1], sun[2], 0.55)
    gl.add_color_stop_rgba(1, sun[0], sun[1], sun[2], 0.0)
    ctx.set_source(gl)
    ctx.arc(cx, cy, H * 0.26, 0, math.tau)
    ctx.fill()
    _ellipse(ctx, cx, cy, H * 0.045, H * 0.045, sun)
    if env["moon"]:
        for dx, dy, r in ((-8, -6, 5), (7, 4, 3.5), (2, 9, 2.5)):
            _ellipse(ctx, cx + dx, cy + dy, r, r, (0.72, 0.75, 0.82), a=0.6)
    for cxn, cyn, s in CLOUDS:
        x = (cxn * W + t * 6.0 * s) % (W * 1.2) - W * 0.1
        y = cyn * HZ
        _ellipse(ctx, x, y, 90 * s * H / 720, 14 * s * H / 720, _lit(env, (0.95, 0.95, 0.97)), a=0.35)
        _ellipse(ctx, x + 30 * s, y - 6 * s, 50 * s * H / 720, 10 * s * H / 720, _lit(env, (0.95, 0.95, 0.97)), a=0.25)
    _rect(ctx, 0, HZ, W, H - HZ, env["bot"])


# ---------------------------------------------------------------- lớp xa
def _far(ctx, W, H, env, off):
    k = H / 720.0
    HZ = H * 0.56
    pts = []
    x = -20.0
    while x <= W + 20:
        xw = x - off
        y = HZ - k * (70 + 45 * math.sin(xw * 0.0042 + 1.1) + 24 * math.sin(xw * 0.0117 + 0.3)
                      + 10 * math.sin(xw * 0.031 + 2.0))
        pts.append((x, y))
        x += 8
    pts += [(W + 20, H), (-20, H)]
    col = _mix(_lit(env, (0.22, 0.26, 0.36)), env["bot"], 0.35)
    _poly(ctx, pts, col)
    # ống khói sương mờ: lớp sáng nhẹ ở đỉnh đồi phía nắng
    x = -20.0
    while x < W + 20:
        xw = x - off
        r = k * (6 + 4 * abs(math.sin(xw * 0.05)))
        yy = HZ - k * 12 * abs(math.sin(xw * 0.021 + 0.4))
        _ellipse(ctx, x, yy, r * 1.6, r, _mix(col, (0, 0, 0), 0.25))
        x += 14 * k + 6 * abs(math.sin(xw * 0.013))


# ---------------------------------------------------------------- đèn đuốc
def _torch(ctx, env, x, y, k, t):
    if env["glow"] <= 0:
        return
    flick = 0.85 + 0.15 * math.sin(t * 9 + x)
    g = env["glow"] * flick
    # quầng sáng hắt xuống mặt đất và thành đất
    gl = cairo.RadialGradient(x, y, 2, x, y, 120 * k)
    gl.add_color_stop_rgba(0, 1.0, 0.7, 0.3, 0.5 * g)
    gl.add_color_stop_rgba(1, 1.0, 0.6, 0.2, 0.0)
    ctx.set_source(gl)
    ctx.arc(x, y, 120 * k, 0, math.tau)
    ctx.fill()
    _ellipse(ctx, x, y - 4 * k, 5 * k, 7 * k, (1.0, 0.8, 0.35), a=g)


# ---------------------------------------------------------------- đồn
def _tower(ctx, env, x, k, t):
    wood = _lit(env, WOOD)
    dark = _lit(env, (0.22, 0.15, 0.10))
    roof = _lit(env, (0.26, 0.17, 0.11))
    for px in (x - 34, x + 26):
        _poly(ctx, [(px, -80), (px + 9, -80), (px + 9, -250), (px, -250)], wood, outline=True, lw=1.2)
        _face_shade(ctx, env, (px, -250, px + 9, -80), 0.25)
    _poly(ctx, [(x - 52, -250), (x + 52, -250), (x + 52, -240), (x - 52, -240)], wood, outline=True, lw=1.2)
    for i in range(6):
        _poly(ctx, [(x - 52 + i * 18, -270), (x - 48 + i * 18, -270), (x - 48 + i * 18, -250), (x - 52 + i * 18, -250)],
              dark, lw=1)
    # mái hai tầng, đầu đao cong lên
    _poly(ctx, [(x - 56, -270), (x + 56, -270), (x + 40, -296), (x - 40, -296)], roof, outline=True)
    _poly(ctx, [(x - 56, -270), (x - 74, -282), (x - 70, -276), (x - 56, -266)], roof, outline=True, lw=1)
    _poly(ctx, [(x + 56, -270), (x + 74, -282), (x + 70, -276), (x + 56, -266)], roof, outline=True, lw=1)
    _rect(ctx, x - 40, -298, 80, 2.5, _lit(env, TRAN_GOLD, 0.8))
    _poly(ctx, [(x - 1.5, -296), (x + 1.5, -296), (x + 1.5, -370), (x - 1.5, -370)], dark)
    wv = math.sin(t * 3.0 + x * 0.01) * 4
    red = _lit(env, TRAN_RED)
    gold = _lit(env, TRAN_GOLD, 0.9)
    _poly(ctx, [(x + 2, -368), (x + 44, -362 + wv), (x + 48, -344 + wv * 0.5), (x + 42, -324 - wv),
                (x + 2, -322)], red, outline=True, lw=1.2)
    _poly(ctx, [(x + 2, -368), (x + 44, -362 + wv), (x + 44, -358 + wv), (x + 2, -363)], gold)
    _torch(ctx, env, x + 40, -262, k, t)


def _draw_fort(ctx, env, k, t):
    wall_lit = _lit(env, EARTH)
    dark = _lit(env, (0.16, 0.11, 0.07))
    # bóng đổ của thành và cổng, đổ theo ánh sáng
    _shadow(ctx, env, 0, 2, 120, 600, 1.0)
    _poly(ctx, [(-330, 6), (330, 6), (330, -2), (-330, -2)], (0.05, 0.04, 0.03), a=0.55)
    # thành đất có mặt sáng/tối
    _poly(ctx, [(-300, 0), (300, 0), (270, -80), (-270, -80)], wall_lit, outline=True, lw=2)
    _face_shade(ctx, env, (-300, -80, 300, 0), 0.30)
    for i in range(7):
        y = -12 - i * 10
        _poly(ctx, [(-300 + i * 2, y), (300 - i * 2, y), (300 - i * 2, y - 1.5), (-300 + i * 2, y - 1.5)],
              _lit(env, (0.36, 0.28, 0.2)), lw=1)
    # cọc nhọn: đổ bóng nhẹ theo nắng
    for x in range(-268, 270, 11):
        h = 22 + (x % 3) * 5
        _poly(ctx, [(x - 4, -78), (x + 4, -78), (x, -80 - h)], _lit(env, WOOD), lw=1)
    # cổng và mái
    _poly(ctx, [(-70, 0), (70, 0), (70, -100), (-70, -100)], (0.16, 0.10, 0.07), outline=True, lw=1.5)
    _poly(ctx, [(-40, -4), (40, -4), (40, -100), (-40, -100)], _lit(env, (0.30, 0.20, 0.12)), lw=1)
    _face_shade(ctx, env, (-70, -100, 70, 0), 0.35)
    for x in (-20, 0, 20):
        _poly(ctx, [(x - 1.5, -4), (x + 1.5, -4), (x + 1.5, -96), (x - 1.5, -96)], _lit(env, (0.22, 0.15, 0.09)), lw=0)
    # mái ngói cong đầu đao
    _poly(ctx, [(-96, -104), (96, -104), (62, -134), (-62, -134)], dark, outline=True, lw=1.5)
    _poly(ctx, [(-96, -104), (-120, -122), (-112, -124), (-96, -116)], dark, outline=True, lw=1)
    _poly(ctx, [(96, -104), (120, -122), (112, -124), (96, -116)], dark, outline=True, lw=1)
    _rect(ctx, -58, -137, 116, 3, _lit(env, TRAN_GOLD, 0.7))
    _torch(ctx, env, -80, -86, k, t)
    _torch(ctx, env, 80, -86, k, t)
    _tower(ctx, env, -230, k, t)
    _tower(ctx, env, 230, k, t)
    for x in range(-240, 250, 60):
        if abs(x) > 90:
            _rect(ctx, x, -58, 10, 6, (0.08, 0.06, 0.04))


def _mid(ctx, W, H, env, off, t):
    k = H / 720.0
    HZ = H * 0.56
    band = H * 0.22
    _rect(ctx, 0, HZ, W, band + 4, _lit(env, (0.18, 0.26, 0.14)))
    # ruộng bậc thang: mặt nước phản chiếu trời (gradient), bờ đất có sáng tối
    rows = 9
    for i in range(rows):
        y0 = HZ + band * ((i / rows) ** 1.5)
        y1 = HZ + band * (((i + 0.6) / rows) ** 1.5)
        g = cairo.LinearGradient(0, y0, 0, y1)
        wa = _lit(env, _mix(env["top"], env["bot"], 0.5), 0.95)
        wb = _lit(env, env["bot"], 0.9)
        g.add_color_stop_rgb(0, *wa)
        g.add_color_stop_rgb(1, *wb)
        ctx.set_source(g)
        ctx.rectangle(0, y0, W, max(1.0, y1 - y0))
        ctx.fill()
        # bờ đất mỏng tối phía dưới và vệt sáng trên mặt nước
        _rect(ctx, 0, y1, W, 2.0 * k + 1, _lit(env, (0.22, 0.16, 0.10), 0.9))
        _rect(ctx, 0, y0, W, 1.0, _lit(env, (1, 1, 1), 0.25))
    vp = (W / 2 + off * 0.2, HZ)
    for j in range(9):
        xb = j * W / 8.0 - W * 0.06 + off
        ctx.move_to(*vp)
        ctx.line_to(xb, H)
        ctx.set_line_width(3 * k + 1)
        _rgb(ctx, _lit(env, (0.30, 0.22, 0.14), 0.9), 0.75)
        ctx.stroke()
    ctx.save()
    ctx.translate(W / 2 + off, HZ + 0.02 * H)
    ctx.scale(k, k)
    _draw_fort(ctx, env, k, t)
    ctx.restore()


# ---------------------------------------------------------------- lớp gần
def _banyan(ctx, env, x, H, k, t):
    base = H * 0.92
    trunk = _lit(env, (0.30, 0.22, 0.15))
    leaf = _lit(env, BANYAN)
    leaf_hi = _lit(env, (0.30, 0.48, 0.26))
    leaf_lo = _lit(env, (0.08, 0.16, 0.09))
    _shadow(ctx, env, x, base, H * 0.45, 200 * k, 1.0)
    # thân và rễ bạnh
    _poly(ctx, [(x - 20 * k, base), (x + 20 * k, base), (x + 9 * k, H * 0.38), (x - 9 * k, H * 0.38)],
          trunk, outline=True, lw=2)
    _face_shade(ctx, env, (x - 20 * k, H * 0.38, x + 20 * k, base), 0.25)
    for dx in (-34, 34):
        _poly(ctx, [(x + dx * k - 7, base), (x + dx * k + 7, base), (x + dx * k * 0.5, base - 70 * k),
                    (x + dx * k * 0.5 - 3, base - 70 * k)], trunk, lw=1)
    # tán: nhiều cụm lá, vùng tối ở dưới, vùng sáng phía nắng
    cy = H * 0.30
    clusters = ((-95, -20, 62), (-40, -70, 70), (30, -78, 72), (88, -22, 62), (0, -10, 78), (-60, 20, 50), (60, 18, 50))
    for dx, dy, r in clusters:
        _ellipse(ctx, x + dx * k, cy + dy * k, r * k, r * k * 0.74, leaf_lo)
    for dx, dy, r in clusters[:5]:
        _ellipse(ctx, x + (dx - 6 * env["sdir"]) * k, cy + (dy - 8) * k, r * k * 0.86, r * k * 0.6, leaf, a=0.95)
    for dx, dy, r in ((-50, -55, 26), (20, -70, 24), (-100, -30, 16)):
        _ellipse(ctx, x + dx * k, cy + dy * k, r * k * 0.6, r * k * 0.4, leaf_hi, a=0.85)
    # rễ phụ rủ từ tán xuống đất
    for dx in (-100, -60, -15, 40, 85):
        top = cy + 6 * k
        ctx.move_to(x + dx * k, top)
        ctx.line_to(x + (dx + 2) * k, base - 40 * k)
        ctx.set_line_width(2.2 * k + 0.8)
        _rgb(ctx, trunk, 0.9)
        ctx.stroke()


def _near(ctx, W, H, env, off, t):
    k = H / 720.0
    gy = H * 0.80
    _rect(ctx, 0, gy, W, H - gy, _lit(env, GRASS))
    _rect(ctx, 0, gy, W, 3, _lit(env, (0.34, 0.46, 0.26)))
    _rect(ctx, 0, H * 0.92, W, H * 0.08, _lit(env, (0.20, 0.30, 0.16), 0.8))
    pn = PN * W
    for xf, yf, s in TUFTS:
        for kk in (-1, 0, 1, 2):
            x = (xf * pn + off) % pn + kk * pn
            if -20 <= x <= W + 20:
                y = H * yf
                for b in range(3):
                    _seg_blade(ctx, x + b * 4 * s * k, y, s * k, env, b)
    for kk in (-1, 0, 1, 2):
        x = 0.06 * W + off + kk * pn
        if -150 <= x <= W + 150:
            _banyan(ctx, env, x, H, k, t)
    for xf, yf in GRASS_BLADES:
        x = xf * W
        if 0.12 * W < x < 0.88 * W:
            continue
        _seg_blade(ctx, x, H * yf, 1.2 * k, env, 1)


def _seg_blade(ctx, x, y, s, env, b):
    c = _lit(env, (0.20, 0.32, 0.16), 1.0 if b != 1 else 0.85)
    ctx.set_line_width(max(1.0, 2.2 * s))
    _rgb(ctx, c)
    ctx.move_to(x, y)
    ctx.curve_to(x - 3 * s, y - 8 * s, x + 4 * s, y - 14 * s, x + (b - 1) * 6 * s, y - 22 * s * (0.6 + 0.4 * b / 2))
    ctx.stroke()


# ---------------------------------------------------------------- điểm vào
def draw(ctx, W, H, t=0.0, cam_x=0.0, layer="all", tod="morning"):
    """Vẽ bối cảnh Đồn Hà Hồi. layer: sky|far|mid|near|all. cam_x tính bằng mét, thị sai theo PARALLAX."""
    env = _env(tod)
    off_base = cam_x * PX_PER_M
    names = ["sky", "far", "mid", "near"] if layer == "all" else [layer]
    for name in names:
        if name not in PARALLAX:
            continue
        off = off_base * PARALLAX[name]
        ctx.save()
        if name == "sky":
            _sky(ctx, W, H, env, t)
        elif name == "far":
            _far(ctx, W, H, env, off)
        elif name == "mid":
            _mid(ctx, W, H, env, off, t)
        elif name == "near":
            _near(ctx, W, H, env, off, t)
        ctx.restore()
