# -*- coding: utf-8 -*-
"""DC05 (mã tạm) - Văn thư để trắng: sổ khâu gáy / sổ mở / cuộn giấy.

Đạo cụ tượng trưng ("sổ Dương Đình Nghệ tượng trưng", "văn tự trắng, không phục dựng chiếu thư").
CỐ Ý KHÔNG CÓ CHỮ: không vẽ chữ Hán/Nôm hay ký tự giả; chỉ mặt giấy, nếp và đường kẻ mờ.
Chưa có mã trong Excel: chủ dự án cấp mã chính thức rồi đổi tên file. Vẽ hoàn toàn bằng code.
Gốc tọa độ = tâm đáy chạm mặt bàn. Đơn vị: 100 = 1,8 m (sổ ~25 cm ≈ 14 đơn vị). Nguồn sáng trên-trái.
form: "so" (sổ đóng, khâu chỉ gáy) | "so_mo" (sổ mở hai trang trắng) | "cuon" (cuộn giấy trục gỗ, mở một phần)
      | "thu" (bức thư: tờ giấy dó gấp ba nằm phẳng, nếp gấp rõ, mép phải hơi vểnh; không chữ)
      | "to" (một tờ/mảnh giấy dó mỏng nằm phẳng, góc hơi quăn; ink=True: vài vệt mực mờ nhòe, không thành nét chữ).
state: normal | broken (mép rách, ố) | burning (mép cháy sém, lửa nhỏ ở góc — không dùng nếu không có trong kịch bản).
anim: idle (trang khẽ lay), walk/run (nhấc lên), attack (đặt xuống).
"""
import math
import cairo

META = {"id": "DC05", "ten": "Văn thư để trắng: sổ / cuộn (mã tạm)", "length_m": 0.25, "kind": "prop",
        "provisional": True, "no_text": True}

TAU = math.tau
OUTLINE = (0.10, 0.07, 0.05)
PAPER = (0.93, 0.88, 0.74)          # giấy dó ngả vàng
PAPER_D = (0.78, 0.71, 0.55)
COVER = (0.47, 0.30, 0.20)          # bìa nâu
THREAD = (0.85, 0.80, 0.70)
ROD = (0.40, 0.25, 0.14)
LW = 0.35


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _path(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _fs(ctx, pts, col, lw=LW):
    _path(ctx, pts)
    _c(ctx, col)
    ctx.fill_preserve()
    ctx.set_line_width(lw)
    _c(ctx, OUTLINE)
    ctx.stroke()


def _shade(ctx, pts, x0, x1):
    _path(ctx, pts)
    g = cairo.LinearGradient(x0, 0, x1, 0)
    g.add_color_stop_rgba(0, 1, 0.98, 0.9, 0.18)
    g.add_color_stop_rgba(0.5, 1, 1, 1, 0.0)
    g.add_color_stop_rgba(1, 0.1, 0.07, 0.03, 0.30)
    ctx.set_source(g)
    ctx.fill()


def _shadow(ctx, w):
    ctx.save()
    ctx.translate(1.2, 0.25)
    ctx.scale(w, 1.1)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.25)
    ctx.fill()


def _ruling(ctx, pts_top_left, pts_top_right, pts_bot_left, n, a=0.18):
    """Đường kẻ cột mờ (giấy kẻ sẵn để trống), không phải chữ."""
    (x0, y0), (x1, y1), (x2, y2) = pts_top_left, pts_top_right, pts_bot_left
    for i in range(1, n):
        u = i / n
        ax, ay = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        bx, by = ax + (x2 - x0), ay + (y2 - y0)
        ctx.move_to(ax, ay)
        ctx.line_to(bx, by)
    ctx.set_line_width(0.12)
    ctx.set_source_rgba(0.55, 0.20, 0.12, a)
    ctx.stroke()


def _burn(ctx, x, y, ph):
    for k, (dx, h) in enumerate(((0.0, 3.2), (0.9, 2.2), (-0.8, 1.8))):
        f = 1.0 + 0.25 * math.sin(TAU * (ph * 3 + k * 0.3))
        ctx.move_to(x + dx - 0.7, y)
        ctx.curve_to(x + dx - 0.9, y - h * f * 0.5, x + dx, y - h * f * 0.8, x + dx + 0.1, y - h * f)
        ctx.curve_to(x + dx + 0.3, y - h * f * 0.6, x + dx + 0.8, y - h * f * 0.4, x + dx + 0.7, y)
        ctx.close_path()
        ctx.set_source_rgba(1.0, 0.62 + 0.15 * k, 0.15, 0.9)
        ctx.fill()


def _so(ctx, anim, ph, state):
    _shadow(ctx, 9.5)
    # khối giấy (cạnh dày) + bìa
    side = [(-7.5, 0), (7.5, 0), (7.5, -1.6), (-7.5, -1.6)]
    _fs(ctx, side, PAPER_D)
    for i in range(1, 4):
        ctx.move_to(-7.3, -i * 0.4)
        ctx.line_to(7.3, -i * 0.4)
    ctx.set_line_width(0.1)
    _c(ctx, OUTLINE, 0.4)
    ctx.stroke()
    top = [(-7.5, -1.6), (7.5, -1.6), (5.6, -6.8), (-9.4, -6.8)]
    _fs(ctx, top, COVER)
    _shade(ctx, top, -9.4, 7.5)
    # nhãn bìa để trắng
    lab = [(-6.6, -2.6), (-4.9, -2.6), (-6.2, -5.9), (-7.9, -5.9)]
    _fs(ctx, lab, PAPER, lw=0.2)
    # gáy khâu chỉ (bên phải ảnh)
    for i in range(4):
        u = (i + 0.5) / 4
        x = 7.5 + (5.6 - 7.5) * u - 0.6
        y = -1.6 + (-6.8 + 1.6) * u
        ctx.move_to(x - 0.8, y)
        ctx.line_to(x + 0.7, y)
    ctx.set_line_width(0.28)
    _c(ctx, THREAD)
    ctx.stroke()
    if state == "broken":
        ctx.move_to(-9.4, -6.8)
        ctx.line_to(-7.6, -6.8)
        ctx.line_to(-8.3, -5.6)
        ctx.line_to(-8.8, -6.2)
        ctx.close_path()
        _c(ctx, PAPER_D)
        ctx.fill()
    if state == "burning":
        _burn(ctx, -8.8, -6.0, ph)


def _so_mo(ctx, anim, ph, state):
    _shadow(ctx, 13.0)
    lift = 0.35 * math.sin(TAU * ph) if anim == "idle" else 0.0
    # bìa dưới
    _fs(ctx, [(-13.0, 0), (13.0, 0), (12.0, -1.0), (-12.0, -1.0)], COVER)
    # hai trang cong
    for d in (-1, 1):
        pts_top = (d * 0.4, -1.4)
        ctx.move_to(0, -0.6)
        ctx.curve_to(d * 3.0, -2.0 - lift * (d > 0), d * 9.0, -1.8, d * 11.8, -1.2)
        ctx.line_to(d * 10.6, -7.6 - lift * (d > 0))
        ctx.curve_to(d * 8.0, -8.2, d * 3.0, -8.4, 0, -7.0)
        ctx.close_path()
        _c(ctx, PAPER if d < 0 else (0.90, 0.85, 0.70))
        ctx.fill_preserve()
        ctx.set_line_width(LW)
        _c(ctx, OUTLINE)
        ctx.stroke()
        _ruling(ctx, (d * 1.6, -7.2), (d * 9.8, -7.4), (d * 2.2, -1.6), 7)
        del pts_top
    # bóng gáy giữa
    g = cairo.LinearGradient(-2.0, 0, 2.0, 0)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.0)
    g.add_color_stop_rgba(0.5, 0.2, 0.12, 0.05, 0.35)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.0)
    ctx.rectangle(-2.0, -8.0, 4.0, 7.4)
    ctx.set_source(g)
    ctx.fill()
    if state == "burning":
        _burn(ctx, 10.4, -6.8, ph)


def _cuon(ctx, anim, ph, state):
    _shadow(ctx, 12.0)
    # phần giấy đã mở trải phẳng (nhìn 3/4)
    sheet = [(-10.0, -1.4), (6.5, -1.4), (5.0, -7.4), (-11.5, -7.4)]
    _fs(ctx, sheet, PAPER)
    _shade(ctx, sheet, -11.5, 6.5)
    _ruling(ctx, (-10.2, -7.2), (4.6, -7.2), (-9.0, -1.6), 9)
    if state == "broken":
        _fs(ctx, [(-11.5, -7.4), (-9.6, -7.4), (-10.3, -6.0)], PAPER_D, lw=0.2)
    # cuộn còn lại bên phải + trục gỗ
    ctx.save()
    ctx.translate(7.4, -4.4)
    ctx.rotate(math.radians(-14))
    ctx.rectangle(-1.9, -4.0, 3.8, 8.0)
    _c(ctx, PAPER_D)
    ctx.fill_preserve()
    ctx.set_line_width(LW)
    _c(ctx, OUTLINE)
    ctx.stroke()
    for dy in (-4.6, 4.6):
        ctx.arc(0, dy, 1.0, 0, TAU)
        _c(ctx, ROD)
        ctx.fill_preserve()
        ctx.set_line_width(0.3)
        _c(ctx, OUTLINE)
        ctx.stroke()
    ctx.restore()
    # trục gỗ bên trái
    ctx.rectangle(-12.4, -8.0, 1.0, 7.2)
    _c(ctx, ROD)
    ctx.fill_preserve()
    ctx.set_line_width(0.3)
    _c(ctx, OUTLINE)
    ctx.stroke()
    if state == "burning":
        _burn(ctx, -10.8, -6.6, ph)


def _thu(ctx, anim, ph, state):
    """bức thư gấp ba nằm phẳng, nhìn 3/4 từ trên (21/12, báo cáo P24-S07: 'cận bức thư chưa gửi' từng vẽ
    thành cuốn sổ dày). Ba ô giấy hơi lệch sáng tối theo nếp; ô phải hơi vểnh."""
    _shadow(ctx, 8.4)
    yb, yt = -0.4, -4.2
    xb0, xb1 = -7.6, 6.4            # cạnh gần (dài hơn)
    xt0, xt1 = -5.8, 4.8            # cạnh xa (ngắn hơn: phối cảnh)

    def bot(u):
        return (xb0 + (xb1 - xb0) * u, yb)

    def top(u):
        return (xt0 + (xt1 - xt0) * u, yt)

    shades = (PAPER, (0.89, 0.83, 0.68), (0.95, 0.91, 0.79))
    lift = 0.7 + (0.12 * math.sin(TAU * ph) if anim == "idle" else 0.0)
    for i, col in enumerate(shades):
        u0, u1 = i / 3, (i + 1) / 3
        pts = [bot(u0), bot(u1), top(u1), top(u0)]
        if i == 2:                   # ô phải vểnh theo nếp cũ: mép ngoài nhấc lên
            pts = [bot(u0), (bot(u1)[0], yb - lift), (top(u1)[0], yt - lift * 0.7), top(u0)]
        _fs(ctx, pts, col, lw=0.3)
    # nếp gấp: vệt tối + chỉ sáng
    for u in (1 / 3, 2 / 3):
        a, b = top(u), bot(u)
        ctx.move_to(*a); ctx.line_to(*b)
        ctx.set_line_width(0.16)
        _c(ctx, PAPER_D)
        ctx.stroke()
        ctx.move_to(a[0] + 0.15, a[1]); ctx.line_to(b[0] + 0.15, b[1])
        ctx.set_line_width(0.07)
        ctx.set_source_rgba(1, 1, 1, 0.55)
        ctx.stroke()
    if state == "broken":
        _fs(ctx, [top(0), (top(0)[0] + 1.6, yt), (top(0)[0] + 0.5, yt + 1.1)], PAPER_D, lw=0.2)
    if state == "burning":
        _burn(ctx, xt0 + 0.8, yt + 0.5, ph)


def _to(ctx, anim, ph, state, ink=False):
    """một tờ giấy dó mỏng nằm phẳng, nhìn 3/4 từ trên (21/12, báo cáo P26-S01-B06: 'một mảnh giấy có chữ' từng vẽ
    thành cuốn sổ bìa nâu dày). Không vẽ chữ: khi ink, chỉ vài dải mực nhòe mờ theo cột, như nhìn ngoài tiêu cự."""
    _shadow(ctx, 7.6)
    yb, yt = -0.25, -5.6
    xb0, xb1 = -6.6, 5.8            # cạnh gần
    xt0, xt1 = -5.0, 4.4            # cạnh xa (phối cảnh)
    curl = 0.55 + (0.10 * math.sin(TAU * ph) if anim == "idle" else 0.0)
    sheet = [(xb0, yb), (xb1 - 1.3, yb), (xb1, yb - 1.1 - curl * 0.4), (xt1, yt), (xt0, yt)]
    _fs(ctx, sheet, PAPER, lw=0.16)
    _shade(ctx, sheet, xt0, xb1)
    # góc phải gần quăn lên: mặt sau giấy hơi tối hơn
    _fs(ctx, [(xb1 - 1.3, yb), (xb1, yb - 1.1 - curl * 0.4), (xb1 - 0.85, yb - 0.45 - curl * 0.8)], PAPER_D, lw=0.12)
    # thớ giấy dó: vài sợi mảnh sáng
    for k, u in enumerate((0.22, 0.47, 0.71)):
        ax, ay = xt0 + (xt1 - xt0) * u, yt + 0.3
        ctx.move_to(ax, ay); ctx.line_to(xb0 + (xb1 - 1.3 - xb0) * (u + 0.03 * (k - 1)), yb - 0.3)
        ctx.set_line_width(0.06); ctx.set_source_rgba(1, 1, 1, 0.35); ctx.stroke()
    if ink:
        n = 6
        for i in range(n):
            u = (i + 0.7) / (n + 0.6)
            ax, ay = xt1 + (xt0 - xt1) * u, yt + 0.7      # cột viết từ phải sang trái
            bx, by = xb1 - 1.3 + (xb0 - xb1 + 1.3) * u, yb - 0.9
            L = 0.35 + 0.5 * ((i * 37) % 5) / 4            # cột dài ngắn khác nhau
            g = cairo.LinearGradient(ax, ay, bx, by)
            g.add_color_stop_rgba(0, 0.12, 0.09, 0.07, 0.0)
            g.add_color_stop_rgba(0.08, 0.12, 0.09, 0.07, 0.30)
            g.add_color_stop_rgba(L, 0.12, 0.09, 0.07, 0.26)
            g.add_color_stop_rgba(min(1.0, L + 0.08), 0.12, 0.09, 0.07, 0.0)
            ctx.move_to(ax, ay); ctx.line_to(bx, by)
            ctx.set_line_width(0.42); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_source(g); ctx.stroke()
    if state == "broken":
        _fs(ctx, [(xt0, yt), (xt0 + 1.4, yt), (xt0 + 0.4, yt + 1.0)], PAPER_D, lw=0.2)
    if state == "burning":
        _burn(ctx, xt0 + 0.8, yt + 0.5, ph)


def draw(ctx, kit=None, anim="idle", ph=0.0, state="normal", form="so", ink=False):
    ph = ph % 1.0
    ctx.save()
    if anim in ("walk", "run"):
        ctx.translate(0, -2.0 - 0.8 * math.sin(TAU * ph))
        ctx.rotate(math.radians(-4.0 * math.sin(TAU * ph)))
    elif anim == "attack":
        ctx.translate(0, -1.6 * max(0.0, 1.0 - ph * 2.0))
    if form == "to":
        _to(ctx, anim, ph, state, ink=ink)
    else:
        {"so_mo": _so_mo, "cuon": _cuon, "thu": _thu}.get(form, _so)(ctx, anim, ph, state)
    ctx.restore()
