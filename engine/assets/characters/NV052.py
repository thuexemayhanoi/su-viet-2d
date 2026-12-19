# -*- coding: utf-8 -*-
"""NV052 - Trình Bảo, tướng Nam Hán (931-937). Vẽ cutout bằng cairo.
Giáp lục, mũ sắt nhọn có vành và quai, kiếm; cưỡi ngựa khi toàn thân.
Ánh sáng từ trái trên: mảng sáng lệch trái-trên, mảng tối đổ khối phải-dưới."""
import math
from engine.rig import (_seg, _poly, _circle, _pt, hex2rgb, shade, mix, OUTLINE,
                        draw_human, draw_horse, pose)

META = {"id": "NV052", "ten": "Trình Bảo", "height": 1.0}

TAU = math.tau
LW = 0.07                        # nét viền khuôn mặt (đơn vị đầu = 1)
SKIN_DARK = (0.30, 0.18, 0.10)
INK = (0.12, 0.07, 0.04)
LIGHT_DIR = (-0.6, -0.8)         # hướng tới nguồn sáng (trái trên)

# (ngoài trái, trong trái, trong phải, ngoài phải) - y lông mày; vành mũ ở y=-0.22
BROW_Y = {
    "neutral":    (0.02, 0.00, 0.00, 0.02),
    "angry":      (-0.10, 0.06, 0.06, -0.10),
    "determined": (-0.02, -0.02, -0.02, -0.02),
    "sad":        (0.06, -0.08, -0.08, 0.06),
    "shout":      (-0.08, -0.08, -0.08, -0.08),
    "smile":      (0.00, 0.02, 0.02, 0.00),
    "fear":       (-0.04, -0.12, -0.12, -0.04),
}
OPEN = {"neutral": 0.8, "angry": 0.55, "determined": 0.6, "sad": 0.7,
        "shout": 1.0, "smile": 0.3, "fear": 1.25}
MOUTH_DY = {"neutral": 0.0, "angry": 0.04, "determined": 0.01, "sad": 0.07,
            "shout": 0.0, "smile": -0.06, "fear": 0.03}

# Khẩu hình: (rx, ry, kiểu)
#  X: ngậm (M,B,P)  F: răng chạm môi dưới (F,V)  A: mở rộng  E: mở vừa
#  I: cười nhỏ, răng  O: tròn  U: môi chu nhỏ  T: hé (T,D,N,L)
#  S: khe hẹp có răng (S,X,CH)  K: mở họng (K,G,NG,H)  R: nghỉ, môi khép hờ
VOWEL = {
    "A": (0.12, 0.13), "E": (0.14, 0.07), "I": (0.15, 0.03),
    "O": (0.07, 0.09), "U": (0.04, 0.035), "T": (0.10, 0.04),
    "S": (0.12, 0.018), "K": (0.09, 0.11), "R": (0.10, 0.012),
}


def _c(ctx, rgb, a=1.0):
    ctx.set_source_rgba(rgb[0], rgb[1], rgb[2], a)


def _ell(ctx, x, y, rx, ry, rgb, lw=0.0, a=1.0):
    """Ellipse trong hệ hiện tại; lw theo đơn vị hệ hiện tại."""
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, TAU)
    ctx.restore()
    _c(ctx, rgb, a)
    if lw:
        ctx.fill_preserve(); ctx.set_line_width(lw); _c(ctx, OUTLINE); ctx.stroke()
    else:
        ctx.fill()


def _stroke(ctx, pts, rgb, w, closed=False):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    if closed:
        ctx.close_path()
    ctx.set_line_width(w); ctx.set_line_cap(1); _c(ctx, rgb); ctx.stroke()


def _lit(ctx, pts, base, lw=1.5):
    """Mảng màu phẳng có ánh sáng trái trên: nền tối, lớp sáng lệch theo LIGHT_DIR,
    và dải tối ở mép đối diện nguồn sáng (đổ khối)."""
    _poly(ctx, pts, shade(base, 0.62), lw=lw)
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    dx, dy = LIGHT_DIR
    lp = [(cx + (x - cx) * 0.86 - dx * 4, cy + (y - cy) * 0.86 - dy * 4) for x, y in pts]
    _poly(ctx, lp, base, outline=False)


def _shade_edge(ctx, pts, rgb, w=4.0):
    """Dải tối trên mép phải/dưới của một mảng (bóng tự đổ)."""
    ctx.save()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()
    ctx.clip()
    ctx.set_line_width(w * 2); _c(ctx, rgb); ctx.move_to(-999, 999)
    ctx.restore()


# ---------------------------------------------------------------- khuôn mặt
def _face(ctx, expr, mouth, beard):
    """Nét mặt trong hệ đơn vị đầu (bán kính 1, tâm (0,0)). Vành mũ ở y<-0.22 che phần trên."""
    by = BROW_Y.get(expr, BROW_Y["neutral"])
    op = OPEN.get(expr, 0.8)
    ink = INK
    skin = (0.85, 0.68, 0.50)
    # tai
    for sx in (-1, 1):
        _ell(ctx, sx * 0.96, 0.10, 0.14, 0.22, shade(skin, 0.9), lw=LW * 0.8)
    # gò má đổ bóng bên phải (nguồn sáng trái)
    _ell(ctx, 0.36, 0.30, 0.22, 0.18, shade(skin, 0.82), a=0.6)
    # râu cằm và ria
    if beard:
        _poly(ctx, [(-0.16, 0.48), (0.16, 0.48), (0.10, 0.96), (0.0, 1.04), (-0.10, 0.96)],
              (0.10, 0.08, 0.07), lw=LW * 0.6)
    # lông mày: dày dần về phía sống mũi
    for side, (o, i) in ((-1, (by[0], by[1])), (1, (by[3], by[2]))):
        pts = [(side * 0.44, o + 0.03), (side * 0.28, (o + i) / 2 - 0.01), (side * 0.10, i)]
        _stroke(ctx, pts, ink, LW * (1.9 if expr in ("determined", "angry") else 1.4))
    # mắt
    for sx in (-0.24, 0.24):
        if expr == "smile":
            ctx.new_path()
            ctx.arc(sx, 0.09, 0.10, math.pi * 1.15, math.pi * 1.85)
            ctx.set_line_width(LW * 1.3); _c(ctx, ink); ctx.stroke()
            continue
        _ell(ctx, sx, 0.10, 0.13, 0.07 * op, (0.97, 0.95, 0.90), lw=LW * 0.7)
        _ell(ctx, sx + 0.02 * (1 if sx > 0 else -1), 0.10, 0.045, 0.045 * min(1.3, op + 0.3), (0.05, 0.03, 0.02))
        _ell(ctx, sx + 0.035, 0.085, 0.013, 0.013, (1, 1, 1), a=0.9)  # điểm sáng mắt
        inn = 1 if sx > 0 else -1
        if expr in ("angry", "determined"):
            _stroke(ctx, [(sx - 0.14 * inn, 0.04 - 0.02 * inn), (sx + 0.14 * inn, 0.02 + 0.05 * inn)], ink, LW * 1.3)
        elif expr == "sad":
            _stroke(ctx, [(sx - 0.12, 0.05), (sx + 0.12, 0.03)], ink, LW * 0.9)
        elif expr == "fear":
            _stroke(ctx, [(sx - 0.12, 0.02), (sx + 0.12, 0.02)], ink, LW * 0.8)
    # nếp nhăn: trán (angry/fear/shout), má (smile)
    if expr in ("angry", "shout", "fear"):
        for y in (-0.10, -0.04):
            _stroke(ctx, [(-0.40, y), (-0.12, y - 0.02)], SKIN_DARK, LW * 0.6)
            _stroke(ctx, [(0.12, y - 0.02), (0.40, y)], SKIN_DARK, LW * 0.6)
    if expr == "smile":
        _stroke(ctx, [(-0.44, 0.38), (-0.36, 0.50)], SKIN_DARK, LW * 0.7)
        _stroke(ctx, [(0.44, 0.38), (0.36, 0.50)], SKIN_DARK, LW * 0.7)
    # sống mũi + cánh mũi (đổ bóng phải)
    _stroke(ctx, [(0.02, 0.14), (0.02, 0.24)], SKIN_DARK, LW * 0.7)
    _stroke(ctx, [(-0.08, 0.28), (0.0, 0.31), (0.09, 0.28)], SKIN_DARK, LW * 0.9)
    # ria mép
    _poly(ctx, [(-0.24, 0.42), (0.0, 0.36), (0.24, 0.42), (0.18, 0.48), (0.0, 0.44), (-0.18, 0.48)],
          (0.10, 0.08, 0.07), lw=LW * 0.5)
    _mouth(ctx, mouth, expr)


def _mouth(ctx, m, expr):
    cy = 0.60 + MOUTH_DY.get(expr, 0.0) * 0.3
    lip = (0.50, 0.24, 0.20)
    dark = (0.26, 0.07, 0.06)
    dy = MOUTH_DY.get(expr, 0.0)
    if m == "X":                         # ngậm: M, B, P
        ctx.new_path()
        ctx.move_to(-0.14, 0.60 + dy)
        ctx.curve_to(-0.05, 0.60 + dy * 0.3, 0.05, 0.60 + dy * 0.3, 0.14, 0.60 + dy)
        ctx.set_line_width(LW * 1.5); ctx.set_line_cap(1); _c(ctx, lip); ctx.stroke()
        return
    if m == "F":                         # F, V: răng trên chạm môi dưới
        _poly(ctx, [(-0.10, 0.54), (0.10, 0.54), (0.10, 0.58), (-0.10, 0.58)], (0.96, 0.95, 0.92), lw=LW * 0.5)
        _ell(ctx, 0, 0.63, 0.11, 0.035, lip, lw=LW * 0.7)
        return
    rx, ry = VOWEL.get(m, (0.10, 0.05))
    ry *= 1.35 if expr == "shout" else 1.0
    if m == "S":                         # khe hẹp có răng
        _poly(ctx, [(-rx, cy - 0.02), (rx, cy - 0.02), (rx, cy + 0.02), (-rx, cy + 0.02)], (0.95, 0.94, 0.90), lw=LW * 0.5)
        return
    if m == "R":                         # nghỉ: môi khép hờ
        ctx.new_path(); ctx.move_to(-rx, cy); ctx.line_to(rx, cy + 0.01)
        ctx.set_line_width(LW * 1.2); _c(ctx, dark); ctx.stroke()
        return
    _ell(ctx, 0, cy, rx, ry, dark, lw=LW * 1.2)
    if m in ("E", "I", "A", "K") and ry > 0.04:   # hàng răng trên
        _poly(ctx, [(-rx * 0.8, cy - ry * 0.95), (rx * 0.8, cy - ry * 0.95),
                    (rx * 0.8, cy - ry * 0.45), (-rx * 0.8, cy - ry * 0.45)], (0.95, 0.94, 0.90), outline=False)
    if m == "T":                         # lưỡi chạm răng
        _ell(ctx, 0, cy + 0.02, rx * 0.5, ry * 0.5, (0.70, 0.30, 0.30), outline=False)
    if m == "U":                         # môi chu
        ctx.set_line_width(LW * 1.5); _c(ctx, lip)
        ctx.arc(0, cy, rx + 0.02, 0, TAU); ctx.stroke()


# ---------------------------------------------------------------- cận cảnh
def _helmet(ctx, metal, trim):
    """Mũ sắt nhọn: vòm, vành che trán (y=-0.22), quai cằm, đỉnh nhọn có tua."""
    ctx.new_path(); ctx.move_to(-1.10, -0.22)
    ctx.arc(0, -0.22, 1.10, math.pi, TAU); ctx.close_path()
    _c(ctx, shade(metal, 0.9)); ctx.fill_preserve()
    ctx.set_line_width(0.07); _c(ctx, OUTLINE); ctx.stroke()
    # bóng sáng trên vòm (trái trên)
    ctx.new_path(); ctx.arc(-0.35, -0.62, 0.42, math.pi * 1.1, math.pi * 1.55)
    ctx.set_line_width(0.10); _c(ctx, mix(metal, (1, 1, 1), 0.45)); ctx.stroke()
    # vành mũ
    _poly(ctx, [(-1.18, -0.20), (1.18, -0.20), (1.12, -0.06), (-1.12, -0.06)], trim, lw=0.05)
    # quai cằm
    _seg(ctx, (-0.92, -0.10), (-0.84, 0.46), 0.08, (0.2, 0.15, 0.10), outline=False)
    _seg(ctx, (0.92, -0.10), (0.84, 0.46), 0.08, (0.2, 0.15, 0.10), outline=False)
    # đỉnh nhọn
    _poly(ctx, [(-0.10, -1.02), (0.10, -1.02), (0.0, -1.58)], metal, lw=0.05)
    _circle(ctx, 0, -1.60, 0.12, trim, lw=0.05)


def _bust(ctx, kit, expr, mouth, ph):
    cloth = hex2rgb(kit.get("mau_ao", "#1B5E20"))
    armor = hex2rgb(kit.get("mau_giap", "#2E7D32"))
    trim = hex2rgb(kit.get("mau_vien", "#C8E6C9"))
    skin = hex2rgb(kit.get("mau_da", "#D9B38C"))
    metal = (0.62, 0.64, 0.62)
    # thân áo và giáp lục (gốc giữa ngực)
    _lit(ctx, [(-60, -46), (60, -46), (68, 62), (-68, 62)], cloth)
    _lit(ctx, [(-50, -40), (50, -40), (56, 6), (-56, 6)], armor)
    for y in range(-28, 6, 11):          # dải lá giáp
        _seg(ctx, (-52, y), (52, y + 2), 1.6, shade(armor, 0.62), outline=False)
    _poly(ctx, [(-24, -46), (24, -46), (0, -14)], shade(cloth, 1.15), lw=1.5)   # cổ áo V
    _seg(ctx, (-24, -46), (24, -46), 3, trim, outline=False)
    _poly(ctx, [(-22, -64), (22, -64), (24, -44), (-24, -44)], shade(skin, 0.75), lw=1.5)  # cổ
    for sx in (-1, 1):                   # vai giáp
        _circle(ctx, sx * 56, -40, 22, armor, lw=2)
        ctx.new_path(); ctx.arc(sx * 56, -40, 16, math.pi * 1.1, math.pi * 1.9)
        ctx.set_line_width(2.5); _c(ctx, trim); ctx.stroke()
    # đầu: tâm (0,-88), đơn vị 30 px
    ctx.save()
    ctx.translate(0, -88); ctx.scale(30, 30)
    _ell(ctx, 0, 0, 1.0, 1.1, shade(skin, 0.7), lw=0.07)
    _ell(ctx, -0.06, -0.04, 0.92, 1.0, skin)
    _ell(ctx, 0.42, 0.20, 0.45, 0.80, shade(skin, 0.78), a=0.55)   # bóng phải
    _helmet(ctx, metal, trim)
    _face(ctx, expr, mouth, beard=True)
    ctx.restore()


# ---------------------------------------------------------------- toàn thân
def _shadow(ctx, rx=120, ry=10):
    _ell(ctx, 0, 2, rx, ry, (0.0, 0.0, 0.0), a=0.28)


def _full(ctx, kit, anim, ph, expr, mouth):
    _shadow(ctx)
    if anim in ("die", "dead"):
        rot = -95 * min(1.0, ph * 1.3) if anim == "die" else -95
        ctx.save(); ctx.translate(-20, 0)
        draw_human(ctx, kit, "sword_shield", anim, ph, 1.0, cape=True, beard=True)
        ctx.translate(-10, 0); ctx.rotate(math.radians(rot)); ctx.translate(0, -92)
        ctx.save(); ctx.scale(9.5, 9.5)
        _face(ctx, expr, mouth, beard=True)
        ctx.restore(); ctx.restore()
        return
    h_anim = anim if anim in ("walk", "run", "attack") else "idle"
    draw_horse(ctx, kit, h_anim, ph, rider_unit="sword_shield", mongol=False, general=False)
    # đầu người cưỡi: khớp với vai thật (pose idle/attack, cùng công thức draw_horse)
    hbob = (6 if h_anim in ("run", "attack") else 2) * abs(math.sin(TAU * ph))
    rp = pose("attack" if h_anim == "attack" else "idle", ph, "slash")
    lean = rp["lean"]
    sh = _pt((0, -28), 180 + lean, 30)
    hd = _pt(sh, 180 + lean, 12)
    ctx.save()
    ctx.translate(-4 + hd[0], -70 - hbob + hd[1] - 6)   # nâng mặt lên để nằm trong mũ
    ctx.scale(9.5, 9.5)
    _face(ctx, expr, mouth, beard=True)
    ctx.restore()


# ---------------------------------------------------------------- điểm vào
def draw(ctx, kit, anim="idle", ph=0.0, view="full", expr="neutral", mouth="R"):
    """view="full": toàn thân, gốc tại điểm chạm đất, 100 đơn vị = 1,8 m.
    view="bust": cận cảnh nửa người, gốc giữa ngực, đầu cao ~60 đơn vị.
    mouth: X F A E I O U T S K R (khẩu hình tiếng Việt)."""
    if expr not in OPEN:
        expr = "neutral"
    if mouth not in VOWEL and mouth not in ("X", "F"):
        mouth = "R"
    ctx.save()
    if view == "bust":
        _bust(ctx, kit, expr, mouth, ph)
    else:
        _full(ctx, kit, anim, ph, expr, mouth)
    ctx.restore()
