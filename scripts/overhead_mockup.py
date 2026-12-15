"""Gamified overhead mock-up of a goal (replaces a plain replay when it explains the goal better).

Simple avatars (head + shoulders/body seen from above-front), different colours per team,
names over their heads, a fading trace behind every mover, the ball with its path, and
captions that appear at the right moment.  Everything is a function of time t (seconds), so
any frame can be redrawn alone and chunks can be re-rendered.

Pitch coordinates are metres on the ATTACKING HALF: x 0..52.5 from the halfway line to the
goal line, y 0..68 across (0 = top touchline).  Goal is at x=52.5, y=34 (posts 30.4..37.6).
Positions come from the real footage: read where each player is at 4-8 moments, convert by
eye using pitch lines (6-yard box 5.5 m, penalty box 16.5 m x 40.3 m, penalty spot 11 m).
If positions are only roughly known, say "reconstruction" on screen (the default footer does).

    scene = {
      'title': 'GOAL 4\\'  MARKS', 'duration': 7.0,
      'actors': [ {'id':'marks','name':'MARKS','team':'att','num':None,'path':[(0,30,40),(3,41,34),(4,42,34)]},
                  {'id':'d1','name':'#7','team':'def','path':[(0,38,30),(4,43,32)]} ],
      'ball': [(0,30,40,0),(3,41,34,0),(4.1,41,34,0),(4.6,52.5,33,0.4)],   # t,x,y,height(m)
      'events': [(1.0,'DRIBBLE'),(4.1,'SHOT FROM 25 M'),(4.8,'GOAL!')],      # time-gated captions
      'att_color': (45, 85, 210), 'def_color': (35, 190, 85), 'x_min': 26,   # team colours (RGB); x_min 14 shows more of the pitch for long free kicks
      'assist': None,                      # or 'NAME' to show "ASSISTED BY NAME" with a boot
      'goal_at': 4.8 }
    img = frame(scene, t, W=1920, H=1080)    # RGB uint8 numpy array
"""
import numpy as np, cv2, math
from PIL import Image, ImageDraw
from scipy.interpolate import PchipInterpolator
from ui_common import font, ease, back, clamp

ATT, DEF, BALLC = (46, 214, 96), (255, 72, 60), (255, 255, 255)
GRASS_A, GRASS_B, LINE = (24, 112, 52), (28, 124, 58), (235, 245, 235)

def _interp(keys, cols):
    keys = sorted(keys); t = np.array([k[0] for k in keys], float)
    fs = [PchipInterpolator(t, np.array([k[c] for k in keys], float), extrapolate=False) if len(keys) > 1 else None for c in cols]
    def f(x):
        x = min(max(x, t[0]), t[-1])
        return tuple(float(g(x)) if g else float(keys[0][c]) for g, c in zip(fs, cols))
    return f

class View:
    def __init__(s, W, H, pad=90, x_range=(26, 54), y_range=(8, 60)):
        s.W, s.H, s.xmin = W, H, x_range[0]; x0, x1 = x_range; y0, y1 = y_range
        s.k = min((H - 2 * pad - 130) / (x1 - x0), (W - 2 * pad) / (y1 - y0))   # px per metre (rotated: goal at top)
        s.ox, s.oy, s.x1, s.y0 = W / 2 - (y1 - y0) * s.k / 2, pad + 120, x1, y0
    def pt(s, x, y):                       # metres -> pixels, goal at the TOP of the screen
        return s.ox + (y - s.y0) * s.k, s.oy + (s.x1 - x) * s.k

def pitch(view):
    W, H = view.W, view.H; im = np.zeros((H, W, 3), np.uint8); im[:] = (14, 22, 18)
    for i in range(10):                    # mown stripes
        a, b = view.pt(52.5 - i * 4.2, -10), view.pt(52.5 - (i + 1) * 4.2, 78)
        cv2.rectangle(im, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), GRASS_A if i % 2 else GRASS_B, -1)
    def L(p, q, w=4): cv2.line(im, tuple(map(int, view.pt(*p))), tuple(map(int, view.pt(*q))), LINE[::-1][::-1], w, cv2.LINE_AA)
    k = view.k
    L((52.5, 0), (52.5, 68)); L((view.xmin, 0), (view.xmin, 68)); L((view.xmin, 0), (52.5, 0)); L((view.xmin, 68), (52.5, 68))
    L((36, 13.85), (52.5, 13.85)); L((36, 54.15), (52.5, 54.15)); L((36, 13.85), (36, 54.15))     # penalty box
    L((47, 24.85), (52.5, 24.85)); L((47, 43.15), (52.5, 43.15)); L((47, 24.85), (47, 43.15))     # six-yard box
    cx, cy = view.pt(41.5, 34); cv2.circle(im, (int(cx), int(cy)), 5, LINE, -1, cv2.LINE_AA)
    cv2.ellipse(im, (int(cx), int(cy)), (int(9.15 * k), int(9.15 * k)), 0, 37, 143, LINE, 4, cv2.LINE_AA)  # arc (below box edge)
    a, b = view.pt(52.5, 30.4), view.pt(52.5, 37.6)
    cv2.rectangle(im, (int(a[0]), int(a[1]) - 26), (int(b[0]), int(a[1])), (230, 230, 230), 3)           # goal
    cv2.rectangle(im, (int(a[0]) + 2, int(a[1]) - 24), (int(b[0]) - 2, int(a[1]) - 2), (60, 90, 70), -1)
    return im

def _avatar(d, x, y, col, s, facing=0.0):
    """Head + body: rounded shoulders with a round head in front, shadow underneath. s = size scale."""
    d.ellipse([x - 20 * s, y + 6 * s, x + 20 * s, y + 24 * s], fill=(0, 0, 0, 90))                       # shadow
    d.rounded_rectangle([x - 17 * s, y - 14 * s, x + 17 * s, y + 18 * s], 12 * s, fill=col + (255,), outline=(255, 255, 255, 255), width=max(2, int(3 * s)))
    d.ellipse([x - 11 * s, y - 36 * s, x + 11 * s, y - 14 * s], fill=(244, 206, 170, 255), outline=(30, 30, 30, 255), width=max(2, int(2.5 * s)))
    hx, hy = x + math.cos(facing) * 5 * s, y - 25 * s + math.sin(facing) * 3 * s
    d.ellipse([hx - 3 * s, hy - 3 * s, hx + 3 * s, hy + 3 * s], fill=(30, 30, 30, 255))                    # nose-dot shows facing

def _tag(d, x, y, text, col, size=54):
    f = font(size); w = d.textlength(text, font=f) + 36
    d.rounded_rectangle([x - w / 2, y - 62, x + w / 2, y], 12, fill=(8, 12, 14, 235), outline=col + (255,), width=5)
    d.text((x, y - 31), text, font=f, fill=(255, 255, 255, 255), anchor='mm')
    d.polygon([(x - 14, y - 2), (x + 14, y - 2), (x, y + 16)], fill=col + (255,))

def frame(scene, t, W=1920, H=1080, base=None, view=None):
    view = view or View(W, H, x_range=(scene.get('x_min', 26), 54)); base = base if base is not None else pitch(view)
    im = Image.fromarray(base).convert('RGBA'); ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    fade = ease(t / 0.5)
    colr = lambda a: tuple(a.get('color') or (scene.get('att_color', ATT) if a['team'] == 'att' else scene.get('def_color', DEF)))
    ballf = _interp([(k[0], k[1], k[2], k[3]) for k in scene['ball']], (1, 2, 3)); b0, b1 = scene['ball'][0][0], scene['ball'][-1][0]
    # traces first, under everything
    for a in scene['actors']:
        f = _interp(a['path'], (1, 2)); col = colr(a); t0 = a['path'][0][0]
        pts = [view.pt(*f(tt)) for tt in np.linspace(max(t0, t - 2.2), min(t, a['path'][-1][0]), 40)] if t > t0 else []
        for i in range(len(pts) - 1):
            w = 8 + 14 * i / len(pts); d.line([pts[i], pts[i + 1]], fill=col + (int(60 + 195 * i / len(pts)),), width=int(w))
    bp = [(view.pt(*ballf(tt)[:2]), ballf(tt)[2]) for tt in np.linspace(max(b0, t - 1.4), min(t, b1), 30)] if t > b0 else []
    for i in range(len(bp) - 1):
        d.line([(bp[i][0][0], bp[i][0][1] - bp[i][1] * view.k * .5), (bp[i + 1][0][0], bp[i + 1][0][1] - bp[i + 1][1] * view.k * .5)], fill=scene.get('ball_color', scene.get('att_color', ATT)) + (int(80 + 175 * i / len(bp)),), width=int(8 + 14 * i / len(bp)))   # ball path in the colour of the team that has the ball
    # avatars sorted by depth (lower on screen = nearer)
    items = []
    for a in scene['actors']:
        f = _interp(a['path'], (1, 2)); tt = min(max(t, a['path'][0][0]), a['path'][-1][0]); x, y = f(tt)
        x2, y2 = f(min(tt + .15, a['path'][-1][0])); items.append((view.pt(x, y), a, math.atan2(-(x2 - x), (y2 - y))))
    for (px, py), a, fc in sorted(items, key=lambda z: z[0][1]):
        col = colr(a); s = view.k / 8 * back((t - a['path'][0][0]) / .35 + .0001) * fade
        if s > 0.2: _avatar(d, px, py, col, s, fc)
    for (px, py), a, fc in items:
        if a.get('name') and t >= a['path'][0][0]:
            _tag(d, px, py - view.k / 8 * 40, a['name'], colr(a), 54 if a['team'] == 'att' else 44)
    bx, by = view.pt(*ballf(t)[:2]); z = ballf(t)[2]
    d.ellipse([bx - 9, by - 4, bx + 9, by + 8], fill=(0, 0, 0, 110))
    d.ellipse([bx - 11, by - z * view.k * .5 - 11, bx + 11, by - z * view.k * .5 + 11], fill=BALLC + (255,), outline=(20, 20, 20, 255), width=3)
    # header, captions, footer
    d.rectangle([0, 0, W, 110], fill=(8, 12, 14, 235)); d.rectangle([0, 104, W, 112], fill=(255, 214, 0, 255))
    d.text((60, 56), scene['title'], font=font(70), fill=(255, 255, 255, 255), anchor='lm')
    d.rounded_rectangle([W - 420, 28, W - 60, 84], 10, fill=(255, 214, 0, 255)); d.text((W - 240, 56), 'OVERHEAD RECONSTRUCTION', font=font(30, 800), fill=(10, 10, 10, 255), anchor='mm')
    cur = [e for e in scene.get('events', []) if t >= e[0]]
    if cur:
        e = cur[-1]; p = ease((t - e[0]) / .25); f = font(64); w = d.textlength(e[1], font=f) + 60
        d.rounded_rectangle([W / 2 - w / 2, H - 170 + (1 - p) * 40, W / 2 + w / 2, H - 90 + (1 - p) * 40], 12, fill=(8, 12, 14, int(240 * p)), outline=(255, 214, 0, int(255 * p)), width=5)
        d.text((W / 2, H - 130 + (1 - p) * 40), e[1], font=f, fill=(255, 255, 255, int(255 * p)), anchor='mm')
    if scene.get('goal_at') is not None and t >= scene['goal_at']:
        p = ease((t - scene['goal_at']) / .3); f = font(150)
        d.text((W - 330, 520), 'GOAL!', font=f, fill=(255, 214, 0, int(255 * p)), anchor='mm', stroke_width=10, stroke_fill=(10, 10, 10, int(255 * p)))
        if scene.get('assist'):
            d.text((W - 330, 640), 'ASSISTED BY ' + scene['assist'], font=font(60), fill=(255, 255, 255, int(255 * p)), anchor='mm', stroke_width=6, stroke_fill=(10, 10, 10, int(255 * p)))
    d.text((W / 2, H - 36), 'Reconstructed from the footage: positions are approximate', font=font(28, 500), fill=(255, 255, 255, 170), anchor='mm')
    return np.asarray(Image.alpha_composite(im, ov).convert('RGB'))

if __name__ == '__main__':      # python overhead_mockup.py  -> writes demo frames to /tmp
    sc = {'title': "GOAL  MARKS  4'", 'duration': 6.5, 'goal_at': 5.0, 'assist': 'BENN',
          'actors': [{'id': 'm', 'name': 'MARKS', 'team': 'att', 'path': [(0, 30, 44), (2, 36, 40), (3.5, 41, 35), (4.1, 41.5, 34)]},
                     {'id': 'b', 'name': 'BENN', 'team': 'att', 'path': [(0, 24, 20), (2.4, 36, 27), (3, 38, 30)]},
                     {'id': 'd1', 'name': '#7', 'team': 'def', 'path': [(0, 38, 46), (2, 40, 40), (3.6, 43, 36)]},
                     {'id': 'd2', 'name': '#4', 'team': 'def', 'path': [(0, 36, 30), (3, 42, 31)]}],
          'ball': [(0, 30, 44, 0), (2, 36, 40, 0), (3.5, 41, 35, 0), (4.1, 41.5, 34, 0), (4.6, 52.5, 33, .8)],
          'events': [(0.3, 'DRIBBLE'), (3.0, 'DEFENDERS BACK OFF'), (4.1, 'SHOT FROM 12 M')]}
    for i, t in enumerate((1.0, 3.3, 5.3)): cv2.imwrite(f'/tmp/oh{i}.jpg', frame(sc, t)[..., ::-1])
