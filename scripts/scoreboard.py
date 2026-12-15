"""Opening and closing scoreboard (side = team credited with the goal; for an own goal that is the team it helped) (own design, NOT the repo's): one team on each side, big score between,
goal list under each team with minute, and a small "assisted by NAME" line with a soccer boot when the assist is known.

    match = {'home': {'name': 'JC', 'color': (30, 52, 140)}, 'away': {'name': 'CALABAR', 'color': (18, 145, 62)},
             'goals': [ {'side': 'away', 'name': 'MARKS', 'minute': "4'", 'assist': None, 'own_goal': False},
                        {'side': 'home', 'name': 'BENNETT', 'minute': "10'", 'assist': None, 'note': 'PEN'} ],
             'subtitle': 'MANNING CUP  -  FULL TIME'}
    img = scoreboard(match, t, mode='open'|'close', W=1920, H=1080, under=None)   # RGB; under = footage frame to dim behind it

open: both teams slide in, the score counts up goal by goal in minute order, each scorer row pops in as its goal lands.
close: same layout, score already final, rows stagger in.  Both read cleanly in 4 s (open) / 5 s (close).
"""
import numpy as np, cv2
from PIL import Image, ImageDraw
from ui_common import font, ease, back, clamp

def boot(d, x, y, s, col=(255, 255, 255, 255)):
    """small soccer shoe icon, centre (x,y), length ~ 34*s"""
    pts = [(-17, -6), (-6, -6), (-2, -14), (5, -14), (7, -4), (16, 2), (17, 8), (-17, 8)]
    d.polygon([(x + a * s, y + b * s) for a, b in pts], fill=col)
    for k in range(4): d.rectangle([x + (-13 + k * 9) * s, y + 8 * s, x + (-10 + k * 9) * s, y + 13 * s], fill=col)   # studs

def _minute_num(m): 
    try: return int(''.join(c for c in str(m).split('+')[0] if c.isdigit())) + (0.5 if '+' in str(m) else 0)
    except ValueError: return 0

def scoreboard(match, t, mode='open', W=1920, H=1080, under=None):
    base = np.full((H, W, 3), (10, 14, 16), np.uint8) if under is None else (cv2.GaussianBlur(under, (0, 0), 12) * 0.28).astype(np.uint8)
    im = Image.fromarray(base).convert('RGBA'); ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    hm, aw = match['home'], match['away']; goals = sorted(match['goals'], key=lambda g: _minute_num(g['minute']))
    T_IN = 0.6; land = (lambda i: 1.2 + i * 0.55) if mode == 'open' else (lambda i: 0.9 + i * 0.35)
    # score at time t
    sh = sa = 0
    for i, g in enumerate(goals):
        if mode == 'close' or t >= land(i):
            side = g['side']          # side = the team CREDITED with the goal (an own goal is listed under the team it helped)
            if side == 'home': sh += 1
            else: sa += 1
    # team panels: slanted slabs slide in from each edge
    for side, team in (('home', hm), ('away', aw)):
        p = ease(t / T_IN); sx = (1 - p) * 700 * (-1 if side == 'home' else 1)
        x0, x1 = (0, 900) if side == 'home' else (W - 900, W)
        sl = 70 if side == 'home' else -70
        poly = [(x0 + sx, 120), (x1 + sx + sl, 120), (x1 + sx, 300), (x0 + sx, 300)] if side == 'home' else [(x0 + sx + sl, 120), (x1 + sx, 120), (x1 + sx, 300), (x0 + sx, 300)]
        d.polygon([(a + (10 if side == 'home' else -10), b + 10) for a, b in poly], fill=(0, 0, 0, 120))
        d.polygon(poly, fill=team['color'] + (255,)); d.line(poly + [poly[0]], fill=(255, 255, 255, 255), width=5)
        d.text(((x0 + x1) / 2 + sx - (sl * 0.0), 210), team['name'], font=font(120), fill=(255, 255, 255, 255), anchor='mm')
    # centre score
    cp = back((t - 0.3) / 0.5) if t > 0.3 else 0
    d.rounded_rectangle([W / 2 - 210, 90, W / 2 + 210, 330], 24, fill=(255, 255, 255, int(255 * clamp(cp))), outline=(20, 20, 20, 255), width=8)
    d.text((W / 2, 212), f'{sh}  -  {sa}', font=font(190), fill=(12, 14, 16, 255), anchor='mm')
    if match.get('subtitle'):
        d.text((W / 2, 55), match['subtitle'], font=font(46, 800), fill=(255, 214, 0, int(255 * ease(t / .5))), anchor='mm')
    # goal rows
    rows = {'home': [], 'away': []}
    for i, g in enumerate(goals): rows[g['side']].append((i, g))
    for side, lst in rows.items():
        team = hm if side == 'home' else aw; x0 = 60 if side == 'home' else W - 60 - 840
        for n, (i, g) in enumerate(lst):
            p = ease((t - land(i)) / 0.35) if mode == 'open' else ease((t - land(i)) / 0.35)
            if p <= 0: continue
            y = 400 + n * 150 + (1 - p) * 30
            a = int(255 * p); h = 120 if g.get('assist') else 88
            d.rounded_rectangle([x0, y, x0 + 840, y + h], 14, fill=(8, 12, 14, int(235 * p)), outline=team['color'] + (a,), width=6)
            d.rectangle([x0, y, x0 + 16, y + h], fill=team['color'] + (a,))
            label = g['name'] + ('  (OWN GOAL)' if g.get('own_goal') else '') + (f"  ({g['note']})" if g.get('note') else '')
            d.text((x0 + 44, y + 44), label, font=font(58), fill=(255, 255, 255, a), anchor='lm')
            d.rounded_rectangle([x0 + 690, y + 14, x0 + 826, y + 74], 10, fill=(255, 255, 255, a)); d.text((x0 + 758, y + 44), str(g['minute']), font=font(54), fill=(12, 14, 16, a), anchor='mm')
            if g.get('assist'):
                boot(d, x0 + 62, y + 88, 1.5, (255, 214, 0, a)); d.text((x0 + 100, y + 88), 'ASSISTED BY ' + g['assist'], font=font(38, 700), fill=(255, 214, 0, a), anchor='lm')
    return np.asarray(Image.alpha_composite(im, ov).convert('RGB'))

if __name__ == '__main__':
    m = {'home': {'name': 'JC', 'color': (30, 52, 140)}, 'away': {'name': 'CALABAR', 'color': (18, 145, 62)}, 'subtitle': 'MANNING CUP  -  FULL TIME',
         'goals': [{'side': 'away', 'name': 'MARKS', 'minute': "4'"}, {'side': 'home', 'name': 'BENNETT', 'minute': "10'", 'note': 'PEN'},
                   {'side': 'home', 'name': 'GIBBS', 'minute': "16'", 'assist': 'KING'}, {'side': 'away', 'name': 'CAMPBELL', 'minute': "59'"},
                   {'side': 'home', 'name': 'BLACKFORD', 'minute': "75'", 'own_goal': True}, {'side': 'away', 'name': 'RANKIN', 'minute': '90+', 'assist': 'MILLS'}]}
    cv2.imwrite('/tmp/sb0.jpg', scoreboard(m, 2.0, 'open')[..., ::-1]); cv2.imwrite('/tmp/sb1.jpg', scoreboard(m, 5.0, 'close')[..., ::-1])
