"""Extra explanation graphics for freezes (all on RGB uint8 frames, all thick solid lines in a given colour, no outlines).
Every number drawn is an ESTIMATE and is labelled as one.  Pass team colours as RGB tuples.

  offside_line(im, p_top, p_bottom, col, label='OFFSIDE LINE')       line across the pitch through the last defender (follow the pitch perspective!)
  gap_measure(im, a, b, metres, col, label='GAP')                      two-headed line between two players with a distance chip ("GAP  ABOUT 3 M")
  pressing_distance(im, defender, attacker, metres, col)               same, wording for pressing: "NO ONE CLOSER THAN 6 M"
  shot_speed(metres, frames, fps)                                      -> km/h from ball travel distance and number of frames it took
  shot_chip(im, xy, kmh, col)                                          chip: "SHOT  ABOUT 72 KM/H (EST.)"
  chance_quality(dist_m, angle_deg, header=False, penalty=False)       -> rough 0..1 scoring chance (a hand-made logistic model, NOT real xG)
  quality_bar(im, xy, p, col)                                          bar + "CHANCE QUALITY 40% (ROUGH)"
Use each in a freeze (ring, line, then chip) and add one plain-English caption line.
"""
import math, numpy as np
from PIL import Image, ImageDraw
from ui_common import font, ease

def _ov(im): i = Image.fromarray(im).convert('RGBA'); return i, Image.new('RGBA', i.size, (0, 0, 0, 0))
def _out(i, o): return np.asarray(Image.alpha_composite(i, o).convert('RGB'))
def _chip(d, x, y, text, col, size=46):
    f = font(size); w = d.textlength(text, font=f) + 36
    d.rounded_rectangle([x - w / 2, y - 31, x + w / 2, y + 31], 12, fill=(8, 12, 14, 235), outline=col + (255,), width=5)
    d.text((x, y), text, font=f, fill=(255, 255, 255, 255), anchor='mm')
def _thick(d, a, b, col, w=20, p=1.0, heads=False):
    b2 = (a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p); d.line([a, b2], fill=col + (255,), width=w)
    if heads and p > .95:
        L = math.hypot(b[0] - a[0], b[1] - a[1]) + 1e-6; ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; nx, ny = -uy, ux; k = w * 1.8
        for P, s in ((b, 1), (a, -1)):
            d.polygon([(P[0] + s * ux * k * .2, P[1] + s * uy * k * .2), (P[0] - s * ux * k + nx * k * .7, P[1] - s * uy * k + ny * k * .7), (P[0] - s * ux * k - nx * k * .7, P[1] - s * uy * k - ny * k * .7)], fill=col + (255,))

def offside_line(im, p_top, p_bottom, col, label='OFFSIDE LINE', age=1.0):
    i, o = _ov(im); d = ImageDraw.Draw(o); p = ease(age / 0.5)
    _thick(d, p_top, p_bottom, col, 14, p); mx, my = (p_top[0] + p_bottom[0]) / 2, (p_top[1] + p_bottom[1]) / 2
    if p > .9: _chip(d, mx, my, label, col)
    return _out(i, o)

def gap_measure(im, a, b, metres, col, label='GAP', age=1.0):
    i, o = _ov(im); d = ImageDraw.Draw(o); p = ease(age / 0.5); _thick(d, a, b, col, 16, p, heads=True)
    if p > .9: _chip(d, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 56, f'{label}  ABOUT {metres:g} M', col)
    return _out(i, o)

def pressing_distance(im, defender, attacker, metres, col, age=1.0):
    return gap_measure(im, defender, attacker, metres, col, 'NO ONE CLOSER THAN', age)

def shot_speed(metres, frames, fps=30): return metres / (frames / fps) * 3.6

def shot_chip(im, xy, kmh, col, age=1.0):
    i, o = _ov(im); d = ImageDraw.Draw(o); _chip(d, xy[0], xy[1], f'SHOT  ABOUT {round(kmh / 5) * 5:g} KM/H (EST.)', col); return _out(i, o)

def chance_quality(dist_m, angle_deg, header=False, penalty=False):
    if penalty: return 0.76
    z = -0.6 - 0.11 * dist_m + 0.04 * angle_deg - (0.8 if header else 0)
    return 1 / (1 + math.exp(-z))

def quality_bar(im, xy, p, col, age=1.0):
    i, o = _ov(im); d = ImageDraw.Draw(o); x, y = xy; w = 500; a = ease(age / 0.5)
    d.rounded_rectangle([x - w / 2, y - 62, x + w / 2, y + 40], 14, fill=(8, 12, 14, int(235 * a)), outline=col + (255,), width=5)
    d.text((x, y - 32), f'CHANCE QUALITY  {round(p * 100 / 5) * 5:g}% (ROUGH)', font=font(40), fill=(255, 255, 255, 255), anchor='mm')
    d.rounded_rectangle([x - w / 2 + 20, y + 4, x + w / 2 - 20, y + 28], 8, fill=(60, 60, 60, 255)); d.rounded_rectangle([x - w / 2 + 20, y + 4, x - w / 2 + 20 + (w - 40) * p * a, y + 28], 8, fill=col + (255,))
    return _out(i, o)

if __name__ == '__main__':
    import cv2
    im = np.full((1080, 1920, 3), (60, 130, 60), np.uint8); G, R = (46, 214, 96), (255, 72, 60)
    im = offside_line(im, (500, 200), (900, 900), R); im = gap_measure(im, (1200, 500), (1500, 560), 3, R)
    im = pressing_distance(im, (1100, 800), (1500, 850), 6, R); im = shot_chip(im, (1400, 300), shot_speed(22, 10), G)
    im = quality_bar(im, (400, 960), chance_quality(14, 30), G)
    cv2.imwrite('/tmp/eg.jpg', cv2.resize(im[..., ::-1], (960, 540)))
