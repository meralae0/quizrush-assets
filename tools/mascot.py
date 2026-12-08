"""Q-Bo, la mascotte de Quiz Rush Show (dessin vectoriel original, PIL).
draw(pose, t, mouth, blink, size) -> image RGBA carrée.
Poses : 'idle', 'point', 'think', 'joy', 'wave'."""
import math
from PIL import Image, ImageDraw

PURPLE = (138, 92, 255); PURPLE_D = (104, 64, 220); NAVY = (29, 18, 56)
PINK = (255, 59, 107); YEL = (255, 200, 61); WHITE = (255, 255, 255)
SS = 3  # suréchantillonnage pour l'anticrénelage


def _line(d, pts, w, fill):
    d.line(pts, fill=fill, width=w, joint='curve')
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=fill)


def draw(pose='idle', t=0.0, mouth=0.0, blink=False, size=320):
    S = size * SS; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    u = S / 320.0
    def P(x, y): return (x * u, y * u)
    cx, cy, r = 160, 175, 92
    tilt = 0
    if pose == 'think': tilt = 6
    ox = tilt
    # ombre au sol
    d.ellipse([*P(95, 282), *P(225, 300)], fill=(20, 10, 40, 110))
    # queue du Q
    _line(d, [P(cx + 55, cy + 60), P(cx + 92, cy + 98)], int(26 * u), PURPLE_D)
    # bras (derrière le corps pour l'épaule)
    arm = int(14 * u)
    if pose == 'point':
        _line(d, [P(cx + 80, cy + 10), P(cx + 118, cy - 40), P(cx + 128, cy - 78)], arm, PURPLE_D)
        d.ellipse([*P(cx + 116, cy - 96), *P(cx + 140, cy - 72)], fill=PURPLE_D)
        _line(d, [P(cx - 80, cy + 20), P(cx - 105, cy + 60)], arm, PURPLE_D)
    elif pose == 'joy':
        a = math.sin(t * 18) * 8
        _line(d, [P(cx - 75, cy - 20), P(cx - 112, cy - 70 + a), P(cx - 118, cy - 108 + a)], arm, PURPLE_D)
        _line(d, [P(cx + 75, cy - 20), P(cx + 112, cy - 70 - a), P(cx + 118, cy - 108 - a)], arm, PURPLE_D)
    elif pose == 'wave':
        a = math.sin(t * 10) * 14
        _line(d, [P(cx + 78, cy - 10), P(cx + 118 + a, cy - 62), P(cx + 124 + a * 1.4, cy - 100)], arm, PURPLE_D)
        _line(d, [P(cx - 80, cy + 20), P(cx - 105, cy + 60)], arm, PURPLE_D)
    elif pose == 'think':
        _line(d, [P(cx - 80, cy + 20), P(cx - 105, cy + 60)], arm, PURPLE_D)
    else:
        _line(d, [P(cx - 80, cy + 20), P(cx - 105, cy + 62)], arm, PURPLE_D)
        _line(d, [P(cx + 80, cy + 20), P(cx + 105, cy + 62)], arm, PURPLE_D)
    # corps
    d.ellipse([*P(cx - r + ox, cy - r), *P(cx + r + ox, cy + r)], fill=PURPLE)
    d.ellipse([*P(cx - r + 14 + ox, cy - r + 10), *P(cx - r + 60 + ox, cy - r + 44)], fill=(170, 135, 255))
    # casque micro
    hw = int(9 * u)
    d.arc([*P(cx - r - 4 + ox, cy - r - 14), *P(cx + r + 4 + ox, cy + r - 30)], 190, 350, fill=NAVY, width=hw)
    for sx in (-1, 1):
        x0 = cx + sx * (r + 2) + ox
        d.rounded_rectangle([*P(x0 - 11, cy - 30), *P(x0 + 11, cy + 14)], radius=int(9 * u), fill=PINK)
    _line(d, [P(cx - r + ox, cy + 6), P(cx - r + 6 + ox, cy + 40), P(cx - 40 + ox, cy + 52)], int(5 * u), NAVY)
    d.ellipse([*P(cx - 46 + ox, cy + 44), *P(cx - 30 + ox, cy + 60)], fill=YEL)
    # yeux
    ex1, ex2, ey = cx - 30 + ox, cx + 28 + ox, cy - 18
    if pose == 'joy':
        for ex in (ex1, ex2):
            d.arc([*P(ex - 15, ey - 10), *P(ex + 15, ey + 16)], 200, 340, fill=NAVY, width=int(7 * u))
    elif blink:
        for ex in (ex1, ex2):
            _line(d, [P(ex - 13, ey + 2), P(ex + 13, ey + 2)], int(6 * u), NAVY)
    else:
        lx, ly = (3, -7) if pose == 'think' else ((4, -3) if pose == 'point' else (2, 2))
        for ex in (ex1, ex2):
            d.ellipse([*P(ex - 15, ey - 19), *P(ex + 15, ey + 19)], fill=WHITE)
            d.ellipse([*P(ex - 8 + lx, ey - 8 + ly), *P(ex + 8 + lx, ey + 8 + ly)], fill=NAVY)
            d.ellipse([*P(ex - 3 + lx + 3, ey - 6 + ly), *P(ex + 2 + lx + 3, ey - 1 + ly)], fill=WHITE)
    # bouche
    mx, my = cx + ox, cy + 30
    m = max(0.0, min(1.0, mouth))
    if pose == 'joy':
        d.chord([*P(mx - 26, my - 18), *P(mx + 26, my + 26)], 0, 180, fill=NAVY)
        d.chord([*P(mx - 14, my + 6), *P(mx + 14, my + 26)], 0, 180, fill=PINK)
    elif m > 0.08:
        h = 6 + 24 * m
        d.ellipse([*P(mx - 18, my - h / 2), *P(mx + 18, my + h / 2)], fill=NAVY)
        d.ellipse([*P(mx - 10, my + h / 2 - 9), *P(mx + 10, my + h / 2 - 1)], fill=PINK)
    elif pose == 'think':
        _line(d, [P(mx - 12, my + 4), P(mx + 12, my - 2)], int(6 * u), NAVY)
    else:
        d.arc([*P(mx - 20, my - 14), *P(mx + 20, my + 12)], 20, 160, fill=NAVY, width=int(6 * u))
    # main sur le menton (pose « réfléchit ») + bulle « ? »
    if pose == 'think':
        _line(d, [P(cx + 80, cy + 30), P(cx + 40 + ox, cy + 60), P(cx + 22 + ox, cy + 52)], arm, PURPLE_D)
        d.ellipse([*P(cx + 10 + ox, cy + 40), *P(cx + 34 + ox, cy + 64)], fill=PURPLE_D)
        b = 0.5 + 0.5 * math.sin(t * 6)
        bx, by = 262, 52 - 6 * b
        d.ellipse([*P(bx - 34, by - 34), *P(bx + 34, by + 34)], fill=WHITE)
        d.ellipse([*P(bx - 44, by + 34), *P(bx - 30, by + 48)], fill=WHITE)
        qf = ImageDraw.ImageDraw(im)
        try:
            from PIL import ImageFont
            import render_quiz as R
            f = R.mont(int(46 * u))
        except Exception:
            f = None
        d.text(P(bx - 12, by - 28), '?', font=f, fill=PINK)
    if pose == 'joy':
        for k in range(5):
            ang = t * 3 + k * 1.256; rr = 140
            sx, sy = 160 + rr * math.cos(ang), 150 + rr * 0.8 * math.sin(ang)
            s = 9
            d.polygon([P(sx, sy - s), P(sx + s * .35, sy - s * .35), P(sx + s, sy), P(sx + s * .35, sy + s * .35),
                       P(sx, sy + s), P(sx - s * .35, sy + s * .35), P(sx - s, sy), P(sx - s * .35, sy - s * .35)], fill=YEL)
    return im.resize((size, size), Image.LANCZOS)


if __name__ == '__main__':
    import sys
    sys.path.insert(0, 'tools')
    strip = Image.new('RGBA', (320 * 5, 320), (40, 20, 80, 255))
    for k, p in enumerate(['idle', 'point', 'think', 'joy', 'wave']):
        im = draw(p, 0.3, 0.6 if p in ('point', 'idle') else 0, False)
        strip.alpha_composite(im, (320 * k, 0))
    strip.save('/tmp/qbo_poses.png')
